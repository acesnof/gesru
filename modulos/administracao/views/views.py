from modulos.administracao.forms import *
from modulos.administracao.filters import *
from modulos.administracao.decorators import *
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from auditlog.models import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from modulos.gestao.forms import *
from datetime import timedelta
from django.db.models import Q, F, Case, When, Value, IntegerField
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.http import Http404, JsonResponse
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST
from django.utils.dateparse import parse_date
from django.db.models import Exists, OuterRef, Prefetch
from modulos.pessoas.vinculadas.models import FormandosFormacaoEmCurso

from modulos.administracao.catalogos import (
    catalogos_para_template,
    criar_formulario_catalogo,
    obter_catalogo,
    preparar_queryset,
    valor_catalogo,
)


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def administracao(request):
    catalogos = catalogos_para_template() if admin(request.user).exists() else []
    return render(
        request,
        'administracao/index.html',
        {"catalogos_administracao": catalogos},
    )


def _obter_catalogo_ou_404(slug):
    config = obter_catalogo(slug)
    if config is None:
        raise Http404("Catálogo não encontrado.")
    return config


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
@require_GET
def administracao_catalogo_lista(request, slug):
    config = _obter_catalogo_ou_404(slug)
    queryset = preparar_queryset(config)

    pesquisa = request.GET.get("q", "").strip()
    if pesquisa:
        filtro = Q()
        for campo in config.campos_pesquisa:
            filtro |= Q(**{f"{campo}__icontains": pesquisa})
        queryset = queryset.filter(filtro).distinct()

    try:
        por_pagina = int(request.GET.get("por_pagina", 25))
    except (TypeError, ValueError):
        por_pagina = 25
    por_pagina = min(max(por_pagina, 10), 100)

    paginador = Paginator(queryset, por_pagina)
    pagina = paginador.get_page(request.GET.get("pagina", 1))
    itens = []
    for objeto in pagina.object_list:
        itens.append({
            "id": objeto.pk,
            "identificacao": str(objeto),
            "celulas": [
                valor_catalogo(objeto, campo)
                for campo, _label in config.colunas
            ],
            "editar_url": reverse(
                "administracao_catalogo_editar",
                kwargs={"slug": config.slug, "pk": objeto.pk},
            ),
            "eliminar_url": reverse(
                "administracao_catalogo_eliminar",
                kwargs={"slug": config.slug, "pk": objeto.pk},
            ),
        })

    return JsonResponse({
        "slug": config.slug,
        "titulo": config.titulo,
        "descricao": config.descricao,
        "icone": config.icone,
        "cor": config.cor,
        "colunas": [label for _campo, label in config.colunas],
        "itens": itens,
        "total": paginador.count,
        "pagina": pagina.number,
        "total_paginas": paginador.num_pages,
        "tem_anterior": pagina.has_previous(),
        "tem_seguinte": pagina.has_next(),
        "pagina_anterior": pagina.previous_page_number() if pagina.has_previous() else None,
        "pagina_seguinte": pagina.next_page_number() if pagina.has_next() else None,
        "inicio": pagina.start_index() if paginador.count else 0,
        "fim": pagina.end_index() if paginador.count else 0,
        "criar_url": reverse(
            "administracao_catalogo_criar",
            kwargs={"slug": config.slug},
        ),
    })


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
@require_http_methods(["GET", "POST"])
def administracao_catalogo_formulario(request, slug, pk=None):
    config = _obter_catalogo_ou_404(slug)
    objeto = (
        get_object_or_404(config.model, pk=pk)
        if pk is not None
        else None
    )
    formulario = criar_formulario_catalogo(
        config,
        request.POST if request.method == "POST" else None,
        instance=objeto,
    )

    if request.method == "POST" and formulario.is_valid():
        with transaction.atomic():
            objeto = formulario.save()
        return JsonResponse({
            "success": True,
            "id": objeto.pk,
            "message": (
                f"{config.titulo}: registo atualizado com sucesso."
                if pk is not None
                else f"{config.titulo}: registo criado com sucesso."
            ),
        })

    html = render_to_string(
        "administracao/catalogos/_formulario.html",
        {
            "formulario": formulario,
            "config": config,
            "objeto": objeto,
        },
        request=request,
    )
    resposta = {
        "success": False,
        "html": html,
        "titulo": (
            f"Editar — {config.titulo}"
            if objeto is not None
            else f"Novo registo — {config.titulo}"
        ),
        "submit_label": "Guardar alterações" if objeto is not None else "Criar registo",
    }
    return JsonResponse(
        resposta,
        status=422 if request.method == "POST" else 200,
    )


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
@require_POST
def administracao_catalogo_eliminar(request, slug, pk):
    config = _obter_catalogo_ou_404(slug)
    objeto = get_object_or_404(config.model, pk=pk)
    identificacao = str(objeto)

    try:
        with transaction.atomic():
            objeto.delete()
    except ProtectedError:
        return JsonResponse(
            {
                "success": False,
                "message": (
                    "Este registo não pode ser eliminado porque está a ser "
                    "utilizado por outros registos."
                ),
            },
            status=409,
        )
    except (IntegrityError, ValidationError):
        return JsonResponse(
            {
                "success": False,
                "message": (
                    "Não foi possível eliminar o registo devido às suas "
                    "dependências."
                ),
            },
            status=409,
        )

    return JsonResponse({
        "success": True,
        "message": f"“{identificacao}” foi eliminado com sucesso.",
    })


