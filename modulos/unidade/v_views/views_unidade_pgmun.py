from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Prefetch
from modulos.pessoas.vinculadas.models import *
from modulos.unidade.forms import *
from modulos.unidade.models import *
from datetime import date, timedelta
from django.db import transaction
from django.utils import timezone


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_dashboard(request):
    hoje = timezone.localdate()
    data_30_dias = hoje + timedelta(days=30)
    data_ultimos_30_dias = hoje - timedelta(days=30)
    ano_atual = hoje.year

    # =========================================================
    # Planeamentos visíveis ao utilizador
    # - Admin vê tudo
    # - Utilizador normal vê apenas os planos cuja atribuição
    #   está associada a ele em PGMUnAtribuicoesPessoas
    # =========================================================
    planeamentos_visiveis = (
        PlanoGeralManutencaoUnidadePlaneamento.objects
        .select_related(
            'plano',
            'plano__equipamento',
            'plano__periodicidade',
            'plano__atribuicao',
            'plano__nivel_comprometimento',
            'plano__criticidade',
        )
        .prefetch_related(
            'execucao_planeamento',
            'execucao_planeamento__execucao_atualizacoes',
        )
        .order_by(
            'data_inicio',
            'plano__designacao',
            'ordem_repeticao',
        )
    )

    if not _pgmun_user_is_admin_planeamento(request.user):
        planeamentos_visiveis = (
            planeamentos_visiveis
            .filter(
                plano__atribuicao__pgmun_pessoas_atribuicao__pessoas__user=request.user
            )
            .distinct()
        )

    execucoes_visiveis = (
        PlanoGeralManutencaoUnidadeExecucao.objects
        .filter(
            planeamento__in=planeamentos_visiveis
        )
        .select_related(
            'planeamento',
            'planeamento__plano',
            'planeamento__plano__equipamento',
            'planeamento__plano__periodicidade',
            'planeamento__plano__atribuicao',
            'planeamento__plano__criticidade',
            'planeamento__plano__nivel_comprometimento',
        )
        .prefetch_related(
            'execucao_atualizacoes'
        )
        .distinct()
    )

    # =========================================================
    # Próximos 30 dias
    # =========================================================
    proximos_30_qs = (
        planeamentos_visiveis
        .filter(
            Q(data_inicio__range=(hoje, data_30_dias)) |
            Q(data_fim__range=(hoje, data_30_dias)) |
            Q(data_inicio__lte=hoje, data_fim__gte=hoje)
        )
        .distinct()
    )

    proximos_30 = list(
        proximos_30_qs
        .filter(cancelado=False)
        .order_by(
            'data_inicio',
            '-plano__criticidade__pontuacao_gut',
            'plano__designacao',
        )
    )

    canceladas_30 = proximos_30_qs.filter(cancelado=True).count()

    # =========================================================
    # Função auxiliar para determinar o estado visual
    # =========================================================
    def _dashboard_estado_planeamento(planeamento):
        execucoes = list(planeamento.execucao_planeamento.all())

        if planeamento.cancelado:
            return {
                'key': 'cancelado',
                'texto': 'Cancelado',
                'classe': 'pgmun-status-cancelado',
                'icone': 'fa-ban',
            }

        for execucao in execucoes:
            if execucao.executado:
                return {
                    'key': 'executado',
                    'texto': 'Executado',
                    'classe': 'pgmun-status-executado',
                    'icone': 'fa-check-circle',
                }

        for execucao in execucoes:
            if execucao.iniciado and not execucao.executado:
                return {
                    'key': 'em_execucao',
                    'texto': 'Em execução',
                    'classe': 'pgmun-status-execucao',
                    'icone': 'fa-play-circle',
                }

        return {
            'key': 'planeado',
            'texto': 'Planeado',
            'classe': 'pgmun-status-planeado',
            'icone': 'fa-calendar',
        }

    # =========================================================
    # Listas enriquecidas para o template
    # =========================================================
    proximas_manutencoes = []

    for planeamento in proximos_30[:12]:
        estado = _dashboard_estado_planeamento(planeamento)

        proximas_manutencoes.append({
            'planeamento': planeamento,
            'estado': estado,
            'dias_para_inicio': (planeamento.data_inicio - hoje).days if planeamento.data_inicio else None,
        })

    # Planeadas nos próximos 30 dias
    planeadas_30 = 0
    em_execucao_30 = 0
    executadas_30 = 0

    for planeamento in proximos_30:
        estado = _dashboard_estado_planeamento(planeamento)

        if estado['key'] == 'planeado':
            planeadas_30 += 1

        if estado['key'] == 'em_execucao':
            em_execucao_30 += 1

        if estado['key'] == 'executado':
            executadas_30 += 1

    # =========================================================
    # Execuções em curso
    # =========================================================
    execucoes_em_curso = list(
        execucoes_visiveis
        .filter(
            iniciado=True,
            executado=False,
        )
        .order_by(
            'data_inicio',
            'planeamento__plano__designacao',
        )[:8]
    )

    # =========================================================
    # Últimas executadas
    # =========================================================
    ultimas_executadas = list(
        execucoes_visiveis
        .filter(
            executado=True
        )
        .order_by(
            '-data_fim',
            '-update_stamp',
        )[:8]
    )

    executadas_ultimos_30 = (
        execucoes_visiveis
        .filter(
            executado=True,
            data_fim__gte=data_ultimos_30_dias,
            data_fim__lte=hoje,
        )
        .count()
    )

    # =========================================================
    # Atrasadas
    # Regra:
    # - não canceladas;
    # - ainda não executadas;
    # - data_fim passada OU, se não tiver fim, data_inicio passada.
    # =========================================================
    atrasadas_qs = (
        planeamentos_visiveis
        .filter(cancelado=False)
        .exclude(execucao_planeamento__executado=True)
        .filter(
            Q(data_fim__lt=hoje) |
            Q(data_fim__isnull=True, data_inicio__lt=hoje)
        )
        .distinct()
        .order_by(
            'data_fim',
            'data_inicio',
            '-plano__criticidade__pontuacao_gut',
        )
    )

    atrasadas = list(atrasadas_qs[:8])
    total_atrasadas = atrasadas_qs.count()

    # =========================================================
    # Mais críticas nos próximos 30 dias
    # =========================================================
    criticas_30 = list(
        proximos_30_qs
        .filter(cancelado=False)
        .order_by(
            '-plano__criticidade__pontuacao_gut',
            'data_inicio',
            'plano__designacao',
        )[:8]
    )

    # =========================================================
    # Resumo por atribuição
    # =========================================================
    resumo_atribuicoes_dict = {}

    for planeamento in proximos_30:
        atribuicao_nome = planeamento.atribuicao_nome or 'Sem atribuição'
        estado = _dashboard_estado_planeamento(planeamento)

        if atribuicao_nome not in resumo_atribuicoes_dict:
            resumo_atribuicoes_dict[atribuicao_nome] = {
                'nome': atribuicao_nome,
                'total': 0,
                'planeadas': 0,
                'em_execucao': 0,
                'executadas': 0,
                'canceladas': 0,
                'criticidade_total': 0,
            }

        resumo_atribuicoes_dict[atribuicao_nome]['total'] += 1

        if estado['key'] == 'planeado':
            resumo_atribuicoes_dict[atribuicao_nome]['planeadas'] += 1

        if estado['key'] == 'em_execucao':
            resumo_atribuicoes_dict[atribuicao_nome]['em_execucao'] += 1

        if estado['key'] == 'executado':
            resumo_atribuicoes_dict[atribuicao_nome]['executadas'] += 1

        if estado['key'] == 'cancelado':
            resumo_atribuicoes_dict[atribuicao_nome]['canceladas'] += 1

        if planeamento.plano and planeamento.plano.criticidade:
            resumo_atribuicoes_dict[atribuicao_nome]['criticidade_total'] += planeamento.plano.criticidade.pontuacao_gut or 0

    resumo_atribuicoes = sorted(
        resumo_atribuicoes_dict.values(),
        key=lambda item: (-item['total'], item['nome'])
    )

    # =========================================================
    # Indicadores globais
    # =========================================================
    total_visivel = planeamentos_visiveis.count()
    total_30 = len(proximos_30)
    total_em_curso = len(execucoes_em_curso)
    total_ultimas_executadas = len(ultimas_executadas)

    total_operacional = (
        planeadas_30 +
        total_em_curso +
        executadas_ultimos_30 +
        total_atrasadas +
        canceladas_30
    )

    if total_operacional <= 0:
        total_operacional = 1

    dashboard = {
        'hoje': hoje,
        'data_30_dias': data_30_dias,
        'data_ultimos_30_dias': data_ultimos_30_dias,

        'total_visivel': total_visivel,
        'total_30': total_30,
        'planeadas_30': planeadas_30,
        'em_execucao_30': em_execucao_30,
        'total_em_curso': total_em_curso,
        'executadas_30': executadas_30,
        'executadas_ultimos_30': executadas_ultimos_30,
        'total_atrasadas': total_atrasadas,
        'canceladas_30': canceladas_30,
        'total_ultimas_executadas': total_ultimas_executadas,

        'percent_planeadas': round((planeadas_30 / total_operacional) * 100, 1),
        'percent_em_curso': round((total_em_curso / total_operacional) * 100, 1),
        'percent_executadas': round((executadas_ultimos_30 / total_operacional) * 100, 1),
        'percent_atrasadas': round((total_atrasadas / total_operacional) * 100, 1),
        'percent_canceladas': round((canceladas_30 / total_operacional) * 100, 1),
    }

    context = {
        'ano_atual': ano_atual,
        'dashboard': dashboard,
        'proximas_manutencoes': proximas_manutencoes,
        'execucoes_em_curso': execucoes_em_curso,
        'ultimas_executadas': ultimas_executadas,
        'atrasadas': atrasadas,
        'criticas_30': criticas_30,
        'resumo_atribuicoes': resumo_atribuicoes,
        'is_admin_pgmun': _pgmun_user_is_admin_planeamento(request.user),
        'pode_gerir_planeamento': _pgmun_user_pode_gerir_planeamento(request.user),
    }

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/index.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_administracao(request):
    context = {
        'equipamentos': PGMUnEquipamentos.objects.all(),
        'periodicidades': PGMUnPeriodicidades.objects.all(),
        'atribuicoes': PGMUnAtribuicoes.objects.all(),
        'niveis_comprometimento': PGMUnNiveisComprometimento.objects.all(),
    }

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/administracao/administracao.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_administracao_utilizadores(request):
    context = {}

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/administracao/utilizadores.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_administracao(request):
    context = {
        'equipamentos': PGMUnEquipamentos.objects.all(),
        'periodicidades': PGMUnPeriodicidades.objects.all(),
        'atribuicoes': PGMUnAtribuicoes.objects.all(),
        'estados': PGMUnEstados.objects.all(),
        'niveis_comprometimento': PGMUnNiveisComprometimento.objects.all(),
    }

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/administracao/administracao.html',
        context
    )


