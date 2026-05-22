from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from django.db.models import Q, F, Prefetch
from modulos.qop.decorators import admin_qop_consultas, admin_qop_editar, admin_qop_administracao
from django.urls import reverse
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST
from modulos.qop.forms import *
from modulos.qop.models import *


def _qop_referencias_arvore(qop):
    referencias = (
        QOPReferenciaOrgao.objects
        .filter(qop=qop)
        .prefetch_related("notas", "qop_cargo_posto_pessoal_referencia")
        .order_by("referencia")
    )

    por_pai = {}

    for ref in referencias:
        pai_id = ref.referencia_superior_id
        por_pai.setdefault(pai_id, []).append(ref)

    return por_pai


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
def qop_administracao(request):
    qops = QOP.objects.all().order_by("referencia")

    qop_selecionado_id = request.GET.get("qop")
    painel = request.GET.get("painel")

    qop_selecionado = None
    notas = None
    arvore_referencias = {}
    cargos_por_referencia = {}

    if qop_selecionado_id:
        qop_selecionado = get_object_or_404(QOP, pk=qop_selecionado_id)

        if painel == "notas":
            notas = QOPNotas.objects.filter(qop=qop_selecionado).order_by("nota_label")

        if painel in ["referencias", "cargos"]:
            arvore_referencias = _qop_referencias_arvore(qop_selecionado)

        if painel == "cargos":
            cargos = (
                QOPCargoPostoPessoal.objects
                .filter(qop=qop_selecionado)
                .select_related("referencia")
                .prefetch_related("posto", "notas", "acumulacao")
                .order_by("numero_ordem", "cargo")
            )

            for cargo in cargos:
                cargos_por_referencia.setdefault(cargo.referencia_id, []).append(cargo)

    context = {
        "qops": qops,
        "qop_selecionado": qop_selecionado,
        "painel": painel,
        "notas": notas,
        "arvore_referencias": arvore_referencias,
        "cargos_por_referencia": cargos_por_referencia,
    }

    return render(request, "qop/administracao/index.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
def ajax_qop_form(request, pk=None):
    obj = get_object_or_404(QOP, pk=pk) if pk else None

    if request.method == "POST":
        form = QOPForm(request.POST, instance=obj)

        if form.is_valid():
            qop = form.save()
            return JsonResponse({"success": True, "qop_id": qop.id})

        html = render_to_string(
            "qop/administracao/includes/form_qop.html",
            {"form": form, "obj": obj},
            request=request,
        )
        return JsonResponse({"success": False, "html": html})

    form = QOPForm(instance=obj)

    html = render_to_string(
        "qop/administracao/includes/form_qop.html",
        {"form": form, "obj": obj},
        request=request,
    )

    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
@require_POST
def ajax_qop_delete(request, pk):
    obj = get_object_or_404(QOP, pk=pk)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
def ajax_qop_nota_form(request, qop_id, pk=None):
    qop = get_object_or_404(QOP, pk=qop_id)
    obj = get_object_or_404(QOPNotas, pk=pk, qop=qop) if pk else None

    if request.method == "POST":
        form = QOPNotasForm(request.POST, instance=obj)

        if form.is_valid():
            nota = form.save(commit=False)
            nota.qop = qop
            nota.save()
            form.save_m2m()
            return JsonResponse({"success": True})

        html = render_to_string(
            "qop/administracao/includes/form_nota.html",
            {"form": form, "qop": qop, "obj": obj},
            request=request,
        )
        return JsonResponse({"success": False, "html": html})

    form = QOPNotasForm(instance=obj)

    html = render_to_string(
        "qop/administracao/includes/form_nota.html",
        {"form": form, "qop": qop, "obj": obj},
        request=request,
    )

    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
@require_POST
def ajax_qop_nota_delete(request, qop_id, pk):
    qop = get_object_or_404(QOP, pk=qop_id)
    obj = get_object_or_404(QOPNotas, pk=pk, qop=qop)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
def ajax_qop_referencia_form(request, qop_id, pk=None):
    qop = get_object_or_404(QOP, pk=qop_id)
    obj = get_object_or_404(QOPReferenciaOrgao, pk=pk, qop=qop) if pk else None

    referencia_superior_id = request.GET.get("referencia_superior")
    referencia_superior = None

    if referencia_superior_id:
        referencia_superior = get_object_or_404(QOPReferenciaOrgao, pk=referencia_superior_id, qop=qop)

    if request.method == "POST":
        form = QOPReferenciaOrgaoForm(request.POST, instance=obj, qop=qop)

        if form.is_valid():
            referencia = form.save(commit=False)
            referencia.qop = qop
            referencia.save()
            form.save_m2m()
            return JsonResponse({"success": True})

        html = render_to_string(
            "qop/administracao/includes/form_referencia.html",
            {"form": form, "qop": qop, "obj": obj},
            request=request,
        )
        return JsonResponse({"success": False, "html": html})

    form = QOPReferenciaOrgaoForm(
        instance=obj,
        qop=qop,
        referencia_superior=referencia_superior,
    )

    html = render_to_string(
        "qop/administracao/includes/form_referencia.html",
        {"form": form, "qop": qop, "obj": obj},
        request=request,
    )

    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
@require_POST
def ajax_qop_referencia_delete(request, qop_id, pk):
    qop = get_object_or_404(QOP, pk=qop_id)
    obj = get_object_or_404(QOPReferenciaOrgao, pk=pk, qop=qop)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
def ajax_qop_cargo_form(request, qop_id, referencia_id, pk=None):
    qop = get_object_or_404(QOP, pk=qop_id)
    referencia = get_object_or_404(QOPReferenciaOrgao, pk=referencia_id, qop=qop)
    obj = get_object_or_404(QOPCargoPostoPessoal, pk=pk, qop=qop) if pk else None

    if request.method == "POST":
        form = QOPCargoPostoPessoalForm(request.POST, instance=obj, qop=qop, referencia=referencia)

        if form.is_valid():
            cargo = form.save(commit=False)
            cargo.qop = qop
            cargo.referencia = referencia
            cargo.save()
            form.save_m2m()
            return JsonResponse({"success": True})

        html = render_to_string(
            "qop/administracao/includes/form_cargo.html",
            {"form": form, "qop": qop, "referencia": referencia, "obj": obj},
            request=request,
        )
        return JsonResponse({"success": False, "html": html})

    form = QOPCargoPostoPessoalForm(instance=obj, qop=qop, referencia=referencia)

    html = render_to_string(
        "qop/administracao/includes/form_cargo.html",
        {"form": form, "qop": qop, "referencia": referencia, "obj": obj},
        request=request,
    )

    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_qop_administracao, login_url="/acesso_negado/")
@require_POST
def ajax_qop_cargo_delete(request, qop_id, pk):
    qop = get_object_or_404(QOP, pk=qop_id)
    obj = get_object_or_404(QOPCargoPostoPessoal, pk=pk, qop=qop)
    obj.delete()
    return JsonResponse({"success": True})


def _qop_safe_attr(obj, attr_path, default=""):
    try:
        valor = obj
        for attr in attr_path.split("."):
            if valor is None:
                return default
            valor = getattr(valor, attr)
        return valor if valor is not None else default
    except Exception:
        return default


def _qop_pessoa_ativa(pessoa_vinculada):
    return (
            _qop_safe_attr(
                pessoa_vinculada,
                "user.pessoa_vinculada_identificacao.situacao_atual.situacao_atual"
            ) == "Ativo"
    )


def _qop_dados_pessoa(funcao_organica):
    pessoa = funcao_organica.pessoa_vinculada

    if not pessoa or not _qop_pessoa_ativa(pessoa):
        return {
            "ativo": False,
            "foto": "",
            "nim": "",
            "posto": "",
            "arma_servico": "",
            "nome": "",
            "data_inicio_funcoes": "",
            "os_data_inicio_funcoes": "",
            "tipo": "",
        }

    foto = _qop_safe_attr(pessoa, "user.pessoa_vinculada_foto.foto")

    return {
        "ativo": True,
        "foto": foto,
        "nim": _qop_safe_attr(pessoa, "user.username"),
        "posto": _qop_safe_attr(
            pessoa,
            "user.pessoa_vinculada_identificacao.posto_categoria_civil.abreviatura"
        ),
        "arma_servico": _qop_safe_attr(
            pessoa,
            "user.pessoa_vinculada_carreira_qualificacao.arma_servico.abreviatura"
        ),
        "nome": pessoa.nome or "",
        "data_inicio_funcoes": funcao_organica.data_inicio_funcoes,
        "os_data_inicio_funcoes": funcao_organica.os_data_inicio_funcoes or "",
        "tipo": "Acumulação" if funcao_organica.tipo_funcao_organica == "Em Acumulação" else "Primária",
    }


def _qop_preparar_linha(funcao_organica):
    postos = list(funcao_organica.posto.all())
    notas = list(funcao_organica.notas.all())
    acumulacoes = list(funcao_organica.acumulacao.all())

    mostrar_acumulacao = (
            len(acumulacoes) > 0
            and funcao_organica.tipo_funcao_organica != "Primária"
            and funcao_organica.tipo_funcao_organica != "Em Acumulação"
    )

    acumulacoes_dados = []

    if mostrar_acumulacao:
        for acumulada in acumulacoes:
            dados_pessoa = _qop_dados_pessoa(acumulada)

            if dados_pessoa["ativo"]:
                acumulacoes_dados.append({
                    "numero_ordem": acumulada.numero_ordem,
                    "foto": dados_pessoa["foto"],
                    "nim": dados_pessoa["nim"],
                    "posto": dados_pessoa["posto"],
                    "arma_servico": dados_pessoa["arma_servico"],
                    "nome": dados_pessoa["nome"],
                    "data_inicio_funcoes": acumulada.data_inicio_funcoes,
                    "os_data_inicio_funcoes": acumulada.os_data_inicio_funcoes or "",
                })

    dados_pessoa_principal = _qop_dados_pessoa(funcao_organica)

    if not mostrar_acumulacao:
        if dados_pessoa_principal["ativo"] and funcao_organica.os_data_inicio_funcoes:
            classe_data_inicio = "bg-verde"
        elif dados_pessoa_principal["ativo"] and funcao_organica.pessoa_vinculada:
            classe_data_inicio = "bg-amarelo"
        else:
            classe_data_inicio = ""
    else:
        classe_data_inicio = ""

    return {
        "id": funcao_organica.id,
        "referencia": _qop_safe_attr(funcao_organica, "referencia.referencia"),
        "subunidade_orgao": _qop_safe_attr(funcao_organica, "referencia.subunidade_orgao"),
        "numero_ordem": funcao_organica.numero_ordem,
        "cargo": funcao_organica.cargo or "",
        "postos": postos,
        "postos_titulo": " ".join([str(posto) for posto in postos]),
        "qe_af_esp_cat_car": funcao_organica.qe_af_esp_cat_car or "",
        "competencia": funcao_organica.competencia or "",
        "tem_nota_eop": any(nota.id == 9 for nota in notas),
        "mostrar_acumulacao": mostrar_acumulacao,
        "acumulacoes": acumulacoes_dados,
        "pessoa": dados_pessoa_principal,
        "classe_data_inicio": classe_data_inicio,
    }


def pode_editar_competencia_qop(user):
    return user.groups.filter(
        name__in=[
            "ADMIN Administradores",
            "QOP Administração",
            "EM SecPes Pessoal Sargento de Pessoal",
        ]
    ).exists()


