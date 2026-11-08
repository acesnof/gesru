from modulos.gestao.detalhe_pessoa import contexto_detalhe_pessoa
from modulos.administracao.views.views_ficha_individual import resposta_ficha_individual
from django.views.decorators.http import require_GET
from django.contrib import messages
from modulos.gestao.listas_utilizadores import pesquisar_utilizadores, resposta_lista_ajax
from modulos.pessoas.vinculadas.ordenacao import ordenar_pessoas_por_situacao
from django.http import HttpResponseRedirect
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from modulos.qop.models import QOPCargoPostoPessoal
from django.db.models import F, Max
from datetime import timedelta
from django.utils.html import format_html
from django.db.models import Value, CharField
from django.db.models.functions import Concat
from django.utils.html import strip_tags
from datetime import time
from modulos.gestao.models import PessoaVinculada
from collections import defaultdict
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.utils import *
from modulos.gestao.models import (PessoaVinculadaFormacaoAcademica, EstatutoTrabalhadorEstudante, EstatutoTrabalhadorEstudanteAtribuicaoDias)
from modulos.gestao.forms import EstatutoDisciplinaForm, EstatutoDiaForm
from django.http import JsonResponse, HttpResponseRedirect
from django.template.loader import render_to_string
from django.urls import reverse
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.http import require_POST
from modulos.administracao.models import Cursos
from modulos.administracao.models import ArtigosPassaportes
from modulos.gestao.models import SeparadorLicencasSIG
from django.db import transaction
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models.deletion import Collector, ProtectedError
from modulos.administracao.catalogos import CATALOGOS, obter_catalogo, criar_formulario_catalogo, valor_catalogo


# INÍCIO
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes(request):
    return render(request, 'gestao/em/secpes/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_http_methods(["GET"])
def em_secpes_administracao_dados_aplicacao_cursos(request):
    if request.GET.get('ajax') == '1':
        config = obter_catalogo('cursos')
        cursos = Cursos.objects.order_by('nome', 'pk')
        pesquisa = request.GET.get('q', '').strip()
        if pesquisa:
            filtro = Q()
            for campo in config.campos_pesquisa:
                filtro |= Q(**{f'{campo}__icontains': pesquisa})
            cursos = cursos.filter(filtro)
        pagina = Paginator(cursos, 25).get_page(request.GET.get('pagina'))
        prefixo = 'em_secpes_administracao_dados_aplicacao_cursos'
        return JsonResponse({
            'slug': 'cursos', 'colunas': [label for _, label in config.colunas],
            'itens': [{
                'id': curso.pk, 'identificacao': str(curso),
                'celulas': [valor_catalogo(curso, campo) for campo, _ in config.colunas],
                'editar_url': reverse(prefixo + '_editar', kwargs={'pk': curso.pk}),
                'eliminar_url': reverse(prefixo + '_eliminar', kwargs={'pk': curso.pk}),
            } for curso in pagina],
            'criar_url': reverse(prefixo + '_criar'),
            'total': pagina.paginator.count, 'pagina': pagina.number,
            'total_paginas': pagina.paginator.num_pages,
            'tem_anterior': pagina.has_previous(), 'tem_seguinte': pagina.has_next(),
            'pagina_anterior': pagina.previous_page_number() if pagina.has_previous() else None,
            'pagina_seguinte': pagina.next_page_number() if pagina.has_next() else None,
            'inicio': pagina.start_index(), 'fim': pagina.end_index(),
        })
    catalogos = [{
        'slug': config.slug, 'grupo': config.grupo, 'titulo': config.titulo,
        'descricao': config.descricao, 'icone': config.icone, 'cor': config.cor,
        'total': config.model.objects.count(),
    } for config in CATALOGOS.values() if config.grupo != 'Geral']
    return render(request, 'gestao/em/secpes/pessoal/administracao/dados_aplicacao/index.html', {
        'catalogos_administracao': catalogos,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_http_methods(["GET", "POST"])
def em_secpes_administracao_dados_aplicacao_cursos_formulario(request, pk=None):
    config = obter_catalogo('cursos')
    curso = get_object_or_404(Cursos, pk=pk) if pk is not None else None
    formulario = criar_formulario_catalogo(
        config, request.POST if request.method == 'POST' else None, instance=curso,
    )
    formulario.fields['nome'].required = True
    if request.method == 'POST' and formulario.is_valid():
        with transaction.atomic():
            curso = formulario.save()
        return JsonResponse({'success': True, 'id': curso.pk, 'message':
            'Curso atualizado com sucesso.' if pk is not None else 'Curso criado com sucesso.'})
    return JsonResponse({
        'success': False,
        'html': render_to_string('administracao/catalogos/_formulario.html', {
            'formulario': formulario, 'config': config, 'objeto': curso,
        }, request=request),
        'titulo': 'Editar curso' if pk is not None else 'Novo curso',
        'submit_label': 'Guardar alterações' if pk is not None else 'Criar curso',
    }, status=422 if request.method == 'POST' else 200)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_POST
def em_secpes_administracao_dados_aplicacao_cursos_eliminar(request, pk):
    try:
        with transaction.atomic():
            curso = get_object_or_404(Cursos.objects.select_for_update(), pk=pk)
            collector = Collector(using=curso._state.db)
            collector.collect([curso])
            if (any(model is not Cursos and objetos for model, objetos in collector.data.items())
                    or any(queryset.exists() for queryset in collector.fast_deletes)
                    or collector.field_updates):
                return JsonResponse({'success': False, 'message':
                    'Este curso está em utilização e não pode ser eliminado.'}, status=409)
            curso.delete()
    except (ProtectedError, IntegrityError):
        return JsonResponse({'success': False, 'message':
            'Este curso está em utilização e não pode ser eliminado.'}, status=409)
    return JsonResponse({'success': True, 'message': 'Curso eliminado com sucesso.'})


# SECRETARIA


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_pessoas_vinculadas_mod16(request, pk=None):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    funcao_organica = QOPCargoPostoPessoal.objects.filter(pessoa_vinculada_id=pk, tipo_funcao_organica="Primária")
    check_funcao = funcao_organica.count() > 0

    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "funcao_organica": funcao_organica,
        "check_funcao": check_funcao,
    }
    return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/documentos/modelo16.html', context)


# UTILIZADORES
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_lista(request):
    nr_militares_civis_ativos = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True))).count()

    nr_militares_civis_adidos = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True))).count()

    nr_militares_civis_adidos_futuros = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True))).count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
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
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Colaborador") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True)
        )
    ).select_related(
        'user',
        'user__pessoa_vinculada_identificacao',
        'user__pessoa_vinculada_identificacao__situacao_atual',
        'user__pessoa_vinculada_identificacao__situacao_geral',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__categoria_militar',
        'user__pessoa_vinculada_identificacao__subcategoria_militar',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_colocacao',
        'user__pessoa_vinculada_colocacao__subunidade',
        'user__pessoa_vinculada_carreira_qualificacao',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
    )

    pesquisa = request.GET.get('q', '').strip()
    pessoas_vinculadas = ordenar_pessoas_por_situacao(pesquisar_utilizadores(pessoas_vinculadas, pesquisa))

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'pesquisa_rapida': pesquisa, 'total_filtrado': pessoas_vinculadas.count(),
        'nr_militares_civis_ativos': nr_militares_civis_ativos,
        'nr_militares_civis_adidos': nr_militares_civis_adidos,
        'nr_militares_civis_adidos_futuros': nr_militares_civis_adidos_futuros,
    }
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return resposta_lista_ajax(request, context)
    return render(request, 'gestao/em/secpes/pessoal/administracao/utilizadores/lista.html', context)


# UTILIZADORES

import json
from decimal import Decimal

from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.http import require_POST


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_administracao_utilizadores_lista_antiguidades(request):
    subunidades_validas = [
        "CCS",
        "CompGE",
        "BTm/CCS",
        "BTm/CTm",
        "BTm/CTmAp",
    ]

    situacoes_visiveis = [
        "Ativo",
    ]

    base_qs = (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_validas,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=situacoes_visiveis,
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_identificacao__situacao_geral",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        )
    )

    nr_militares_civis_ativos = base_qs.filter(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__iexact="Ativo"
    ).count()

    nr_militares_civis_adidos = base_qs.filter(
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
            "Adido",
            "Adido Permanente",
            "Soldado Recruta",
        ]
    ).count()

    nr_militares_civis_adidos_futuros = (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=True,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
                "Adido",
                "Adido Permanente",
                "Soldado Recruta",
            ],
        )
        .count()
    )

    pessoas_vinculadas = base_qs.order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
        "user__username",
    )

    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "nr_militares_civis_ativos": nr_militares_civis_ativos,
        "nr_militares_civis_adidos": nr_militares_civis_adidos,
        "nr_militares_civis_adidos_futuros": nr_militares_civis_adidos_futuros,
    }

    return render(
        request,
        "gestao/em/secpes/pessoal/administracao/utilizadores/lista_antiguidades.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_POST
def em_secpes_pessoal_administracao_utilizadores_lista_antiguidades_validar_ajax(request):
    try:
        dados = json.loads(request.body.decode("utf-8"))
        ordem_ids = dados.get("ordem", [])

        if not isinstance(ordem_ids, list):
            return JsonResponse({
                "success": False,
                "message": "Dados inválidos."
            }, status=400)

        ordem_ids = [int(pk) for pk in ordem_ids]

    except Exception:
        return JsonResponse({
            "success": False,
            "message": "Não foi possível ler a nova ordem."
        }, status=400)

    subunidades_validas = [
        "CCS",
        "CompGE",
        "BTm/CCS",
        "BTm/CTm",
        "BTm/CTmAp",
    ]

    pessoas_qs = (
        PessoaVinculada.objects
        .filter(
            id__in=ordem_ids,
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_validas,
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_atual",
        )
    )

    pessoas_por_id = {
        pessoa.id: pessoa
        for pessoa in pessoas_qs
    }

    codigo_ativo = Decimal("1.000")
    incremento = Decimal("1.000")

    atualizados = []

    with transaction.atomic():
        for pessoa_id in ordem_ids:
            pessoa = pessoas_por_id.get(pessoa_id)

            if not pessoa:
                continue

            identificacao = getattr(pessoa.user, "pessoa_vinculada_identificacao", None)

            if not identificacao:
                continue

            situacao_atual = ""
            if identificacao.situacao_atual:
                situacao_atual = identificacao.situacao_atual.situacao_atual or ""

            if situacao_atual.strip().lower() == "ativo":
                novo_codigo = codigo_ativo
                codigo_ativo += incremento
            else:
                novo_codigo = Decimal("999.000")

            identificacao.codigo_antiguidade_relativa = novo_codigo
            identificacao.save(update_fields=["codigo_antiguidade_relativa"])

            atualizados.append({
                "id": pessoa.id,
                "codigo": f"{novo_codigo:.3f}",
            })

    return JsonResponse({
        "success": True,
        "message": "Lista de antiguidades atualizada com sucesso.",
        "atualizados": atualizados,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_lista_guarnicao_colocacao(request):
    nr_militares_civis_ativos = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True))).count()

    nr_militares_civis_ativos_sem_guarnicao_atribuida = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        ~Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True)) &
        Q(user__pessoa_vinculada_colocacao__gmp__isnull=True) &
        Q(user__pessoa_vinculada_colocacao__agps__isnull=True)).count()

    nr_militares_civis_adidos = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True))).count()

    nr_militares_civis_adidos_futuros = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True))).count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") |
         Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True)))

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'nr_militares_civis_ativos': nr_militares_civis_ativos,
        'nr_militares_civis_adidos': nr_militares_civis_adidos,
        'nr_militares_civis_adidos_futuros': nr_militares_civis_adidos_futuros,
        'nr_militares_civis_ativos_sem_guarnicao_atribuida': nr_militares_civis_ativos_sem_guarnicao_atribuida,
    }
    return render(request, 'gestao/em/secpes/pessoal/administracao/utilizadores/guarnicao_colocacao.html', context)


