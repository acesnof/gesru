from django.db.models import Max
from django.db import transaction
from django.template.loader import render_to_string
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.forms import *
from modulos.permissoes import (
    acesso_estatistica_deposito,
    admin_comando_cmdt,
    admin_em_seclog_reabastecimento,
    admin_requisicoes_administracao,
)
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from datetime import date
from modulos.gestao.models import *
from calendar import monthrange
from collections import defaultdict
from django.db.models import F, Sum
from django.shortcuts import render
from operator import itemgetter
from django.http import JsonResponse
from modulos.gestao.v_views.views_em_seclog_financeira import _seclog_modal_form, _seclog_modal_apagar
from modulos.gestao.models import EntidadeRequisitante
from django.db.models import Count
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.db.models.functions import TruncDate
from modulos.anos import anos_aplicacao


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
    # tipos com material no depósito (os outros não aparecem nos filtros)
    tipos_disponiveis = [t for t in TipoMaterialRequisicao.nomes() if Deposito.objects.filter(material__material_requisicao__tipo=t).exists()]

    # Adicionar valor padrão para "tipo" caso não esteja definido
    if not tipos_selecionados:
        tipos_selecionados = tipos_disponiveis[:1]

    data_inicial = request.GET.get('data_inicial')
    data_final = request.GET.get('data_final')

    if not data_inicial or not data_final:
        data_atual = date.today()
        data_inicial = data_atual.replace(day=1)
        data_final = data_atual.replace(day=monthrange(data_atual.year, data_atual.month)[1])
    else:
        data_inicial = datetime.strptime(data_inicial, '%Y-%m-%d').date()
        data_final = datetime.strptime(data_final, '%Y-%m-%d').date()
        if data_final < data_inicial:  # período invertido (ex.: URL manual): troca as datas
            data_inicial, data_final = data_final, data_inicial

    queryset_depositos = Deposito.objects.select_related('material__material_requisicao').order_by(
        'material__material_requisicao__tipo', 'material__material_requisicao__designacao'
    )
    if tipos_selecionados:
        queryset_depositos = queryset_depositos.filter(material__material_requisicao__tipo__in=tipos_selecionados)
    entidades_requisitantes = EntidadeRequisitante.objects.filter(Q(ativa=True))
    nr_entidades_requisitantes = entidades_requisitantes.count()

    saidas_periodo = Saidas.objects.filter(data_saida__date__range=(data_inicial, data_final))
    saidas_por_entidade = defaultdict(dict)
    totais_por_entidade = saidas_periodo.filter(
        material_id__in=queryset_depositos.order_by().values('material_id'),
        requisicao__entidade_requisitante__in=entidades_requisitantes,
    ).order_by().values('material_id', 'requisicao__entidade_requisitante_id').annotate(
        total=Sum('quantidade_saida'),
    )
    for total in totais_por_entidade:
        saidas_por_entidade[total['material_id']][total['requisicao__entidade_requisitante_id']] = total['total']

    depositos = []

    for deposito in queryset_depositos:
        if (not deposito.material.data_adicao or deposito.material.data_adicao <= data_final) and (
                not deposito.material.data_fim_uso or deposito.material.data_fim_uso >= data_inicial):
            total_entradas = Entradas.objects.filter(
                material=deposito.material,
                data_entrada__range=[data_inicial, data_final]
            ).aggregate(total_entradas=Sum('quantidade_entrada'))['total_entradas'] or 0

            total_saidas = saidas_periodo.filter(
                material_id=deposito.material_id,
            ).aggregate(total_saidas=Sum('quantidade_saida'))['total_saidas'] or 0

            total_entradas_ate_data_inicial = Entradas.objects.filter(
                material=deposito.material,
                data_entrada__lt=data_inicial
            ).aggregate(total_entradas=Sum('quantidade_entrada'))['total_entradas'] or 0

            total_saidas_ate_data_inicial = Saidas.objects.filter(
                material=deposito.material,
                data_saida__date__lt=data_inicial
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
            'saidas_por_entidade': saidas_por_entidade.get(deposito.material_id, {}),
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
        'tipos_selecionados': tipos_selecionados,
        'tipos_disponiveis': tipos_disponiveis,
    }

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/index.html', context)


AGREGACOES_ESTATISTICA = {
    'mensal': 'Mensal',
    'trimestral': 'Trimestral',
    'semestral': 'Semestral',
    'anual': 'Anual',
}