def _ordenar_pessoas_vinculadas_por_antiguidade(queryset):
    """
    Ordena por código de antiguidade relativa e envia para o fim
    quem não tem código.

    O campo codigo_antiguidade_relativa é decimal, por isso NÃO pode
    ser comparado com string vazia (""). A falta de código é tratada
    apenas com isnull=True.
    """
    return queryset.annotate(
        codigo_antiguidade_em_falta=Case(
            When(
                user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa__isnull=True,
                then=Value(1),
            ),
            default=Value(0),
            output_field=IntegerField(),
        )
    ).order_by(
        "codigo_antiguidade_em_falta",
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        "apelido_em_uso",
        "nome",
    )


# Administração - Pessoas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_lista(request):
    pessoas_vinculadas_base = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
                Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)
        ) &
        (
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True)
        )
    ).select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_identificacao__categoria_militar",
        "user__pessoa_vinculada_identificacao__subcategoria_militar",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_carreira_qualificacao",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
    )

    pessoas_vinculadas_base = _ordenar_pessoas_vinculadas_por_antiguidade(pessoas_vinculadas_base)

    pessoas_vinculadas_filter = PessoasVinculadasFilter(
        request.GET,
        queryset=pessoas_vinculadas_base
    )

    pessoas_vinculadas = _ordenar_pessoas_vinculadas_por_antiguidade(
        pessoas_vinculadas_filter.qs
    )

    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
        "total_pessoas_vinculadas": pessoas_vinculadas_base.count(),
        "total_filtrado": pessoas_vinculadas.count(),
    }

    return render(request, "administracao/pessoas_vinculadas/lista.html", context)