from django.db.models import F, Q
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_lista_global(request):
    lista_global = 1
    get_nome = request.GET.get('get_nome', '').strip()
    get_nim = request.GET.get('get_nim', '').strip()

    # 🔹 Base QuerySet: todas as pessoas exceto contas administrativas
    pesquisa = request.GET.get('q', '').strip()
    base_queryset = pesquisar_utilizadores(PessoaVinculada.objects.filter(conta_administrativa=False), pesquisa)

    # 🔹 Filtros de pesquisa
    if get_nim:
        base_queryset = base_queryset.filter(user__username__icontains=get_nim)
    if get_nome:
        base_queryset = base_queryset.filter(nome__icontains=get_nome)

    # 🔹 Ordenação hierárquica: Posto/Categoria Civil (ordem) → Data de antiguidade
    pessoas_vinculadas = base_queryset.order_by(
        F('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem').asc(nulls_last=True),
        'nome', 'pk',
    )

    # 🔹 Contagens e paginação
    total_pessoas_vinculadas = PessoaVinculada.objects.filter(conta_administrativa=False).count()
    nr_pessoas_vinculadas = pessoas_vinculadas.count()

    paginator = Paginator(pessoas_vinculadas, 500)
    page = request.GET.get('page', 1)
    try:
        pessoas = paginator.page(page)
    except (PageNotAnInteger, EmptyPage):
        pessoas = paginator.page(1)

    context = {
        'lista_global': lista_global,
        'pessoas': pessoas,
        'pessoas_vinculadas': pessoas.object_list,
        'pesquisa_rapida': pesquisa, 'total_filtrado': nr_pessoas_vinculadas,
        'nr_pessoas_vinculadas': nr_pessoas_vinculadas,
        'total_pessoas_vinculadas': total_pessoas_vinculadas,
        'pesquisa_nim': get_nim or None,
        'pesquisa_nome': get_nome or None,
    }
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return resposta_lista_ajax(request, context)
    return render(request, 'gestao/em/secpes/pessoal/administracao/utilizadores/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_adicionar(request):
    context = {}

    last_id = User.objects.latest('id')
    last_id_m1 = last_id.id + 1

    if request.method == 'POST':
        form = UserForm(request.POST)
        context['titulo'] = 'Adicionar Conta'
        context['form'] = form

        if form.is_valid():
            form.save()
            messages.success(request, 'Pessoa vinculada adicionada com sucesso!')

            return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_dados_biograficos_geral_editar", kwargs={'pk': last_id_m1}))
        else:
            return render(request, 'gestao/em/secpes/pessoal/administracao/utilizadores/adicionar.html', context)

    else:
        form = UserForm()
        context['form'] = form
        return render(request, 'gestao/em/secpes/pessoal/administracao/utilizadores/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaForm(request.POST, instance=pessoa_vinculada_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados biográficos gerais editados com sucesso!')
            return HttpResponseRedirect(
                reverse("em_secpes_pessoal_administracao_utilizadores_dados_biograficos_identificacao_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada_geral,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                      context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_identificacao_editar(request, pk=None):
    """
    Edita os elementos de identificação de uma PessoaVinculada.

    Correção importante no modal da Lista de Antiguidades:
    - a própria pessoa em edição é excluída da queryset lista_antiguidades;
    - assim, no modal aparece apenas a linha amarela dessa pessoa;
    - evita duplicação: linha normal + linha amarela.
    """
    template = "gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/identificacao/editar.html"

    utilizador = get_object_or_404(User, id=pk)

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        ),
        id=pk
    )

    pessoa_vinculada_identificacao = get_object_or_404(
        PessoaVinculadaIdentificacao.objects.select_related(
            "situacao_atual",
            "posto_categoria_civil",
        ),
        id=pk
    )

    numero_ordem_mais_alto = (
        PessoaVinculadaIdentificacao.objects
        .filter(situacao_atual__situacao_atual__iexact="Ativo")
        .aggregate(Max("numero_ordem"))
    )

    lista_numeros_ordem = (
        PessoaVinculadaIdentificacao.objects
        .filter(
            situacao_atual__situacao_atual__iexact="Ativo",
            numero_ordem__isnull=False,
        )
        .order_by("numero_ordem")
    )

    feriados_anuais = FeriadosGlobal.objects.all()

    subunidades_validas = [
        "CCS",
        "CompGE",
        "BTm/CCS",
        "BTm/CTm",
        "BTm/CTmAp",
    ]

    lista_antiguidades = (
        PessoaVinculada.objects
        .filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_validas,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__iexact="Ativo",
        )
        .filter(
            Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) |
            Q(user__pessoa_vinculada_identificacao__em_formacao=False)
        )
        # Exclui SEMPRE a pessoa que está a ser editada.
        # Uso os dois campos para ser robusto, porque neste projeto muitas vezes id == user_id.
        .exclude(
            Q(id=pk) |
            Q(user_id=pk)
        )
        .exclude(
            user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa__isnull=True
        )
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
        )
        .order_by(
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
        )
    )

    if request.method == "POST":
        form = PessoaVinculadaIdentificacaoSecPesForm(
            request.POST,
            instance=pessoa_vinculada_identificacao
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Elementos de identificação editados com sucesso!")
            return HttpResponseRedirect(
                reverse(
                    "em_secpes_pessoal_administracao_utilizadores_naturalidade_editar",
                    kwargs={"pk": pk}
                )
            )
    else:
        form = PessoaVinculadaIdentificacaoSecPesForm(
            instance=pessoa_vinculada_identificacao
        )

    context = {
        "user": utilizador,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_identificacao": pessoa_vinculada_identificacao,
        "form": form,
        "feriados_anuais": feriados_anuais,
        "numero_ordem_mais_alto": numero_ordem_mais_alto,
        "lista_numeros_ordem": lista_numeros_ordem,
        "lista_antiguidades": lista_antiguidades,
    }

    return render(request, template, context)


# Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_naturalidade_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_naturalidade = get_object_or_404(PessoaVinculadaNaturalidade, id=pk)
    form = PessoaVinculadaNaturalidadeForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_naturalidade)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Naturalidade editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_colocacao_geral_editar", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/naturalidade/editar.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_colocacao_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colocação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_dados_biograficos_residencia_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/geral/editar.html',
                      context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_residencia_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_residencia = get_object_or_404(PessoaVinculadaResidencia, id=pk)
    form = PessoaVinculadaResidenciaForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_residencia)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Residência editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_dados_biograficos_contactos_editar", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/residencia/editar.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_contactos_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_contactos = get_object_or_404(PessoaVinculadaContactos, id=pk)
    form = PessoaVinculadaContactosForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_contactos)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Contactos editados com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_dados_biograficos_formacao_academica_editar", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/contactos/editar.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_formacao_academica_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_formacao_academica = get_object_or_404(PessoaVinculadaFormacaoAcademica, id=pk)
    form = PessoaVinculadaFormacaoAcademicaForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_formacao_academica)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação Académica editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_dados_biograficos_outros_dados_editar", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/formacao_academica/editar.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_outros_dados_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_outros_dados = get_object_or_404(PessoaVinculadaOutrosDados, id=pk)
    form = PessoaVinculadaOutrosDadosForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_outros_dados)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação Académica editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_colocacao_gmp_agps_editar", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/outros_dados/editar.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_colocacao_gmp_agps_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_gmp_agps = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_gmp_agps)
        if form.is_valid():
            form.save()
            messages.success(request, 'Guarnição/Área editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_carreira_qualificacao_editar", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/gmp_agps/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_gmp_agps)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/gmp_agps/editar.html',
                      context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_carreira_qualificacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_carreira_qualificacao = get_object_or_404(PessoaVinculadaCarreiraQualificacao, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraQualificacaoForm(request.POST, instance=pessoa_vinculada_carreira_qualificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Qualificação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoal_administracao_utilizadores_lista"))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/qualificacao/editar.html',
                          context)
    else:
        form = PessoaVinculadaCarreiraQualificacaoForm(instance=pessoa_vinculada_carreira_qualificacao)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/qualificacao/editar.html',
                      context)


# SECRETARIA - PESSOAS VINCULADAS

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_ativas(request):
    # ▶️ usa timezone para garantir datetimes cientes de fuso
    now = timezone.localtime()  # datetime atual (com timezone)
    today = now.date()  # data de hoje (local)
    em_secpes_pessoal = 1

    pessoas = (
        PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False),
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões"),
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]),
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente", "Soldado Recruta"])
        )
        .select_related(
            'user',
            'genero',
            'user__pessoa_vinculada_foto',
            'user__pessoa_vinculada_identificacao',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_identificacao__situacao_atual',
            'user__pessoa_vinculada_identificacao__categoria_militar',
            'user__pessoa_vinculada_colocacao',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_carreira_qualificacao',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'user__pessoa_vinculada_carreira_qualificacao__area_funcional',
            'user__pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_qp',
            'user__pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_qp',
            'user__pessoa_vinculada_carreira_qualificacao__qualificacao_praca_qp',
            'user__pessoa_vinculada_carreira_qualificacao__qualificacao_oficial_rc_rv',
            'user__pessoa_vinculada_carreira_qualificacao__qualificacao_sargento_rc_rv',
            'user__pessoa_vinculada_carreira_qualificacao__qualificacao_praca_rc_rv',
        )
    )

    pessoas_info = []

    for pessoa in pessoas:
        user = pessoa.user
        identificacao = getattr(user, 'pessoa_vinculada_identificacao', None)
        colocacao = getattr(user, 'pessoa_vinculada_colocacao', None)
        foto_obj = getattr(user, 'pessoa_vinculada_foto', None)

        # Posto
        posto_obj = getattr(identificacao, 'posto_categoria_civil', None)
        posto_abrev = getattr(identificacao, 'posto_abreviatura', '') or ''
        posto_ordem = getattr(posto_obj, 'ordem', None)

        # FPS
        fps_obj = getattr(identificacao, 'forma_prestacao_servico', None)
        fps_abrev = getattr(fps_obj, 'abreviatura', '') or ''
        fps_ordem = getattr(fps_obj, 'ordem', None)

        # Subunidade
        subun_obj = getattr(colocacao, 'subunidade', None)
        subun_abrev = getattr(subun_obj, 'abreviatura_interna', '') or ''
        subun_ordem = getattr(subun_obj, 'ordem', None)

        # Situação Atual
        situacao_atual = getattr(getattr(identificacao, 'situacao_atual', None), 'situacao_atual', '') or ''

        # 🔁 Situação Diária ATIVA neste exato momento:
        #    data_hora_inicio <= now < data_hora_fim  (e não anulada)
        situacao_diaria = (
            PessoaVinculadaSituacaoDiariaIndividual.objects
            .filter(
                user=user,
                data_hora_inicio__lte=now,
                data_hora_fim__gt=now,
                anulado=False
            )
            .select_related('situacao_diaria')  # evita extra queries no template
            .order_by('-data_hora_inicio')
            .first()
        )

        # 🔹 Regra extra que já tinhas: se começar HOJE e for depois das 15h → não mostrar
        #    (mesmo que o now já tenha passado das 15h)
        if situacao_diaria and situacao_diaria.data_hora_inicio.date() == today:
            if situacao_diaria.data_hora_inicio.time() > time(15, 0):
                situacao_diaria = None

        # Carreira e Qualificação
        carreira_qualificacao = getattr(user, 'pessoa_vinculada_carreira_qualificacao', None)
        arma_servico_abrev = ''
        arma_servico_ordem = None
        qualificacao_str = ''

        categoria_militar = getattr(getattr(identificacao, 'categoria_militar', None), 'extenso', '') or ''
        forma_servico = fps_abrev

        if carreira_qualificacao:
            if forma_servico == "QP":
                arma = carreira_qualificacao.arma_servico
                if arma:
                    arma_servico_abrev = arma.abreviatura or ''
                    arma_servico_ordem = arma.ordem
            else:
                area = carreira_qualificacao.area_funcional
                if area:
                    arma_servico_abrev = area.abreviatura or ''
                    arma_servico_ordem = area.ordem

            # Qualificação
            if forma_servico == "QP":
                if categoria_militar == "Oficial":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_oficial_qp, 'abreviatura', '')
                elif categoria_militar == "Sargento":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_sargento_qp, 'abreviatura', '')
                elif categoria_militar == "Praça":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_praca_qp, 'abreviatura', '')
            elif forma_servico in ["RCE", "RC", "RV"]:
                if categoria_militar == "Oficial":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_oficial_rc_rv, 'abreviatura', '')
                elif categoria_militar == "Sargento":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_sargento_rc_rv, 'abreviatura', '')
                elif categoria_militar == "Praça":
                    qualificacao_str = getattr(carreira_qualificacao.qualificacao_praca_rc_rv, 'abreviatura', '')

        # Funções / Impedimentos
        funcoes_qs = (
            PessoaVinculadaImpedimentoFuncaoCargo.objects
            .filter(user=user, funcao__isnull=False)
            .select_related('funcao__dependencia')
            .order_by('funcao__ordem')
        )

        funcoes_html = funcoes_qs.annotate(
            funcao_dependencia=Concat(
                Value('<strong>'),
                'funcao__nome',
                Value('</strong> - '),
                'funcao__dependencia__nome',
                output_field=CharField()
            )
        ).values_list('funcao_dependencia', flat=True)

        funcoes_listadas = "<br> ".join(funcoes_html) if funcoes_html else ""
        funcao_ordem = funcoes_qs.first().funcao.ordem if funcoes_qs.exists() else None

        pessoas_info.append({
            'foto': getattr(foto_obj, 'foto', None),
            'id': user.id,
            'nim': user.username,
            'posto': posto_abrev,
            'posto_ordem': posto_ordem,
            'nome': pessoa.nome,
            'genero': {'masculino': 'M', 'feminino': 'F', 'femenino': 'F'}.get(
                (getattr(pessoa.genero, 'extenso', '') or '').strip().casefold(), ''),
            'fps': fps_abrev,
            'fps_ordem': fps_ordem,
            'subun': subun_abrev,
            'subun_ordem': subun_ordem,
            'situacao_atual': situacao_atual,
            'situacao_diaria': situacao_diaria,  # ✅ só vem se estiver ativa AGORA
            'user': user,
            'funcoes': funcoes_listadas,
            'funcoes_plain': [strip_tags(f) for f in funcoes_html],
            'funcao_ordem': funcao_ordem,
            'arma_servico': arma_servico_abrev,
            'arma_servico_ordem': arma_servico_ordem,
            'qualificacao': qualificacao_str,
        })

    return render(request, 'gestao/comum/pessoas_vinculadas/lista.html', {
        'pessoas_info': pessoas_info,
        'em_secpes_pessoal': em_secpes_pessoal,
        'colunas_filtro': range(11),
    })


# Pessoas Vinculadas - Adidos - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_adidos(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
        |
        Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
    )
    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/adidos/lista.html', context)


# Pessoas Vinculadas - Alterar Password
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_alterar_password(request, pk=None):
    context = {}
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['user'] = get_object_or_404(User, id=pk)
    user = get_object_or_404(User, id=pk)
    if request.method == 'POST':
        form = ChangePasswordForm(request.POST, instance=user)
        context['form'] = form
        if form.is_valid():
            form.save()
            messages.success(request, 'Password alterada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_ativas"))
        else:
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/alterar_password.html',
                          context)
    else:
        form = ChangePasswordForm(instance=user)
        context['form'] = form
        return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/alterar_password.html',
                      context)


# Pessoas Vinculadas - Detalhe
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_detalhe(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context.update(contexto_detalhe_pessoa(context['pessoa_vinculada'], request.user, 'em_secpes_pessoa_ficha_individual'))

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/detalhe.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_GET
def em_secpes_pessoa_ficha_individual(request, pk):
    pessoa = get_object_or_404(PessoaVinculada.objects.select_related('user'), pk=pk)
    return resposta_ficha_individual(request, pessoa)


# Pessoas Vinculadas - Dados Biográficos - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/geral/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaForm(request.POST, instance=pessoa_vinculada_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados biográficos gerais editados com sucesso!')
            return HttpResponseRedirect(
                reverse("em_secpes_dados_biograficos_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada_geral,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/geral/editar.html',
                      context)


# Pessoas Vinculadas - Dados Biográficos - Elementos de Identificação

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_identificacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/identificacao/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Elementos de Identificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_dados_biograficos_identificacao_editar(request, pk=None):
    template = "gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/identificacao/editar.html"

    utilizador = get_object_or_404(User, id=pk)

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        ),
        id=pk
    )

    pessoa_vinculada_identificacao = get_object_or_404(
        PessoaVinculadaIdentificacao.objects.select_related(
            "situacao_atual",
            "posto_categoria_civil",
        ),
        id=pk
    )

    numero_ordem_mais_alto = (
        PessoaVinculadaIdentificacao.objects
        .filter(situacao_atual__situacao_atual__iexact="Ativo")
        .aggregate(Max("numero_ordem"))
    )

    lista_numeros_ordem = (
        PessoaVinculadaIdentificacao.objects
        .filter(
            situacao_atual__situacao_atual__iexact="Ativo",
            numero_ordem__isnull=False,
        )
        .order_by("numero_ordem")
    )

    feriados_anuais = FeriadosGlobal.objects.all()

    subunidades_validas = [
        "CCS",
        "CompGE",
        "BTm/CCS",
        "BTm/CTm",
        "BTm/CTmAp",
    ]

    lista_antiguidades = (
        PessoaVinculada.objects
        .filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_validas,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__iexact="Ativo",
        )
        .filter(
            Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) |
            Q(user__pessoa_vinculada_identificacao__em_formacao=False)
        )
        .exclude(
            Q(id=pk) |
            Q(user_id=pk)
        )
        .exclude(
            user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa__isnull=True
        )
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        )
        .order_by(
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
            "user__username",
        )
    )

    if request.method == "POST":
        form = PessoaVinculadaIdentificacaoSecPesForm(
            request.POST,
            instance=pessoa_vinculada_identificacao
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Elementos de identificação editados com sucesso!")
            return HttpResponseRedirect(
                reverse(
                    "em_secpes_dados_biograficos_identificacao",
                    kwargs={"pk": pk}
                )
            )
    else:
        form = PessoaVinculadaIdentificacaoSecPesForm(
            instance=pessoa_vinculada_identificacao
        )

    context = {
        "user": utilizador,
        "pessoa_vinculada": pessoa_vinculada,
        "pessoa_vinculada_identificacao": pessoa_vinculada_identificacao,
        "form": form,
        "feriados_anuais": feriados_anuais,
        "numero_ordem_mais_alto": numero_ordem_mais_alto,
        "lista_numeros_ordem": lista_numeros_ordem,
        "lista_antiguidades": lista_antiguidades,
    }

    return render(request, template, context)


# Pessoas Vinculadas - Dados Biográficos - Foto

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_foto(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/foto/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Foto - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_foto_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_foto = get_object_or_404(PessoaVinculadaFoto, id=pk)
    form = PessoaVinculadaFotoForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_foto)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Foto editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_foto", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/foto/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Filiação

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_filiacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/filiacao/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Filiação - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_filiacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_filiacao = get_object_or_404(PessoaVinculadaFiliacao, id=pk)
    form = PessoaVinculadaFiliacaoForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_filiacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Filiação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_filiacao", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/filiacao/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Naturalidade

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_naturalidade(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/naturalidade/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_naturalidade_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_naturalidade = get_object_or_404(PessoaVinculadaNaturalidade, id=pk)
    form = PessoaVinculadaNaturalidadeForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_naturalidade)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Naturalidade editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_naturalidade", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/naturalidade/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Estado Civil

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_estado_civil(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/estado_civil/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Estado Civil - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_estado_civil_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_estado_civil = get_object_or_404(PessoaVinculadaEstadoCivil, id=pk)
    form = PessoaVinculadaEstadoCivilForm(request.POST or None, request.FILES or None,
                                          instance=pessoa_vinculada_estado_civil)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Estado Civil editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_estado_civil", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/estado_civil/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_descendentes(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)
    context['pessoa_vinculada_descendentes'] = PessoaVinculadaDescendentes.objects.filter(user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/descendentes/lista.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_descendentes_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaDescendentesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Descendente adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_descendentes", kwargs={'pk': pk}))
    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "user": user,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/descendentes/adicionar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_descendentes_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_descendentes = get_object_or_404(PessoaVinculadaDescendentes, id=pkk)
    form = PessoaVinculadaDescendentesForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_descendentes)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Descendente editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_descendentes", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/descendentes/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_descendentes_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_descendente = get_object_or_404(PessoaVinculadaDescendentes, id=pkk)

    if request.method == 'POST':
        pessoa_vinculada_descendente.delete()
        messages.success(request, 'Descendente apagado com sucesso!')

        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_descendentes", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "pessoa_vinculada": pessoa_vinculada,
            "pessoa_vinculada_descendente": pessoa_vinculada_descendente,
        }
    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/descendentes/apagar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Residência
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_residencia(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/residencia/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Residência - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_residencia_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_residencia = get_object_or_404(PessoaVinculadaResidencia, id=pk)
    form = PessoaVinculadaResidenciaForm(request.POST or None, request.FILES or None,
                                         instance=pessoa_vinculada_residencia)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Residência editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_residencia", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/residencia/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Contactos
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_contactos(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/contactos/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Contactos - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_contactos_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_contactos = get_object_or_404(PessoaVinculadaContactos, id=pk)
    form = PessoaVinculadaContactosForm(request.POST or None, request.FILES or None,
                                        instance=pessoa_vinculada_contactos)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Contactos editados com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_contactos", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/contactos/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Outros Dados
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_outros_dados(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/outros_dados/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Outros Dados - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_outros_dados_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_outros_dados = get_object_or_404(PessoaVinculadaOutrosDados, id=pk)
    form = PessoaVinculadaOutrosDadosForm(request.POST or None, request.FILES or None,
                                          instance=pessoa_vinculada_outros_dados)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Outros dados editados com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_outros_dados", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/outros_dados/editar.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Formação Académica
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_formacao_academica(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/formacao_academica/index.html',
                  context)


# Pessoas Vinculadas - Dados Biográficos - Formação Académica - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_formacao_academica_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_outros_dados = get_object_or_404(PessoaVinculadaFormacaoAcademica, id=pk)
    form = PessoaVinculadaFormacaoAcademicaForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_outros_dados)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação Académica editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_formacao_academica", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/dados_biograficos/formacao_academica/editar.html',
                  context)


# Pessoas Vinculadas - Colocação - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_colocacao_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/geral/index.html',
                  context)


# Pessoas Vinculadas - Colocação - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_colocacao_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colocação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_colocacao_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/geral/editar.html',
                      context)


# Pessoas Vinculadas - Colocação - GMP ou AGPS

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_colocacao_gmp_agps(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/gmp_agps/index.html',
                  context)


# Pessoas Vinculadas - Colocação - GMP ou AGPS - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_colocacao_gmp_agps_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Guarnição/Área editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_colocacao_gmp_agps", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/gmp_agps/editar.html',
                          context)
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/colocacao/gmp_agps/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Geral

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_geral(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/geral/index.html',
                  context)


# Pessoas Vinculadas - Carreira - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_carreira_geral = get_object_or_404(PessoaVinculadaCarreiraGeral, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraGeralForm(request.POST, instance=pessoa_vinculada_carreira_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos gerais da carreira editados com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_carreira_geral", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/geral/editar.html',
                          context)
    else:
        form = PessoaVinculadaCarreiraGeralForm(instance=pessoa_vinculada_carreira_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/geral/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Qualificação

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_qualificacao(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/qualificacao/index.html',
                  context)


# Pessoas Vinculadas - Carreira - Qualificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_qualificacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    pessoa_vinculada_carreira_qualificacao = get_object_or_404(PessoaVinculadaCarreiraQualificacao, id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraQualificacaoForm(request.POST, instance=pessoa_vinculada_carreira_qualificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Qualificação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_carreira_qualificacao", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/qualificacao/editar.html',
                          context)
    else:
        form = PessoaVinculadaCarreiraQualificacaoForm(instance=pessoa_vinculada_carreira_qualificacao)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/qualificacao/editar.html',
                      context)


