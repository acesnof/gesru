from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.gestao.decorators import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from datetime import date
from modulos.gestao.models import *
from calendar import monthrange
from collections import defaultdict
from django.db.models import Sum
from django.shortcuts import render
from operator import itemgetter
from django.http import JsonResponse
from modulos.gestao.models import EntidadeRequisitante
from django.db.models import Count
from django.utils import timezone


def get_niveis_aprovacao(request):
    entidade_id = request.GET.get('entidade_id')
    try:
        entidade = EntidadeRequisitante.objects.get(id=entidade_id)
        return JsonResponse({'niveis_aprovacao': entidade.niveis_aprovacao})
    except EntidadeRequisitante.DoesNotExist:
        return JsonResponse({'error': 'Entidade não encontrada'}, status=404)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_dashboard(request):
    context = {}

    return render(request, 'gestao/em/seclog/reabastecimento/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito(request):
    tipos_selecionados = request.GET.getlist('tipo')

    # Adicionar valor padrão para "tipo" caso não esteja definido
    if not tipos_selecionados:
        tipos_selecionados = ['Escritório']

    data_inicial = request.GET.get('data_inicial')
    data_final = request.GET.get('data_final')

    if not data_inicial or not data_final:
        data_atual = date.today()
        data_inicial = data_atual.replace(day=1)
        data_final = data_atual.replace(day=monthrange(data_atual.year, data_atual.month)[1])
    else:
        data_inicial = datetime.strptime(data_inicial, '%Y-%m-%d').date()
        data_final = datetime.strptime(data_final, '%Y-%m-%d').date()

    depositos = Deposito.objects.all().order_by('material__material_requisicao__tipo', 'material__material_requisicao__designacao')
    if tipos_selecionados:
        depositos = depositos.filter(material__material_requisicao__tipo__in=tipos_selecionados)
    entidades_requisitantes = EntidadeRequisitante.objects.filter(Q(ativa=True))
    nr_entidades_requisitantes = entidades_requisitantes.count()

    saidas_por_entidade = defaultdict(dict)

    for deposito in depositos:
        for entidade in entidades_requisitantes:
            total_saidas_entidade = \
                Saidas.objects.filter(material=deposito.material, requisicao__entidade_requisitante=entidade,
                                      data_saida__range=[data_inicial, data_final]).aggregate(
                    total_saidas=Sum('quantidade_saida'))['total_saidas'] or 0
            saidas_por_entidade[deposito.material.id][entidade.id] = total_saidas_entidade

    depositos = []
    queryset_depositos = Deposito.objects.all().order_by(
        'material__material_requisicao__tipo', 'material__material_requisicao__designacao'
    )

    # Filtrar pelos tipos de material, se aplicável
    if tipos_selecionados:
        queryset_depositos = queryset_depositos.filter(material__material_requisicao__tipo__in=tipos_selecionados)

    for deposito in queryset_depositos:
        if (not deposito.material.data_adicao or deposito.material.data_adicao <= data_final) and (
                not deposito.material.data_fim_uso or deposito.material.data_fim_uso >= data_inicial):
            total_entradas = Entradas.objects.filter(
                material=deposito.material,
                data_entrada__range=[data_inicial, data_final]
            ).aggregate(total_entradas=Sum('quantidade_entrada'))['total_entradas'] or 0

            total_saidas = Saidas.objects.filter(
                material=deposito.material,
                data_saida__range=[data_inicial, data_final]
            ).aggregate(total_saidas=Sum('quantidade_saida'))['total_saidas'] or 0

            total_entradas_ate_data_inicial = Entradas.objects.filter(
                material=deposito.material,
                data_entrada__lt=data_inicial
            ).aggregate(total_entradas=Sum('quantidade_entrada'))['total_entradas'] or 0

            total_saidas_ate_data_inicial = Saidas.objects.filter(
                material=deposito.material,
                data_saida__lt=data_inicial
            ).aggregate(total_saidas=Sum('quantidade_saida'))['total_saidas'] or 0

            existencias_ate_data_inicial = total_entradas_ate_data_inicial - total_saidas_ate_data_inicial
            existencias_finais = existencias_ate_data_inicial + total_entradas - total_saidas

            deposito.existencias = existencias_ate_data_inicial
            deposito.total_entradas = total_entradas
            deposito.total_saidas = total_saidas
            deposito.existencias_finais = existencias_finais

            valor_unitario_com_iva = deposito.material.valor_com_iva
            deposito.valor_total_mercadoria = existencias_finais * valor_unitario_com_iva
            deposito.valor_com_iva_mercadoria = existencias_finais * deposito.material.valor_com_iva

            depositos.append(deposito)

    agrupado_por_tipo = defaultdict(list)

    for deposito in depositos:
        tipo_designacao = str(deposito.material.material_requisicao)
        existencias_finais = deposito.existencias_finais
        agrupado_por_tipo[tipo_designacao].append({
            'deposito': deposito,
            'existencias_finais': existencias_finais,
            'valor_total_mercadoria': deposito.valor_total_mercadoria,
        })

    dados_agrupados = []
    for tipo, itens in agrupado_por_tipo.items():
        total_existencias = sum(item['existencias_finais'] for item in itens)
        total_valor_mercadoria = sum(item['valor_total_mercadoria'] for item in itens)
        rowspan = len(itens)
        dados_agrupados.append({
            'tipo': tipo,
            'itens': itens,
            'total_existencias': total_existencias,
            'total_valor_mercadoria': total_valor_mercadoria,
            'rowspan': rowspan,
        })

    context = {
        'dados_agrupados': dados_agrupados,
        'data_inicial': data_inicial,
        'data_final': data_final,
        'entidades_requisitantes': entidades_requisitantes,
        'nr_entidades_requisitantes': nr_entidades_requisitantes,
        'saidas_por_entidade': saidas_por_entidade,
        'tipos_selecionados': tipos_selecionados,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    ano_atual = int(datetime.now().year)
    anos = list(range(2023, ano_atual + 11))

    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    # Determine o ano escolhido
    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    entradas = Entradas.objects.filter(Q(data_entrada__year=ano_escolhido)).order_by('-data_entrada')

    # Calcula o preço total da mercadoria para cada entrada e adiciona a informação ao contexto
    entradas_com_totais = []
    for entrada in entradas:
        preco_unitario = entrada.material.valor_com_iva or 0
        quantidade = entrada.quantidade_entrada or 0
        valor_mercadoria = preco_unitario * quantidade  # Calcula o valor total
        entradas_com_totais.append({
            'entrada': entrada,
            'valor_mercadoria': valor_mercadoria  # Passa o valor total calculado
        })

    page = request.GET.get('page', 1)
    paginator = Paginator(entradas_com_totais, 1000)

    try:
        entradas_paginadas = paginator.page(page)
    except PageNotAnInteger:
        entradas_paginadas = paginator.page(1)
    except EmptyPage:
        entradas_paginadas = paginator.page(paginator.num_pages)

    context = {
        "anos": anos,
        'feriados_anuais': feriados_anuais,
        'entradas_paginadas': entradas_paginadas,
        'ano_atual': ano_atual,
        'ano_escolhido': ano_escolhido,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/entradas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    adicionar_entrada = 1

    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    # Determine o ano escolhido
    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    entradas = Entradas.objects.filter(Q(data_entrada__year=ano_escolhido)).order_by('-data_entrada')

    # Calcula o preço total da mercadoria para cada entrada e adiciona a informação ao contexto
    entradas_com_totais = []
    for entrada in entradas:
        preco_unitario = entrada.material.valor_com_iva or 0
        quantidade = entrada.quantidade_entrada or 0
        valor_mercadoria = preco_unitario * quantidade  # Calcula o valor total
        entradas_com_totais.append({
            'entrada': entrada,
            'valor_mercadoria': valor_mercadoria  # Passa o valor total calculado
        })

    page = request.GET.get('page', 1)
    paginator = Paginator(entradas_com_totais, 1000)

    try:
        entradas_paginadas = paginator.page(page)
    except PageNotAnInteger:
        entradas_paginadas = paginator.page(1)
    except EmptyPage:
        entradas_paginadas = paginator.page(paginator.num_pages)

    form = EntradasForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_deposito_entradas"))

    context = {
        'feriados_anuais': feriados_anuais,
        'adicionar_entrada': adicionar_entrada,
        'entradas_paginadas': entradas_paginadas,
        'ano_atual': ano_atual,
        'ano_escolhido': ano_escolhido,
        'form': form,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/entradas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    editar_entrada = 1

    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    # Determine o ano escolhido
    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    entradas = Entradas.objects.filter(Q(data_entrada__year=ano_escolhido)).order_by('-data_entrada')

    # Calcula o preço total da mercadoria para cada entrada e adiciona a informação ao contexto
    entradas_com_totais = []
    for entrada in entradas:
        preco_unitario = entrada.material.valor_com_iva or 0
        quantidade = entrada.quantidade_entrada or 0
        valor_mercadoria = preco_unitario * quantidade  # Calcula o valor total
        entradas_com_totais.append({
            'entrada': entrada,
            'valor_mercadoria': valor_mercadoria  # Passa o valor total calculado
        })

    page = request.GET.get('page', 1)
    paginator = Paginator(entradas_com_totais, 1000)

    try:
        entradas_paginadas = paginator.page(page)
    except PageNotAnInteger:
        entradas_paginadas = paginator.page(1)
    except EmptyPage:
        entradas_paginadas = paginator.page(paginator.num_pages)

    entrada = get_object_or_404(Entradas, id=pk)

    form = EntradasForm(request.POST or None, request.FILES or None, instance=entrada)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entrada editada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_deposito_entradas"))

    context = {
        'feriados_anuais': feriados_anuais,
        'editar_entrada': editar_entrada,
        'entradas_paginadas': entradas_paginadas,
        'ano_atual': ano_atual,
        'ano_escolhido': ano_escolhido,
        'form': form,
        'entrada': entrada,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/entradas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas_apagar(request, pk=None):
    entrada = get_object_or_404(Entradas, id=pk)

    entrada.delete()

    return HttpResponseRedirect(reverse('em_seclog_reabastecimento_deposito_entradas'))


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes(request):
    ano_atual = int(datetime.now().year)
    anos = list(range(2023, ano_atual + 11))

    get_ano = request.GET.get('get_ano')

    # Determine o ano escolhido
    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    # Filtra as requisições com base no ano e nos critérios de aprovação
    requisicoes = Requisicao.objects.filter(
        Q(data__year=ano_escolhido),
        Q(entidade_requisitante__niveis_aprovacao=1, aprovada_1=True) |
        Q(entidade_requisitante__niveis_aprovacao=2, aprovada_1=True, aprovada_2=True) |
        Q(entidade_requisitante__niveis_aprovacao=3, aprovada_1=True, aprovada_2=True, aprovada_3=True)
    ).order_by('-data')

    page = request.GET.get('page', 1)
    paginator = Paginator(requisicoes, 500)

    try:
        requisicoes = paginator.page(page)
    except PageNotAnInteger:
        requisicoes = paginator.page(1)
    except EmptyPage:
        requisicoes = paginator.page(paginator.num_pages)

    requisicao_material_info = []
    for requisicao in requisicoes:
        materiais = ElementosRequisicao.objects.filter(requisicao=requisicao)

        materiais_com_saidas = []
        for material in materiais:
            saidas = Saidas.objects.filter(elemento_requisicao=material)  # Obtém todas as saídas

            # Calcular a soma das quantidades de saída
            soma_quantidade_saida = sum(saida.quantidade_saida for saida in saidas)

            materiais_com_saidas.append({
                'material': material,
                'saidas': saidas,  # Adiciona todas as saídas
                'soma_quantidade_saida': soma_quantidade_saida,  # Adiciona a soma das saídas
                'verifica_saidas': bool(saidas)  # Verifica se há saídas
            })

        # Adiciona informações da requisição ao contexto
        requisicao_material_info.append({
            'requisicao': requisicao,
            'materiais_com_saidas': materiais_com_saidas,
            'material_fornecido_verificar': any(m['verifica_saidas'] for m in materiais_com_saidas),
            'material_fornecido': bool(materiais_com_saidas)  # Verifica se há materiais
        })

    context = {
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'requisicoes': requisicoes,
        'requisicao_material_info': requisicao_material_info,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_validacao(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    ano_atual = timezone.now().year

    validacao_requisicao = 1

    get_ano = request.GET.get('get_ano')

    # Determine o ano escolhido
    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    # Filtra as requisições com base no ano e nos critérios de aprovação
    requisicoes = Requisicao.objects.filter(
        Q(data__year=ano_escolhido),
        Q(entidade_requisitante__niveis_aprovacao=1, aprovada_1=True) |
        Q(entidade_requisitante__niveis_aprovacao=2, aprovada_1=True, aprovada_2=True) |
        Q(entidade_requisitante__niveis_aprovacao=3, aprovada_1=True, aprovada_2=True, aprovada_3=True)
    )

    page = request.GET.get('page', 1)
    paginator = Paginator(requisicoes, 500)

    try:
        requisicoes = paginator.page(page)
    except PageNotAnInteger:
        requisicoes = paginator.page(1)
    except EmptyPage:
        requisicoes = paginator.page(paginator.num_pages)

    requisicao_material_info = []
    for requisicao in requisicoes:
        materiais = ElementosRequisicao.objects.filter(requisicao=requisicao)

        materiais_com_saidas = []
        for material in materiais:
            saidas = Saidas.objects.filter(elemento_requisicao=material)  # Obtém todas as saídas

            # Calcular a soma das quantidades de saída
            soma_quantidade_saida = sum(saida.quantidade_saida for saida in saidas)

            materiais_com_saidas.append({
                'material': material,
                'saidas': saidas,  # Adiciona todas as saídas
                'soma_quantidade_saida': soma_quantidade_saida,  # Adiciona a soma das saídas
                'verifica_saidas': bool(saidas)  # Verifica se há saídas
            })

        # Adiciona informações da requisição ao contexto
        requisicao_material_info.append({
            'requisicao': requisicao,
            'materiais_com_saidas': materiais_com_saidas,
            'material_fornecido_verificar': any(m['verifica_saidas'] for m in materiais_com_saidas),
            'material_fornecido': bool(materiais_com_saidas)  # Verifica se há materiais
        })

    requisicao = get_object_or_404(Requisicao, id=pk)
    form = RequisicoesForm(request.POST or None, request.FILES or None, instance=requisicao)

    if form.is_valid():
        instance = form.save(commit=False)

        # Nova lógica para verificar se a requisição foi marcada como "concluida"
        if form.cleaned_data['concluida'] and not instance.pessoa_concluida:
            instance.pessoa_concluida = request.user  # Registrar o usuário que marcou como concluida
        elif not form.cleaned_data['concluida']:  # Se o campo "concluida" foi desmarcado
            instance.pessoa_concluida = None

        # Nova lógica para verificar se a requisição foi marcada como "cancelada"
        if form.cleaned_data['cancelada'] and not instance.pessoa_cancelada:
            instance.pessoa_cancelada = request.user  # Registrar o usuário que marcou como cancelada
        elif not form.cleaned_data['cancelada']:  # Se o campo "cancelada" foi desmarcado
            instance.pessoa_cancelada = None

        instance.save()
        form.save_m2m()
        messages.success(request, 'Validação efetuada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes"))

    context = {
        'feriados_anuais': feriados_anuais,
        'ano_escolhido': ano_escolhido,
        'form': form,
        'validacao_requisicao': validacao_requisicao,
        'requisicoes': requisicoes,
        'requisicao_material_info': requisicao_material_info,
        'requisicao': requisicao,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_guia_fornecimento(request, pk=None):
    requisicao = get_object_or_404(Requisicao, id=pk)

    elementos_requisicao = ElementosRequisicao.objects.filter(Q(requisicao=pk))

    # Inicializar o dicionário para as saídas
    saidas_por_elemento = {}
    totais_por_elemento = {}

    # Obter todas as saídas associadas a essa requisição
    saidas = Saidas.objects.filter(Q(requisicao=pk))

    # Organizar as saídas por elemento de requisição
    for saida in saidas:
        elemento_id = saida.elemento_requisicao.id
        if elemento_id not in saidas_por_elemento:
            saidas_por_elemento[elemento_id] = []
        saidas_por_elemento[elemento_id].append(saida)

    # Calcular o total fornecido e em falta para cada elemento
    for elemento in elementos_requisicao:
        total_fornecido = sum(saida.quantidade_saida for saida in saidas_por_elemento.get(elemento.id, []))
        total_em_falta = elemento.quantidade - total_fornecido
        totais_por_elemento[elemento.id] = {
            'total_fornecido': total_fornecido,
            'total_em_falta': total_em_falta
        }

    context = {
        'saidas': saidas,
        'requisicao': requisicao,
        'elementos_requisicao': elementos_requisicao,
        'saidas_por_elemento': saidas_por_elemento,
        'totais_por_elemento': totais_por_elemento,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/guia_fornecimento.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_material_requisicao(request, pk=None):
    requisicao = get_object_or_404(Requisicao, id=pk)

    elementos_requisicao = ElementosRequisicao.objects.filter(Q(requisicao=pk))

    # Inicializar o dicionário para as saídas
    saidas_por_elemento = {}
    totais_por_elemento = {}

    # Obter todas as saídas associadas a essa requisição
    saidas = Saidas.objects.filter(Q(requisicao=pk))

    # Organizar as saídas por elemento de requisição
    for saida in saidas:
        elemento_id = saida.elemento_requisicao.id
        if elemento_id not in saidas_por_elemento:
            saidas_por_elemento[elemento_id] = []
        saidas_por_elemento[elemento_id].append(saida)

    # Calcular o total fornecido e em falta para cada elemento
    for elemento in elementos_requisicao:
        total_fornecido = sum(saida.quantidade_saida for saida in saidas_por_elemento.get(elemento.id, []))
        total_em_falta = elemento.quantidade - total_fornecido
        totais_por_elemento[elemento.id] = {
            'total_fornecido': total_fornecido,
            'total_em_falta': total_em_falta
        }

    context = {
        'saidas': saidas,
        'requisicao': requisicao,
        'elementos_requisicao': elementos_requisicao,
        'saidas_por_elemento': saidas_por_elemento,
        'totais_por_elemento': totais_por_elemento,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_material_requisicao_adicionar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_saida = 1

    requisicao = get_object_or_404(Requisicao, id=pk)

    elementos_requisicao = ElementosRequisicao.objects.filter(Q(requisicao=pk))

    # Inicializar o dicionário para as saídas
    saidas_por_elemento = {}
    totais_por_elemento = {}

    # Obter todas as saídas associadas a essa requisição
    saidas = Saidas.objects.filter(Q(requisicao=pk))

    # Organizar as saídas por elemento de requisição
    for saida in saidas:
        elemento_id = saida.elemento_requisicao.id
        if elemento_id not in saidas_por_elemento:
            saidas_por_elemento[elemento_id] = []
        saidas_por_elemento[elemento_id].append(saida)

    # Calcular o total fornecido e em falta para cada elemento
    for elemento in elementos_requisicao:
        total_fornecido = sum(saida.quantidade_saida for saida in saidas_por_elemento.get(elemento.id, []))
        total_em_falta = elemento.quantidade - total_fornecido
        totais_por_elemento[elemento.id] = {
            'total_fornecido': total_fornecido,
            'total_em_falta': total_em_falta
        }

    elemento_requisicao = get_object_or_404(ElementosRequisicao, id=pkk)

    form = SaidasForm(
        request.POST or None,
        request.FILES or None,
        initial={'requisicao': pk, 'elemento_requisicao': pkk},
        elemento_requisicao=elemento_requisicao
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Item a fornecer adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_material_requisicao", kwargs={'pk': pk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'adicionar_saida': adicionar_saida,
        'form': form,
        'requisicao': requisicao,
        'elementos_requisicao': elementos_requisicao,
        'saidas_por_elemento': saidas_por_elemento,
        'saidas': saidas,
        'totais_por_elemento': totais_por_elemento,
        'elemento_requisicao': elemento_requisicao,
        'vpo_aviso': form['vpo_aviso'].value(),  # Passa o estado do aviso para o contexto
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_material_requisicao_editar(request, pk=None, pkk=None, pkkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_saida = 1

    requisicao = get_object_or_404(Requisicao, id=pk)

    elementos_requisicao = ElementosRequisicao.objects.filter(Q(requisicao=pk))

    # Inicializar o dicionário para as saídas
    saidas_por_elemento = {}
    totais_por_elemento = {}

    # Obter todas as saídas associadas a essa requisição
    saidas = Saidas.objects.filter(Q(requisicao=pk))

    # Organizar as saídas por elemento de requisição
    for saida in saidas:
        elemento_id = saida.elemento_requisicao.id
        if elemento_id not in saidas_por_elemento:
            saidas_por_elemento[elemento_id] = []
        saidas_por_elemento[elemento_id].append(saida)

    # Calcular o total fornecido e em falta para cada elemento
    for elemento in elementos_requisicao:
        total_fornecido = sum(saida.quantidade_saida for saida in saidas_por_elemento.get(elemento.id, []))
        total_em_falta = elemento.quantidade - total_fornecido
        totais_por_elemento[elemento.id] = {
            'total_fornecido': total_fornecido,
            'total_em_falta': total_em_falta
        }

    elemento_requisicao = get_object_or_404(ElementosRequisicao, id=pkk)

    form = SaidasForm(
        request.POST or None,
        request.FILES or None,
        initial={'id': pkkk, 'requisicao': pk, 'elemento_requisicao': pkk},
        elemento_requisicao=elemento_requisicao
    )

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Item a fornecer editado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_material_requisicao", kwargs={'pk': pk}))

    context = {
        'feriados_anuais': feriados_anuais,
        'editar_saida': editar_saida,
        'form': form,
        'requisicao': requisicao,
        'elementos_requisicao': elementos_requisicao,
        'saidas_por_elemento': saidas_por_elemento,
        'saidas': saidas,
        'totais_por_elemento': totais_por_elemento,
        'elemento_requisicao': elemento_requisicao,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_material_requisicao_apagar(request, pk=None, pkk=None, pkkk=None):
    saida = get_object_or_404(Saidas, id=pkkk, requisicao=pk, elemento_requisicao=pkk)

    saida.delete()

    return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_material_requisicao', kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_subdepositos(request):
    entradas = DepositosEntidadesRequisitantesEntradas.objects.values(
        'entidade_requisitante', 'material'
    ).annotate(total_entrada=Sum('quantidade_entrada'))

    saidas = DepositosEntidadesRequisitantesSaidas.objects.values(
        'entidade_requisitante', 'material'
    ).annotate(total_saida=Sum('quantidade_saida'))

    saldo_materiais = {}

    for entrada in entradas:
        entidade_id = entrada['entidade_requisitante']
        material_id = entrada['material']
        saldo_materiais[(entidade_id, material_id)] = {
            'total_entrada': entrada['total_entrada'],
            'total_saida': 0
        }

    for saida in saidas:
        entidade_id = saida['entidade_requisitante']
        material_id = saida['material']
        if (entidade_id, material_id) in saldo_materiais:
            saldo_materiais[(entidade_id, material_id)]['total_saida'] = saida['total_saida']
        else:
            saldo_materiais[(entidade_id, material_id)] = {
                'total_entrada': 0,
                'total_saida': saida['total_saida']
            }

    materiais = []
    for (entidade_id, material_id), valores in saldo_materiais.items():
        try:
            material = Material.objects.get(id=material_id)
            entidade = EntidadeRequisitante.objects.get(id=entidade_id)

            existencias = valores['total_entrada'] - valores['total_saida']
            valor_unitario = material.valor_com_iva or 0
            valor_mercadoria = existencias * valor_unitario

            materiais.append({
                'entidade_requisitante': entidade.nome,
                'tipo': material.material_requisicao.tipo if material.material_requisicao else 'N/A',
                'material_grupo': material.material_requisicao.designacao if material.material_requisicao else 'N/A',
                'designacao': material.designacao,
                'valor_unitario': valor_unitario,
                'existencias': existencias,
                'valor_mercadoria': valor_mercadoria
            })
        except Material.DoesNotExist:
            continue
        except EntidadeRequisitante.DoesNotExist:
            continue

    # Ordena a lista de materiais: primeiro por tipo, depois por designação, e por último por entidade requisitante
    materiais_ordenados = sorted(materiais, key=itemgetter('tipo', 'designacao', 'entidade_requisitante'))

    context = {
        'materiais': materiais_ordenados
    }

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/subdepositos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_subdepositos_entradas(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    ano_atual = int(datetime.now().year)
    anos = list(range(2023, ano_atual + 11))

    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    # Determine o ano escolhido
    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    # Define as variáveis básicas para a consulta
    user = request.user
    seclog_group = Group.objects.get(name="EM SecLog Reabastecimento")

    # Defina quais entidades o usuário tem acesso
    if seclog_group in user.groups.all():
        entidades_requisitantes = EntidadeRequisitante.objects.filter(Q(ativa=True))
    else:
        acessos_requisitante = AcessosRequisitante.objects.filter(pessoa=user.pessoa_vinculada)
        entidades_requisitantes = EntidadeRequisitante.objects.filter(id__in=acessos_requisitante.values('entidade_requisitante'))

    # Consulta de saídas sem filtros de entidades
    entradas = DepositosEntidadesRequisitantesEntradas.objects.filter(
        entidade_requisitante__in=entidades_requisitantes, data_entrada__year=ano_escolhido
    ).select_related('material').order_by('material__tipo', 'material__designacao')

    # Adiciona o cálculo do valor mercadoria
    for entrada in entradas:
        entrada.valor_mercadoria = entrada.quantidade_entrada * entrada.material.valor_com_iva  # Calcula o valor mercadoria

    context = {
        'feriados_anuais': feriados_anuais,
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'entradas': entradas,
        'entidades_requisitantes': entidades_requisitantes,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/subdepositos/entradas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_subdepositos_saidas(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    ano_atual = int(datetime.now().year)
    anos = list(range(2023, ano_atual + 11))

    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    # Determine o ano escolhido
    if get_ano and get_ano.isdigit():
        ano_escolhido = int(get_ano)
    else:
        ano_escolhido = ano_atual

    # Define as variáveis básicas para a consulta
    user = request.user
    seclog_group = Group.objects.get(name="EM SecLog Reabastecimento")

    # Defina quais entidades o usuário tem acesso
    if seclog_group in user.groups.all():
        entidades_requisitantes = EntidadeRequisitante.objects.filter(Q(ativa=True))
    else:
        acessos_requisitante = AcessosRequisitante.objects.filter(pessoa=user.pessoa_vinculada)
        entidades_requisitantes = EntidadeRequisitante.objects.filter(id__in=acessos_requisitante.values('entidade_requisitante'))

    # Consulta de saídas sem filtros de entidades
    saidas = DepositosEntidadesRequisitantesSaidas.objects.filter(
        entidade_requisitante__in=entidades_requisitantes, data_saida__year=ano_escolhido
    ).select_related('material').order_by('material__tipo', 'material__designacao')

    # Adiciona o cálculo do valor mercadoria
    for saida in saidas:
        saida.valor_mercadoria = saida.quantidade_saida * saida.material.valor_com_iva  # Calcula o valor mercadoria

    context = {
        'feriados_anuais': feriados_anuais,
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'saidas': saidas,
        'entidades_requisitantes': entidades_requisitantes,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/subdepositos/saidas/index.html', context)


# Administração - Requisições


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos(request):
    entidades = EntidadeRequisitante.objects.all()

    entidades_com_acessos = []
    for entidade in entidades:
        acessos_entidade = AcessosRequisitante.objects.filter(entidade_requisitante=entidade).order_by('pessoa__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        entidades_com_acessos.append({
            'entidade': entidade,
            'acessos': acessos_entidade
        })

    context = {
        "entidades_com_acessos": entidades_com_acessos,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/entidades_acessos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_entidades_adicionar(request):
    adicionar_entidade = 1

    form = EntidadeRequisitanteForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entidade adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos"))

    entidades = EntidadeRequisitante.objects.all()

    entidades_com_acessos = []
    for entidade in entidades:
        acessos_entidade = AcessosRequisitante.objects.filter(entidade_requisitante=entidade).order_by('pessoa__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        entidades_com_acessos.append({
            'entidade': entidade,
            'acessos': acessos_entidade
        })

    context = {
        "entidades_com_acessos": entidades_com_acessos,
        "form": form,
        "adicionar_entidade": adicionar_entidade,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/entidades_acessos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_entidades_editar(request, pk=None):
    editar_entidade = 1

    entidade_editada = get_object_or_404(EntidadeRequisitante, pk=pk)

    form = EntidadeRequisitanteForm(request.POST or None, request.FILES or None, instance=entidade_editada)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Entidade editada com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos"))

    entidades = EntidadeRequisitante.objects.all()

    entidades_com_acessos = []
    for entidade in entidades:
        acessos_entidade = AcessosRequisitante.objects.filter(entidade_requisitante=entidade).order_by('pessoa__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        entidades_com_acessos.append({
            'entidade': entidade,
            'acessos': acessos_entidade
        })

    context = {
        "entidades_com_acessos": entidades_com_acessos,
        "form": form,
        "editar_entidade": editar_entidade,
        "entidade_editada": entidade_editada,
        "pk": pk,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/entidades_acessos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_entidades_apagar(request, pk=None):
    entidade = get_object_or_404(EntidadeRequisitante, pk=pk).delete()

    context = {
        'entidade': entidade,
    }
    return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos"))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_acessos_adicionar(request):
    adicionar_acesso = 1

    form = AcessosRequisitanteForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Acesso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos"))

    entidades = EntidadeRequisitante.objects.all()

    entidades_com_acessos = []
    for entidade in entidades:
        acessos_entidade = AcessosRequisitante.objects.filter(entidade_requisitante=entidade).order_by('pessoa__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        entidades_com_acessos.append({
            'entidade': entidade,
            'acessos': acessos_entidade
        })

    context = {
        "entidades_com_acessos": entidades_com_acessos,
        "form": form,
        "adicionar_acesso": adicionar_acesso,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/entidades_acessos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_acessos_editar(request, pk=None):
    editar_acesso = 1
    acesso = get_object_or_404(AcessosRequisitante, id=pk)
    form = AcessosRequisitanteForm(request.POST or None, request.FILES or None, instance=acesso)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Acesso editado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos"))

    entidades = EntidadeRequisitante.objects.all()

    entidades_com_acessos = []
    for entidade in entidades:
        acessos_entidade = AcessosRequisitante.objects.filter(entidade_requisitante=entidade).order_by('pessoa__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')
        entidades_com_acessos.append({
            'entidade': entidade,
            'acessos': acessos_entidade
        })

    context = {
        "entidades_com_acessos": entidades_com_acessos,
        "form": form,
        "editar_acesso": editar_acesso,
        "acesso": acesso,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/entidades_acessos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_acessos_apagar(request, pk=None):
    acesso = get_object_or_404(AcessosRequisitante, pk=pk).delete()

    context = {
        'acesso': acesso,
    }
    return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos"))


from django.db.models import Q

@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_requisicao(request):
    materiais = MaterialRequisicao.objects.all()

    # Verificar associações para cada MaterialRequisicao
    for material in materiais:
        # Verificar associações com Material
        material.tem_materiais = Material.objects.filter(material_requisicao=material).exists()

        # Verificar associações com Entradas e Requisições
        material.tem_entradas = Material.objects.filter(
            material_requisicao=material,
            entradas__isnull=False
        ).exists()
        material.tem_requisicoes = material.elementosrequisicao_set.exists()

    context = {
        "materiais": materiais,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/material_requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_material_requisicao = 1
    materiais = MaterialRequisicao.objects.all()
    form = SecLogMaterialRequisicaoForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Material adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_material_requisicao"))

    context = {
        "feriados_anuais": feriados_anuais,
        "materiais": materiais,
        "adicionar_material_requisicao": adicionar_material_requisicao,
        "form": form,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/material_requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_material_requisicao = 1
    materiais = MaterialRequisicao.objects.all()
    material = get_object_or_404(MaterialRequisicao, id=pk)
    form = SecLogMaterialRequisicaoForm(request.POST or None, request.FILES or None, instance=material)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Material editado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_material_requisicao"))

    context = {
        "feriados_anuais": feriados_anuais,
        "materiais": materiais,
        "editar_material_requisicao": editar_material_requisicao,
        "material": material,
        "form": form,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/material_requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_apagar(request, pk=None):
    material = get_object_or_404(MaterialRequisicao, id=pk)
    material.delete()
    return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao'), request)


from django.db.models import Count, Q

@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_deposito(request):
    hoje = timezone.now().date()

    # Obter materiais e anotar total de saídas e total de entradas
    materiais = Material.objects.filter(
        Q(data_fim_uso__gt=hoje) | Q(data_fim_uso__isnull=True) | Q(data_fim_uso=None)
    ).annotate(
        total_saidas=Count('saidas'),
        total_entradas=Count('entradas')  # Anotar o total de entradas relacionadas
    )

    context = {
        "hoje": hoje,
        "materiais": materiais,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/material_deposito.html', context)


from django.db.models import Count, Q
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage

@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_deposito_global(request):
    material_deposito_global = 1
    hoje = timezone.now().date()

    # Obter materiais e anotar total de saídas e entradas
    materiais = Material.objects.all().order_by(
        'material_requisicao__tipo',
        'material_requisicao__designacao',
        'designacao'
    ).annotate(
        total_saidas=Count('saidas'),
        total_entradas=Count('entradas')  # Adiciona a contagem de entradas relacionadas
    )

    page = request.GET.get('page', 1)
    paginator = Paginator(materiais, 1000)

    try:
        materiais_paginados = paginator.page(page)
    except PageNotAnInteger:
        materiais_paginados = paginator.page(1)
    except EmptyPage:
        materiais_paginados = paginator.page(paginator.num_pages)

    context = {
        "material_deposito_global": material_deposito_global,
        "hoje": hoje,
        "materiais": materiais,
        "materiais_paginados": materiais_paginados,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/material_deposito.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_deposito_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_material_deposito = 1
    materiais = Material.objects.all()
    form = SecLogMaterialForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Material adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_material_deposito"))

    context = {
        "feriados_anuais": feriados_anuais,
        "materiais": materiais,
        "adicionar_material_deposito": adicionar_material_deposito,
        "form": form,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/material_deposito.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_deposito_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_material_deposito = 1
    materiais = Material.objects.all()
    material = get_object_or_404(Material, id=pk)
    form = SecLogMaterialForm(request.POST or None, request.FILES or None, instance=material)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Material editado com sucesso!')
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_requisicoes_administracao_material_deposito"))

    context = {
        "feriados_anuais": feriados_anuais,
        "materiais": materiais,
        "editar_material_deposito": editar_material_deposito,
        "material": material,
        "form": form,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/material_deposito.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_deposito_apagar(request, pk=None):
    material = get_object_or_404(Material, id=pk)
    material.delete()
    return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_deposito'), request)