# Administração - Pessoas - Lista corrida
@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_lista_corrida(request):
    hoje = timezone.localdate()
    inscricoes_validas = FormandosFormacaoEmCurso.objects.filter(
        Q(aumento_abate='Aumento') | Q(aumento_abate__isnull=True) | Q(aumento_abate=''),
    )
    inscricoes = inscricoes_validas.filter(user_id=OuterRef('user_id'))
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        conta_administrativa=False,
    ).select_related(
        "user",
        "user__pessoa_vinculada_foto",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        "user__pessoa_vinculada_colocacao__subunidade",
    ).prefetch_related(Prefetch(
        'user__formando_formacao_em_curso',
        queryset=inscricoes_validas.filter(
            Q(formacao_em_curso__pfa__data_inicio__gt=hoje) |
            Q(formacao_em_curso__pfa__data_inicio__lte=hoje, formacao_em_curso__pfa__data_fim__gte=hoje),
        ).select_related('formacao_em_curso__pfa__oferta_formativa').order_by('formacao_em_curso__pfa__data_inicio', 'pk'),
        to_attr='cursos_lista_corrida',
    )).annotate(
        curso_a_decorrer=Exists(inscricoes.filter(
            formacao_em_curso__pfa__data_inicio__lte=hoje,
            formacao_em_curso__pfa__data_fim__gte=hoje,
        )),
        curso_futuro=Exists(inscricoes.filter(
            formacao_em_curso__pfa__data_inicio__gt=hoje,
        )),
    ).order_by(
        F("user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem").asc(nulls_last=True),
        "nome",
        "pk",
    )
    return render(request, "administracao/pessoas_vinculadas/lista_corrida.html", {
        "lista_corrida": True,
        "pessoas_vinculadas": pessoas_vinculadas,
        "total_pessoas_vinculadas": pessoas_vinculadas.count(),
        "hoje": hoje,
        "limite_atraso_subunidade": hoje - timedelta(days=30),
        "subunidades": Subunidades.objects.all(),
        "situacoes_atuais": SituacoesAtuais.objects.all(),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
@require_POST
def admin_pessoas_vinculadas_subunidade_massa(request):
    limpar_subunidade = request.POST.get('subunidade') == 'sem-subunidade'
    try:
        pessoas_ids = {int(valor) for valor in request.POST.getlist('pessoas')}
        subunidade_id = None if limpar_subunidade else int(request.POST.get('subunidade', ''))
    except (TypeError, ValueError):
        return JsonResponse({'erro': 'Seleção de pessoas ou subunidade inválida.'}, status=400)
    if not pessoas_ids:
        return JsonResponse({'erro': 'Selecione pelo menos uma pessoa.'}, status=400)
    subunidade = None if limpar_subunidade else Subunidades.objects.filter(pk=subunidade_id).first()
    if subunidade is None and not limpar_subunidade:
        return JsonResponse({'erro': 'A subunidade selecionada não existe.'}, status=400)
    with transaction.atomic():
        pessoas = list(PessoaVinculada.objects.select_for_update().filter(
            pk__in=pessoas_ids, conta_administrativa=False,
        ).order_by('pk'))
        if len(pessoas) != len(pessoas_ids):
            return JsonResponse({'erro': 'A seleção inclui pessoas inválidas ou contas administrativas.'}, status=400)
        for pessoa in pessoas:
            PessoaVinculadaColocacaoGeral.objects.update_or_create(
                user_id=pessoa.user_id, defaults={'subunidade': subunidade},
            )
    return JsonResponse({
        'total': len(pessoas),
        'subunidade': (subunidade.abreviatura_interna or str(subunidade)) if subunidade else None,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
@require_POST
def admin_pessoas_vinculadas_data_subunidade_massa(request):
    campos = {
        'unidade': 'data_colocacao_unidade_estabelecimento_orgao',
        'batalhao': 'data_colocacao_btm',
        'subunidade': 'data_colocacao_subunidade',
    }
    alteracoes = {}
    try:
        pessoas_ids = {int(valor) for valor in request.POST.getlist('pessoas')}
        for chave, campo in campos.items():
            acao = request.POST.get('acao_' + chave, 'manter')
            if acao == 'manter':
                continue
            if acao == 'limpar':
                alteracoes[campo] = None
            elif acao == 'definir':
                data = parse_date(request.POST.get('data_' + chave, ''))
                if data is None:
                    raise ValueError('Data em falta')
                alteracoes[campo] = data
            else:
                raise ValueError('Ação inválida')
    except (TypeError, ValueError):
        return JsonResponse({'erro': 'Seleção ou data inválida.'}, status=400)
    if not pessoas_ids or not alteracoes:
        return JsonResponse({'erro': 'Selecione pessoas e escolha pelo menos uma data para definir ou limpar.'}, status=400)
    with transaction.atomic():
        pessoas = list(PessoaVinculada.objects.select_for_update().filter(
            pk__in=pessoas_ids, conta_administrativa=False,
        ).order_by('pk'))
        if len(pessoas) != len(pessoas_ids):
            return JsonResponse({'erro': 'A seleção inclui pessoas inválidas ou contas administrativas.'}, status=400)
        for pessoa in pessoas:
            PessoaVinculadaColocacaoGeral.objects.update_or_create(
                user_id=pessoa.user_id, defaults=alteracoes,
            )
    hoje = timezone.localdate()
    datas = {}
    for chave, campo in campos.items():
        if campo not in alteracoes:
            continue
        data = alteracoes[campo]
        classe = ''
        if chave == 'subunidade' and data:
            if data < hoje - timedelta(days=30):
                classe = 'pv-missing'
            elif data < hoje:
                classe = 'pv-badge pv-badge-warning'
        datas[chave] = {'data': data.strftime('%d/%m/%Y') if data else None, 'classe': classe}
    return JsonResponse({
        'total': len(pessoas),
        'datas': datas,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
@require_POST
def admin_pessoas_vinculadas_situacao_massa(request):
    try:
        pessoas_ids = {int(valor) for valor in request.POST.getlist('pessoas')}
        situacao_id = int(request.POST.get('situacao_atual', ''))
    except (TypeError, ValueError):
        return JsonResponse({'erro': 'Seleção de pessoas ou situação inválida.'}, status=400)
    situacao = SituacoesAtuais.objects.filter(pk=situacao_id).first()
    if not pessoas_ids or situacao is None:
        return JsonResponse({'erro': 'Selecione pessoas e uma situação atual válida.'}, status=400)
    with transaction.atomic():
        pessoas = list(PessoaVinculada.objects.select_for_update().filter(
            pk__in=pessoas_ids, conta_administrativa=False,
        ).order_by('pk'))
        if len(pessoas) != len(pessoas_ids):
            return JsonResponse({'erro': 'A seleção inclui pessoas inválidas ou contas administrativas.'}, status=400)
        for pessoa in pessoas:
            PessoaVinculadaIdentificacao.objects.update_or_create(
                user_id=pessoa.user_id, defaults={'situacao_atual': situacao},
            )
    return JsonResponse({'total': len(pessoas), 'situacao_id': situacao.pk, 'situacao': str(situacao)})


# Administração - Pessoas - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_lista_global(request):
    lista_global = 1

    pesquisa_nim = request.GET.get("get_nim") or None
    pesquisa_nome = request.GET.get("get_nome") or None

    pessoas_vinculadas_base = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
                Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)
        )
    ).select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_identificacao__categoria_militar",
        "user__pessoa_vinculada_identificacao__subcategoria_militar",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_carreira_qualificacao",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
    )

    pessoas_vinculadas = pessoas_vinculadas_base

    if pesquisa_nim:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            user__username__icontains=pesquisa_nim
        )

    if pesquisa_nome:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            nome__icontains=pesquisa_nome
        )

    pessoas_vinculadas = _ordenar_pessoas_vinculadas_por_antiguidade(pessoas_vinculadas)

    total_pessoas_vinculadas = pessoas_vinculadas_base.count()
    nr_pessoas_vinculadas = pessoas_vinculadas.count()

    page = request.GET.get("page", 1)
    paginator = Paginator(pessoas_vinculadas, 200)

    try:
        pessoas = paginator.page(page)
    except PageNotAnInteger:
        pessoas = paginator.page(1)
    except EmptyPage:
        pessoas = paginator.page(paginator.num_pages)

    querystring_sem_page = request.GET.copy()

    if "page" in querystring_sem_page:
        querystring_sem_page.pop("page")

    context = {
        "lista_global": lista_global,
        "pessoas": pessoas,
        "nr_pessoas_vinculadas": nr_pessoas_vinculadas,
        "total_pessoas_vinculadas": total_pessoas_vinculadas,
        "pesquisa_nim": pesquisa_nim,
        "pesquisa_nome": pesquisa_nome,
        "querystring_sem_page": querystring_sem_page.urlencode(),
    }

    return render(request, "administracao/pessoas_vinculadas/lista_global.html", context)