# Pessoas Vinculadas - Carreira - Cursos

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_cursos(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['carreira_cursos'] = PessoaVinculadaCarreiraCursos.objects.filter(user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/cursos/lista.html',
                  context)


# Pessoas Vinculadas - Carreira - Cursos - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_cursos_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_cursos = PessoaVinculadaCarreiraCursos.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraCursosForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_carreira_cursos", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "carreira_cursos": carreira_cursos,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/cursos/adicionar.html', context)


# Pessoas Vinculadas - Carreira - Cursos - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_cursos_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    carreira_cursos = get_object_or_404(PessoaVinculadaCarreiraCursos, id=pkk)
    form = PessoaVinculadaCarreiraCursosForm(request.POST or None, request.FILES or None, instance=carreira_cursos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_carreira_cursos", kwargs={'pk': pk}))

    context = {
        "user": user,
        "carreira_cursos": carreira_cursos,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/cursos/editar.html', context)


# Pessoas Vinculadas - Carreira - Cursos - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_cursos_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    carreira_cursos = get_object_or_404(PessoaVinculadaCarreiraCursos, id=pkk)

    if request.method == 'POST':
        carreira_cursos.delete()
        messages.success(request, 'Curso apagado com sucesso!')

        return HttpResponseRedirect(reverse("em_secpes_carreira_cursos", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "carreira_cursos": carreira_cursos,
        }

    return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/cursos/apagar.html', context)


# Pessoas Vinculadas - Carreira - Certificacoes

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_certificacoes(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, id=pk)
    context['carreira_certificacoes'] = PessoaVinculadaCarreiraCertificacoes.objects.filter(user_id=pk)

    return render(request,
                  'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/certificacoes/lista.html',
                  context)


# Pessoas Vinculadas - Carreira - Certificacoes - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_certificacoes_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_certificacoes = PessoaVinculadaCarreiraCertificacoes.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_carreira_certificacoes", kwargs={'pk': pk}))

    context = {
        "user": user,
        'pessoa_vinculada': pessoa_vinculada,
        "form": form,
        "carreira_certificacoes": carreira_certificacoes,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/certificacoes/adicionar.html', context)


# Pessoas Vinculadas - Carreira - Certificacoes - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_certificacoes_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    carreira_certificacoes = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, id=pkk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, instance=carreira_certificacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Certificação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_carreira_certificacoes", kwargs={'pk': pk}))

    context = {
        "user": user,
        "carreira_certificacoes": carreira_certificacoes,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/certificacoes/editar.html', context)


# Pessoas Vinculadas - Carreira - Certificacoes - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_certificacoes_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    carreira_certificacoes = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, id=pkk)

    if request.method == 'POST':
        carreira_certificacoes.delete()
        messages.success(request, 'Certificação apagada com sucesso!')

        return HttpResponseRedirect(reverse("em_secpes_carreira_certificacoes", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "carreira_certificacoes": carreira_certificacoes,
        }

    return render(request, 'gestao/em/secpes/pessoal/pessoas_vinculadas/carreira/certificacoes/apagar.html', context)


# Pessoas Vinculadas - Carreira - Justiça e Disciplina
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import JsonResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.template.loader import render_to_string
from django.views.decorators.http import require_http_methods
from django.db.models import Q

from modulos.gestao.models import (
    PessoaVinculada,
    PessoaVinculadaCarreiraJDLouvores,
    PessoaVinculadaCarreiraJDCondecoracoes,
    FeriadosGlobal,
)

from modulos.gestao.forms import (
    PessoaVinculadaCarreiraJDLouvoresForm,
    PessoaVinculadaCarreiraJDCondecoracoesForm,
)
from modulos.gestao.utils import construir_contexto_carreira_jd, analisar_texto_louvor_jd


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _render_modal_jd(request, template, context):
    html = render_to_string(template, context, request=request)
    return JsonResponse({
        "success": False,
        "html": html,
    })


def _json_sucesso_jd(mensagem):
    return JsonResponse({
        "success": True,
        "message": mensagem,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_carreira_justica_disciplina(request, pk=None):
    context = construir_contexto_carreira_jd(pk)

    return render(
        request,
        "gestao/comum/pessoas_vinculadas/carreira/justica_disciplina/louvores_condecoracoes.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_http_methods(["GET", "POST"])
def em_secpes_carreira_jd_louvores_adicionar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=user)

    form = PessoaVinculadaCarreiraJDLouvoresForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": pk}
    )

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user = user
            instance.save()

            if _is_ajax(request):
                return _json_sucesso_jd("Louvor adicionado com sucesso!")

            messages.success(request, "Louvor adicionado com sucesso!")
            return HttpResponseRedirect(
                reverse("em_secpes_carreira_justica_disciplina", kwargs={"pk": pk})
            )

    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "tipo_form": "louvor",
        "modo": "adicionar",
        "titulo_modal": "Adicionar Louvor",
        "form_action": reverse("em_secpes_carreira_jd_louvores_adicionar", kwargs={"pk": pk}),
        "url_analise_louvor": reverse(
            "em_secpes_carreira_jd_louvores_analisar_ajax",
            kwargs={"pk": pk}
        ),
        "feriados_anuais": FeriadosGlobal.objects.all(),
    }

    return _render_modal_jd(
        request,
        "gestao/comum/pessoas_vinculadas/carreira/justica_disciplina/modal_louvor_condecoracao_form.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_http_methods(["GET", "POST"])
def em_secpes_carreira_jd_louvores_editar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=user)
    louvor = get_object_or_404(
        PessoaVinculadaCarreiraJDLouvores,
        user=user,
        id=pkk
    )

    form = PessoaVinculadaCarreiraJDLouvoresForm(
        request.POST or None,
        request.FILES or None,
        instance=louvor
    )

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user = user
            instance.save()

            if _is_ajax(request):
                return _json_sucesso_jd("Louvor editado com sucesso!")

            messages.success(request, "Louvor editado com sucesso!")
            return HttpResponseRedirect(
                reverse("em_secpes_carreira_justica_disciplina", kwargs={"pk": pk})
            )

    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "louvor": louvor,
        "form": form,
        "tipo_form": "louvor",
        "modo": "editar",
        "titulo_modal": "Editar Louvor",
        "form_action": reverse(
            "em_secpes_carreira_jd_louvores_editar",
            kwargs={"pk": pk, "pkk": pkk}
        ),
        "url_analise_louvor": reverse(
            "em_secpes_carreira_jd_louvores_analisar_ajax",
            kwargs={"pk": pk}
        ),
        "feriados_anuais": FeriadosGlobal.objects.all(),
    }

    return _render_modal_jd(
        request,
        "gestao/comum/pessoas_vinculadas/carreira/justica_disciplina/modal_louvor_condecoracao_form.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_http_methods(["POST"])
def em_secpes_carreira_jd_louvores_apagar(request, pk=None, pkk=None):
    louvor = get_object_or_404(
        PessoaVinculadaCarreiraJDLouvores,
        user_id=pk,
        id=pkk
    )
    louvor.delete()

    if _is_ajax(request):
        return _json_sucesso_jd("Louvor apagado com sucesso!")

    messages.success(request, "Louvor apagado com sucesso!")
    return HttpResponseRedirect(
        reverse("em_secpes_carreira_justica_disciplina", kwargs={"pk": pk})
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_http_methods(["GET", "POST"])
def em_secpes_carreira_jd_condecoracoes_adicionar(request, pk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=user)

    louvores = PessoaVinculadaCarreiraJDLouvores.objects.filter(
        user=user
    ).select_related("entidade").order_by("-data")

    form = PessoaVinculadaCarreiraJDCondecoracoesForm(
        request.POST or None,
        request.FILES or None,
        initial={"user": pk}
    )

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user = user
            instance.save()
            form.save_m2m()

            if _is_ajax(request):
                return _json_sucesso_jd("Condecoração adicionada com sucesso!")

            messages.success(request, "Condecoração adicionada com sucesso!")
            return HttpResponseRedirect(
                reverse("em_secpes_carreira_justica_disciplina", kwargs={"pk": pk})
            )

    condecoracoes_totais = PessoaVinculadaCarreiraJDCondecoracoes.objects.all()

    louvores_cativos_ids = list(
        condecoracoes_totais.values_list("louvores_cativos__id", flat=True)
        .exclude(louvores_cativos__id__isnull=True)
        .distinct()
    )

    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "louvores": louvores,
        "louvores_cativos_ids": louvores_cativos_ids,
        "louvores_cativos_selecionados_ids": [],
        "tipo_form": "condecoracao",
        "modo": "adicionar",
        "titulo_modal": "Adicionar Condecoração",
        "form_action": reverse("em_secpes_carreira_jd_condecoracoes_adicionar", kwargs={"pk": pk}),
        "feriados_anuais": FeriadosGlobal.objects.all(),
    }

    return _render_modal_jd(
        request,
        "gestao/comum/pessoas_vinculadas/carreira/justica_disciplina/modal_louvor_condecoracao_form.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_http_methods(["GET", "POST"])
def em_secpes_carreira_jd_condecoracoes_editar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user=user)

    condecoracao = get_object_or_404(
        PessoaVinculadaCarreiraJDCondecoracoes,
        user=user,
        id=pkk
    )

    louvores = PessoaVinculadaCarreiraJDLouvores.objects.filter(
        user=user
    ).select_related("entidade").order_by("-data")

    form = PessoaVinculadaCarreiraJDCondecoracoesForm(
        request.POST or None,
        request.FILES or None,
        instance=condecoracao
    )

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user = user
            instance.save()
            form.save_m2m()

            if _is_ajax(request):
                return _json_sucesso_jd("Condecoração editada com sucesso!")

            messages.success(request, "Condecoração editada com sucesso!")
            return HttpResponseRedirect(
                reverse("em_secpes_carreira_justica_disciplina", kwargs={"pk": pk})
            )

    condecoracoes_totais = (
        PessoaVinculadaCarreiraJDCondecoracoes.objects
        .exclude(id=condecoracao.id)
    )

    louvores_cativos_ids = list(
        condecoracoes_totais.values_list("louvores_cativos__id", flat=True)
        .exclude(louvores_cativos__id__isnull=True)
        .distinct()
    )

    louvores_cativos_selecionados_ids = list(
        condecoracao.louvores_cativos.values_list("id", flat=True)
    )

    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "condecoracao": condecoracao,
        "form": form,
        "louvores": louvores,
        "louvores_cativos_ids": louvores_cativos_ids,
        "louvores_cativos_selecionados_ids": louvores_cativos_selecionados_ids,
        "tipo_form": "condecoracao",
        "modo": "editar",
        "titulo_modal": "Editar Condecoração",
        "form_action": reverse(
            "em_secpes_carreira_jd_condecoracoes_editar",
            kwargs={"pk": pk, "pkk": pkk}
        ),
        "feriados_anuais": FeriadosGlobal.objects.all(),
    }

    return _render_modal_jd(
        request,
        "gestao/comum/pessoas_vinculadas/carreira/justica_disciplina/modal_louvor_condecoracao_form.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_http_methods(["POST"])
def em_secpes_carreira_jd_condecoracoes_apagar(request, pk=None, pkk=None):
    condecoracao = get_object_or_404(
        PessoaVinculadaCarreiraJDCondecoracoes,
        user_id=pk,
        id=pkk
    )
    condecoracao.delete()

    if _is_ajax(request):
        return _json_sucesso_jd("Condecoração apagada com sucesso!")

    messages.success(request, "Condecoração apagada com sucesso!")
    return HttpResponseRedirect(
        reverse("em_secpes_carreira_justica_disciplina", kwargs={"pk": pk})
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_http_methods(["POST"])
def em_secpes_carreira_jd_louvores_analisar_ajax(request, pk=None):
    texto = request.POST.get("texto", "") or ""

    analise = analisar_texto_louvor_jd(texto)

    return JsonResponse({
        "success": True,
        "analise": analise,
        "ranges": analise.get("_ranges", []),
    })


# Formação Académica

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_formacao_academica(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/formacao_academica/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_formacao_academica_estatuto(request):
    feriados_anuais = FeriadosGlobal.objects.all()

    pessoas_formacao = (
        PessoaVinculadaFormacaoAcademica.objects
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_colocacao__subunidade",
            # se tiveres este modelo:
            "user__pessoa_vinculada_foto",
        )
        .filter(
            estatuto_trabalhador_estudante=True,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    user_ids = [pf.user_id for pf in pessoas_formacao]

    estatutos_qs = (
        EstatutoTrabalhadorEstudante.objects
        .select_related("pessoa", "pessoa__user")
        .filter(pessoa__user_id__in=user_ids)
        .order_by("disciplina")
    )

    dias_qs = (
        EstatutoTrabalhadorEstudanteAtribuicaoDias.objects
        .select_related("disciplina")
        .filter(disciplina__in=estatutos_qs)
        .order_by("data")
    )

    # Indexar dias por disciplina
    dias_por_disciplina = defaultdict(list)
    for d in dias_qs:
        dias_por_disciplina[d.disciplina_id].append(d)

    # Indexar disciplinas por pessoa
    disciplinas_por_pessoa = defaultdict(list)
    for est in estatutos_qs:
        dias_est = dias_por_disciplina.get(est.id, [])
        disciplinas_por_pessoa[est.pessoa_id].append({
            "disciplina_obj": est,
            "dias": dias_est,
            "total_dias": len(dias_est),
        })

    # Construir estrutura final por pessoa
    pessoas_info = []
    for pf in pessoas_formacao:
        pessoa_model = pf.user.pessoa_vinculada  # PessoaVinculada
        disciplinas_info = disciplinas_por_pessoa.get(pessoa_model.id, [])
        pessoas_info.append({
            "formacao": pf,
            "pessoa": pessoa_model,
            "disciplinas_info": disciplinas_info,
        })

    context = {
        "feriados_anuais": feriados_anuais,
        "pessoas_info": pessoas_info,
        "form_disciplina": EstatutoDisciplinaForm(),
        "form_dia": EstatutoDiaForm(),
    }

    return render(
        request,
        'gestao/em/secpes/pessoal/gestao_efetivos/formacao_academica/estatuto.html',
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_add_disciplina(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=400)

    form = EstatutoDisciplinaForm(request.POST)
    if form.is_valid():
        form.save()
        return JsonResponse({"success": True})

    return JsonResponse({"success": False, "errors": form.errors}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_edit_disciplina(request, pk):
    obj = get_object_or_404(EstatutoTrabalhadorEstudante, pk=pk)

    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=400)

    form = EstatutoDisciplinaForm(request.POST, instance=obj)
    if form.is_valid():
        form.save()
        return JsonResponse({"success": True})

    return JsonResponse({"success": False, "errors": form.errors}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_delete_disciplina(request, pk):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=400)

    obj = get_object_or_404(EstatutoTrabalhadorEstudante, pk=pk)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_add_dia(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=400)

    form = EstatutoDiaForm(request.POST)
    if form.is_valid():
        form.save()
        return JsonResponse({"success": True})

    return JsonResponse({"success": False, "errors": form.errors}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_edit_dia(request, pk):
    obj = get_object_or_404(EstatutoTrabalhadorEstudanteAtribuicaoDias, pk=pk)

    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=400)

    form = EstatutoDiaForm(request.POST, instance=obj)
    if form.is_valid():
        form.save()
        return JsonResponse({"success": True})

    return JsonResponse({"success": False, "errors": form.errors}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_delete_dia(request, pk):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=400)

    obj = get_object_or_404(EstatutoTrabalhadorEstudanteAtribuicaoDias, pk=pk)
    obj.delete()
    return JsonResponse({"success": True})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_listar_pessoas_estatuto(request):
    pessoas = (
        PessoaVinculadaFormacaoAcademica.objects
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        )
        .filter(
            estatuto_trabalhador_estudante=False,
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=[
                "CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"
            ]
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    html = render_to_string(
        "gestao/em/secpes/pessoal/gestao_efetivos/formacao_academica/modal_listar_pessoas.html",
        {"pessoas": pessoas},
        request=request
    )

    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_atribuir_estatuto(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido"}, status=400)

    user_id = request.POST.get("user")

    # Buscar SEMPRE o registo existente
    obj = get_object_or_404(PessoaVinculadaFormacaoAcademica, user_id=user_id)

    form = AtribuirEstatutoForm(request.POST, instance=obj)

    if form.is_valid():
        inst = form.save(commit=False)

        inst.estuda = request.POST.get("estuda") == "True"
        inst.estatuto_trabalhador_estudante = request.POST.get("estatuto_trabalhador_estudante") == "True"
        inst.dispensa_horas = request.POST.get("dispensa_horas") == "True"

        inst.save()
        return JsonResponse({"success": True})

    return JsonResponse({"success": False, "errors": form.errors}, status=400)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_editar_estatuto(request, user_id):
    obj = get_object_or_404(PessoaVinculadaFormacaoAcademica, user_id=user_id)

    if request.method == "GET":
        # devolve os dados atuais em JSON para preencher o form
        data = {
            "user": obj.user_id,
            "habilitacoes_literarias": obj.habilitacoes_literarias or "",
            "area": obj.area or "",
            "curso": obj.curso or "",
            "estabelecimento_ensino": obj.estabelecimento_ensino or "",
            "via_ensino": obj.via_ensino or "",
            "horas_pedidas": obj.horas_pedidas or "",
            "observacoes": obj.observacoes or "",
            "estuda": obj.estuda,
            "estatuto_trabalhador_estudante": obj.estatuto_trabalhador_estudante,
            "dispensa_horas": obj.dispensa_horas,
        }
        return JsonResponse({"success": True, "data": data})

    elif request.method == "POST":
        form = AtribuirEstatutoForm(request.POST, instance=obj)
        if form.is_valid():
            inst = form.save(commit=False)
            inst.estuda = request.POST.get("estuda") == "True"
            inst.estatuto_trabalhador_estudante = request.POST.get("estatuto_trabalhador_estudante") == "True"
            inst.dispensa_horas = request.POST.get("dispensa_horas") == "True"
            inst.save()
            return JsonResponse({"success": True})

        return JsonResponse({"success": False, "errors": form.errors}, status=400)

    return JsonResponse({"success": False, "error": "Método inválido"}, status=400)


# SITUAÇÕES DIÁRIAS


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_lista(request):
    em_secpes_pessoal = 1
    subunidades_permitidas = ["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]
    situacoes_atuais_permitidas = ["Ativo", "Adido", "Adido Permanente", "Soldado Recruta"]

    data_inicio_str = request.GET.get('data_inicio')
    data_fim_str = request.GET.get('data_fim')
    mostrar_anulados = request.GET.get('anulado') == 'on'
    mostrar_todas_pessoas = request.GET.get('todas_pessoas') == 'on'

    try:
        data_inicio = datetime.strptime(data_inicio_str, "%Y-%m-%d") if data_inicio_str else None
    except ValueError:
        data_inicio = None
    try:
        data_fim = datetime.strptime(data_fim_str, "%Y-%m-%d") if data_fim_str else None
    except ValueError:
        data_fim = None

    filtros = Q()

    # Só aplica subunidade/situação atual se checkbox "todas_pessoas" NÃO estiver ativo
    if not mostrar_todas_pessoas:
        filtros &= Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_permitidas,
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=situacoes_atuais_permitidas
        )

    if not data_inicio and not data_fim:
        filtros &= Q(data_hora_fim__gte=timezone.now())

    if not mostrar_anulados:
        filtros &= Q(anulado=False)

    if data_inicio and data_fim:
        filtros &= Q(data_hora_inicio__gte=data_inicio, data_hora_inicio__lt=data_fim + timedelta(days=1))
    elif data_inicio:
        filtros &= Q(data_hora_inicio__gte=data_inicio)
    elif data_fim:
        filtros &= Q(data_hora_inicio__lt=data_fim + timedelta(days=1))

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.select_related(
        'user__pessoa_vinculada',
        'user__pessoa_vinculada_colocacao__subunidade',
        'user__pessoa_vinculada_identificacao__situacao_atual',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'situacao_diaria',
        'artigo'
    ).filter(filtros).order_by('data_hora_inicio')

    for s in situacoes:
        # Cálculo de dias
        if s.numero_dias is not None:
            s.total_dias = s.numero_dias
            s.total_dias_info = None
        elif s.artigo and s.artigo.observacoes:
            obs = s.artigo.observacoes
            if obs == "Artigo referidos a toque de ordem do dia útil anterior":
                s.total_dias = s.dias_uteis_comeca_proprio_dia if s.continuacao_licenca else s.dias_uteis_comeca_dia_anterior
                s.total_dias_info = "Continuação de licença" if s.continuacao_licenca else None
            elif obs == "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)":
                s.total_dias = s.dias_uteis_comeca_proprio_dia
                s.total_dias_info = None
            elif obs == "Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)":
                s.total_dias = s.dias_corridos_comeca_proprio_dia
                s.total_dias_info = None
            else:
                s.total_dias = None
                s.total_dias_info = None
        else:
            s.total_dias = None
            s.total_dias_info = None

        # Autorizada
        if s.situacao_diaria and s.situacao_diaria.situacao in ["Licença", "Dispensa"]:
            cor = "#3db294" if s.verificacao else "#e45b68"
            valor = "SIM" if s.verificacao else "NÃO"
            s.autorizada_info = format_html('<strong style="color: {};">{}</strong>', cor, valor)
        else:
            s.autorizada_info = ""

        # Passaporte
        if s.situacao_diaria and (
                s.situacao_diaria.situacao in ["Licença", "Dispensa"] or s.situacao_diaria.codigo_situacao == "CIT1"
        ):
            cor = "#3db294" if s.verificacao else "#e45b68"
            valor = "SIM" if s.verificacao else "NÃO"
            s.passaporte_info = format_html('<strong style="color: {};">{}</strong>', cor, valor)
        else:
            s.passaporte_info = ""

        # O.S.
        if s.situacao_diaria and (
                s.situacao_diaria.situacao == "Licença" or s.situacao_diaria.codigo_situacao == "CIT1"
        ):
            sim_nao = lambda val: format_html(
                '<strong style="color: {};">{}</strong>',
                "#3db294" if val else "#e45b68",
                "SIM" if val else "NÃO"
            )
            s.os_info = format_html('{} / {}', sim_nao(s.lancamento_os_inicio), sim_nao(s.lancamento_os_apresentacao))
        else:
            s.os_info = ""

    context = {
        'em_secpes_pessoal': em_secpes_pessoal,
        'situacoes': situacoes,
        'data_inicio': data_inicio_str,
        'data_fim': data_fim_str,
        'mostrar_anulados': mostrar_anulados,
        'todas_pessoas': mostrar_todas_pessoas,
    }

    return render(request, 'gestao/comum/situacoes_diarias/lista.html', context)


# Situações Diárias - Verificação/Autorização
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_autorizar_verificar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lista"))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/autorizar_verificar.html', context)


# Situações Diárias - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    user = get_object_or_404(User, id=pk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lista"))

    if estado_marcacao_ferias.estado is True and praca and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lista"))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lista"))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/editar.html', context)


# Situações Diárias - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_apagar(request, pk=None, pkk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    user = get_object_or_404(User, id=pk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lista"))

    elif estado_marcacao_ferias.estado is True and praca and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lista"))

    elif estado_marcacao_ferias.estado is True and not ferias and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lista"))

    else:
        context = {
            "user": user,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/apagar.html',
                  context)


# Situações Diárias - Licenças - Passaporte
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_passaporte(request, pk=None, pkk=None):
    hoje = timezone.now()

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
    )

    user = get_object_or_404(User, id=pk)

    dados = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    context = {
        "hoje": hoje,

        "user": user,
        "dados": dados,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/passaporte/licenca.html',
                  context)


# SECRETARIA - SITUAÇÕES DIÁRIAS - INDIVIDUAL

# Situações Diárias - Individual - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_lista(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    user = get_object_or_404(User, id=pk)

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        Q(data_hora_fim__gte=timezone.now())
        &
        Q(anulado=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes)

    context = {
        'estado_marcacao_ferias': estado_marcacao_ferias,
        'user': user,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/lista.html', context)


# Situações Diárias - Individual - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_lista_global(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    user = get_object_or_404(User, id=pk)

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(user_id=pk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(user_id=pk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(user_id=pk)
    )

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(user_id=pk))

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes)

    context = {
        'estado_marcacao_ferias': estado_marcacao_ferias,
        'user': user,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/lista_global.html',
                  context)


# Situações Diárias - Individual - Licenças Anuladas
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_lista_licencas_anuladas(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    user = get_object_or_404(User, id=pk)

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user_id=pk)
        &
        Q(anulado=True)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes)

    context = {
        'estado_marcacao_ferias': estado_marcacao_ferias,
        'user': user,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/lista_licencas_anuladas.html', context)


# Situações Diárias - Individual - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)") & Q(
            id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)") & Q(
            id=pkk)
    )
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        & Q(user__id=pk))

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/autorizar_verificar.html',
                  context)


# Situações Diárias - Individual - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__id=pk))

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/editar.html',
                  context)


# Situações Diárias - Individual - Individual - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_apagar(request, pk=None, pkk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    user = get_object_or_404(User, id=pk)

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkk)
    )
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    elif estado_marcacao_ferias.estado is True and praca and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    elif estado_marcacao_ferias.estado is True and not ferias and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    else:
        context = {
            "user": user,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/apagar.html',
                  context)


# Situações Diárias - Individual - Serviço - Externo - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_servico_externo(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaServicoExternoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Serviço Externo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/servico/externo/adicionar.html',
                  context)


# Situações Diárias - Individual - Serviço - Interno - Adicionar
def em_secpes_situacoes_diarias_individual_servico_interno(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaServicoInternoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Serviço Interno adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/servico/interno/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Para Férias - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_licenca_para_ferias_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaFeriasForm(request.POST or None, request.FILES or None, initial={'user': pk})

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Para Férias - Civis - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_licenca_para_ferias_civis_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaFeriasCivisForm(request.POST or None, request.FILES or None, initial={'user': pk})

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/adicionar.html',
                  context)


# Secretaria- Situações Diárias - Individual - Licença - Por Mérito (Com Dispensa de Serviços) - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_por_merito_com_dispensa_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaPorMeritoComDispensaServicosForm(request.POST or None, request.FILES or None,
                                                                 initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/por_merito/com_dispensa_servicos/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Por Mérito (Sem Dispensa de Serviços) - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_por_merito_sem_dispensa_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaPorMeritoSemDispensaServicosForm(request.POST or None, request.FILES or None,
                                                                 initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/por_merito/sem_dispensa_servicos/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - De Junta Médica (JHI) - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_junta_medica_jhi(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaPorJuntaMedicaForm(request.POST or None, request.FILES or None,
                                                   initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/junta_medica_jhi/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Falecimento de Familiar - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_falecimento_familiar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaFalecimentoFamiliarForm(request.POST or None, request.FILES or None,
                                                        initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/falecimento_familiar/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Por Casamento - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_casamento(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaCasamentoForm(request.POST or None, request.FILES or None,
                                              initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/por_casamento/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Registada - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_registada(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaRegistadaForm(request.POST or None, request.FILES or None,
                                              initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/registada/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Por Proteção na Parentalidade - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_protecao_parentalidade(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaProtecaoParentalidadeForm(request.POST or None, request.FILES or None,
                                                          initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/protecao_na_parentalidade/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Por Motivo de Transferência - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_motivo_transferencia(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaMotivoTransferenciaForm(request.POST or None, request.FILES or None,
                                                        initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/por_motivo_transferencia/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Para Estudos - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_para_estudos(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaEstudosForm(request.POST or None, request.FILES or None,
                                                initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_estudos/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Especial - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_especial(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaEspecialForm(request.POST or None, request.FILES or None,
                                             initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/especial/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Ilimitada - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_ilimitada(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaIlimitadaForm(request.POST or None, request.FILES or None,
                                              initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/ilimitada/adicionar.html',
                  context)


# Situações Diárias - Individual - Licença - Outras - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_licenca_outras(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaOutrasForm(request.POST or None, request.FILES or None,
                                           initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/outras/adicionar.html',
                  context)


# Situações Diárias - Licenças - Passaporte Manual
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_passaporte_licenca_manual(request):
    return render(request,
                  'gestao/comum/situacoes_diarias/documentos/passaporte_licenca_manual.html')


# Situações Diárias - Individual - Licenças - Passaporte
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_licenca_passaporte(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    dados = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    context = {
        "user": user,
        "dados": dados,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/passaporte/licenca.html',
                  context)


# Situações Diárias - Individual - Dispensa - Com Dispensa de Serviços - Adicionar
def em_secpes_situacoes_diarias_individual_dispensa_com(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDispensaComDispensaServicosForm(request.POST or None, request.FILES or None,
                                                         initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dispensa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/dispensa/com_dispensa_servicos/adicionar.html',
                  context)


# Situações Diárias - Individual - Dispensa - Com Dispensa de Serviços - Adicionar
def em_secpes_situacoes_diarias_individual_dispensa_sem(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDispensaSemDispensaServicosForm(request.POST or None, request.FILES or None,
                                                         initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dispensa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/dispensa/sem_dispensa_servicos/adicionar.html',
                  context)


# Situações Diárias - Individual - Guia de Marcha - Adicionar
def em_secpes_situacoes_diarias_individual_guia_marcha(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaGuiaDeMarchaForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Guia de Marcha adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/guia_marcha/adicionar.html',
                  context)


# Situações Diárias - Individual - Diligência - Adicionar
def em_secpes_situacoes_diarias_individual_diligencia_outras(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDiligenciaOutrasForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/diligencia/outras/adicionar.html',
                  context)


# Situações Diárias - Individual - Diligência - FND - Adicionar
def em_secpes_situacoes_diarias_individual_diligencia_fnd(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDiligenciaFNDForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/diligencia/fnd/adicionar.html',
                  context)


# Situações Diárias - Individual - Diligência - Curso/Estágio - Adicionar
def em_secpes_situacoes_diarias_individual_diligencia_curso_estagio(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaDiligenciaCursoEstagioForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/diligencia/curso_estagio/adicionar.html',
                  context)


# Situações Diárias - Individual - Curso/Estágio Externo - Adicionar
def em_secpes_situacoes_diarias_individual_curso_estagio_externo(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaCursoEstagioExternoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/curso_estagio/externo/adicionar.html',
                  context)


# Situações Diárias - Individual - Curso/Estágio Interno - Adicionar
def em_secpes_situacoes_diarias_individual_curso_estagio_interno(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaCursoEstagioInternoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Diligência adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/curso_estagio/interno/adicionar.html',
                  context)


# Situações Diárias - Individual - FND - Adicionar
def em_secpes_situacoes_diarias_individual_fnd(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaFNDForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/fnd/adicionar.html',
                  context)


# Situações Diárias - Individual - Convalescença - Domicílio - Adicionar
def em_secpes_situacoes_diarias_individual_convalescenca_domicilio(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaConvalescencaDomicilioForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Convalescença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/convalescenca/domicilio/adicionar.html',
                  context)


# Situações Diárias - Individual - Convalescença - Unidade - Adicionar
def em_secpes_situacoes_diarias_individual_convalescenca_unidade(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaConvalescencaUnidadeForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Convalescença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/convalescenca/unidade/adicionar.html',
                  context)


# Situações Diárias - Individual - CIT - Adicionar
def em_secpes_situacoes_diarias_individual_cit(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaCITForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'CIT adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/cit/adicionar.html',
                  context)


# Situações Diárias - Individual - CIT - Civis - Adicionar
def em_secpes_situacoes_diarias_individual_cit_civis(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaCITCivisForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'CIT adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/cit/adicionar.html',
                  context)


# Situações Diárias - Individual - Consulta - Externa - Adicionar
def em_secpes_situacoes_diarias_individual_consulta_externa(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaConsultaExternaForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Consulta Externa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/consulta_externa/adicionar.html',
                  context)


# Situações Diárias - Individual - Baixa Hospitalar

def em_secpes_situacoes_diarias_individual_baixa_hospitalar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaBaixaHospitalarForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Baixa Hospitalar adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/baixa_hospitalar/adicionar.html',
                  context)


# Situações Diárias - Individual - Ausente - Sem Licença - Adicionar
def em_secpes_situacoes_diarias_individual_ausente_sem_licenca(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaAusenteSemLicencaForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Ausencia Sem Licença adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/ausente_sem_licenca/adicionar.html',
                  context)


# Situações Diárias - Individual - Presente - Preso/Detido - Adicionar
def em_secpes_situacoes_diarias_individual_preso_detido(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaPresoDetidoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "situacao": situacao,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/preso_detido/adicionar.html',
                  context)


# Situações Diárias - Individual - Ausente - Faltas (Civis) - Adicionar
def em_secpes_situacoes_diarias_individual_faltas_civis(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaFaltasCivisForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Falta adicionada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/faltas_civis/adicionar.html',
                  context)


# LICENÇAS QUE COMEÇAM DENTRO DE 10 DIAS

# Situações Diárias - Proximas Licenças
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_proximas_licencas_lista(request):
    situacoes_diarias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(situacao_diaria__situacao="Licença")
        &
        Q(verificacao=False)
        &
        Q(anulado=False)
        &
        Q(data_hora_inicio__gte=timezone.now())
        &
        Q(data_hora_inicio__lte=timezone.now() + timedelta(days=10))
    )

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=situacoes_diarias)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/proximas_licencas.html',
                  context)


# Situações Diárias - Proximas Licenças - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_proximas_licencas_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkk)
    )
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__id=pk)
    )

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_proximas_licencas_lista"))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/licenca/autorizar_verificar.html',
                  context)


# LANÇAMENTOS EM ORDEM DE SERVIÇO


# Lançamento em OS - Início

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_lancamento_os_inicio_lista(request):
    situacoes_diarias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(situacao_diaria__situacao="Licença") | Q(situacao_diaria__codigo_situacao="CIT1") | Q(situacao_diaria__codigo_situacao="BH01"))
        &
        Q(lancamento_os_inicio=False) & Q(anulado=False)
        &
        Q(data_hora_inicio__lte=timezone.now())
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes_diarias)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/inicio/inicio.html',
                  context)


# Lançamento em OS - Início - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_lancamento_os_inicio_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkk)
    )
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__id=pk)
    )

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lancamento_os_inicio_lista"))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/inicio/autorizar_verificar.html',
                  context)


# Lançamento em OS - Apresentação

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_lancamento_os_apresentacao_lista(request):
    situacoes_diarias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(situacao_diaria__situacao="Licença") | Q(situacao_diaria__codigo_situacao="CIT1") | Q(situacao_diaria__codigo_situacao="BH01"))
        &
        Q(lancamento_os_apresentacao=False) & Q(anulado=False)
        &
        Q(data_hora_fim__lte=timezone.now())
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes_diarias)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/apresentacao/apresentacao.html',
                  context)


# Lançamento em OS - Apresentação - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_lancamento_os_apresentacao_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
        &
        Q(id=pkk)
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)")
        &
        Q(id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)")
        &
        Q(id=pkk)
    )
    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__id=pk)
    )

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None, instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença autorizada/verificada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_lancamento_os_apresentacao_lista"))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/apresentacao/autorizar_verificar.html',
                  context)


