"""Gestão de catálogos da Secção de Pessoal, sem os catálogos gerais."""
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from modulos.administracao.catalogos import (
    criar_formulario_catalogo, obter_catalogo, preparar_queryset, valor_catalogo,
)
from modulos.gestao.decorators import admin_em_secpes_pessoal

def _obter_catalogo_ou_404(slug):
    config = obter_catalogo(slug)
    if config is None or config.grupo == "Geral":
        raise Http404("Catálogo não encontrado.")
    return config


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_GET
def em_secpes_administracao_catalogo_lista(request, slug):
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
                "em_secpes_administracao_catalogo_editar",
                kwargs={"slug": config.slug, "pk": objeto.pk},
            ),
            "eliminar_url": reverse(
                "em_secpes_administracao_catalogo_eliminar",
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
            "em_secpes_administracao_catalogo_criar",
            kwargs={"slug": config.slug},
        ),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_http_methods(["GET", "POST"])
def em_secpes_administracao_catalogo_formulario(request, slug, pk=None):
    config = _obter_catalogo_ou_404(slug)
    if slug == 'cursos':
        from modulos.gestao.v_views.views_em_secpes import em_secpes_administracao_dados_aplicacao_cursos_formulario
        return em_secpes_administracao_dados_aplicacao_cursos_formulario(request, pk=pk)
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
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_POST
def em_secpes_administracao_catalogo_eliminar(request, slug, pk):
    config = _obter_catalogo_ou_404(slug)
    if slug == 'cursos':
        from modulos.gestao.v_views.views_em_secpes import em_secpes_administracao_dados_aplicacao_cursos_eliminar
        return em_secpes_administracao_dados_aplicacao_cursos_eliminar(request, pk=pk)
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