@login_required(login_url="/login/")
@user_passes_test(acesso_estatistica_deposito, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_estatistica(request):
    hoje = timezone.localdate()
    inicio_ano = hoje.replace(month=1, day=1)
    erro_periodo = ''
    try:
        data_inicial = parse_date(request.GET.get('data_inicial') or inicio_ano.isoformat())
        data_final = parse_date(request.GET.get('data_final') or hoje.isoformat())
    except ValueError:
        data_inicial = data_final = None
    if data_inicial is None or data_final is None:
        erro_periodo = 'Introduza datas válidas para o período.'
        data_inicial, data_final = inicio_ano, hoje
    elif data_final < data_inicial:
        erro_periodo = 'A data final deve ser igual ou posterior à data inicial.'
        data_inicial, data_final = inicio_ano, hoje

    materiais_por_requisicao = defaultdict(list)
    requisicao_por_material = {}
    materiais = Material.objects.filter(material_requisicao__isnull=False).order_by('designacao', 'pk')
    for material in materiais:
        material_id = str(material.pk)
        material_requisicao_id = str(material.material_requisicao_id)
        requisicao_por_material[material_id] = material_requisicao_id
        materiais_por_requisicao[material_requisicao_id].append({
            'id': material_id,
            'nome': str(material),
        })

    materiais_requisicao = MaterialRequisicao.objects.filter(
        pk__in=materiais.order_by().values('material_requisicao_id'),
    ).order_by('tipo', 'designacao', 'pk')
    requisicao_id = request.GET.get('material_requisicao', '')
    deposito_id = request.GET.get('material_deposito', '')
    material_top_id = request.GET.get('material_top', '')
    entidade_top_id = request.GET.get('entidade_top', '')
    entidades_disponiveis = {
        str(entidade.pk): entidade.abreviatura or entidade.nome or f'Entidade {entidade.pk}'
        for entidade in EntidadeRequisitante.objects.order_by('abreviatura', 'nome', 'pk')
    }
    entidades_pedidas = [entidade_top_id] if entidade_top_id else request.GET.getlist('entidade')
    entidades_selecionadas = {
        pk: entidades_disponiveis[pk] for pk in dict.fromkeys(entidades_pedidas)
        if pk in entidades_disponiveis
    }
    if request.GET.get('limpar_entidade'):
        entidades_selecionadas = {}

    if material_top_id in requisicao_por_material:
        requisicao_id = requisicao_por_material[material_top_id]
        deposito_id = material_top_id

    opcoes_deposito = materiais_por_requisicao.get(requisicao_id, [])
    deposito_ids = [opcao['id'] for opcao in opcoes_deposito]
    if deposito_id not in deposito_ids:
        deposito_id = ''

    pontos = []
    resumo = None
    top_materiais = []
    top_entidades = []
    saidas_periodo = Saidas.objects.annotate(dia=TruncDate('data_saida')).filter(
        dia__range=(data_inicial, data_final),
    )
    if not erro_periodo:
        top_materiais = list(saidas_periodo.filter(
            material__material_requisicao__isnull=False,
        ).values(item_id=F('material_id'), nome=F('material__designacao')).annotate(
            quantidade=Sum('quantidade_saida'),
        ).filter(quantidade__gt=0).order_by('-quantidade', 'nome', 'item_id')[:5])
        saidas_material = saidas_periodo
        if deposito_ids:
            saidas_material = saidas_periodo.filter(
                material_id__in=[deposito_id] if deposito_id else deposito_ids,
            )
            top_entidades = list(saidas_material.filter(
                requisicao__entidade_requisitante__isnull=False,
            ).values(
                item_id=F('requisicao__entidade_requisitante_id'),
                nome=F('requisicao__entidade_requisitante__abreviatura'),
                nome_completo=F('requisicao__entidade_requisitante__nome'),
            ).annotate(quantidade=Sum('quantidade_saida')).filter(
                quantidade__gt=0,
            ).order_by('-quantidade', 'nome', 'item_id')[:5])

        saidas = saidas_material
        if entidades_selecionadas:
            saidas = saidas.filter(requisicao__entidade_requisitante_id__in=entidades_selecionadas)
        # artigos do depósito que saíram, por dia e entidade (detalhe ao clicar no valor)
        materiais_por_dia_entidade = defaultdict(list)
        for linha in saidas.values(
            'dia', 'requisicao__entidade_requisitante_id', 'material_id', 'material__designacao',
        ).annotate(quantidade=Sum('quantidade_saida')).filter(quantidade__gt=0).order_by(
            'dia', 'requisicao__entidade_requisitante_id', '-quantidade', 'material__designacao',
        ):
            chave = (linha['dia'].isoformat(), str(linha['requisicao__entidade_requisitante_id'] or ''))
            materiais_por_dia_entidade[chave].append({
                'nome': linha['material__designacao'] or f"Material {linha['material_id']}",
                'quantidade': linha['quantidade'],
            })

        saidas = saidas.values('dia', 'requisicao__entidade_requisitante_id').annotate(
            quantidade=Sum('quantidade_saida'),
            valor=Sum(F('quantidade_saida') * F('material__valor_com_iva')),
            quantidade_sem_preco=Sum('quantidade_saida', filter=Q(material__valor_com_iva__isnull=True)),
        ).order_by(
            'dia', '-quantidade', 'requisicao__entidade_requisitante_id',
        )
        pontos_por_dia = {}
        totais_por_entidade = defaultdict(int)
        valor_total = None
        quantidade_sem_preco = 0
        for saida in saidas:
            dia = saida['dia'].isoformat()
            ponto = pontos_por_dia.setdefault(dia, {'x': dia, 'y': 0, 'valor': None, 'sem_preco': 0, 'entidades': []})
            ponto['y'] += saida['quantidade']
            if saida['valor'] is not None:
                valor_total = (valor_total or 0) + saida['valor']
                ponto['valor'] = (ponto['valor'] or 0) + float(saida['valor'])
            quantidade_sem_preco += saida['quantidade_sem_preco'] or 0
            ponto['sem_preco'] += saida['quantidade_sem_preco'] or 0
            entidade_id = str(saida['requisicao__entidade_requisitante_id'] or '')
            if entidade_id:
                totais_por_entidade[entidade_id] += saida['quantidade']
            ponto['entidades'].append({
                'id': entidade_id,
                'nome': entidades_disponiveis.get(entidade_id, 'Sem entidade associada'),
                'quantidade': saida['quantidade'],
                'materiais': materiais_por_dia_entidade.get((dia, entidade_id), []),
            })
        pontos = list(pontos_por_dia.values())
        if pontos:
            total_saidas = sum(ponto['y'] for ponto in pontos)
            pico = max(pontos, key=itemgetter('y'))
            entidade_principal = min(
                totais_por_entidade,
                key=lambda pk: (-totais_por_entidade[pk], entidades_disponiveis.get(pk, '').casefold(), pk),
                default=None,
            )
            resumo = {
                'total': total_saidas,
                'valor_total': valor_total,
                'quantidade_sem_preco': quantidade_sem_preco,
                'media_diaria': total_saidas / ((data_final - data_inicial).days + 1),
                'dias_com_saidas': sum(ponto['y'] > 0 for ponto in pontos),
                'pico': pico['y'],
                'data_pico': date.fromisoformat(pico['x']),
                'entidade_principal': entidades_disponiveis.get(entidade_principal),
                'quantidade_entidade_principal': totais_por_entidade.get(entidade_principal),
            }

    pode_gerir_reabastecimento = admin_em_seclog_reabastecimento(request.user).exists()
    dashboard_comando = ''
    if not pode_gerir_reabastecimento:
        dashboard_comando = (
            'comando_cmdt_dashboard' if admin_comando_cmdt(request.user).exists() else 'comando_2cmdt_dashboard'
        )

    return render(request, 'gestao/em/seclog/reabastecimento/deposito/estatistica.html', {
        'pode_gerir_reabastecimento': pode_gerir_reabastecimento,
        'dashboard_comando': dashboard_comando,
        'data_inicial': data_inicial,
        'data_final': data_final,
        'erro_periodo': erro_periodo,
        'materiais_requisicao': materiais_requisicao,
        'requisicao_id': requisicao_id if deposito_ids else '',
        'materiais_por_requisicao': dict(materiais_por_requisicao),
        'opcoes_deposito': opcoes_deposito,
        'deposito_id': deposito_id,
        # por omissão: consulta agregada (mensal) e, na discriminada, gráfico de barras
        'modo': request.GET.get('modo') if request.GET.get('modo') in ('agregada', 'discriminada') else 'agregada',
        'agregacao': (request.GET.get('agregacao') if request.GET.get('agregacao') in AGREGACOES_ESTATISTICA
                      else 'mensal'),
        'agregacoes': AGREGACOES_ESTATISTICA,
        'grafico_barras': request.GET.get('tipo_grafico') != 'line',
        'entidades_disponiveis': entidades_disponiveis,
        'entidades_selecionadas': entidades_selecionadas,
        'rankings': [
            {'titulo': 'Top 5 Saídas', 'campo': 'material_top', 'itens': top_materiais, 'selecionados': [deposito_id]},
            {'titulo': 'Top 5 Entidades', 'campo': 'entidade_top', 'itens': top_entidades,
             'selecionados': entidades_selecionadas},
        ],
        'mostrar_top': bool(
            (material_top_id and material_top_id == deposito_id)
            or entidade_top_id in entidades_selecionadas
        ),
        'pontos': pontos,
        'resumo': resumo,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    ano_atual = int(datetime.now().year)
    anos = anos_aplicacao()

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


def _entrada_form(request, instance=None):
    form = EntradasForm(request.POST or None, request.FILES or None, instance=instance)
    form.fields['data_entrada'].widget.attrs['class'] = 'form-control js-data'
    for campo in ('codigo', 'fornecedor', 'quantidade_entrada'):
        form.fields[campo].widget.attrs['class'] = 'form-control'
    form.fields['material'].widget.attrs['class'] = 'form-select'
    return form


def _entrada_modal(request, form, titulo, action_url, subtitulo=''):
    html = render_to_string('gestao/em/seclog/reabastecimento/deposito/modals/_entrada_form.html', {
        'form': form, 'titulo': titulo, 'subtitulo': subtitulo, 'action_url': action_url,
        'materiais_requisicao': MaterialRequisicao.objects.all().order_by('tipo', 'designacao'),
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas_material_novo(request):
    """Criação rápida de Material (Depósito) a partir do modal da entrada: devolve o id e o texto para o dropdown."""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'erros': ['Pedido inválido.']}, status=405)
    dados = request.POST.copy()
    if not dados.get('data_adicao'):
        dados['data_adicao'] = timezone.localdate().strftime('%d/%m/%Y')
    if not dados.get('valor_com_iva'):
        dados['valor_com_iva'] = '0'
    form = SecLogMaterialForm(dados)
    if form.is_valid():
        material = form.save()
        return JsonResponse({'success': True, 'id': material.pk, 'texto': str(material)})
    erros = [f'{form.fields[c].label if c in form.fields else ""}: {" ".join(e)}'.lstrip(': ') for c, e in form.errors.items()]
    return JsonResponse({'success': False, 'erros': erros}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas_adicionar(request):
    lista_url = reverse("em_seclog_reabastecimento_deposito_entradas")
    if not _fornecimento_ajax(request):
        # acesso direto (ex.: menu): abre a lista com o modal de adicionar
        return HttpResponseRedirect(lista_url + '?adicionar=1')
    form = _entrada_form(request)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _entrada_modal(request, form, 'Adicionar entrada de material', reverse('em_seclog_reabastecimento_deposito_entradas_adicionar'))


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas_editar(request, pk=None):
    entrada = get_object_or_404(Entradas, id=pk)
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse("em_seclog_reabastecimento_deposito_entradas"))
    form = _entrada_form(request, instance=entrada)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _entrada_modal(request, form, 'Editar entrada de material', reverse('em_seclog_reabastecimento_deposito_entradas_editar', kwargs={'pk': pk}),
                          subtitulo=f'{entrada.data_entrada:%d/%m/%Y} · {entrada.fornecedor or ""}' if entrada.data_entrada else '')


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_deposito_entradas_apagar(request, pk=None):
    entrada = get_object_or_404(Entradas, id=pk)
    if _fornecimento_ajax(request):
        if request.method == 'POST':
            entrada.delete()
            return JsonResponse({'success': True})
        return _seclog_modal_apagar(request, f'Tem a certeza que pretende apagar a entrada de {entrada.quantidade_entrada} × {entrada.material} ({entrada.fornecedor or "sem fornecedor"})?',
                                    reverse('em_seclog_reabastecimento_deposito_entradas_apagar', kwargs={'pk': pk}), titulo='Apagar entrada')

    entrada.delete()

    return HttpResponseRedirect(reverse('em_seclog_reabastecimento_deposito_entradas'))


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes(request):
    ano_atual = int(datetime.now().year)
    anos = anos_aplicacao()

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
    requisicao = get_object_or_404(Requisicao, id=pk)
    lista_url = reverse("em_seclog_reabastecimento_requisicoes")
    if not _fornecimento_ajax(request):
        # acesso direto: abre a lista com o modal desta validação
        return HttpResponseRedirect(f'{lista_url}?validar={pk}')
    form = RequisicoesValidacaoForm(request.POST or None, instance=requisicao)

    if request.method == 'POST' and form.is_valid():
        instance = form.save(commit=False)

        # Registar quem marcou como concluída / cancelada (e limpar ao desmarcar)
        if form.cleaned_data['concluida'] and not instance.pessoa_concluida:
            instance.pessoa_concluida = request.user
        elif not form.cleaned_data['concluida']:
            instance.pessoa_concluida = None

        if form.cleaned_data['cancelada'] and not instance.pessoa_cancelada:
            instance.pessoa_cancelada = request.user
        elif not form.cleaned_data['cancelada']:
            instance.pessoa_cancelada = None

        instance.save()
        return JsonResponse({'success': True})

    areas = [
        {'titulo': 'Levantamento', 'cor': 'blue', 'icone': 'ti-package-export', 'check': form['para_levantamento'], 'data': form['data_para_levantamento'], 'obs': form['levantamento_observacoes']},
        {'titulo': 'Conclusão', 'cor': 'primary', 'icone': 'ti-circle-check', 'check': form['concluida'], 'data': form['data_concluida'], 'obs': form['concluida_observacoes'],
         'aviso': '' if requisicao.recebida else 'Falta o «Recebido» por parte da entidade requisitante.'},
        {'titulo': 'Cancelamento', 'cor': 'danger', 'icone': 'ti-circle-x', 'check': form['cancelada'], 'data': form['data_cancelada'], 'obs': form['cancelada_observacoes']},
    ]
    return _fornecimento_modal(request, '_validacao.html', {
        'form': form, 'requisicao': requisicao, 'areas': areas,
        'action_url': reverse('em_seclog_reabastecimento_requisicoes_validacao', kwargs={'pk': pk}),
    })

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


def _fornecimento_contexto(pk):
    """Material requisitado, saídas (material fornecido) e totais de uma requisição."""
    requisicao = get_object_or_404(Requisicao, id=pk)
    elementos_requisicao = ElementosRequisicao.objects.filter(requisicao=pk).select_related('material')
    saidas = Saidas.objects.filter(requisicao=pk).select_related('material', 'elemento_requisicao')
    saidas_por_elemento = {}
    for saida in saidas:
        saidas_por_elemento.setdefault(saida.elemento_requisicao_id, []).append(saida)
    totais_por_elemento = {}
    for elemento in elementos_requisicao:
        total_fornecido = sum(saida.quantidade_saida for saida in saidas_por_elemento.get(elemento.id, []))
        totais_por_elemento[elemento.id] = {'total_fornecido': total_fornecido, 'total_em_falta': elemento.quantidade - total_fornecido}
        elemento.saidas_lista = saidas_por_elemento.get(elemento.id, [])
        elemento.total_fornecido = total_fornecido
        elemento.total_em_falta = elemento.quantidade - total_fornecido
    return {
        'saidas': saidas,
        'requisicao': requisicao,
        'elementos_requisicao': elementos_requisicao,
        'saidas_por_elemento': saidas_por_elemento,
        'totais_por_elemento': totais_por_elemento,
    }


def _fornecimento_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


def _fornecimento_modal(request, template, context):
    html = render_to_string('gestao/em/seclog/reabastecimento/requisicoes/modals/' + template, context, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_material_requisicao(request, pk=None):
    context = _fornecimento_contexto(pk)
    if _fornecimento_ajax(request):
        return _fornecimento_modal(request, '_fornecimento.html', context)
    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/requisicao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_seclog_reabastecimento, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_material_requisicao_adicionar(request, pk=None, pkk=None):
    context = _fornecimento_contexto(pk)
    elemento_requisicao = get_object_or_404(ElementosRequisicao, id=pkk, requisicao=pk)

    form = SaidasForm(
        request.POST or None,
        request.FILES or None,
        initial={'requisicao': pk, 'elemento_requisicao': pkk},
        elemento_requisicao=elemento_requisicao
    )
    lista_url = reverse("em_seclog_reabastecimento_requisicoes_material_requisicao", kwargs={'pk': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        if _fornecimento_ajax(request):
            return JsonResponse({'success': True, 'seguinte': lista_url})
        messages.success(request, 'Item a fornecer adicionado com sucesso!')
        return HttpResponseRedirect(lista_url)

    context.update({
        'feriados_anuais': FeriadosGlobal.objects.all(),
        'adicionar_saida': 1,
        'form': form,
        'elemento_requisicao': elemento_requisicao,
        'total_fornecido': context['totais_por_elemento'].get(elemento_requisicao.id, {}).get('total_fornecido', 0),
        'vpo_aviso': form['vpo_aviso'].value(),  # Passa o estado do aviso para o contexto
        'lista_url': lista_url,
        'action_url': reverse('em_seclog_reabastecimento_requisicoes_material_requisicao_adicionar', kwargs={'pk': pk, 'pkk': pkk}),
    })
    if _fornecimento_ajax(request):
        return _fornecimento_modal(request, '_fornecimento_adicionar.html', context)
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
    lista_url = reverse('em_seclog_reabastecimento_requisicoes_material_requisicao', kwargs={'pk': pk})
    if _fornecimento_ajax(request):
        if request.method == 'POST':
            saida.delete()
            return JsonResponse({'success': True, 'seguinte': lista_url})
        return _fornecimento_modal(request, '_fornecimento_apagar.html', {
            'saida': saida, 'lista_url': lista_url,
            'action_url': reverse('em_seclog_reabastecimento_requisicoes_material_requisicao_apagar', kwargs={'pk': pk, 'pkk': pkk, 'pkkk': pkkk}),
        })

    saida.delete()

    return HttpResponseRedirect(lista_url)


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
    anos = anos_aplicacao()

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
    ).select_related('material').order_by('material__material_requisicao__tipo', 'material__designacao')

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
    anos = anos_aplicacao()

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
    ).select_related('material').order_by('material__material_requisicao__tipo', 'material__designacao')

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
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos') + '?adicionar=1')
    form = EntidadeRequisitanteForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Adicionar entidade', reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_adicionar'), largos=('nome',))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_entidades_editar(request, pk=None):
    obj = get_object_or_404(EntidadeRequisitante, id=pk)
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos'))
    form = EntidadeRequisitanteForm(request.POST or None, request.FILES or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Editar entidade', reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_editar', kwargs={'pk': pk}), subtitulo=str(obj), largos=('nome',))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_entidades_apagar(request, pk=None):
    entidade = get_object_or_404(EntidadeRequisitante, pk=pk)
    n_req = Requisicao.objects.filter(entidade_requisitante=entidade).count()
    if request.method == 'POST' and not n_req:
        entidade.delete()
        return JsonResponse({'success': True}) if _fornecimento_ajax(request) else HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos'))
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos'))
    if n_req:
        return _seclog_modal_apagar(request, f'Não é possível apagar a entidade {entidade.abreviatura} porque tem {n_req} requisição(ões) associada(s).', '', 'Para deixar de a usar, edite-a e desmarque «Ativa».', bloquear=True, titulo='Apagar entidade')
    n_acessos = AcessosRequisitante.objects.filter(entidade_requisitante=entidade).count()
    return _seclog_modal_apagar(request, f'Tem a certeza que pretende apagar a entidade {entidade.abreviatura} ({entidade.nome})?', reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_apagar', kwargs={'pk': pk}),
                                f'Os {n_acessos} acesso(s) desta entidade também serão apagados.' if n_acessos else '', titulo='Apagar entidade')


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_acessos_adicionar(request):
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos') + '?adicionar=1')
    form = AcessosRequisitanteForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Adicionar acesso', reverse('em_seclog_reabastecimento_requisicoes_administracao_acessos_adicionar'), largos=('pessoa',))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_acessos_editar(request, pk=None):
    obj = get_object_or_404(AcessosRequisitante, id=pk)
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos'))
    form = AcessosRequisitanteForm(request.POST or None, request.FILES or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Editar acesso', reverse('em_seclog_reabastecimento_requisicoes_administracao_acessos_editar', kwargs={'pk': pk}), subtitulo=str(obj), largos=('pessoa',))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_acessos_apagar(request, pk=None):
    acesso = get_object_or_404(AcessosRequisitante, pk=pk)
    if request.method == 'POST':
        acesso.delete()
        return JsonResponse({'success': True}) if _fornecimento_ajax(request) else HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos'))
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos'))
    return _seclog_modal_apagar(request, f'Tem a certeza que pretende retirar o acesso de {acesso.pessoa.posto_nome_apelido_em_uso} à entidade {acesso.entidade_requisitante.abreviatura}?', reverse('em_seclog_reabastecimento_requisicoes_administracao_acessos_apagar', kwargs={'pk': pk}), titulo='Apagar acesso')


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
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao') + '?adicionar=1')
    form = SecLogMaterialRequisicaoForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Adicionar material (requisição)', reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_adicionar'), largos=('designacao',))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_editar(request, pk=None):
    obj = get_object_or_404(MaterialRequisicao, id=pk)
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao'))
    form = SecLogMaterialRequisicaoForm(request.POST or None, request.FILES or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Editar material (requisição)', reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_editar', kwargs={'pk': pk}), subtitulo=str(obj), largos=('designacao',))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_apagar(request, pk=None):
    material = get_object_or_404(MaterialRequisicao, id=pk)
    motivo = ''
    if material.elementosrequisicao_set.exists():
        motivo = 'tem requisições associadas'
    elif Material.objects.filter(material_requisicao=material).exists():
        motivo = 'tem material em depósito associado'
    if request.method == 'POST' and not motivo:
        material.delete()
        return JsonResponse({'success': True}) if _fornecimento_ajax(request) else HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao'))
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao'))
    if motivo:
        return _seclog_modal_apagar(request, f'Não é possível apagar o material {material.tipo} / {material.designacao} porque {motivo}.', '', 'Pode torná-lo inativo na edição, deixando de aparecer na lista de material para requisição.', bloquear=True, titulo='Apagar material')
    return _seclog_modal_apagar(request, f'Tem a certeza que pretende apagar o material {material.tipo} / {material.designacao}?', reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_apagar', kwargs={'pk': pk}), titulo='Apagar material')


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
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_deposito') + '?adicionar=1')
    form = SecLogMaterialForm(request.POST or None, request.FILES or None)
    for campo in ('data_adicao', 'data_fim_uso'):
        form.fields[campo].widget.attrs['class'] = 'form-control js-data'
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Adicionar material (depósito)', reverse('em_seclog_reabastecimento_requisicoes_administracao_material_deposito_adicionar'), largos=('designacao', 'material_requisicao'))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_deposito_editar(request, pk=None):
    obj = get_object_or_404(Material, id=pk)
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_deposito'))
    form = SecLogMaterialForm(request.POST or None, request.FILES or None, instance=obj)
    for campo in ('data_adicao', 'data_fim_uso'):
        form.fields[campo].widget.attrs['class'] = 'form-control js-data'
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Editar material (depósito)', reverse('em_seclog_reabastecimento_requisicoes_administracao_material_deposito_editar', kwargs={'pk': pk}), subtitulo=str(obj), largos=('designacao', 'material_requisicao'))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_deposito_apagar(request, pk=None):
    material = get_object_or_404(Material, id=pk)
    motivo = ''
    if Saidas.objects.filter(material=material).exists():
        motivo = 'tem requisições (saídas) associadas'
    elif Entradas.objects.filter(material=material).exists():
        motivo = 'tem entradas associadas'
    if request.method == 'POST' and not motivo:
        material.delete()
        return JsonResponse({'success': True}) if _fornecimento_ajax(request) else HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_deposito'))
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_deposito'))
    if motivo:
        return _seclog_modal_apagar(request, f'Não é possível apagar o material {material.designacao} porque {motivo}.', '', 'Para o retirar de uso, edite-o e coloque a data de fim de uso.', bloquear=True, titulo='Apagar material')
    return _seclog_modal_apagar(request, f'Tem a certeza que pretende apagar o material {material.designacao}?', reverse('em_seclog_reabastecimento_requisicoes_administracao_material_deposito_apagar', kwargs={'pk': pk}), titulo='Apagar material')


# TIPOS DE MATERIAL (Administração)

@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_tipos_material(request):
    tipos = list(TipoMaterialRequisicao.objects.all())
    for tipo in tipos:
        tipo.n_materiais = MaterialRequisicao.objects.filter(tipo=tipo.nome).count()
        tipo.n_deposito = Material.objects.filter(material_requisicao__tipo=tipo.nome).count()
    return render(request, 'gestao/em/seclog/reabastecimento/requisicoes/administracao/tipos_material.html', {'tipos': tipos})


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_tipos_material_adicionar(request):
    lista = reverse('em_seclog_reabastecimento_requisicoes_administracao_tipos_material')
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(lista + '?adicionar=1')
    proxima = (TipoMaterialRequisicao.objects.aggregate(m=Max('ordem'))['m'] or 0) + 1
    form = TipoMaterialRequisicaoForm(request.POST or None, initial={'ordem': proxima})
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Adicionar tipo de material', reverse('em_seclog_reabastecimento_requisicoes_administracao_tipos_material_adicionar'))


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_tipos_material_editar(request, pk=None):
    tipo = get_object_or_404(TipoMaterialRequisicao, id=pk)
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_tipos_material'))
    nome_antigo = tipo.nome
    form = TipoMaterialRequisicaoForm(request.POST or None, instance=tipo)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            novo = form.save()
            if novo.nome != nome_antigo:
                # o material guarda o nome do tipo: acompanha a mudança de nome
                MaterialRequisicao.objects.filter(tipo=nome_antigo).update(tipo=novo.nome)
        return JsonResponse({'success': True})
    n = MaterialRequisicao.objects.filter(tipo=nome_antigo).count()
    return _seclog_modal_form(request, form, 'Editar tipo de material', reverse('em_seclog_reabastecimento_requisicoes_administracao_tipos_material_editar', kwargs={'pk': pk}),
                              subtitulo=f'{n} material(is) com este tipo; ao mudar o nome, o material acompanha.' if n else '')


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_tipos_material_apagar(request, pk=None):
    tipo = get_object_or_404(TipoMaterialRequisicao, id=pk)
    n = MaterialRequisicao.objects.filter(tipo=tipo.nome).count()
    if request.method == 'POST' and not n:
        tipo.delete()
        return JsonResponse({'success': True}) if _fornecimento_ajax(request) else HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_tipos_material'))
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_tipos_material'))
    if n:
        return _seclog_modal_apagar(request, f'Não é possível apagar o tipo «{tipo.nome}» porque tem {n} material(is) associado(s).', '',
                                    'Altere primeiro o tipo desse material em Material (Requisição).', bloquear=True, titulo='Apagar tipo de material')
    return _seclog_modal_apagar(request, f'Tem a certeza que pretende apagar o tipo «{tipo.nome}»?', reverse('em_seclog_reabastecimento_requisicoes_administracao_tipos_material_apagar', kwargs={'pk': pk}), titulo='Apagar tipo de material')


@login_required(login_url="/login/")
@user_passes_test(admin_requisicoes_administracao, login_url='/acesso_negado/')
def em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_tipos(request):
    """Edição em massa do Tipo do material (requisição) selecionado na lista."""
    if not _fornecimento_ajax(request):
        return HttpResponseRedirect(reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao'))
    fonte = request.POST if request.method == 'POST' else request.GET
    ids = [i for i in fonte.getlist('ids') + fonte.get('lista', '').split(',') if str(i).strip().isdigit()]
    materiais = list(MaterialRequisicao.objects.filter(pk__in=ids).order_by('tipo', 'designacao'))
    tipos = TipoMaterialRequisicao.nomes()
    erro = ''
    tipo = (fonte.get('tipo') or '').strip()
    if request.method == 'POST':
        if not materiais:
            erro = 'Não há material selecionado.'
        elif tipo not in tipos:
            erro = 'Escolha um tipo da lista.'
        elif fonte.get('confirmado') != '1':
            # passo de confirmação: diz quantos materiais vão mudar de tipo
            a_mudar = [m for m in materiais if m.tipo != tipo]
            html = render_to_string('gestao/em/seclog/reabastecimento/requisicoes/administracao/modals/_tipos_massa_confirmar.html', {
                'materiais': materiais, 'a_mudar': a_mudar, 'tipo': tipo, 'action_url': reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_tipos'),
            }, request=request)
            return JsonResponse({'success': False, 'html': html})
        else:
            # cada alteração fica no histórico (auditlog), ao contrário de um update() em massa
            for m in materiais:
                if m.tipo != tipo:
                    m.tipo = tipo
                    m.save(update_fields=['tipo'])
            return JsonResponse({'success': True})
    html = render_to_string('gestao/em/seclog/reabastecimento/requisicoes/administracao/modals/_tipos_massa.html', {
        'materiais': materiais, 'tipos': tipos, 'tipo_escolhido': tipo, 'erro': erro,
        'action_url': reverse('em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_tipos'),
    }, request=request)
    return JsonResponse({'success': False, 'html': html}, status=400 if request.method == 'POST' else 200)