# Administração - Pessoas - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_lista_be(request):
    be = 1
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BE")
    )

    pessoas_vinculadas_base = _ordenar_pessoas_vinculadas_por_antiguidade(pessoas_vinculadas_base)

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'be': be,
        'pessoas_vinculadas': pessoas_vinculadas,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter
    }
    return render(request, 'administracao/pessoas_vinculadas/lista.html', context)


# Administração - Contas Administrativas
@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_lista_ca(request):
    ca = 1
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=True)
    )

    pessoas_vinculadas_base = _ordenar_pessoas_vinculadas_por_antiguidade(pessoas_vinculadas_base)

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'ca': ca,
        'pessoas_vinculadas': pessoas_vinculadas,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter
    }
    return render(request, 'administracao/pessoas_vinculadas/lista.html', context)


# Administração - Pessoas - Adicionar

from django.db.models import Prefetch
from django.contrib.auth.models import Group


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_adicionar(request):
    last_id = User.objects.latest('id')
    last_id_m1 = last_id.id + 1

    organizacoes_grupos = OrganizacaoGruposSeguranca.objects.prefetch_related(
        Prefetch('grupos_seguranca', queryset=Group.objects.order_by('name'))
    ).order_by('ordem')

    if request.method == 'POST':
        form = UserForm(request.POST)

        context = {
            'titulo': 'Adicionar Conta',
            'form': form,
            'organizacoes_grupos': organizacoes_grupos,
        }

        if form.is_valid():
            form.save()
            messages.success(request, 'Pessoa vinculada adicionada com sucesso!')

            return HttpResponseRedirect(
                reverse("admin_dados_biograficos_geral_editar", kwargs={'pk': last_id_m1})
            )

        return render(request, 'administracao/pessoas_vinculadas/adicionar.html', context)

    form = UserForm()

    context = {
        'form': form,
        'organizacoes_grupos': organizacoes_grupos,
    }

    return render(request, 'administracao/pessoas_vinculadas/adicionar.html', context)