# INDIVIDUAL - GESTÃO DE LICENÇA PARA FÉRIAS

# Secretaria  - Situações Diárias - Individual - Gestão - Licenças Para Férias
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from datetime import datetime
from django.db.models import Q

from modulos.gestao.utils import (ferias_base_qs, build_stats_ferias, _build_leave_map, _build_year_calendar, CODIGOS_TODOS, C_FAAM, C_FACM, C_FTSM, C_FOUT)


def _ferias_urls_em_secpes_pessoal(licenca):
    """
    URLs BTm/CCS para editar/apagar/imprimir (ajusta se as tuas rotas forem diferentes).
    """
    base = f"/gestao/btm/ccs/secretaria/{licenca.user_id}/situacoes_diarias/individual/{licenca.id}/gestao/licenca_para_ferias/"
    edit_url = base + "editar/"
    delete_url = base + "apagar/"
    print_url = f"/gestao/area_individual/gestao/ferias/passaporte/{licenca.id}/imprimir/"  # se o print for o mesmo
    return edit_url, delete_url, print_url


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias(request, pk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)

    agora = timezone.now()
    ano_atual = agora.year
    lista_anos = list(range(2019, ano_atual + 11))

    ano_param = request.GET.get("ano")
    try:
        ano_escolhido = int(ano_param) if ano_param else ano_atual
    except ValueError:
        ano_escolhido = ano_atual

    user = get_object_or_404(User, id=pk)

    # direitos anuais
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        user_id=pk, ano=ano_escolhido
    )

    # feriados (para o calendário)
    feriados_anuais = FeriadosGlobal.objects.all()
    feriados_anuais_ano = FeriadosGlobal.objects.filter(data__year=ano_escolhido)

    # QS base (overlap no ano) — igual à Área Individual
    base_qs = ferias_base_qs(user_id=pk, ano=ano_escolhido)

    # tabela (inclui anuladas)
    licencas_ferias = base_qs.order_by("data_hora_inicio", "id")

    # para calendário: não anuladas (autorizadas ou não — igual ao teu index AI)
    licencas_para_cal = base_qs.filter(anulado=False)
    leave_map = _build_leave_map(licencas_para_cal)
    calendario_ano = _build_year_calendar(ano_escolhido, feriados_anuais_ano, leave_map=leave_map)

    # stats no servidor (igual AI)
    stats = build_stats_ferias(dias_de_ferias, base_qs, agora)

    # lista com URLs (igual ao AI, mas no contexto BTm/CCS)
    licencas_ferias_list = list(licencas_ferias)
    for l in licencas_ferias_list:
        edit_url, delete_url, print_url = _ferias_urls_em_secpes_pessoal(l)
        l.edit_url = edit_url
        l.delete_url = delete_url
        l.print_url = print_url

    tem_licencas_anuladas = licencas_ferias.filter(anulado=True).exists()

    context = {
        "estado_marcacao_ferias": estado_marcacao_ferias,

        "lista_anos": lista_anos,
        "ano_escolhido": ano_escolhido,
        "agora": agora,

        "user": user,
        "dias_de_ferias": dias_de_ferias,
        "licencas_ferias": licencas_ferias_list,
        "tem_licencas_anuladas": tem_licencas_anuladas,

        "feriados_anuais": feriados_anuais,
        "calendario_ano": calendario_ano,
        "stats": stats,
    }

    return render(
        request,
        "gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/index.html",
        context
    )


