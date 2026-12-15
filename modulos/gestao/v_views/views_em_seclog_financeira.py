from django import forms
from django.template.loader import render_to_string
from django.http import JsonResponse
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_em_seclog_financeira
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
from modulos.anos import anos_aplicacao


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
    valor_km = get_object_or_404(ValorKmVAP, id=pk)
    form = ValorKmVAPForm(request.POST or None, instance=valor_km)
    for campo in ('ordem', 'motivo_codigo', 'motivo'):
        if campo in form.fields:
            form.fields[campo].widget = forms.HiddenInput()
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Editar valor ao km', reverse('em_seclog_financeira_vap_valor_km_editar', kwargs={'pk': pk}),
                              subtitulo=f'{valor_km.motivo_codigo or ""} - {valor_km.motivo or ""}')


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_distancias(request, pk=None):
    distancias = DestinoGuiasMarchaDistancias.objects.all().order_by('destino')
    context = {
        'distancias': distancias,
    }
    return render(request, 'gestao/em/seclog/financeira/vap/distancias/index.html', context)


def _seclog_modal_form(request, form, titulo, action_url, subtitulo='', largos=()):
    """Modal genérico da SecLog: {success: false, html} com o formulário."""
    html = render_to_string('gestao/em/seclog/modals/_form.html', {
        'form': form, 'titulo': titulo, 'subtitulo': subtitulo, 'action_url': action_url, 'largos': largos,
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


def _seclog_modal_apagar(request, pergunta, action_url, aviso='', bloquear=False, titulo='Apagar'):
    html = render_to_string('gestao/em/seclog/modals/_apagar.html', {
        'pergunta': pergunta, 'aviso': aviso, 'action_url': action_url, 'bloquear': bloquear, 'titulo': titulo,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_distancias_adicionar(request):
    form = DestinoGuiasMarchaDistanciasForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Adicionar destino', reverse('em_seclog_financeira_vap_distancias_adicionar'))


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_distancias_editar(request, pk=None):
    distancia = get_object_or_404(DestinoGuiasMarchaDistancias, id=pk)
    form = DestinoGuiasMarchaDistanciasForm(request.POST or None, instance=distancia)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Editar destino', reverse('em_seclog_financeira_vap_distancias_editar', kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_distancias_apagar(request, pk=None):
    distancia = get_object_or_404(DestinoGuiasMarchaDistancias, id=pk)
    if request.method == 'POST':
        distancia.delete()
        return JsonResponse({'success': True})
    from modulos.administracao.models import DestinoGuiasMarcha
    n = DestinoGuiasMarcha.objects.filter(distancia_vap=distancia).count()
    aviso = f'Este destino está associado a {n} destino(s) de guias de marcha, que ficam sem distância.' if n else ''
    return _seclog_modal_apagar(request, f'Tem a certeza que pretende apagar o destino {distancia.destino}?',
                                reverse('em_seclog_financeira_vap_distancias_apagar', kwargs={'pk': pk}), aviso, titulo='Apagar destino')


def _filtrar_estado_vap(vap, estado):
    from modulos.gestao.v_views.views_em_seclog_financeira_vp import filtrar_estado
    return filtrar_estado(vap, estado)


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
        (Q(estado="") | Q(estado__isnull=True))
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
        'anos': anos_aplicacao(),
        'vap': _filtrar_estado_vap(vap, request.GET.get('estado', '')).select_related('guia_marcha__para_pedido__distancia_vap'),
        'estado': request.GET.get('estado', ''),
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
    vap = get_object_or_404(GuiasMarchaPedidoVAP.objects.select_related('guia_marcha'), id=pk)
    form = GuiasMarchaPedidoVAPEstadoModalForm(request.POST or None, instance=vap)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    subtitulo = f'Guia de Marcha {vap.guia_marcha}' if vap.guia_marcha_id else ''
    return _seclog_modal_form(request, form, 'Estado do pedido', reverse('em_seclog_financeira_vap_estado', kwargs={'pk': pk}),
                              subtitulo=subtitulo, largos=('observacoes',))


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')
def em_seclog_financeira_vap_conta_corrente(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk)
    form = GuiasMarchaPedidoVAPContaCorrenteForm(request.POST or None, request.FILES or None, instance=vap)
    # campos mostrados na barra superior, fora do <form>: ligam-se pelo atributo form
    for campo in ('conta_corrente', 'ida_volta', 'data_regresso_gm', 'distancia_manual'):
        form.fields[campo].widget.attrs.update({'form': 'vap-cc-form', 'class': 'form-control form-control-sm' if campo != 'ida_volta' else 'form-check-input'})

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