# Administração - Pessoas - Editar
from collections import defaultdict

from django.db.models import Prefetch


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_editar(request, pk=None):
    context = {}
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['pessoa_vinculada_identificacao'] = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)
    context['pessoa_vinculada_foto'] = get_object_or_404(PessoaVinculadaFoto, id=pk)
    context['user'] = get_object_or_404(User, id=pk)

    user = get_object_or_404(User, id=pk)

    if request.method == 'POST':
        form = UserEditForm(request.POST, instance=user)
        context['form'] = form
        if form.is_valid():
            form.save()
            messages.success(request, 'Pessoa vinculada editada com sucesso!')
            return HttpResponseRedirect(reverse('admin_pessoas_vinculadas_lista'))
        else:
            return render(request, 'administracao/pessoas_vinculadas/editar.html', context)
    else:
        form = UserEditForm(instance=user)
        context['form'] = form

        # Busca os grupos organizados por 'ordem' e os grupos de segurança em ordem alfabética
        organizacoes_grupos = OrganizacaoGruposSeguranca.objects.prefetch_related(
            Prefetch('grupos_seguranca', queryset=Group.objects.order_by('name'))
        ).order_by('ordem')

        context['organizacoes_grupos'] = organizacoes_grupos

        return render(request, 'administracao/pessoas_vinculadas/editar.html', context)


# Administração - Pessoas - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_apagar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'Pessoa vinculada apagada com sucesso!')
        return HttpResponseRedirect(reverse('admin_pessoas_vinculadas_lista'))
    else:
        context = {}
        context['user'] = get_object_or_404(User, id=pk)
        context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
        context['pessoa_vinculada_identificacao'] = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)
        context['pessoa_vinculada_foto'] = get_object_or_404(PessoaVinculadaFoto, id=pk)
    return render(request, 'administracao/pessoas_vinculadas/apagar.html', context)


# Administração - Pessoas - Alterar Password
@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_pessoas_vinculadas_alterar_password(request, pk=None):
    context = {}
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['pessoa_vinculada_identificacao'] = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)
    context['pessoa_vinculada_foto'] = get_object_or_404(PessoaVinculadaFoto, id=pk)
    context['user'] = get_object_or_404(User, id=pk)
    user = get_object_or_404(User, id=pk)
    if request.method == 'POST':
        form = ChangePasswordForm(request.POST, instance=user)
        context['form'] = form
        if form.is_valid():
            form.save()
            messages.success(request, 'Password alterada com sucesso!')
            return HttpResponseRedirect(reverse("admin_pessoas_vinculadas_lista"))
        else:
            return render(request,
                          'administracao/pessoas_vinculadas/alterar_password.html',
                          context)
    else:
        form = ChangePasswordForm(instance=user)
        context['form'] = form
        return render(request, 'administracao/pessoas_vinculadas/alterar_password.html',
                      context)


# Administração - Pessoas Vinculadas - Dados Biográficos - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_dados_biograficos_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'administracao/pessoas_vinculadas/dados_biograficos/geral/index.html',
                  context)