# Situações Diárias - Gestão - Licenças Para Férias - Dias de Férias Anual - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(user_id=pk)

    form = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuaisForm(request.POST or None, request.FILES or None,
                                                                initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dias de férias anuais adicionados com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar",
                    kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "dias_de_ferias": dias_de_ferias,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/adicionar.html',
                  context)


# Situações Diárias - Gestão - Licenças Para Férias - Dias de Férias Anual - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(id=pkk, user_id=pk)
    dias_ferias_anuais = get_object_or_404(PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais, id=pkk)
    form = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuaisForm(request.POST or None, request.FILES or None,
                                                                instance=dias_ferias_anuais)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dias de férias anuais editados com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar",
                    kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "dias_de_ferias": dias_de_ferias,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/editar.html',
                  context)


# Situações Diárias - Gestão - Licenças Para Férias - Dias de Férias Anual - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    dias_de_ferias = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(id=pkk, user_id=pk)
    dias_ferias_anuais = get_object_or_404(PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais, id=pkk)

    if request.method == 'POST':
        dias_ferias_anuais.delete()
        messages.success(request, 'Dias de férias anuais apagados com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar",
                    kwargs={'pk': pk}))

    context = {
        "user": user,
        "dias_ferias_anuais": dias_ferias_anuais,
        "dias_de_ferias": dias_de_ferias,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/apagar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaFeriasForm(request.POST or None, request.FILES or None, initial={'user': pk})

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença Para Férias adicionada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença Para Férias adicionada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/gestao_licenca_ferias_adicionar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Civis - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_civis_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    situacao = PessoaVinculadaSituacaoDiariaIndividual.objects.all()
    user = get_object_or_404(User, id=pk)
    form = SituacaoDiariaLicencaParaFeriasCivisForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença Para Férias adicionada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    context = {
        "user": user,
        "form": form,
        "situacao": situacao,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/gestao_licenca_ferias_adicionar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Autorização/Verificação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_autorizar_verificar(request, pk=None, pkk=None):
    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)") & Q(
            id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(
            artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)") & Q(
            id=pkk)
    )

    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        & Q(user__id=pk))
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)
    form = PessoaVinculadaSituacaoDiariaIndividualForm(request.POST or None, request.FILES or None,
                                                       instance=situacao)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença autorizada/verificada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,

        'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
        'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
        'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/autorizar_verificar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    situacoes_faltas_civis = ArtigosFaltasCivis.objects.all()

    user = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        & Q(user__id=pk))

    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    form = PessoaVinculadaSituacaoDiariaIndividualLicencaParaFeriasForm(request.POST or None, request.FILES or None, instance=situacao)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença editada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and praca and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Licença editada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    if estado_marcacao_ferias.estado is True and not ferias and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Situação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    context = {
        "user": user,
        "situacao": situacao,
        "form": form,
        "situacoes_faltas_civis": situacoes_faltas_civis,
        "feriados_anuais": feriados_anuais,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/editar.html',
                  context)