# =========================================================
# ADMINISTRAÇÃO - TABELA DE PLANOS
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_administracao_tabela(request):
    pesquisa = request.GET.get('pesquisa', '').strip()
    mostrar_todos = request.GET.get('mostrar_todos') == '1'

    planos = (
        PlanoGeralManutencaoUnidade.objects
        .select_related(
            'equipamento',
            'periodicidade',
            'criticidade',
            'nivel_comprometimento',
            'atribuicao',
        )
        .all()
    )

    if not mostrar_todos:
        planos = planos.filter(inativo=False)

    if pesquisa:
        pesquisa_lower = pesquisa.lower()

        filtro_base = (
                Q(equipamento__nome__icontains=pesquisa) |
                Q(designacao__icontains=pesquisa) |
                Q(periodicidade__nome__icontains=pesquisa) |
                Q(periodicidade__repeticoes_por_ano__icontains=pesquisa) |
                Q(nivel_comprometimento__nome__icontains=pesquisa) |
                Q(atribuicao__nome__icontains=pesquisa) |
                Q(criticidade__gravidade__icontains=pesquisa) |
                Q(criticidade__urgencia__icontains=pesquisa) |
                Q(criticidade__tendencia__icontains=pesquisa) |
                Q(criticidade__pontuacao_gut__icontains=pesquisa) |
                Q(data_inativo__icontains=pesquisa)
        )

        if pesquisa_lower in ['ativo', 'activos', 'ativos']:
            filtro_base = filtro_base | Q(inativo=False)

        if pesquisa_lower in ['inativo', 'inactivos', 'inativos']:
            filtro_base = filtro_base | Q(inativo=True)

        planos = planos.filter(filtro_base)

    html = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/partials/_tabela_planos.html',
        {
            'planos': planos,
            'mostrar_todos': mostrar_todos,
        },
        request=request
    )

    return JsonResponse({'html': html})


# =========================================================
# ADMINISTRAÇÃO - CRIAR / EDITAR PLANO
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_plano_modal(request, pk=None):
    if pk:
        plano = get_object_or_404(PlanoGeralManutencaoUnidade, pk=pk)
        titulo = 'Editar Plano de Manutenção'
    else:
        plano = None
        titulo = 'Adicionar Plano de Manutenção'

    form = PlanoGeralManutencaoUnidadeForm(instance=plano)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_plano_form.html',
        {
            'form': form,
            'plano': plano,
            'titulo': titulo,
            'niveis_comprometimento': PGMUnNiveisComprometimento.objects.all(),
            'periodicidades': PGMUnPeriodicidades.objects.all(),
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_plano_guardar(request, pk=None):
    if pk:
        plano = get_object_or_404(PlanoGeralManutencaoUnidade, pk=pk)
    else:
        plano = None

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    form = PlanoGeralManutencaoUnidadeForm(
        request.POST,
        request.FILES,
        instance=plano
    )

    if form.is_valid():
        form.save()
        return JsonResponse({'ok': True})

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_plano_form.html',
        {
            'form': form,
            'plano': plano,
            'titulo': 'Editar Plano de Manutenção' if plano else 'Adicionar Plano de Manutenção',
            'niveis_comprometimento': PGMUnNiveisComprometimento.objects.all(),
            'periodicidades': PGMUnPeriodicidades.objects.all(),
        },
        request=request
    )

    return JsonResponse({
        'ok': False,
        'html_form': html_form
    })


