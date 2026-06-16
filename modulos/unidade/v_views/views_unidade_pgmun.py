from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string

from modulos.unidade.forms import *
from modulos.unidade.models import *


@login_required(login_url="/login/")
def unidade_pgmun_dashboard(request):
    context = {}

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/index.html',
        context
    )


@login_required(login_url="/login/")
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


@login_required(login_url="/login/")
def unidade_pgmun_planeamento(request):
    context = {}

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/planeamento/planeamento.html',
        context
    )



@login_required(login_url="/login/")
def unidade_pgmun_execucao(request):
    context = {}

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/execucao/execucao.html',
        context
    )

# =========================================================
# ADMINISTRAÇÃO - TABELA DE PLANOS
# =========================================================

@login_required(login_url="/login/")
def unidade_pgmun_administracao_tabela(request):
    pesquisa = request.GET.get('pesquisa', '').strip()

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

    if pesquisa:
        planos = planos.filter(
            Q(equipamento__nome__icontains=pesquisa) |
            Q(designacao__icontains=pesquisa) |
            Q(periodicidade__nome__icontains=pesquisa) |
            Q(periodicidade__repeticoes_por_ano__icontains=pesquisa) |
            Q(nivel_comprometimento__nome__icontains=pesquisa) |
            Q(atribuicao__nome__icontains=pesquisa) |
            Q(criticidade__gravidade__icontains=pesquisa) |
            Q(criticidade__urgencia__icontains=pesquisa) |
            Q(criticidade__tendencia__icontains=pesquisa) |
            Q(criticidade__pontuacao_gut__icontains=pesquisa)
        )

    html = render_to_string(
        'unidade/plano_geral_manutencao_unidade/administracao/partials/_tabela_planos.html',
        {
            'planos': planos,
        },
        request=request
    )

    return JsonResponse({'html': html})


# =========================================================
# ADMINISTRAÇÃO - CRIAR / EDITAR PLANO
# =========================================================

@login_required(login_url="/login/")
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

        if not request.FILES.get('imagem') and plano_origem.imagem:
            novo_plano.imagem = plano_origem.imagem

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
