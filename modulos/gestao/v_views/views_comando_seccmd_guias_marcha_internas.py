from django.contrib import messages
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import (
    admin_comando_secr_cmd,
    admin_em_secpes_pessoal,
)
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from modulos.anos import anos_aplicacao


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha(request):
    context = {

    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_destinos(request):
    destinos = DestinoGuiasMarcha.objects.all()
    context = {
        'destinos': destinos,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/destinos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_destinos_adicionar(request):
    form = DestinoGuiasMarchaForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Destino adicionado com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_destinos"))

    context = {
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/destinos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_destinos_editar(request, pk=None):
    destino = get_object_or_404(DestinoGuiasMarcha, id=pk)

    form = DestinoGuiasMarchaForm(request.POST or None, request.FILES or None, instance=destino)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Destino editado com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_destinos"))

    context = {
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/destinos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_destinos_apagar(request, pk=None):
    destino = get_object_or_404(DestinoGuiasMarcha, id=pk).delete()
    context = {
        'destino': destino,
    }
    return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_destinos"))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias(request):
    distancias = DestinoGuiasMarchaDistancias.objects.all()
    context = {
        'distancias': distancias,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/destinos/distancias_vap/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_adicionar(request):
    form = DestinoGuiasMarchaDistanciasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Distância adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias"))

    context = {
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/destinos/distancias_vap/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_editar(request, pk=None):
    distancia = get_object_or_404(DestinoGuiasMarchaDistancias, id=pk)

    form = DestinoGuiasMarchaDistanciasForm(request.POST or None, request.FILES or None, instance=distancia)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Distância editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias"))

    context = {
        'form': form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/destinos/distancias_vap/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_apagar(request, pk=None):
    distancia = get_object_or_404(DestinoGuiasMarchaDistancias, id=pk).delete()
    context = {
        'distancia': distancia,
    }
    return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias"))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_nome_cmdt_editar(request):
    cmdt = 1
    seg_cmdt = 0

    nome = get_object_or_404(NomeEntidadeGuiasMarcha, id=1)

    form = NomeEntidadeGuiasMarchaForm(request.POST or None, request.FILES or None, instance=nome)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Nome do Comandante editado com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas"))

    context = {
        'form': form,
        'cmdt': cmdt,
        'seg_cmdt': seg_cmdt,
    }

    return render(request,
                  'gestao/comando/secr_cmd/gestao/guias_marcha/internas/quem_assina_nomes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_nome_2cmdt_editar(request):
    cmdt = 0
    seg_cmdt = 1

    nome = get_object_or_404(NomeEntidadeGuiasMarcha, id=2)

    form = NomeEntidadeGuiasMarchaForm(request.POST or None, request.FILES or None, instance=nome)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Nome do 2º Comandante editado com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas"))

    context = {
        'form': form,
        'cmdt': cmdt,
        'seg_cmdt': seg_cmdt,
    }

    return render(request,
                  'gestao/comando/secr_cmd/gestao/guias_marcha/internas/quem_assina_nomes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas(request):
    ano_atual = int(datetime.now().year)
    anos = anos_aplicacao()

    get_ano = request.GET.get('get_ano')

    if get_ano != '' and get_ano is not None:
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = int(timezone.now().year)

    guias_marcha = GuiasMarcha.objects.filter(Q(ano=ano_escolhido)).order_by('-ano', '-numero')

    guias_vap_info = []
    for guia in guias_marcha:
        vap = GuiasMarchaPedidoVAP.objects.filter(guia_marcha=guia).first()
        guias_vap_info.append({
            'guia': guia,
            'vap': vap
        })

    guias_ja_relacionadas = SecretariaComandoRelacaoGuiasMarcha.objects.filter(
        Q(destino="Secção Pessoal") |
        Q(destino="Financeira") |
        Q(destino="Financeira-VP")
    ).values_list('guias_marcha', flat=True)

    context = {
        'guias_ja_relacionadas': guias_ja_relacionadas,
        'anos': anos,
        'guias_marcha': guias_marcha,
        'ano_escolhido': ano_escolhido,
        'guias_vap_info': guias_vap_info,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_vap_adicionar(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)

    form = GuiasMarchaPedidoVAPForm(request.POST or None, request.FILES or None, initial={'guia_marcha': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de VAP adicionado com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas"))

    context = {
        "form": form,
        "guia_marcha": guia_marcha,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/vap/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_vap_editar(request, pk=None):
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk)
    valor_km = ValorKmVAP.objects.all()
    quantidade_transportados = vap.contar_transportados()

    form = GuiasMarchaPedidoVAPForm(request.POST or None, request.FILES or None, instance=vap)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pedido de VAP editado com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_vap_editar", kwargs={'pk': pk}))

    context = {
        "form": form,
        "vap": vap,
        "valor_km": valor_km,
        "quantidade_transportados": quantidade_transportados,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/vap/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_vap_apagar(request, pk=None):
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk).delete()
    context = {
        'vap': vap,
    }
    return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas"))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_vap_imprimir(request, pk=None):
    vap = get_object_or_404(GuiasMarchaPedidoVAP, id=pk)
    valor_km = ValorKmVAP.objects.all()
    quantidade_transportados = vap.contar_transportados()

    context = {
        "vap": vap,
        "valor_km": valor_km,
        "quantidade_transportados": quantidade_transportados,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/vap/imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_vap_autorizacao_proprietario(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)

    context = {
        "guia_marcha": guia_marcha,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/vap/autorizacao_proprietario.html', context)


# Requisição de Transporte


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte(request):
    requisicoes = GuiasMarchaRequisicaoTransporte.objects.all().order_by('-data')
    context = {
        'requisicoes': requisicoes,
    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_adicionar(request):
    last = GuiasMarchaRequisicaoTransporte.objects.order_by('-id').first()
    nr_guias_marcha_internas = GuiasMarchaRequisicaoTransporte.objects.all().count()

    if nr_guias_marcha_internas > 0:
        field_name_numero = 'requisicao_nr_1'
        obj_numero = GuiasMarchaRequisicaoTransporte.objects.all().order_by('-requisicao_nr_1').first()
        field_object_numero = GuiasMarchaRequisicaoTransporte._meta.get_field(field_name_numero)
        numero = field_object_numero.value_from_object(obj_numero)
        numero_plus_one = numero + 1
    else:
        numero_plus_one = 0 + 1

    hoje = timezone.now().date()

    feriados_anuais = FeriadosGlobal.objects.all()

    form = GuiasMarchaRequisicaoTransporteForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requisição de Transporte adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte"))

    context = {
        'form': form,
        'feriados_anuais': feriados_anuais,
        'hoje': hoje,
        'last': last,
        'numero_plus_one': numero_plus_one,
    }

    return render(request,
                  'gestao/comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_editar(request, pk=None):
    hoje = timezone.now().date()
    feriados_anuais = FeriadosGlobal.objects.all()
    requisicao = get_object_or_404(GuiasMarchaRequisicaoTransporte, id=pk)
    form = GuiasMarchaRequisicaoTransporteForm(request.POST or None, request.FILES or None, instance=requisicao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requisição de Transporte editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte"))

    context = {
        'form': form,
        'feriados_anuais': feriados_anuais,
        'hoje': hoje,
        'requisicao': requisicao,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_apagar(request, pk=None):
    requisicao = get_object_or_404(GuiasMarchaRequisicaoTransporte, id=pk)
    if request.method == 'POST':
        requisicao.delete()
        messages.success(request, 'Requisição de Transporte apagada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte"))

    context = {
        'requisicao': requisicao,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/apagar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_imprimir(request, pk=None):
    hoje = timezone.now().date()

    feriados_anuais = FeriadosGlobal.objects.all()

    requisicao = get_object_or_404(GuiasMarchaRequisicaoTransporte, id=pk)

    form = GuiasMarchaRequisicaoTransporteImprimirForm(request.POST or None, request.FILES or None, instance=requisicao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requisição de Transporte editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_imprimir", kwargs={'pk': pk}))

    context = {
        'form': form,
        'feriados_anuais': feriados_anuais,
        'hoje': hoje,
        'requisicao': requisicao,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/imprimir.html', context)


# Lista de Guias de Marcha

@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_lista_imprimir(request):
    get_secpes = request.GET.get('get_secpes')

    if get_secpes != '' and get_secpes is not None:
        secpes = 'secpes'
        ck_secpes = True
    else:
        secpes = 'nsecpes'
        ck_secpes = False

    get_matric = request.GET.get('get_matric')

    if get_matric != '' and get_matric is not None:
        matric = 'matric'
        ck_matric = True
    else:
        matric = 'nmatric'
        ck_matric = False

    get_finan = request.GET.get('get_finan')

    if get_finan != '' and get_finan is not None:
        finan = 'finan'
        ck_finan = True
    else:
        finan = 'nfinan'
        ck_finan = False

    data_inicio = request.GET.get('data_inicio')
    data_fim = request.GET.get('data_fim')

    if data_inicio != '' and data_inicio is not None:
        data_convertida_inicio_i = datetime.strptime(data_inicio, "%d/%m/%Y")
        data_convertida_inicio = data_convertida_inicio_i.date()
    else:
        data_convertida_inicio = timezone.now().date()

    if data_fim != '' and data_fim is not None:
        data_convertida_fim_f = datetime.strptime(data_fim, "%d/%m/%Y")
        data_convertida_fim = data_convertida_fim_f.date()
    else:
        data_convertida_fim = timezone.now().date()

    hoje = timezone.now().date()

    feriados_anuais = FeriadosGlobal.objects.all()

    if ck_secpes is True:
        guias_marcha = GuiasMarcha.objects.filter(
            Q(destino_interno_1=True) &
            Q(data_publicacao_regresso__gte=data_convertida_inicio) &
            Q(data_publicacao_regresso__lt=data_convertida_fim)
        ).order_by('ano', 'numero')

    elif ck_matric is True:
        guias_marcha = GuiasMarcha.objects.filter(
            Q(destino_interno_2=True) &
            Q(data_publicacao_regresso__gte=data_convertida_inicio) &
            Q(data_publicacao_regresso__lt=data_convertida_fim)
        ).order_by('ano', 'numero')

    elif ck_finan is True:
        guias_marcha = GuiasMarcha.objects.filter(
            Q(destino_interno_3=True) &
            Q(data_publicacao_regresso__gte=data_convertida_inicio) &
            Q(data_publicacao_regresso__lt=data_convertida_fim)
        ).order_by('ano', 'numero')

    else:
        guias_marcha = GuiasMarcha.objects.filter(
            Q(id=0)
        ).order_by('ano', 'numero')

    context = {
        'feriados_anuais': feriados_anuais,
        'hoje': hoje,
        'secpes': secpes,
        'matric': matric,
        'finan': finan,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'data_convertida_inicio': data_convertida_inicio,
        'data_convertida_fim': data_convertida_fim,
        'guias_marcha': guias_marcha,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/lista_imprimir.html', context)


from datetime import datetime


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao(request):
    # Obter o ano atual
    ano_atual = datetime.now().year

    # Lista de anos (de 2019 até ao ano atual + 10)
    anos_disponiveis = anos_aplicacao()

    # Pegar o ano para filtrar (caso não haja ano selecionado, filtra o ano atual por padrão)
    # (inteiro, para a dropdown marcar o ano certo; sem isto aparecia o primeiro da lista, 2019)
    try:
        ano_selecionado = int(request.GET.get('ano') or ano_atual)
    except ValueError:
        ano_selecionado = ano_atual

    # Filtrar as relações com base no ano selecionado
    relacoes = SecretariaComandoRelacaoGuiasMarcha.objects.filter(ano=ano_selecionado).order_by('-ano', '-numero')

    # Caso não haja nenhuma relação para o ano selecionado, garantir que relacoes seja uma lista vazia
    if not relacoes.exists():
        relacoes = []

    context = {
        'relacoes': relacoes,
        'anos_disponiveis': anos_disponiveis,  # Lista de anos para a dropdown
        'ano_selecionado': ano_selecionado,  # Ano selecionado no filtro
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/relacao/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_secpes(request):
    dist_secpes = 1

    guias_marcha_internas = GuiasMarcha.objects.filter(destino_interno_1=True)
    guias_ja_relacionadas = SecretariaComandoRelacaoGuiasMarcha.objects.filter(destino="Secção Pessoal", ).values_list('guias_marcha', flat=True)
    guias_marcha_internas = guias_marcha_internas.exclude(id__in=guias_ja_relacionadas)

    if request.method == 'POST':
        guias_selecionadas = request.POST.getlist('guias_selecionadas')

        relacao_guias = SecretariaComandoRelacaoGuiasMarcha.objects.create(destino="Secção Pessoal")

        for guia_id in guias_selecionadas:
            guia = GuiasMarcha.objects.get(id=guia_id)
            relacao_guias.guias_marcha.add(guia)

        relacao_guias.save()

        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_relacao"))

    context = {
        'dist_secpes': dist_secpes,
        'guias_marcha_internas': guias_marcha_internas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/relacao/relacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_secpes(request, pk):
    dist_secpes = 1
    dist_editar = 1

    guias_ja_relacionadas = SecretariaComandoRelacaoGuiasMarcha.objects.filter(destino="Secção Pessoal", ).values_list('guias_marcha', flat=True)
    guias_marcha_internas = GuiasMarcha.objects.filter(destino_interno_1=True)

    relacao_guias = SecretariaComandoRelacaoGuiasMarcha.objects.get(pk=pk, destino="Secção Pessoal")
    guias_da_relacao = relacao_guias.guias_marcha.all()

    guias_marcha_internas_da_relacao = guias_da_relacao

    guias_marcha_internas = guias_marcha_internas.exclude(id__in=guias_ja_relacionadas)
    guias_marcha_internas_da_relacao = guias_marcha_internas_da_relacao

    if request.method == 'POST':
        guias_selecionadas = request.POST.getlist('guias_selecionadas')

        relacao_guias.guias_marcha.clear()

        for guia_id in guias_selecionadas:
            guia = GuiasMarcha.objects.get(id=guia_id)
            relacao_guias.guias_marcha.add(guia)

        relacao_guias.save()

        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_relacao"))

    # Passar as guias associadas e não associadas para o template
    context = {
        'dist_secpes': dist_secpes,
        'dist_editar': dist_editar,
        'guias_marcha_internas': guias_marcha_internas,  # Guias disponíveis para seleção (não associadas)
        'guias_marcha_internas_da_relacao': guias_marcha_internas_da_relacao,  # Guias disponíveis para seleção (não associadas)
        'relacao_guias': relacao_guias,
        'guias_da_relacao': guias_da_relacao,  # Guias já associadas à relação que estamos editando
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/relacao/relacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao_apagar(request, pk):
    relacao = get_object_or_404(SecretariaComandoRelacaoGuiasMarcha, id=pk)

    relacao.delete()

    return HttpResponseRedirect(reverse('comando_secr_cmd_gestao_guias_marcha_internas_relacao'))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_financeira(request):
    dist_fin = 1

    guias_marcha_internas = GuiasMarcha.objects.filter(destino_interno_3=True)

    guias_ja_relacionadas = SecretariaComandoRelacaoGuiasMarcha.objects.filter(
        destino="Financeira",
    ).values_list('guias_marcha', flat=True)

    guias_marcha_internas = guias_marcha_internas.exclude(id__in=guias_ja_relacionadas)

    if request.method == 'POST':
        guias_selecionadas = request.POST.getlist('guias_selecionadas')

        relacao_guias = SecretariaComandoRelacaoGuiasMarcha.objects.create(destino="Financeira")

        for guia_id in guias_selecionadas:
            guia = GuiasMarcha.objects.get(id=guia_id)
            relacao_guias.guias_marcha.add(guia)

        relacao_guias.save()

        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_relacao"))

    context = {
        'dist_fin': dist_fin,
        'guias_marcha_internas': guias_marcha_internas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/relacao/relacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_financeira(request, pk):
    dist_secpes = 1
    dist_editar = 1

    guias_ja_relacionadas = SecretariaComandoRelacaoGuiasMarcha.objects.filter(destino="Financeira", ).values_list('guias_marcha', flat=True)
    guias_marcha_internas = GuiasMarcha.objects.filter(destino_interno_3=True)

    relacao_guias = SecretariaComandoRelacaoGuiasMarcha.objects.get(pk=pk, destino="Financeira")
    guias_da_relacao = relacao_guias.guias_marcha.all()

    guias_marcha_internas_da_relacao = guias_da_relacao

    guias_marcha_internas = guias_marcha_internas.exclude(id__in=guias_ja_relacionadas)
    guias_marcha_internas_da_relacao = guias_marcha_internas_da_relacao

    if request.method == 'POST':
        guias_selecionadas = request.POST.getlist('guias_selecionadas')

        relacao_guias.guias_marcha.clear()

        for guia_id in guias_selecionadas:
            guia = GuiasMarcha.objects.get(id=guia_id)
            relacao_guias.guias_marcha.add(guia)

        relacao_guias.save()

        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_relacao"))

    # Passar as guias associadas e não associadas para o template
    context = {
        'dist_secpes': dist_secpes,
        'dist_editar': dist_editar,
        'guias_marcha_internas': guias_marcha_internas,  # Guias disponíveis para seleção (não associadas)
        'guias_marcha_internas_da_relacao': guias_marcha_internas_da_relacao,  # Guias disponíveis para seleção (não associadas)
        'relacao_guias': relacao_guias,
        'guias_da_relacao': guias_da_relacao,  # Guias já associadas à relação que estamos editando
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/relacao/relacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_viat_auto(request):
    dist_fin_vp = 1

    guias_marcha_internas = GuiasMarcha.objects.filter(pela_seguinte_via__icontains="VAP")

    guias_ja_relacionadas = SecretariaComandoRelacaoGuiasMarcha.objects.filter(
        destino="Financeira-VP",
    ).values_list('guias_marcha', flat=True)

    guias_marcha_internas = guias_marcha_internas.exclude(id__in=guias_ja_relacionadas)

    if request.method == 'POST':

        guias_selecionadas = request.POST.getlist('guias_selecionadas')

        relacao_guias = SecretariaComandoRelacaoGuiasMarcha.objects.create(destino="Financeira-VP")

        for guia_id in guias_selecionadas:
            guia = GuiasMarcha.objects.get(id=guia_id)
            relacao_guias.guias_marcha.add(guia)

        relacao_guias.save()

        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_relacao"))

    context = {
        'dist_fin_vp': dist_fin_vp,
        'guias_marcha_internas': guias_marcha_internas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/relacao/relacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_viat_auto(request, pk):
    dist_secpes = 1
    dist_editar = 1

    guias_ja_relacionadas = SecretariaComandoRelacaoGuiasMarcha.objects.filter(destino="Financeira-VP", ).values_list('guias_marcha', flat=True)
    guias_marcha_internas = GuiasMarcha.objects.filter(pela_seguinte_via="VAP")

    relacao_guias = SecretariaComandoRelacaoGuiasMarcha.objects.get(pk=pk, destino="Financeira-VP")
    guias_da_relacao = relacao_guias.guias_marcha.all()

    guias_marcha_internas_da_relacao = guias_da_relacao

    guias_marcha_internas = guias_marcha_internas.exclude(id__in=guias_ja_relacionadas)
    guias_marcha_internas_da_relacao = guias_marcha_internas_da_relacao

    if request.method == 'POST':
        guias_selecionadas = request.POST.getlist('guias_selecionadas')

        relacao_guias.guias_marcha.clear()

        for guia_id in guias_selecionadas:
            guia = GuiasMarcha.objects.get(id=guia_id)
            relacao_guias.guias_marcha.add(guia)

        relacao_guias.save()

        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas_relacao"))

    # Passar as guias associadas e não associadas para o template
    context = {
        'dist_secpes': dist_secpes,
        'dist_editar': dist_editar,
        'guias_marcha_internas': guias_marcha_internas,  # Guias disponíveis para seleção (não associadas)
        'guias_marcha_internas_da_relacao': guias_marcha_internas_da_relacao,  # Guias disponíveis para seleção (não associadas)
        'relacao_guias': relacao_guias,
        'guias_da_relacao': guias_da_relacao,  # Guias já associadas à relação que estamos editando
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/relacao/relacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_relacao_imprimir(request, pk=None):
    relacao = get_object_or_404(SecretariaComandoRelacaoGuiasMarcha, id=pk)

    context = {
        'relacao': relacao,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/relacao/relacao_imprimir.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_adicionar(request):
    last = GuiasMarcha.objects.order_by('-id').first()
    hoje = timezone.now().date()
    nr_guias_marcha_internas = GuiasMarcha.objects.all().count()

    if nr_guias_marcha_internas > 0:
        field_name_numero = 'numero'
        obj_numero = GuiasMarcha.objects.all().order_by('-ano', '-numero').first()
        field_object_numero = GuiasMarcha._meta.get_field(field_name_numero)
        numero = field_object_numero.value_from_object(obj_numero)
        numero_plus_one = numero + 1
    else:
        numero_plus_one = 0 + 1

    feriados_anuais = FeriadosGlobal.objects.all()
    form = GuiasMarchaForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Guia de Marcha adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas"))

    context = {
        'form': form,
        'numero_plus_one': numero_plus_one,
        'feriados_anuais': feriados_anuais,
        'last': last,
        'hoje': hoje,
    }

    return render(request,'gestao/comando/secr_cmd/gestao/guias_marcha/internas/adicionar.html', context)


def get_subunidade(request):
    user_id = request.GET.get('user_id')

    if user_id:
        pessoa = get_object_or_404(PessoaVinculadaColocacaoGeral, user_id=user_id)
        subunidade_abreviatura = pessoa.subunidade.abreviatura_interna if pessoa.subunidade else ""

        return JsonResponse({"subunidade": subunidade_abreviatura})

    return JsonResponse({"error": "Pessoa não encontrada"}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_editar(request, pk=None):
    nr_guias_marcha_internas = GuiasMarcha.objects.all().count()
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)
    if nr_guias_marcha_internas > 0:
        field_name_numero = 'numero'
        obj_numero = GuiasMarcha.objects.all().order_by('-ano', '-numero').first()
        field_object_numero = GuiasMarcha._meta.get_field(field_name_numero)
        numero = field_object_numero.value_from_object(obj_numero)
        numero_plus_one = numero + 1
    else:
        numero_plus_one = 0 + 1
    feriados_anuais = FeriadosGlobal.objects.all()
    form = GuiasMarchaEditarForm(request.POST or None, request.FILES or None, instance=guia_marcha)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Guia de Marcha editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas"))

    context = {
        'form': form,
        'numero_plus_one': numero_plus_one,
        'feriados_anuais': feriados_anuais,
        'guia_marcha': guia_marcha,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_apagar(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)
    if request.method == 'POST':
        guia_marcha.delete()
        messages.success(request, 'Guia de Marcha apagada com sucesso!')
        return HttpResponseRedirect(
            reverse("comando_secr_cmd_gestao_guias_marcha_internas"))

    context = {
        'guia_marcha': guia_marcha,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/guias_marcha/internas/individual/apagar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_apagar(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk).delete()

    context = {
        'guia_marcha': guia_marcha,
    }

    return HttpResponseRedirect(reverse("comando_secr_cmd_gestao_guias_marcha_internas"))


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao_guias_marcha_internas_imprimir(request, pk=None):
    guia_marcha = get_object_or_404(GuiasMarcha, id=pk)
    form = GuiasMarchaImprimirForm(request.POST or None, request.FILES or None, instance=guia_marcha)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Guia de Marcha editada com sucesso!')
        return HttpResponseRedirect(
            reverse("comando_secr_cmd_gestao_guias_marcha_internas_imprimir", kwargs={'pk': pk}))

    context = {
        'guia_marcha': guia_marcha,
        'form': form,
    }

    return render(request,
                  'gestao/comando/secr_cmd/gestao/guias_marcha/internas/imprimir.html', context)