# Administração - Pessoas Vinculadas - Dados Biográficos - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_dados_biograficos_geral_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaForm(request.POST, instance=pessoa_vinculada_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados biográficos gerais editados com sucesso!')
            return HttpResponseRedirect(
                reverse("admin_identificacao_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada_geral,
                'form': form,
            }
            return render(request,
                          'administracao/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
        }
        return render(request,
                      'administracao/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                      context)


# Administração - Secretaria - Pessoas Vinculadas - Dados Biográficos - Identificação

@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_identificacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'administracao/pessoas_vinculadas/dados_biograficos/identificacao/index.html',
                  context)


# Administração - Secretaria - Pessoas Vinculadas - Dados Biográficos - Elementos de Identificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_identificacao_editar(request, pk=None):
    numero_ordem_mais_alto = PessoaVinculadaIdentificacao.objects.filter(Q(situacao_atual__situacao_atual="Ativo")).aggregate(Max('numero_ordem'))
    lista_numeros_ordem = PessoaVinculadaIdentificacao.objects.filter(Q(situacao_atual__situacao_atual="Ativo") & Q(numero_ordem__isnull=False)).order_by('numero_ordem')

    lista_antiguidades = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_identificacao = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)

    if request.method == 'POST':
        form = PessoaVinculadaIdentificacaoForm(request.POST, instance=pessoa_vinculada_identificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos de identificação editados com sucesso!')
            return HttpResponseRedirect(reverse("admin_colocacao_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
                'form': form,
                'lista_antiguidades': lista_antiguidades,
            }
            return render(request,
                          'administracao/pessoas_vinculadas/dados_biograficos/identificacao/editar.html',
                          context)
    else:
        form = PessoaVinculadaIdentificacaoForm(instance=pessoa_vinculada_identificacao)
        context = {
            'user': user,
            'numero_ordem_mais_alto': numero_ordem_mais_alto,
            'lista_numeros_ordem': lista_numeros_ordem,
            'pessoa_vinculada': pessoa_vinculada,
            'pessoa_vinculada_identificacao': pessoa_vinculada_identificacao,
            'form': form,
            'lista_antiguidades': lista_antiguidades,
        }
        return render(request,
                      'administracao/pessoas_vinculadas/dados_biograficos/identificacao/editar.html',
                      context)


# Administração - Pessoas - Colocação

@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_colocacao(request, pk=None):
    context = {}
    context['cabecalho_geral'] = get_object_or_404(PessoaVinculada, id=pk)
    context['cabecalho_identificacao'] = get_object_or_404(PessoaVinculadaIdentificacao, id=pk)
    context['cabecalho_foto'] = PessoaVinculadaFoto.objects.filter(id=pk)

    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['pessoa_vinculada_colocacao'] = PessoaVinculadaColocacaoGeral.objects.filter(id=pk)

    return render(request,
                  'administracao/pessoas_vinculadas/colocacao/geral/index.html',
                  context)


# Administração - Pessoas - Colocação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def admin_colocacao_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colocação editada com sucesso!')
            return HttpResponseRedirect(reverse("admin_pessoas_vinculadas_lista"))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
            }
            return render(request,
                          'administracao/pessoas_vinculadas/colocacao/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'administracao/pessoas_vinculadas/colocacao/geral/editar.html',
                      context)


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
def auditoria(request):
    return render(request, 'administracao/auditoria/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin, login_url="/acesso_negado/")
def auditoria_login_utilizadores(request):
    hoje = timezone.localdate()
    hoje_menos_10_anos = timezone.now() - timedelta(days=3650)

    filtro_conta_nao_administrativa = Q(
        user__pessoa_vinculada__conta_administrativa=False
    )

    filtro_colaborador = Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Colaborador"
    )

    filtro_restantes_utilizadores = (
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            )
            &
            (
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
            )
    )

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        filtro_conta_nao_administrativa
        &
        (
                filtro_colaborador |
                filtro_restantes_utilizadores
        )
    ).select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
    ).prefetch_related(
        Prefetch("user__groups", queryset=Group.objects.order_by("name"))
    ).distinct().order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        "apelido_em_uso",
        "nome",
    )

    pessoas_vinculadas = list(pessoas_vinculadas)

    total_login_hoje = 0

    for pessoa_vinculada in pessoas_vinculadas:
        situacao_atual = getattr(
            pessoa_vinculada.user.pessoa_vinculada_identificacao,
            "situacao_atual",
            None,
        )

        pessoa_vinculada.e_colaborador = (
                situacao_atual is not None
                and situacao_atual.situacao_atual == "Colaborador"
        )

        pessoa_vinculada.login_hoje = (
                pessoa_vinculada.user.last_login is not None
                and timezone.localtime(pessoa_vinculada.user.last_login).date() == hoje
        )

        if pessoa_vinculada.login_hoje:
            total_login_hoje += 1

    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "total_utilizadores": len(pessoas_vinculadas),
        "total_login_hoje": total_login_hoje,
        "hoje_menos_10_anos": hoje_menos_10_anos,
    }

    return render(
        request,
        "administracao/auditoria/login_utilizadores.html",
        context,
    )


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
def auditoria_grupos_utilizadores(request):
    grupo_id = request.GET.get("grupo")
    pesquisa_grupo = (request.GET.get("pesquisa_grupo") or "").strip()
    sem_grupo = request.GET.get("sem_grupo") == "1"

    filtro_conta_nao_administrativa = Q(
        user__pessoa_vinculada__conta_administrativa=False
    )

    filtro_colaborador = Q(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Colaborador"
    )

    filtro_restantes_utilizadores = (
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
            &
            (
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            )
            &
            (
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
                    Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")
            )
    )

    pessoas_vinculadas_base = PessoaVinculada.objects.filter(
        filtro_conta_nao_administrativa
        &
        (
                filtro_colaborador |
                filtro_restantes_utilizadores
        )
    ).select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
    ).prefetch_related(
        Prefetch("user__groups", queryset=Group.objects.order_by("name"))
    )

    grupos = Group.objects.all().order_by("name")

    grupos_resumo = []

    for grupo in grupos:
        grupos_resumo.append({
            "grupo": grupo,
            "total": pessoas_vinculadas_base.filter(user__groups=grupo).count(),
        })

    grupo_selecionado = None
    pessoas_vinculadas = pessoas_vinculadas_base

    if grupo_id:
        grupo_selecionado = get_object_or_404(Group, id=grupo_id)
        pessoas_vinculadas = pessoas_vinculadas.filter(
            user__groups=grupo_selecionado
        )

    elif sem_grupo:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            user__groups__isnull=True
        )

    elif pesquisa_grupo:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            user__groups__name__icontains=pesquisa_grupo
        )

    pessoas_vinculadas = pessoas_vinculadas.distinct().order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        "apelido_em_uso",
        "nome",
    )

    total_sem_grupo = pessoas_vinculadas_base.filter(
        user__groups__isnull=True
    ).count()

    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "grupos_resumo": grupos_resumo,
        "grupo_selecionado": grupo_selecionado,
        "pesquisa_grupo": pesquisa_grupo,
        "sem_grupo": sem_grupo,
        "total_base": pessoas_vinculadas_base.count(),
        "total_filtrado": pessoas_vinculadas.count(),
        "total_grupos": grupos.count(),
        "total_sem_grupo": total_sem_grupo,
    }

    return render(
        request,
        'administracao/grupos_utilizadores/grupos_utilizadores.html',
        context
    )


