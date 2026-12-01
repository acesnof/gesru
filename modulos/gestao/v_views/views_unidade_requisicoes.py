from django.contrib import messages
from django.http import HttpResponseRedirect
from modulos.gestao.forms import *
from modulos.permissoes import admin_requisicoes
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from modulos.gestao.models import *
from modulos.gestao.models import EntidadeRequisitante
from django.utils import timezone
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Sum
from django.shortcuts import render
from django.contrib.auth.models import Group
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse


# Administração

from django.contrib.auth.models import Group

@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes(request):
    ano_atual = int(datetime.now().year)
    anos = list(range(2023, ano_atual + 11))

    pessoa = request.user.id  # ID do utilizador conectado

    # Obter a pessoa vinculada através do User
    pessoa_vinculada = PessoaVinculada.objects.get(user=request.user)

    # Verificar se o utilizador tem acesso a pelo menos uma entidade
    tem_acesso_entidade = AcessosRequisitante.objects.filter(pessoa=pessoa_vinculada).exists()

    # Verificar se o utilizador pertence ao grupo de segurança "EM SecLog Reabastecimento"
    grupo_seguranca = Group.objects.get(name="EM SecLog Reabastecimento")
    pertence_grupo_seguranca = grupo_seguranca in request.user.groups.all()

    # Obter as entidades que essa pessoa tem acesso
    entidades_acessiveis = AcessosRequisitante.objects.filter(pessoa=pessoa_vinculada).values_list('entidade_requisitante', flat=True)

    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    # Verifica se o ano foi fornecido
    if get_ano != '' and get_ano is not None:
        ano_escolhido = get_ano
    else:
        ano_escolhido = int(ano_atual)

    # Filtra as requisições pelo ano escolhido e pelas entidades que a pessoa tem acesso,
    # ou todas as requisições se o utilizador pertence ao grupo de segurança
    if pertence_grupo_seguranca:
        # utilizadors do grupo "EM SecLog Reabastecimento" veem todas as requisições do ano escolhido
        requisicoes = Requisicao.objects.filter(data__year=ano_escolhido).order_by('-data', '-numero_interno')
    else:
        # Demais utilizadors veem apenas as requisições associadas às suas entidades acessíveis
        requisicoes = Requisicao.objects.filter(
            Q(data__year=ano_escolhido) & Q(entidade_requisitante__in=entidades_acessiveis)
        ).order_by('-data', '-numero_interno')

    # Configura o paginador
    page = request.GET.get('page', 1)
    paginator = Paginator(requisicoes, 500)

    try:
        requisicoes = paginator.page(page)
    except PageNotAnInteger:
        requisicoes = paginator.page(1)
    except EmptyPage:
        requisicoes = paginator.page(paginator.num_pages)

    # Monta a lista de informações para o modelo
    requisicao_material_info = []
    for requisicao in requisicoes:
        # Obtém todos os materiais relacionados com a requisição
        materiais = ElementosRequisicao.objects.filter(requisicao=requisicao).order_by('material__tipo', 'material__designacao')

        # Adiciona a soma de quantidades fornecidas apenas se a requisição estiver concluída
        for material in materiais:
            if requisicao.concluida:
                saidas = Saidas.objects.filter(elemento_requisicao=material)
                soma_quantidade_fornecida = saidas.aggregate(total_quantidade=Sum('quantidade_saida'))['total_quantidade'] or 0
                material.soma_quantidade_fornecida = soma_quantidade_fornecida
            else:
                material.soma_quantidade_fornecida = None

        requisicao_material_info.append({
            'requisicao': requisicao,
            'materiais': materiais
        })

    # Verifica se o utilizador tem acesso por entidade ou pelo grupo de segurança
    tem_acesso = tem_acesso_entidade or pertence_grupo_seguranca

    # Passa os dados para o modelo
    context = {
        "anos": anos,
        'ano_escolhido': ano_escolhido,
        'requisicoes': requisicoes,
        'requisicao_material_info': requisicao_material_info,
        'pessoa': pessoa,
        'tem_acesso': tem_acesso  # Passa a variável 'tem_acesso' para o contexto
    }

    return render(request, 'unidade/requisicoes/index.html', context)