# Situações Diárias - Individual - Gestão - Licenças Para Férias - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_apagar(request, pk=None, pkk=None):
    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    praca = PessoaVinculada.objects.filter(
        Q(user__id=pk) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
    )

    dias_uteis_comeca_dia_anterior = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigo referidos a toque de ordem do dia útil anterior")
    )

    dias_uteis_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)") & Q(
            id=pkk)
    )

    dias_corridos_comeca_proprio_dia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(id=pkk)
        &
        Q(artigo__observacoes="Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)") & Q(
            id=pkk)
    )
    user = get_object_or_404(User, id=pk)
    situacao = get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual, id=pkk)

    ferias = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(Q(id=pk) & Q(user__id=pk) & Q(situacao_diaria__codigo_situacao="L001"))

    if estado_marcacao_ferias.estado is False and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    elif estado_marcacao_ferias.estado is True and praca and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Licença apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    elif estado_marcacao_ferias.estado is True and not ferias and request.method == 'POST':
        situacao.delete()
        messages.success(request, 'Situação apagada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))

    else:
        context = {
            "user": user,
            "situacao": situacao,

            'dias_uteis_comeca_dia_anterior': dias_uteis_comeca_dia_anterior,
            'dias_uteis_comeca_proprio_dia': dias_uteis_comeca_proprio_dia,
            'dias_corridos_comeca_proprio_dia': dias_corridos_comeca_proprio_dia,
        }
    return render(request,
                  'gestao/em/secpes/pessoal/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/apagar.html',
                  context)


# GESTÃO DE IMPEDIMENTOS
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_impedimentos(request):
    impedimentos = ImpedimentoFuncaoCargo.objects.all().order_by('ordem')

    impedidos = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))).order_by('user__pessoa_vinculada_identificacao__situacao_atual__ordem', 'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    context = {
        "impedimentos": impedimentos,
        "impedidos": impedidos,

    }
    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/impedimentos_funcoes_cargos/index.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_impedimentos_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)

    impedimentos = ImpedimentoFuncaoCargo.objects.all().order_by('ordem')

    form = PessoaVinculadaImpedimentoFuncaoCargoForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Impedimento/Função/Cargo adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_gestao_impedimentos"))

    context = {
        "form": form,
        "impedimentos": impedimentos,
        "user": user,
        "feriados_anuais": feriados_anuais,

    }
    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/impedimentos_funcoes_cargos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_impedimentos_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)

    impedidos = get_object_or_404(PessoaVinculadaImpedimentoFuncaoCargo, user_id=pk, id=pkk)

    impedimentos = ImpedimentoFuncaoCargo.objects.all().order_by('ordem')

    form = PessoaVinculadaImpedimentoFuncaoCargoForm(request.POST or None, request.FILES or None, instance=impedidos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Impedimento/Função Não Orgânica editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_gestao_impedimentos"))

    context = {
        "form": form,
        "impedimentos": impedimentos,
        "impedidos": impedidos,
        "user": user,
        "feriados_anuais": feriados_anuais,

    }
    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/impedimentos_funcoes_cargos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_impedimentos_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    impedimento_apagar = get_object_or_404(PessoaVinculadaImpedimentoFuncaoCargo, user_id=pk, id=pkk).delete()

    context = {
        'user': user,
        'impedimento_apagar': impedimento_apagar,
    }
    return HttpResponseRedirect(reverse("em_secpes_pessoal_gestao_impedimentos"))


from django.utils.timezone import now
from datetime import datetime


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False),
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões"),
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]),
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente", "Soldado Recruta"])
    )
    ano_atual = now().year
    data_inicio = request.GET.get('data_inicio')
    data_fim = request.GET.get('data_fim')

    queryset = PessoaVinculadaRequerimentos.objects.all()

    if data_inicio and data_fim:
        try:
            data_inicio_dt = datetime.strptime(data_inicio, "%Y-%m-%d").date()
            data_fim_dt = datetime.strptime(data_fim, "%Y-%m-%d").date()
            queryset = queryset.filter(data_requerimento__range=(data_inicio_dt, data_fim_dt))
        except ValueError:
            queryset = queryset.filter(ano=ano_atual)  # fallback
    else:
        queryset = queryset.filter(ano=ano_atual)

    queryset = queryset.order_by('-ano', '-numero')

    requerimentos = []
    for req in queryset.select_related(
            'user',
            'user__pessoa_vinculada',
            'user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__pessoa_vinculada_colocacao__subunidade',
            'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'user__pessoa_vinculada_carreira_qualificacao__area_funcional'
    ):
        user = req.user
        ident = getattr(user, 'pessoa_vinculada_identificacao', None)
        coloc = getattr(user, 'pessoa_vinculada_colocacao', None)
        qual = getattr(user, 'pessoa_vinculada_carreira_qualificacao', None)

        # Posto
        posto = ident.posto_abreviatura if ident else ''
        posto_ordem = getattr(ident.posto_categoria_civil, 'ordem', 9999) if ident and ident.posto_categoria_civil else 9999

        # FPS
        fps = getattr(ident.forma_prestacao_servico, 'abreviatura', '') if ident and ident.forma_prestacao_servico else ''
        fps_ordem = getattr(ident.forma_prestacao_servico, 'ordem', 9999) if ident and ident.forma_prestacao_servico else 9999

        # SubUn
        subun = getattr(coloc.subunidade, 'abreviatura_interna', '') if coloc and coloc.subunidade else ''
        subun_ordem = getattr(coloc.subunidade, 'ordem', 9999) if coloc and coloc.subunidade else 9999

        # Arma/Serviço ou Área Funcional
        if qual:
            if fps == "QP":
                arma = getattr(qual.arma_servico, 'abreviatura', '')
                arma_ordem = getattr(qual.arma_servico, 'ordem', 9999)
            else:
                arma = getattr(qual.area_funcional, 'abreviatura', '')
                arma_ordem = getattr(qual.area_funcional, 'ordem', 9999)
        else:
            arma = ''
            arma_ordem = 9999

        requerimentos.append({
            'id': req.id,
            'user_id': req.user.id,
            'numero': f"{req.numero}/{req.ano}" if req.numero and req.ano else (str(req.numero) if req.numero else str(req.ano) if req.ano else "-"),
            'nim': user.username,
            'nome': getattr(user.pessoa_vinculada, 'nome', ''),
            'posto': posto,
            'posto_ordem': posto_ordem,
            'fps': fps,
            'fps_ordem': fps_ordem,
            'subun': subun,
            'subun_ordem': subun_ordem,
            'arma': arma,
            'arma_ordem': arma_ordem,
            'data_requerimento': req.data_requerimento.strftime("%d/%m/%Y") if req.data_requerimento else '',
            'data_entrada': req.data_entrada.strftime("%d/%m/%Y") if req.data_entrada else '',
            'data_saida': req.data_saida.strftime("%d/%m/%Y") if req.data_saida else '',
            'assunto': req.assunto or '',
            'saida': req.saida,
            'nao_saiu': req.nao_saiu,
            'observacoes': req.observacoes,
            'curso': req.curso,
            'data_inicio_curso': req.data_inicio_curso if req.data_inicio_curso else '',
            'data_fim_curso': req.data_fim_curso if req.data_fim_curso else '',
        })

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/requerimentos/lista.html', {
        'requerimentos': requerimentos,
        'colunas_filtro': range(7),
        'ano_atual': ano_atual,
        'pessoas_vinculadas': pessoas_vinculadas,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_bak(request):
    nr_total_por_tratar = PessoaVinculadaRequerimentos.objects.filter(
        Q(saida=False) & Q(nao_saiu=False)
    ).count()

    get_ano = request.GET.get('get_ano')
    get_nim = request.GET.get('get_nim')

    if get_nim != '' and get_nim is not None:
        nim = get_nim
        if get_ano != '' and get_ano is not None:
            if get_ano == "Geral":
                ano_escolhido = 0
                requerimentos = PessoaVinculadaRequerimentos.objects.filter(Q(user__username__icontains=get_nim))
            else:
                ano_escolhido = int(get_ano)
                requerimentos = PessoaVinculadaRequerimentos.objects.filter(Q(ano=ano_escolhido) & Q(user__username__icontains=get_nim))
        else:
            ano_escolhido = int(timezone.now().year)
            requerimentos = PessoaVinculadaRequerimentos.objects.filter(Q(ano=ano_escolhido) & Q(user__username__icontains=get_nim))

    else:
        nim = ""
        if get_ano != '' and get_ano is not None:
            if get_ano == "Geral":
                ano_escolhido = 0
                requerimentos = PessoaVinculadaRequerimentos.objects.all()
            else:
                ano_escolhido = int(get_ano)
                requerimentos = PessoaVinculadaRequerimentos.objects.filter(Q(ano=ano_escolhido))
        else:
            ano_escolhido = int(timezone.now().year)
            requerimentos = PessoaVinculadaRequerimentos.objects.filter(Q(ano=ano_escolhido))

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "requerimentos": requerimentos,
        "ano_escolhido": ano_escolhido,
        "nim": nim,
        "nr_total_por_tratar": nr_total_por_tratar,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/requerimentos/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_global(request):
    lista_global = 1
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    )

    context = {
        "lista_global": lista_global,
        "pessoas_vinculadas": pessoas_vinculadas,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/requerimentos/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_adicionar(request, pk=None):
    nr_requerimentos = PessoaVinculadaRequerimentos.objects.all().count()

    if nr_requerimentos > 0:
        field_name_numero = 'numero'
        obj_numero = PessoaVinculadaRequerimentos.objects.all().order_by('-ano', '-numero').first()
        field_object_numero = PessoaVinculadaRequerimentos._meta.get_field(field_name_numero)
        numero = field_object_numero.value_from_object(obj_numero)
        numero_plus_one = numero + 1
    else:
        numero_plus_one = 0 + 1

    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    requerimentos = PessoaVinculadaRequerimentos.objects.all().order_by('-numero', '-ano')

    get_ano = timezone.now().year
    ano = int(get_ano)

    form = PessoaVinculadaRequerimentosForm(request.POST or None, request.FILES or None, initial={'user': pk})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requerimento adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_gestao_efetivos_requerimentos"))

    context = {
        "user": user,
        "form": form,
        "requerimentos": requerimentos,
        "feriados_anuais": feriados_anuais,
        "ano": ano,
        "numero_plus_one": numero_plus_one,

    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/requerimentos/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)

    requerimento = get_object_or_404(PessoaVinculadaRequerimentos, id=pkk)

    form = PessoaVinculadaRequerimentosForm(request.POST or None, request.FILES or None, instance=requerimento)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Requerimento editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_gestao_efetivos_requerimentos"))

    context = {
        "user": user,
        "form": form,
        "requerimento": requerimento,
        "feriados_anuais": feriados_anuais,

    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/requerimentos/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    requerimento = get_object_or_404(PessoaVinculadaRequerimentos, user_id=pk, id=pkk).delete()

    context = {
        'user': user,
        'requerimento': requerimento,
    }
    return HttpResponseRedirect(reverse("em_secpes_pessoal_gestao_efetivos_requerimentos"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_mod16_geral(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    requerimento = get_object_or_404(PessoaVinculadaRequerimentos, id=pkk)

    nome_quem_assina = NomeEntidadeGuiasMarcha.objects.all()

    context = {
        "user": user,
        "requerimento": requerimento,
        "feriados_anuais": feriados_anuais,
        "nome_quem_assina": nome_quem_assina,

    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/requerimentos/mod16_geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes(request):
    oferecimentos_global = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
        Q(curso__data_fim__gte=timezone.now().date()) &
        (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(oferecimentos_global, 200)

    try:
        lista_oferecimentos_global = paginator.page(page)
    except PageNotAnInteger:
        lista_oferecimentos_global = paginator.page(1)
    except EmptyPage:
        lista_oferecimentos_global = paginator.page(paginator.num_pages)

    cursos_global = ControloCursosFormacoes.objects.filter(
        Q(data_fim__gte=timezone.now().date())
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(cursos_global, 200)

    try:
        lista_cursos_global = paginator.page(page)
    except PageNotAnInteger:
        lista_cursos_global = paginator.page(1)
    except EmptyPage:
        lista_cursos_global = paginator.page(paginator.num_pages)

    oferecimentos = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
        Q(curso__data_fim__gte=timezone.now().date()) &
        (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    )

    cursos = ControloCursosFormacoes.objects.filter(
        Q(data_fim__gte=timezone.now().date())
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(cursos, 200)

    try:
        cursos_formacoes = paginator.page(page)
    except PageNotAnInteger:
        cursos_formacoes = paginator.page(1)
    except EmptyPage:
        cursos_formacoes = paginator.page(paginator.num_pages)

    context = {
        "lista_oferecimentos_global": lista_oferecimentos_global,
        "lista_cursos_global": lista_cursos_global,
        "oferecimentos": oferecimentos,
        "cursos_formacoes": cursos_formacoes,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/cursos_formacoes/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_global(request):
    cf_global = 1
    oferecimentos_global = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
        Q(curso__data_fim__gte=timezone.now().date()) &
        (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(oferecimentos_global, 200)

    try:
        lista_oferecimentos_global = paginator.page(page)
    except PageNotAnInteger:
        lista_oferecimentos_global = paginator.page(1)
    except EmptyPage:
        lista_oferecimentos_global = paginator.page(paginator.num_pages)

    cursos_global = ControloCursosFormacoes.objects.filter(
        Q(data_fim__gte=timezone.now().date())
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(cursos_global, 200)

    try:
        lista_cursos_global = paginator.page(page)
    except PageNotAnInteger:
        lista_cursos_global = paginator.page(1)
    except EmptyPage:
        lista_cursos_global = paginator.page(paginator.num_pages)

    oferecimentos = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
        Q(curso__data_fim__gte=timezone.now().date()) &
        (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
    )

    cursos = ControloCursosFormacoes.objects.filter(
        Q(data_fim__gte=timezone.now().date())
    )

    page = request.GET.get('page', 1)

    paginator = Paginator(cursos, 200)

    try:
        cursos_formacoes = paginator.page(page)
    except PageNotAnInteger:
        cursos_formacoes = paginator.page(1)
    except EmptyPage:
        cursos_formacoes = paginator.page(paginator.num_pages)

    context = {
        "cf_global": cf_global,
        "lista_oferecimentos_global": lista_oferecimentos_global,
        "lista_cursos_global": lista_cursos_global,
        "oferecimentos": oferecimentos,
        "cursos_formacoes": cursos_formacoes,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/cursos_formacoes/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_adicionar(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    form = ControloCursosFormacoesForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso/Formação adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_cursos_formacoes"))

    context = {
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/cursos_formacoes/adicionar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    curso_formacao = get_object_or_404(ControloCursosFormacoes, id=pk)
    form = ControloCursosFormacoesForm(request.POST or None, request.FILES or None, instance=curso_formacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Curso/Formação editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_cursos_formacoes"))

    context = {
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/cursos_formacoes/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_apagar(request, pk=None):
    curso_formacao = get_object_or_404(ControloCursosFormacoes, id=pk).delete()

    context = {
        'curso_formacao': curso_formacao,
    }
    return HttpResponseRedirect(reverse("em_secpes_pessoal_controlo_cursos_formacoes"))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_pre_requisitos(request, pk=None):
    curso_formacao = get_object_or_404(ControloCursosFormacoes, id=pk)

    context = {
        "curso_formacao": curso_formacao,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/cursos_formacoes/pre_requisitos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_oferecimentos_lista(request):
    get_curso = request.GET.get('curso')

    if get_curso != '' and get_curso is not None:
        filtro = 1
        curso_id = int(get_curso)
        oferecimentos_total = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
            Q(user__conta_administrativa=False) &
            Q(user__user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")) &
            Q(curso_id=curso_id))

        page = request.GET.get('page', 1)

        paginator = Paginator(oferecimentos_total, 200)

        try:
            oferecimentos = paginator.page(page)
        except PageNotAnInteger:
            oferecimentos = paginator.page(1)
        except EmptyPage:
            oferecimentos = paginator.page(paginator.num_pages)

    else:
        filtro = 0
        curso_id = 0
        oferecimentos_total = PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
            Q(user__conta_administrativa=False) &
            Q(user__user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
             Q(user__user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
             Q(user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta")))

        page = request.GET.get('page', 1)

        paginator = Paginator(oferecimentos_total, 200)

        try:
            oferecimentos = paginator.page(page)
        except PageNotAnInteger:
            oferecimentos = paginator.page(1)
        except EmptyPage:
            oferecimentos = paginator.page(paginator.num_pages)

    hoje = timezone.now().date()
    cursos = ControloCursosFormacoes.objects.filter(
        Q(data_fim__gte=hoje) & Q(aprovado=True)
    )

    context = {
        "hoje": hoje,
        "cursos": cursos,
        "oferecimentos": oferecimentos,
        "get_curso": get_curso,
        "filtro": filtro,
    }

    return render(request, 'gestao/em/secpes/pessoal/gestao_efetivos/cursos_formacoes/lista_oferecimentos.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def _em_secpes_pessoal_gestao_efetivos_condutores_legacy(request):
    data = request.GET.get('data')

    if data != '' and data is not None:
        agora = datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        agora = timezone.now()

    pessoas_vinculadas_a = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(user__pessoa_vinculada_cursos__curso__abreviatura_interna="B") |
         Q(user__pessoa_vinculada_cursos__curso__abreviatura_interna="C") |
         Q(user__pessoa_vinculada_cursos__curso__abreviatura_interna="C+E") |
         Q(user__pessoa_vinculada_cursos__curso__abreviatura_interna="D") |
         Q(user__pessoa_vinculada_cursos__curso__abreviatura_interna="ADR"))
    )

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    nr_cat_b = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_cursos__curso__codigo="AG03")
    ).count()

    nr_cat_c = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_cursos__curso__codigo="AD91")
    ).count()

    nr_cat_d = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_cursos__curso__codigo="AD94")
    ).count()

    nr_cat_ce = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_cursos__curso__codigo="D92")
    ).count()

    nr_cat_adr = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_cursos__curso__codigo="A10")
    ).count()

    context = {
        "agora": agora,
        "pessoas_vinculadas": pessoas_vinculadas,
        "pessoas_vinculadas_a": pessoas_vinculadas_a,
        "pessoas_vinculadas_filter": pessoas_vinculadas_filter,
        "nr_cat_b": nr_cat_b,
        "nr_cat_c": nr_cat_c,
        "nr_cat_d": nr_cat_d,
        "nr_cat_ce": nr_cat_ce,
        "nr_cat_adr": nr_cat_adr,
    }

    return render(request, 'gestao/comum/gestao_efetivos/condutores/condutores.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_condutores(request):
    subunidades_rtm = ["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]
    classes_militares = ["Oficial", "Sargento", "Praça"]
    categorias = list(
        Cursos.objects.filter(carta_curso_viaturas=True).order_by(
            F("ordenacao_carta_curso_viaturas").asc(nulls_last=True),
            "abreviatura_interna",
            "nome",
        )
    )
    ids_categorias_disponiveis = {categoria.id for categoria in categorias}
    categorias_selecionadas = {
        int(valor) for valor in request.GET.getlist("categoria") if valor.isdigit()
    } & ids_categorias_disponiveis
    subunidades_selecionadas = [
        valor for valor in request.GET.getlist("subunidade")
        if valor in subunidades_rtm
    ]
    classes_selecionadas = [
        valor for valor in request.GET.getlist("classe")
        if valor in classes_militares
    ]
    if not classes_selecionadas:
        classes_selecionadas = ["Praça"]

    data_inicio_texto = request.GET.get("data_inicio", "")
    try:
        data_inicio = datetime.strptime(data_inicio_texto, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        data_inicio = timezone.localdate()
        data_inicio_texto = data_inicio.isoformat()

    inicio_situacoes = timezone.make_aware(
        datetime.combine(data_inicio, time.min),
        timezone.get_current_timezone(),
    )

    pessoas = PessoaVinculada.objects.filter(
        user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
        user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_rtm,
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
        user__pessoa_vinculada_identificacao__categoria_militar__extenso__in=classes_selecionadas,
        user__pessoa_vinculada_cursos__curso__carta_curso_viaturas=True,
    )
    if categorias_selecionadas:
        pessoas = pessoas.filter(
            user__pessoa_vinculada_cursos__curso_id__in=categorias_selecionadas
        )
    if subunidades_selecionadas:
        pessoas = pessoas.filter(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_selecionadas
        )

    pessoas = pessoas.select_related(
        "user",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        "user__pessoa_vinculada_gestao_contratual",
    ).distinct().order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )

    linhas = []
    totais = {categoria.id: 0 for categoria in categorias}
    for pessoa in pessoas:
        cursos_pessoa = {
            curso.curso_id
            for curso in pessoa.user.pessoa_vinculada_cursos.filter(
                curso__carta_curso_viaturas=True
            )
        }
        celulas_categorias = []
        for categoria in categorias:
            possui = categoria.id in cursos_pessoa
            celulas_categorias.append({"curso": categoria, "possui": possui})
            if possui:
                totais[categoria.id] += 1

        situacoes = pessoa.user.pessoa_vinculada_situacao_diaria_individual.filter(
            data_hora_fim__gte=inicio_situacoes,
            anulado=False,
        ).select_related("situacao_diaria").order_by("data_hora_inicio")

        linhas.append({
            "pessoa": pessoa,
            "categorias": celulas_categorias,
            "situacoes": situacoes,
        })

    context = {
        "agora": inicio_situacoes,
        "data_inicio": data_inicio_texto,
        "todas_categorias_selecionadas": (
            not categorias_selecionadas
            or len(categorias_selecionadas) == len(categorias)
        ),
        "categorias": [
            {
                "curso": categoria,
                "selecionada": (
                    not categorias_selecionadas
                    or categoria.id in categorias_selecionadas
                ),
                "total": totais[categoria.id],
            }
            for categoria in categorias
        ],
        "todas_subunidades_selecionadas": (
            not subunidades_selecionadas
            or len(subunidades_selecionadas) == len(subunidades_rtm)
        ),
        "subunidades": [
            {
                "abreviatura": subunidade,
                "selecionada": (
                    not subunidades_selecionadas
                    or subunidade in subunidades_selecionadas
                ),
            }
            for subunidade in subunidades_rtm
        ],
        "todas_classes_selecionadas": (
            len(classes_selecionadas) == len(classes_militares)
        ),
        "classes": [
            {
                "nome": classe,
                "selecionada": classe in classes_selecionadas,
            }
            for classe in classes_militares
        ],
        "linhas": linhas,
        "total_pessoas": len(linhas),
    }

    return render(
        request,
        'gestao/comum/gestao_efetivos/condutores/condutores.html',
        context,
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_administracao_controlo_licencas(request):
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
        ano_escolhido_limpo = ano
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year
        ano_escolhido_limpo = timezone.now().year

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido

    agora = timezone.now()

    ano_agora = int(timezone.now().year)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=dias_ferias_anuais)

    context = {
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'ano_atual': ano_atual,
        'ano_agora': ano_agora,
        'agora': agora,
        'ano_escolhido_limpo': ano_escolhido_limpo,
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/licencas/../templates/gestao/em/secpes/pessoal/administracao/utilizadores/controlo.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_administracao_controlo_licencas_ferias(request):
    ferias = 1
    ano = request.GET.get('ano')

    if ano != '' and ano is not None:
        ano_total = datetime.datetime.strptime(ano, "%Y")
        ano_escolhido = ano_total.year
        ano_escolhido_limpo = ano
    else:
        ano_escolhido = timezone.now().year
        ano_total = timezone.now().year
        ano_escolhido_limpo = timezone.now().year

    dias_ferias_anuais = PessoaVinculadaGestaoLicencaParaFeriasDiasAnuais.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
         Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(ano=ano_escolhido_limpo)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ano_atual = ano_escolhido

    agora = timezone.now()

    ano_agora = int(timezone.now().year)

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=dias_ferias_anuais)

    context = {
        'ferias': ferias,
        'ano_total': ano_total,
        'ano_escolhido': ano_escolhido,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'ano_atual': ano_atual,
        'ano_agora': ano_agora,
        'agora': agora,
        'ano_escolhido_limpo': ano_escolhido_limpo,
    }

    return render(request, 'gestao/em/secpes/pessoal/administracao/utilizadores/controlo_licencas.html', context)


# CONTROLO DE LICENÇAS EM SIG #

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_http_methods(["GET", "POST"])
def em_secpes_licencas_sig_separadores(request):
    separador = None
    pk = request.POST.get("id") if request.method == "POST" else request.GET.get("id")
    if pk:
        if not pk.isdecimal():
            return JsonResponse({"ok": False, "message": "Separador inválido."}, status=400)
        separador = get_object_or_404(SeparadorLicencasSIG, pk=pk)
    if request.method == "POST":
        if request.POST.get("acao") == "apagar":
            if separador is None:
                return JsonResponse({"ok": False, "message": "Escolha um separador."}, status=400)
            separador.delete()
            return JsonResponse({"ok": True})
        nome = request.POST.get("nome", "").strip()
        ids = request.POST.getlist("artigos")
        if not nome or len(nome) > 50:
            return JsonResponse({"ok": False, "message": "O nome é obrigatório e pode ter no máximo 50 caracteres."}, status=400)
        if not ids or any(not value.isdecimal() for value in ids):
            return JsonResponse({"ok": False, "message": "Selecione pelo menos um artigo."}, status=400)
        artigos = list(ArtigosPassaportes.objects.filter(pk__in=ids))
        if len(artigos) != len(set(int(value) for value in ids)):
            return JsonResponse({"ok": False, "message": "Existem artigos inválidos. Atualize a configuração."}, status=400)
        with transaction.atomic():
            separador = separador or SeparadorLicencasSIG()
            separador.nome = nome
            separador.indicacao = request.POST.get("indicacao", "").strip()
            separador.save()
            separador.artigos.set(artigos)
        return JsonResponse({"ok": True, "id": separador.pk})
    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/licencas/modals/_modal_sig_separadores.html",
        {"separador": separador, "separadores": SeparadorLicencasSIG.objects.all(),
         "artigos": ArtigosPassaportes.objects.order_by("aplicavel_a", "codigo_artigo", "id"),
         "selecionados": set(separador.artigos.values_list("id", flat=True)) if separador else set()},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


def _is_ajax_sig(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _get_ano_sig(request):
    get_ano = request.GET.get("get_ano") or request.POST.get("get_ano")

    if get_ano:
        try:
            return int(get_ano)
        except ValueError:
            return int(timezone.now().year)

    return int(timezone.now().year)


def _query_base_licencas_sig(ano_escolhido, artigos_ids=()):
    """
    Query base do controlo de licenças em SIG.

    Só traz licenças:
    - não anuladas;
    - verificadas;
    - já gozadas;
    - dos artigos selecionados no separador;
    - do ano escolhido;
    - da U/E/O Regimento de Transmissões.
    """

    return (
        PessoaVinculadaSituacaoDiariaIndividual.objects
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_foto",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_geral",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "situacao_diaria",
            "artigo",
        )
        .filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(anulado=False) &
            Q(verificacao=True) &
            Q(artigo_id__in=artigos_ids) &
            Q(data_hora_inicio__year=ano_escolhido) &
            Q(data_hora_fim__year=ano_escolhido) &
            Q(data_hora_fim__lte=timezone.now())
        )
    )


def _total_dias_licenca_sig(licenca):
    if licenca.numero_dias:
        return licenca.numero_dias

    artigo_obs = ""
    if licenca.artigo and licenca.artigo.observacoes:
        artigo_obs = licenca.artigo.observacoes

    if artigo_obs == "Artigo referidos a toque de ordem do dia útil anterior" and not licenca.continuacao_licenca:
        return licenca.dias_uteis_comeca_dia_anterior

    if artigo_obs == "Artigo referidos a toque de ordem do dia útil anterior" and licenca.continuacao_licenca:
        return licenca.dias_uteis_comeca_proprio_dia

    if artigo_obs == "Artigos a iniciar as 08h30 do 1º dia da licença (não contam os fins de semana e feriados)" and not licenca.continuacao_licenca:
        return licenca.dias_uteis_comeca_proprio_dia

    if artigo_obs == "Artigos a iniciar às 08h30 com contagem seguida dos dias (fins de semana e feriados)" and not licenca.continuacao_licenca:
        return licenca.dias_corridos_comeca_proprio_dia

    return ""


def _identificacao_licenca_sig(licenca):
    user = licenca.user
    pessoa = getattr(user, "pessoa_vinculada", None)
    identificacao = getattr(user, "pessoa_vinculada_identificacao", None)
    qualificacao = getattr(user, "pessoa_vinculada_carreira_qualificacao", None)

    posto = ""
    fps = ""
    arma = ""
    nome = ""

    if identificacao and identificacao.posto_categoria_civil:
        posto = identificacao.posto_abreviatura or ""

    if identificacao and identificacao.forma_prestacao_servico:
        fps = identificacao.forma_prestacao_servico.abreviatura or ""

    if fps == "QP":
        if qualificacao and qualificacao.arma_servico:
            arma = qualificacao.arma_servico.abreviatura or ""
    elif fps in ["RC", "RV", "RCE"]:
        arma = fps

    if pessoa:
        nome = pessoa.nome or ""

    return f"{posto} {arma} {nome}".strip()


def _subunidade_licenca_sig(licenca):
    colocacao = getattr(licenca.user, "pessoa_vinculada_colocacao", None)

    if colocacao and colocacao.subunidade:
        return colocacao.subunidade.abreviatura_interna or colocacao.subunidade.abreviatura or ""

    return ""


def _situacao_geral_licenca_sig(licenca):
    identificacao = getattr(licenca.user, "pessoa_vinculada_identificacao", None)

    if identificacao and identificacao.situacao_geral:
        return identificacao.situacao_geral.situacao_geral or ""

    return ""


def _inicio_sig_licenca(licenca):
    situacao_geral = _situacao_geral_licenca_sig(licenca)

    if situacao_geral == "Militar":
        return licenca.ferias_militares_comeca_contar

    return licenca.data_hora_inicio


def _fim_sig_licenca(licenca):
    situacao_geral = _situacao_geral_licenca_sig(licenca)

    if situacao_geral == "Militar":
        return licenca.data_hora_fim_sig

    return None


def _inicio_sig_texto_licenca(licenca):
    data = _inicio_sig_licenca(licenca)

    if data:
        return data.strftime("%d.%m.%Y")

    return ""


def _fim_sig_texto_licenca(licenca):
    situacao_geral = _situacao_geral_licenca_sig(licenca)

    if situacao_geral == "Militar":
        data = _fim_sig_licenca(licenca)
        if data:
            return data.strftime("%d.%m.%Y")
        return ""

    return "Último dia útil antes da apresentação"


def _preparar_licenca_sig(licenca):
    """
    Acrescenta atributos temporários à licença para simplificar o template.
    """

    licenca.sig_total_dias = _total_dias_licenca_sig(licenca)
    licenca.sig_identificacao = _identificacao_licenca_sig(licenca)
    licenca.sig_subunidade = _subunidade_licenca_sig(licenca)
    licenca.sig_situacao_geral = _situacao_geral_licenca_sig(licenca)
    licenca.sig_inicio_texto = _inicio_sig_texto_licenca(licenca)
    licenca.sig_fim_texto = _fim_sig_texto_licenca(licenca)

    return licenca


def _preparar_lista_licencas_sig(queryset):
    return [
        _preparar_licenca_sig(licenca)
        for licenca in queryset
    ]


def _contexto_licencas_sig(request, apenas_por_lancar=False):
    separadores = list(SeparadorLicencasSIG.objects.all())
    separador_id = request.GET.get("separador")
    separador = next((s for s in separadores if str(s.pk) == separador_id), None)
    if separador is None and separadores:
        separador = separadores[0]
    por_lancar = 1 if apenas_por_lancar else 0
    ano_escolhido = _get_ano_sig(request)

    licencas_ferias_qs = (
        _query_base_licencas_sig(ano_escolhido, separador.artigos.values_list("id", flat=True) if separador else ())
        .order_by(
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
            "data_hora_inicio",
        )
    )

    licencas_ferias_por_lancar_qs = (
        licencas_ferias_qs
        .filter(
            Q(lancado_sig=False) |
            Q(lancado_sig__isnull=True)
        )
    )

    if apenas_por_lancar:
        licencas_sig = _preparar_lista_licencas_sig(licencas_ferias_por_lancar_qs)
    else:
        licencas_sig = _preparar_lista_licencas_sig(licencas_ferias_qs)

    nr_licencas_ferias = licencas_ferias_qs.count()
    nr_licencas_ferias_por_lancar = licencas_ferias_por_lancar_qs.count()
    nr_licencas_lancadas = nr_licencas_ferias - nr_licencas_ferias_por_lancar

    ano_atual = int(timezone.now().year)
    anos = list(range(2019, ano_atual + 11))

    return {
        "separadores_sig": separadores,
        "separador_sig": separador,
        "por_lancar": por_lancar,
        "licencas_sig": licencas_sig,
        "ano_escolhido": ano_escolhido,
        "anos": anos,
        "nr_licencas_ferias": nr_licencas_ferias,
        "nr_licencas_ferias_por_lancar": nr_licencas_ferias_por_lancar,
        "nr_licencas_lancadas": nr_licencas_lancadas,
    }


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_administracao_controlo_licencas_para_ferias_sig(request):
    context = _contexto_licencas_sig(
        request,
        apenas_por_lancar=False
    )

    return render(
        request,
        "gestao/em/secpes/pessoal/controlo/licencas/sig.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_administracao_controlo_licencas_para_ferias_por_lancar_sig(request):
    context = _contexto_licencas_sig(
        request,
        apenas_por_lancar=True
    )

    return render(
        request,
        "gestao/em/secpes/pessoal/controlo/licencas/sig.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_administracao_controlo_licencas_para_ferias_sig_verificar(request, pk=None, pkk=None):
    """
    View antiga transformada em AJAX.

    GET AJAX:
        devolve modal.

    POST AJAX:
        atualiza apenas o campo lancado_sig.

    GET normal:
        redireciona para a listagem, para deixar de usar sig_verificar.html.
    """

    situacao = get_object_or_404(
        PessoaVinculadaSituacaoDiariaIndividual.objects.select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_foto",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_geral",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "situacao_diaria",
            "artigo",
        ),
        id=pkk,
        user_id=pk
    )

    situacao = _preparar_licenca_sig(situacao)

    if request.method == "POST":
        situacao.lancado_sig = request.POST.get("lancado_sig") == "on"
        situacao.save(update_fields=["lancado_sig"])

        situacao = get_object_or_404(
            PessoaVinculadaSituacaoDiariaIndividual.objects.select_related(
                "user",
                "user__pessoa_vinculada",
                "user__pessoa_vinculada_foto",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__situacao_geral",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
                "user__pessoa_vinculada_colocacao",
                "user__pessoa_vinculada_colocacao__subunidade",
                "user__pessoa_vinculada_carreira_qualificacao",
                "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
                "situacao_diaria",
                "artigo",
            ),
            id=pkk,
            user_id=pk
        )
        situacao = _preparar_licenca_sig(situacao)

        row_html = render_to_string(
            "gestao/em/secpes/pessoal/controlo/licencas/partials/_linha_sig.html",
            {
                "licenca": situacao,
                "por_lancar": int(request.POST.get("por_lancar", "0")),
            },
            request=request
        )

        remover_linha = (
                request.POST.get("por_lancar") == "1" and
                situacao.lancado_sig is True
        )

        return JsonResponse({
            "ok": True,
            "message": "Estado SIG atualizado com sucesso.",
            "licenca_id": situacao.id,
            "user_id": situacao.user_id,
            "lancado_sig": situacao.lancado_sig,
            "row_html": row_html,
            "remover_linha": remover_linha,
        })

    if not _is_ajax_sig(request):
        return HttpResponseRedirect(
            reverse("em_secpes_administracao_controlo_licencas_para_ferias_sig")
        )

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/licencas/modals/_modal_sig_verificar.html",
        {
            "situacao": situacao,
            "por_lancar": request.GET.get("por_lancar", "0"),
            "ano_escolhido": request.GET.get("get_ano", ""),
        },
        request=request
    )

    return JsonResponse({
        "ok": True,
        "html": html,
    })


# -------------------------------
# Helpers AJAX
# -------------------------------
def _json_modal_form(request, form, template_name, context_extra=None):
    context = {"form": form}
    if context_extra:
        context.update(context_extra)

    html_form = render_to_string(template_name, context, request=request)
    return JsonResponse({"success": True, "html_form": html_form})


def _json_success_reload(message="Operação realizada com sucesso."):
    return JsonResponse({"success": True, "reload": True, "message": message})


# -------------------------------
# Páginas principais
# -------------------------------
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal(request):
    designacoes = (
        NomeacaoPessoaDesignacao.objects
        .select_related("tipo")
        .prefetch_related(
            "atribuicoes__pessoa__user__pessoa_vinculada_identificacao__situacao_atual"
        )
        .all()
    )

    rows = []
    count_nao_ativos = 0
    count_designacoes_incompletas = 0

    for d in designacoes:
        atribuicoes = list(d.atribuicoes.all())

        # não ativos (se já tens esta lógica, mantém)
        has_nao_ativo = False
        for a in atribuicoes:
            if a.pessoa:
                ident = getattr(a.pessoa.user, "pessoa_vinculada_identificacao", None)
                situ = getattr(getattr(ident, "situacao_atual", None), "situacao_atual", None)
                if situ != "Ativo":
                    has_nao_ativo = True
                    count_nao_ativos += 1

        # incompletas (mantém a tua lógica)
        total_nomeados = sum(1 for a in atribuicoes if a.pessoa_id)
        is_incompleta = False
        if d.nr_elementos and d.nr_elementos > 0 and total_nomeados < d.nr_elementos:
            is_incompleta = True
            count_designacoes_incompletas += 1

        rows.append({
            "designacao": d,
            "atribuicoes": atribuicoes,
            "has_nao_ativo": has_nao_ativo,
            "is_incompleta": is_incompleta,
        })

    # ✅ pessoas ativas para o filtro (mesma regra do teu form)
    pessoas_ativas = (
        PessoaVinculada.objects
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_atual",
        )
        .filter(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__em_formacao=False,
            conta_administrativa=False,
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    context = {
        "rows": rows,
        "count_nao_ativos": count_nao_ativos,
        "count_designacoes_incompletas": count_designacoes_incompletas,
        "pessoas_ativas": pessoas_ativas,  # ✅ NOVO
    }
    return render(request, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/index.html", context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal_administracao(request):
    """
    Administração: lista Tipos e, dentro, Designações.
    """
    tipos = NomeacaoPessoaTipo.objects.prefetch_related("designacoes").all()

    context = {"tipos": tipos}
    return render(
        request,
        "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/administracao.html",
        context,
    )


# -------------------------------
# AJAX CRUD - TIPOS
# -------------------------------
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_tipo_create(request):
    if request.method == "POST":
        form = NomeacaoPessoaTipoForm(request.POST)
        if form.is_valid():
            form.save()
            return _json_success_reload("Tipo criado com sucesso.")
        return _json_modal_form(request, form, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/tipo_form.html")

    form = NomeacaoPessoaTipoForm()
    return _json_modal_form(request, form, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/tipo_form.html")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_tipo_update(request, pk):
    obj = get_object_or_404(NomeacaoPessoaTipo, pk=pk)

    if request.method == "POST":
        form = NomeacaoPessoaTipoForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return _json_success_reload("Tipo atualizado com sucesso.")
        return _json_modal_form(request, form, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/tipo_form.html")

    form = NomeacaoPessoaTipoForm(instance=obj)
    return _json_modal_form(request, form, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/tipo_form.html")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_POST
def ajax_nomeacao_tipo_delete(request, pk):
    obj = get_object_or_404(NomeacaoPessoaTipo, pk=pk)
    obj.delete()
    return _json_success_reload("Tipo apagado com sucesso.")


# -------------------------------
# AJAX CRUD - DESIGNAÇÕES
# -------------------------------
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_designacao_create(request, tipo_pk=None):
    """
    Cria designação. Se vier tipo_pk, preenche o campo tipo.
    """
    initial = {}
    if tipo_pk:
        initial["tipo"] = get_object_or_404(NomeacaoPessoaTipo, pk=tipo_pk)

    if request.method == "POST":
        form = NomeacaoPessoaDesignacaoForm(request.POST)
        if form.is_valid():
            form.save()
            return _json_success_reload("Designação criada com sucesso.")
        return _json_modal_form(request, form, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/designacao_form.html")

    form = NomeacaoPessoaDesignacaoForm(initial=initial)
    return _json_modal_form(request, form, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/designacao_form.html")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_designacao_update(request, pk):
    obj = get_object_or_404(NomeacaoPessoaDesignacao, pk=pk)

    if request.method == "POST":
        form = NomeacaoPessoaDesignacaoForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return _json_success_reload("Designação atualizada com sucesso.")
        return _json_modal_form(request, form, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/designacao_form.html")

    form = NomeacaoPessoaDesignacaoForm(instance=obj)
    return _json_modal_form(request, form, "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/designacao_form.html")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_POST
def ajax_nomeacao_designacao_delete(request, pk):
    obj = get_object_or_404(NomeacaoPessoaDesignacao, pk=pk)
    obj.delete()
    return _json_success_reload("Designação apagada com sucesso.")


# -------------------------------
# AJAX CRUD - ATRIBUIÇÕES (NOMEAÇÕES)
# -------------------------------
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_atribuicao_create(request, designacao_pk):
    designacao = get_object_or_404(NomeacaoPessoaDesignacao, pk=designacao_pk)

    if request.method == "POST":
        form = NomeacaoPessoaAtribuicaoForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.designacao = designacao  # ✅ força sempre
            obj.save()
            return _json_success_reload("Nomeação criada com sucesso.")

        return _json_modal_form(
            request,
            form,
            "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/atribuicao_form.html",
            context_extra={"designacao": designacao},
        )

    # GET
    form = NomeacaoPessoaAtribuicaoForm()
    return _json_modal_form(
        request,
        form,
        "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/atribuicao_form.html",
        context_extra={"designacao": designacao},
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_atribuicao_update(request, pk):
    obj = get_object_or_404(NomeacaoPessoaAtribuicao, pk=pk)

    if request.method == "POST":
        form = NomeacaoPessoaAtribuicaoForm(request.POST, instance=obj)
        if form.is_valid():
            updated = form.save(commit=False)
            updated.designacao = obj.designacao  # ✅ nunca perde a ligação
            updated.save()
            return _json_success_reload("Nomeação atualizada com sucesso.")

        return _json_modal_form(
            request,
            form,
            "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/atribuicao_form.html",
            context_extra={"designacao": obj.designacao},
        )

    form = NomeacaoPessoaAtribuicaoForm(instance=obj)
    return _json_modal_form(
        request,
        form,
        "gestao/em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/modals/atribuicao_form.html",
        context_extra={"designacao": obj.designacao},
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
@require_POST
def ajax_nomeacao_atribuicao_delete(request, pk):
    obj = get_object_or_404(NomeacaoPessoaAtribuicao, pk=pk)
    obj.delete()
    return _json_success_reload("Nomeação apagada com sucesso.")


from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_POST


# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------
def _render_modal_listar_pessoa(request, pessoa: PessoaVinculada, incluir_arquivadas: bool):
    infracoes = list(_infracoes_qs(pessoa, incluir_arquivadas=incluir_arquivadas))
    return render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/modal_listar_pessoa.html",
        {
            "pessoa": pessoa,
            "identificacao": _identificacao_display(pessoa),
            "infracoes": infracoes,
            "all": incluir_arquivadas,
        },
        request=request,
    )


def _pessoas_queryset():
    return (
        PessoaVinculada.objects.filter(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__em_formacao=False,
            user__pessoa_vinculada_colocacao__subunidade__isnull=False,
            conta_administrativa=False,
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )


def _identificacao_display(pessoa: PessoaVinculada) -> str:
    val = getattr(pessoa, "nim_posto_forma_arma_nome_completo", None)
    if callable(val):
        val = val()
    return val or (pessoa.nome or pessoa.user.get_username())


def _foto_urls(pessoa: PessoaVinculada) -> dict:
    """
    PessoaVinculadaFoto está ligado ao User (OneToOne), portanto:
      pessoa.user.pessoa_vinculada_foto.foto
    """
    foto_obj = getattr(pessoa.user, "pessoa_vinculada_foto", None)
    foto_url = ""
    foto_lateral_url = ""
    if foto_obj:
        if foto_obj.foto:
            foto_url = foto_obj.foto.url
        if foto_obj.foto_lateral:
            foto_lateral_url = foto_obj.foto_lateral.url
    return {"foto_url": foto_url, "foto_lateral_url": foto_lateral_url}


def _infracoes_qs(pessoa: PessoaVinculada, incluir_arquivadas: bool):
    qs = PessoaVinculadaControloAtavioApresentacao.objects.filter(user=pessoa)
    if not incluir_arquivadas:
        qs = qs.filter(arquivada=False)
    return qs.order_by("-data", "-id")


# ------------------------------------------------------------
# VIEWS
# ------------------------------------------------------------

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao(request):
    pessoas = list(_pessoas_queryset())

    rows = []
    count_1 = 0
    count_2plus = 0

    for p in pessoas:
        infracoes = list(_infracoes_qs(p, incluir_arquivadas=False)[:12])

        active_count = PessoaVinculadaControloAtavioApresentacao.objects.filter(
            user=p, arquivada=False
        ).count()

        if active_count == 1:
            count_1 += 1
        elif active_count >= 2:
            count_2plus += 1

        rows.append(
            {
                "pessoa": p,
                "identificacao": _identificacao_display(p),
                **_foto_urls(p),
                "infracoes": infracoes,
                "total_infracoes": active_count,
                "active_count": active_count,
            }
        )

    context = {
        "rows": rows,
        "count_1": count_1,
        "count_2plus": count_2plus,
    }

    return render(
        request,
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/index.html",
        context,
    )


@require_GET
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_modal_add(request, pessoa_id):
    pessoa = get_object_or_404(PessoaVinculada, id=pessoa_id)
    form = PessoaVinculadaControloAtavioApresentacaoForm()

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/modal_add.html",
        {"form": form, "pessoa": pessoa, "identificacao": _identificacao_display(pessoa)},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


@require_POST
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_add(request, pessoa_id):
    pessoa = get_object_or_404(PessoaVinculada, id=pessoa_id)
    form = PessoaVinculadaControloAtavioApresentacaoForm(request.POST)

    if not form.is_valid():
        html = render_to_string(
            "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/modal_add.html",
            {"form": form, "pessoa": pessoa, "identificacao": _identificacao_display(pessoa)},
            request=request,
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    obj = form.save(commit=False)
    obj.user = pessoa
    obj.arquivada = False
    obj.save()

    # devolver HTML atualizado da coluna infrações (pontos + total)
    infracoes = list(_infracoes_qs(pessoa, incluir_arquivadas=False)[:12])
    total = PessoaVinculadaControloAtavioApresentacao.objects.filter(user=pessoa, arquivada=False).count()

    html_infracoes = render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/col_infracoes.html",
        {"pessoa": pessoa, "infracoes": infracoes, "total_infracoes": total},
        request=request,
    )

    return JsonResponse({"ok": True, "html_infracoes": html_infracoes})


@require_GET
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_modal_listar_pessoa(request, pessoa_id):
    pessoa = get_object_or_404(PessoaVinculada, id=pessoa_id)
    incluir_arquivadas = request.GET.get("all") == "1"
    infracoes = list(_infracoes_qs(pessoa, incluir_arquivadas=incluir_arquivadas))

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/modal_listar_pessoa.html",
        {
            "pessoa": pessoa,
            "identificacao": _identificacao_display(pessoa),
            "infracoes": infracoes,
            "all": incluir_arquivadas,
        },
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


@require_GET
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_modal_listar_todas(request):
    incluir_arquivadas = request.GET.get("all") == "1"

    qs = PessoaVinculadaControloAtavioApresentacao.objects.select_related(
        "user",
        "user__user",
        "user__user__pessoa_vinculada_identificacao",
    )

    if not incluir_arquivadas:
        qs = qs.filter(arquivada=False)

    qs = qs.order_by(
        "user__user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        "-data",
        "-id",
    )

    infracoes = list(qs[:500])  # limite para não rebentar a página

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/modal_listar_todas.html",
        {"infracoes": infracoes, "all": incluir_arquivadas},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


@require_GET
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_modal_edit(request, infracao_id):
    obj = get_object_or_404(PessoaVinculadaControloAtavioApresentacao, id=infracao_id)
    form = PessoaVinculadaControloAtavioApresentacaoEditForm(instance=obj)

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/modal_edit.html",
        {
            "form": form,
            "obj": obj,
            "pessoa": obj.user,
            "identificacao": _identificacao_display(obj.user),
        },
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


@require_POST
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_edit(request, infracao_id):
    obj = get_object_or_404(PessoaVinculadaControloAtavioApresentacao, id=infracao_id)
    pessoa = obj.user

    form = PessoaVinculadaControloAtavioApresentacaoEditForm(request.POST, instance=obj)
    if not form.is_valid():
        html = render_to_string(
            "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/modal_edit.html",
            {"form": form, "obj": obj, "pessoa": pessoa, "identificacao": _identificacao_display(pessoa)},
            request=request,
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    form.save()

    # atualizar coluna infrações na tabela principal (sempre só não arquivadas)
    infracoes_top = list(_infracoes_qs(pessoa, incluir_arquivadas=False)[:12])
    total = PessoaVinculadaControloAtavioApresentacao.objects.filter(user=pessoa, arquivada=False).count()

    html_infracoes = render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/col_infracoes.html",
        {"pessoa": pessoa, "infracoes": infracoes_top, "total_infracoes": total},
        request=request,
    )

    # refrescar modal listar pessoa (respeitar toggle atual)
    incluir_arquivadas = request.POST.get("all") == "1"
    html_modal_listar = _render_modal_listar_pessoa(request, pessoa, incluir_arquivadas)

    return JsonResponse({"ok": True, "html_infracoes": html_infracoes, "html_modal_listar": html_modal_listar})


@require_POST
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_delete(request, infracao_id):
    obj = get_object_or_404(PessoaVinculadaControloAtavioApresentacao, id=infracao_id)
    pessoa = obj.user

    # para saber se o modal estava a mostrar arquivadas
    incluir_arquivadas = request.POST.get("all") == "1"

    obj.delete()

    infracoes_top = list(_infracoes_qs(pessoa, incluir_arquivadas=False)[:12])
    total = PessoaVinculadaControloAtavioApresentacao.objects.filter(user=pessoa, arquivada=False).count()

    html_infracoes = render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/col_infracoes.html",
        {"pessoa": pessoa, "infracoes": infracoes_top, "total_infracoes": total},
        request=request,
    )

    html_modal_listar = _render_modal_listar_pessoa(request, pessoa, incluir_arquivadas)

    return JsonResponse({"ok": True, "html_infracoes": html_infracoes, "html_modal_listar": html_modal_listar})


@require_GET
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_refresh(request):
    pessoas = list(_pessoas_queryset())

    rows = []
    count_1 = 0
    count_2plus = 0

    for p in pessoas:
        infracoes = list(_infracoes_qs(p, incluir_arquivadas=False)[:12])
        active_count = PessoaVinculadaControloAtavioApresentacao.objects.filter(user=p, arquivada=False).count()

        if active_count == 1:
            count_1 += 1
        elif active_count >= 2:
            count_2plus += 1

        rows.append(
            {
                "pessoa": p,
                "identificacao": _identificacao_display(p),
                **_foto_urls(p),
                "infracoes": infracoes,
                "total_infracoes": active_count,
                "active_count": active_count,
            }
        )

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/tabela.html",
        {"rows": rows, "count_1": count_1, "count_2plus": count_2plus},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django.db.models import Q
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django.contrib.auth.models import User

from modulos.pessoas.vinculadas.models import (
    PessoaVinculada,
    PessoaVinculadaIdentificacao,
    PessoaVinculadaColocacaoGeral,
)
from modulos.gestao.forms import (
    PessoaVinculadaSituacaoAtualEmMassaForm,
    PessoaVinculadaColocacaoGeralModalForm,
)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_http_methods(["POST"])
def em_secpes_pessoal_administracao_utilizadores_editar_situacao_atual_modal(request):
    ids = request.POST.getlist('ids[]') or request.POST.getlist('ids')

    if not ids:
        return JsonResponse({
            'success': False,
            'erro': 'Tem de selecionar pelo menos um utilizador.'
        })

    pessoas = PessoaVinculada.objects.filter(id__in=ids).select_related('user')

    if not pessoas.exists():
        return JsonResponse({
            'success': False,
            'erro': 'Não foi encontrado nenhum utilizador válido.'
        })

    form = PessoaVinculadaSituacaoAtualEmMassaForm()

    html = render_to_string(
        'gestao/em/secpes/pessoal/administracao/utilizadores/ajax/modal_editar_situacao_atual.html',
        {
            'form': form,
            'ids': list(pessoas.values_list('id', flat=True)),
            'pessoas': pessoas,
        },
        request=request
    )

    return JsonResponse({'success': True, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_http_methods(["POST"])
@transaction.atomic
def em_secpes_pessoal_administracao_utilizadores_editar_situacao_atual_guardar(request):
    ids = request.POST.getlist('ids')
    if not ids:
        return JsonResponse({
            'success': False,
            'erro': 'Tem de selecionar pelo menos um utilizador.'
        })

    form = PessoaVinculadaSituacaoAtualEmMassaForm(request.POST)

    pessoas = PessoaVinculada.objects.filter(id__in=ids).select_related('user')

    if not pessoas.exists():
        return JsonResponse({
            'success': False,
            'erro': 'Não foi encontrado nenhum utilizador válido.'
        })

    if form.is_valid():
        situacao_atual = form.cleaned_data['situacao_atual']

        for pessoa in pessoas:
            identificacao, _ = PessoaVinculadaIdentificacao.objects.get_or_create(user=pessoa.user)
            identificacao.situacao_atual = situacao_atual
            identificacao.save()

        return JsonResponse({
            'success': True,
            'mensagem': f'Situação atual atualizada com sucesso em {pessoas.count()} utilizador(es).'
        })

    html = render_to_string(
        'gestao/em/secpes/pessoal/administracao/utilizadores/ajax/modal_editar_situacao_atual.html',
        {
            'form': form,
            'ids': ids,
            'pessoas': pessoas,
        },
        request=request
    )

    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_http_methods(["POST"])
def em_secpes_pessoal_administracao_utilizadores_editar_colocacao_modal(request):
    ids = request.POST.getlist('ids[]') or request.POST.getlist('ids')

    if not ids:
        return JsonResponse({
            'success': False,
            'erro': 'Tem de selecionar pelo menos um utilizador.'
        })

    pessoas = PessoaVinculada.objects.filter(id__in=ids).select_related('user')

    if not pessoas.exists():
        return JsonResponse({
            'success': False,
            'erro': 'Não foi encontrado nenhum utilizador válido.'
        })

    form = PessoaVinculadaColocacaoGeralModalForm()

    html = render_to_string(
        'gestao/em/secpes/pessoal/administracao/utilizadores/ajax/modal_editar_colocacao.html',
        {
            'form': form,
            'ids': list(pessoas.values_list('id', flat=True)),
            'pessoas': pessoas,
        },
        request=request
    )

    return JsonResponse({'success': True, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_http_methods(["POST"])
@transaction.atomic
def em_secpes_pessoal_administracao_utilizadores_editar_colocacao_guardar(request):
    ids = request.POST.getlist('ids')

    if not ids:
        return JsonResponse({
            'success': False,
            'erro': 'Tem de selecionar pelo menos um utilizador.'
        })

    pessoas = PessoaVinculada.objects.filter(id__in=ids).select_related('user')

    if not pessoas.exists():
        return JsonResponse({
            'success': False,
            'erro': 'Não foi encontrado nenhum utilizador válido.'
        })

    form = PessoaVinculadaColocacaoGeralModalForm(request.POST)

    if form.is_valid():
        cleaned = form.cleaned_data

        for pessoa in pessoas:
            colocacao, _ = PessoaVinculadaColocacaoGeral.objects.get_or_create(user=pessoa.user)

            colocacao.unidade_estabelecimento_orgao = cleaned.get('unidade_estabelecimento_orgao')
            colocacao.data_colocacao_unidade_estabelecimento_orgao = cleaned.get('data_colocacao_unidade_estabelecimento_orgao')
            colocacao.ordem_servico_colocacao_unidade_estabelecimento_orgao = cleaned.get('ordem_servico_colocacao_unidade_estabelecimento_orgao')
            colocacao.subunidade = cleaned.get('subunidade')
            colocacao.data_colocacao_btm = cleaned.get('data_colocacao_btm')
            colocacao.ordem_servico_colocacao_btm = cleaned.get('ordem_servico_colocacao_btm')
            colocacao.data_colocacao_subunidade = cleaned.get('data_colocacao_subunidade')
            colocacao.ordem_servico_colocacao_subunidade = cleaned.get('ordem_servico_colocacao_subunidade')
            colocacao.gmp = cleaned.get('gmp')
            colocacao.agps = cleaned.get('agps')
            colocacao.cmd_seccmd = cleaned.get('cmd_seccmd')
            colocacao.cenge = cleaned.get('cenge')
            colocacao.compge_cmd_seccmd = cleaned.get('compge_cmd_seccmd')
            colocacao.compge_pel1 = cleaned.get('compge_pel1')
            colocacao.compge_pel2 = cleaned.get('compge_pel2')
            colocacao.compge_pel3 = cleaned.get('compge_pel3')

            colocacao.full_clean()
            colocacao.save()

        return JsonResponse({
            'success': True,
            'mensagem': f'Colocação atualizada com sucesso em {pessoas.count()} utilizador(es).'
        })

    html = render_to_string(
        'gestao/em/secpes/pessoal/administracao/utilizadores/ajax/modal_editar_colocacao.html',
        {
            'form': form,
            'ids': ids,
            'pessoas': pessoas,
        },
        request=request
    )

    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_http_methods(["POST"])
@transaction.atomic
def em_secpes_pessoal_administracao_utilizadores_apagar_em_massa(request):
    if not request.user.groups.filter(name='ADMIN Administradores').exists():
        return JsonResponse({
            'success': False,
            'erro': 'Não tem permissões para apagar utilizadores.'
        })

    ids = request.POST.getlist('ids')

    if not ids:
        return JsonResponse({
            'success': False,
            'erro': 'Tem de selecionar pelo menos um utilizador.'
        })

    pessoas = PessoaVinculada.objects.filter(id__in=ids).select_related(
        'user',
        'user__pessoa_vinculada_identificacao',
        'user__pessoa_vinculada_identificacao__situacao_atual',
    )

    if not pessoas.exists():
        return JsonResponse({
            'success': False,
            'erro': 'Não foi encontrado nenhum utilizador válido.'
        })

    bloqueados = []

    for pessoa in pessoas:
        identificacao = getattr(pessoa.user, 'pessoa_vinculada_identificacao', None)
        situacao = getattr(identificacao, 'situacao_atual', None)

        if situacao and situacao.situacao_atual == "Ativo":
            bloqueados.append(pessoa.nim_posto_forma_arma_nome_completo)

    if bloqueados:
        return JsonResponse({
            'success': False,
            'erro': 'Não é possível apagar utilizadores com Situação Atual = "Ativo".',
            'bloqueados': bloqueados
        })

    total = pessoas.count()
    users_ids = list(pessoas.values_list('user_id', flat=True))

    User.objects.filter(id__in=users_ids).delete()

    return JsonResponse({
        'success': True,
        'mensagem': f'{total} utilizador(es) apagado(s) com sucesso.'
    })


from datetime import date, datetime
from django.db.models import Count, F
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render

from modulos.gestao.decorators import admin_em_secpes_pessoal
from modulos.gestao.models import (
    PessoaVinculadaCarreiraJDLouvores,
    PostosCategoriasCivis,
)


def _parse_data_louvores(valor, data_default):
    """
    Converte uma data recebida por GET no formato YYYY-MM-DD.
    Se vier vazia ou inválida, devolve a data_default.
    """
    if not valor:
        return data_default

    try:
        return datetime.strptime(valor, "%Y-%m-%d").date()
    except ValueError:
        return data_default


def _percentagem_louvores(valor, total):
    """
    Calcula a percentagem sem casas decimais.
    Exemplo: 5 em 45 = 11%
    """
    if not total:
        return "0"

    percentagem = (valor / total) * 100
    return f"{percentagem:.0f}"


def _postos_por_classe_resumo_louvores():
    """
    Organiza os Postos/Categorias Civis por classe:
    - Oficiais
    - Sargentos
    - Praças
    - Civis

    A ordenação respeita o campo ordem do modelo PostosCategoriasCivis.
    """

    oficiais = PostosCategoriasCivis.objects.filter(
        categoriasmilitares__extenso__iexact="Oficial",
        abreviatura__in=[
            "AspOf",
            "Alf",
            "Ten",
            "Cap",
            "Maj",
            "TCor",
            "Cor",
        ]
    ).distinct().order_by("ordem", "abreviatura")

    sargentos = PostosCategoriasCivis.objects.filter(
        categoriasmilitares__extenso__iexact="Sargento"
    ).distinct().order_by("ordem", "abreviatura")

    pracas = PostosCategoriasCivis.objects.filter(
        categoriasmilitares__extenso__iexact="Praça"
    ).distinct().order_by("ordem", "abreviatura")

    civis = PostosCategoriasCivis.objects.filter(
        situacao_geral__situacao_geral__iexact="Civil"
    ).distinct().order_by("ordem", "abreviatura")

    return [
        {
            "classe": "OFICIAIS",
            "postos": list(oficiais),
        },
        {
            "classe": "SARGENTOS",
            "postos": list(sargentos),
        },
        {
            "classe": "PRAÇAS",
            "postos": list(pracas),
        },
        {
            "classe": "CIVIS",
            "postos": list(civis),
        },
    ]


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_resumo_louvores(request):
    em_secpes_pessoal = 1
    hoje = date.today()
    data_inicio_default = date(hoje.year, 1, 1)
    data_fim_default = hoje

    data_inicio = _parse_data_louvores(
        request.GET.get("data_inicio"),
        data_inicio_default
    )
    data_fim = _parse_data_louvores(
        request.GET.get("data_fim"),
        data_fim_default
    )

    if data_inicio > data_fim:
        data_inicio, data_fim = data_fim, data_inicio

    modo_louvores = request.GET.get("modo_louvores", "unidade")

    subunidades_opcoes = [
        {"valor": "CCS", "label": "CCS"},
        {"valor": "CompGE", "label": "CompGE"},
        {"valor": "BTm/CCS", "label": "CCS/BTm"},
        {"valor": "BTm/CTm", "label": "CTm"},
        {"valor": "BTm/CTmAp", "label": "CTmAp"},
    ]

    subunidades_selecionadas = request.GET.getlist("subunidades")

    if not subunidades_selecionadas:
        subunidades_selecionadas = [item["valor"] for item in subunidades_opcoes]

    for item in subunidades_opcoes:
        item["selecionado"] = item["valor"] in subunidades_selecionadas

    filtro_subunidades = Q(
        user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_selecionadas
    )

    if "CCS" in subunidades_selecionadas:
        filtro_subunidades = filtro_subunidades | Q(
            user__pessoa_vinculada_colocacao__subunidade__isnull=True
        )

    louvores_base = (
        PessoaVinculadaCarreiraJDLouvores.objects
        .filter(
            filtro_subunidades,
            data__gte=data_inicio,
            data__lte=data_fim,
            entidade__isnull=False,
            user__pessoa_vinculada__conta_administrativa=False,
        )
    )

    if modo_louvores == "unidade":
        louvores_base = louvores_base.exclude(louvor_fora_un=True)

    louvores_base = louvores_base.select_related(
        "entidade",
        "user",
        "user__pessoa_vinculada",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__categoria_militar",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
    )

    total_geral_louvores = louvores_base.count()

    classes_postos = _postos_por_classe_resumo_louvores()

    agregados = (
        louvores_base
        .values(
            "entidade_id",
            "entidade__abreviatura",
            "entidade__ordem",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil_id",
        )
        .annotate(total=Count("id"))
        .order_by("entidade__ordem", "entidade__abreviatura")
    )

    mapa_contagens = {}
    entidades_mapa = {}

    for item in agregados:
        entidade_id = item["entidade_id"]
        posto_id = item["user__pessoa_vinculada_identificacao__posto_categoria_civil_id"]
        total = item["total"]

        if entidade_id not in entidades_mapa:
            entidades_mapa[entidade_id] = {
                "id": entidade_id,
                "abreviatura": item["entidade__abreviatura"] or "Sem entidade",
                "ordem": item["entidade__ordem"] or 999999,
            }

        mapa_contagens[(entidade_id, posto_id)] = total

    entidades = sorted(
        entidades_mapa.values(),
        key=lambda x: (x["ordem"], x["abreviatura"])
    )

    linhas = []

    for entidade in entidades:
        celulas = []
        total_entidade = 0

        for grupo in classes_postos:
            for posto in grupo["postos"]:
                valor = mapa_contagens.get((entidade["id"], posto.id), 0)
                total_entidade += valor

                celulas.append({
                    "posto_id": posto.id,
                    "posto": posto.abreviatura,
                    "classe": grupo["classe"],
                    "valor": valor,
                    "percentagem": _percentagem_louvores(valor, total_geral_louvores),
                })

        linhas.append({
            "entidade": entidade,
            "celulas": celulas,
            "total_entidade": total_entidade,
            "percentagem_entidade": _percentagem_louvores(total_entidade, total_geral_louvores),
        })

    totais_por_classe = []

    for grupo in classes_postos:
        valor_classe = 0

        for posto in grupo["postos"]:
            valor_classe += sum(
                mapa_contagens.get((entidade["id"], posto.id), 0)
                for entidade in entidades
            )

        totais_por_classe.append({
            "classe": grupo["classe"],
            "colspan": len(grupo["postos"]),
            "valor": valor_classe,
            "percentagem": _percentagem_louvores(valor_classe, total_geral_louvores),
        })

    totais_por_posto = []

    for grupo in classes_postos:
        for posto in grupo["postos"]:
            valor = sum(
                mapa_contagens.get((entidade["id"], posto.id), 0)
                for entidade in entidades
            )

            totais_por_posto.append({
                "posto_id": posto.id,
                "posto": posto.abreviatura,
                "classe": grupo["classe"],
                "valor": valor,
                "percentagem": _percentagem_louvores(valor, total_geral_louvores),
            })

    em_secpes_pessoal = 1

    context = {
        "em_secpes_pessoal": em_secpes_pessoal,
        "data_inicio": data_inicio,
        "data_fim": data_fim,
        "modo_louvores": modo_louvores,
        "subunidades_opcoes": subunidades_opcoes,
        "subunidades_selecionadas": subunidades_selecionadas,
        "classes_postos": classes_postos,
        "linhas": linhas,
        "totais_por_posto": totais_por_posto,
        "totais_por_classe": totais_por_classe,
        "total_geral_louvores": total_geral_louvores,
    }

    return render(
        request,
        "gestao/comum/controlo/justica_disciplina/resumo_louvores.html",
        context
    )