# INTEGRIDADE DAS TABELAS BASE DE DADOS

# Substituir apenas esta view, se ainda estiveres a usar o template antigo com users/user_last.
# Esta versão prepara os dados para o novo template premium.

from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import F
from django.shortcuts import render

from modulos.administracao.decorators import admin
from modulos.pessoas.vinculadas.models import (
    PessoaVinculada,
    PessoaVinculadaIdentificacao,
    PessoaVinculadaFoto,
    PessoaVinculadaFiliacao,
    PessoaVinculadaNaturalidade,
    PessoaVinculadaEstadoCivil,
    PessoaVinculadaResidencia,
    PessoaVinculadaContactos,
    PessoaVinculadaOutrosDados,
    PessoaVinculadaFormacaoAcademica,
    PessoaVinculadaColocacaoGeral,
    PessoaVinculadaCarreiraGeral,
    PessoaVinculadaCarreiraQualificacao,
    PessoaVinculadaServicoInternoUnidade,
    PessoaVinculadaServicoExterno,
    PessoaVinculadaTemaAplicacao,
    PessoaVinculadaGestaoContratual,
    PessoaVinculadaLembretes,
    PessoaVinculadaAlimentacaoDinheiro,
    PessoaVinculadaFuncoes,
    Reserva8,
    Reserva9,
    Reserva10,
)


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
def base_dados_integridade(request):
    user_last_id = User.objects.order_by('-id').values_list('id', flat=True).first()

    MODELS_INTEGRIDADE = [
        ("PESSOAS VINCULADAS", PessoaVinculada),
        ("IDENTIFICAÇÃO", PessoaVinculadaIdentificacao),
        ("FOTO", PessoaVinculadaFoto),
        ("FILIAÇÃO", PessoaVinculadaFiliacao),
        ("NATURALIDADE", PessoaVinculadaNaturalidade),
        ("ESTADO CIVIL", PessoaVinculadaEstadoCivil),
        ("RESIDÊNCIA", PessoaVinculadaResidencia),
        ("CONTACTOS", PessoaVinculadaContactos),
        ("OUTROS DADOS", PessoaVinculadaOutrosDados),
        ("FORMAÇÃO ACADÉMICA", PessoaVinculadaFormacaoAcademica),
        ("COLOCAÇÃO GERAL", PessoaVinculadaColocacaoGeral),
        ("CARREIRA GERAL", PessoaVinculadaCarreiraGeral),
        ("CARREIRA QUALIFICAÇÃO", PessoaVinculadaCarreiraQualificacao),
        ("SERVIÇO INTERNO UNIDADE", PessoaVinculadaServicoInternoUnidade),
        ("SERVIÇO EXTERNO", PessoaVinculadaServicoExterno),
        ("TEMA APLICAÇÃO", PessoaVinculadaTemaAplicacao),
        ("GESTÃO CONTRATUAL", PessoaVinculadaGestaoContratual),
        ("LEMBRETES", PessoaVinculadaLembretes),
        ("ALIMENTAÇÃO/DINHEIRO", PessoaVinculadaAlimentacaoDinheiro),
        ("FUNÇÕES", PessoaVinculadaFuncoes),
        ("RESERVA 8", Reserva8),
        ("RESERVA 9", Reserva9),
        ("RESERVA 10", Reserva10),
    ]

    verificacoes = []
    total_erros = 0

    for titulo, model in MODELS_INTEGRIDADE:
        erros = list(
            model.objects
            .exclude(id=F('user_id'))
            .select_related('user')
            .values(
                'id',
                'user_id',
                'user__username',
            )
        )

        erros_total = len(erros)

        verificacoes.append({
            'titulo': titulo,
            'tabela': model._meta.db_table,
            'total': model.objects.count(),
            'erros_total': erros_total,
            'estado': erros_total == 0,
            'erros': erros,
        })

        total_erros += erros_total

    context = {
        'user_last_id': user_last_id,
        'verificacoes': verificacoes,
        'total_erros': total_erros,
        'total_tabelas': len(verificacoes),
    }

    return render(
        request,
        'administracao/base_dados/integridade/integridade.html',
        context
    )


