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


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
def unidade_pgmun_planeamento(request):
    context = {}

    return render(
        request,
        'unidade/plano_geral_manutencao_unidade/planeamento/planeamento.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_unidade_pgmun, login_url='/acesso_negado/')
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
