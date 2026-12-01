from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_comando_secr_cmd
from django.http import JsonResponse
from modulos.pessoas.vinculadas.models import GuiasMarchaInternasSinopses, GuiasMarchaExternasSinopses, SinopsesManuais
from datetime import datetime
from modulos.gestao.utils import obter_ultimo_numero_sinopse
from itertools import chain

from itertools import chain


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses(request):
    ano_atual = int(datetime.now().year)
    anos = list(range(2021, ano_atual + 11))

    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = int(timezone.now().year)

    # Obter os dados dos três models
    sinopses_interna = GuiasMarchaInternasSinopses.objects.filter(data__year=ano_escolhido)
    sinopses_externa = GuiasMarchaExternasSinopses.objects.filter(data__year=ano_escolhido)
    sinopses_manual = SinopsesManuais.objects.filter(data__year=ano_escolhido)

    def numero_sequencial(sinopse):
        numero = str(sinopse.numero or '').split('/', 1)[0].strip()
        try:
            return int(numero)
        except ValueError:
            return -1

    # Ordenar numericamente a parte anterior à barra (ex.: 100/2026).
    sinopses = sorted(
        chain(sinopses_interna, sinopses_externa, sinopses_manual),
        key=numero_sequencial, reverse=True
    )

    # Ajustar os nomes de destino e verificar se o ano coincide com o ano atual
    for sinopse in sinopses:
        if isinstance(sinopse, SinopsesManuais):
            sinopse.tipo = 'Manual'
            sinopse.destino_nome = sinopse.destino  # Sinopses manuais já têm destino como CharField
            sinopse.morada = sinopse.morada
            sinopse.codigo_postal = sinopse.codigo_postal
            sinopse.localidade = sinopse.localidade
            sinopse.ano_atual = (sinopse.data.year == ano_atual) if sinopse.data else False
        elif isinstance(sinopse, GuiasMarchaInternasSinopses):
            sinopse.tipo = 'Interna'
            sinopse.destino_nome = sinopse.destino.nome if sinopse.destino else 'N/A'
            sinopse.destino_morada = sinopse.destino.morada_completa if sinopse.destino else 'N/A'
            sinopse.ano_atual = (sinopse.data.year == ano_atual) if sinopse.data else False
        elif isinstance(sinopse, GuiasMarchaExternasSinopses):
            sinopse.tipo = 'Externa'
            sinopse.destino_nome = sinopse.destino.nome if sinopse.destino else 'N/A'
            sinopse.destino_morada = sinopse.destino.morada_completa if sinopse.destino else 'N/A'
            sinopse.ano_atual = (sinopse.data.year == ano_atual) if sinopse.data else False

    context = {
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'sinopses': sinopses,  # Enviar todas as sinopses combinadas
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/index.html', context)


# SINOPSES DAS GUIAS DE MARCHA EXTERNAS


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_externas(request):
    ano_atual = timezone.now().year
    anos = list(range(2023, ano_atual + 11))

    get_ano = request.GET.get('get_ano')
    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    sinopses = GuiasMarchaExternasSinopses.objects.filter(data__year=ano_escolhido).prefetch_related('guias_marcha')

    # Adiciona uma verificação para saber se todas as guias têm o ano atual
    for sinopse in sinopses:
        todas_guias_ano_atual = all(guia.data_hora_apresentacao.year == ano_atual for guia in sinopse.guias_marcha.all())
        sinopse.todas_guias_ano_atual = todas_guias_ano_atual

    context = {
        'ano_atual': ano_atual,
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'sinopses': sinopses,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/externas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    filtro_ano_atual = 1
    adicionar_sinopse = 1

    # Gerar o próximo número sequencial único entre todos os models
    novo_numero = obter_ultimo_numero_sinopse()

    if request.method == 'POST':
        form = GuiasMarchaExternasSinopsesAnoAtualForm(request.POST, request.FILES)
    else:
        # Preencher automaticamente o campo 'numero'
        form = GuiasMarchaExternasSinopsesAnoAtualForm(initial={'numero': novo_numero})

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    guias_marcha = GuiasMarchaExternas.objects.filter(data_hora_apresentacao__year=ano_atual)

    context = {
        'filtro_ano_atual': filtro_ano_atual,
        'form': form,
        'adicionar_sinopse': adicionar_sinopse,
        'feriados_anuais': feriados_anuais,
        'guias_marcha': guias_marcha,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/externas/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_externas_global_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_sinopse = 1

    # Gerar o próximo número sequencial único entre todos os models
    novo_numero = obter_ultimo_numero_sinopse()

    if request.method == 'POST':
        form = GuiasMarchaExternasSinopsesGlobalForm(request.POST, request.FILES)
    else:
        # Preencher automaticamente o campo 'numero'
        form = GuiasMarchaExternasSinopsesGlobalForm(initial={'numero': novo_numero})

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    guias_marcha = GuiasMarchaExternas.objects.filter(data_hora_apresentacao__year=ano_atual)

    context = {
        'form': form,
        'adicionar_sinopse': adicionar_sinopse,
        'feriados_anuais': feriados_anuais,
        'guias_marcha': guias_marcha,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/externas/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    filtro_ano_atual = 1
    editar_sinopse = 1

    sinopse = get_object_or_404(GuiasMarchaExternasSinopses, id=pk)

    form = GuiasMarchaExternasSinopsesAnoAtualForm(request.POST or None, request.FILES or None, instance=sinopse)

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    context = {
        'filtro_ano_atual': filtro_ano_atual,
        'form': form,
        'editar_sinopse': editar_sinopse,
        'feriados_anuais': feriados_anuais,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/externas/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_externas_global_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_sinopse = 1

    sinopse = get_object_or_404(GuiasMarchaExternasSinopses, id=pk)

    form = GuiasMarchaExternasSinopsesGlobalForm(request.POST or None, request.FILES or None, instance=sinopse)

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    context = {
        'form': form,
        'editar_sinopse': editar_sinopse,
        'feriados_anuais': feriados_anuais,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/externas/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_apagar(request, pk=None):
    sinopse = get_object_or_404(GuiasMarchaExternasSinopses, id=pk).delete()
    context = {
        'sinopse': sinopse,
    }
    return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_externas_imprimir(request, pk=None):

    qop_secr_cmd_nr_5 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=5))
    qop_secr_cmd_nr_6 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=6))
    qop_secr_cmd_nr_8 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=8))
    qop_secr_cmd_nr_9 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=9)).order_by('pessoa_vinculada__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    sinopse = get_object_or_404(GuiasMarchaExternasSinopses, id=pk)

    context = {
        'sinopse': sinopse,
        'qop_secr_cmd_nr_5': qop_secr_cmd_nr_5,
        'qop_secr_cmd_nr_6': qop_secr_cmd_nr_6,
        'qop_secr_cmd_nr_8': qop_secr_cmd_nr_8,
        'qop_secr_cmd_nr_9': qop_secr_cmd_nr_9,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/externas/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def filtrar_guias_marcha_externas(request, ano_atual=False):
    destino_id = request.GET.get('destino_id')
    if ano_atual:
        ano = datetime.now().year
        guias_marcha = GuiasMarchaExternas.objects.filter(origem_id=destino_id, data_hora_apresentacao__year=ano)
    else:
        guias_marcha = GuiasMarchaExternas.objects.filter(origem_id=destino_id)

    guias_marcha_list = list(guias_marcha.values('id', 'numero', 'identificacao'))
    return JsonResponse(guias_marcha_list, safe=False)


def filtrar_guias_marcha_externas_ano_atual(request):
    return filtrar_guias_marcha_externas(request, ano_atual=True)


def filtrar_guias_marcha_externas_global(request):
    return filtrar_guias_marcha_externas(request, ano_atual=False)


# SINOPSES DE GUIAS DE MARCHA INTERNAS


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_internas(request):
    ano_atual = timezone.now().year
    anos = list(range(2023, ano_atual + 11))

    get_ano = request.GET.get('get_ano')
    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    sinopses = GuiasMarchaInternasSinopses.objects.filter(data__year=ano_escolhido).prefetch_related('guias_marcha')

    # Adiciona uma verificação para saber se todas as guias têm o ano atual
    for sinopse in sinopses:
        todas_guias_ano_atual = all(guia.ano == ano_atual for guia in sinopse.guias_marcha.all())
        sinopse.todas_guias_ano_atual = todas_guias_ano_atual

    context = {
        'ano_atual': ano_atual,
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'sinopses': sinopses,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/internas/index.html', context)


from modulos.gestao.utils import obter_ultimo_numero_sinopse


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_adicionar(request):
    filtro_ano_atual = 1
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_sinopse = 1

    # Gerar o próximo número sequencial único entre todos os models
    novo_numero = obter_ultimo_numero_sinopse()

    if request.method == 'POST':
        form = GuiasMarchaInternasSinopsesAnoAtualForm(request.POST, request.FILES)
    else:
        # Preencher automaticamente o campo 'numero'
        form = GuiasMarchaInternasSinopsesAnoAtualForm(initial={'numero': novo_numero})

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    guias_marcha = GuiasMarcha.objects.filter(data_publicacao_marcha__year=ano_atual)

    context = {
        'filtro_ano_atual': filtro_ano_atual,
        'form': form,
        'adicionar_sinopse': adicionar_sinopse,
        'feriados_anuais': feriados_anuais,
        'guias_marcha': guias_marcha,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/internas/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_internas_global_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_sinopse = 1
    # Gerar o próximo número sequencial único entre todos os models
    novo_numero = obter_ultimo_numero_sinopse()

    if request.method == 'POST':
        form = GuiasMarchaInternasSinopsesGlobalForm(request.POST, request.FILES)
    else:
        # Preencher automaticamente o campo 'numero'
        form = GuiasMarchaInternasSinopsesGlobalForm(initial={'numero': novo_numero})

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    guias_marcha = GuiasMarcha.objects.filter(data_publicacao_marcha__year=ano_atual)

    context = {
        'form': form,
        'adicionar_sinopse': adicionar_sinopse,
        'feriados_anuais': feriados_anuais,
        'guias_marcha': guias_marcha,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/internas/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    filtro_ano_atual = 1
    editar_sinopse = 1

    sinopse = get_object_or_404(GuiasMarchaInternasSinopses, id=pk)

    form = GuiasMarchaInternasSinopsesAnoAtualForm(request.POST or None, request.FILES or None, instance=sinopse)

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    context = {
        'filtro_ano_atual': filtro_ano_atual,
        'form': form,
        'editar_sinopse': editar_sinopse,
        'feriados_anuais': feriados_anuais,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/internas/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_internas_global_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_sinopse = 1

    sinopse = get_object_or_404(GuiasMarchaInternasSinopses, id=pk)

    form = GuiasMarchaInternasSinopsesGlobalForm(request.POST or None, request.FILES or None, instance=sinopse)

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    context = {
        'form': form,
        'editar_sinopse': editar_sinopse,
        'feriados_anuais': feriados_anuais,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/internas/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_apagar(request, pk=None):
    sinopse = get_object_or_404(GuiasMarchaInternasSinopses, id=pk).delete()
    context = {
        'sinopse': sinopse,
    }
    return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

from modulos.qop.models import *

@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_guias_marcha_internas_imprimir(request, pk=None):

    qop_secr_cmd_nr_5 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=5))
    qop_secr_cmd_nr_6 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=6))
    qop_secr_cmd_nr_8 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=8))
    qop_secr_cmd_nr_9 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=9)).order_by('pessoa_vinculada__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    sinopse = get_object_or_404(GuiasMarchaInternasSinopses, id=pk)

    context = {
        'sinopse': sinopse,
        'qop_secr_cmd_nr_5': qop_secr_cmd_nr_5,
        'qop_secr_cmd_nr_6': qop_secr_cmd_nr_6,
        'qop_secr_cmd_nr_8': qop_secr_cmd_nr_8,
        'qop_secr_cmd_nr_9': qop_secr_cmd_nr_9,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/internas/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def filtrar_guias_marcha(request, ano_atual=False):
    destino_id = request.GET.get('destino_id')

    if ano_atual:
        ano = datetime.now().year
        guias_marcha = GuiasMarcha.objects.filter(para_pedido_id=destino_id, ano=ano)
    else:
        guias_marcha = GuiasMarcha.objects.filter(para_pedido_id=destino_id)

    guias_marcha_list = list(guias_marcha.values('id', 'numero', 'ano', 'para_pedido__nome', 'individual_pedido__user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura', 'individual_pedido__user__pessoa_vinculada__nome'))
    return JsonResponse(guias_marcha_list, safe=False)


def filtrar_guias_marcha_internas_ano_atual(request):
    return filtrar_guias_marcha(request, ano_atual=True)


def filtrar_guias_marcha_internas_global(request):
    return filtrar_guias_marcha(request, ano_atual=False)


# SINOPSES MANUAIS


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_manuais(request):
    ano_atual = timezone.now().year
    anos = list(range(2023, ano_atual + 11))

    get_ano = request.GET.get('get_ano')
    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    sinopses = SinopsesManuais.objects.filter(data__year=ano_escolhido)

    context = {
        'ano_atual': ano_atual,
        'anos': anos,
        'sinopses': sinopses,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/manuais/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_manuais_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_sinopse = 1

    # Gerar o próximo número sequencial único entre todos os models
    novo_numero = obter_ultimo_numero_sinopse()

    if request.method == 'POST':
        form = SinopsesManuaisForm(request.POST, request.FILES)
    else:
        # Preencher automaticamente o campo 'numero'
        form = SinopsesManuaisForm(initial={'numero': novo_numero})

    if form.is_valid():
        confirmform = form.save(commit=False)
        confirmform.save()
        form.save_m2m()
        messages.success(request, 'Sinopse adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    context = {
        'form': form,
        'adicionar_sinopse': adicionar_sinopse,
        'feriados_anuais': feriados_anuais,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/manuais/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_manuais_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_sinopse = 1

    sinopse = get_object_or_404(SinopsesManuais, id=pk)

    form = SinopsesManuaisForm(request.POST or None, request.FILES or None, instance=sinopse)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Sinopse editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))

    context = {
        'form': form,
        'editar_sinopse': editar_sinopse,
        'feriados_anuais': feriados_anuais,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/manuais/sinopse.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_manuais_imprimir(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    qop_secr_cmd_nr_5 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=5))
    qop_secr_cmd_nr_6 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=6))
    qop_secr_cmd_nr_8 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=8))
    qop_secr_cmd_nr_9 = QOPCargoPostoPessoal.objects.filter(Q(qop__nome="REGIMENTO DE TRANSMISSÕES") & Q(numero_ordem=9)).order_by('pessoa_vinculada__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    sinopse = get_object_or_404(SinopsesManuais, id=pk)

    context = {
        'sinopse': sinopse,
        'feriados_anuais': feriados_anuais,
        'qop_secr_cmd_nr_5': qop_secr_cmd_nr_5,
        'qop_secr_cmd_nr_6': qop_secr_cmd_nr_6,
        'qop_secr_cmd_nr_8': qop_secr_cmd_nr_8,
        'qop_secr_cmd_nr_9': qop_secr_cmd_nr_9,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/sinopses/manuais/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_sinopses_manuais_apagar(request, pk=None):
    sinopse = get_object_or_404(SinopsesManuais, id=pk).delete()
    context = {
        'sinopse': sinopse,
    }
    return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_sinopses"))