# Pessoas Não Vinculadas

@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_pessoas_nao_vinculadas, login_url='/acesso_negado/')
def pessoas_nao_vinculadas_lista(request):
    """
    Ordenação da lista de Pessoas Não Vinculadas:

    1. Primeiro pela situação geral temporária:
       - Militar
       - Civil
       - Sem situação geral no fim

    2. Depois pela ordem do posto/categoria civil:
       - PessoaNaoVinculada.posto_categoria_civil.ordem
       - Quem não tem posto/categoria civil vai para o fim dentro da sua situação geral

    3. Depois por ordem alfabética do nome.
    """
    lista = PessoaNaoVinculada.objects.all().select_related(
        "posto_categoria_civil",
        "pronome_tratamento",
    ).annotate(
        situacao_geral_ordem=Case(
            When(situacao_geral_temp="Militar", then=Value(0)),
            When(situacao_geral_temp="Civil", then=Value(1)),
            default=Value(2),
            output_field=IntegerField(),
        ),
        posto_categoria_civil_em_falta=Case(
            When(posto_categoria_civil__ordem__isnull=True, then=Value(1)),
            default=Value(0),
            output_field=IntegerField(),
        ),
    ).order_by(
        "situacao_geral_ordem",
        "posto_categoria_civil_em_falta",
        "posto_categoria_civil__ordem",
        "nome",
    )

    context = {
        "lista": lista,
    }

    return render(request,
                  'administracao/pessoas_nao_vinculadas/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_pessoas_nao_vinculadas, login_url='/acesso_negado/')
def pessoas_nao_vinculadas_adicionar(request):
    form = PessoaNaoVinculadaForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pessoa Não Vinculada adicionada com sucesso!')
        return HttpResponseRedirect(reverse("pessoas_nao_vinculadas_lista"))

    context = {
        "form": form,
    }

    return render(request, 'administracao/pessoas_nao_vinculadas/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_pessoas_nao_vinculadas, login_url='/acesso_negado/')
def pessoas_nao_vinculadas_editar(request, pk=None):
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk)
    form = PessoaNaoVinculadaForm(request.POST or None, request.FILES or None, instance=pessoa_nao_vinculada)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Pessoa Não Vinculada editada com sucesso!')
        return HttpResponseRedirect(reverse("pessoas_nao_vinculadas_lista"))

    context = {
        "form": form,
    }

    return render(request, 'administracao/pessoas_nao_vinculadas/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_pessoas_nao_vinculadas, login_url='/acesso_negado/')
def pessoas_nao_vinculadas_apagar(request, pk=None):
    pessoa_nao_vinculada = get_object_or_404(PessoaNaoVinculada, id=pk).delete()
    context = {
        'pessoa_nao_vinculada': pessoa_nao_vinculada,
    }
    return HttpResponseRedirect(reverse("pessoas_nao_vinculadas_lista"))


@login_required(login_url="/login/")
@user_passes_test(admin, login_url='/acesso_negado/')
def teste(request):
    lista = PessoaNaoVinculada.objects.all()

    context = {
        "lista": lista,
    }

    return render(request,
                  'administracao/teste/tabela_tfoot_thead_1coluna_fixa.html', context)
