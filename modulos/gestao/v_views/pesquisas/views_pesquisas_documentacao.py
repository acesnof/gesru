from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST

from modulos.administracao.forms import ArtigosPassaportesForm
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_em_secpes_pessoal_sarg_pessoal
from django.contrib.auth import update_session_auth_hash
from django.db.models import Q, F, Count
from datetime import timedelta
from modulos.qop.models import *


@login_required(login_url="/login/")
def pesquisas_documentacao_artigos(request):

    artigos = ArtigosPassaportes.objects.all().exclude(Q(artigo__isnull=True) | Q(artigo="") | Q(anulado=True))

    context = {
        'artigos': artigos,
    }

    return render(request, 'gestao/pesquisas/documentacao/artigos.html', context)

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def pesquisas_documentacao_artigos_global(request):
    lista_global = 1
    artigos = ArtigosPassaportes.objects.all()

    context = {
        'lista_global': lista_global,
        'artigos': artigos,
    }

    return render(request, 'gestao/pesquisas/documentacao/artigos.html', context)

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def pesquisas_documentacao_artigos_adicionar(request):

    artigo_adicionar_editar = 1

    artigos = ArtigosPassaportes.objects.all()

    form = ArtigosPassaportesForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Artigo editado com sucesso')
        return HttpResponseRedirect(reverse("pesquisas_documentacao_artigos"))

    context = {
        'artigo_adicionar_editar': artigo_adicionar_editar,
        'form': form,
        'artigos': artigos,
    }

    return render(request, 'gestao/pesquisas/documentacao/artigos.html', context)

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def pesquisas_documentacao_artigos_editar(request, pk=None):

    artigo_adicionar_editar = 1

    artigo = get_object_or_404(ArtigosPassaportes, id=pk)

    form = ArtigosPassaportesForm(request.POST or None, request.FILES or None, instance=artigo)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Artigo editado com sucesso')
        return HttpResponseRedirect(reverse("pesquisas_documentacao_artigos"))

    context = {
        'artigo_adicionar_editar': artigo_adicionar_editar,
        'form': form,
        'artigo': artigo,
    }

    return render(request, 'gestao/pesquisas/documentacao/artigos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_POST
def pesquisas_documentacao_artigos_apagar(request, pk=None):
    get_object_or_404(ArtigosPassaportes, id=pk).delete()
    messages.success(request, "Artigo apagado.")
    if request.POST.get("lista_global") == "1":
        return HttpResponseRedirect(reverse("pesquisas_documentacao_artigos_global"))
    return HttpResponseRedirect(reverse("pesquisas_documentacao_artigos"))