@login_required(login_url="/login/")
@user_passes_test(admin_qop_consultas, login_url="/acesso_negado/")
def qop_dashboard(request):

    qops = QOP.objects.filter(ativo=True).order_by("referencia", "nome")
    postos_qop_filtro = list(
        PostosCategoriasCivis.objects
        .exclude(abreviatura__isnull=True)
        .exclude(abreviatura__exact="")
        .order_by("ordem")
        .values_list("abreviatura", flat=True)
    )

    context = {
        "qops": qops,
        "pode_editar_qop": admin_qop_editar(request.user),
        "postos_qop_filtro": postos_qop_filtro,
    }

    return render(request, "qop/index.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_qop_consultas, login_url="/acesso_negado/")
def ajax_qop_atribuicao_tabela(request, qop_id):
    qop = get_object_or_404(QOP, pk=qop_id)

    acumulacao_queryset = (
        QOPCargoPostoPessoal.objects
        .select_related(
            "qop",
            "referencia",
            "pessoa_vinculada",
            "pessoa_vinculada__user",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao__situacao_atual",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "pessoa_vinculada__user__pessoa_vinculada_carreira_qualificacao",
            "pessoa_vinculada__user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "pessoa_vinculada__user__pessoa_vinculada_foto",
        )
        .order_by(
            "referencia__referencia",
            F("numero_ordem").asc(nulls_first=True),
            "id",
        )
    )

    funcoes_organicas = (
        QOPCargoPostoPessoal.objects
        .filter(qop=qop)
        .select_related(
            "qop",
            "referencia",
            "pessoa_vinculada",
            "pessoa_vinculada__user",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao__situacao_atual",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "pessoa_vinculada__user__pessoa_vinculada_carreira_qualificacao",
            "pessoa_vinculada__user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "pessoa_vinculada__user__pessoa_vinculada_foto",
        )
        .prefetch_related(
            "posto",
            "notas",
            Prefetch("acumulacao", queryset=acumulacao_queryset),
        )
        .order_by(
            "referencia__referencia",
            F("numero_ordem").asc(nulls_first=True),
            "id",
        )
    )

    linhas_qop = [_qop_preparar_linha(funcao) for funcao in funcoes_organicas]

    html = render_to_string(
        "qop/includes/tabela_atribuicao_qop.html",
        {
            "qop": qop,
            "linhas_qop": linhas_qop,
            "pode_editar_qop": admin_qop_editar(request.user),
            "pode_editar_competencia_qop": pode_editar_competencia_qop(request.user),
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_qop_editar, login_url="/acesso_negado/")
def ajax_qop_atribuicao_editar(request, pk):
    funcao_organica = get_object_or_404(
        QOPCargoPostoPessoal.objects
        .select_related(
            "qop",
            "referencia",
            "pessoa_vinculada",
            "pessoa_vinculada__user",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        )
        .prefetch_related("posto", "notas", "acumulacao"),
        pk=pk,
    )

    if request.method == "POST":
        form = QOPAtribuicaoForm(request.POST, instance=funcao_organica)

        if form.is_valid():
            form.save()

            return JsonResponse({
                "success": True,
                "message": "Atribuição atualizada com sucesso!",
                "qop_id": funcao_organica.qop_id,
            })

        html = render_to_string(
            "qop/includes/modal_editar_atribuicao.html",
            {
                "form": form,
                "funcao_organica": funcao_organica,
            },
            request=request,
        )

        return JsonResponse({
            "success": False,
            "html": html,
        })

    form = QOPAtribuicaoForm(instance=funcao_organica)

    html = render_to_string(
        "qop/includes/modal_editar_atribuicao.html",
        {
            "form": form,
            "funcao_organica": funcao_organica,
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(pode_editar_competencia_qop, login_url="/acesso_negado/")
def ajax_qop_competencia_editar(request, pk):
    funcao_organica = get_object_or_404(QOPCargoPostoPessoal, pk=pk)

    if request.method == "POST":
        form = QOPCompetenciaForm(request.POST, instance=funcao_organica)

        if form.is_valid():
            form.save()

            return JsonResponse({
                "success": True,
                "message": "Competência atualizada com sucesso!",
                "qop_id": funcao_organica.qop_id,
            })

        html = render_to_string(
            "qop/includes/modal_editar_competencia.html",
            {
                "form": form,
                "funcao_organica": funcao_organica,
            },
            request=request,
        )

        return JsonResponse({
            "success": False,
            "html": html,
        })

    form = QOPCompetenciaForm(instance=funcao_organica)

    html = render_to_string(
        "qop/includes/modal_editar_competencia.html",
        {
            "form": form,
            "funcao_organica": funcao_organica,
        },
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


# QOP - Resumo
@login_required(login_url="/login/")
@user_passes_test(admin_qop_consultas, login_url='/acesso_negado/')
def qop_resumo(request):
    funcoes_organicas = QOPCargoPostoPessoal.objects.all()
    feriados_anuais = FeriadosGlobal.objects.all()
    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    data_convertida_dezembro = data_convertida.month == 12

    # Quantitativos QO nº 09.03.02 - BTm

    btm_cmd_sec_cmd_qop_of = 6
    btm_cmd_sec_cmd_qop_sarg = 9
    btm_cmd_sec_cmd_qop_pr = 8
    btm_cmd_sec_cmd_qop_civ = 0

    btm_ccs_qop_of = 5
    btm_ccs_qop_sarg = 20
    btm_ccs_qop_pr = 58
    btm_ccs_qop_civ = 0

    btm_ctm_qop_of = 5
    btm_ctm_qop_sarg = 24
    btm_ctm_qop_pr = 44
    btm_ctm_qop_civ = 0

    btm_ctmap_qop_of = 7
    btm_ctmap_qop_sarg = 30
    btm_ctmap_qop_pr = 46
    btm_ctmap_qop_civ = 0

    btm_geral_soma_qop_of = btm_cmd_sec_cmd_qop_of + btm_ccs_qop_of + btm_ctm_qop_of + btm_ctmap_qop_of
    btm_geral_soma_qop_sarg = btm_cmd_sec_cmd_qop_sarg + btm_ccs_qop_sarg + btm_ctm_qop_sarg + btm_ctmap_qop_sarg
    btm_geral_soma_qop_pr = btm_cmd_sec_cmd_qop_pr + btm_ccs_qop_pr + btm_ctm_qop_pr + btm_ctmap_qop_pr
    btm_geral_soma_qop_civ = btm_cmd_sec_cmd_qop_civ + btm_ccs_qop_civ + btm_ctm_qop_civ + btm_ctmap_qop_civ

    btm_geral_soma_qop = btm_geral_soma_qop_of + btm_geral_soma_qop_sarg + btm_geral_soma_qop_pr + btm_geral_soma_qop_civ

    # Quantitativos QO nº 09.02.08 - CompGE

    compge_cmd_sec_cmd_qop_of = 2
    compge_cmd_sec_cmd_qop_sarg = 6
    compge_cmd_sec_cmd_qop_pr = 4
    compge_cmd_sec_cmd_qop_civ = 0

    compge_pelap_qop_of = 0
    compge_pelap_qop_sarg = 6
    compge_pelap_qop_pr = 12
    compge_pelap_qop_civ = 0

    compge_pelge_med_qop_of = 1
    compge_pelge_med_qop_sarg = 15
    compge_pelge_med_qop_pr = 29
    compge_pelge_med_qop_civ = 0

    compge_pelge_lig_qop_of = 1
    compge_pelge_lig_qop_sarg = 9
    compge_pelge_lig_qop_pr = 19
    compge_pelge_lig_qop_civ = 0

    compge_geral_soma_qop_of = compge_cmd_sec_cmd_qop_of + compge_pelap_qop_of + compge_pelge_med_qop_of + compge_pelge_lig_qop_of
    compge_geral_soma_qop_sarg = compge_cmd_sec_cmd_qop_sarg + compge_pelap_qop_sarg + compge_pelge_med_qop_sarg + compge_pelge_lig_qop_sarg
    compge_geral_soma_qop_pr = compge_cmd_sec_cmd_qop_pr + compge_pelap_qop_pr + compge_pelge_med_qop_pr + compge_pelge_lig_qop_pr
    compge_geral_soma_qop_civ = compge_cmd_sec_cmd_qop_civ + compge_pelap_qop_civ + compge_pelge_med_qop_civ + compge_pelge_lig_qop_civ

    compge_geral_soma_qop = compge_geral_soma_qop_of + compge_geral_soma_qop_sarg + compge_geral_soma_qop_pr + compge_geral_soma_qop_civ

    # Quantitativos QO nº 07.02.22 - RTm

    cmd_sec_cmd_qop_of = 10
    cmd_sec_cmd_qop_sarg = 8
    cmd_sec_cmd_qop_pr = 1
    cmd_sec_cmd_qop_civ = 8

    cenge_qop_of = 1
    cenge_qop_sarg = 1
    cenge_qop_pr = 0
    cenge_qop_civ = 0

    ccs_qop_of = 2
    ccs_qop_sarg = 10
    ccs_qop_pr = 37
    ccs_qop_civ = 9

    ccs_geral_soma_qop_of = cmd_sec_cmd_qop_of + cenge_qop_of + ccs_qop_of
    ccs_geral_soma_qop_sarg = cmd_sec_cmd_qop_sarg + cenge_qop_sarg + ccs_qop_sarg
    ccs_geral_soma_qop_pr = cmd_sec_cmd_qop_pr + cenge_qop_pr + ccs_qop_pr
    ccs_geral_soma_qop_civ = cmd_sec_cmd_qop_civ + cenge_qop_civ + ccs_qop_civ

    ccs_geral_soma_qop = ccs_geral_soma_qop_of + ccs_geral_soma_qop_sarg + ccs_geral_soma_qop_pr + ccs_geral_soma_qop_civ

    # RTm - TOTAL

    rtm_geral_soma_qop_of = btm_geral_soma_qop_of + compge_geral_soma_qop_of + ccs_geral_soma_qop_of
    rtm_geral_soma_qop_sarg = btm_geral_soma_qop_sarg + compge_geral_soma_qop_sarg + ccs_geral_soma_qop_sarg
    rtm_geral_soma_qop_pr = btm_geral_soma_qop_pr + compge_geral_soma_qop_pr + ccs_geral_soma_qop_pr
    rtm_geral_soma_qop_civ = btm_geral_soma_qop_civ + compge_geral_soma_qop_civ + ccs_geral_soma_qop_civ

    rtm_geral_soma_qop = rtm_geral_soma_qop_of + rtm_geral_soma_qop_sarg + rtm_geral_soma_qop_pr + rtm_geral_soma_qop_civ

    # BTm - CMD / Sec CMD

    btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_efetivo_organico_oficiais = btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos

    btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_efetivo_organico_sargentos = btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos

    btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_efetivo_organico_pracas = btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos + btm_cmd_sec_cmd_efetivo_organico_pracas_femininos

    btm_cmd_sec_cmd_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_cmd_sec_cmd_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_cmd_sec_cmd_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_cmd_sec_cmd_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_cmd_sec_cmd_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_cmd_sec_cmd_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_cmd_sec_cmd_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_cmd_sec_cmd_sit_admin_deslocado_oficiais = btm_cmd_sec_cmd_efetivo_organico_oficiais - btm_cmd_sec_cmd_sit_admin_colocado_oficiais

    btm_cmd_sec_cmd_sit_admin_deslocado_sargentos = btm_cmd_sec_cmd_efetivo_organico_sargentos - btm_cmd_sec_cmd_sit_admin_colocado_sargentos

    btm_cmd_sec_cmd_sit_admin_deslocado_pracas = btm_cmd_sec_cmd_efetivo_organico_pracas - btm_cmd_sec_cmd_sit_admin_colocado_pracas

    btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_cmd_sec_cmd_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_cmd_sec_cmd_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_cmd_sec_cmd_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_cmd_sec_cmd_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_cmd_sec_cmd_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_cmd_sec_cmd_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais = btm_cmd_sec_cmd_efetivo_organico_ausentes_oficiais - (btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais + btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais)

    btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos = btm_cmd_sec_cmd_efetivo_organico_ausentes_sargentos - (btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos + btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos)

    btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas = btm_cmd_sec_cmd_efetivo_organico_ausentes_pracas - (btm_cmd_sec_cmd_indisponiveis_diligencias_pracas + btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas)

    btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis = btm_cmd_sec_cmd_efetivo_organico_ausentes_civis - (btm_cmd_sec_cmd_indisponiveis_diligencias_civis + btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis)

    btm_cmd_sec_cmd_existencias_oficiais = (btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos + btm_cmd_sec_cmd_efetivo_adido_oficiais) - (btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais + btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais)

    btm_cmd_sec_cmd_existencias_sargentos = (btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos + btm_cmd_sec_cmd_efetivo_adido_sargentos) - (btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos + btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos)

    btm_cmd_sec_cmd_existencias_pracas = (btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos + btm_cmd_sec_cmd_efetivo_organico_pracas_femininos + btm_cmd_sec_cmd_efetivo_adido_pracas) - (btm_cmd_sec_cmd_indisponiveis_diligencias_pracas + btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas)

    btm_cmd_sec_cmd_existencias_civis = (btm_cmd_sec_cmd_efetivo_organico_civis + btm_cmd_sec_cmd_efetivo_adido_civis) - (btm_cmd_sec_cmd_indisponiveis_diligencias_civis + btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis + btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis)

    # BTm - CCS

    btm_ccs_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_efetivo_organico_oficiais = btm_ccs_efetivo_organico_oficiais_masculinos + btm_ccs_efetivo_organico_oficiais_femininos

    btm_ccs_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_efetivo_organico_sargentos = btm_ccs_efetivo_organico_sargentos_masculinos + btm_ccs_efetivo_organico_sargentos_femininos

    btm_ccs_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_efetivo_organico_pracas = btm_ccs_efetivo_organico_pracas_masculinos + btm_ccs_efetivo_organico_pracas_femininos

    btm_ccs_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ccs_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ccs_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ccs_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ccs_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ccs_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ccs_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ccs_sit_admin_deslocado_oficiais = btm_ccs_efetivo_organico_oficiais - btm_ccs_sit_admin_colocado_oficiais

    btm_ccs_sit_admin_deslocado_sargentos = btm_ccs_efetivo_organico_sargentos - btm_ccs_sit_admin_colocado_sargentos

    btm_ccs_sit_admin_deslocado_pracas = btm_ccs_efetivo_organico_pracas - btm_ccs_sit_admin_colocado_pracas

    btm_ccs_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ccs_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ccs_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ccs_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ccs_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ccs_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ccs_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ccs_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ccs_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ccs_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ccs_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ccs_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ccs_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ccs_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ccs_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ccs_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ccs_indisponiveis_outras_situacoes_oficiais = btm_ccs_efetivo_organico_ausentes_oficiais - (btm_ccs_indisponiveis_diligencias_oficiais + btm_ccs_indisponiveis_doentes_conv_oficiais + btm_ccs_indisponiveis_licenca_ferias_oficiais)

    btm_ccs_indisponiveis_outras_situacoes_sargentos = btm_ccs_efetivo_organico_ausentes_sargentos - (btm_ccs_indisponiveis_diligencias_sargentos + btm_ccs_indisponiveis_doentes_conv_sargentos + btm_ccs_indisponiveis_licenca_ferias_sargentos)

    btm_ccs_indisponiveis_outras_situacoes_pracas = btm_ccs_efetivo_organico_ausentes_pracas - (btm_ccs_indisponiveis_diligencias_pracas + btm_ccs_indisponiveis_doentes_conv_pracas + btm_ccs_indisponiveis_licenca_ferias_pracas)

    btm_ccs_indisponiveis_outras_situacoes_civis = btm_ccs_efetivo_organico_ausentes_civis - (btm_ccs_indisponiveis_diligencias_civis + btm_ccs_indisponiveis_doentes_conv_civis + btm_ccs_indisponiveis_licenca_ferias_civis)

    btm_ccs_existencias_oficiais = (btm_ccs_efetivo_organico_oficiais_masculinos + btm_ccs_efetivo_organico_oficiais_femininos + btm_ccs_efetivo_adido_oficiais) - (btm_ccs_indisponiveis_diligencias_oficiais + btm_ccs_indisponiveis_doentes_conv_oficiais + btm_ccs_indisponiveis_licenca_ferias_oficiais + btm_ccs_indisponiveis_outras_situacoes_oficiais)

    btm_ccs_existencias_sargentos = (btm_ccs_efetivo_organico_sargentos_masculinos + btm_ccs_efetivo_organico_sargentos_femininos + btm_ccs_efetivo_adido_sargentos) - (btm_ccs_indisponiveis_diligencias_sargentos + btm_ccs_indisponiveis_doentes_conv_sargentos + btm_ccs_indisponiveis_licenca_ferias_sargentos + btm_ccs_indisponiveis_outras_situacoes_sargentos)

    btm_ccs_existencias_pracas = (btm_ccs_efetivo_organico_pracas_masculinos + btm_ccs_efetivo_organico_pracas_femininos + btm_ccs_efetivo_adido_pracas) - (btm_ccs_indisponiveis_diligencias_pracas + btm_ccs_indisponiveis_doentes_conv_pracas + btm_ccs_indisponiveis_licenca_ferias_pracas + btm_ccs_indisponiveis_outras_situacoes_pracas)

    btm_ccs_existencias_civis = (btm_ccs_efetivo_organico_civis + btm_ccs_efetivo_adido_civis) - (btm_ccs_indisponiveis_diligencias_civis + btm_ccs_indisponiveis_doentes_conv_civis + btm_ccs_indisponiveis_licenca_ferias_civis + btm_ccs_indisponiveis_outras_situacoes_civis)

    # BTm - CTm

    btm_ctm_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_efetivo_organico_oficiais = btm_ctm_efetivo_organico_oficiais_masculinos + btm_ctm_efetivo_organico_oficiais_femininos

    btm_ctm_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_efetivo_organico_sargentos = btm_ctm_efetivo_organico_sargentos_masculinos + btm_ctm_efetivo_organico_sargentos_femininos

    btm_ctm_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_efetivo_organico_pracas = btm_ctm_efetivo_organico_pracas_masculinos + btm_ctm_efetivo_organico_pracas_femininos

    btm_ctm_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ctm_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ctm_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ctm_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ctm_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ctm_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ctm_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ctm_sit_admin_deslocado_oficiais = btm_ctm_efetivo_organico_oficiais - btm_ctm_sit_admin_colocado_oficiais

    btm_ctm_sit_admin_deslocado_sargentos = btm_ctm_efetivo_organico_sargentos - btm_ctm_sit_admin_colocado_sargentos

    btm_ctm_sit_admin_deslocado_pracas = btm_ctm_efetivo_organico_pracas - btm_ctm_sit_admin_colocado_pracas

    btm_ctm_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ctm_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ctm_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ctm_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ctm_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ctm_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ctm_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ctm_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ctm_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctm_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctm_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctm_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctm_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctm_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctm_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctm_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctm_indisponiveis_outras_situacoes_oficiais = btm_ctm_efetivo_organico_ausentes_oficiais - (btm_ctm_indisponiveis_diligencias_oficiais + btm_ctm_indisponiveis_doentes_conv_oficiais + btm_ctm_indisponiveis_licenca_ferias_oficiais)

    btm_ctm_indisponiveis_outras_situacoes_sargentos = btm_ctm_efetivo_organico_ausentes_sargentos - (btm_ctm_indisponiveis_diligencias_sargentos + btm_ctm_indisponiveis_doentes_conv_sargentos + btm_ctm_indisponiveis_licenca_ferias_sargentos)

    btm_ctm_indisponiveis_outras_situacoes_pracas = btm_ctm_efetivo_organico_ausentes_pracas - (btm_ctm_indisponiveis_diligencias_pracas + btm_ctm_indisponiveis_doentes_conv_pracas + btm_ctm_indisponiveis_licenca_ferias_pracas)

    btm_ctm_indisponiveis_outras_situacoes_civis = btm_ctm_efetivo_organico_ausentes_civis - (btm_ctm_indisponiveis_diligencias_civis + btm_ctm_indisponiveis_doentes_conv_civis + btm_ctm_indisponiveis_licenca_ferias_civis)

    btm_ctm_existencias_oficiais = (btm_ctm_efetivo_organico_oficiais_masculinos + btm_ctm_efetivo_organico_oficiais_femininos + btm_ctm_efetivo_adido_oficiais) - (btm_ctm_indisponiveis_diligencias_oficiais + btm_ctm_indisponiveis_doentes_conv_oficiais + btm_ctm_indisponiveis_licenca_ferias_oficiais + btm_ctm_indisponiveis_outras_situacoes_oficiais)

    btm_ctm_existencias_sargentos = (btm_ctm_efetivo_organico_sargentos_masculinos + btm_ctm_efetivo_organico_sargentos_femininos + btm_ctm_efetivo_adido_sargentos) - (btm_ctm_indisponiveis_diligencias_sargentos + btm_ctm_indisponiveis_doentes_conv_sargentos + btm_ctm_indisponiveis_licenca_ferias_sargentos + btm_ctm_indisponiveis_outras_situacoes_sargentos)

    btm_ctm_existencias_pracas = (btm_ctm_efetivo_organico_pracas_masculinos + btm_ctm_efetivo_organico_pracas_femininos + btm_ctm_efetivo_adido_pracas) - (btm_ctm_indisponiveis_diligencias_pracas + btm_ctm_indisponiveis_doentes_conv_pracas + btm_ctm_indisponiveis_licenca_ferias_pracas + btm_ctm_indisponiveis_outras_situacoes_pracas)

    btm_ctm_existencias_civis = (btm_ctm_efetivo_organico_civis + btm_ctm_efetivo_adido_civis) - (btm_ctm_indisponiveis_diligencias_civis + btm_ctm_indisponiveis_doentes_conv_civis + btm_ctm_indisponiveis_licenca_ferias_civis + btm_ctm_indisponiveis_outras_situacoes_civis)

    # BTm - CTmAp

    btm_ctmap_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_efetivo_organico_oficiais = btm_ctmap_efetivo_organico_oficiais_masculinos + btm_ctmap_efetivo_organico_oficiais_femininos

    btm_ctmap_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_efetivo_organico_sargentos = btm_ctmap_efetivo_organico_sargentos_masculinos + btm_ctmap_efetivo_organico_sargentos_femininos

    btm_ctmap_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_efetivo_organico_pracas = btm_ctmap_efetivo_organico_pracas_masculinos + btm_ctmap_efetivo_organico_pracas_femininos

    btm_ctmap_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ctmap_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ctmap_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ctmap_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    btm_ctmap_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ctmap_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ctmap_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    btm_ctmap_sit_admin_deslocado_oficiais = btm_ctmap_efetivo_organico_oficiais - btm_ctmap_sit_admin_colocado_oficiais

    btm_ctmap_sit_admin_deslocado_sargentos = btm_ctmap_efetivo_organico_sargentos - btm_ctmap_sit_admin_colocado_sargentos

    btm_ctmap_sit_admin_deslocado_pracas = btm_ctmap_efetivo_organico_pracas - btm_ctmap_sit_admin_colocado_pracas

    btm_ctmap_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ctmap_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ctmap_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ctmap_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    btm_ctmap_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ctmap_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ctmap_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ctmap_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    btm_ctmap_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctmap_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctmap_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctmap_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctmap_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctmap_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctmap_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctmap_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    btm_ctmap_indisponiveis_outras_situacoes_oficiais = btm_ctmap_efetivo_organico_ausentes_oficiais - (btm_ctmap_indisponiveis_diligencias_oficiais + btm_ctmap_indisponiveis_doentes_conv_oficiais + btm_ctmap_indisponiveis_licenca_ferias_oficiais)
    btm_ctmap_indisponiveis_outras_situacoes_sargentos = btm_ctmap_efetivo_organico_ausentes_sargentos - (btm_ctmap_indisponiveis_diligencias_sargentos + btm_ctmap_indisponiveis_doentes_conv_sargentos + btm_ctmap_indisponiveis_licenca_ferias_sargentos)
    btm_ctmap_indisponiveis_outras_situacoes_pracas = btm_ctmap_efetivo_organico_ausentes_pracas - (btm_ctmap_indisponiveis_diligencias_pracas + btm_ctmap_indisponiveis_doentes_conv_pracas + btm_ctmap_indisponiveis_licenca_ferias_pracas)
    btm_ctmap_indisponiveis_outras_situacoes_civis = btm_ctmap_efetivo_organico_ausentes_civis - (btm_ctmap_indisponiveis_diligencias_civis + btm_ctmap_indisponiveis_doentes_conv_civis + btm_ctmap_indisponiveis_licenca_ferias_civis)
    btm_ctmap_existencias_oficiais = (btm_ctmap_efetivo_organico_oficiais_masculinos + btm_ctmap_efetivo_organico_oficiais_femininos + btm_ctmap_efetivo_adido_oficiais) - (btm_ctmap_indisponiveis_diligencias_oficiais + btm_ctmap_indisponiveis_doentes_conv_oficiais + btm_ctmap_indisponiveis_licenca_ferias_oficiais + btm_ctmap_indisponiveis_outras_situacoes_oficiais)
    btm_ctmap_existencias_sargentos = (btm_ctmap_efetivo_organico_sargentos_masculinos + btm_ctmap_efetivo_organico_sargentos_femininos + btm_ctmap_efetivo_adido_sargentos) - (btm_ctmap_indisponiveis_diligencias_sargentos + btm_ctmap_indisponiveis_doentes_conv_sargentos + btm_ctmap_indisponiveis_licenca_ferias_sargentos + btm_ctmap_indisponiveis_outras_situacoes_sargentos)
    btm_ctmap_existencias_pracas = (btm_ctmap_efetivo_organico_pracas_masculinos + btm_ctmap_efetivo_organico_pracas_femininos + btm_ctmap_efetivo_adido_pracas) - (btm_ctmap_indisponiveis_diligencias_pracas + btm_ctmap_indisponiveis_doentes_conv_pracas + btm_ctmap_indisponiveis_licenca_ferias_pracas + btm_ctmap_indisponiveis_outras_situacoes_pracas)
    btm_ctmap_existencias_civis = (btm_ctmap_efetivo_organico_civis + btm_ctmap_efetivo_adido_civis) - (btm_ctmap_indisponiveis_diligencias_civis + btm_ctmap_indisponiveis_doentes_conv_civis + btm_ctmap_indisponiveis_licenca_ferias_civis + btm_ctmap_indisponiveis_outras_situacoes_civis)

    btm_geral_soma_efetivo_organico_oficiais_masculinos = btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + btm_ccs_efetivo_organico_oficiais_masculinos + btm_ctm_efetivo_organico_oficiais_masculinos + btm_ctmap_efetivo_organico_oficiais_masculinos
    btm_geral_soma_efetivo_organico_oficiais_femininos = btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos + btm_ccs_efetivo_organico_oficiais_femininos + btm_ctm_efetivo_organico_oficiais_femininos + btm_ctmap_efetivo_organico_oficiais_femininos
    btm_geral_soma_efetivo_organico_sargentos_masculinos = btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + btm_ccs_efetivo_organico_sargentos_masculinos + btm_ctm_efetivo_organico_sargentos_masculinos + btm_ctmap_efetivo_organico_sargentos_masculinos
    btm_geral_soma_efetivo_organico_sargentos_femininos = btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos + btm_ccs_efetivo_organico_sargentos_femininos + btm_ctm_efetivo_organico_sargentos_femininos + btm_ctmap_efetivo_organico_sargentos_femininos
    btm_geral_soma_efetivo_organico_pracas_masculinos = btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos + btm_ccs_efetivo_organico_pracas_masculinos + btm_ctm_efetivo_organico_pracas_masculinos + btm_ctmap_efetivo_organico_pracas_masculinos
    btm_geral_soma_efetivo_organico_pracas_femininos = btm_cmd_sec_cmd_efetivo_organico_pracas_femininos + btm_ccs_efetivo_organico_pracas_femininos + btm_ctm_efetivo_organico_pracas_femininos + btm_ctmap_efetivo_organico_pracas_femininos
    btm_geral_soma_efetivo_organico_civis = btm_cmd_sec_cmd_efetivo_organico_civis + btm_ccs_efetivo_organico_civis + btm_ctm_efetivo_organico_civis + btm_ctmap_efetivo_organico_civis

    btm_geral_soma_efetivo_adido_oficiais = btm_cmd_sec_cmd_efetivo_adido_oficiais + btm_ccs_efetivo_adido_oficiais + btm_ctm_efetivo_adido_oficiais + btm_ctmap_efetivo_adido_oficiais
    btm_geral_soma_efetivo_adido_sargentos = btm_cmd_sec_cmd_efetivo_adido_sargentos + btm_ccs_efetivo_adido_sargentos + btm_ctm_efetivo_adido_sargentos + btm_ctmap_efetivo_adido_sargentos
    btm_geral_soma_efetivo_adido_pracas = btm_cmd_sec_cmd_efetivo_adido_pracas + btm_ccs_efetivo_adido_pracas + btm_ctm_efetivo_adido_pracas + btm_ctmap_efetivo_adido_pracas
    btm_geral_soma_efetivo_adido_civis = btm_cmd_sec_cmd_efetivo_adido_civis + btm_ccs_efetivo_adido_civis + btm_ctm_efetivo_adido_civis + btm_ctmap_efetivo_adido_civis

    btm_geral_soma_sit_admin_colocado_oficiais = btm_cmd_sec_cmd_sit_admin_colocado_oficiais + btm_ccs_sit_admin_colocado_oficiais + btm_ctm_sit_admin_colocado_oficiais + btm_ctmap_sit_admin_colocado_oficiais
    btm_geral_soma_sit_admin_colocado_sargentos = btm_cmd_sec_cmd_sit_admin_colocado_sargentos + btm_ccs_sit_admin_colocado_sargentos + btm_ctm_sit_admin_colocado_sargentos + btm_ctmap_sit_admin_colocado_sargentos
    btm_geral_soma_sit_admin_colocado_pracas = btm_cmd_sec_cmd_sit_admin_colocado_pracas + btm_ccs_sit_admin_colocado_pracas + btm_ctm_sit_admin_colocado_pracas + btm_ctmap_sit_admin_colocado_pracas

    btm_geral_soma_sit_admin_deslocado_oficiais = btm_cmd_sec_cmd_sit_admin_deslocado_oficiais + btm_ccs_sit_admin_deslocado_oficiais + btm_ctm_sit_admin_deslocado_oficiais + btm_ctmap_sit_admin_deslocado_oficiais
    btm_geral_soma_sit_admin_deslocado_sargentos = btm_cmd_sec_cmd_sit_admin_deslocado_sargentos + btm_ccs_sit_admin_deslocado_sargentos + btm_ctm_sit_admin_deslocado_sargentos + btm_ctmap_sit_admin_deslocado_sargentos
    btm_geral_soma_sit_admin_deslocado_pracas = btm_cmd_sec_cmd_sit_admin_deslocado_pracas + btm_ccs_sit_admin_deslocado_pracas + btm_ctm_sit_admin_deslocado_pracas + btm_ctmap_sit_admin_deslocado_pracas

    btm_geral_soma_indisponiveis_diligencias_oficiais = btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais + btm_ccs_indisponiveis_diligencias_oficiais + btm_ctm_indisponiveis_diligencias_oficiais + btm_ctmap_indisponiveis_diligencias_oficiais
    btm_geral_soma_indisponiveis_diligencias_sargentos = btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos + btm_ccs_indisponiveis_diligencias_sargentos + btm_ctm_indisponiveis_diligencias_sargentos + btm_ctmap_indisponiveis_diligencias_sargentos
    btm_geral_soma_indisponiveis_diligencias_pracas = btm_cmd_sec_cmd_indisponiveis_diligencias_pracas + btm_ccs_indisponiveis_diligencias_pracas + btm_ctm_indisponiveis_diligencias_pracas + btm_ctmap_indisponiveis_diligencias_pracas
    btm_geral_soma_indisponiveis_diligencias_civis = btm_cmd_sec_cmd_indisponiveis_diligencias_civis + btm_ccs_indisponiveis_diligencias_civis + btm_ctm_indisponiveis_diligencias_civis + btm_ctmap_indisponiveis_diligencias_civis

    btm_geral_soma_indisponiveis_doentes_conv_oficiais = btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + btm_ccs_indisponiveis_doentes_conv_oficiais + btm_ctm_indisponiveis_doentes_conv_oficiais + btm_ctmap_indisponiveis_doentes_conv_oficiais
    btm_geral_soma_indisponiveis_doentes_conv_sargentos = btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + btm_ccs_indisponiveis_doentes_conv_sargentos + btm_ctm_indisponiveis_doentes_conv_sargentos + btm_ctmap_indisponiveis_doentes_conv_sargentos
    btm_geral_soma_indisponiveis_doentes_conv_pracas = btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + btm_ccs_indisponiveis_doentes_conv_pracas + btm_ctm_indisponiveis_doentes_conv_pracas + btm_ctmap_indisponiveis_doentes_conv_pracas
    btm_geral_soma_indisponiveis_doentes_conv_civis = btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis + btm_ccs_indisponiveis_doentes_conv_civis + btm_ctm_indisponiveis_doentes_conv_civis + btm_ctmap_indisponiveis_doentes_conv_civis

    btm_geral_soma_indisponiveis_licenca_ferias_oficiais = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + btm_ccs_indisponiveis_licenca_ferias_oficiais + btm_ctm_indisponiveis_licenca_ferias_oficiais + btm_ctmap_indisponiveis_licenca_ferias_oficiais
    btm_geral_soma_indisponiveis_licenca_ferias_sargentos = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + btm_ccs_indisponiveis_licenca_ferias_sargentos + btm_ctm_indisponiveis_licenca_ferias_sargentos + btm_ctmap_indisponiveis_licenca_ferias_sargentos
    btm_geral_soma_indisponiveis_licenca_ferias_pracas = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + btm_ccs_indisponiveis_licenca_ferias_pracas + btm_ctm_indisponiveis_licenca_ferias_pracas + btm_ctmap_indisponiveis_licenca_ferias_pracas
    btm_geral_soma_indisponiveis_licenca_ferias_civis = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis + btm_ccs_indisponiveis_licenca_ferias_civis + btm_ctm_indisponiveis_licenca_ferias_civis + btm_ctmap_indisponiveis_licenca_ferias_civis

    btm_geral_soma_indisponiveis_outras_situacoes_oficiais = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais + btm_ccs_indisponiveis_outras_situacoes_oficiais + btm_ctm_indisponiveis_outras_situacoes_oficiais + btm_ctmap_indisponiveis_outras_situacoes_oficiais
    btm_geral_soma_indisponiveis_outras_situacoes_sargentos = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos + btm_ccs_indisponiveis_outras_situacoes_sargentos + btm_ctm_indisponiveis_outras_situacoes_sargentos + btm_ctmap_indisponiveis_outras_situacoes_sargentos
    btm_geral_soma_indisponiveis_outras_situacoes_pracas = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas + btm_ccs_indisponiveis_outras_situacoes_pracas + btm_ctm_indisponiveis_outras_situacoes_pracas + btm_ctmap_indisponiveis_outras_situacoes_pracas
    btm_geral_soma_indisponiveis_outras_situacoes_civis = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis + btm_ccs_indisponiveis_outras_situacoes_civis + btm_ctm_indisponiveis_outras_situacoes_civis + btm_ctmap_indisponiveis_outras_situacoes_civis

    btm_geral_soma_existencias_oficiais = btm_cmd_sec_cmd_existencias_oficiais + btm_ccs_existencias_oficiais + btm_ctm_existencias_oficiais + btm_ctmap_existencias_oficiais
    btm_geral_soma_existencias_sargentos = btm_cmd_sec_cmd_existencias_sargentos + btm_ccs_existencias_sargentos + btm_ctm_existencias_sargentos + btm_ctmap_existencias_sargentos
    btm_geral_soma_existencias_pracas = btm_cmd_sec_cmd_existencias_pracas + btm_ccs_existencias_pracas + btm_ctm_existencias_pracas + btm_ctmap_existencias_pracas
    btm_geral_soma_existencias_civis = btm_cmd_sec_cmd_existencias_civis + btm_ccs_existencias_civis + btm_ctm_existencias_civis + btm_ctmap_existencias_civis

    btm_geral_soma_efetivo_organico = btm_geral_soma_efetivo_organico_oficiais_masculinos + btm_geral_soma_efetivo_organico_oficiais_femininos + btm_geral_soma_efetivo_organico_sargentos_masculinos + btm_geral_soma_efetivo_organico_sargentos_femininos + btm_geral_soma_efetivo_organico_pracas_masculinos + btm_geral_soma_efetivo_organico_pracas_femininos + btm_geral_soma_efetivo_organico_civis
    btm_geral_soma_efetivo_adido = btm_geral_soma_efetivo_adido_oficiais + btm_geral_soma_efetivo_adido_sargentos + btm_geral_soma_efetivo_adido_pracas + btm_geral_soma_efetivo_adido_civis
    btm_geral_soma_sit_admin_colocado = btm_geral_soma_sit_admin_colocado_oficiais + btm_geral_soma_sit_admin_colocado_sargentos + btm_geral_soma_sit_admin_colocado_pracas
    btm_geral_soma_sit_admin_deslocado = btm_geral_soma_sit_admin_deslocado_oficiais + btm_geral_soma_sit_admin_deslocado_sargentos + btm_geral_soma_sit_admin_deslocado_pracas
    btm_geral_soma_indisponiveis_diligencias = btm_geral_soma_indisponiveis_diligencias_oficiais + btm_geral_soma_indisponiveis_diligencias_sargentos + btm_geral_soma_indisponiveis_diligencias_pracas + btm_geral_soma_indisponiveis_diligencias_civis
    btm_geral_soma_indisponiveis_doentes_conv = btm_geral_soma_indisponiveis_doentes_conv_oficiais + btm_geral_soma_indisponiveis_doentes_conv_sargentos + btm_geral_soma_indisponiveis_doentes_conv_pracas + btm_geral_soma_indisponiveis_doentes_conv_civis
    btm_geral_soma_indisponiveis_licenca_ferias = btm_geral_soma_indisponiveis_licenca_ferias_oficiais + btm_geral_soma_indisponiveis_licenca_ferias_sargentos + btm_geral_soma_indisponiveis_licenca_ferias_pracas + btm_geral_soma_indisponiveis_licenca_ferias_civis
    btm_geral_soma_indisponiveis_outras_situacoes = btm_geral_soma_indisponiveis_outras_situacoes_oficiais + btm_geral_soma_indisponiveis_outras_situacoes_sargentos + btm_geral_soma_indisponiveis_outras_situacoes_pracas + btm_geral_soma_indisponiveis_outras_situacoes_civis
    btm_geral_soma_existencias = btm_geral_soma_existencias_oficiais + btm_geral_soma_existencias_sargentos + btm_geral_soma_existencias_pracas + btm_geral_soma_existencias_civis

    # CompGE - CMD / Sec CMD

    compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_efetivo_organico_oficiais = compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos

    compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_efetivo_organico_sargentos = compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos

    compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_efetivo_organico_pracas = compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos + compge_cmd_sec_cmd_efetivo_organico_pracas_femininos

    compge_cmd_sec_cmd_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_cmd_sec_cmd_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_cmd_sec_cmd_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_cmd_sec_cmd_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_cmd_sec_cmd_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_cmd_sec_cmd_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_cmd_sec_cmd_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_cmd_sec_cmd_sit_admin_deslocado_oficiais = compge_cmd_sec_cmd_efetivo_organico_oficiais - compge_cmd_sec_cmd_sit_admin_colocado_oficiais

    compge_cmd_sec_cmd_sit_admin_deslocado_sargentos = compge_cmd_sec_cmd_efetivo_organico_sargentos - compge_cmd_sec_cmd_sit_admin_colocado_sargentos

    compge_cmd_sec_cmd_sit_admin_deslocado_pracas = compge_cmd_sec_cmd_efetivo_organico_pracas - compge_cmd_sec_cmd_sit_admin_colocado_pracas

    compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_cmd_sec_cmd_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_cmd_sec_cmd_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_cmd_sec_cmd_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_cmd_sec_cmd_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_cmd_sec_cmd_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_cmd_sec_cmd_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais = compge_cmd_sec_cmd_efetivo_organico_ausentes_oficiais - (compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais + compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais)

    compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos = compge_cmd_sec_cmd_efetivo_organico_ausentes_sargentos - (compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos + compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos)

    compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas = compge_cmd_sec_cmd_efetivo_organico_ausentes_pracas - (compge_cmd_sec_cmd_indisponiveis_diligencias_pracas + compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas)

    compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis = compge_cmd_sec_cmd_efetivo_organico_ausentes_civis - (compge_cmd_sec_cmd_indisponiveis_diligencias_civis + compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis)

    compge_cmd_sec_cmd_existencias_oficiais = (compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos + compge_cmd_sec_cmd_efetivo_adido_oficiais) - (compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais + compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais)

    compge_cmd_sec_cmd_existencias_sargentos = (compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos + compge_cmd_sec_cmd_efetivo_adido_sargentos) - (compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos + compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos)

    compge_cmd_sec_cmd_existencias_pracas = (compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos + compge_cmd_sec_cmd_efetivo_organico_pracas_femininos + compge_cmd_sec_cmd_efetivo_adido_pracas) - (compge_cmd_sec_cmd_indisponiveis_diligencias_pracas + compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas)

    compge_cmd_sec_cmd_existencias_civis = (compge_cmd_sec_cmd_efetivo_organico_civis + compge_cmd_sec_cmd_efetivo_adido_civis) - (compge_cmd_sec_cmd_indisponiveis_diligencias_civis + compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis + compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis)

    # CompGE - PelAp

    compge_pelap_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_efetivo_organico_oficiais = compge_pelap_efetivo_organico_oficiais_masculinos + compge_pelap_efetivo_organico_oficiais_femininos

    compge_pelap_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_efetivo_organico_sargentos = compge_pelap_efetivo_organico_sargentos_masculinos + compge_pelap_efetivo_organico_sargentos_femininos

    compge_pelap_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_efetivo_organico_pracas = compge_pelap_efetivo_organico_pracas_masculinos + compge_pelap_efetivo_organico_pracas_femininos

    compge_pelap_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelap_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelap_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelap_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelap_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelap_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelap_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelap_sit_admin_deslocado_oficiais = compge_pelap_efetivo_organico_oficiais - compge_pelap_sit_admin_colocado_oficiais

    compge_pelap_sit_admin_deslocado_sargentos = compge_pelap_efetivo_organico_sargentos - compge_pelap_sit_admin_colocado_sargentos

    compge_pelap_sit_admin_deslocado_pracas = compge_pelap_efetivo_organico_pracas - compge_pelap_sit_admin_colocado_pracas

    compge_pelap_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelap_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelap_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelap_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelap_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelap_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelap_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelap_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelap_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelap_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelap_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelap_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelap_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelap_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelap_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelap_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelap_indisponiveis_outras_situacoes_oficiais = compge_pelap_efetivo_organico_ausentes_oficiais - (compge_pelap_indisponiveis_diligencias_oficiais + compge_pelap_indisponiveis_doentes_conv_oficiais + compge_pelap_indisponiveis_licenca_ferias_oficiais)

    compge_pelap_indisponiveis_outras_situacoes_sargentos = compge_pelap_efetivo_organico_ausentes_sargentos - (compge_pelap_indisponiveis_diligencias_sargentos + compge_pelap_indisponiveis_doentes_conv_sargentos + compge_pelap_indisponiveis_licenca_ferias_sargentos)

    compge_pelap_indisponiveis_outras_situacoes_pracas = compge_pelap_efetivo_organico_ausentes_pracas - (compge_pelap_indisponiveis_diligencias_pracas + compge_pelap_indisponiveis_doentes_conv_pracas + compge_pelap_indisponiveis_licenca_ferias_pracas)

    compge_pelap_indisponiveis_outras_situacoes_civis = compge_pelap_efetivo_organico_ausentes_civis - (compge_pelap_indisponiveis_diligencias_civis + compge_pelap_indisponiveis_doentes_conv_civis + compge_pelap_indisponiveis_licenca_ferias_civis)

    compge_pelap_existencias_oficiais = (compge_pelap_efetivo_organico_oficiais_masculinos + compge_pelap_efetivo_organico_oficiais_femininos + compge_pelap_efetivo_adido_oficiais) - (compge_pelap_indisponiveis_diligencias_oficiais + compge_pelap_indisponiveis_doentes_conv_oficiais + compge_pelap_indisponiveis_licenca_ferias_oficiais + compge_pelap_indisponiveis_outras_situacoes_oficiais)

    compge_pelap_existencias_sargentos = (compge_pelap_efetivo_organico_sargentos_masculinos + compge_pelap_efetivo_organico_sargentos_femininos + compge_pelap_efetivo_adido_sargentos) - (compge_pelap_indisponiveis_diligencias_sargentos + compge_pelap_indisponiveis_doentes_conv_sargentos + compge_pelap_indisponiveis_licenca_ferias_sargentos + compge_pelap_indisponiveis_outras_situacoes_sargentos)

    compge_pelap_existencias_pracas = (compge_pelap_efetivo_organico_pracas_masculinos + compge_pelap_efetivo_organico_pracas_femininos + compge_pelap_efetivo_adido_pracas) - (compge_pelap_indisponiveis_diligencias_pracas + compge_pelap_indisponiveis_doentes_conv_pracas + compge_pelap_indisponiveis_licenca_ferias_pracas + compge_pelap_indisponiveis_outras_situacoes_pracas)

    compge_pelap_existencias_civis = (compge_pelap_efetivo_organico_civis + compge_pelap_efetivo_adido_civis) - (compge_pelap_indisponiveis_diligencias_civis + compge_pelap_indisponiveis_doentes_conv_civis + compge_pelap_indisponiveis_licenca_ferias_civis + compge_pelap_indisponiveis_outras_situacoes_civis)

    # CompGE - PelGE Méd

    compge_pelge_med_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_efetivo_organico_oficiais = compge_pelge_med_efetivo_organico_oficiais_masculinos + compge_pelge_med_efetivo_organico_oficiais_femininos

    compge_pelge_med_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_efetivo_organico_sargentos = compge_pelge_med_efetivo_organico_sargentos_masculinos + compge_pelge_med_efetivo_organico_sargentos_femininos

    compge_pelge_med_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_efetivo_organico_pracas = compge_pelge_med_efetivo_organico_pracas_masculinos + compge_pelge_med_efetivo_organico_pracas_femininos

    compge_pelge_med_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelge_med_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelge_med_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelge_med_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelge_med_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelge_med_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelge_med_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelge_med_sit_admin_deslocado_oficiais = compge_pelge_med_efetivo_organico_oficiais - compge_pelge_med_sit_admin_colocado_oficiais

    compge_pelge_med_sit_admin_deslocado_sargentos = compge_pelge_med_efetivo_organico_sargentos - compge_pelge_med_sit_admin_colocado_sargentos

    compge_pelge_med_sit_admin_deslocado_pracas = compge_pelge_med_efetivo_organico_pracas - compge_pelge_med_sit_admin_colocado_pracas

    compge_pelge_med_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelge_med_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelge_med_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelge_med_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelge_med_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelge_med_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelge_med_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelge_med_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelge_med_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_med_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_med_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_med_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_med_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_med_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_med_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_med_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_med_indisponiveis_outras_situacoes_oficiais = compge_pelge_med_efetivo_organico_ausentes_oficiais - (compge_pelge_med_indisponiveis_diligencias_oficiais + compge_pelge_med_indisponiveis_doentes_conv_oficiais + compge_pelge_med_indisponiveis_licenca_ferias_oficiais)

    compge_pelge_med_indisponiveis_outras_situacoes_sargentos = compge_pelge_med_efetivo_organico_ausentes_sargentos - (compge_pelge_med_indisponiveis_diligencias_sargentos + compge_pelge_med_indisponiveis_doentes_conv_sargentos + compge_pelge_med_indisponiveis_licenca_ferias_sargentos)

    compge_pelge_med_indisponiveis_outras_situacoes_pracas = compge_pelge_med_efetivo_organico_ausentes_pracas - (compge_pelge_med_indisponiveis_diligencias_pracas + compge_pelge_med_indisponiveis_doentes_conv_pracas + compge_pelge_med_indisponiveis_licenca_ferias_pracas)

    compge_pelge_med_indisponiveis_outras_situacoes_civis = compge_pelge_med_efetivo_organico_ausentes_civis - (compge_pelge_med_indisponiveis_diligencias_civis + compge_pelge_med_indisponiveis_doentes_conv_civis + compge_pelge_med_indisponiveis_licenca_ferias_civis)

    compge_pelge_med_existencias_oficiais = (compge_pelge_med_efetivo_organico_oficiais_masculinos + compge_pelge_med_efetivo_organico_oficiais_femininos + compge_pelge_med_efetivo_adido_oficiais) - (compge_pelge_med_indisponiveis_diligencias_oficiais + compge_pelge_med_indisponiveis_doentes_conv_oficiais + compge_pelge_med_indisponiveis_licenca_ferias_oficiais + compge_pelge_med_indisponiveis_outras_situacoes_oficiais)

    compge_pelge_med_existencias_sargentos = (compge_pelge_med_efetivo_organico_sargentos_masculinos + compge_pelge_med_efetivo_organico_sargentos_femininos + compge_pelge_med_efetivo_adido_sargentos) - (compge_pelge_med_indisponiveis_diligencias_sargentos + compge_pelge_med_indisponiveis_doentes_conv_sargentos + compge_pelge_med_indisponiveis_licenca_ferias_sargentos + compge_pelge_med_indisponiveis_outras_situacoes_sargentos)

    compge_pelge_med_existencias_pracas = (compge_pelge_med_efetivo_organico_pracas_masculinos + compge_pelge_med_efetivo_organico_pracas_femininos + compge_pelge_med_efetivo_adido_pracas) - (compge_pelge_med_indisponiveis_diligencias_pracas + compge_pelge_med_indisponiveis_doentes_conv_pracas + compge_pelge_med_indisponiveis_licenca_ferias_pracas + compge_pelge_med_indisponiveis_outras_situacoes_pracas)

    compge_pelge_med_existencias_civis = (compge_pelge_med_efetivo_organico_civis + compge_pelge_med_efetivo_adido_civis) - (compge_pelge_med_indisponiveis_diligencias_civis + compge_pelge_med_indisponiveis_doentes_conv_civis + compge_pelge_med_indisponiveis_licenca_ferias_civis + compge_pelge_med_indisponiveis_outras_situacoes_civis)

    # CompGE - PelGE Lig

    compge_pelge_lig_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_efetivo_organico_oficiais = compge_pelge_lig_efetivo_organico_oficiais_masculinos + compge_pelge_lig_efetivo_organico_oficiais_femininos

    compge_pelge_lig_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_efetivo_organico_sargentos = compge_pelge_lig_efetivo_organico_sargentos_masculinos + compge_pelge_lig_efetivo_organico_sargentos_femininos

    compge_pelge_lig_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_efetivo_organico_pracas = compge_pelge_lig_efetivo_organico_pracas_masculinos + compge_pelge_lig_efetivo_organico_pracas_femininos

    compge_pelge_lig_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelge_lig_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelge_lig_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelge_lig_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    compge_pelge_lig_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelge_lig_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelge_lig_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    compge_pelge_lig_sit_admin_deslocado_oficiais = compge_pelge_lig_efetivo_organico_oficiais - compge_pelge_lig_sit_admin_colocado_oficiais

    compge_pelge_lig_sit_admin_deslocado_sargentos = compge_pelge_lig_efetivo_organico_sargentos - compge_pelge_lig_sit_admin_colocado_sargentos

    compge_pelge_lig_sit_admin_deslocado_pracas = compge_pelge_lig_efetivo_organico_pracas - compge_pelge_lig_sit_admin_colocado_pracas

    compge_pelge_lig_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelge_lig_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelge_lig_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelge_lig_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    compge_pelge_lig_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelge_lig_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelge_lig_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelge_lig_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    compge_pelge_lig_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_lig_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_lig_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_lig_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_lig_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_lig_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_lig_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_lig_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    compge_pelge_lig_indisponiveis_outras_situacoes_oficiais = compge_pelge_lig_efetivo_organico_ausentes_oficiais - (compge_pelge_lig_indisponiveis_diligencias_oficiais + compge_pelge_lig_indisponiveis_doentes_conv_oficiais + compge_pelge_lig_indisponiveis_licenca_ferias_oficiais)
    compge_pelge_lig_indisponiveis_outras_situacoes_sargentos = compge_pelge_lig_efetivo_organico_ausentes_sargentos - (compge_pelge_lig_indisponiveis_diligencias_sargentos + compge_pelge_lig_indisponiveis_doentes_conv_sargentos + compge_pelge_lig_indisponiveis_licenca_ferias_sargentos)
    compge_pelge_lig_indisponiveis_outras_situacoes_pracas = compge_pelge_lig_efetivo_organico_ausentes_pracas - (compge_pelge_lig_indisponiveis_diligencias_pracas + compge_pelge_lig_indisponiveis_doentes_conv_pracas + compge_pelge_lig_indisponiveis_licenca_ferias_pracas)
    compge_pelge_lig_indisponiveis_outras_situacoes_civis = compge_pelge_lig_efetivo_organico_ausentes_civis - (compge_pelge_lig_indisponiveis_diligencias_civis + compge_pelge_lig_indisponiveis_doentes_conv_civis + compge_pelge_lig_indisponiveis_licenca_ferias_civis)
    compge_pelge_lig_existencias_oficiais = (compge_pelge_lig_efetivo_organico_oficiais_masculinos + compge_pelge_lig_efetivo_organico_oficiais_femininos + compge_pelge_lig_efetivo_adido_oficiais) - (compge_pelge_lig_indisponiveis_diligencias_oficiais + compge_pelge_lig_indisponiveis_doentes_conv_oficiais + compge_pelge_lig_indisponiveis_licenca_ferias_oficiais + compge_pelge_lig_indisponiveis_outras_situacoes_oficiais)
    compge_pelge_lig_existencias_sargentos = (compge_pelge_lig_efetivo_organico_sargentos_masculinos + compge_pelge_lig_efetivo_organico_sargentos_femininos + compge_pelge_lig_efetivo_adido_sargentos) - (compge_pelge_lig_indisponiveis_diligencias_sargentos + compge_pelge_lig_indisponiveis_doentes_conv_sargentos + compge_pelge_lig_indisponiveis_licenca_ferias_sargentos + compge_pelge_lig_indisponiveis_outras_situacoes_sargentos)
    compge_pelge_lig_existencias_pracas = (compge_pelge_lig_efetivo_organico_pracas_masculinos + compge_pelge_lig_efetivo_organico_pracas_femininos + compge_pelge_lig_efetivo_adido_pracas) - (compge_pelge_lig_indisponiveis_diligencias_pracas + compge_pelge_lig_indisponiveis_doentes_conv_pracas + compge_pelge_lig_indisponiveis_licenca_ferias_pracas + compge_pelge_lig_indisponiveis_outras_situacoes_pracas)
    compge_pelge_lig_existencias_civis = (compge_pelge_lig_efetivo_organico_civis + compge_pelge_lig_efetivo_adido_civis) - (compge_pelge_lig_indisponiveis_diligencias_civis + compge_pelge_lig_indisponiveis_doentes_conv_civis + compge_pelge_lig_indisponiveis_licenca_ferias_civis + compge_pelge_lig_indisponiveis_outras_situacoes_civis)

    compge_geral_soma_efetivo_organico_oficiais_masculinos = compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + compge_pelap_efetivo_organico_oficiais_masculinos + compge_pelge_med_efetivo_organico_oficiais_masculinos + compge_pelge_lig_efetivo_organico_oficiais_masculinos
    compge_geral_soma_efetivo_organico_oficiais_femininos = compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos + compge_pelap_efetivo_organico_oficiais_femininos + compge_pelge_med_efetivo_organico_oficiais_femininos + compge_pelge_lig_efetivo_organico_oficiais_femininos
    compge_geral_soma_efetivo_organico_sargentos_masculinos = compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + compge_pelap_efetivo_organico_sargentos_masculinos + compge_pelge_med_efetivo_organico_sargentos_masculinos + compge_pelge_lig_efetivo_organico_sargentos_masculinos
    compge_geral_soma_efetivo_organico_sargentos_femininos = compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos + compge_pelap_efetivo_organico_sargentos_femininos + compge_pelge_med_efetivo_organico_sargentos_femininos + compge_pelge_lig_efetivo_organico_sargentos_femininos
    compge_geral_soma_efetivo_organico_pracas_masculinos = compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos + compge_pelap_efetivo_organico_pracas_masculinos + compge_pelge_med_efetivo_organico_pracas_masculinos + compge_pelge_lig_efetivo_organico_pracas_masculinos
    compge_geral_soma_efetivo_organico_pracas_femininos = compge_cmd_sec_cmd_efetivo_organico_pracas_femininos + compge_pelap_efetivo_organico_pracas_femininos + compge_pelge_med_efetivo_organico_pracas_femininos + compge_pelge_lig_efetivo_organico_pracas_femininos
    compge_geral_soma_efetivo_organico_civis = compge_cmd_sec_cmd_efetivo_organico_civis + compge_pelap_efetivo_organico_civis + compge_pelge_med_efetivo_organico_civis + compge_pelge_lig_efetivo_organico_civis

    compge_geral_soma_efetivo_adido_oficiais = compge_cmd_sec_cmd_efetivo_adido_oficiais + compge_pelap_efetivo_adido_oficiais + compge_pelge_med_efetivo_adido_oficiais + compge_pelge_lig_efetivo_adido_oficiais
    compge_geral_soma_efetivo_adido_sargentos = compge_cmd_sec_cmd_efetivo_adido_sargentos + compge_pelap_efetivo_adido_sargentos + compge_pelge_med_efetivo_adido_sargentos + compge_pelge_lig_efetivo_adido_sargentos
    compge_geral_soma_efetivo_adido_pracas = compge_cmd_sec_cmd_efetivo_adido_pracas + compge_pelap_efetivo_adido_pracas + compge_pelge_med_efetivo_adido_pracas + compge_pelge_lig_efetivo_adido_pracas
    compge_geral_soma_efetivo_adido_civis = compge_cmd_sec_cmd_efetivo_adido_civis + compge_pelap_efetivo_adido_civis + compge_pelge_med_efetivo_adido_civis + compge_pelge_lig_efetivo_adido_civis

    compge_geral_soma_sit_admin_colocado_oficiais = compge_cmd_sec_cmd_sit_admin_colocado_oficiais + compge_pelap_sit_admin_colocado_oficiais + compge_pelge_med_sit_admin_colocado_oficiais + compge_pelge_lig_sit_admin_colocado_oficiais
    compge_geral_soma_sit_admin_colocado_sargentos = compge_cmd_sec_cmd_sit_admin_colocado_sargentos + compge_pelap_sit_admin_colocado_sargentos + compge_pelge_med_sit_admin_colocado_sargentos + compge_pelge_lig_sit_admin_colocado_sargentos
    compge_geral_soma_sit_admin_colocado_pracas = compge_cmd_sec_cmd_sit_admin_colocado_pracas + compge_pelap_sit_admin_colocado_pracas + compge_pelge_med_sit_admin_colocado_pracas + compge_pelge_lig_sit_admin_colocado_pracas

    compge_geral_soma_sit_admin_deslocado_oficiais = compge_cmd_sec_cmd_sit_admin_deslocado_oficiais + compge_pelap_sit_admin_deslocado_oficiais + compge_pelge_med_sit_admin_deslocado_oficiais + compge_pelge_lig_sit_admin_deslocado_oficiais
    compge_geral_soma_sit_admin_deslocado_sargentos = compge_cmd_sec_cmd_sit_admin_deslocado_sargentos + compge_pelap_sit_admin_deslocado_sargentos + compge_pelge_med_sit_admin_deslocado_sargentos + compge_pelge_lig_sit_admin_deslocado_sargentos
    compge_geral_soma_sit_admin_deslocado_pracas = compge_cmd_sec_cmd_sit_admin_deslocado_pracas + compge_pelap_sit_admin_deslocado_pracas + compge_pelge_med_sit_admin_deslocado_pracas + compge_pelge_lig_sit_admin_deslocado_pracas

    compge_geral_soma_indisponiveis_diligencias_oficiais = compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais + compge_pelap_indisponiveis_diligencias_oficiais + compge_pelge_med_indisponiveis_diligencias_oficiais + compge_pelge_lig_indisponiveis_diligencias_oficiais
    compge_geral_soma_indisponiveis_diligencias_sargentos = compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos + compge_pelap_indisponiveis_diligencias_sargentos + compge_pelge_med_indisponiveis_diligencias_sargentos + compge_pelge_lig_indisponiveis_diligencias_sargentos
    compge_geral_soma_indisponiveis_diligencias_pracas = compge_cmd_sec_cmd_indisponiveis_diligencias_pracas + compge_pelap_indisponiveis_diligencias_pracas + compge_pelge_med_indisponiveis_diligencias_pracas + compge_pelge_lig_indisponiveis_diligencias_pracas
    compge_geral_soma_indisponiveis_diligencias_civis = compge_cmd_sec_cmd_indisponiveis_diligencias_civis + compge_pelap_indisponiveis_diligencias_civis + compge_pelge_med_indisponiveis_diligencias_civis + compge_pelge_lig_indisponiveis_diligencias_civis

    compge_geral_soma_indisponiveis_doentes_conv_oficiais = compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + compge_pelap_indisponiveis_doentes_conv_oficiais + compge_pelge_med_indisponiveis_doentes_conv_oficiais + compge_pelge_lig_indisponiveis_doentes_conv_oficiais
    compge_geral_soma_indisponiveis_doentes_conv_sargentos = compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + compge_pelap_indisponiveis_doentes_conv_sargentos + compge_pelge_med_indisponiveis_doentes_conv_sargentos + compge_pelge_lig_indisponiveis_doentes_conv_sargentos
    compge_geral_soma_indisponiveis_doentes_conv_pracas = compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + compge_pelap_indisponiveis_doentes_conv_pracas + compge_pelge_med_indisponiveis_doentes_conv_pracas + compge_pelge_lig_indisponiveis_doentes_conv_pracas
    compge_geral_soma_indisponiveis_doentes_conv_civis = compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis + compge_pelap_indisponiveis_doentes_conv_civis + compge_pelge_med_indisponiveis_doentes_conv_civis + compge_pelge_lig_indisponiveis_doentes_conv_civis

    compge_geral_soma_indisponiveis_licenca_ferias_oficiais = compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + compge_pelap_indisponiveis_licenca_ferias_oficiais + compge_pelge_med_indisponiveis_licenca_ferias_oficiais + compge_pelge_lig_indisponiveis_licenca_ferias_oficiais
    compge_geral_soma_indisponiveis_licenca_ferias_sargentos = compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + compge_pelap_indisponiveis_licenca_ferias_sargentos + compge_pelge_med_indisponiveis_licenca_ferias_sargentos + compge_pelge_lig_indisponiveis_licenca_ferias_sargentos
    compge_geral_soma_indisponiveis_licenca_ferias_pracas = compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + compge_pelap_indisponiveis_licenca_ferias_pracas + compge_pelge_med_indisponiveis_licenca_ferias_pracas + compge_pelge_lig_indisponiveis_licenca_ferias_pracas
    compge_geral_soma_indisponiveis_licenca_ferias_civis = compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis + compge_pelap_indisponiveis_licenca_ferias_civis + compge_pelge_med_indisponiveis_licenca_ferias_civis + compge_pelge_lig_indisponiveis_licenca_ferias_civis

    compge_geral_soma_indisponiveis_outras_situacoes_oficiais = compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais + compge_pelap_indisponiveis_outras_situacoes_oficiais + compge_pelge_med_indisponiveis_outras_situacoes_oficiais + compge_pelge_lig_indisponiveis_outras_situacoes_oficiais
    compge_geral_soma_indisponiveis_outras_situacoes_sargentos = compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos + compge_pelap_indisponiveis_outras_situacoes_sargentos + compge_pelge_med_indisponiveis_outras_situacoes_sargentos + compge_pelge_lig_indisponiveis_outras_situacoes_sargentos
    compge_geral_soma_indisponiveis_outras_situacoes_pracas = compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas + compge_pelap_indisponiveis_outras_situacoes_pracas + compge_pelge_med_indisponiveis_outras_situacoes_pracas + compge_pelge_lig_indisponiveis_outras_situacoes_pracas
    compge_geral_soma_indisponiveis_outras_situacoes_civis = compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis + compge_pelap_indisponiveis_outras_situacoes_civis + compge_pelge_med_indisponiveis_outras_situacoes_civis + compge_pelge_lig_indisponiveis_outras_situacoes_civis

    compge_geral_soma_existencias_oficiais = compge_cmd_sec_cmd_existencias_oficiais + compge_pelap_existencias_oficiais + compge_pelge_med_existencias_oficiais + compge_pelge_lig_existencias_oficiais
    compge_geral_soma_existencias_sargentos = compge_cmd_sec_cmd_existencias_sargentos + compge_pelap_existencias_sargentos + compge_pelge_med_existencias_sargentos + compge_pelge_lig_existencias_sargentos
    compge_geral_soma_existencias_pracas = compge_cmd_sec_cmd_existencias_pracas + compge_pelap_existencias_pracas + compge_pelge_med_existencias_pracas + compge_pelge_lig_existencias_pracas
    compge_geral_soma_existencias_civis = compge_cmd_sec_cmd_existencias_civis + compge_pelap_existencias_civis + compge_pelge_med_existencias_civis + compge_pelge_lig_existencias_civis

    compge_geral_soma_efetivo_organico = compge_geral_soma_efetivo_organico_oficiais_masculinos + compge_geral_soma_efetivo_organico_oficiais_femininos + compge_geral_soma_efetivo_organico_sargentos_masculinos + compge_geral_soma_efetivo_organico_sargentos_femininos + compge_geral_soma_efetivo_organico_pracas_masculinos + compge_geral_soma_efetivo_organico_pracas_femininos + compge_geral_soma_efetivo_organico_civis
    compge_geral_soma_efetivo_adido = compge_geral_soma_efetivo_adido_oficiais + compge_geral_soma_efetivo_adido_sargentos + compge_geral_soma_efetivo_adido_pracas + compge_geral_soma_efetivo_adido_civis
    compge_geral_soma_sit_admin_colocado = compge_geral_soma_sit_admin_colocado_oficiais + compge_geral_soma_sit_admin_colocado_sargentos + compge_geral_soma_sit_admin_colocado_pracas
    compge_geral_soma_sit_admin_deslocado = compge_geral_soma_sit_admin_deslocado_oficiais + compge_geral_soma_sit_admin_deslocado_sargentos + compge_geral_soma_sit_admin_deslocado_pracas
    compge_geral_soma_indisponiveis_diligencias = compge_geral_soma_indisponiveis_diligencias_oficiais + compge_geral_soma_indisponiveis_diligencias_sargentos + compge_geral_soma_indisponiveis_diligencias_pracas + compge_geral_soma_indisponiveis_diligencias_civis
    compge_geral_soma_indisponiveis_doentes_conv = compge_geral_soma_indisponiveis_doentes_conv_oficiais + compge_geral_soma_indisponiveis_doentes_conv_sargentos + compge_geral_soma_indisponiveis_doentes_conv_pracas + compge_geral_soma_indisponiveis_doentes_conv_civis
    compge_geral_soma_indisponiveis_licenca_ferias = compge_geral_soma_indisponiveis_licenca_ferias_oficiais + compge_geral_soma_indisponiveis_licenca_ferias_sargentos + compge_geral_soma_indisponiveis_licenca_ferias_pracas + compge_geral_soma_indisponiveis_licenca_ferias_civis
    compge_geral_soma_indisponiveis_outras_situacoes = compge_geral_soma_indisponiveis_outras_situacoes_oficiais + compge_geral_soma_indisponiveis_outras_situacoes_sargentos + compge_geral_soma_indisponiveis_outras_situacoes_pracas + compge_geral_soma_indisponiveis_outras_situacoes_civis
    compge_geral_soma_existencias = compge_geral_soma_existencias_oficiais + compge_geral_soma_existencias_sargentos + compge_geral_soma_existencias_pracas + compge_geral_soma_existencias_civis

    # CMD / Sec CMD

    cmd_sec_cmd_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_efetivo_organico_oficiais = cmd_sec_cmd_efetivo_organico_oficiais_masculinos + cmd_sec_cmd_efetivo_organico_oficiais_femininos

    cmd_sec_cmd_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_efetivo_organico_sargentos = cmd_sec_cmd_efetivo_organico_sargentos_masculinos + cmd_sec_cmd_efetivo_organico_sargentos_femininos

    cmd_sec_cmd_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_efetivo_organico_pracas = cmd_sec_cmd_efetivo_organico_pracas_masculinos + cmd_sec_cmd_efetivo_organico_pracas_femininos

    cmd_sec_cmd_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    cmd_sec_cmd_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    cmd_sec_cmd_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    cmd_sec_cmd_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    cmd_sec_cmd_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    cmd_sec_cmd_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    cmd_sec_cmd_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    cmd_sec_cmd_sit_admin_deslocado_oficiais = cmd_sec_cmd_efetivo_organico_oficiais - cmd_sec_cmd_sit_admin_colocado_oficiais

    cmd_sec_cmd_sit_admin_deslocado_sargentos = cmd_sec_cmd_efetivo_organico_sargentos - cmd_sec_cmd_sit_admin_colocado_sargentos

    cmd_sec_cmd_sit_admin_deslocado_pracas = cmd_sec_cmd_efetivo_organico_pracas - cmd_sec_cmd_sit_admin_colocado_pracas

    cmd_sec_cmd_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais = cmd_sec_cmd_efetivo_organico_ausentes_oficiais - (cmd_sec_cmd_indisponiveis_diligencias_oficiais + cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais)

    cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos = cmd_sec_cmd_efetivo_organico_ausentes_sargentos - (cmd_sec_cmd_indisponiveis_diligencias_sargentos + cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos)

    cmd_sec_cmd_indisponiveis_outras_situacoes_pracas = cmd_sec_cmd_efetivo_organico_ausentes_pracas - (cmd_sec_cmd_indisponiveis_diligencias_pracas + cmd_sec_cmd_indisponiveis_doentes_conv_pracas + cmd_sec_cmd_indisponiveis_licenca_ferias_pracas)

    cmd_sec_cmd_indisponiveis_outras_situacoes_civis = cmd_sec_cmd_efetivo_organico_ausentes_civis - (cmd_sec_cmd_indisponiveis_diligencias_civis + cmd_sec_cmd_indisponiveis_doentes_conv_civis + cmd_sec_cmd_indisponiveis_licenca_ferias_civis)

    cmd_sec_cmd_existencias_oficiais = (cmd_sec_cmd_efetivo_organico_oficiais_masculinos + cmd_sec_cmd_efetivo_organico_oficiais_femininos + cmd_sec_cmd_efetivo_adido_oficiais) - (cmd_sec_cmd_indisponiveis_diligencias_oficiais + cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais)

    cmd_sec_cmd_existencias_sargentos = (cmd_sec_cmd_efetivo_organico_sargentos_masculinos + cmd_sec_cmd_efetivo_organico_sargentos_femininos + cmd_sec_cmd_efetivo_adido_sargentos) - (cmd_sec_cmd_indisponiveis_diligencias_sargentos + cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos)

    cmd_sec_cmd_existencias_pracas = (cmd_sec_cmd_efetivo_organico_pracas_masculinos + cmd_sec_cmd_efetivo_organico_pracas_femininos + cmd_sec_cmd_efetivo_adido_pracas) - (cmd_sec_cmd_indisponiveis_diligencias_pracas + cmd_sec_cmd_indisponiveis_doentes_conv_pracas + cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + cmd_sec_cmd_indisponiveis_outras_situacoes_pracas)

    cmd_sec_cmd_existencias_civis = (cmd_sec_cmd_efetivo_organico_civis + cmd_sec_cmd_efetivo_adido_civis) - (cmd_sec_cmd_indisponiveis_diligencias_civis + cmd_sec_cmd_indisponiveis_doentes_conv_civis + cmd_sec_cmd_indisponiveis_licenca_ferias_civis + cmd_sec_cmd_indisponiveis_outras_situacoes_civis)

    # CenGE

    cenge_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_efetivo_organico_oficiais = cenge_efetivo_organico_oficiais_masculinos + cenge_efetivo_organico_oficiais_femininos

    cenge_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_efetivo_organico_sargentos = cenge_efetivo_organico_sargentos_masculinos + cenge_efetivo_organico_sargentos_femininos

    cenge_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_efetivo_organico_pracas = cenge_efetivo_organico_pracas_masculinos + cenge_efetivo_organico_pracas_femininos

    cenge_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    cenge_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    cenge_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    cenge_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    cenge_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    cenge_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    cenge_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    cenge_sit_admin_deslocado_oficiais = cenge_efetivo_organico_oficiais - cenge_sit_admin_colocado_oficiais

    cenge_sit_admin_deslocado_sargentos = cenge_efetivo_organico_sargentos - cenge_sit_admin_colocado_sargentos

    cenge_sit_admin_deslocado_pracas = cenge_efetivo_organico_pracas - cenge_sit_admin_colocado_pracas

    cenge_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    cenge_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    cenge_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    cenge_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    cenge_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    cenge_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    cenge_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    cenge_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    cenge_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cenge_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cenge_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cenge_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cenge_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cenge_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cenge_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cenge_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    cenge_indisponiveis_outras_situacoes_oficiais = cenge_efetivo_organico_ausentes_oficiais - (cenge_indisponiveis_diligencias_oficiais + cenge_indisponiveis_doentes_conv_oficiais + cenge_indisponiveis_licenca_ferias_oficiais)

    cenge_indisponiveis_outras_situacoes_sargentos = cenge_efetivo_organico_ausentes_sargentos - (cenge_indisponiveis_diligencias_sargentos + cenge_indisponiveis_doentes_conv_sargentos + cenge_indisponiveis_licenca_ferias_sargentos)

    cenge_indisponiveis_outras_situacoes_pracas = cenge_efetivo_organico_ausentes_pracas - (cenge_indisponiveis_diligencias_pracas + cenge_indisponiveis_doentes_conv_pracas + cenge_indisponiveis_licenca_ferias_pracas)

    cenge_indisponiveis_outras_situacoes_civis = cenge_efetivo_organico_ausentes_civis - (cenge_indisponiveis_diligencias_civis + cenge_indisponiveis_doentes_conv_civis + cenge_indisponiveis_licenca_ferias_civis)

    cenge_existencias_oficiais = (cenge_efetivo_organico_oficiais_masculinos + cenge_efetivo_organico_oficiais_femininos + cenge_efetivo_adido_oficiais) - (cenge_indisponiveis_diligencias_oficiais + cenge_indisponiveis_doentes_conv_oficiais + cenge_indisponiveis_licenca_ferias_oficiais + cenge_indisponiveis_outras_situacoes_oficiais)

    cenge_existencias_sargentos = (cenge_efetivo_organico_sargentos_masculinos + cenge_efetivo_organico_sargentos_femininos + cenge_efetivo_adido_sargentos) - (cenge_indisponiveis_diligencias_sargentos + cenge_indisponiveis_doentes_conv_sargentos + cenge_indisponiveis_licenca_ferias_sargentos + cenge_indisponiveis_outras_situacoes_sargentos)

    cenge_existencias_pracas = (cenge_efetivo_organico_pracas_masculinos + cenge_efetivo_organico_pracas_femininos + cenge_efetivo_adido_pracas) - (cenge_indisponiveis_diligencias_pracas + cenge_indisponiveis_doentes_conv_pracas + cenge_indisponiveis_licenca_ferias_pracas + cenge_indisponiveis_outras_situacoes_pracas)

    cenge_existencias_civis = (cenge_efetivo_organico_civis + cenge_efetivo_adido_civis) - (cenge_indisponiveis_diligencias_civis + cenge_indisponiveis_doentes_conv_civis + cenge_indisponiveis_licenca_ferias_civis + cenge_indisponiveis_outras_situacoes_civis)

    # CCS

    ccs_efetivo_organico_oficiais_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_efetivo_organico_oficiais_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_efetivo_organico_oficiais = ccs_efetivo_organico_oficiais_masculinos + ccs_efetivo_organico_oficiais_femininos

    ccs_efetivo_organico_sargentos_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_efetivo_organico_sargentos_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_efetivo_organico_sargentos = ccs_efetivo_organico_sargentos_masculinos + ccs_efetivo_organico_sargentos_femininos

    ccs_efetivo_organico_pracas_masculinos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Masculino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_efetivo_organico_pracas_femininos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada__genero__extenso="Feminino") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_efetivo_organico_pracas = ccs_efetivo_organico_pracas_masculinos + ccs_efetivo_organico_pracas_femininos

    ccs_efetivo_organico_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_efetivo_adido_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    ccs_efetivo_adido_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    ccs_efetivo_adido_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    ccs_efetivo_adido_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).count()

    ccs_sit_admin_colocado_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    ccs_sit_admin_colocado_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    ccs_sit_admin_colocado_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
        user__pessoa_vinculada_colocacao__agps__area="PORTO"))).count()

    ccs_sit_admin_deslocado_oficiais = ccs_efetivo_organico_oficiais - ccs_sit_admin_colocado_oficiais

    ccs_sit_admin_deslocado_sargentos = ccs_efetivo_organico_sargentos - ccs_sit_admin_colocado_sargentos

    ccs_sit_admin_deslocado_pracas = ccs_efetivo_organico_pracas - ccs_sit_admin_colocado_pracas

    ccs_indisponiveis_diligencias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    ccs_indisponiveis_diligencias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    ccs_indisponiveis_diligencias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    ccs_indisponiveis_diligencias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03"))).count()

    ccs_indisponiveis_doentes_conv_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    ccs_indisponiveis_doentes_conv_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    ccs_indisponiveis_doentes_conv_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    ccs_indisponiveis_doentes_conv_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)).count()

    ccs_indisponiveis_licenca_ferias_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    ccs_indisponiveis_licenca_ferias_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    ccs_indisponiveis_licenca_ferias_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    ccs_indisponiveis_licenca_ferias_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    ccs_efetivo_organico_ausentes_oficiais = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    ccs_efetivo_organico_ausentes_sargentos = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    ccs_efetivo_organico_ausentes_pracas = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    ccs_efetivo_organico_ausentes_civis = PessoaVinculada.objects.filter(Q(
        user__pessoa_vinculada__conta_administrativa=False) & Q(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
        user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
        user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
        user__pessoa_vinculada_situacao_diaria_individual__anulado=False)).count()

    ccs_indisponiveis_outras_situacoes_oficiais = ccs_efetivo_organico_ausentes_oficiais - (ccs_indisponiveis_diligencias_oficiais + ccs_indisponiveis_doentes_conv_oficiais + ccs_indisponiveis_licenca_ferias_oficiais)

    ccs_indisponiveis_outras_situacoes_sargentos = ccs_efetivo_organico_ausentes_sargentos - (ccs_indisponiveis_diligencias_sargentos + ccs_indisponiveis_doentes_conv_sargentos + ccs_indisponiveis_licenca_ferias_sargentos)

    ccs_indisponiveis_outras_situacoes_pracas = ccs_efetivo_organico_ausentes_pracas - (ccs_indisponiveis_diligencias_pracas + ccs_indisponiveis_doentes_conv_pracas + ccs_indisponiveis_licenca_ferias_pracas)

    ccs_indisponiveis_outras_situacoes_civis = ccs_efetivo_organico_ausentes_civis - (ccs_indisponiveis_diligencias_civis + ccs_indisponiveis_doentes_conv_civis + ccs_indisponiveis_licenca_ferias_civis)

    ccs_existencias_oficiais = (ccs_efetivo_organico_oficiais_masculinos + ccs_efetivo_organico_oficiais_femininos + ccs_efetivo_adido_oficiais) - (ccs_indisponiveis_diligencias_oficiais + ccs_indisponiveis_doentes_conv_oficiais + ccs_indisponiveis_licenca_ferias_oficiais + ccs_indisponiveis_outras_situacoes_oficiais)

    ccs_existencias_sargentos = (ccs_efetivo_organico_sargentos_masculinos + ccs_efetivo_organico_sargentos_femininos + ccs_efetivo_adido_sargentos) - (ccs_indisponiveis_diligencias_sargentos + ccs_indisponiveis_doentes_conv_sargentos + ccs_indisponiveis_licenca_ferias_sargentos + ccs_indisponiveis_outras_situacoes_sargentos)

    ccs_existencias_pracas = (ccs_efetivo_organico_pracas_masculinos + ccs_efetivo_organico_pracas_femininos + ccs_efetivo_adido_pracas) - (ccs_indisponiveis_diligencias_pracas + ccs_indisponiveis_doentes_conv_pracas + ccs_indisponiveis_licenca_ferias_pracas + ccs_indisponiveis_outras_situacoes_pracas)

    ccs_existencias_civis = (ccs_efetivo_organico_civis + ccs_efetivo_adido_civis) - (ccs_indisponiveis_diligencias_civis + ccs_indisponiveis_doentes_conv_civis + ccs_indisponiveis_licenca_ferias_civis + ccs_indisponiveis_outras_situacoes_civis)

    ccs_geral_soma_efetivo_organico_oficiais_masculinos = cmd_sec_cmd_efetivo_organico_oficiais_masculinos + cenge_efetivo_organico_oficiais_masculinos + ccs_efetivo_organico_oficiais_masculinos
    ccs_geral_soma_efetivo_organico_oficiais_femininos = cmd_sec_cmd_efetivo_organico_oficiais_femininos + cenge_efetivo_organico_oficiais_femininos + ccs_efetivo_organico_oficiais_femininos
    ccs_geral_soma_efetivo_organico_sargentos_masculinos = cmd_sec_cmd_efetivo_organico_sargentos_masculinos + cenge_efetivo_organico_sargentos_masculinos + ccs_efetivo_organico_sargentos_masculinos
    ccs_geral_soma_efetivo_organico_sargentos_femininos = cmd_sec_cmd_efetivo_organico_sargentos_femininos + cenge_efetivo_organico_sargentos_femininos + ccs_efetivo_organico_sargentos_femininos
    ccs_geral_soma_efetivo_organico_pracas_masculinos = cmd_sec_cmd_efetivo_organico_pracas_masculinos + cenge_efetivo_organico_pracas_masculinos + ccs_efetivo_organico_pracas_masculinos
    ccs_geral_soma_efetivo_organico_pracas_femininos = cmd_sec_cmd_efetivo_organico_pracas_femininos + cenge_efetivo_organico_pracas_femininos + ccs_efetivo_organico_pracas_femininos
    ccs_geral_soma_efetivo_organico_civis = cmd_sec_cmd_efetivo_organico_civis + cenge_efetivo_organico_civis + ccs_efetivo_organico_civis

    ccs_geral_soma_efetivo_adido_oficiais = cmd_sec_cmd_efetivo_adido_oficiais + cenge_efetivo_adido_oficiais + ccs_efetivo_adido_oficiais
    ccs_geral_soma_efetivo_adido_sargentos = cmd_sec_cmd_efetivo_adido_sargentos + cenge_efetivo_adido_sargentos + ccs_efetivo_adido_sargentos
    ccs_geral_soma_efetivo_adido_pracas = cmd_sec_cmd_efetivo_adido_pracas + cenge_efetivo_adido_pracas + ccs_efetivo_adido_pracas
    ccs_geral_soma_efetivo_adido_civis = cmd_sec_cmd_efetivo_adido_civis + cenge_efetivo_adido_civis + ccs_efetivo_adido_civis

    ccs_geral_soma_sit_admin_colocado_oficiais = cmd_sec_cmd_sit_admin_colocado_oficiais + cenge_sit_admin_colocado_oficiais + ccs_sit_admin_colocado_oficiais
    ccs_geral_soma_sit_admin_colocado_sargentos = cmd_sec_cmd_sit_admin_colocado_sargentos + cenge_sit_admin_colocado_sargentos + ccs_sit_admin_colocado_sargentos
    ccs_geral_soma_sit_admin_colocado_pracas = cmd_sec_cmd_sit_admin_colocado_pracas + cenge_sit_admin_colocado_pracas + ccs_sit_admin_colocado_pracas

    ccs_geral_soma_sit_admin_deslocado_oficiais = cmd_sec_cmd_sit_admin_deslocado_oficiais + cenge_sit_admin_deslocado_oficiais + ccs_sit_admin_deslocado_oficiais
    ccs_geral_soma_sit_admin_deslocado_sargentos = cmd_sec_cmd_sit_admin_deslocado_sargentos + cenge_sit_admin_deslocado_sargentos + ccs_sit_admin_deslocado_sargentos
    ccs_geral_soma_sit_admin_deslocado_pracas = cmd_sec_cmd_sit_admin_deslocado_pracas + cenge_sit_admin_deslocado_pracas + ccs_sit_admin_deslocado_pracas

    ccs_geral_soma_indisponiveis_diligencias_oficiais = cmd_sec_cmd_indisponiveis_diligencias_oficiais + cenge_indisponiveis_diligencias_oficiais + ccs_indisponiveis_diligencias_oficiais
    ccs_geral_soma_indisponiveis_diligencias_sargentos = cmd_sec_cmd_indisponiveis_diligencias_sargentos + cenge_indisponiveis_diligencias_sargentos + ccs_indisponiveis_diligencias_sargentos
    ccs_geral_soma_indisponiveis_diligencias_pracas = cmd_sec_cmd_indisponiveis_diligencias_pracas + cenge_indisponiveis_diligencias_pracas + ccs_indisponiveis_diligencias_pracas
    ccs_geral_soma_indisponiveis_diligencias_civis = cmd_sec_cmd_indisponiveis_diligencias_civis + cenge_indisponiveis_diligencias_civis + ccs_indisponiveis_diligencias_civis

    ccs_geral_soma_indisponiveis_doentes_conv_oficiais = cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + cenge_indisponiveis_doentes_conv_oficiais + ccs_indisponiveis_doentes_conv_oficiais
    ccs_geral_soma_indisponiveis_doentes_conv_sargentos = cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + cenge_indisponiveis_doentes_conv_sargentos + ccs_indisponiveis_doentes_conv_sargentos
    ccs_geral_soma_indisponiveis_doentes_conv_pracas = cmd_sec_cmd_indisponiveis_doentes_conv_pracas + cenge_indisponiveis_doentes_conv_pracas + ccs_indisponiveis_doentes_conv_pracas
    ccs_geral_soma_indisponiveis_doentes_conv_civis = cmd_sec_cmd_indisponiveis_doentes_conv_civis + cenge_indisponiveis_doentes_conv_civis + ccs_indisponiveis_doentes_conv_civis

    ccs_geral_soma_indisponiveis_licenca_ferias_oficiais = cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + cenge_indisponiveis_licenca_ferias_oficiais + ccs_indisponiveis_licenca_ferias_oficiais
    ccs_geral_soma_indisponiveis_licenca_ferias_sargentos = cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + cenge_indisponiveis_licenca_ferias_sargentos + ccs_indisponiveis_licenca_ferias_sargentos
    ccs_geral_soma_indisponiveis_licenca_ferias_pracas = cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + cenge_indisponiveis_licenca_ferias_pracas + ccs_indisponiveis_licenca_ferias_pracas
    ccs_geral_soma_indisponiveis_licenca_ferias_civis = cmd_sec_cmd_indisponiveis_licenca_ferias_civis + cenge_indisponiveis_licenca_ferias_civis + ccs_indisponiveis_licenca_ferias_civis

    ccs_geral_soma_indisponiveis_outras_situacoes_oficiais = cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais + cenge_indisponiveis_outras_situacoes_oficiais + ccs_indisponiveis_outras_situacoes_oficiais
    ccs_geral_soma_indisponiveis_outras_situacoes_sargentos = cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos + cenge_indisponiveis_outras_situacoes_sargentos + ccs_indisponiveis_outras_situacoes_sargentos
    ccs_geral_soma_indisponiveis_outras_situacoes_pracas = cmd_sec_cmd_indisponiveis_outras_situacoes_pracas + cenge_indisponiveis_outras_situacoes_pracas + ccs_indisponiveis_outras_situacoes_pracas
    ccs_geral_soma_indisponiveis_outras_situacoes_civis = cmd_sec_cmd_indisponiveis_outras_situacoes_civis + cenge_indisponiveis_outras_situacoes_civis + ccs_indisponiveis_outras_situacoes_civis

    ccs_geral_soma_existencias_oficiais = cmd_sec_cmd_existencias_oficiais + cenge_existencias_oficiais + ccs_existencias_oficiais
    ccs_geral_soma_existencias_sargentos = cmd_sec_cmd_existencias_sargentos + cenge_existencias_sargentos + ccs_existencias_sargentos
    ccs_geral_soma_existencias_pracas = cmd_sec_cmd_existencias_pracas + cenge_existencias_pracas + ccs_existencias_pracas
    ccs_geral_soma_existencias_civis = cmd_sec_cmd_existencias_civis + cenge_existencias_civis + ccs_existencias_civis

    ccs_geral_soma_efetivo_organico = ccs_geral_soma_efetivo_organico_oficiais_masculinos + ccs_geral_soma_efetivo_organico_oficiais_femininos + ccs_geral_soma_efetivo_organico_sargentos_masculinos + ccs_geral_soma_efetivo_organico_sargentos_femininos + ccs_geral_soma_efetivo_organico_pracas_masculinos + ccs_geral_soma_efetivo_organico_pracas_femininos + ccs_geral_soma_efetivo_organico_civis
    ccs_geral_soma_efetivo_adido = ccs_geral_soma_efetivo_adido_oficiais + ccs_geral_soma_efetivo_adido_sargentos + ccs_geral_soma_efetivo_adido_pracas + ccs_geral_soma_efetivo_adido_civis
    ccs_geral_soma_sit_admin_colocado = ccs_geral_soma_sit_admin_colocado_oficiais + ccs_geral_soma_sit_admin_colocado_sargentos + ccs_geral_soma_sit_admin_colocado_pracas
    ccs_geral_soma_sit_admin_deslocado = ccs_geral_soma_sit_admin_deslocado_oficiais + ccs_geral_soma_sit_admin_deslocado_sargentos + ccs_geral_soma_sit_admin_deslocado_pracas
    ccs_geral_soma_indisponiveis_diligencias = ccs_geral_soma_indisponiveis_diligencias_oficiais + ccs_geral_soma_indisponiveis_diligencias_sargentos + ccs_geral_soma_indisponiveis_diligencias_pracas + ccs_geral_soma_indisponiveis_diligencias_civis
    ccs_geral_soma_indisponiveis_doentes_conv = ccs_geral_soma_indisponiveis_doentes_conv_oficiais + ccs_geral_soma_indisponiveis_doentes_conv_sargentos + ccs_geral_soma_indisponiveis_doentes_conv_pracas + ccs_geral_soma_indisponiveis_doentes_conv_civis
    ccs_geral_soma_indisponiveis_licenca_ferias = ccs_geral_soma_indisponiveis_licenca_ferias_oficiais + ccs_geral_soma_indisponiveis_licenca_ferias_sargentos + ccs_geral_soma_indisponiveis_licenca_ferias_pracas + ccs_geral_soma_indisponiveis_licenca_ferias_civis
    ccs_geral_soma_indisponiveis_outras_situacoes = ccs_geral_soma_indisponiveis_outras_situacoes_oficiais + ccs_geral_soma_indisponiveis_outras_situacoes_sargentos + ccs_geral_soma_indisponiveis_outras_situacoes_pracas + ccs_geral_soma_indisponiveis_outras_situacoes_civis
    ccs_geral_soma_existencias = ccs_geral_soma_existencias_oficiais + ccs_geral_soma_existencias_sargentos + ccs_geral_soma_existencias_pracas + ccs_geral_soma_existencias_civis

    # RTm - TOTAL

    rtm_geral_soma_efetivo_organico_oficiais_masculinos = btm_geral_soma_efetivo_organico_oficiais_masculinos + compge_geral_soma_efetivo_organico_oficiais_masculinos + ccs_geral_soma_efetivo_organico_oficiais_masculinos
    rtm_geral_soma_efetivo_organico_oficiais_femininos = btm_geral_soma_efetivo_organico_oficiais_femininos + compge_geral_soma_efetivo_organico_oficiais_femininos + ccs_geral_soma_efetivo_organico_oficiais_femininos
    rtm_geral_soma_efetivo_organico_sargentos_masculinos = btm_geral_soma_efetivo_organico_sargentos_masculinos + compge_geral_soma_efetivo_organico_sargentos_masculinos + ccs_geral_soma_efetivo_organico_sargentos_masculinos
    rtm_geral_soma_efetivo_organico_sargentos_femininos = btm_geral_soma_efetivo_organico_sargentos_femininos + compge_geral_soma_efetivo_organico_sargentos_femininos + ccs_geral_soma_efetivo_organico_sargentos_femininos
    rtm_geral_soma_efetivo_organico_pracas_masculinos = btm_geral_soma_efetivo_organico_pracas_masculinos + compge_geral_soma_efetivo_organico_pracas_masculinos + ccs_geral_soma_efetivo_organico_pracas_masculinos
    rtm_geral_soma_efetivo_organico_pracas_femininos = btm_geral_soma_efetivo_organico_pracas_femininos + compge_geral_soma_efetivo_organico_pracas_femininos + ccs_geral_soma_efetivo_organico_pracas_femininos
    rtm_geral_soma_efetivo_organico_civis = btm_geral_soma_efetivo_organico_civis + compge_geral_soma_efetivo_organico_civis + ccs_geral_soma_efetivo_organico_civis

    rtm_geral_soma_efetivo_adido_oficiais = btm_geral_soma_efetivo_adido_oficiais + compge_geral_soma_efetivo_adido_oficiais + ccs_geral_soma_efetivo_adido_oficiais
    rtm_geral_soma_efetivo_adido_sargentos = btm_geral_soma_efetivo_adido_sargentos + compge_geral_soma_efetivo_adido_sargentos + ccs_geral_soma_efetivo_adido_sargentos
    rtm_geral_soma_efetivo_adido_pracas = btm_geral_soma_efetivo_adido_pracas + compge_geral_soma_efetivo_adido_pracas + ccs_geral_soma_efetivo_adido_pracas
    rtm_geral_soma_efetivo_adido_civis = btm_geral_soma_efetivo_adido_civis + compge_geral_soma_efetivo_adido_civis + ccs_geral_soma_efetivo_adido_civis

    rtm_geral_soma_sit_admin_colocado_oficiais = btm_geral_soma_sit_admin_colocado_oficiais + compge_geral_soma_sit_admin_colocado_oficiais + ccs_geral_soma_sit_admin_colocado_oficiais
    rtm_geral_soma_sit_admin_colocado_sargentos = btm_geral_soma_sit_admin_colocado_sargentos + compge_geral_soma_sit_admin_colocado_sargentos + ccs_geral_soma_sit_admin_colocado_sargentos
    rtm_geral_soma_sit_admin_colocado_pracas = btm_geral_soma_sit_admin_colocado_pracas + compge_geral_soma_sit_admin_colocado_pracas + ccs_geral_soma_sit_admin_colocado_pracas

    rtm_geral_soma_sit_admin_deslocado_oficiais = btm_geral_soma_sit_admin_deslocado_oficiais + compge_geral_soma_sit_admin_deslocado_oficiais + ccs_geral_soma_sit_admin_deslocado_oficiais
    rtm_geral_soma_sit_admin_deslocado_sargentos = btm_geral_soma_sit_admin_deslocado_sargentos + compge_geral_soma_sit_admin_deslocado_sargentos + ccs_geral_soma_sit_admin_deslocado_sargentos
    rtm_geral_soma_sit_admin_deslocado_pracas = btm_geral_soma_sit_admin_deslocado_pracas + compge_geral_soma_sit_admin_deslocado_pracas + ccs_geral_soma_sit_admin_deslocado_pracas

    rtm_geral_soma_indisponiveis_diligencias_oficiais = btm_geral_soma_indisponiveis_diligencias_oficiais + compge_geral_soma_indisponiveis_diligencias_oficiais + ccs_geral_soma_indisponiveis_diligencias_oficiais
    rtm_geral_soma_indisponiveis_diligencias_sargentos = btm_geral_soma_indisponiveis_diligencias_sargentos + compge_geral_soma_indisponiveis_diligencias_sargentos + ccs_geral_soma_indisponiveis_diligencias_sargentos
    rtm_geral_soma_indisponiveis_diligencias_pracas = btm_geral_soma_indisponiveis_diligencias_pracas + compge_geral_soma_indisponiveis_diligencias_pracas + ccs_geral_soma_indisponiveis_diligencias_pracas
    rtm_geral_soma_indisponiveis_diligencias_civis = btm_geral_soma_indisponiveis_diligencias_civis + compge_geral_soma_indisponiveis_diligencias_civis + ccs_geral_soma_indisponiveis_diligencias_civis

    rtm_geral_soma_indisponiveis_doentes_conv_oficiais = btm_geral_soma_indisponiveis_doentes_conv_oficiais + compge_geral_soma_indisponiveis_doentes_conv_oficiais + ccs_geral_soma_indisponiveis_doentes_conv_oficiais
    rtm_geral_soma_indisponiveis_doentes_conv_sargentos = btm_geral_soma_indisponiveis_doentes_conv_sargentos + compge_geral_soma_indisponiveis_doentes_conv_sargentos + ccs_geral_soma_indisponiveis_doentes_conv_sargentos
    rtm_geral_soma_indisponiveis_doentes_conv_pracas = btm_geral_soma_indisponiveis_doentes_conv_pracas + compge_geral_soma_indisponiveis_doentes_conv_pracas + ccs_geral_soma_indisponiveis_doentes_conv_pracas
    rtm_geral_soma_indisponiveis_doentes_conv_civis = btm_geral_soma_indisponiveis_doentes_conv_civis + compge_geral_soma_indisponiveis_doentes_conv_civis + ccs_geral_soma_indisponiveis_doentes_conv_civis

    rtm_geral_soma_indisponiveis_licenca_ferias_oficiais = btm_geral_soma_indisponiveis_licenca_ferias_oficiais + compge_geral_soma_indisponiveis_licenca_ferias_oficiais + ccs_geral_soma_indisponiveis_licenca_ferias_oficiais
    rtm_geral_soma_indisponiveis_licenca_ferias_sargentos = btm_geral_soma_indisponiveis_licenca_ferias_sargentos + compge_geral_soma_indisponiveis_licenca_ferias_sargentos + ccs_geral_soma_indisponiveis_licenca_ferias_sargentos
    rtm_geral_soma_indisponiveis_licenca_ferias_pracas = btm_geral_soma_indisponiveis_licenca_ferias_pracas + compge_geral_soma_indisponiveis_licenca_ferias_pracas + ccs_geral_soma_indisponiveis_licenca_ferias_pracas
    rtm_geral_soma_indisponiveis_licenca_ferias_civis = btm_geral_soma_indisponiveis_licenca_ferias_civis + compge_geral_soma_indisponiveis_licenca_ferias_civis + ccs_geral_soma_indisponiveis_licenca_ferias_civis

    rtm_geral_soma_indisponiveis_outras_situacoes_oficiais = btm_geral_soma_indisponiveis_outras_situacoes_oficiais + compge_geral_soma_indisponiveis_outras_situacoes_oficiais + ccs_geral_soma_indisponiveis_outras_situacoes_oficiais
    rtm_geral_soma_indisponiveis_outras_situacoes_sargentos = btm_geral_soma_indisponiveis_outras_situacoes_sargentos + compge_geral_soma_indisponiveis_outras_situacoes_sargentos + ccs_geral_soma_indisponiveis_outras_situacoes_sargentos
    rtm_geral_soma_indisponiveis_outras_situacoes_pracas = btm_geral_soma_indisponiveis_outras_situacoes_pracas + compge_geral_soma_indisponiveis_outras_situacoes_pracas + ccs_geral_soma_indisponiveis_outras_situacoes_pracas
    rtm_geral_soma_indisponiveis_outras_situacoes_civis = btm_geral_soma_indisponiveis_outras_situacoes_civis + compge_geral_soma_indisponiveis_outras_situacoes_civis + ccs_geral_soma_indisponiveis_outras_situacoes_civis

    rtm_geral_soma_existencias_oficiais = btm_geral_soma_existencias_oficiais + compge_geral_soma_existencias_oficiais + ccs_geral_soma_existencias_oficiais
    rtm_geral_soma_existencias_sargentos = btm_geral_soma_existencias_sargentos + compge_geral_soma_existencias_sargentos + ccs_geral_soma_existencias_sargentos
    rtm_geral_soma_existencias_pracas = btm_geral_soma_existencias_pracas + compge_geral_soma_existencias_pracas + ccs_geral_soma_existencias_pracas
    rtm_geral_soma_existencias_civis = btm_geral_soma_existencias_civis + compge_geral_soma_existencias_civis + ccs_geral_soma_existencias_civis

    rtm_geral_soma_efetivo_organico = rtm_geral_soma_efetivo_organico_oficiais_masculinos + rtm_geral_soma_efetivo_organico_oficiais_femininos + rtm_geral_soma_efetivo_organico_sargentos_masculinos + rtm_geral_soma_efetivo_organico_sargentos_femininos + rtm_geral_soma_efetivo_organico_pracas_masculinos + rtm_geral_soma_efetivo_organico_pracas_femininos + rtm_geral_soma_efetivo_organico_civis
    rtm_geral_soma_efetivo_adido = rtm_geral_soma_efetivo_adido_oficiais + rtm_geral_soma_efetivo_adido_sargentos + rtm_geral_soma_efetivo_adido_pracas + rtm_geral_soma_efetivo_adido_civis
    rtm_geral_soma_sit_admin_colocado = rtm_geral_soma_sit_admin_colocado_oficiais + rtm_geral_soma_sit_admin_colocado_sargentos + rtm_geral_soma_sit_admin_colocado_pracas
    rtm_geral_soma_sit_admin_deslocado = rtm_geral_soma_sit_admin_deslocado_oficiais + rtm_geral_soma_sit_admin_deslocado_sargentos + rtm_geral_soma_sit_admin_deslocado_pracas
    rtm_geral_soma_indisponiveis_diligencias = rtm_geral_soma_indisponiveis_diligencias_oficiais + rtm_geral_soma_indisponiveis_diligencias_sargentos + rtm_geral_soma_indisponiveis_diligencias_pracas + rtm_geral_soma_indisponiveis_diligencias_civis
    rtm_geral_soma_indisponiveis_doentes_conv = rtm_geral_soma_indisponiveis_doentes_conv_oficiais + rtm_geral_soma_indisponiveis_doentes_conv_sargentos + rtm_geral_soma_indisponiveis_doentes_conv_pracas + rtm_geral_soma_indisponiveis_doentes_conv_civis
    rtm_geral_soma_indisponiveis_licenca_ferias = rtm_geral_soma_indisponiveis_licenca_ferias_oficiais + rtm_geral_soma_indisponiveis_licenca_ferias_sargentos + rtm_geral_soma_indisponiveis_licenca_ferias_pracas + rtm_geral_soma_indisponiveis_licenca_ferias_civis
    rtm_geral_soma_indisponiveis_outras_situacoes = rtm_geral_soma_indisponiveis_outras_situacoes_oficiais + rtm_geral_soma_indisponiveis_outras_situacoes_sargentos + rtm_geral_soma_indisponiveis_outras_situacoes_pracas + rtm_geral_soma_indisponiveis_outras_situacoes_civis
    rtm_geral_soma_existencias = rtm_geral_soma_existencias_oficiais + rtm_geral_soma_existencias_sargentos + rtm_geral_soma_existencias_pracas + rtm_geral_soma_existencias_civis

    btm_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_nr_oficiais_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_nr_sargentos_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_nr_pracas_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ccs_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctm_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_ctmap_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_cmd_sec_cmd_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelap_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_med_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    compge_pelge_lig_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cmd_sec_cmd_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    cenge_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    ccs_nr_civis_efetivos_servico_interno = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")).count()

    btm_cmd_sec_cmd_disponiveis_oficiais = btm_cmd_sec_cmd_existencias_oficiais - btm_cmd_sec_cmd_efetivo_adido_oficiais - btm_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio - btm_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno
    btm_cmd_sec_cmd_disponiveis_sargentos = btm_cmd_sec_cmd_existencias_sargentos - btm_cmd_sec_cmd_efetivo_adido_sargentos - btm_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio - btm_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno
    btm_cmd_sec_cmd_disponiveis_pracas = btm_cmd_sec_cmd_existencias_pracas - btm_cmd_sec_cmd_efetivo_adido_pracas - btm_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio - btm_cmd_sec_cmd_nr_pracas_efetivos_servico_interno
    btm_cmd_sec_cmd_disponiveis_civis = btm_cmd_sec_cmd_existencias_civis - btm_cmd_sec_cmd_efetivo_adido_civis - btm_cmd_sec_cmd_nr_civis_efetivos_curso_estagio - btm_cmd_sec_cmd_nr_civis_efetivos_servico_interno

    btm_ccs_disponiveis_oficiais = btm_ccs_existencias_oficiais - btm_ccs_efetivo_adido_oficiais - btm_ccs_nr_oficiais_efetivos_curso_estagio - btm_ccs_nr_oficiais_efetivos_servico_interno
    btm_ccs_disponiveis_sargentos = btm_ccs_existencias_sargentos - btm_ccs_efetivo_adido_sargentos - btm_ccs_nr_sargentos_efetivos_curso_estagio - btm_ccs_nr_sargentos_efetivos_servico_interno
    btm_ccs_disponiveis_pracas = btm_ccs_existencias_pracas - btm_ccs_efetivo_adido_pracas - btm_ccs_nr_pracas_efetivos_curso_estagio - btm_ccs_nr_pracas_efetivos_servico_interno
    btm_ccs_disponiveis_civis = btm_ccs_existencias_civis - btm_ccs_efetivo_adido_civis - btm_ccs_nr_civis_efetivos_curso_estagio - btm_ccs_nr_civis_efetivos_servico_interno

    btm_ctm_disponiveis_oficiais = btm_ctm_existencias_oficiais - btm_ctm_efetivo_adido_oficiais - btm_ctm_nr_oficiais_efetivos_curso_estagio - btm_ctm_nr_oficiais_efetivos_servico_interno
    btm_ctm_disponiveis_sargentos = btm_ctm_existencias_sargentos - btm_ctm_efetivo_adido_sargentos - btm_ctm_nr_sargentos_efetivos_curso_estagio - btm_ctm_nr_sargentos_efetivos_servico_interno
    btm_ctm_disponiveis_pracas = btm_ctm_existencias_pracas - btm_ctm_efetivo_adido_pracas - btm_ctm_nr_pracas_efetivos_curso_estagio - btm_ctm_nr_pracas_efetivos_servico_interno
    btm_ctm_disponiveis_civis = btm_ctm_existencias_civis - btm_ctm_efetivo_adido_civis - btm_ctm_nr_civis_efetivos_curso_estagio - btm_ctm_nr_civis_efetivos_servico_interno

    btm_ctmap_disponiveis_oficiais = btm_ctmap_existencias_oficiais - btm_ctmap_efetivo_adido_oficiais - btm_ctmap_nr_oficiais_efetivos_curso_estagio - btm_ctmap_nr_oficiais_efetivos_servico_interno
    btm_ctmap_disponiveis_sargentos = btm_ctmap_existencias_sargentos - btm_ctmap_efetivo_adido_sargentos - btm_ctmap_nr_sargentos_efetivos_curso_estagio - btm_ctmap_nr_sargentos_efetivos_servico_interno
    btm_ctmap_disponiveis_pracas = btm_ctmap_existencias_pracas - btm_ctmap_efetivo_adido_pracas - btm_ctmap_nr_pracas_efetivos_curso_estagio - btm_ctmap_nr_pracas_efetivos_servico_interno
    btm_ctmap_disponiveis_civis = btm_ctmap_existencias_civis - btm_ctmap_efetivo_adido_civis - btm_ctmap_nr_civis_efetivos_curso_estagio - btm_ctmap_nr_civis_efetivos_servico_interno

    compge_cmd_sec_cmd_disponiveis_oficiais = compge_cmd_sec_cmd_existencias_oficiais - compge_cmd_sec_cmd_efetivo_adido_oficiais - compge_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio - compge_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno
    compge_cmd_sec_cmd_disponiveis_sargentos = compge_cmd_sec_cmd_existencias_sargentos - compge_cmd_sec_cmd_efetivo_adido_sargentos - compge_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio - compge_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno
    compge_cmd_sec_cmd_disponiveis_pracas = compge_cmd_sec_cmd_existencias_pracas - compge_cmd_sec_cmd_efetivo_adido_pracas - compge_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio - compge_cmd_sec_cmd_nr_pracas_efetivos_servico_interno
    compge_cmd_sec_cmd_disponiveis_civis = compge_cmd_sec_cmd_existencias_civis - compge_cmd_sec_cmd_efetivo_adido_civis - compge_cmd_sec_cmd_nr_civis_efetivos_curso_estagio - compge_cmd_sec_cmd_nr_civis_efetivos_servico_interno

    compge_pelap_disponiveis_oficiais = compge_pelap_existencias_oficiais - compge_pelap_efetivo_adido_oficiais - compge_pelap_nr_oficiais_efetivos_curso_estagio - compge_pelap_nr_oficiais_efetivos_servico_interno
    compge_pelap_disponiveis_sargentos = compge_pelap_existencias_sargentos - compge_pelap_efetivo_adido_sargentos - compge_pelap_nr_sargentos_efetivos_curso_estagio - compge_pelap_nr_sargentos_efetivos_servico_interno
    compge_pelap_disponiveis_pracas = compge_pelap_existencias_pracas - compge_pelap_efetivo_adido_pracas - compge_pelap_nr_pracas_efetivos_curso_estagio - compge_pelap_nr_pracas_efetivos_servico_interno
    compge_pelap_disponiveis_civis = compge_pelap_existencias_civis - compge_pelap_efetivo_adido_civis - compge_pelap_nr_civis_efetivos_curso_estagio - compge_pelap_nr_civis_efetivos_servico_interno

    compge_pelge_med_disponiveis_oficiais = compge_pelge_med_existencias_oficiais - compge_pelge_med_efetivo_adido_oficiais - compge_pelge_med_nr_oficiais_efetivos_curso_estagio - compge_pelge_med_nr_oficiais_efetivos_servico_interno
    compge_pelge_med_disponiveis_sargentos = compge_pelge_med_existencias_sargentos - compge_pelge_med_efetivo_adido_sargentos - compge_pelge_med_nr_sargentos_efetivos_curso_estagio - compge_pelge_med_nr_sargentos_efetivos_servico_interno
    compge_pelge_med_disponiveis_pracas = compge_pelge_med_existencias_pracas - compge_pelge_med_efetivo_adido_pracas - compge_pelge_med_nr_pracas_efetivos_curso_estagio - compge_pelge_med_nr_pracas_efetivos_servico_interno
    compge_pelge_med_disponiveis_civis = compge_pelge_med_existencias_civis - compge_pelge_med_efetivo_adido_civis - compge_pelge_med_nr_civis_efetivos_curso_estagio - compge_pelge_med_nr_civis_efetivos_servico_interno

    compge_pelge_lig_disponiveis_oficiais = compge_pelge_lig_existencias_oficiais - compge_pelge_lig_efetivo_adido_oficiais - compge_pelge_lig_nr_oficiais_efetivos_curso_estagio - compge_pelge_lig_nr_oficiais_efetivos_servico_interno
    compge_pelge_lig_disponiveis_sargentos = compge_pelge_lig_existencias_sargentos - compge_pelge_lig_efetivo_adido_sargentos - compge_pelge_lig_nr_sargentos_efetivos_curso_estagio - compge_pelge_lig_nr_sargentos_efetivos_servico_interno
    compge_pelge_lig_disponiveis_pracas = compge_pelge_lig_existencias_pracas - compge_pelge_lig_efetivo_adido_pracas - compge_pelge_lig_nr_pracas_efetivos_curso_estagio - compge_pelge_lig_nr_pracas_efetivos_servico_interno
    compge_pelge_lig_disponiveis_civis = compge_pelge_lig_existencias_civis - compge_pelge_lig_efetivo_adido_civis - compge_pelge_lig_nr_civis_efetivos_curso_estagio - compge_pelge_lig_nr_civis_efetivos_servico_interno

    cmd_sec_cmd_disponiveis_oficiais = cmd_sec_cmd_existencias_oficiais - cmd_sec_cmd_efetivo_adido_oficiais - cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio - cmd_sec_cmd_nr_oficiais_efetivos_servico_interno
    cmd_sec_cmd_disponiveis_sargentos = cmd_sec_cmd_existencias_sargentos - cmd_sec_cmd_efetivo_adido_sargentos - cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio - cmd_sec_cmd_nr_sargentos_efetivos_servico_interno
    cmd_sec_cmd_disponiveis_pracas = cmd_sec_cmd_existencias_pracas - cmd_sec_cmd_efetivo_adido_pracas - cmd_sec_cmd_nr_pracas_efetivos_curso_estagio - cmd_sec_cmd_nr_pracas_efetivos_servico_interno
    cmd_sec_cmd_disponiveis_civis = cmd_sec_cmd_existencias_civis - cmd_sec_cmd_efetivo_adido_civis - cmd_sec_cmd_nr_civis_efetivos_curso_estagio - cmd_sec_cmd_nr_civis_efetivos_servico_interno

    cenge_disponiveis_oficiais = cenge_existencias_oficiais - cenge_efetivo_adido_oficiais - cenge_nr_oficiais_efetivos_curso_estagio - cenge_nr_oficiais_efetivos_servico_interno
    cenge_disponiveis_sargentos = cenge_existencias_sargentos - cenge_efetivo_adido_sargentos - cenge_nr_sargentos_efetivos_curso_estagio - cenge_nr_sargentos_efetivos_servico_interno
    cenge_disponiveis_pracas = cenge_existencias_pracas - cenge_efetivo_adido_pracas - cenge_nr_pracas_efetivos_curso_estagio - cenge_nr_pracas_efetivos_servico_interno
    cenge_disponiveis_civis = cenge_existencias_civis - cenge_efetivo_adido_civis - cenge_nr_civis_efetivos_curso_estagio - cenge_nr_civis_efetivos_servico_interno

    ccs_disponiveis_oficiais = ccs_existencias_oficiais - ccs_efetivo_adido_oficiais - ccs_nr_oficiais_efetivos_curso_estagio - ccs_nr_oficiais_efetivos_servico_interno
    ccs_disponiveis_sargentos = ccs_existencias_sargentos - ccs_efetivo_adido_sargentos - ccs_nr_sargentos_efetivos_curso_estagio - ccs_nr_sargentos_efetivos_servico_interno
    ccs_disponiveis_pracas = ccs_existencias_pracas - ccs_efetivo_adido_pracas - ccs_nr_pracas_efetivos_curso_estagio - ccs_nr_pracas_efetivos_servico_interno
    ccs_disponiveis_civis = ccs_existencias_civis - ccs_efetivo_adido_civis - ccs_nr_civis_efetivos_curso_estagio - ccs_nr_civis_efetivos_servico_interno

    data_mdu = data_convertida.date()

    context = {
        'funcoes_organicas': funcoes_organicas,

        # RTm

        'rtm_geral_soma_efetivo_organico_oficiais_masculinos': rtm_geral_soma_efetivo_organico_oficiais_masculinos,
        'rtm_geral_soma_efetivo_organico_oficiais_femininos': rtm_geral_soma_efetivo_organico_oficiais_femininos,
        'rtm_geral_soma_efetivo_organico_sargentos_masculinos': rtm_geral_soma_efetivo_organico_sargentos_masculinos,
        'rtm_geral_soma_efetivo_organico_sargentos_femininos': rtm_geral_soma_efetivo_organico_sargentos_femininos,
        'rtm_geral_soma_efetivo_organico_pracas_masculinos': rtm_geral_soma_efetivo_organico_pracas_masculinos,
        'rtm_geral_soma_efetivo_organico_pracas_femininos': rtm_geral_soma_efetivo_organico_pracas_femininos,
        'rtm_geral_soma_efetivo_organico_civis': rtm_geral_soma_efetivo_organico_civis,

        'rtm_geral_soma_efetivo_adido_oficiais': rtm_geral_soma_efetivo_adido_oficiais,
        'rtm_geral_soma_efetivo_adido_sargentos': rtm_geral_soma_efetivo_adido_sargentos,
        'rtm_geral_soma_efetivo_adido_pracas': rtm_geral_soma_efetivo_adido_pracas,
        'rtm_geral_soma_efetivo_adido_civis': rtm_geral_soma_efetivo_adido_civis,

        'rtm_geral_soma_sit_admin_colocado_oficiais': rtm_geral_soma_sit_admin_colocado_oficiais,
        'rtm_geral_soma_sit_admin_colocado_sargentos': rtm_geral_soma_sit_admin_colocado_sargentos,
        'rtm_geral_soma_sit_admin_colocado_pracas': rtm_geral_soma_sit_admin_colocado_pracas,

        'rtm_geral_soma_sit_admin_deslocado_oficiais': rtm_geral_soma_sit_admin_deslocado_oficiais,
        'rtm_geral_soma_sit_admin_deslocado_sargentos': rtm_geral_soma_sit_admin_deslocado_sargentos,
        'rtm_geral_soma_sit_admin_deslocado_pracas': rtm_geral_soma_sit_admin_deslocado_pracas,

        'rtm_geral_soma_indisponiveis_diligencias_oficiais': rtm_geral_soma_indisponiveis_diligencias_oficiais,
        'rtm_geral_soma_indisponiveis_diligencias_sargentos': rtm_geral_soma_indisponiveis_diligencias_sargentos,
        'rtm_geral_soma_indisponiveis_diligencias_pracas': rtm_geral_soma_indisponiveis_diligencias_pracas,
        'rtm_geral_soma_indisponiveis_diligencias_civis': rtm_geral_soma_indisponiveis_diligencias_civis,

        'rtm_geral_soma_indisponiveis_doentes_conv_oficiais': rtm_geral_soma_indisponiveis_doentes_conv_oficiais,
        'rtm_geral_soma_indisponiveis_doentes_conv_sargentos': rtm_geral_soma_indisponiveis_doentes_conv_sargentos,
        'rtm_geral_soma_indisponiveis_doentes_conv_pracas': rtm_geral_soma_indisponiveis_doentes_conv_pracas,
        'rtm_geral_soma_indisponiveis_doentes_conv_civis': rtm_geral_soma_indisponiveis_doentes_conv_civis,

        'rtm_geral_soma_indisponiveis_licenca_ferias_oficiais': rtm_geral_soma_indisponiveis_licenca_ferias_oficiais,
        'rtm_geral_soma_indisponiveis_licenca_ferias_sargentos': rtm_geral_soma_indisponiveis_licenca_ferias_sargentos,
        'rtm_geral_soma_indisponiveis_licenca_ferias_pracas': rtm_geral_soma_indisponiveis_licenca_ferias_pracas,
        'rtm_geral_soma_indisponiveis_licenca_ferias_civis': rtm_geral_soma_indisponiveis_licenca_ferias_civis,

        'rtm_geral_soma_indisponiveis_outras_situacoes_oficiais': rtm_geral_soma_indisponiveis_outras_situacoes_oficiais,
        'rtm_geral_soma_indisponiveis_outras_situacoes_sargentos': rtm_geral_soma_indisponiveis_outras_situacoes_sargentos,
        'rtm_geral_soma_indisponiveis_outras_situacoes_pracas': rtm_geral_soma_indisponiveis_outras_situacoes_pracas,
        'rtm_geral_soma_indisponiveis_outras_situacoes_civis': rtm_geral_soma_indisponiveis_outras_situacoes_civis,

        'rtm_geral_soma_existencias_oficiais': rtm_geral_soma_existencias_oficiais,
        'rtm_geral_soma_existencias_sargentos': rtm_geral_soma_existencias_sargentos,
        'rtm_geral_soma_existencias_pracas': rtm_geral_soma_existencias_pracas,
        'rtm_geral_soma_existencias_civis': rtm_geral_soma_existencias_civis,

        'rtm_geral_soma_efetivo_organico': rtm_geral_soma_efetivo_organico,
        'rtm_geral_soma_efetivo_adido': rtm_geral_soma_efetivo_adido,
        'rtm_geral_soma_sit_admin_colocado': rtm_geral_soma_sit_admin_colocado,
        'rtm_geral_soma_sit_admin_deslocado': rtm_geral_soma_sit_admin_deslocado,
        'rtm_geral_soma_indisponiveis_diligencias': rtm_geral_soma_indisponiveis_diligencias,
        'rtm_geral_soma_indisponiveis_doentes_conv': rtm_geral_soma_indisponiveis_doentes_conv,
        'rtm_geral_soma_indisponiveis_licenca_ferias': rtm_geral_soma_indisponiveis_licenca_ferias,
        'rtm_geral_soma_indisponiveis_outras_situacoes': rtm_geral_soma_indisponiveis_outras_situacoes,
        'rtm_geral_soma_existencias': rtm_geral_soma_existencias,

        # QUANTITTIVOS QOP

        # BTm

        'btm_cmd_sec_cmd_qop_of': btm_cmd_sec_cmd_qop_of,
        'btm_cmd_sec_cmd_qop_sarg': btm_cmd_sec_cmd_qop_sarg,
        'btm_cmd_sec_cmd_qop_pr': btm_cmd_sec_cmd_qop_pr,
        'btm_cmd_sec_cmd_qop_civ': btm_cmd_sec_cmd_qop_civ,

        'btm_ccs_qop_of': btm_ccs_qop_of,
        'btm_ccs_qop_sarg': btm_ccs_qop_sarg,
        'btm_ccs_qop_pr': btm_ccs_qop_pr,
        'btm_ccs_qop_civ': btm_ccs_qop_civ,

        'btm_ctm_qop_of': btm_ctm_qop_of,
        'btm_ctm_qop_sarg': btm_ctm_qop_sarg,
        'btm_ctm_qop_pr': btm_ctm_qop_pr,
        'btm_ctm_qop_civ': btm_ctm_qop_civ,

        'btm_ctmap_qop_of': btm_ctmap_qop_of,
        'btm_ctmap_qop_sarg': btm_ctmap_qop_sarg,
        'btm_ctmap_qop_pr': btm_ctmap_qop_pr,
        'btm_ctmap_qop_civ': btm_ctmap_qop_civ,

        'btm_geral_soma_qop_of': btm_geral_soma_qop_of,
        'btm_geral_soma_qop_sarg': btm_geral_soma_qop_sarg,
        'btm_geral_soma_qop_pr': btm_geral_soma_qop_pr,
        'btm_geral_soma_qop_civ': btm_geral_soma_qop_civ,

        'btm_geral_soma_qop': btm_geral_soma_qop,

        # CompGE

        'compge_cmd_sec_cmd_qop_of': compge_cmd_sec_cmd_qop_of,
        'compge_cmd_sec_cmd_qop_sarg': compge_cmd_sec_cmd_qop_sarg,
        'compge_cmd_sec_cmd_qop_pr': compge_cmd_sec_cmd_qop_pr,
        'compge_cmd_sec_cmd_qop_civ': compge_cmd_sec_cmd_qop_civ,

        'compge_pelap_qop_of': compge_pelap_qop_of,
        'compge_pelap_qop_sarg': compge_pelap_qop_sarg,
        'compge_pelap_qop_pr': compge_pelap_qop_pr,
        'compge_pelap_qop_civ': compge_pelap_qop_civ,

        'compge_pelge_med_qop_of': compge_pelge_med_qop_of,
        'compge_pelge_med_qop_sarg': compge_pelge_med_qop_sarg,
        'compge_pelge_med_qop_pr': compge_pelge_med_qop_pr,
        'compge_pelge_med_qop_civ': compge_pelge_med_qop_civ,

        'compge_pelge_lig_qop_of': compge_pelge_lig_qop_of,
        'compge_pelge_lig_qop_sarg': compge_pelge_lig_qop_sarg,
        'compge_pelge_lig_qop_pr': compge_pelge_lig_qop_pr,
        'compge_pelge_lig_qop_civ': compge_pelge_lig_qop_civ,

        'compge_geral_soma_qop_of': compge_geral_soma_qop_of,
        'compge_geral_soma_qop_sarg': compge_geral_soma_qop_sarg,
        'compge_geral_soma_qop_pr': compge_geral_soma_qop_pr,
        'compge_geral_soma_qop_civ': compge_geral_soma_qop_civ,

        'compge_geral_soma_qop': compge_geral_soma_qop,

        'rtm_geral_soma_qop_of': rtm_geral_soma_qop_of,
        'rtm_geral_soma_qop_sarg': rtm_geral_soma_qop_sarg,
        'rtm_geral_soma_qop_pr': rtm_geral_soma_qop_pr,
        'rtm_geral_soma_qop_civ': rtm_geral_soma_qop_civ,

        'rtm_geral_soma_qop': rtm_geral_soma_qop,

        # RTm

        'cmd_sec_cmd_qop_of': cmd_sec_cmd_qop_of,
        'cmd_sec_cmd_qop_sarg': cmd_sec_cmd_qop_sarg,
        'cmd_sec_cmd_qop_pr': cmd_sec_cmd_qop_pr,
        'cmd_sec_cmd_qop_civ': cmd_sec_cmd_qop_civ,

        'cenge_qop_of': cenge_qop_of,
        'cenge_qop_sarg': cenge_qop_sarg,
        'cenge_qop_pr': cenge_qop_pr,
        'cenge_qop_civ': cenge_qop_civ,

        'ccs_qop_of': ccs_qop_of,
        'ccs_qop_sarg': ccs_qop_sarg,
        'ccs_qop_pr': ccs_qop_pr,
        'ccs_qop_civ': ccs_qop_civ,

        'ccs_geral_soma_qop_of': ccs_geral_soma_qop_of,
        'ccs_geral_soma_qop_sarg': ccs_geral_soma_qop_sarg,
        'ccs_geral_soma_qop_pr': ccs_geral_soma_qop_pr,
        'ccs_geral_soma_qop_civ': ccs_geral_soma_qop_civ,

        'ccs_geral_soma_qop': ccs_geral_soma_qop,

        # Datas

        'data_convertida': data_convertida,
        'data_convertida_dezembro': data_convertida_dezembro,

        # BTm - CMD / Sec CMD

        'btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos': btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos,
        'btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos': btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos,
        'btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos': btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos,
        'btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos': btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos,
        'btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos': btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos,
        'btm_cmd_sec_cmd_efetivo_organico_pracas_femininos': btm_cmd_sec_cmd_efetivo_organico_pracas_femininos,
        'btm_cmd_sec_cmd_efetivo_organico_civis': btm_cmd_sec_cmd_efetivo_organico_civis,

        'btm_cmd_sec_cmd_efetivo_adido_oficiais': btm_cmd_sec_cmd_efetivo_adido_oficiais,
        'btm_cmd_sec_cmd_efetivo_adido_sargentos': btm_cmd_sec_cmd_efetivo_adido_sargentos,
        'btm_cmd_sec_cmd_efetivo_adido_pracas': btm_cmd_sec_cmd_efetivo_adido_pracas,
        'btm_cmd_sec_cmd_efetivo_adido_civis': btm_cmd_sec_cmd_efetivo_adido_civis,

        'btm_cmd_sec_cmd_sit_admin_colocado_oficiais': btm_cmd_sec_cmd_sit_admin_colocado_oficiais,
        'btm_cmd_sec_cmd_sit_admin_colocado_sargentos': btm_cmd_sec_cmd_sit_admin_colocado_sargentos,
        'btm_cmd_sec_cmd_sit_admin_colocado_pracas': btm_cmd_sec_cmd_sit_admin_colocado_pracas,

        'btm_cmd_sec_cmd_sit_admin_deslocado_oficiais': btm_cmd_sec_cmd_sit_admin_deslocado_oficiais,
        'btm_cmd_sec_cmd_sit_admin_deslocado_sargentos': btm_cmd_sec_cmd_sit_admin_deslocado_sargentos,
        'btm_cmd_sec_cmd_sit_admin_deslocado_pracas': btm_cmd_sec_cmd_sit_admin_deslocado_pracas,

        'btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais': btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais,
        'btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos': btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos,
        'btm_cmd_sec_cmd_indisponiveis_diligencias_pracas': btm_cmd_sec_cmd_indisponiveis_diligencias_pracas,
        'btm_cmd_sec_cmd_indisponiveis_diligencias_civis': btm_cmd_sec_cmd_indisponiveis_diligencias_civis,

        'btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais': btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais,
        'btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos': btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos,
        'btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas': btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas,
        'btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis': btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis,

        'btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais': btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais,
        'btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos': btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos,
        'btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas': btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas,
        'btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis': btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis,

        'btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais': btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais,
        'btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos': btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos,
        'btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas': btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas,
        'btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis': btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis,

        'btm_cmd_sec_cmd_existencias_oficiais': btm_cmd_sec_cmd_existencias_oficiais,
        'btm_cmd_sec_cmd_existencias_sargentos': btm_cmd_sec_cmd_existencias_sargentos,
        'btm_cmd_sec_cmd_existencias_pracas': btm_cmd_sec_cmd_existencias_pracas,
        'btm_cmd_sec_cmd_existencias_civis': btm_cmd_sec_cmd_existencias_civis,

        # BTm - CCS

        'btm_ccs_efetivo_organico_oficiais_masculinos': btm_ccs_efetivo_organico_oficiais_masculinos,
        'btm_ccs_efetivo_organico_oficiais_femininos': btm_ccs_efetivo_organico_oficiais_femininos,
        'btm_ccs_efetivo_organico_sargentos_masculinos': btm_ccs_efetivo_organico_sargentos_masculinos,
        'btm_ccs_efetivo_organico_sargentos_femininos': btm_ccs_efetivo_organico_sargentos_femininos,
        'btm_ccs_efetivo_organico_pracas_masculinos': btm_ccs_efetivo_organico_pracas_masculinos,
        'btm_ccs_efetivo_organico_pracas_femininos': btm_ccs_efetivo_organico_pracas_femininos,
        'btm_ccs_efetivo_organico_civis': btm_ccs_efetivo_organico_civis,

        'btm_ccs_efetivo_adido_oficiais': btm_ccs_efetivo_adido_oficiais,
        'btm_ccs_efetivo_adido_sargentos': btm_ccs_efetivo_adido_sargentos,
        'btm_ccs_efetivo_adido_pracas': btm_ccs_efetivo_adido_pracas,
        'btm_ccs_efetivo_adido_civis': btm_ccs_efetivo_adido_civis,

        'btm_ccs_sit_admin_colocado_oficiais': btm_ccs_sit_admin_colocado_oficiais,
        'btm_ccs_sit_admin_colocado_sargentos': btm_ccs_sit_admin_colocado_sargentos,
        'btm_ccs_sit_admin_colocado_pracas': btm_ccs_sit_admin_colocado_pracas,

        'btm_ccs_sit_admin_deslocado_oficiais': btm_ccs_sit_admin_deslocado_oficiais,
        'btm_ccs_sit_admin_deslocado_sargentos': btm_ccs_sit_admin_deslocado_sargentos,
        'btm_ccs_sit_admin_deslocado_pracas': btm_ccs_sit_admin_deslocado_pracas,

        'btm_ccs_indisponiveis_diligencias_oficiais': btm_ccs_indisponiveis_diligencias_oficiais,
        'btm_ccs_indisponiveis_diligencias_sargentos': btm_ccs_indisponiveis_diligencias_sargentos,
        'btm_ccs_indisponiveis_diligencias_pracas': btm_ccs_indisponiveis_diligencias_pracas,
        'btm_ccs_indisponiveis_diligencias_civis': btm_ccs_indisponiveis_diligencias_civis,

        'btm_ccs_indisponiveis_doentes_conv_oficiais': btm_ccs_indisponiveis_doentes_conv_oficiais,
        'btm_ccs_indisponiveis_doentes_conv_sargentos': btm_ccs_indisponiveis_doentes_conv_sargentos,
        'btm_ccs_indisponiveis_doentes_conv_pracas': btm_ccs_indisponiveis_doentes_conv_pracas,
        'btm_ccs_indisponiveis_doentes_conv_civis': btm_ccs_indisponiveis_doentes_conv_civis,

        'btm_ccs_indisponiveis_licenca_ferias_oficiais': btm_ccs_indisponiveis_licenca_ferias_oficiais,
        'btm_ccs_indisponiveis_licenca_ferias_sargentos': btm_ccs_indisponiveis_licenca_ferias_sargentos,
        'btm_ccs_indisponiveis_licenca_ferias_pracas': btm_ccs_indisponiveis_licenca_ferias_pracas,
        'btm_ccs_indisponiveis_licenca_ferias_civis': btm_ccs_indisponiveis_licenca_ferias_civis,

        'btm_ccs_indisponiveis_outras_situacoes_oficiais': btm_ccs_indisponiveis_outras_situacoes_oficiais,
        'btm_ccs_indisponiveis_outras_situacoes_sargentos': btm_ccs_indisponiveis_outras_situacoes_sargentos,
        'btm_ccs_indisponiveis_outras_situacoes_pracas': btm_ccs_indisponiveis_outras_situacoes_pracas,
        'btm_ccs_indisponiveis_outras_situacoes_civis': btm_ccs_indisponiveis_outras_situacoes_civis,

        'btm_ccs_existencias_oficiais': btm_ccs_existencias_oficiais,
        'btm_ccs_existencias_sargentos': btm_ccs_existencias_sargentos,
        'btm_ccs_existencias_pracas': btm_ccs_existencias_pracas,
        'btm_ccs_existencias_civis': btm_ccs_existencias_civis,

        # BTm - CTm

        'btm_ctm_efetivo_organico_oficiais_masculinos': btm_ctm_efetivo_organico_oficiais_masculinos,
        'btm_ctm_efetivo_organico_oficiais_femininos': btm_ctm_efetivo_organico_oficiais_femininos,
        'btm_ctm_efetivo_organico_sargentos_masculinos': btm_ctm_efetivo_organico_sargentos_masculinos,
        'btm_ctm_efetivo_organico_sargentos_femininos': btm_ctm_efetivo_organico_sargentos_femininos,
        'btm_ctm_efetivo_organico_pracas_masculinos': btm_ctm_efetivo_organico_pracas_masculinos,
        'btm_ctm_efetivo_organico_pracas_femininos': btm_ctm_efetivo_organico_pracas_femininos,
        'btm_ctm_efetivo_organico_civis': btm_ctm_efetivo_organico_civis,

        'btm_ctm_efetivo_adido_oficiais': btm_ctm_efetivo_adido_oficiais,
        'btm_ctm_efetivo_adido_sargentos': btm_ctm_efetivo_adido_sargentos,
        'btm_ctm_efetivo_adido_pracas': btm_ctm_efetivo_adido_pracas,
        'btm_ctm_efetivo_adido_civis': btm_ctm_efetivo_adido_civis,

        'btm_ctm_sit_admin_colocado_oficiais': btm_ctm_sit_admin_colocado_oficiais,
        'btm_ctm_sit_admin_colocado_sargentos': btm_ctm_sit_admin_colocado_sargentos,
        'btm_ctm_sit_admin_colocado_pracas': btm_ctm_sit_admin_colocado_pracas,

        'btm_ctm_sit_admin_deslocado_oficiais': btm_ctm_sit_admin_deslocado_oficiais,
        'btm_ctm_sit_admin_deslocado_sargentos': btm_ctm_sit_admin_deslocado_sargentos,
        'btm_ctm_sit_admin_deslocado_pracas': btm_ctm_sit_admin_deslocado_pracas,

        'btm_ctm_indisponiveis_diligencias_oficiais': btm_ctm_indisponiveis_diligencias_oficiais,
        'btm_ctm_indisponiveis_diligencias_sargentos': btm_ctm_indisponiveis_diligencias_sargentos,
        'btm_ctm_indisponiveis_diligencias_pracas': btm_ctm_indisponiveis_diligencias_pracas,
        'btm_ctm_indisponiveis_diligencias_civis': btm_ctm_indisponiveis_diligencias_civis,

        'btm_ctm_indisponiveis_doentes_conv_oficiais': btm_ctm_indisponiveis_doentes_conv_oficiais,
        'btm_ctm_indisponiveis_doentes_conv_sargentos': btm_ctm_indisponiveis_doentes_conv_sargentos,
        'btm_ctm_indisponiveis_doentes_conv_pracas': btm_ctm_indisponiveis_doentes_conv_pracas,
        'btm_ctm_indisponiveis_doentes_conv_civis': btm_ctm_indisponiveis_doentes_conv_civis,

        'btm_ctm_indisponiveis_licenca_ferias_oficiais': btm_ctm_indisponiveis_licenca_ferias_oficiais,
        'btm_ctm_indisponiveis_licenca_ferias_sargentos': btm_ctm_indisponiveis_licenca_ferias_sargentos,
        'btm_ctm_indisponiveis_licenca_ferias_pracas': btm_ctm_indisponiveis_licenca_ferias_pracas,
        'btm_ctm_indisponiveis_licenca_ferias_civis': btm_ctm_indisponiveis_licenca_ferias_civis,

        'btm_ctm_indisponiveis_outras_situacoes_oficiais': btm_ctm_indisponiveis_outras_situacoes_oficiais,
        'btm_ctm_indisponiveis_outras_situacoes_sargentos': btm_ctm_indisponiveis_outras_situacoes_sargentos,
        'btm_ctm_indisponiveis_outras_situacoes_pracas': btm_ctm_indisponiveis_outras_situacoes_pracas,
        'btm_ctm_indisponiveis_outras_situacoes_civis': btm_ctm_indisponiveis_outras_situacoes_civis,

        'btm_ctm_existencias_oficiais': btm_ctm_existencias_oficiais,
        'btm_ctm_existencias_sargentos': btm_ctm_existencias_sargentos,
        'btm_ctm_existencias_pracas': btm_ctm_existencias_pracas,
        'btm_ctm_existencias_civis': btm_ctm_existencias_civis,

        # BTm - CTmAp

        'btm_ctmap_efetivo_organico_oficiais_masculinos': btm_ctmap_efetivo_organico_oficiais_masculinos,
        'btm_ctmap_efetivo_organico_oficiais_femininos': btm_ctmap_efetivo_organico_oficiais_femininos,
        'btm_ctmap_efetivo_organico_sargentos_masculinos': btm_ctmap_efetivo_organico_sargentos_masculinos,
        'btm_ctmap_efetivo_organico_sargentos_femininos': btm_ctmap_efetivo_organico_sargentos_femininos,
        'btm_ctmap_efetivo_organico_pracas_masculinos': btm_ctmap_efetivo_organico_pracas_masculinos,
        'btm_ctmap_efetivo_organico_pracas_femininos': btm_ctmap_efetivo_organico_pracas_femininos,
        'btm_ctmap_efetivo_organico_civis': btm_ctmap_efetivo_organico_civis,

        'btm_ctmap_efetivo_adido_oficiais': btm_ctmap_efetivo_adido_oficiais,
        'btm_ctmap_efetivo_adido_sargentos': btm_ctmap_efetivo_adido_sargentos,
        'btm_ctmap_efetivo_adido_pracas': btm_ctmap_efetivo_adido_pracas,
        'btm_ctmap_efetivo_adido_civis': btm_ctmap_efetivo_adido_civis,

        'btm_ctmap_sit_admin_colocado_oficiais': btm_ctmap_sit_admin_colocado_oficiais,
        'btm_ctmap_sit_admin_colocado_sargentos': btm_ctmap_sit_admin_colocado_sargentos,
        'btm_ctmap_sit_admin_colocado_pracas': btm_ctmap_sit_admin_colocado_pracas,

        'btm_ctmap_sit_admin_deslocado_oficiais': btm_ctmap_sit_admin_deslocado_oficiais,
        'btm_ctmap_sit_admin_deslocado_sargentos': btm_ctmap_sit_admin_deslocado_sargentos,
        'btm_ctmap_sit_admin_deslocado_pracas': btm_ctmap_sit_admin_deslocado_pracas,

        'btm_ctmap_indisponiveis_diligencias_oficiais': btm_ctmap_indisponiveis_diligencias_oficiais,
        'btm_ctmap_indisponiveis_diligencias_sargentos': btm_ctmap_indisponiveis_diligencias_sargentos,
        'btm_ctmap_indisponiveis_diligencias_pracas': btm_ctmap_indisponiveis_diligencias_pracas,
        'btm_ctmap_indisponiveis_diligencias_civis': btm_ctmap_indisponiveis_diligencias_civis,

        'btm_ctmap_indisponiveis_doentes_conv_oficiais': btm_ctmap_indisponiveis_doentes_conv_oficiais,
        'btm_ctmap_indisponiveis_doentes_conv_sargentos': btm_ctmap_indisponiveis_doentes_conv_sargentos,
        'btm_ctmap_indisponiveis_doentes_conv_pracas': btm_ctmap_indisponiveis_doentes_conv_pracas,
        'btm_ctmap_indisponiveis_doentes_conv_civis': btm_ctmap_indisponiveis_doentes_conv_civis,

        'btm_ctmap_indisponiveis_licenca_ferias_oficiais': btm_ctmap_indisponiveis_licenca_ferias_oficiais,
        'btm_ctmap_indisponiveis_licenca_ferias_sargentos': btm_ctmap_indisponiveis_licenca_ferias_sargentos,
        'btm_ctmap_indisponiveis_licenca_ferias_pracas': btm_ctmap_indisponiveis_licenca_ferias_pracas,
        'btm_ctmap_indisponiveis_licenca_ferias_civis': btm_ctmap_indisponiveis_licenca_ferias_civis,

        'btm_ctmap_indisponiveis_outras_situacoes_oficiais': btm_ctmap_indisponiveis_outras_situacoes_oficiais,
        'btm_ctmap_indisponiveis_outras_situacoes_sargentos': btm_ctmap_indisponiveis_outras_situacoes_sargentos,
        'btm_ctmap_indisponiveis_outras_situacoes_pracas': btm_ctmap_indisponiveis_outras_situacoes_pracas,
        'btm_ctmap_indisponiveis_outras_situacoes_civis': btm_ctmap_indisponiveis_outras_situacoes_civis,

        'btm_ctmap_existencias_oficiais': btm_ctmap_existencias_oficiais,
        'btm_ctmap_existencias_sargentos': btm_ctmap_existencias_sargentos,
        'btm_ctmap_existencias_pracas': btm_ctmap_existencias_pracas,
        'btm_ctmap_existencias_civis': btm_ctmap_existencias_civis,

        # TOTAL - BTm

        'btm_geral_soma_efetivo_organico_oficiais_masculinos': btm_geral_soma_efetivo_organico_oficiais_masculinos,
        'btm_geral_soma_efetivo_organico_oficiais_femininos': btm_geral_soma_efetivo_organico_oficiais_femininos,
        'btm_geral_soma_efetivo_organico_sargentos_masculinos': btm_geral_soma_efetivo_organico_sargentos_masculinos,
        'btm_geral_soma_efetivo_organico_sargentos_femininos': btm_geral_soma_efetivo_organico_sargentos_femininos,
        'btm_geral_soma_efetivo_organico_pracas_masculinos': btm_geral_soma_efetivo_organico_pracas_masculinos,
        'btm_geral_soma_efetivo_organico_pracas_femininos': btm_geral_soma_efetivo_organico_pracas_femininos,
        'btm_geral_soma_efetivo_organico_civis': btm_geral_soma_efetivo_organico_civis,

        'btm_geral_soma_efetivo_adido_oficiais': btm_geral_soma_efetivo_adido_oficiais,
        'btm_geral_soma_efetivo_adido_sargentos': btm_geral_soma_efetivo_adido_sargentos,
        'btm_geral_soma_efetivo_adido_pracas': btm_geral_soma_efetivo_adido_pracas,
        'btm_geral_soma_efetivo_adido_civis': btm_geral_soma_efetivo_adido_civis,

        'btm_geral_soma_sit_admin_colocado_oficiais': btm_geral_soma_sit_admin_colocado_oficiais,
        'btm_geral_soma_sit_admin_colocado_sargentos': btm_geral_soma_sit_admin_colocado_sargentos,
        'btm_geral_soma_sit_admin_colocado_pracas': btm_geral_soma_sit_admin_colocado_pracas,

        'btm_geral_soma_sit_admin_deslocado_oficiais': btm_geral_soma_sit_admin_deslocado_oficiais,
        'btm_geral_soma_sit_admin_deslocado_sargentos': btm_geral_soma_sit_admin_deslocado_sargentos,
        'btm_geral_soma_sit_admin_deslocado_pracas': btm_geral_soma_sit_admin_deslocado_pracas,

        'btm_geral_soma_indisponiveis_diligencias_oficiais': btm_geral_soma_indisponiveis_diligencias_oficiais,
        'btm_geral_soma_indisponiveis_diligencias_sargentos': btm_geral_soma_indisponiveis_diligencias_sargentos,
        'btm_geral_soma_indisponiveis_diligencias_pracas': btm_geral_soma_indisponiveis_diligencias_pracas,
        'btm_geral_soma_indisponiveis_diligencias_civis': btm_geral_soma_indisponiveis_diligencias_civis,

        'btm_geral_soma_indisponiveis_doentes_conv_oficiais': btm_geral_soma_indisponiveis_doentes_conv_oficiais,
        'btm_geral_soma_indisponiveis_doentes_conv_sargentos': btm_geral_soma_indisponiveis_doentes_conv_sargentos,
        'btm_geral_soma_indisponiveis_doentes_conv_pracas': btm_geral_soma_indisponiveis_doentes_conv_pracas,
        'btm_geral_soma_indisponiveis_doentes_conv_civis': btm_geral_soma_indisponiveis_doentes_conv_civis,

        'btm_geral_soma_indisponiveis_licenca_ferias_oficiais': btm_geral_soma_indisponiveis_licenca_ferias_oficiais,
        'btm_geral_soma_indisponiveis_licenca_ferias_sargentos': btm_geral_soma_indisponiveis_licenca_ferias_sargentos,
        'btm_geral_soma_indisponiveis_licenca_ferias_pracas': btm_geral_soma_indisponiveis_licenca_ferias_pracas,
        'btm_geral_soma_indisponiveis_licenca_ferias_civis': btm_geral_soma_indisponiveis_licenca_ferias_civis,

        'btm_geral_soma_indisponiveis_outras_situacoes_oficiais': btm_geral_soma_indisponiveis_outras_situacoes_oficiais,
        'btm_geral_soma_indisponiveis_outras_situacoes_sargentos': btm_geral_soma_indisponiveis_outras_situacoes_sargentos,
        'btm_geral_soma_indisponiveis_outras_situacoes_pracas': btm_geral_soma_indisponiveis_outras_situacoes_pracas,
        'btm_geral_soma_indisponiveis_outras_situacoes_civis': btm_geral_soma_indisponiveis_outras_situacoes_civis,

        'btm_geral_soma_existencias_oficiais': btm_geral_soma_existencias_oficiais,
        'btm_geral_soma_existencias_sargentos': btm_geral_soma_existencias_sargentos,
        'btm_geral_soma_existencias_pracas': btm_geral_soma_existencias_pracas,
        'btm_geral_soma_existencias_civis': btm_geral_soma_existencias_civis,

        'btm_geral_soma_efetivo_organico': btm_geral_soma_efetivo_organico,
        'btm_geral_soma_efetivo_adido': btm_geral_soma_efetivo_adido,
        'btm_geral_soma_sit_admin_colocado': btm_geral_soma_sit_admin_colocado,
        'btm_geral_soma_sit_admin_deslocado': btm_geral_soma_sit_admin_deslocado,
        'btm_geral_soma_indisponiveis_diligencias': btm_geral_soma_indisponiveis_diligencias,
        'btm_geral_soma_indisponiveis_doentes_conv': btm_geral_soma_indisponiveis_doentes_conv,
        'btm_geral_soma_indisponiveis_licenca_ferias': btm_geral_soma_indisponiveis_licenca_ferias,
        'btm_geral_soma_indisponiveis_outras_situacoes': btm_geral_soma_indisponiveis_outras_situacoes,
        'btm_geral_soma_existencias': btm_geral_soma_existencias,

        # CompGE - CMD / Sec CMD

        'compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos': compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos,
        'compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos': compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos,
        'compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos': compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos,
        'compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos': compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos,
        'compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos': compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos,
        'compge_cmd_sec_cmd_efetivo_organico_pracas_femininos': compge_cmd_sec_cmd_efetivo_organico_pracas_femininos,
        'compge_cmd_sec_cmd_efetivo_organico_civis': compge_cmd_sec_cmd_efetivo_organico_civis,

        'compge_cmd_sec_cmd_efetivo_adido_oficiais': compge_cmd_sec_cmd_efetivo_adido_oficiais,
        'compge_cmd_sec_cmd_efetivo_adido_sargentos': compge_cmd_sec_cmd_efetivo_adido_sargentos,
        'compge_cmd_sec_cmd_efetivo_adido_pracas': compge_cmd_sec_cmd_efetivo_adido_pracas,
        'compge_cmd_sec_cmd_efetivo_adido_civis': compge_cmd_sec_cmd_efetivo_adido_civis,

        'compge_cmd_sec_cmd_sit_admin_colocado_oficiais': compge_cmd_sec_cmd_sit_admin_colocado_oficiais,
        'compge_cmd_sec_cmd_sit_admin_colocado_sargentos': compge_cmd_sec_cmd_sit_admin_colocado_sargentos,
        'compge_cmd_sec_cmd_sit_admin_colocado_pracas': compge_cmd_sec_cmd_sit_admin_colocado_pracas,

        'compge_cmd_sec_cmd_sit_admin_deslocado_oficiais': compge_cmd_sec_cmd_sit_admin_deslocado_oficiais,
        'compge_cmd_sec_cmd_sit_admin_deslocado_sargentos': compge_cmd_sec_cmd_sit_admin_deslocado_sargentos,
        'compge_cmd_sec_cmd_sit_admin_deslocado_pracas': compge_cmd_sec_cmd_sit_admin_deslocado_pracas,

        'compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais': compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais,
        'compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos': compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos,
        'compge_cmd_sec_cmd_indisponiveis_diligencias_pracas': compge_cmd_sec_cmd_indisponiveis_diligencias_pracas,
        'compge_cmd_sec_cmd_indisponiveis_diligencias_civis': compge_cmd_sec_cmd_indisponiveis_diligencias_civis,

        'compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais': compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais,
        'compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos': compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos,
        'compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas': compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas,
        'compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis': compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis,

        'compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais': compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais,
        'compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos': compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos,
        'compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas': compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas,
        'compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis': compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis,

        'compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais': compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais,
        'compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos': compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos,
        'compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas': compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas,
        'compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis': compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis,

        'compge_cmd_sec_cmd_existencias_oficiais': compge_cmd_sec_cmd_existencias_oficiais,
        'compge_cmd_sec_cmd_existencias_sargentos': compge_cmd_sec_cmd_existencias_sargentos,
        'compge_cmd_sec_cmd_existencias_pracas': compge_cmd_sec_cmd_existencias_pracas,
        'compge_cmd_sec_cmd_existencias_civis': compge_cmd_sec_cmd_existencias_civis,

        # CompGE - PelAp

        'compge_pelap_efetivo_organico_oficiais_masculinos': compge_pelap_efetivo_organico_oficiais_masculinos,
        'compge_pelap_efetivo_organico_oficiais_femininos': compge_pelap_efetivo_organico_oficiais_femininos,
        'compge_pelap_efetivo_organico_sargentos_masculinos': compge_pelap_efetivo_organico_sargentos_masculinos,
        'compge_pelap_efetivo_organico_sargentos_femininos': compge_pelap_efetivo_organico_sargentos_femininos,
        'compge_pelap_efetivo_organico_pracas_masculinos': compge_pelap_efetivo_organico_pracas_masculinos,
        'compge_pelap_efetivo_organico_pracas_femininos': compge_pelap_efetivo_organico_pracas_femininos,
        'compge_pelap_efetivo_organico_civis': compge_pelap_efetivo_organico_civis,

        'compge_pelap_efetivo_adido_oficiais': compge_pelap_efetivo_adido_oficiais,
        'compge_pelap_efetivo_adido_sargentos': compge_pelap_efetivo_adido_sargentos,
        'compge_pelap_efetivo_adido_pracas': compge_pelap_efetivo_adido_pracas,
        'compge_pelap_efetivo_adido_civis': compge_pelap_efetivo_adido_civis,

        'compge_pelap_sit_admin_colocado_oficiais': compge_pelap_sit_admin_colocado_oficiais,
        'compge_pelap_sit_admin_colocado_sargentos': compge_pelap_sit_admin_colocado_sargentos,
        'compge_pelap_sit_admin_colocado_pracas': compge_pelap_sit_admin_colocado_pracas,

        'compge_pelap_sit_admin_deslocado_oficiais': compge_pelap_sit_admin_deslocado_oficiais,
        'compge_pelap_sit_admin_deslocado_sargentos': compge_pelap_sit_admin_deslocado_sargentos,
        'compge_pelap_sit_admin_deslocado_pracas': compge_pelap_sit_admin_deslocado_pracas,

        'compge_pelap_indisponiveis_diligencias_oficiais': compge_pelap_indisponiveis_diligencias_oficiais,
        'compge_pelap_indisponiveis_diligencias_sargentos': compge_pelap_indisponiveis_diligencias_sargentos,
        'compge_pelap_indisponiveis_diligencias_pracas': compge_pelap_indisponiveis_diligencias_pracas,
        'compge_pelap_indisponiveis_diligencias_civis': compge_pelap_indisponiveis_diligencias_civis,

        'compge_pelap_indisponiveis_doentes_conv_oficiais': compge_pelap_indisponiveis_doentes_conv_oficiais,
        'compge_pelap_indisponiveis_doentes_conv_sargentos': compge_pelap_indisponiveis_doentes_conv_sargentos,
        'compge_pelap_indisponiveis_doentes_conv_pracas': compge_pelap_indisponiveis_doentes_conv_pracas,
        'compge_pelap_indisponiveis_doentes_conv_civis': compge_pelap_indisponiveis_doentes_conv_civis,

        'compge_pelap_indisponiveis_licenca_ferias_oficiais': compge_pelap_indisponiveis_licenca_ferias_oficiais,
        'compge_pelap_indisponiveis_licenca_ferias_sargentos': compge_pelap_indisponiveis_licenca_ferias_sargentos,
        'compge_pelap_indisponiveis_licenca_ferias_pracas': compge_pelap_indisponiveis_licenca_ferias_pracas,
        'compge_pelap_indisponiveis_licenca_ferias_civis': compge_pelap_indisponiveis_licenca_ferias_civis,

        'compge_pelap_indisponiveis_outras_situacoes_oficiais': compge_pelap_indisponiveis_outras_situacoes_oficiais,
        'compge_pelap_indisponiveis_outras_situacoes_sargentos': compge_pelap_indisponiveis_outras_situacoes_sargentos,
        'compge_pelap_indisponiveis_outras_situacoes_pracas': compge_pelap_indisponiveis_outras_situacoes_pracas,
        'compge_pelap_indisponiveis_outras_situacoes_civis': compge_pelap_indisponiveis_outras_situacoes_civis,

        'compge_pelap_existencias_oficiais': compge_pelap_existencias_oficiais,
        'compge_pelap_existencias_sargentos': compge_pelap_existencias_sargentos,
        'compge_pelap_existencias_pracas': compge_pelap_existencias_pracas,
        'compge_pelap_existencias_civis': compge_pelap_existencias_civis,

        # CompGE - PelGE Méd

        'compge_pelge_med_efetivo_organico_oficiais_masculinos': compge_pelge_med_efetivo_organico_oficiais_masculinos,
        'compge_pelge_med_efetivo_organico_oficiais_femininos': compge_pelge_med_efetivo_organico_oficiais_femininos,
        'compge_pelge_med_efetivo_organico_sargentos_masculinos': compge_pelge_med_efetivo_organico_sargentos_masculinos,
        'compge_pelge_med_efetivo_organico_sargentos_femininos': compge_pelge_med_efetivo_organico_sargentos_femininos,
        'compge_pelge_med_efetivo_organico_pracas_masculinos': compge_pelge_med_efetivo_organico_pracas_masculinos,
        'compge_pelge_med_efetivo_organico_pracas_femininos': compge_pelge_med_efetivo_organico_pracas_femininos,
        'compge_pelge_med_efetivo_organico_civis': compge_pelge_med_efetivo_organico_civis,

        'compge_pelge_med_efetivo_adido_oficiais': compge_pelge_med_efetivo_adido_oficiais,
        'compge_pelge_med_efetivo_adido_sargentos': compge_pelge_med_efetivo_adido_sargentos,
        'compge_pelge_med_efetivo_adido_pracas': compge_pelge_med_efetivo_adido_pracas,
        'compge_pelge_med_efetivo_adido_civis': compge_pelge_med_efetivo_adido_civis,

        'compge_pelge_med_sit_admin_colocado_oficiais': compge_pelge_med_sit_admin_colocado_oficiais,
        'compge_pelge_med_sit_admin_colocado_sargentos': compge_pelge_med_sit_admin_colocado_sargentos,
        'compge_pelge_med_sit_admin_colocado_pracas': compge_pelge_med_sit_admin_colocado_pracas,

        'compge_pelge_med_sit_admin_deslocado_oficiais': compge_pelge_med_sit_admin_deslocado_oficiais,
        'compge_pelge_med_sit_admin_deslocado_sargentos': compge_pelge_med_sit_admin_deslocado_sargentos,
        'compge_pelge_med_sit_admin_deslocado_pracas': compge_pelge_med_sit_admin_deslocado_pracas,

        'compge_pelge_med_indisponiveis_diligencias_oficiais': compge_pelge_med_indisponiveis_diligencias_oficiais,
        'compge_pelge_med_indisponiveis_diligencias_sargentos': compge_pelge_med_indisponiveis_diligencias_sargentos,
        'compge_pelge_med_indisponiveis_diligencias_pracas': compge_pelge_med_indisponiveis_diligencias_pracas,
        'compge_pelge_med_indisponiveis_diligencias_civis': compge_pelge_med_indisponiveis_diligencias_civis,

        'compge_pelge_med_indisponiveis_doentes_conv_oficiais': compge_pelge_med_indisponiveis_doentes_conv_oficiais,
        'compge_pelge_med_indisponiveis_doentes_conv_sargentos': compge_pelge_med_indisponiveis_doentes_conv_sargentos,
        'compge_pelge_med_indisponiveis_doentes_conv_pracas': compge_pelge_med_indisponiveis_doentes_conv_pracas,
        'compge_pelge_med_indisponiveis_doentes_conv_civis': compge_pelge_med_indisponiveis_doentes_conv_civis,

        'compge_pelge_med_indisponiveis_licenca_ferias_oficiais': compge_pelge_med_indisponiveis_licenca_ferias_oficiais,
        'compge_pelge_med_indisponiveis_licenca_ferias_sargentos': compge_pelge_med_indisponiveis_licenca_ferias_sargentos,
        'compge_pelge_med_indisponiveis_licenca_ferias_pracas': compge_pelge_med_indisponiveis_licenca_ferias_pracas,
        'compge_pelge_med_indisponiveis_licenca_ferias_civis': compge_pelge_med_indisponiveis_licenca_ferias_civis,

        'compge_pelge_med_indisponiveis_outras_situacoes_oficiais': compge_pelge_med_indisponiveis_outras_situacoes_oficiais,
        'compge_pelge_med_indisponiveis_outras_situacoes_sargentos': compge_pelge_med_indisponiveis_outras_situacoes_sargentos,
        'compge_pelge_med_indisponiveis_outras_situacoes_pracas': compge_pelge_med_indisponiveis_outras_situacoes_pracas,
        'compge_pelge_med_indisponiveis_outras_situacoes_civis': compge_pelge_med_indisponiveis_outras_situacoes_civis,

        'compge_pelge_med_existencias_oficiais': compge_pelge_med_existencias_oficiais,
        'compge_pelge_med_existencias_sargentos': compge_pelge_med_existencias_sargentos,
        'compge_pelge_med_existencias_pracas': compge_pelge_med_existencias_pracas,
        'compge_pelge_med_existencias_civis': compge_pelge_med_existencias_civis,

        # CompGE - PelGE Lig

        'compge_pelge_lig_efetivo_organico_oficiais_masculinos': compge_pelge_lig_efetivo_organico_oficiais_masculinos,
        'compge_pelge_lig_efetivo_organico_oficiais_femininos': compge_pelge_lig_efetivo_organico_oficiais_femininos,
        'compge_pelge_lig_efetivo_organico_sargentos_masculinos': compge_pelge_lig_efetivo_organico_sargentos_masculinos,
        'compge_pelge_lig_efetivo_organico_sargentos_femininos': compge_pelge_lig_efetivo_organico_sargentos_femininos,
        'compge_pelge_lig_efetivo_organico_pracas_masculinos': compge_pelge_lig_efetivo_organico_pracas_masculinos,
        'compge_pelge_lig_efetivo_organico_pracas_femininos': compge_pelge_lig_efetivo_organico_pracas_femininos,
        'compge_pelge_lig_efetivo_organico_civis': compge_pelge_lig_efetivo_organico_civis,

        'compge_pelge_lig_efetivo_adido_oficiais': compge_pelge_lig_efetivo_adido_oficiais,
        'compge_pelge_lig_efetivo_adido_sargentos': compge_pelge_lig_efetivo_adido_sargentos,
        'compge_pelge_lig_efetivo_adido_pracas': compge_pelge_lig_efetivo_adido_pracas,
        'compge_pelge_lig_efetivo_adido_civis': compge_pelge_lig_efetivo_adido_civis,

        'compge_pelge_lig_sit_admin_colocado_oficiais': compge_pelge_lig_sit_admin_colocado_oficiais,
        'compge_pelge_lig_sit_admin_colocado_sargentos': compge_pelge_lig_sit_admin_colocado_sargentos,
        'compge_pelge_lig_sit_admin_colocado_pracas': compge_pelge_lig_sit_admin_colocado_pracas,

        'compge_pelge_lig_sit_admin_deslocado_oficiais': compge_pelge_lig_sit_admin_deslocado_oficiais,
        'compge_pelge_lig_sit_admin_deslocado_sargentos': compge_pelge_lig_sit_admin_deslocado_sargentos,
        'compge_pelge_lig_sit_admin_deslocado_pracas': compge_pelge_lig_sit_admin_deslocado_pracas,

        'compge_pelge_lig_indisponiveis_diligencias_oficiais': compge_pelge_lig_indisponiveis_diligencias_oficiais,
        'compge_pelge_lig_indisponiveis_diligencias_sargentos': compge_pelge_lig_indisponiveis_diligencias_sargentos,
        'compge_pelge_lig_indisponiveis_diligencias_pracas': compge_pelge_lig_indisponiveis_diligencias_pracas,
        'compge_pelge_lig_indisponiveis_diligencias_civis': compge_pelge_lig_indisponiveis_diligencias_civis,

        'compge_pelge_lig_indisponiveis_doentes_conv_oficiais': compge_pelge_lig_indisponiveis_doentes_conv_oficiais,
        'compge_pelge_lig_indisponiveis_doentes_conv_sargentos': compge_pelge_lig_indisponiveis_doentes_conv_sargentos,
        'compge_pelge_lig_indisponiveis_doentes_conv_pracas': compge_pelge_lig_indisponiveis_doentes_conv_pracas,
        'compge_pelge_lig_indisponiveis_doentes_conv_civis': compge_pelge_lig_indisponiveis_doentes_conv_civis,

        'compge_pelge_lig_indisponiveis_licenca_ferias_oficiais': compge_pelge_lig_indisponiveis_licenca_ferias_oficiais,
        'compge_pelge_lig_indisponiveis_licenca_ferias_sargentos': compge_pelge_lig_indisponiveis_licenca_ferias_sargentos,
        'compge_pelge_lig_indisponiveis_licenca_ferias_pracas': compge_pelge_lig_indisponiveis_licenca_ferias_pracas,
        'compge_pelge_lig_indisponiveis_licenca_ferias_civis': compge_pelge_lig_indisponiveis_licenca_ferias_civis,

        'compge_pelge_lig_indisponiveis_outras_situacoes_oficiais': compge_pelge_lig_indisponiveis_outras_situacoes_oficiais,
        'compge_pelge_lig_indisponiveis_outras_situacoes_sargentos': compge_pelge_lig_indisponiveis_outras_situacoes_sargentos,
        'compge_pelge_lig_indisponiveis_outras_situacoes_pracas': compge_pelge_lig_indisponiveis_outras_situacoes_pracas,
        'compge_pelge_lig_indisponiveis_outras_situacoes_civis': compge_pelge_lig_indisponiveis_outras_situacoes_civis,

        'compge_pelge_lig_existencias_oficiais': compge_pelge_lig_existencias_oficiais,
        'compge_pelge_lig_existencias_sargentos': compge_pelge_lig_existencias_sargentos,
        'compge_pelge_lig_existencias_pracas': compge_pelge_lig_existencias_pracas,
        'compge_pelge_lig_existencias_civis': compge_pelge_lig_existencias_civis,

        # TOTAL - CompGE

        'compge_geral_soma_efetivo_organico_oficiais_masculinos': compge_geral_soma_efetivo_organico_oficiais_masculinos,
        'compge_geral_soma_efetivo_organico_oficiais_femininos': compge_geral_soma_efetivo_organico_oficiais_femininos,
        'compge_geral_soma_efetivo_organico_sargentos_masculinos': compge_geral_soma_efetivo_organico_sargentos_masculinos,
        'compge_geral_soma_efetivo_organico_sargentos_femininos': compge_geral_soma_efetivo_organico_sargentos_femininos,
        'compge_geral_soma_efetivo_organico_pracas_masculinos': compge_geral_soma_efetivo_organico_pracas_masculinos,
        'compge_geral_soma_efetivo_organico_pracas_femininos': compge_geral_soma_efetivo_organico_pracas_femininos,
        'compge_geral_soma_efetivo_organico_civis': compge_geral_soma_efetivo_organico_civis,

        'compge_geral_soma_efetivo_adido_oficiais': compge_geral_soma_efetivo_adido_oficiais,
        'compge_geral_soma_efetivo_adido_sargentos': compge_geral_soma_efetivo_adido_sargentos,
        'compge_geral_soma_efetivo_adido_pracas': compge_geral_soma_efetivo_adido_pracas,
        'compge_geral_soma_efetivo_adido_civis': compge_geral_soma_efetivo_adido_civis,

        'compge_geral_soma_sit_admin_colocado_oficiais': compge_geral_soma_sit_admin_colocado_oficiais,
        'compge_geral_soma_sit_admin_colocado_sargentos': compge_geral_soma_sit_admin_colocado_sargentos,
        'compge_geral_soma_sit_admin_colocado_pracas': compge_geral_soma_sit_admin_colocado_pracas,

        'compge_geral_soma_sit_admin_deslocado_oficiais': compge_geral_soma_sit_admin_deslocado_oficiais,
        'compge_geral_soma_sit_admin_deslocado_sargentos': compge_geral_soma_sit_admin_deslocado_sargentos,
        'compge_geral_soma_sit_admin_deslocado_pracas': compge_geral_soma_sit_admin_deslocado_pracas,

        'compge_geral_soma_indisponiveis_diligencias_oficiais': compge_geral_soma_indisponiveis_diligencias_oficiais,
        'compge_geral_soma_indisponiveis_diligencias_sargentos': compge_geral_soma_indisponiveis_diligencias_sargentos,
        'compge_geral_soma_indisponiveis_diligencias_pracas': compge_geral_soma_indisponiveis_diligencias_pracas,
        'compge_geral_soma_indisponiveis_diligencias_civis': compge_geral_soma_indisponiveis_diligencias_civis,

        'compge_geral_soma_indisponiveis_doentes_conv_oficiais': compge_geral_soma_indisponiveis_doentes_conv_oficiais,
        'compge_geral_soma_indisponiveis_doentes_conv_sargentos': compge_geral_soma_indisponiveis_doentes_conv_sargentos,
        'compge_geral_soma_indisponiveis_doentes_conv_pracas': compge_geral_soma_indisponiveis_doentes_conv_pracas,
        'compge_geral_soma_indisponiveis_doentes_conv_civis': compge_geral_soma_indisponiveis_doentes_conv_civis,

        'compge_geral_soma_indisponiveis_licenca_ferias_oficiais': compge_geral_soma_indisponiveis_licenca_ferias_oficiais,
        'compge_geral_soma_indisponiveis_licenca_ferias_sargentos': compge_geral_soma_indisponiveis_licenca_ferias_sargentos,
        'compge_geral_soma_indisponiveis_licenca_ferias_pracas': compge_geral_soma_indisponiveis_licenca_ferias_pracas,
        'compge_geral_soma_indisponiveis_licenca_ferias_civis': compge_geral_soma_indisponiveis_licenca_ferias_civis,

        'compge_geral_soma_indisponiveis_outras_situacoes_oficiais': compge_geral_soma_indisponiveis_outras_situacoes_oficiais,
        'compge_geral_soma_indisponiveis_outras_situacoes_sargentos': compge_geral_soma_indisponiveis_outras_situacoes_sargentos,
        'compge_geral_soma_indisponiveis_outras_situacoes_pracas': compge_geral_soma_indisponiveis_outras_situacoes_pracas,
        'compge_geral_soma_indisponiveis_outras_situacoes_civis': compge_geral_soma_indisponiveis_outras_situacoes_civis,

        'compge_geral_soma_existencias_oficiais': compge_geral_soma_existencias_oficiais,
        'compge_geral_soma_existencias_sargentos': compge_geral_soma_existencias_sargentos,
        'compge_geral_soma_existencias_pracas': compge_geral_soma_existencias_pracas,
        'compge_geral_soma_existencias_civis': compge_geral_soma_existencias_civis,

        'compge_geral_soma_efetivo_organico': compge_geral_soma_efetivo_organico,
        'compge_geral_soma_efetivo_adido': compge_geral_soma_efetivo_adido,
        'compge_geral_soma_sit_admin_colocado': compge_geral_soma_sit_admin_colocado,
        'compge_geral_soma_sit_admin_deslocado': compge_geral_soma_sit_admin_deslocado,
        'compge_geral_soma_indisponiveis_diligencias': compge_geral_soma_indisponiveis_diligencias,
        'compge_geral_soma_indisponiveis_doentes_conv': compge_geral_soma_indisponiveis_doentes_conv,
        'compge_geral_soma_indisponiveis_licenca_ferias': compge_geral_soma_indisponiveis_licenca_ferias,
        'compge_geral_soma_indisponiveis_outras_situacoes': compge_geral_soma_indisponiveis_outras_situacoes,
        'compge_geral_soma_existencias': compge_geral_soma_existencias,

        # CMD / Sec CMD

        'cmd_sec_cmd_efetivo_organico_oficiais_masculinos': cmd_sec_cmd_efetivo_organico_oficiais_masculinos,
        'cmd_sec_cmd_efetivo_organico_oficiais_femininos': cmd_sec_cmd_efetivo_organico_oficiais_femininos,
        'cmd_sec_cmd_efetivo_organico_sargentos_masculinos': cmd_sec_cmd_efetivo_organico_sargentos_masculinos,
        'cmd_sec_cmd_efetivo_organico_sargentos_femininos': cmd_sec_cmd_efetivo_organico_sargentos_femininos,
        'cmd_sec_cmd_efetivo_organico_pracas_masculinos': cmd_sec_cmd_efetivo_organico_pracas_masculinos,
        'cmd_sec_cmd_efetivo_organico_pracas_femininos': cmd_sec_cmd_efetivo_organico_pracas_femininos,
        'cmd_sec_cmd_efetivo_organico_civis': cmd_sec_cmd_efetivo_organico_civis,

        'cmd_sec_cmd_efetivo_adido_oficiais': cmd_sec_cmd_efetivo_adido_oficiais,
        'cmd_sec_cmd_efetivo_adido_sargentos': cmd_sec_cmd_efetivo_adido_sargentos,
        'cmd_sec_cmd_efetivo_adido_pracas': cmd_sec_cmd_efetivo_adido_pracas,
        'cmd_sec_cmd_efetivo_adido_civis': cmd_sec_cmd_efetivo_adido_civis,

        'cmd_sec_cmd_sit_admin_colocado_oficiais': cmd_sec_cmd_sit_admin_colocado_oficiais,
        'cmd_sec_cmd_sit_admin_colocado_sargentos': cmd_sec_cmd_sit_admin_colocado_sargentos,
        'cmd_sec_cmd_sit_admin_colocado_pracas': cmd_sec_cmd_sit_admin_colocado_pracas,

        'cmd_sec_cmd_sit_admin_deslocado_oficiais': cmd_sec_cmd_sit_admin_deslocado_oficiais,
        'cmd_sec_cmd_sit_admin_deslocado_sargentos': cmd_sec_cmd_sit_admin_deslocado_sargentos,
        'cmd_sec_cmd_sit_admin_deslocado_pracas': cmd_sec_cmd_sit_admin_deslocado_pracas,

        'cmd_sec_cmd_indisponiveis_diligencias_oficiais': cmd_sec_cmd_indisponiveis_diligencias_oficiais,
        'cmd_sec_cmd_indisponiveis_diligencias_sargentos': cmd_sec_cmd_indisponiveis_diligencias_sargentos,
        'cmd_sec_cmd_indisponiveis_diligencias_pracas': cmd_sec_cmd_indisponiveis_diligencias_pracas,
        'cmd_sec_cmd_indisponiveis_diligencias_civis': cmd_sec_cmd_indisponiveis_diligencias_civis,

        'cmd_sec_cmd_indisponiveis_doentes_conv_oficiais': cmd_sec_cmd_indisponiveis_doentes_conv_oficiais,
        'cmd_sec_cmd_indisponiveis_doentes_conv_sargentos': cmd_sec_cmd_indisponiveis_doentes_conv_sargentos,
        'cmd_sec_cmd_indisponiveis_doentes_conv_pracas': cmd_sec_cmd_indisponiveis_doentes_conv_pracas,
        'cmd_sec_cmd_indisponiveis_doentes_conv_civis': cmd_sec_cmd_indisponiveis_doentes_conv_civis,

        'cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais': cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais,
        'cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos': cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos,
        'cmd_sec_cmd_indisponiveis_licenca_ferias_pracas': cmd_sec_cmd_indisponiveis_licenca_ferias_pracas,
        'cmd_sec_cmd_indisponiveis_licenca_ferias_civis': cmd_sec_cmd_indisponiveis_licenca_ferias_civis,

        'cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais': cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais,
        'cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos': cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos,
        'cmd_sec_cmd_indisponiveis_outras_situacoes_pracas': cmd_sec_cmd_indisponiveis_outras_situacoes_pracas,
        'cmd_sec_cmd_indisponiveis_outras_situacoes_civis': cmd_sec_cmd_indisponiveis_outras_situacoes_civis,

        'cmd_sec_cmd_existencias_oficiais': cmd_sec_cmd_existencias_oficiais,
        'cmd_sec_cmd_existencias_sargentos': cmd_sec_cmd_existencias_sargentos,
        'cmd_sec_cmd_existencias_pracas': cmd_sec_cmd_existencias_pracas,
        'cmd_sec_cmd_existencias_civis': cmd_sec_cmd_existencias_civis,

        # CenGE

        'cenge_efetivo_organico_oficiais_masculinos': cenge_efetivo_organico_oficiais_masculinos,
        'cenge_efetivo_organico_oficiais_femininos': cenge_efetivo_organico_oficiais_femininos,
        'cenge_efetivo_organico_sargentos_masculinos': cenge_efetivo_organico_sargentos_masculinos,
        'cenge_efetivo_organico_sargentos_femininos': cenge_efetivo_organico_sargentos_femininos,
        'cenge_efetivo_organico_pracas_masculinos': cenge_efetivo_organico_pracas_masculinos,
        'cenge_efetivo_organico_pracas_femininos': cenge_efetivo_organico_pracas_femininos,
        'cenge_efetivo_organico_civis': cenge_efetivo_organico_civis,

        'cenge_efetivo_adido_oficiais': cenge_efetivo_adido_oficiais,
        'cenge_efetivo_adido_sargentos': cenge_efetivo_adido_sargentos,
        'cenge_efetivo_adido_pracas': cenge_efetivo_adido_pracas,
        'cenge_efetivo_adido_civis': cenge_efetivo_adido_civis,

        'cenge_sit_admin_colocado_oficiais': cenge_sit_admin_colocado_oficiais,
        'cenge_sit_admin_colocado_sargentos': cenge_sit_admin_colocado_sargentos,
        'cenge_sit_admin_colocado_pracas': cenge_sit_admin_colocado_pracas,

        'cenge_sit_admin_deslocado_oficiais': cenge_sit_admin_deslocado_oficiais,
        'cenge_sit_admin_deslocado_sargentos': cenge_sit_admin_deslocado_sargentos,
        'cenge_sit_admin_deslocado_pracas': cenge_sit_admin_deslocado_pracas,

        'cenge_indisponiveis_diligencias_oficiais': cenge_indisponiveis_diligencias_oficiais,
        'cenge_indisponiveis_diligencias_sargentos': cenge_indisponiveis_diligencias_sargentos,
        'cenge_indisponiveis_diligencias_pracas': cenge_indisponiveis_diligencias_pracas,
        'cenge_indisponiveis_diligencias_civis': cenge_indisponiveis_diligencias_civis,

        'cenge_indisponiveis_doentes_conv_oficiais': cenge_indisponiveis_doentes_conv_oficiais,
        'cenge_indisponiveis_doentes_conv_sargentos': cenge_indisponiveis_doentes_conv_sargentos,
        'cenge_indisponiveis_doentes_conv_pracas': cenge_indisponiveis_doentes_conv_pracas,
        'cenge_indisponiveis_doentes_conv_civis': cenge_indisponiveis_doentes_conv_civis,

        'cenge_indisponiveis_licenca_ferias_oficiais': cenge_indisponiveis_licenca_ferias_oficiais,
        'cenge_indisponiveis_licenca_ferias_sargentos': cenge_indisponiveis_licenca_ferias_sargentos,
        'cenge_indisponiveis_licenca_ferias_pracas': cenge_indisponiveis_licenca_ferias_pracas,
        'cenge_indisponiveis_licenca_ferias_civis': cenge_indisponiveis_licenca_ferias_civis,

        'cenge_indisponiveis_outras_situacoes_oficiais': cenge_indisponiveis_outras_situacoes_oficiais,
        'cenge_indisponiveis_outras_situacoes_sargentos': cenge_indisponiveis_outras_situacoes_sargentos,
        'cenge_indisponiveis_outras_situacoes_pracas': cenge_indisponiveis_outras_situacoes_pracas,
        'cenge_indisponiveis_outras_situacoes_civis': cenge_indisponiveis_outras_situacoes_civis,

        'cenge_existencias_oficiais': cenge_existencias_oficiais,
        'cenge_existencias_sargentos': cenge_existencias_sargentos,
        'cenge_existencias_pracas': cenge_existencias_pracas,
        'cenge_existencias_civis': cenge_existencias_civis,

        # CCS

        'ccs_efetivo_organico_oficiais_masculinos': ccs_efetivo_organico_oficiais_masculinos,
        'ccs_efetivo_organico_oficiais_femininos': ccs_efetivo_organico_oficiais_femininos,
        'ccs_efetivo_organico_sargentos_masculinos': ccs_efetivo_organico_sargentos_masculinos,
        'ccs_efetivo_organico_sargentos_femininos': ccs_efetivo_organico_sargentos_femininos,
        'ccs_efetivo_organico_pracas_masculinos': ccs_efetivo_organico_pracas_masculinos,
        'ccs_efetivo_organico_pracas_femininos': ccs_efetivo_organico_pracas_femininos,
        'ccs_efetivo_organico_civis': ccs_efetivo_organico_civis,

        'ccs_efetivo_adido_oficiais': ccs_efetivo_adido_oficiais,
        'ccs_efetivo_adido_sargentos': ccs_efetivo_adido_sargentos,
        'ccs_efetivo_adido_pracas': ccs_efetivo_adido_pracas,
        'ccs_efetivo_adido_civis': ccs_efetivo_adido_civis,

        'ccs_sit_admin_colocado_oficiais': ccs_sit_admin_colocado_oficiais,
        'ccs_sit_admin_colocado_sargentos': ccs_sit_admin_colocado_sargentos,
        'ccs_sit_admin_colocado_pracas': ccs_sit_admin_colocado_pracas,

        'ccs_sit_admin_deslocado_oficiais': ccs_sit_admin_deslocado_oficiais,
        'ccs_sit_admin_deslocado_sargentos': ccs_sit_admin_deslocado_sargentos,
        'ccs_sit_admin_deslocado_pracas': ccs_sit_admin_deslocado_pracas,

        'ccs_indisponiveis_diligencias_oficiais': ccs_indisponiveis_diligencias_oficiais,
        'ccs_indisponiveis_diligencias_sargentos': ccs_indisponiveis_diligencias_sargentos,
        'ccs_indisponiveis_diligencias_pracas': ccs_indisponiveis_diligencias_pracas,
        'ccs_indisponiveis_diligencias_civis': ccs_indisponiveis_diligencias_civis,

        'ccs_indisponiveis_doentes_conv_oficiais': ccs_indisponiveis_doentes_conv_oficiais,
        'ccs_indisponiveis_doentes_conv_sargentos': ccs_indisponiveis_doentes_conv_sargentos,
        'ccs_indisponiveis_doentes_conv_pracas': ccs_indisponiveis_doentes_conv_pracas,
        'ccs_indisponiveis_doentes_conv_civis': ccs_indisponiveis_doentes_conv_civis,

        'ccs_indisponiveis_licenca_ferias_oficiais': ccs_indisponiveis_licenca_ferias_oficiais,
        'ccs_indisponiveis_licenca_ferias_sargentos': ccs_indisponiveis_licenca_ferias_sargentos,
        'ccs_indisponiveis_licenca_ferias_pracas': ccs_indisponiveis_licenca_ferias_pracas,
        'ccs_indisponiveis_licenca_ferias_civis': ccs_indisponiveis_licenca_ferias_civis,

        'ccs_indisponiveis_outras_situacoes_oficiais': ccs_indisponiveis_outras_situacoes_oficiais,
        'ccs_indisponiveis_outras_situacoes_sargentos': ccs_indisponiveis_outras_situacoes_sargentos,
        'ccs_indisponiveis_outras_situacoes_pracas': ccs_indisponiveis_outras_situacoes_pracas,
        'ccs_indisponiveis_outras_situacoes_civis': ccs_indisponiveis_outras_situacoes_civis,

        'ccs_existencias_oficiais': ccs_existencias_oficiais,
        'ccs_existencias_sargentos': ccs_existencias_sargentos,
        'ccs_existencias_pracas': ccs_existencias_pracas,
        'ccs_existencias_civis': ccs_existencias_civis,

        # TOTAL - CCS

        'ccs_geral_soma_efetivo_organico_oficiais_masculinos': ccs_geral_soma_efetivo_organico_oficiais_masculinos,
        'ccs_geral_soma_efetivo_organico_oficiais_femininos': ccs_geral_soma_efetivo_organico_oficiais_femininos,
        'ccs_geral_soma_efetivo_organico_sargentos_masculinos': ccs_geral_soma_efetivo_organico_sargentos_masculinos,
        'ccs_geral_soma_efetivo_organico_sargentos_femininos': ccs_geral_soma_efetivo_organico_sargentos_femininos,
        'ccs_geral_soma_efetivo_organico_pracas_masculinos': ccs_geral_soma_efetivo_organico_pracas_masculinos,
        'ccs_geral_soma_efetivo_organico_pracas_femininos': ccs_geral_soma_efetivo_organico_pracas_femininos,
        'ccs_geral_soma_efetivo_organico_civis': ccs_geral_soma_efetivo_organico_civis,

        'ccs_geral_soma_efetivo_adido_oficiais': ccs_geral_soma_efetivo_adido_oficiais,
        'ccs_geral_soma_efetivo_adido_sargentos': ccs_geral_soma_efetivo_adido_sargentos,
        'ccs_geral_soma_efetivo_adido_pracas': ccs_geral_soma_efetivo_adido_pracas,
        'ccs_geral_soma_efetivo_adido_civis': ccs_geral_soma_efetivo_adido_civis,

        'ccs_geral_soma_sit_admin_colocado_oficiais': ccs_geral_soma_sit_admin_colocado_oficiais,
        'ccs_geral_soma_sit_admin_colocado_sargentos': ccs_geral_soma_sit_admin_colocado_sargentos,
        'ccs_geral_soma_sit_admin_colocado_pracas': ccs_geral_soma_sit_admin_colocado_pracas,

        'ccs_geral_soma_sit_admin_deslocado_oficiais': ccs_geral_soma_sit_admin_deslocado_oficiais,
        'ccs_geral_soma_sit_admin_deslocado_sargentos': ccs_geral_soma_sit_admin_deslocado_sargentos,
        'ccs_geral_soma_sit_admin_deslocado_pracas': ccs_geral_soma_sit_admin_deslocado_pracas,

        'ccs_geral_soma_indisponiveis_diligencias_oficiais': ccs_geral_soma_indisponiveis_diligencias_oficiais,
        'ccs_geral_soma_indisponiveis_diligencias_sargentos': ccs_geral_soma_indisponiveis_diligencias_sargentos,
        'ccs_geral_soma_indisponiveis_diligencias_pracas': ccs_geral_soma_indisponiveis_diligencias_pracas,
        'ccs_geral_soma_indisponiveis_diligencias_civis': ccs_geral_soma_indisponiveis_diligencias_civis,

        'ccs_geral_soma_indisponiveis_doentes_conv_oficiais': ccs_geral_soma_indisponiveis_doentes_conv_oficiais,
        'ccs_geral_soma_indisponiveis_doentes_conv_sargentos': ccs_geral_soma_indisponiveis_doentes_conv_sargentos,
        'ccs_geral_soma_indisponiveis_doentes_conv_pracas': ccs_geral_soma_indisponiveis_doentes_conv_pracas,
        'ccs_geral_soma_indisponiveis_doentes_conv_civis': ccs_geral_soma_indisponiveis_doentes_conv_civis,

        'ccs_geral_soma_indisponiveis_licenca_ferias_oficiais': ccs_geral_soma_indisponiveis_licenca_ferias_oficiais,
        'ccs_geral_soma_indisponiveis_licenca_ferias_sargentos': ccs_geral_soma_indisponiveis_licenca_ferias_sargentos,
        'ccs_geral_soma_indisponiveis_licenca_ferias_pracas': ccs_geral_soma_indisponiveis_licenca_ferias_pracas,
        'ccs_geral_soma_indisponiveis_licenca_ferias_civis': ccs_geral_soma_indisponiveis_licenca_ferias_civis,

        'ccs_geral_soma_indisponiveis_outras_situacoes_oficiais': ccs_geral_soma_indisponiveis_outras_situacoes_oficiais,
        'ccs_geral_soma_indisponiveis_outras_situacoes_sargentos': ccs_geral_soma_indisponiveis_outras_situacoes_sargentos,
        'ccs_geral_soma_indisponiveis_outras_situacoes_pracas': ccs_geral_soma_indisponiveis_outras_situacoes_pracas,
        'ccs_geral_soma_indisponiveis_outras_situacoes_civis': ccs_geral_soma_indisponiveis_outras_situacoes_civis,

        'ccs_geral_soma_existencias_oficiais': ccs_geral_soma_existencias_oficiais,
        'ccs_geral_soma_existencias_sargentos': ccs_geral_soma_existencias_sargentos,
        'ccs_geral_soma_existencias_pracas': ccs_geral_soma_existencias_pracas,
        'ccs_geral_soma_existencias_civis': ccs_geral_soma_existencias_civis,

        'ccs_geral_soma_efetivo_organico': ccs_geral_soma_efetivo_organico,
        'ccs_geral_soma_efetivo_adido': ccs_geral_soma_efetivo_adido,
        'ccs_geral_soma_sit_admin_colocado': ccs_geral_soma_sit_admin_colocado,
        'ccs_geral_soma_sit_admin_deslocado': ccs_geral_soma_sit_admin_deslocado,
        'ccs_geral_soma_indisponiveis_diligencias': ccs_geral_soma_indisponiveis_diligencias,
        'ccs_geral_soma_indisponiveis_doentes_conv': ccs_geral_soma_indisponiveis_doentes_conv,
        'ccs_geral_soma_indisponiveis_licenca_ferias': ccs_geral_soma_indisponiveis_licenca_ferias,
        'ccs_geral_soma_indisponiveis_outras_situacoes': ccs_geral_soma_indisponiveis_outras_situacoes,
        'ccs_geral_soma_existencias': ccs_geral_soma_existencias,
        'feriados_anuais': feriados_anuais,
    }

    return render(request, 'qop/resumo.html', context)
