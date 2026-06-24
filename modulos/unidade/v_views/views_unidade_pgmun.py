from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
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
    context = {}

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
        'total': planeamentos.count(),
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

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/planeamento/modals/_modal_planeamento_apagar.html',
        {
            'planeamento': planeamento,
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

    planeamento.delete()

    return JsonResponse({'ok': True})


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun_administracao, login_url='/acesso_negado/')
def unidade_pgmun_planeamento_apagar_ano_modal(request):
    ano = int(request.GET.get('ano') or timezone.now().year)

    html_form = render_to_string(
        'unidade/plano_geral_manutencao_unidade/planeamento/modals/_modal_apagar_planeamento_ano.html',
        {
            'ano': ano,
            'total': PlanoGeralManutencaoUnidadePlaneamento.objects.filter(
                ano=ano
            ).count(),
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


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_execucao(request):
    context = {}

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/execucao/execucao.html',
        context
    )
