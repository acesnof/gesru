from django.contrib import messages
from django.http import HttpResponseRedirect
from modulos.gestao.forms import *
from modulos.permissoes import admin_btm_ctmap_secretaria
from modulos.gestao.models import *
from django.utils import timezone
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from modulos.gestao.templates_secretarias import render_secretaria
from django.shortcuts import render
from django.shortcuts import get_object_or_404
from django.urls import reverse
from modulos.anos import anos_aplicacao


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_guia_marcha(request):
    subun_btm_ctmap = 1
    get_ano = request.GET.get('get_ano')
    anos = anos_aplicacao()
    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = int(timezone.now().year)

    guias_marcha = GuiasMarcha.objects.filter(
        Q(ano=ano_escolhido) &
        Q(individual_pedido__user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(individual_pedido__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
        Q(individual_pedido__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    ).order_by('-ano', '-numero')

    guias_vap_info = []
    for guia in guias_marcha:
        vap = GuiasMarchaPedidoVAP.objects.filter(guia_marcha=guia).first()
        guias_vap_info.append({
            'guia': guia,
            'vap': vap
        })

    context = {
        "anos": anos,
        'subun_btm_ctmap': subun_btm_ctmap,
        'guias_marcha': guias_marcha,
        'ano_escolhido': ano_escolhido,
        'guias_vap_info': guias_vap_info,
    }
    return render(request, 'gestao/comum/gestao_efetivos/guias_marcha/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_guia_marcha_imprimir(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)

    context = {
        'guia_marcha': guia_marcha,
    }

    return render(request, 'gestao/comum/gestao_efetivos/guias_marcha/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_guia_marcha_vap_adicionar(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)

    form = GuiasMarchaPedidoVAPForm(request.POST or None, request.FILES or None, initial={'guia_marcha': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de VAP adicionado com sucesso!')
        return HttpResponseRedirect(reverse("btm_ctmap_secretaria_gestao_guia_marcha"))

    context = {
        "form": form,
        "guia_marcha": guia_marcha,
    }

    return render_secretaria(request, 'gestao/comum/gestao_efetivos/guias_marcha/vap/adicionar.html', context, area="btm_ctmap")


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_guia_marcha_vap_editar(request, pk=None):
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk)
    valor_km = ValorKmVAP.objects.all()
    quantidade_transportados = vap.contar_transportados()

    form = GuiasMarchaPedidoVAPForm(request.POST or None, request.FILES or None, instance=vap)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de VAP editado com sucesso!')
        return HttpResponseRedirect(reverse("btm_ctmap_secretaria_gestao_guia_marcha_vap_editar", kwargs={'pk': pk}))

    context = {
        "form": form,
        "vap": vap,
        "valor_km": valor_km,
        "quantidade_transportados": quantidade_transportados,
    }

    return render_secretaria(request, 'gestao/comum/gestao_efetivos/guias_marcha/vap/editar.html', context, area="btm_ctmap")


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_guia_marcha_vap_apagar(request, pk=None):
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk).delete()
    context = {
        'vap': vap,
    }
    return HttpResponseRedirect(reverse("btm_ctmap_secretaria_gestao_guia_marcha"))


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_guia_marcha_vap_imprimir(request, pk=None):
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk)
    valor_km = ValorKmVAP.objects.all()
    quantidade_transportados = vap.contar_transportados()

    context = {
        "vap": vap,
        "valor_km": valor_km,
        "quantidade_transportados": quantidade_transportados,
    }

    return render_secretaria(request, 'gestao/comum/gestao_efetivos/guias_marcha/vap/imprimir.html', context, area="btm_ctmap")


@login_required(login_url="/login/")
@user_passes_test(admin_btm_ctmap_secretaria, login_url='/acesso_negado/')
def btm_ctmap_secretaria_gestao_guia_marcha_vap_autorizacao_proprietario(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)

    context = {
        "guia_marcha": guia_marcha,
    }

    return render(request, 'gestao/comum/gestao_efetivos/guias_marcha/vap/autorizacao_proprietario.html', context)
