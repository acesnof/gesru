from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q
from modulos.qop.models import QOPCargoPostoPessoal
from django.db.models import Max
from django.contrib.auth.models import User
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Count
from datetime import date, timedelta
from datetime import datetime
from modulos.gestao.models import *
from django.db.models import Sum, F, DecimalField, Case, When, Value
from calendar import monthrange
from collections import defaultdict
from modulos.administracao.forms import *


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_dashboard(request):
    context = {}

    return render(request, 'gestao/em/seclog/financeira/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_valor_km(request):
    valores_km = ValorKmVAP.objects.all()

    context = {
        'valores_km': valores_km,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/valores_km/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_valor_km_editar(request, pk=None):
    valores_km = ValorKmVAP.objects.all()
    valor_km_editar = 1
    valor_km = get_object_or_404(ValorKmVAP, id=pk)

    form = ValorKmVAPForm(request.POST or None, request.FILES or None, instance=valor_km)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Valor atualizado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_financeira_vap_valor_km"))

    context = {
        'form': form,
        'valor_km': valor_km,
        'valores_km': valores_km,
        'valor_km_editar': valor_km_editar,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/valores_km/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_distancias(request, pk=None):
    distancias = DestinoGuiasMarchaDistancias.objects.all()
    context = {
        'distancias': distancias,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/distancias/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_distancias_adicionar(request):
    distancias_adicionar = 1
    distancias = DestinoGuiasMarchaDistancias.objects.all()
    form = DestinoGuiasMarchaDistanciasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Distância adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_financeira_vap_distancias"))

    context = {
        'form': form,
        'distancias': distancias,
        'distancias_adicionar': distancias_adicionar,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/distancias/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_distancias_editar(request, pk=None):
    distancias_editar = 1
    distancias = DestinoGuiasMarchaDistancias.objects.all()
    distancia = get_object_or_404(DestinoGuiasMarchaDistancias, id=pk)
    form = DestinoGuiasMarchaDistanciasForm(request.POST or None, request.FILES or None, instance=distancia)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Distância editada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_financeira_vap_distancias"))

    context = {
        'form': form,
        'distancias': distancias,
        'distancias_editar': distancias_editar,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/distancias/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap(request):
    ano_atual = timezone.now().year

    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        ano_escolhido = get_ano
    else:
        ano_escolhido = int(ano_atual)

    vap = GuiasMarchaPedidoVAP.objects.filter(data__year=ano_escolhido)

    nr_vap_aguarda_gm = GuiasMarchaPedidoVAP.objects.filter(
        Q(data__year=ano_escolhido) &
        Q(estado="") | Q(estado__isnull=True)
    ).count()

    nr_vap_em_processamento = GuiasMarchaPedidoVAP.objects.filter(
        Q(data__year=ano_escolhido) &
        Q(estado="Em processamento")
    ).count()

    nr_vap_processado = GuiasMarchaPedidoVAP.objects.filter(
        Q(data__year=ano_escolhido) &
        Q(estado="Processado")
    ).count()

    nr_vap_anulado = GuiasMarchaPedidoVAP.objects.filter(
        Q(data__year=ano_escolhido) &
        Q(estado="Anulado")
    ).count()

    context = {
        'ano_escolhido': ano_escolhido,
        'vap': vap,
        'nr_vap_aguarda_gm': nr_vap_aguarda_gm,
        'nr_vap_em_processamento': nr_vap_em_processamento,
        'nr_vap_processado': nr_vap_processado,
        'nr_vap_anulado': nr_vap_anulado,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_guia_marcha_imprimir(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)

    context = {
        'guia_marcha': guia_marcha,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/guia_marcha.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_estado(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk)
    valor_km = ValorKmVAP.objects.all()
    quantidade_transportados = vap.contar_transportados()

    form = GuiasMarchaPedidoVAPEstadoForm(request.POST or None, request.FILES or None, instance=vap)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Informação atualizada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_financeira_vap"))

    context = {
        'vap': vap,
        'form': form,
        'feriados_anuais': feriados_anuais,
        'valor_km': valor_km,
        'quantidade_transportados': quantidade_transportados,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/editar_estado.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_conta_corrente(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk)
    form = GuiasMarchaPedidoVAPContaCorrenteForm(request.POST or None, request.FILES or None, instance=vap)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Conta Corrente validada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_financeira_vap_conta_corrente", kwargs={'pk': pk}))

    valor_km = ValorKmVAP.objects.all()

    quantidade_transportados = vap.contar_transportados()

    context = {
        'vap': vap,
        'form': form,
        'feriados_anuais': feriados_anuais,
        'valor_km': valor_km,
        'quantidade_transportados': quantidade_transportados,
    }

    return render(request, 'gestao/em/seclog/financeira/vap/conta_corrente.html', context)