@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_requisicao = 1

    if request.method == 'POST':
        form = RequisicoesForm(request.POST, user=request.user)  # Passa o utilizador para o formulário
        if form.is_valid():
            registro = form.save(commit=False)
            if not registro.pk:
                registro.criado_por = request.user
                registro.criado_em = timezone.now()
            else:
                registro.atualizado_por = request.user
                registro.atualizado_em = timezone.now()
            registro.save()
            messages.success(request, 'Requisição adicionada com sucesso!')
            return HttpResponseRedirect(reverse("unidade_requisicoes"))
    else:
        form = RequisicoesForm(user=request.user)  # Passa o utilizador para o formulário
    pessoa = request.user.id  # ID do utilizador conectado

    # Obter a pessoa vinculada através do User
    pessoa_vinculada = PessoaVinculada.objects.get(user=request.user)

    # Verificar se o utilizador tem pelo menos uma entidade_requisitante atribuída
    tem_acesso_entidade = AcessosRequisitante.objects.filter(pessoa=pessoa_vinculada).exists()

    # Obter as entidades que essa pessoa tem acesso
    entidades_acessiveis = AcessosRequisitante.objects.filter(pessoa=pessoa_vinculada).values_list('entidade_requisitante', flat=True)

    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')

    # Verifica se o ano foi fornecido
    if get_ano != '' and get_ano is not None:
        ano_escolhido = get_ano
    else:
        ano_escolhido = int(ano_atual)

    # Filtra as requisições pelo ano escolhido e pelas entidades que a pessoa tem acesso
    requisicoes = Requisicao.objects.filter(
        Q(data__year=ano_escolhido) & Q(entidade_requisitante__in=entidades_acessiveis)
    )

    # Configura o paginador
    page = request.GET.get('page', 1)
    paginator = Paginator(requisicoes, 500)

    try:
        requisicoes = paginator.page(page)
    except PageNotAnInteger:
        requisicoes = paginator.page(1)
    except EmptyPage:
        requisicoes = paginator.page(paginator.num_pages)

    # Monta a lista de informações para o modelo
    requisicao_material_info = []
    for requisicao in requisicoes:
        # Obtém todos os materiais relacionados com a requisição
        materiais = ElementosRequisicao.objects.filter(requisicao=requisicao).order_by('material__tipo', 'material__designacao')

        # Adiciona a soma de quantidades fornecidas apenas se a requisição estiver concluída
        for material in materiais:
            if requisicao.concluida:
                saidas = Saidas.objects.filter(elemento_requisicao=material)
                soma_quantidade_fornecida = saidas.aggregate(total_quantidade=Sum('quantidade_saida'))['total_quantidade'] or 0
                material.soma_quantidade_fornecida = soma_quantidade_fornecida
            else:
                material.soma_quantidade_fornecida = None

        requisicao_material_info.append({
            'requisicao': requisicao,
            'materiais': materiais
        })

    context = {
        'feriados_anuais': feriados_anuais,
        'form': form,
        'ano_escolhido': ano_escolhido,
        'requisicoes': requisicoes,
        'adicionar_requisicao': adicionar_requisicao,
        'requisicao_material_info': requisicao_material_info,
        'pessoa': pessoa,
        'tem_acesso_entidade': tem_acesso_entidade  # Passa a variável para o modelo
    }

    return render(request, 'unidade/requisicoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_requisicao = 1

    if pk:
        registro = get_object_or_404(Requisicao, pk=pk)
    else:
        registro = None

    if request.method == 'POST':
        form = RequisicoesForm(request.POST, instance=registro, user=request.user)
        if form.is_valid():
            registro = form.save(commit=False)

            # Verifica e atualiza quem editou as aprovações e suas datas
            # Aprovada 1
            if form.cleaned_data['aprovada_1'] and not registro.pessoa_aprovada_1:
                registro.data_aprovada_1 = timezone.now()
                registro.pessoa_aprovada_1 = request.user
            elif not form.cleaned_data['aprovada_1']:  # Se a aprovação foi revertida
                registro.data_aprovada_1 = None
                registro.pessoa_aprovada_1 = None

            # Aprovada 2
            if form.cleaned_data['aprovada_2'] and not registro.pessoa_aprovada_2:
                registro.data_aprovada_2 = timezone.now()
                registro.pessoa_aprovada_2 = request.user
            elif not form.cleaned_data['aprovada_2']:  # Se a aprovação foi revertida
                registro.data_aprovada_2 = None
                registro.pessoa_aprovada_2 = None

            # Aprovada 3
            if form.cleaned_data['aprovada_3'] and not registro.pessoa_aprovada_3:
                registro.data_aprovada_3 = timezone.now()
                registro.pessoa_aprovada_3 = request.user
            elif not form.cleaned_data['aprovada_3']:  # Se a aprovação foi revertida
                registro.data_aprovada_3 = None
                registro.pessoa_aprovada_3 = None

            # Nova lógica para verificar se a requisição foi marcada como "recebida"
            if form.cleaned_data['recebida'] and not registro.pessoa_recebida:
                registro.data_recebida = timezone.now()  # Registrar a data em que foi marcada como recebida
                registro.pessoa_recebida = request.user  # Registrar o utilizador que marcou como recebida
            elif not form.cleaned_data['recebida']:  # Se o campo "recebida" foi desmarcado
                registro.data_recebida = None
                registro.pessoa_recebida = None

            # Campos padrão de criação e atualização
            if not registro.pk:
                registro.criado_por = request.user
                registro.criado_em = timezone.now()
            else:
                registro.atualizado_por = request.user
                registro.atualizado_em = timezone.now()

            registro.save()
            messages.success(request, 'Requisição editada com sucesso!')
            return HttpResponseRedirect(reverse("unidade_requisicoes"))
    else:
        form = RequisicoesForm(instance=registro, user=request.user)

    # O restante da lógica continua igual, inclusive a parte de permissões e contexto
    pessoa_vinculada = PessoaVinculada.objects.get(user=request.user)

    # Verificar se o utilizador tem pelo menos uma entidade_requisitante atribuída
    tem_acesso_entidade = AcessosRequisitante.objects.filter(pessoa=pessoa_vinculada).exists()

    acessos_requisitante = AcessosRequisitante.objects.filter(pessoa=pessoa_vinculada)

    aprova_1 = False
    aprova_2 = False
    aprova_3 = False

    if registro:
        for acesso in acessos_requisitante:
            if acesso.entidade_requisitante == registro.entidade_requisitante:
                aprova_1 = acesso.aprova_1
                aprova_2 = acesso.aprova_2
                aprova_3 = acesso.aprova_3

    entidades_acessiveis = acessos_requisitante.values_list('entidade_requisitante', flat=True)
    ano_atual = timezone.now().year
    get_ano = request.GET.get('get_ano')
    ano_escolhido = get_ano if get_ano else int(ano_atual)

    requisicoes = Requisicao.objects.filter(
        Q(data__year=ano_escolhido) & Q(entidade_requisitante__in=entidades_acessiveis)
    )

    page = request.GET.get('page', 1)
    paginator = Paginator(requisicoes, 500)

    try:
        requisicoes = paginator.page(page)
    except PageNotAnInteger:
        requisicoes = paginator.page(1)
    except EmptyPage:
        requisicoes = paginator.page(paginator.num_pages)

    # Monta a lista de informações para o modelo
    requisicao_material_info = []
    for requisicao in requisicoes:
        # Obtém todos os materiais relacionados com a requisição
        materiais = ElementosRequisicao.objects.filter(requisicao=requisicao).order_by('material__tipo', 'material__designacao')

        # Adiciona a soma de quantidades fornecidas apenas se a requisição estiver concluída
        for material in materiais:
            if requisicao.concluida:
                saidas = Saidas.objects.filter(elemento_requisicao=material)
                soma_quantidade_fornecida = saidas.aggregate(total_quantidade=Sum('quantidade_saida'))['total_quantidade'] or 0
                material.soma_quantidade_fornecida = soma_quantidade_fornecida
            else:
                material.soma_quantidade_fornecida = None

        requisicao_material_info.append({
            'requisicao': requisicao,
            'materiais': materiais
        })

    context = {
        'feriados_anuais': feriados_anuais,
        'form': form,
        'ano_escolhido': ano_escolhido,
        'requisicoes': requisicoes,
        'editar_requisicao': editar_requisicao,
        'requisicao_material_info': requisicao_material_info,
        'registro': registro,
        'aprova_1': aprova_1,
        'aprova_2': aprova_2,
        'aprova_3': aprova_3,
        'tem_acesso_entidade': tem_acesso_entidade,
    }

    return render(request, 'unidade/requisicoes/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_apagar(request, pk=None):
    requisicao = get_object_or_404(Requisicao, id=pk).delete()

    context = {
        'requisicao': requisicao,
    }
    return HttpResponseRedirect(reverse("unidade_requisicoes"))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_imprimir(request, pk=None):
    requisicao = get_object_or_404(Requisicao, id=pk)
    elementos_requisicao = ElementosRequisicao.objects.filter(Q(requisicao=pk))

    context = {
        'requisicao': requisicao,
        'elementos_requisicao': elementos_requisicao,
    }

    return render(request, 'unidade/requisicoes/requisicao_material.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_elementos_adicionar(request, pk=None):
    adicionar_elementos = 1

    requisicao = get_object_or_404(Requisicao, id=pk)

    elementos = ElementosRequisicao.objects.filter(requisicao=pk)

    form = ElementosRequisicaoForm(request.POST or None, request.FILES or None, initial={'requisicao': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Elementos adicionados com sucesso!')
        return HttpResponseRedirect(reverse("unidade_requisicoes_elementos_adicionar", kwargs={'pk': pk}))

    context = {
        'requisicao': requisicao,
        'elementos': elementos,
        'form': form,
        'adicionar_elementos': adicionar_elementos,
    }

    return render(request, 'unidade/requisicoes/elementos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_elementos_editar(request, pk=None, pkk=None):
    editar_elementos = 1

    requisicao = get_object_or_404(Requisicao, id=pk)

    elemento = get_object_or_404(ElementosRequisicao, id=pkk)

    elementos = ElementosRequisicao.objects.filter(requisicao=pk)

    form = ElementosRequisicaoForm(request.POST or None, request.FILES or None, instance=elemento)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Elementos adicionados com sucesso!')
        return HttpResponseRedirect(reverse("unidade_requisicoes_elementos_adicionar", kwargs={'pk': pk}))

    context = {
        'requisicao': requisicao,
        'elemento': elemento,
        'elementos': elementos,
        'form': form,
        'editar_elementos': editar_elementos,
    }

    return render(request, 'unidade/requisicoes/elementos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_elementos_apagar(request, pk=None, pkk=None):
    elemento = get_object_or_404(ElementosRequisicao, id=pkk).delete()

    context = {
        'elemento': elemento,
    }
    return HttpResponseRedirect(reverse("unidade_requisicoes_elementos_adicionar", kwargs={'pk': pk}))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_entidades_requisitantes_depositos(request):
    user = request.user  # utilizador logado

    # Verificar se o utilizador está no grupo "EM SecLog Reabastecimento"
    seclog_group = Group.objects.get(name="EM SecLog Reabastecimento")

    # Obter as entidades requisitantes com base nas permissões do utilizador ou no grupo "EM SecLog Reabastecimento"
    if seclog_group in user.groups.all():
        entidades_requisitantes = EntidadeRequisitante.objects.filter(ativa=True)
    else:
        acessos_requisitante = AcessosRequisitante.objects.filter(pessoa=user.pessoa_vinculada)
        entidades_requisitantes = EntidadeRequisitante.objects.filter(id__in=acessos_requisitante.values('entidade_requisitante'))

    # Obter todos os IDs das entidades requisitantes às quais o utilizador tem acesso
    entidade_requisitante_ids = list(entidades_requisitantes.values_list('id', flat=True))

    # Filtrar saídas de material
    saidas = Saidas.objects.filter(
        requisicao__entidade_requisitante__id__in=entidade_requisitante_ids,
        requisicao__concluida=True
    ).select_related('material', 'requisicao').order_by('elemento_requisicao__material__tipo', 'elemento_requisicao__material__designacao')

    # Filtrar saídas do depósito para as entidades requisitantes
    saidas_deposito_entidade = DepositosEntidadesRequisitantesSaidas.objects.filter(
        entidade_requisitante__id__in=entidade_requisitante_ids
    ).select_related('material')

    # Construir a tabela com as informações necessárias
    tabela_resultados = []
    for saida in saidas:
        tipo = saida.elemento_requisicao.material.tipo
        tipo_grupo = saida.elemento_requisicao.material.designacao
        material = saida.material
        entradas = saidas.filter(material=material).aggregate(total_entradas=Sum('quantidade_saida'))['total_entradas'] or 0
        saidas_material = saidas_deposito_entidade.filter(material=material).aggregate(total_saidas=Sum('quantidade_saida'))['total_saidas'] or 0
        existencias = entradas - saidas_material
        valor_unitario = material.valor_com_iva or 0
        valor_mercadoria = existencias * valor_unitario
        alerta_minimo = material.material_requisicao.aviso_minimo

        # Adicionar à tabela de resultados
        tabela_resultados.append({
            'entidade_requisitante': saida.requisicao.entidade_requisitante.nome,
            'entidade_requisitante_id': saida.requisicao.entidade_requisitante.id,
            'material': material.codigo,
            'material_id': material.id,
            'designacao': material.designacao,
            'valor_unitario': valor_unitario,
            'entradas': entradas,
            'saidas': saidas_material,
            'existencias': existencias,
            'valor_mercadoria': valor_mercadoria,
            'alerta': alerta_minimo,
            'tipo': tipo,
            'tipo_grupo': tipo_grupo,
        })

    context = {
        'entidades_requisitantes': entidades_requisitantes,
        'tabela_resultados': tabela_resultados,
    }

    return render(request, 'unidade/requisicoes/entidades_requisitantes/depositos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_depositos_saidas(request):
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

    # Defina quais entidades o utilizador tem acesso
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

    return render(request, 'unidade/requisicoes/entidades_requisitantes/depositos/saidas/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_depositos_saidas_material_adicionar(request, entidade_requisitante_id, material_id):
    feriados_anuais = FeriadosGlobal.objects.all()
    adicionar_saida = 1
    entidade_requisitante = get_object_or_404(EntidadeRequisitante, id=entidade_requisitante_id)
    material = get_object_or_404(Material, id=material_id)

    if request.method == 'POST':
        form = DepositosEntidadesRequisitantesSaidasForm(request.POST)
        if form.is_valid():
            saida = form.save(commit=False)
            saida.entidade_requisitante = entidade_requisitante
            saida.material = material
            saida.save()
            messages.success(request, 'Saída de material adicionada com sucesso.')
            # Redirecionar para a página de consulta com o filtro aplicado
            return redirect(
                f"{reverse('unidade_requisicoes_entidades_requisitantes_depositos')}?entidade_requisitante={entidade_requisitante_id}"
            )
    else:
        form = DepositosEntidadesRequisitantesSaidasForm(initial={
            'entidade_requisitante': entidade_requisitante,
            'material': material
        })

    context = {
        'feriados_anuais': feriados_anuais,
        'form': form,
        'entidade_requisitante': entidade_requisitante,
        'material': material,
        'adicionar_saida': adicionar_saida
    }
    return render(request, 'unidade/requisicoes/entidades_requisitantes/depositos/saidas/saidas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_depositos_saidas_material_editar(request, saida_id):
    feriados_anuais = FeriadosGlobal.objects.all()
    editar_saida = 1
    saida = get_object_or_404(DepositosEntidadesRequisitantesSaidas, id=saida_id)
    entidade_id = saida.entidade_requisitante.id

    if request.method == 'POST':
        form = DepositosEntidadesRequisitantesSaidasForm(request.POST, instance=saida)  # Certifique-se de que SaidaForm está criado para o formulário de edição
        if form.is_valid():
            form.save()
            messages.success(request, 'Saída atualizada com sucesso!')
            # Construindo a URL corretamente com reverse e query string
            url = reverse('unidade_requisicoes_depositos_saidas') + f'?entidade_requisitante={entidade_id}'
            return redirect(url)
    else:
        form = DepositosEntidadesRequisitantesSaidasForm(instance=saida)

    context = {
        'feriados_anuais': feriados_anuais,
        'form': form,
        'saida': saida,
        'editar_saida': editar_saida,
    }
    return render(request, 'unidade/requisicoes/entidades_requisitantes/depositos/saidas/saidas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_depositos_saidas_material_apagar(request, saida_id):
    # Obtendo o objeto `saida` antes de deletá-lo
    saida = get_object_or_404(DepositosEntidadesRequisitantesSaidas, id=saida_id)
    entidade_id = saida.entidade_requisitante.id  # Armazena o `entidade_id` antes de deletar
    saida.delete()  # Exclui o objeto após salvar a referência à entidade

    # Redireciona para a lista com o filtro da entidade
    return redirect(f"{reverse('unidade_requisicoes_depositos_saidas')}?entidade_requisitante={entidade_id}")


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes, login_url='/acesso_negado/')
def unidade_requisicoes_depositos_entradas(request):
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

    # Defina quais entidades o utilizador tem acesso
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

    return render(request, 'unidade/requisicoes/entidades_requisitantes/depositos/entradas/index.html', context)
