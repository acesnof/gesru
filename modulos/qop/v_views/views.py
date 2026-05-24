from django.db.models import Q, F, Prefetch
from modulos.qop.decorators import *
from django.views.decorators.http import require_POST
from modulos.qop.forms import *
from modulos.qop.models import *
from django.contrib.auth.decorators import login_required, user_passes_test
from django.forms import modelformset_factory
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from modulos.qop.forms import QOPResumoThresholdForm, BaseQOPResumoThresholdFormSet
from modulos.gestao.models import CategoriasMilitares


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

            cargos = list(cargos)

            acumulacoes_origem_por_cargo_id = {}

            for cargo in cargos:
                for acumulado in cargo.acumulacao.all():
                    acumulacoes_origem_por_cargo_id.setdefault(acumulado.id, []).append(cargo.numero_ordem)

            for cargo in cargos:
                cargo.acumulacoes_origem = acumulacoes_origem_por_cargo_id.get(cargo.id, [])
                cargo.tem_nota_eop = any(nota.id == 9 for nota in cargo.notas.all())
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
        "desativado": funcao_organica.desativado,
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
@user_passes_test(
    lambda u: u.groups.filter(name="ADMIN Administradores").exists(),
    login_url="/acesso_negado/"
)
@require_POST
def ajax_qop_atribuicao_apagar(request, pk):
    funcao_organica = get_object_or_404(
        QOPCargoPostoPessoal,
        pk=pk
    )

    funcao_organica.delete()

    return JsonResponse({
        "success": True,
        "message": "Posição apagada com sucesso!",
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


@login_required(login_url="/login/")
@user_passes_test(admin_qop_consultas, login_url="/acesso_negado/")
def qop_resumo(request):
    qops = QOP.objects.filter(ativo=True).order_by("referencia", "nome")

    context = {
        "qops": qops,
    }

    return render(request, "qop/resumo.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_qop_consultas, login_url="/acesso_negado/")
def ajax_qop_resumo_thresholds(request):
    thresholds_count = QOPResumoThreshold.objects.count()
    extra_forms = max(0, 5 - thresholds_count)

    ThresholdFormSet = modelformset_factory(
        QOPResumoThreshold,
        form=QOPResumoThresholdForm,
        formset=BaseQOPResumoThresholdFormSet,
        extra=extra_forms,
        max_num=5,
        can_delete=True,
    )

    queryset = QOPResumoThreshold.objects.all().order_by("valor_minimo")

    if request.method == "POST":
        formset = ThresholdFormSet(request.POST, queryset=queryset)

        if formset.is_valid():
            formset.save()

            return JsonResponse({
                "success": True,
                "message": "Thresholds atualizados com sucesso.",
            })

        html = render_to_string(
            "qop/partials/_thresholds_modal.html",
            {"formset": formset},
            request=request,
        )

        return JsonResponse({
            "success": False,
            "html": html,
        })

    formset = ThresholdFormSet(queryset=queryset)

    html = render_to_string(
        "qop/partials/_thresholds_modal.html",
        {"formset": formset},
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_qop_consultas, login_url="/acesso_negado/")
def ajax_qop_resumo(request, qop_id):
    qop = get_object_or_404(QOP, pk=qop_id, ativo=True)

    cargos = list(
        QOPCargoPostoPessoal.objects
        .filter(qop=qop, numero_ordem__isnull=False)
        .select_related(
            "referencia",
            "pessoa_vinculada",
            "pessoa_vinculada__user",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao",
            "pessoa_vinculada__user__pessoa_vinculada_identificacao__situacao_atual",
        )
        .prefetch_related(
            "notas",
            "acumulacao",
            "posto",
            "posto__situacao_geral",
        )
    )

    referencias = list(
        QOPReferenciaOrgao.objects
        .filter(qop=qop)
        .select_related("referencia_superior")
        .order_by("referencia")
    )

    referencias_por_codigo = {}

    for ref in referencias:
        ref_txt = (ref.referencia or "").strip()

        if ref_txt.isdigit() and len(ref_txt) == 2:
            referencias_por_codigo[ref_txt] = ref

    referencias_principais = list(referencias_por_codigo.values())

    categorias_militares = (
        CategoriasMilitares.objects
        .prefetch_related("postos_categorias_civis")
        .all()
    )

    categoria_por_posto_id = {}

    for categoria_militar in categorias_militares:
        for posto in categoria_militar.postos_categorias_civis.all():
            categoria_por_posto_id[posto.id] = categoria_militar.extenso

    cargos_por_id = {cargo.id: cargo for cargo in cargos}

    grupos = []
    cargos_ja_processados = set()

    for cargo in cargos:
        if cargo.id in cargos_ja_processados:
            continue

        grupo_ids = set()
        fila = [cargo]

        while fila:
            atual = fila.pop()

            if atual.id in grupo_ids:
                continue

            grupo_ids.add(atual.id)

            for acumulado in atual.acumulacao.all():
                if acumulado.id in cargos_por_id and acumulado.id not in grupo_ids:
                    fila.append(cargos_por_id[acumulado.id])

            for outro_cargo in cargos:
                acumulados_outro_ids = [
                    acumulado.id
                    for acumulado in outro_cargo.acumulacao.all()
                ]

                if atual.id in acumulados_outro_ids and outro_cargo.id not in grupo_ids:
                    fila.append(outro_cargo)

        cargos_ja_processados.update(grupo_ids)

        grupo_cargos = [
            cargos_por_id[cargo_id]
            for cargo_id in grupo_ids
            if cargo_id in cargos_por_id
        ]

        grupo_cargos = sorted(
            grupo_cargos,
            key=lambda x: (
                x.numero_ordem if x.numero_ordem is not None else 999999,
                x.id,
            )
        )

        grupos.append(grupo_cargos)

    thresholds = list(
        QOPResumoThreshold.objects
        .filter(ativo=True)
        .order_by("valor_minimo")
    )

    def obter_cor_threshold(percentagem_valor):
        for threshold in thresholds:
            if threshold.valor_minimo <= percentagem_valor <= threshold.valor_maximo:
                return threshold.cor

        return ""

    def percentagem(valor, total):
        if not total:
            return "", 0

        valor_percentagem = round((valor / total) * 100, 2)
        texto = f"{valor_percentagem:.1f}%".replace(".", ",")

        return texto, valor_percentagem

    def obter_referencia_principal(referencia):
        if not referencia or not referencia.referencia:
            return None

        ref_txt = referencia.referencia.strip()
        codigo_principal = ref_txt.split(".")[0]

        return referencias_por_codigo.get(codigo_principal)

    def obter_categoria_cargo(cargo):
        for posto in cargo.posto.all():
            if posto.situacao_geral and posto.situacao_geral.situacao_geral == "Civil":
                return "civis"

            categoria_extenso = categoria_por_posto_id.get(posto.id)

            if categoria_extenso == "Oficial":
                return "oficiais"

            if categoria_extenso == "Sargento":
                return "sargentos"

            if categoria_extenso == "Praça":
                return "pracas"

        return None

    def cargo_esta_preenchido(cargo):
        if not cargo.pessoa_vinculada:
            return False

        try:
            situacao_atual = (
                cargo.pessoa_vinculada
                .user
                .pessoa_vinculada_identificacao
                .situacao_atual
                .situacao_atual
            )
        except Exception:
            situacao_atual = ""

        return situacao_atual == "Ativo"

    def escolher_cargo_principal_do_grupo(grupo):
        cargos_primarios = [
            cargo for cargo in grupo
            if cargo.posicao_primaria is True
        ]

        if cargos_primarios:
            return sorted(
                cargos_primarios,
                key=lambda x: (
                    x.numero_ordem if x.numero_ordem is not None else 999999,
                    x.id,
                )
            )[0]

        return sorted(
            grupo,
            key=lambda x: (
                x.numero_ordem if x.numero_ordem is not None else 999999,
                x.id,
            )
        )[0]

    def nova_linha(ref):
        return {
            "referencia": ref,
            "oficiais": 0,
            "sargentos": 0,
            "pracas": 0,
            "civis": 0,
            "total": 0,
        }

    resumo_por_referencia = {}
    ocupado_por_referencia = {}

    for ref in referencias_principais:
        resumo_por_referencia[ref.id] = nova_linha(ref)
        ocupado_por_referencia[ref.id] = nova_linha(ref)

    total_geral = {
        "oficiais": 0,
        "sargentos": 0,
        "pracas": 0,
        "civis": 0,
        "total": 0,
    }

    total_ocupado = {
        "oficiais": 0,
        "sargentos": 0,
        "pracas": 0,
        "civis": 0,
        "total": 0,
    }

    for grupo in grupos:
        if not grupo:
            continue

        cargo_principal = escolher_cargo_principal_do_grupo(grupo)

        if cargo_principal.desativado:
            continue

        tem_eop = cargo_principal.notas.filter(id=9).exists()

        if tem_eop:
            continue

        categoria = obter_categoria_cargo(cargo_principal)

        if not categoria:
            continue

        ref_principal = obter_referencia_principal(cargo_principal.referencia)

        if not ref_principal:
            continue

        if ref_principal.id not in resumo_por_referencia:
            resumo_por_referencia[ref_principal.id] = nova_linha(ref_principal)
            ocupado_por_referencia[ref_principal.id] = nova_linha(ref_principal)

        resumo_por_referencia[ref_principal.id][categoria] += 1
        resumo_por_referencia[ref_principal.id]["total"] += 1

        total_geral[categoria] += 1
        total_geral["total"] += 1

        if cargo_esta_preenchido(cargo_principal):
            ocupado_por_referencia[ref_principal.id][categoria] += 1
            ocupado_por_referencia[ref_principal.id]["total"] += 1

            total_ocupado[categoria] += 1
            total_ocupado["total"] += 1

    linhas_resumo = list(resumo_por_referencia.values())
    linhas_ocupado = []

    for linha in linhas_resumo:
        ref_id = linha["referencia"].id

        ocupada = ocupado_por_referencia.get(
            ref_id,
            nova_linha(linha["referencia"])
        )

        perc_oficiais, perc_num_oficiais = percentagem(ocupada["oficiais"], linha["oficiais"])
        perc_sargentos, perc_num_sargentos = percentagem(ocupada["sargentos"], linha["sargentos"])
        perc_pracas, perc_num_pracas = percentagem(ocupada["pracas"], linha["pracas"])
        perc_civis, perc_num_civis = percentagem(ocupada["civis"], linha["civis"])
        perc_total, perc_num_total = percentagem(ocupada["total"], linha["total"])

        linhas_ocupado.append({
            "referencia": linha["referencia"],

            "oficiais": ocupada["oficiais"],
            "sargentos": ocupada["sargentos"],
            "pracas": ocupada["pracas"],
            "civis": ocupada["civis"],
            "total": ocupada["total"],

            "total_oficiais": linha["oficiais"],
            "total_sargentos": linha["sargentos"],
            "total_pracas": linha["pracas"],
            "total_civis": linha["civis"],
            "total_total": linha["total"],

            "perc_oficiais": perc_oficiais,
            "perc_sargentos": perc_sargentos,
            "perc_pracas": perc_pracas,
            "perc_civis": perc_civis,
            "perc_total": perc_total,

            "cor_oficiais": obter_cor_threshold(perc_num_oficiais) if linha["oficiais"] > 0 else "",
            "cor_sargentos": obter_cor_threshold(perc_num_sargentos) if linha["sargentos"] > 0 else "",
            "cor_pracas": obter_cor_threshold(perc_num_pracas) if linha["pracas"] > 0 else "",
            "cor_civis": obter_cor_threshold(perc_num_civis) if linha["civis"] > 0 else "",
            "cor_total": obter_cor_threshold(perc_num_total) if linha["total"] > 0 else "",
        })

    total_ocupado["perc_oficiais"], total_ocupado["perc_num_oficiais"] = percentagem(
        total_ocupado["oficiais"],
        total_geral["oficiais"]
    )

    total_ocupado["perc_sargentos"], total_ocupado["perc_num_sargentos"] = percentagem(
        total_ocupado["sargentos"],
        total_geral["sargentos"]
    )

    total_ocupado["perc_pracas"], total_ocupado["perc_num_pracas"] = percentagem(
        total_ocupado["pracas"],
        total_geral["pracas"]
    )

    total_ocupado["perc_civis"], total_ocupado["perc_num_civis"] = percentagem(
        total_ocupado["civis"],
        total_geral["civis"]
    )

    total_ocupado["perc_total"], total_ocupado["perc_num_total"] = percentagem(
        total_ocupado["total"],
        total_geral["total"]
    )

    total_ocupado["cor_oficiais"] = obter_cor_threshold(total_ocupado["perc_num_oficiais"]) if total_geral["oficiais"] > 0 else ""
    total_ocupado["cor_sargentos"] = obter_cor_threshold(total_ocupado["perc_num_sargentos"]) if total_geral["sargentos"] > 0 else ""
    total_ocupado["cor_pracas"] = obter_cor_threshold(total_ocupado["perc_num_pracas"]) if total_geral["pracas"] > 0 else ""
    total_ocupado["cor_civis"] = obter_cor_threshold(total_ocupado["perc_num_civis"]) if total_geral["civis"] > 0 else ""
    total_ocupado["cor_total"] = obter_cor_threshold(total_ocupado["perc_num_total"]) if total_geral["total"] > 0 else ""

    context = {
        "qop": qop,
        "linhas_resumo": linhas_resumo,
        "linhas_ocupado": linhas_ocupado,
        "total_geral": total_geral,
        "total_ocupado": total_ocupado,
    }

    html = render_to_string(
        "qop/partials/_resumo_qop.html",
        context,
        request=request,
    )

    return JsonResponse({
        "success": True,
        "html": html,
    })
