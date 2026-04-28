from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.filters import *
from django.db.models import Q
from modulos.qop.models import *
from modulos.qop.decorators import admin_qop
from modulos.qop.forms import QOPCargoPostoPessoalAdminForm
from modulos.qop.filters import *


@login_required(login_url="/login/")
@user_passes_test(admin_qop, login_url='/acesso_negado/')
def qop_admin(request):
    return render(request, 'qop/admin/index.html')


from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import F
from django.shortcuts import render


@login_required(login_url="/login/")
@user_passes_test(admin_qop, login_url='/acesso_negado/')
def qop_admin_cpp(request):
    cargos_postos_pessoal = (
        QOPCargoPostoPessoal.objects
        .select_related("qop", "referencia")  # evita N+1 no template
        .order_by(
            F("qop__referencia").asc(nulls_last=True),
            F("referencia__referencia").asc(nulls_last=True),
            F("numero_ordem").asc(nulls_last=True),
            "id"  # desempate estável
        )
    )

    cpp_filter = CPPFilter(request.GET, queryset=cargos_postos_pessoal)

    context = {
        "cpp_filter": cpp_filter,
    }
    return render(request, "qop/admin/cpp/index.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_qop, login_url='/acesso_negado/')
def qop_admin_cpp_adicionar(request):
    form = QOPCargoPostoPessoalAdminForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Cargo/Posto/Pessoa adicionado com sucesso!')
        return HttpResponseRedirect(reverse("qop_admin_cpp_adicionar"))

    context = {
        "form": form,
    }

    return render(request, 'qop/admin/cpp/adicionar.html', context)


# QOP - CompGE - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_qop, login_url='/acesso_negado/')
def qop_admin_cpp_editar(request, pk=None):
    cpp = get_object_or_404(QOPCargoPostoPessoal, id=pk)
    form = QOPCargoPostoPessoalAdminForm(request.POST or None, request.FILES or None, instance=cpp)

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Cargo/Posto/Pessoa adicionado com sucesso!')
        return HttpResponseRedirect(reverse("qop_admin_cpp"))
    context = {
        "form": form,
    }

    return render(request, 'qop/admin/cpp/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_qop, login_url='/acesso_negado/')
def qop_admin_cpp_apagar(request, pk=None):
    cpp = get_object_or_404(QOPCargoPostoPessoal, id=pk)

    if request.method == 'POST':
        cpp.delete()
        messages.success(request, 'Cargo/Posto/Pessoa apagado com sucesso!')
        return HttpResponseRedirect(reverse("qop_admin_cpp"))

    context = {
        "cpp": cpp,
    }

    return render(request, 'qop/admin/cpp/apagar.html', context)
