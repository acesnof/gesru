from django.http import JsonResponse, Http404
from django.template.loader import render_to_string
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_ccs_secretaria
from django.db.models import Q


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url='/acesso_negado/')
def ccs_controlo_horario_civis_lista(request):
    subun_ccs = 1
    hoje = timezone.localdate()

    mostrar_todos = request.GET.get("mostrar", "atuais") == "todos"

    civis = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)
        ) &
        (
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True)
        )
    ).select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_foto",
    ).prefetch_related(
        "user__pessoa_vinculada_horario_civis",
        "user__pessoa_vinculada_horario_civis__periodos",
    ).order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )

    linhas = []

    for pessoa in civis:
        user = pessoa.user

        horarios = list(
            user.pessoa_vinculada_horario_civis.all().order_by("-data_inicio", "-id")
        )

        horario_atual = None

        for horario in horarios:
            if horario.data_inicio <= hoje <= horario.data_fim:
                horario_atual = horario
                break

        if mostrar_todos:
            if horarios:
                for horario in horarios:
                    linhas.append({
                        "user": user,
                        "pessoa": pessoa,
                        "horario": horario,
                        "horario_atual": horario_atual,
                        "linha_atual": horario_atual and horario.id == horario_atual.id,
                        "mostrar_botao_adicionar": horario_atual and horario.id == horario_atual.id,
                    })
            else:
                linhas.append({
                    "user": user,
                    "pessoa": pessoa,
                    "horario": None,
                    "horario_atual": None,
                    "linha_atual": False,
                    "mostrar_botao_adicionar": True,
                })
        else:
            linhas.append({
                "user": user,
                "pessoa": pessoa,
                "horario": horario_atual,
                "horario_atual": horario_atual,
                "linha_atual": bool(horario_atual),
                "mostrar_botao_adicionar": True,
            })

    context = {
        "subun_ccs": subun_ccs,
        "linhas": linhas,
        "mostrar_todos": mostrar_todos,
        "hoje": hoje,

        "url_lista": "ccs_controlo_horario_civis_lista",
        "url_adicionar": "ccs_controlo_horario_civis_adicionar",
        "url_editar": "ccs_controlo_horario_civis_editar",
        "url_apagar": "ccs_controlo_horario_civis_apagar",
    }

    return render(
        request,
        "gestao/comum/controlo/horario_civis/lista.html",
        context
    )


def _user_civil_ou_404(user_id):
    return get_object_or_404(
        User.objects.select_related(
            "pessoa_vinculada",
            "pessoa_vinculada_identificacao",
            "pessoa_vinculada_identificacao__situacao_geral",
        ),
        id=user_id,
        pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil"
    )


def _ajax_obrigatorio(request):
    if request.headers.get("x-requested-with") != "XMLHttpRequest":
        raise Http404


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url='/acesso_negado/')
def ccs_controlo_horario_civis_adicionar(request, user_id):
    _ajax_obrigatorio(request)

    user_civil = _user_civil_ou_404(user_id)

    horario = PessoaVinculadaHorarioCivis(user=user_civil)

    if request.method == "POST":
        form = PessoaVinculadaHorarioCivisForm(
            request.POST,
            instance=horario,
            user_civil=user_civil
        )

        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            request.POST,
            instance=horario,
            prefix="periodos"
        )

        if form.is_valid() and formset.is_valid():
            horario = form.save(commit=False)
            horario.user = user_civil
            horario.save()

            formset.instance = horario
            formset.save()

            return JsonResponse({"success": True})

    else:
        form = PessoaVinculadaHorarioCivisForm(
            instance=horario,
            user_civil=user_civil
        )

        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            instance=horario,
            prefix="periodos"
        )

    html = render_to_string(
        "gestao/comum/controlo/horario_civis/modal_form.html",
        {
            "form": form,
            "formset": formset,
            "user_civil": user_civil,
            "titulo_modal": "Adicionar Horário Civil",
            "url_submit": request.path,
            "horario": None,
        },
        request=request
    )

    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url='/acesso_negado/')
def ccs_controlo_horario_civis_editar(request, user_id, horario_id):
    _ajax_obrigatorio(request)

    user_civil = _user_civil_ou_404(user_id)

    horario = get_object_or_404(
        PessoaVinculadaHorarioCivis.objects.prefetch_related("periodos"),
        id=horario_id,
        user=user_civil
    )

    if request.method == "POST":
        form = PessoaVinculadaHorarioCivisForm(
            request.POST,
            instance=horario,
            user_civil=user_civil
        )
        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            request.POST,
            instance=horario
        )

        if form.is_valid() and formset.is_valid():
            horario = form.save(commit=False)
            horario.user = user_civil
            horario.full_clean()
            horario.save()
            formset.save()

            return JsonResponse({"success": True})

    else:
        form = PessoaVinculadaHorarioCivisForm(
            instance=horario,
            user_civil=user_civil
        )
        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(instance=horario)

    html = render_to_string(
        "gestao/comum/controlo/horario_civis/modal_form.html",
        {
            "form": form,
            "formset": formset,
            "user_civil": user_civil,
            "titulo_modal": "Editar Horário Civil",
            "url_submit": request.path,
            "horario": horario,
        },
        request=request
    )

    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_ccs_secretaria, login_url='/acesso_negado/')
def ccs_controlo_horario_civis_apagar(request, user_id, horario_id):
    _ajax_obrigatorio(request)

    if request.method != "POST":
        return JsonResponse({"success": False}, status=405)

    user_civil = _user_civil_ou_404(user_id)

    horario = get_object_or_404(
        PessoaVinculadaHorarioCivis,
        id=horario_id,
        user=user_civil
    )

    horario.delete()

    return JsonResponse({"success": True})