# =========================================================
# ADMINISTRAÇÃO - APAGAR PLANO
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_plano_apagar_modal(request, pk):
    plano = get_object_or_404(PlanoGeralManutencaoUnidade, pk=pk)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_plano_apagar.html',
        {
            'plano': plano,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_plano_apagar(request, pk):
    plano = get_object_or_404(PlanoGeralManutencaoUnidade, pk=pk)

    if request.method == 'POST':
        plano.delete()
        return JsonResponse({'ok': True})

    return JsonResponse({'ok': False})


# =========================================================
# ADMINISTRAÇÃO - POPUP DE IMAGEM
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_plano_imagem_modal(request, pk):
    plano = get_object_or_404(PlanoGeralManutencaoUnidade, pk=pk)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_imagem.html',
        {
            'plano': plano,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


# =========================================================
# ADMINISTRAÇÃO - COMPONENTES
# =========================================================

def _pgmun_componentes_config():
    return {
        'equipamento': {
            'model': PGMUnEquipamentos,
            'form': PGMUnEquipamentoForm,
            'titulo_singular': 'Equipamento',
            'titulo_plural': 'Equipamentos',
        },
        'periodicidade': {
            'model': PGMUnPeriodicidades,
            'form': PGMUnPeriodicidadeForm,
            'titulo_singular': 'Periodicidade',
            'titulo_plural': 'Periodicidades',
        },
        'atribuicao': {
            'model': PGMUnAtribuicoes,
            'form': PGMUnAtribuicaoForm,
            'titulo_singular': 'Atribuição',
            'titulo_plural': 'Atribuições',
        },
        'estado': {
            'model': PGMUnEstados,
            'form': PGMUnEstadoForm,
            'titulo_singular': 'Estado',
            'titulo_plural': 'Estados',
        },
        'nivel_comprometimento': {
            'model': PGMUnNiveisComprometimento,
            'form': PGMUnNivelComprometimentoForm,
            'titulo_singular': 'Nível de comprometimento',
            'titulo_plural': 'Níveis de comprometimento',
        },
    }


def _pgmun_get_componente_config(tipo):
    config = _pgmun_componentes_config().get(tipo)

    if not config:
        raise ValueError('Tipo de componente inválido.')

    return config


def _pgmun_componente_em_uso(tipo, obj):
    if tipo == 'equipamento':
        return PlanoGeralManutencaoUnidade.objects.filter(equipamento=obj).exists()

    if tipo == 'periodicidade':
        return PlanoGeralManutencaoUnidade.objects.filter(periodicidade=obj).exists()

    if tipo == 'atribuicao':
        return PlanoGeralManutencaoUnidade.objects.filter(atribuicao=obj).exists()

    if tipo == 'nivel_comprometimento':
        return PlanoGeralManutencaoUnidade.objects.filter(nivel_comprometimento=obj).exists()

    if tipo == 'estado':
        return False

    return False


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_componentes_tabela(request):
    context = {
        'equipamentos': PGMUnEquipamentos.objects.all(),
        'periodicidades': PGMUnPeriodicidades.objects.all(),
        'atribuicoes': PGMUnAtribuicoes.objects.all(),
        'estados': PGMUnEstados.objects.all(),
        'niveis_comprometimento': PGMUnNiveisComprometimento.objects.all(),
    }

    html = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/partials/_componentes.html',
        context,
        request=request
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_componente_modal(request, tipo, pk=None):
    config = _pgmun_get_componente_config(tipo)
    model = config['model']
    form_class = config['form']

    if pk:
        obj = get_object_or_404(model, pk=pk)
        titulo = f"Editar {config['titulo_singular']}"
    else:
        obj = None
        titulo = f"Adicionar {config['titulo_singular']}"

    form = form_class(instance=obj)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_componente_form.html',
        {
            'form': form,
            'obj': obj,
            'tipo': tipo,
            'titulo': titulo,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_componente_guardar(request, tipo, pk=None):
    config = _pgmun_get_componente_config(tipo)
    model = config['model']
    form_class = config['form']

    if pk:
        obj = get_object_or_404(model, pk=pk)
    else:
        obj = None

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    form = form_class(request.POST, instance=obj)

    if form.is_valid():
        form.save()
        return JsonResponse({'ok': True})

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_componente_form.html',
        {
            'form': form,
            'obj': obj,
            'tipo': tipo,
            'titulo': f"Editar {config['titulo_singular']}" if obj else f"Adicionar {config['titulo_singular']}",
        },
        request=request
    )

    return JsonResponse({
        'ok': False,
        'html_form': html_form,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_componente_apagar_modal(request, tipo, pk):
    config = _pgmun_get_componente_config(tipo)
    model = config['model']

    obj = get_object_or_404(model, pk=pk)
    em_uso = _pgmun_componente_em_uso(tipo, obj)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_componente_apagar.html',
        {
            'obj': obj,
            'tipo': tipo,
            'titulo': f"Apagar {config['titulo_singular']}",
            'em_uso': em_uso,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_componente_apagar(request, tipo, pk):
    config = _pgmun_get_componente_config(tipo)
    model = config['model']

    obj = get_object_or_404(model, pk=pk)

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    if _pgmun_componente_em_uso(tipo, obj):
        return JsonResponse({
            'ok': False,
            'erro': 'Este registo está em uso num plano de manutenção e não pode ser apagado.'
        })

    try:
        obj.delete()
    except ProtectedError:
        return JsonResponse({
            'ok': False,
            'erro': 'Este registo está protegido porque está associado a outro registo.'
        })

    return JsonResponse({'ok': True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_plano_duplicar_modal(request, pk):
    plano_origem = get_object_or_404(PlanoGeralManutencaoUnidade, pk=pk)

    plano_duplicado = PlanoGeralManutencaoUnidade(
        equipamento=plano_origem.equipamento,
        designacao=plano_origem.designacao,
        imagem=plano_origem.imagem,
        periodicidade=plano_origem.periodicidade,
        criticidade=plano_origem.criticidade,
        nivel_comprometimento=plano_origem.nivel_comprometimento,
        atribuicao=plano_origem.atribuicao,
        inativo=plano_origem.inativo,
        data_inativo=plano_origem.data_inativo,
    )

    form = PlanoGeralManutencaoUnidadeForm(instance=plano_duplicado)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_plano_form.html',
        {
            'form': form,
            'plano': plano_duplicado,
            'plano_origem': plano_origem,
            'titulo': 'Duplicar Plano de Manutenção',
            'modo_duplicar': True,
            'niveis_comprometimento': PGMUnNiveisComprometimento.objects.all(),
            'periodicidades': PGMUnPeriodicidades.objects.all(),
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_plano_duplicar(request, pk):
    plano_origem = get_object_or_404(PlanoGeralManutencaoUnidade, pk=pk)

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    form = PlanoGeralManutencaoUnidadeForm(
        request.POST,
        request.FILES
    )

    if form.is_valid():
        novo_plano = form.save(commit=False)

        remover_imagem = form.cleaned_data.get('remover_imagem')

        if not remover_imagem and not request.FILES.get('imagem') and plano_origem.imagem:
            novo_plano.imagem = plano_origem.imagem

        if remover_imagem:
            novo_plano.imagem = None

        novo_plano.save()

        return JsonResponse({'ok': True})

    plano_duplicado = PlanoGeralManutencaoUnidade(
        equipamento=plano_origem.equipamento,
        designacao=plano_origem.designacao,
        imagem=plano_origem.imagem,
        periodicidade=plano_origem.periodicidade,
        criticidade=plano_origem.criticidade,
        nivel_comprometimento=plano_origem.nivel_comprometimento,
        atribuicao=plano_origem.atribuicao,
        inativo=plano_origem.inativo,
        data_inativo=plano_origem.data_inativo,
    )

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/modals/_modal_plano_form.html',
        {
            'form': form,
            'plano': plano_duplicado,
            'plano_origem': plano_origem,
            'titulo': 'Duplicar Plano de Manutenção',
            'modo_duplicar': True,
            'niveis_comprometimento': PGMUnNiveisComprometimento.objects.all(),
            'periodicidades': PGMUnPeriodicidades.objects.all(),
        },
        request=request
    )

    return JsonResponse({
        'ok': False,
        'html_form': html_form
    })


# =========================================================
# ADMINISTRAÇÃO - UTILIZADORES POR ATRIBUIÇÃO
# =========================================================

def _pgmun_pessoas_ativas_queryset():
    """
    Pessoas disponíveis para associar às atribuições do PGMUn.

    Apenas:
    - situação atual Ativo;
    - não em formação;
    - com subunidade;
    - não conta administrativa.
    """
    return (
        PessoaVinculada.objects
        .filter(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            conta_administrativa=False,
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        )
        .distinct()
        .order_by(
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
        )
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_utilizadores_tabela(request):
    """
    Tabela com todas as atribuições PGMUn.

    Cada linha representa uma atribuição.
    Na coluna Utilizadores aparece:
    - botão Adicionar/Gerir;
    - pessoas já atribuídas;
    - botão para remover cada pessoa.
    """
    atribuicoes = PGMUnAtribuicoes.objects.all().order_by("nome")

    linhas = []

    for atribuicao in atribuicoes:
        grupo = (
            PGMUnAtribuicoesPessoas.objects
            .filter(atribuicao=atribuicao)
            .first()
        )

        pessoas = []

        if grupo:
            pessoas = list(
                grupo.pessoas
                .filter(
                    user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                    user__pessoa_vinculada_identificacao__em_formacao=False,
                    user__pessoa_vinculada_colocacao__subunidade__isnull=False,
                    conta_administrativa=False,
                )
                .select_related(
                    "user",
                    "user__pessoa_vinculada_identificacao",
                    "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                    "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                    "user__pessoa_vinculada_colocacao",
                    "user__pessoa_vinculada_colocacao__subunidade",
                    "user__pessoa_vinculada_carreira_qualificacao",
                    "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
                )
                .distinct()
                .order_by(
                    "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
                )
            )

        linhas.append({
            "atribuicao": atribuicao,
            "grupo": grupo,
            "pessoas": pessoas,
            "total": len(pessoas),
        })

    html = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/utilizadores/partials/_tabela_utilizadores.html',
        {
            'linhas': linhas,
        },
        request=request
    )

    return JsonResponse({'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_utilizadores_atribuicao_modal(request, atribuicao_id):
    atribuicao = get_object_or_404(PGMUnAtribuicoes, pk=atribuicao_id)

    obj, created = PGMUnAtribuicoesPessoas.objects.get_or_create(
        atribuicao=atribuicao
    )

    form = PGMUnAtribuicaoPessoasForm(instance=obj)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/utilizadores/modals/_modal_atribuicao_pessoas_form.html',
        {
            'form': form,
            'obj': obj,
            'atribuicao': atribuicao,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_utilizadores_atribuicao_guardar(request, atribuicao_id):
    atribuicao = get_object_or_404(PGMUnAtribuicoes, pk=atribuicao_id)

    obj, created = PGMUnAtribuicoesPessoas.objects.get_or_create(
        atribuicao=atribuicao
    )

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    form = PGMUnAtribuicaoPessoasForm(
        request.POST,
        instance=obj
    )

    if form.is_valid():
        form.save()
        return JsonResponse({'ok': True})

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/utilizadores/modals/_modal_atribuicao_pessoas_form.html',
        {
            'form': form,
            'obj': obj,
            'atribuicao': atribuicao,
        },
        request=request
    )

    return JsonResponse({
        'ok': False,
        'html_form': html_form
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_utilizadores_remover_pessoa_modal(request, atribuicao_id, pessoa_id):
    atribuicao = get_object_or_404(PGMUnAtribuicoes, pk=atribuicao_id)

    pessoa = get_object_or_404(
        PessoaVinculada,
        pk=pessoa_id
    )

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/utilizadores/modals/_modal_remover_pessoa.html',
        {
            'atribuicao': atribuicao,
            'pessoa': pessoa,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_utilizadores_remover_pessoa(request, atribuicao_id, pessoa_id):
    atribuicao = get_object_or_404(PGMUnAtribuicoes, pk=atribuicao_id)

    pessoa = get_object_or_404(
        PessoaVinculada,
        pk=pessoa_id
    )

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    obj = PGMUnAtribuicoesPessoas.objects.filter(
        atribuicao=atribuicao
    ).first()

    if obj:
        obj.pessoas.remove(pessoa)

    return JsonResponse({'ok': True})


# =========================================================
# PLANEAMENTO
# =========================================================

def _pgmun_anos_planeamento():
    ano_atual = timezone.now().year
    ano_final = ano_atual + 10

    if ano_final < 2036:
        ano_final = 2036

    return list(range(2026, ano_final + 1))


def _pgmun_user_is_admin_planeamento(user):
    if not user or not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    return user.groups.filter(
        name__in=[
            'UNIDADE - Plano Geral Manutenção - Administração',
            'ADMIN Administradores',
        ]
    ).exists()


def _pgmun_user_atribuicoes_ids(user):
    """
    Devolve os IDs das atribuições PGMUn às quais o utilizador está associado.
    """
    if not user or not user.is_authenticated:
        return []

    return list(
        PGMUnAtribuicoes.objects
        .filter(
            pgmun_pessoas_atribuicao__pessoas__user=user
        )
        .values_list('id', flat=True)
        .distinct()
    )


def _pgmun_user_pode_gerir_planeamento(user):
    """
    Pode gerir planeamento se:
    - for admin PGMUn;
    - ou estiver atribuído a pelo menos uma Atribuição PGMUn.
    """
    if _pgmun_user_is_admin_planeamento(user):
        return True

    return len(_pgmun_user_atribuicoes_ids(user)) > 0


def _pgmun_user_pode_gerir_planeamento_item(user, planeamento):
    """
    Verifica se o user pode editar/apagar uma linha concreta do planeamento.
    """
    if not user or not user.is_authenticated:
        return False

    if _pgmun_user_is_admin_planeamento(user):
        return True

    if not planeamento or not planeamento.plano or not planeamento.plano.atribuicao_id:
        return False

    atribuicoes_ids = _pgmun_user_atribuicoes_ids(user)

    return planeamento.plano.atribuicao_id in atribuicoes_ids


def _pgmun_user_planos_queryset(user):
    """
    Planos ativos que o utilizador pode usar no planeamento.
    Admin vê todos.
    Utilizador normal vê só os planos das suas atribuições.
    """
    planos = (
        PlanoGeralManutencaoUnidade.objects
        .filter(inativo=False)
        .select_related(
            'equipamento',
            'periodicidade',
            'atribuicao',
        )
        .order_by(
            'designacao',
            'atribuicao__nome',
            'periodicidade__nome',
        )
    )

    if _pgmun_user_is_admin_planeamento(user):
        return planos

    return (
        planos
        .filter(
            atribuicao__pgmun_pessoas_atribuicao__pessoas__user=user
        )
        .distinct()
    )


def _pgmun_datas_planeamento_por_periodicidade(ano, repeticoes_por_ano):
    """
    Gera as datas de início conforme a periodicidade.

    Exemplos:
    - 1 vez/ano: 01/01
    - 2 vezes/ano: 01/01 e 01/07
    - 4 vezes/ano: 01/01, 01/04, 01/07, 01/10
    - 12 vezes/ano: primeiro dia de cada mês
    - >=52 vezes/ano: todas as segundas-feiras do ano
    """
    repeticoes = repeticoes_por_ano or 1

    if repeticoes <= 0:
        repeticoes = 1

    datas = []

    if repeticoes >= 52:
        dia = date(ano, 1, 1)

        while dia.weekday() != 0:
            dia = dia + timedelta(days=1)

        while dia.year == ano:
            datas.append(dia)
            dia = dia + timedelta(days=7)

        return datas

    for idx in range(repeticoes):
        mes = 1 + int((idx * 12) / repeticoes)

        if mes < 1:
            mes = 1

        if mes > 12:
            mes = 12

        datas.append(date(ano, mes, 1))

    return datas


def _pgmun_planeamento_queryset_visivel(request, ano):
    qs = (
        PlanoGeralManutencaoUnidadePlaneamento.objects
        .filter(ano=ano)
        .select_related(
            'plano',
            'plano__equipamento',
            'plano__periodicidade',
            'plano__atribuicao',
            'plano__nivel_comprometimento',
            'plano__criticidade',
        )
        .prefetch_related(
            'execucao_planeamento',
        )
        .order_by(
            'plano__designacao',
            'plano__atribuicao__nome',
            'plano__periodicidade__nome',
            'data_inicio',
            'ordem_repeticao',
        )
    )

    if _pgmun_user_is_admin_planeamento(request.user):
        return qs

    return (
        qs
        .filter(
            plano__atribuicao__pgmun_pessoas_atribuicao__pessoas__user=request.user
        )
        .distinct()
    )


def _pgmun_execucao_bloqueia_planeamento_q():
    """
    Condição usada em todo o Planeamento.

    Se uma execução já foi iniciada ou executada,
    o respetivo planeamento deixa de poder ser editado ou apagado.
    """
    return Q(execucao_planeamento__iniciado=True) | Q(execucao_planeamento__executado=True)


def _pgmun_planeamento_execucao_bloqueante(planeamento):
    """
    Devolve a execução que bloqueia o planeamento, se existir.
    """
    if not planeamento:
        return None

    execucoes = getattr(planeamento, 'execucao_planeamento', None)

    if not execucoes:
        return None

    try:
        lista_execucoes = list(execucoes.all())
    except Exception:
        lista_execucoes = []

    for execucao in lista_execucoes:
        if execucao.iniciado or execucao.executado:
            return execucao

    return None


def _pgmun_preparar_planeamentos_bloqueios(planeamentos):
    """
    Acrescenta atributos temporários aos objetos para o template.
    """
    for planeamento in planeamentos:
        execucoes = []

        try:
            execucoes = list(planeamento.execucao_planeamento.all())
        except Exception:
            execucoes = []

        execucao_bloqueante = None

        for execucao in execucoes:
            if execucao.iniciado or execucao.executado:
                execucao_bloqueante = execucao
                break

        planeamento.execucao_tem_registo = len(execucoes) > 0
        planeamento.execucao_impede_apagar = len(execucoes) > 0
        planeamento.execucao_bloqueia_planeamento = bool(execucao_bloqueante)
        planeamento.execucao_bloqueante = execucao_bloqueante
        planeamento.execucao_ver_url = (
            f"{reverse('unidade_pgmun_execucao')}?ano={planeamento.ano}&planeamento_id={planeamento.pk}"
            if planeamento.execucao_tem_registo else ''
        )

        if execucao_bloqueante:
            if execucao_bloqueante.executado:
                planeamento.execucao_bloqueio_mensagem = (
                    'Este planeamento não pode ser alterado porque a execução já está executada.'
                )
            else:
                planeamento.execucao_bloqueio_mensagem = (
                    'Este planeamento não pode ser alterado porque a execução já está iniciada.'
                )
        else:
            planeamento.execucao_bloqueio_mensagem = ''

        if planeamento.execucao_impede_apagar:
            planeamento.execucao_apagar_mensagem = (
                'Este planeamento não pode ser apagado porque já tem uma execução associada.'
            )
        else:
            planeamento.execucao_apagar_mensagem = ''

    return planeamentos


def _pgmun_planeamento_tem_execucao_bloqueante(planeamento):
    if not planeamento or not planeamento.pk:
        return False

    return PlanoGeralManutencaoUnidadeExecucao.objects.filter(
        planeamento=planeamento
    ).filter(
        Q(iniciado=True) | Q(executado=True)
    ).exists()


def _pgmun_planeamento_tem_execucao(planeamento):
    if not planeamento or not planeamento.pk:
        return False

    return PlanoGeralManutencaoUnidadeExecucao.objects.filter(
        planeamento=planeamento
    ).exists()


def _pgmun_total_execucoes_ano(ano):
    return PlanoGeralManutencaoUnidadeExecucao.objects.filter(
        planeamento__ano=ano
    ).count()


def _pgmun_total_execucoes_bloqueantes_ano(ano):
    return PlanoGeralManutencaoUnidadeExecucao.objects.filter(
        planeamento__ano=ano
    ).filter(
        Q(iniciado=True) | Q(executado=True)
    ).count()


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_planeamento(request):
    ano_atual = timezone.now().year

    if ano_atual < 2026:
        ano_atual = 2026

    context = {
        'ano_atual': ano_atual,
        'anos_planeamento': _pgmun_anos_planeamento(),
        'is_admin_pgmun': _pgmun_user_is_admin_planeamento(request.user),
        'pode_gerir_planeamento': _pgmun_user_pode_gerir_planeamento(request.user),
    }

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/planeamento/planeamento.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_tabela(request):
    ano = int(request.GET.get('ano') or timezone.now().year)
    pesquisa = request.GET.get('pesquisa', '').strip()

    planeamentos = _pgmun_planeamento_queryset_visivel(request, ano)

    if pesquisa:
        pesquisa_lower = pesquisa.lower()

        filtro_pesquisa = (
                Q(plano__designacao__icontains=pesquisa) |
                Q(plano__equipamento__nome__icontains=pesquisa) |
                Q(plano__periodicidade__nome__icontains=pesquisa) |
                Q(plano__atribuicao__nome__icontains=pesquisa) |
                Q(cursos_especificos__icontains=pesquisa) |
                Q(material_necessario__icontains=pesquisa) |
                Q(observacoes__icontains=pesquisa) |
                Q(nome_entidade_externa__icontains=pesquisa) |
                Q(motivo_cancelamento__icontains=pesquisa)
        )

        if pesquisa_lower in ['cancelado', 'cancelada', 'cancelados', 'canceladas']:
            filtro_pesquisa = filtro_pesquisa | Q(cancelado=True)

        if pesquisa_lower in ['entidade externa', 'externa', 'externo']:
            filtro_pesquisa = filtro_pesquisa | Q(execucao_entidade_externa=True)

        planeamentos = planeamentos.filter(filtro_pesquisa)

    if _pgmun_user_is_admin_planeamento(request.user):
        tem_planeamento_ano = PlanoGeralManutencaoUnidadePlaneamento.objects.filter(
            ano=ano
        ).exists()
    else:
        tem_planeamento_ano = planeamentos.exists()

    planeamentos = _pgmun_preparar_planeamentos_bloqueios(
        list(planeamentos)
    )

    html = render_to_string(
        'unidade/plano_geral_manutencao_unidade/planeamento/partials/_tabela_planeamento.html',
        {
            'planeamentos': planeamentos,
            'ano': ano,
            'is_admin_pgmun': _pgmun_user_is_admin_planeamento(request.user),
            'can_manage_pgmun': _pgmun_user_pode_gerir_planeamento(request.user),
        },
        request=request
    )

    return JsonResponse({
        'html': html,
        'tem_planeamento': tem_planeamento_ano,
        'total': len(planeamentos),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_gerar_modal(request):
    ano = int(request.GET.get('ano') or timezone.now().year)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/planeamento/modals/_modal_gerar_planeamento.html',
        {
            'ano': ano,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_gerar(request):
    if request.method != 'POST':
        return JsonResponse({'ok': False})

    ano = int(request.POST.get('ano') or timezone.now().year)

    if PlanoGeralManutencaoUnidadePlaneamento.objects.filter(ano=ano).exists():
        return JsonResponse({
            'ok': False,
            'erro': 'Já existe planeamento para o ano selecionado.'
        })

    planos_ativos = (
        PlanoGeralManutencaoUnidade.objects
        .filter(inativo=False)
        .select_related(
            'periodicidade',
            'atribuicao',
            'equipamento',
        )
        .order_by(
            'designacao',
            'atribuicao__nome',
            'periodicidade__nome',
        )
    )

    planeamentos_criar = []

    for plano in planos_ativos:
        repeticoes = 1

        if plano.periodicidade and plano.periodicidade.repeticoes_por_ano:
            repeticoes = plano.periodicidade.repeticoes_por_ano

        datas_inicio = _pgmun_datas_planeamento_por_periodicidade(
            ano,
            repeticoes
        )

        for idx, data_inicio in enumerate(datas_inicio, start=1):
            planeamentos_criar.append(
                PlanoGeralManutencaoUnidadePlaneamento(
                    ano=ano,
                    plano=plano,
                    ordem_repeticao=idx,
                    data_inicio=data_inicio,
                    execucao_entidade_externa=False,
                    cancelado=False,
                )
            )

    with transaction.atomic():
        PlanoGeralManutencaoUnidadePlaneamento.objects.bulk_create(
            planeamentos_criar
        )

    return JsonResponse({
        'ok': True,
        'total': len(planeamentos_criar),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_modal(request, pk=None):
    ano = int(request.GET.get('ano') or timezone.now().year)

    if not _pgmun_user_pode_gerir_planeamento(request.user):
        html_form = """
            <div class="modal-header">
                <h4 class="modal-title text-danger">
                    <i class="fa fa-ban"></i> Sem permissão
                </h4>
                <button type="button" class="close" data-dismiss="modal" aria-label="Fechar">
                    <span aria-hidden="true">&times;</span>
                </button>
            </div>
            <div class="modal-body">
                <div class="alert alert-danger" style="font-size: 12px;">
                    Não tem nenhuma atribuição associada ao PGMUn para poder gerir planeamento.
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-white btn-sm" data-dismiss="modal">
                    Fechar
                </button>
            </div>
        """
        return JsonResponse({'html_form': html_form})

    if pk:
        planeamento = get_object_or_404(
            PlanoGeralManutencaoUnidadePlaneamento.objects.select_related(
                'plano',
                'plano__atribuicao',
            ),
            pk=pk
        )

        if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
            html_form = """
                <div class="modal-header">
                    <h4 class="modal-title text-danger">
                        <i class="fa fa-ban"></i> Sem permissão
                    </h4>
                    <button type="button" class="close" data-dismiss="modal" aria-label="Fechar">
                        <span aria-hidden="true">&times;</span>
                    </button>
                </div>
                <div class="modal-body">
                    <div class="alert alert-danger" style="font-size: 12px;">
                        Não tem permissão para editar esta linha do planeamento.
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-white btn-sm" data-dismiss="modal">
                        Fechar
                    </button>
                </div>
            """
            return JsonResponse({'html_form': html_form})

        if _pgmun_planeamento_tem_execucao_bloqueante(planeamento):
            html_form = """
                <div class="modal-header" style="background:#ed5565;color:#fff;">
                    <h4 class="modal-title text-white">
                        <i class="fa fa-lock"></i> Planeamento bloqueado
                    </h4>
                    <button type="button" class="close" data-dismiss="modal" aria-label="Fechar" style="color:#fff;opacity:.9;text-shadow:none;">
                        <span aria-hidden="true">&times;</span>
                    </button>
                </div>
                <div class="modal-body">
                    <div class="alert alert-danger" style="font-size: 12px;">
                        Este planeamento já tem uma execução iniciada ou executada.
                        <br>Por esse motivo, não é permitido alterar os dados do planeamento.
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-white btn-sm" data-dismiss="modal">
                        Fechar
                    </button>
                </div>
            """
            return JsonResponse({'html_form': html_form})

        titulo = 'Editar Planeamento'
    else:
        planeamento = None
        titulo = 'Adicionar Planeamento'

    form = PlanoGeralManutencaoUnidadePlaneamentoForm(
        instance=planeamento,
        ano=ano,
        user=request.user
    )

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/planeamento/modals/_modal_planeamento_form.html',
        {
            'form': form,
            'planeamento': planeamento,
            'titulo': titulo,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_guardar(request, pk=None):
    if not _pgmun_user_pode_gerir_planeamento(request.user):
        return JsonResponse({
            'ok': False,
            'erro': 'Não tem permissão para gerir o planeamento.'
        })

    if pk:
        planeamento = get_object_or_404(
            PlanoGeralManutencaoUnidadePlaneamento.objects.select_related(
                'plano',
                'plano__atribuicao',
            ),
            pk=pk
        )

        if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
            return JsonResponse({
                'ok': False,
                'erro': 'Não tem permissão para editar esta linha do planeamento.'
            })

        if _pgmun_planeamento_tem_execucao_bloqueante(planeamento):
            return JsonResponse({
                'ok': False,
                'erro': 'Este planeamento já tem execução iniciada ou executada e não pode ser alterado.'
            })
    else:
        planeamento = None

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    form = PlanoGeralManutencaoUnidadePlaneamentoForm(
        request.POST,
        instance=planeamento,
        user=request.user
    )

    if form.is_valid():
        planeamento_guardado = form.save()

        aplicar_efetivo = form.cleaned_data.get('aplicar_efetivo_identicos')
        aplicar_recursos = form.cleaned_data.get('aplicar_recursos_observacoes_identicos')
        aplicar_cancelamento = form.cleaned_data.get('aplicar_cancelamento_identicos')

        qs_identicos = (
            PlanoGeralManutencaoUnidadePlaneamento.objects
            .filter(
                ano=planeamento_guardado.ano,
                plano=planeamento_guardado.plano,
            )
            .exclude(pk=planeamento_guardado.pk)
            .exclude(_pgmun_execucao_bloqueia_planeamento_q())
        )

        if not _pgmun_user_is_admin_planeamento(request.user):
            qs_identicos = qs_identicos.filter(
                plano__atribuicao__pgmun_pessoas_atribuicao__pessoas__user=request.user
            ).distinct()

        if aplicar_efetivo:
            qs_identicos.update(
                efetivo_oficiais=planeamento_guardado.efetivo_oficiais,
                efetivo_sargentos=planeamento_guardado.efetivo_sargentos,
                efetivo_pracas=planeamento_guardado.efetivo_pracas,
                efetivo_civis=planeamento_guardado.efetivo_civis,
            )

        if aplicar_recursos:
            qs_identicos.update(
                cursos_especificos=planeamento_guardado.cursos_especificos,
                material_necessario=planeamento_guardado.material_necessario,
                observacoes=planeamento_guardado.observacoes,
            )

        if aplicar_cancelamento:
            qs_identicos.update(
                cancelado=planeamento_guardado.cancelado,
                motivo_cancelamento=planeamento_guardado.motivo_cancelamento,
            )

        return JsonResponse({'ok': True})

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/planeamento/modals/_modal_planeamento_form.html',
        {
            'form': form,
            'planeamento': planeamento,
            'titulo': 'Editar Planeamento' if planeamento else 'Adicionar Planeamento',
        },
        request=request
    )

    return JsonResponse({
        'ok': False,
        'html_form': html_form,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_apagar_modal(request, pk):
    planeamento = get_object_or_404(
        PlanoGeralManutencaoUnidadePlaneamento.objects.select_related(
            'plano',
            'plano__atribuicao',
        ),
        pk=pk
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
        html_form = """
            <div class="modal-header">
                <h4 class="modal-title text-danger">
                    <i class="fa fa-ban"></i> Sem permissão
                </h4>
                <button type="button" class="close" data-dismiss="modal" aria-label="Fechar">
                    <span aria-hidden="true">&times;</span>
                </button>
            </div>
            <div class="modal-body">
                <div class="alert alert-danger" style="font-size: 12px;">
                    Não tem permissão para apagar esta linha do planeamento.
                </div>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-white btn-sm" data-dismiss="modal">
                    Fechar
                </button>
            </div>
        """
        return JsonResponse({'html_form': html_form})

    bloqueado_por_execucao = _pgmun_planeamento_tem_execucao(planeamento)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/planeamento/modals/_modal_planeamento_apagar.html',
        {
            'planeamento': planeamento,
            'bloqueado_por_execucao': bloqueado_por_execucao,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_apagar(request, pk):
    planeamento = get_object_or_404(
        PlanoGeralManutencaoUnidadePlaneamento.objects.select_related(
            'plano',
            'plano__atribuicao',
        ),
        pk=pk
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
        return JsonResponse({
            'ok': False,
            'erro': 'Não tem permissão para apagar esta linha do planeamento.'
        })

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    if _pgmun_planeamento_tem_execucao(planeamento):
        return JsonResponse({
            'ok': False,
            'erro': 'Este planeamento já tem execução associada e não pode ser apagado.'
        })

    planeamento.delete()

    return JsonResponse({'ok': True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_apagar_ano_modal(request):
    ano = int(request.GET.get('ano') or timezone.now().year)

    total = PlanoGeralManutencaoUnidadePlaneamento.objects.filter(
        ano=ano
    ).count()

    total_execucoes = _pgmun_total_execucoes_ano(ano)
    total_execucoes_bloqueantes = _pgmun_total_execucoes_bloqueantes_ano(ano)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/planeamento/modals/_modal_apagar_planeamento_ano.html',
        {
            'ano': ano,
            'total': total,
            'total_execucoes': total_execucoes,
            'total_execucoes_bloqueantes': total_execucoes_bloqueantes,
            'bloqueado_por_execucoes': total_execucoes > 0,
            'execucao_ano_url': f"{reverse('unidade_pgmun_execucao')}?ano={ano}&apenas_execucoes=1",
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_apagar_ano(request):
    if request.method != 'POST':
        return JsonResponse({'ok': False})

    ano = int(request.POST.get('ano') or timezone.now().year)

    total_execucoes = _pgmun_total_execucoes_ano(ano)

    if total_execucoes > 0:
        return JsonResponse({
            'ok': False,
            'erro': (
                f'Não é possível apagar o planeamento anual de {ano}, porque existem '
                f'{total_execucoes} execução(ões) associada(s).'
            )
        })

    confirmar_1 = request.POST.get('confirmar_1') == 'on'
    confirmar_2 = request.POST.get('confirmar_2') == 'on'

    if not confirmar_1 or not confirmar_2:
        return JsonResponse({
            'ok': False,
            'erro': 'Tem de confirmar as duas opções para apagar o planeamento anual.'
        })

    total = PlanoGeralManutencaoUnidadePlaneamento.objects.filter(
        ano=ano
    ).count()

    PlanoGeralManutencaoUnidadePlaneamento.objects.filter(
        ano=ano
    ).delete()

    return JsonResponse({
        'ok': True,
        'total': total,
    })


# =========================================================
# EXECUÇÃO
# =========================================================

@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao(request):
    try:
        ano_atual = int(request.GET.get('ano') or timezone.now().year)
    except (TypeError, ValueError):
        ano_atual = timezone.now().year

    if ano_atual < 2026:
        ano_atual = 2026

    context = {
        'ano_atual': ano_atual,
        'anos_execucao': _pgmun_anos_planeamento(),
        'is_admin_pgmun': _pgmun_user_is_admin_planeamento(request.user),
        'pode_gerir_execucao': _pgmun_user_pode_gerir_planeamento(request.user),
    }

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/execucao/execucao.html',
        context
    )


def _pgmun_execucao_planeamentos_visiveis(request, mostrar_todos=False, ano=None, planeamento_id=None, apenas_com_execucao=False):
    qs = (
        PlanoGeralManutencaoUnidadePlaneamento.objects
        .select_related(
            'plano',
            'plano__equipamento',
            'plano__periodicidade',
            'plano__atribuicao',
        )
        .prefetch_related(
            'execucao_planeamento',
            'execucao_planeamento__execucao_atualizacoes',
        )
        .order_by(
            'ano',
            'plano__designacao',
            'plano__atribuicao__nome',
            'plano__periodicidade__nome',
            'data_inicio',
            'ordem_repeticao',
        )
    )

    if ano:
        qs = qs.filter(ano=ano)

    # Regra geral: planeamentos cancelados nunca aparecem na Execução.
    qs = qs.filter(cancelado=False)

    if planeamento_id:
        qs = qs.filter(pk=planeamento_id)

    if apenas_com_execucao:
        qs = qs.filter(execucao_planeamento__isnull=False).distinct()

    if not _pgmun_user_is_admin_planeamento(request.user):
        qs = (
            qs
            .filter(
                plano__atribuicao__pgmun_pessoas_atribuicao__pessoas__user=request.user
            )
            .distinct()
        )

    if not mostrar_todos:
        qs = qs.exclude(
            execucao_planeamento__executado=True
        )

    return qs


def _pgmun_execucao_linhas(request, mostrar_todos=False, pesquisa='', ordenar='default', direcao='asc', ano=None, planeamento_id=None, apenas_com_execucao=False):
    planeamentos = _pgmun_execucao_planeamentos_visiveis(
        request=request,
        mostrar_todos=mostrar_todos,
        ano=ano,
        planeamento_id=planeamento_id,
        apenas_com_execucao=apenas_com_execucao,
    )

    if pesquisa:
        pesquisa_lower = pesquisa.lower()

        filtro = (
                Q(plano__designacao__icontains=pesquisa) |
                Q(plano__atribuicao__nome__icontains=pesquisa) |
                Q(plano__equipamento__nome__icontains=pesquisa) |
                Q(plano__periodicidade__nome__icontains=pesquisa) |
                Q(nome_entidade_externa__icontains=pesquisa) |
                Q(execucao_planeamento__cursos_especificos__icontains=pesquisa) |
                Q(execucao_planeamento__material_necessario__icontains=pesquisa) |
                Q(execucao_planeamento__observacoes__icontains=pesquisa) |
                Q(execucao_planeamento__execucao_atualizacoes__atualizacao__icontains=pesquisa)
        )

        if pesquisa_lower in ['iniciado', 'iniciada', 'iniciados', 'iniciadas']:
            filtro = filtro | Q(execucao_planeamento__iniciado=True)

        if pesquisa_lower in ['executado', 'executada', 'executados', 'executadas']:
            filtro = filtro | Q(execucao_planeamento__executado=True)

        if pesquisa_lower in ['entidade externa', 'externa', 'externo']:
            filtro = filtro | Q(execucao_entidade_externa=True)

        planeamentos = planeamentos.filter(filtro).distinct()

    linhas = []

    for planeamento in planeamentos:
        execucao = None
        execucoes = list(planeamento.execucao_planeamento.all())

        if execucoes:
            execucao = execucoes[0]

        if apenas_com_execucao and not execucao:
            continue

        linhas.append({
            'planeamento': planeamento,
            'execucao': execucao,
            'atualizacoes': list(execucao.execucao_atualizacoes.all()) if execucao else [],
        })

    reverse = direcao == 'desc'

    def designacao_plano(planeamento):
        if planeamento and planeamento.plano and planeamento.plano.designacao:
            return planeamento.plano.designacao.lower()
        return ''

    def chave_planeamento_base(linha):
        planeamento = linha['planeamento']
        return (
            planeamento.ordem_repeticao or 0,
            planeamento.ano or 0,
            designacao_plano(planeamento),
        )

    def data_inicio_execucao_ou_planeamento(linha):
        planeamento = linha['planeamento']
        execucao = linha['execucao']

        if execucao and execucao.data_inicio:
            return execucao.data_inicio

        if planeamento and planeamento.data_inicio:
            return planeamento.data_inicio

        return None

    def data_inicio_planeamento(linha):
        planeamento = linha['planeamento']
        return planeamento.data_inicio if planeamento and planeamento.data_inicio else None

    def data_inicio_execucao(linha):
        execucao = linha['execucao']
        return execucao.data_inicio if execucao and execucao.data_inicio else None

    def data_fim_execucao(linha):
        execucao = linha['execucao']
        return execucao.data_fim if execucao and execucao.data_fim else None

    def separar_com_data_e_sem_data(linhas_base, func_data):
        linhas_com_data = []
        linhas_sem_data = []

        for linha in linhas_base:
            if func_data(linha):
                linhas_com_data.append(linha)
            else:
                linhas_sem_data.append(linha)

        return linhas_com_data, linhas_sem_data

    def ordenar_por_data_real(func_data):
        linhas_com_data, linhas_sem_data = separar_com_data_e_sem_data(linhas, func_data)

        linhas_com_data.sort(
            key=lambda linha: (
                func_data(linha),
                chave_planeamento_base(linha),
            ),
            reverse=reverse
        )

        linhas_sem_data.sort(key=chave_planeamento_base)

        return linhas_com_data + linhas_sem_data

    if ordenar == 'planeamento':
        linhas_com_data, linhas_sem_data = separar_com_data_e_sem_data(linhas, data_inicio_planeamento)

        linhas_com_data.sort(
            key=lambda linha: (
                data_inicio_planeamento(linha),
                chave_planeamento_base(linha),
            ),
            reverse=reverse
        )

        linhas_sem_data.sort(key=chave_planeamento_base)

        return linhas_com_data + linhas_sem_data

    if ordenar == 'inicio':
        return ordenar_por_data_real(data_inicio_execucao)

    if ordenar == 'fim':
        return ordenar_por_data_real(data_fim_execucao)

    linhas_com_data, linhas_sem_data = separar_com_data_e_sem_data(
        linhas,
        data_inicio_execucao_ou_planeamento
    )

    linhas_com_data.sort(
        key=lambda linha: (
            data_inicio_execucao_ou_planeamento(linha),
            chave_planeamento_base(linha),
        ),
        reverse=reverse
    )

    linhas_sem_data.sort(key=chave_planeamento_base)

    return linhas_com_data + linhas_sem_data


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_tabela(request):
    ano = int(request.GET.get('ano') or timezone.now().year)

    if ano < 2026:
        ano = 2026

    mostrar_todos = request.GET.get('mostrar_todos') == '1'
    pesquisa = request.GET.get('pesquisa', '').strip()
    ordenar = request.GET.get('ordenar') or 'default'
    direcao = request.GET.get('direcao') or 'asc'

    try:
        planeamento_id = int(request.GET.get('planeamento_id') or 0) or None
    except (TypeError, ValueError):
        planeamento_id = None

    apenas_com_execucao = request.GET.get('apenas_execucoes') == '1'

    if planeamento_id or apenas_com_execucao:
        mostrar_todos = True
        apenas_com_execucao = True

    if ordenar not in ['default', 'planeamento', 'inicio', 'fim']:
        ordenar = 'default'

    if direcao not in ['asc', 'desc']:
        direcao = 'asc'

    linhas = _pgmun_execucao_linhas(
        request=request,
        mostrar_todos=mostrar_todos,
        pesquisa=pesquisa,
        ordenar=ordenar,
        direcao=direcao,
        ano=ano,
        planeamento_id=planeamento_id,
        apenas_com_execucao=apenas_com_execucao,
    )

    html = render_to_string(
        'unidade/plano_geral_manutencao_unidade/execucao/partials/_tabela_execucao.html',
        {
            'linhas': linhas,
            'mostrar_todos': mostrar_todos,
            'ordenar': ordenar,
            'direcao': direcao,
            'pode_gerir_execucao': _pgmun_user_pode_gerir_planeamento(request.user),
            'ano': ano,
        },
        request=request
    )

    return JsonResponse({
        'html': html,
        'total': len(linhas),
        'ordenar': ordenar,
        'direcao': direcao,
        'ano': ano,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_modal(request, planeamento_id):
    planeamento = get_object_or_404(
        PlanoGeralManutencaoUnidadePlaneamento.objects.select_related(
            'plano',
            'plano__equipamento',
            'plano__periodicidade',
            'plano__atribuicao',
        ),
        pk=planeamento_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
        return JsonResponse({
            'erro': 'Não tem permissão para gerir esta execução.'
        })

    execucao = PlanoGeralManutencaoUnidadeExecucao.objects.filter(
        planeamento=planeamento
    ).first()

    if execucao:
        titulo = 'Editar Execução'
    else:
        titulo = 'Iniciar Execução'
        execucao = PlanoGeralManutencaoUnidadeExecucao(
            planeamento=planeamento,
            efetivo_oficiais=planeamento.efetivo_oficiais or 0,
            efetivo_sargentos=planeamento.efetivo_sargentos or 0,
            efetivo_pracas=planeamento.efetivo_pracas or 0,
            efetivo_civis=planeamento.efetivo_civis or 0,
            cursos_especificos=planeamento.cursos_especificos,
            material_necessario=planeamento.material_necessario,
            data_inicio=planeamento.data_inicio,
            data_fim=planeamento.data_fim,
        )

    form = PlanoGeralManutencaoUnidadeExecucaoForm(instance=execucao)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/execucao/modals/_modal_execucao_form.html',
        {
            'form': form,
            'planeamento': planeamento,
            'execucao': execucao if execucao.pk else None,
            'titulo': titulo,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_guardar(request, planeamento_id):
    planeamento = get_object_or_404(
        PlanoGeralManutencaoUnidadePlaneamento.objects.select_related(
            'plano',
            'plano__atribuicao',
        ),
        pk=planeamento_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
        return JsonResponse({
            'ok': False,
            'erro': 'Não tem permissão para gerir esta execução.'
        })

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    execucao = PlanoGeralManutencaoUnidadeExecucao.objects.filter(
        planeamento=planeamento
    ).first()

    if not execucao:
        execucao = PlanoGeralManutencaoUnidadeExecucao(planeamento=planeamento)

    form = PlanoGeralManutencaoUnidadeExecucaoForm(
        request.POST,
        request.FILES,
        instance=execucao
    )

    if form.is_valid():
        execucao_guardada = form.save(commit=False)
        execucao_guardada.planeamento = planeamento
        execucao_guardada.save()
        return JsonResponse({'ok': True})

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/execucao/modals/_modal_execucao_form.html',
        {
            'form': form,
            'planeamento': planeamento,
            'execucao': execucao,
            'titulo': 'Editar Execução' if execucao.pk else 'Iniciar Execução',
        },
        request=request
    )

    return JsonResponse({
        'ok': False,
        'html_form': html_form,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_apagar_modal(request, execucao_id):
    execucao = get_object_or_404(
        PlanoGeralManutencaoUnidadeExecucao.objects.select_related(
            'planeamento',
            'planeamento__plano',
            'planeamento__plano__atribuicao',
        ),
        pk=execucao_id
    )

    planeamento = execucao.planeamento

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
        return JsonResponse({
            'erro': 'Não tem permissão para apagar esta execução.'
        })

    atualizacoes_total = execucao.execucao_atualizacoes.count()
    action_url = reverse('unidade_pgmun_execucao_apagar', args=[execucao.pk])
    plano_texto = ''

    if planeamento and planeamento.plano:
        plano_texto = f"{planeamento.ordem_repeticao}/{planeamento.ano} - {planeamento.plano.designacao}"

    html_form = f"""
        <form method="post" action="{action_url}">
            <input type="hidden" name="csrfmiddlewaretoken" value="{request.META.get('CSRF_COOKIE', '')}">

            <div class="modal-header" style="background:#ed5565;color:#fff;">
                <h4 class="modal-title text-white" style="color:#fff;margin:0;font-weight:800;font-size:15px;">
                    <i class="fa fa-trash"></i> Apagar Execução
                </h4>
                <button type="button" class="close" data-dismiss="modal" aria-label="Fechar" style="color:#fff;opacity:.9;text-shadow:none;">
                    <span aria-hidden="true">&times;</span>
                </button>
            </div>

            <div class="modal-body">
                <div class="alert alert-danger" style="font-size:12px;margin-bottom:10px;">
                    <strong>Tem a certeza que pretende apagar esta execução?</strong><br><br>
                    Esta ação apaga a execução associada ao planeamento indicado.
                    As atualizações da execução também serão apagadas.
                </div>

                <div style="border:1px solid rgba(0,0,0,.12);border-radius:6px;padding:10px;font-size:12px;line-height:1.5;background:#fafafa;">
                    <strong>Planeamento:</strong> {plano_texto}<br>
                    <strong>Atribuição:</strong> {planeamento.atribuicao_nome if planeamento else ''}<br>
                    <strong>Atualizações associadas:</strong> {atualizacoes_total}
                </div>
            </div>

            <div class="modal-footer">
                <button type="button" class="btn btn-white btn-sm" data-dismiss="modal">Cancelar</button>
                <button type="submit" class="btn btn-danger btn-sm">
                    <i class="fa fa-trash"></i> Apagar Execução
                </button>
            </div>
        </form>
    """

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_apagar(request, execucao_id):
    execucao = get_object_or_404(
        PlanoGeralManutencaoUnidadeExecucao.objects.select_related(
            'planeamento',
            'planeamento__plano',
            'planeamento__plano__atribuicao',
        ),
        pk=execucao_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, execucao.planeamento):
        return JsonResponse({
            'ok': False,
            'erro': 'Não tem permissão para apagar esta execução.'
        })

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    execucao.delete()

    return JsonResponse({'ok': True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_atualizacao_modal(request, execucao_id, atualizacao_id=None):
    execucao = get_object_or_404(
        PlanoGeralManutencaoUnidadeExecucao.objects.select_related(
            'planeamento',
            'planeamento__plano',
            'planeamento__plano__atribuicao',
        ),
        pk=execucao_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, execucao.planeamento):
        return JsonResponse({'erro': 'Não tem permissão para gerir esta atualização.'})

    atualizacao = None

    if atualizacao_id:
        atualizacao = get_object_or_404(
            PlanoGeralManutencaoUnidadeExecucaoAtualizacao,
            pk=atualizacao_id,
            execucao=execucao
        )

    form = PlanoGeralManutencaoUnidadeExecucaoAtualizacaoForm(instance=atualizacao)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/execucao/modals/_modal_execucao_atualizacao_form.html',
        {
            'form': form,
            'execucao': execucao,
            'atualizacao': atualizacao,
            'titulo': 'Editar Atualização' if atualizacao else 'Adicionar Atualização',
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_atualizacao_guardar(request, execucao_id, atualizacao_id=None):
    execucao = get_object_or_404(
        PlanoGeralManutencaoUnidadeExecucao.objects.select_related(
            'planeamento',
            'planeamento__plano',
            'planeamento__plano__atribuicao',
        ),
        pk=execucao_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, execucao.planeamento):
        return JsonResponse({'ok': False, 'erro': 'Não tem permissão para gerir esta atualização.'})

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    atualizacao = None

    if atualizacao_id:
        atualizacao = get_object_or_404(
            PlanoGeralManutencaoUnidadeExecucaoAtualizacao,
            pk=atualizacao_id,
            execucao=execucao
        )

    form = PlanoGeralManutencaoUnidadeExecucaoAtualizacaoForm(
        request.POST,
        instance=atualizacao
    )

    if form.is_valid():
        obj = form.save(commit=False)
        obj.execucao = execucao
        obj.save()
        return JsonResponse({'ok': True})

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/execucao/modals/_modal_execucao_atualizacao_form.html',
        {
            'form': form,
            'execucao': execucao,
            'atualizacao': atualizacao,
            'titulo': 'Editar Atualização' if atualizacao else 'Adicionar Atualização',
        },
        request=request
    )

    return JsonResponse({'ok': False, 'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_atualizacao_apagar_modal(request, atualizacao_id):
    atualizacao = get_object_or_404(
        PlanoGeralManutencaoUnidadeExecucaoAtualizacao.objects.select_related(
            'execucao',
            'execucao__planeamento',
            'execucao__planeamento__plano',
        ),
        pk=atualizacao_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, atualizacao.execucao.planeamento):
        return JsonResponse({'erro': 'Não tem permissão para apagar esta atualização.'})

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/execucao/modals/_modal_execucao_atualizacao_apagar.html',
        {
            'atualizacao': atualizacao,
            'execucao': atualizacao.execucao,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_atualizacao_apagar(request, atualizacao_id):
    atualizacao = get_object_or_404(
        PlanoGeralManutencaoUnidadeExecucaoAtualizacao.objects.select_related(
            'execucao',
            'execucao__planeamento',
            'execucao__planeamento__plano',
        ),
        pk=atualizacao_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, atualizacao.execucao.planeamento):
        return JsonResponse({'ok': False, 'erro': 'Não tem permissão para apagar esta atualização.'})

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    atualizacao.delete()
    return JsonResponse({'ok': True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_relatorio_modal(request, planeamento_id):
    planeamento = get_object_or_404(
        PlanoGeralManutencaoUnidadePlaneamento.objects.select_related(
            'plano',
            'plano__atribuicao',
        ),
        pk=planeamento_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
        return JsonResponse({'erro': 'Não tem permissão para gerir o relatório desta execução.'})

    execucao = PlanoGeralManutencaoUnidadeExecucao.objects.filter(
        planeamento=planeamento
    ).first()

    if not execucao:
        execucao = PlanoGeralManutencaoUnidadeExecucao(planeamento=planeamento)

    form = PlanoGeralManutencaoUnidadeExecucaoRelatorioForm(instance=execucao)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/execucao/modals/_modal_execucao_relatorio_form.html',
        {
            'form': form,
            'planeamento': planeamento,
            'execucao': execucao if execucao.pk else None,
        },
        request=request
    )

    return JsonResponse({'html_form': html_form})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao_relatorio_guardar(request, planeamento_id):
    planeamento = get_object_or_404(
        PlanoGeralManutencaoUnidadePlaneamento.objects.select_related(
            'plano',
            'plano__atribuicao',
        ),
        pk=planeamento_id
    )

    if not _pgmun_user_pode_gerir_planeamento_item(request.user, planeamento):
        return JsonResponse({'ok': False, 'erro': 'Não tem permissão para gerir o relatório desta execução.'})

    if request.method != 'POST':
        return JsonResponse({'ok': False})

    execucao = PlanoGeralManutencaoUnidadeExecucao.objects.filter(
        planeamento=planeamento
    ).first()

    if not execucao:
        execucao = PlanoGeralManutencaoUnidadeExecucao(planeamento=planeamento)

    form = PlanoGeralManutencaoUnidadeExecucaoRelatorioForm(
        request.POST,
        request.FILES,
        instance=execucao
    )

    if form.is_valid():
        obj = form.save(commit=False)
        obj.planeamento = planeamento
        obj.save()
        return JsonResponse({'ok': True})

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/execucao/modals/_modal_execucao_relatorio_form.html',
        {
            'form': form,
            'planeamento': planeamento,
            'execucao': execucao if execucao.pk else None,
        },
        request=request
    )

    return JsonResponse({'ok': False, 'html_form': html_form})
