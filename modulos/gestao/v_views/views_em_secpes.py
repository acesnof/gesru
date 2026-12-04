from modulos.gestao.forms import EditarSituacaoDiariaForm
from modulos.gestao.situacoes_diarias_acoes import render_situacao_acao
from modulos.gestao.situacoes_diarias_varios import atribuicao_varios
from modulos.gestao.detalhe_pessoa import contexto_detalhe_pessoa, render_justica_perfil
from modulos.administracao.views.views_ficha_individual import resposta_ficha_individual
from django.views.decorators.http import require_GET
from django.contrib import messages
from django.shortcuts import redirect
from modulos.gestao.listas_utilizadores import pesquisar_utilizadores, resposta_lista_ajax
from modulos.pessoas.vinculadas.ordenacao import ordenar_pessoas_por_situacao
from django.http import HttpResponseRedirect
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import (
    admin_adicionar_utilizadores,
    consulta_mapa_nomeacoes,
    admin_em_secpes_pessoal,
    admin_em_secpes_pessoal_sarg_pessoal,
)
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


def _pessoas_em_admissoes():
    return PessoaVinculada.objects.filter(
        conta_administrativa=False,
        user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
        user__pessoa_vinculada_colocacao__subunidade__isnull=False,
    )


def _pode_consultar_admissoes(user):
    return admin_em_secpes_pessoal(user) or admin_em_secpes_pessoal_sarg_pessoal(user)


def _estados_admissao(dados):
    return {campo: getattr(dados, campo, False) for campo, _ in VERIFICACOES_ADMISSAO}


@login_required(login_url="/login/")
@user_passes_test(_pode_consultar_admissoes, login_url='/acesso_negado/')
@require_GET
def em_secpes_controlo_admissoes(request):
    pessoas = _pessoas_em_admissoes()
    estado = request.GET.get('estado', 'incompletos')
    if estado not in {'incompletos', 'completos', 'todos'}:
        estado = 'incompletos'
    completos = Q(**{f'user__pessoa_vinculada_outros_dados__{campo}': True for campo, _ in VERIFICACOES_ADMISSAO})
    if estado == 'completos':
        pessoas = pessoas.filter(completos)
    elif estado == 'incompletos':
        pessoas = pessoas.exclude(completos)
    pessoas = pessoas.select_related(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_identificacao__situacao_geral',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        'user__pessoa_vinculada_colocacao__subunidade',
        'user__pessoa_vinculada_foto',
        'user__pessoa_vinculada_outros_dados',
    ).order_by(F('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa').asc(nulls_last=True), 'pk')
    linhas = [{
        'pessoa': pessoa,
        'verificacoes': _estados_admissao(getattr(pessoa.user, 'pessoa_vinculada_outros_dados', None)),
    } for pessoa in pessoas]
    return render(request, 'gestao/em/secpes/pessoal/controlo/admissoes/index.html', {
        'linhas': linhas, 'estado': estado,
        'verificacoes': VERIFICACOES_ADMISSAO,
        'pode_editar': bool(admin_em_secpes_pessoal_sarg_pessoal(request.user)),
        'form_lote': VerificacoesAdmissaoLoteForm(),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
@transaction.atomic
def em_secpes_controlo_admissoes_editar(request, pk):
    pessoa = get_object_or_404(_pessoas_em_admissoes().select_related('user'), pk=pk)
    existentes = PessoaVinculadaOutrosDados.objects.filter(user_id=pessoa.user_id)
    if request.method == 'POST':
        dados = existentes.select_for_update().first()
        form = VerificacoesAdmissaoForm(request.POST, instance=dados)
        if not form.is_valid():
            return JsonResponse({'erros': dict(form.errors)}, status=400)
        alterados = form.changed_data
        if alterados:
            if dados is None:
                dados, _ = existentes.select_for_update().get_or_create(user_id=pessoa.user_id)
            for campo in alterados:
                setattr(dados, campo, form.cleaned_data[campo])
            dados.save(update_fields=alterados)
        return JsonResponse({'estados': {pessoa.pk: _estados_admissao(dados)}})
    return render(request, 'gestao/em/secpes/pessoal/controlo/admissoes/_editar.html', {
        'pessoa': pessoa,
        'form': VerificacoesAdmissaoForm(instance=existentes.first()),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
@require_POST
@transaction.atomic
def em_secpes_controlo_admissoes_lote(request):
    form = VerificacoesAdmissaoLoteForm(request.POST)
    if not form.is_valid():
        return JsonResponse({'erros': dict(form.errors)}, status=400)
    valores = request.POST.getlist('pessoas')
    if not valores or any(not v.isascii() or not v.isdecimal() or len(v) > 18 for v in valores):
        return JsonResponse({'erros': {'__all__': ['Seleciona as pessoas a editar.']}}, status=400)
    ids = {int(v) for v in valores}
    pessoas = list(_pessoas_em_admissoes().filter(pk__in=ids).values_list('pk', 'user_id').order_by('user_id'))
    if len(pessoas) != len(ids):
        return JsonResponse({'erros': {'__all__': ['A seleção mudou. Atualiza a lista e tenta novamente.']}}, status=400)
    alteracoes = {campo: valor == 'sim' for campo, valor in form.cleaned_data.items() if valor}
    estados = {}
    for pk, user_id in pessoas:
        dados, _ = PessoaVinculadaOutrosDados.objects.select_for_update().get_or_create(user_id=user_id)
        campos = [campo for campo, valor in alteracoes.items() if getattr(dados, campo) != valor]
        for campo in campos:
            setattr(dados, campo, alteracoes[campo])
        if campos:
            dados.save(update_fields=campos)
        estados[pk] = _estados_admissao(dados)
    return JsonResponse({'estados': estados})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_http_methods(['GET', 'POST'])
def em_secpes_impressao_louvores(request, pk=None):
    rascunhos = LouvorImpressao.objects.all()
    louvor = get_object_or_404(rascunhos, pk=pk) if pk else LouvorImpressao(criado_por=request.user)
    pode_apagar = bool(louvor.pk and louvor.criado_por_id == request.user.pk)
    if request.method == 'POST' and request.POST.get('acao') == 'apagar':
        if not pode_apagar:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        louvor.delete()
        return redirect('em_secpes_impressao_louvores')
    form = LouvorImpressaoForm(request.POST if request.method == 'POST' else None, instance=louvor)
    if request.method == 'POST' and form.is_valid():
        louvor = form.save()
        return redirect('em_secpes_impressao_louvor_editar', pk=louvor.pk)
    return render(request, 'gestao/em/secpes/impressao_louvores.html', {
        'form': form,
        'louvor': louvor,
        'rascunhos': rascunhos,
        'pode_apagar': pode_apagar,
    })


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
    from modulos.administracao.catalogos import catalogos_para_template
    catalogos = [catalogo for catalogo in catalogos_para_template() if catalogo['grupo'] != 'Geral']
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
    return render_secretaria(request, 'gestao/comum/pessoas_vinculadas/documentos/modelo16.html', context, area="em_secpes")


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
    # Só o pessoal ativo e com subunidade (como a lista de Pessoas Vinculadas, mas apenas ativos)
    pessoas_vinculadas = (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"],
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_identificacao__situacao_geral",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_colocacao__gmp",
            "user__pessoa_vinculada_colocacao__agps",
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa", "user__username")
    )
    nr_militares_civis_ativos_sem_guarnicao_atribuida = (
        pessoas_vinculadas
        .exclude(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        .filter(user__pessoa_vinculada_colocacao__gmp__isnull=True, user__pessoa_vinculada_colocacao__agps__isnull=True)
        .count()
    )
    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'nr_militares_civis_ativos_sem_guarnicao_atribuida': nr_militares_civis_ativos_sem_guarnicao_atribuida,
    }
    return render(request, 'gestao/em/secpes/pessoal/administracao/utilizadores/guarnicao_colocacao.html', context)


from django.db.models import F, Q
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.gestao.templates_secretarias import render_secretaria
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


PASSWORD_INICIAL_UTILIZADOR = "Porto123#"


@login_required(login_url="/login/")
@user_passes_test(admin_adicionar_utilizadores, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_adicionar(request):
    """Adicionar pessoa (modal): só NIM; a palavra-passe inicial é fixa.
    Se o NIM já existir, avisa e dá a ligação para o perfil; senão cria o utilizador e abre o perfil."""
    contexto = {"password_inicial": PASSWORD_INICIAL_UTILIZADOR, "nim": "", "erro": "", "existente": None}
    if request.method == "POST":
        nim = (request.POST.get("nim") or "").strip()
        contexto["nim"] = nim
        if not nim.isdigit() or len(nim) != 8:
            contexto["erro"] = "O NIM tem de ter 8 dígitos."
        else:
            existente = User.objects.filter(username=nim).first()
            if existente:
                contexto["existente"] = existente
                contexto["url_perfil"] = reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={"pk": existente.pk})
            else:
                with transaction.atomic():
                    utilizador = User(username=nim)
                    utilizador.set_password(PASSWORD_INICIAL_UTILIZADOR)
                    utilizador.save()  # os sinais criam os registos associados (pessoa vinculada, identificação, ...)
                return JsonResponse({
                    "success": True,
                    "url": reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={"pk": utilizador.pk}),
                })
    html = render_to_string("gestao/em/secpes/pessoal/administracao/utilizadores/modals/_adicionar.html", contexto, request=request)
    return JsonResponse({"success": False, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, user_id=pk)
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
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/dados_biograficos_geral_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/dados_biograficos_geral_editar.html',
                                 context, area="em_secpes")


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
    template = "gestao/comum/pessoas/edicao/dados_biograficos_identificacao_editar_secpes.html"

    utilizador = get_object_or_404(User, id=pk)

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        ),
        user_id=pk
    )

    pessoa_vinculada_identificacao = get_object_or_404(
        PessoaVinculadaIdentificacao.objects.select_related(
            "situacao_atual",
            "posto_categoria_civil",
        ),
        user_id=pk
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

    return render_secretaria(request, template, context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_naturalidade_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_naturalidade = get_object_or_404(PessoaVinculadaNaturalidade, user_id=pk)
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

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_naturalidade_editar.html',
                             context, area="em_secpes")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_colocacao_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, user_id=pk)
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
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/colocacao_geral_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/colocacao_geral_editar.html',
                                 context, area="em_secpes")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_residencia_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_residencia = get_object_or_404(PessoaVinculadaResidencia, user_id=pk)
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

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_residencia_editar.html',
                             context, area="em_secpes")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_contactos_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_contactos = get_object_or_404(PessoaVinculadaContactos, user_id=pk)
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

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_contactos_editar.html',
                             context, area="em_secpes")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_formacao_academica_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_formacao_academica = get_object_or_404(PessoaVinculadaFormacaoAcademica, user_id=pk)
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

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_formacao_academica_editar.html',
                             context, area="em_secpes")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_dados_biograficos_outros_dados_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_outros_dados = get_object_or_404(PessoaVinculadaOutrosDados, user_id=pk)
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

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_outros_dados_editar.html',
                             context, area="em_secpes")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_colocacao_gmp_agps_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_colocacao_gmp_agps = get_object_or_404(PessoaVinculadaColocacaoGeral, user_id=pk)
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
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/colocacao_gmp_agps_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_gmp_agps)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/colocacao_gmp_agps_editar.html',
                                 context, area="em_secpes")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_administracao_utilizadores_carreira_qualificacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_carreira_qualificacao = get_object_or_404(PessoaVinculadaCarreiraQualificacao, user_id=pk)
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
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/carreira_qualificacao_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaCarreiraQualificacaoForm(instance=pessoa_vinculada_carreira_qualificacao)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/carreira_qualificacao_editar.html',
                                 context, area="em_secpes")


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

        if carreira_qualificacao:
            if fps_abrev == "QP":
                arma = carreira_qualificacao.arma_servico
                if arma:
                    arma_servico_abrev = arma.abreviatura or ''
                    arma_servico_ordem = arma.ordem
            else:
                area = carreira_qualificacao.area_funcional
                if area:
                    arma_servico_abrev = area.abreviatura or ''
                    arma_servico_ordem = area.ordem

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
            'qualificacao': pessoa.qualificacao_abreviatura,
        })

    # Ativos mantêm a ordem de antiguidade; os restantes (Adido, Adido Permanente, Soldado Recruta...)
    # vêm a seguir, ordenados pela ordem do posto/categoria civil e depois pelo nome.
    ativos = [p for p in pessoas_info if p['situacao_atual'] == 'Ativo']
    outros = sorted((p for p in pessoas_info if p['situacao_atual'] != 'Ativo'),
                    key=lambda p: (p['posto_ordem'] if p['posto_ordem'] is not None else 10 ** 6, (p['nome'] or '').casefold()))
    pessoas_info = ativos + outros

    return render(request, 'gestao/comum/pessoas_vinculadas/lista.html', {
        'pessoas_info': pessoas_info,
        'em_secpes_pessoal': em_secpes_pessoal,
        'colunas_filtro': range(11),
    })


# Pessoas Vinculadas - Alterar Password
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_alterar_password(request, pk=None):
    pessoa = get_object_or_404(PessoaVinculada.objects.select_related("user"), user_id=pk)
    user = pessoa.user
    context = {"user": user}
    if request.method == 'POST':
        form = ChangePasswordForm(request.POST, instance=user)
        context['form'] = form
        if form.is_valid():
            form.save()
            messages.success(request, 'Password alterada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_ativas"))
        else:
            return render_situacao_acao(request, "_form_password.html", context, area="em_secpes",
                                     individual=True, pasta="gestao/comum/pessoas_vinculadas/",
                                     titulo="Alterar password",
                                     voltar_url=reverse("em_secpes_pessoas_vinculadas_ativas"))
    else:
        form = ChangePasswordForm(instance=user)
        context['form'] = form
        return render_situacao_acao(request, "_form_password.html", context, area="em_secpes",
                                     individual=True, pasta="gestao/comum/pessoas_vinculadas/",
                                     titulo="Alterar password",
                                     voltar_url=reverse("em_secpes_pessoas_vinculadas_ativas"))


# Pessoas Vinculadas - Detalhe
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoas_vinculadas_detalhe(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)
    context.update(contexto_detalhe_pessoa(context['pessoa_vinculada'], request.user, 'em_secpes_pessoa_ficha_individual'))

    return render_secretaria(
        request,
        'gestao/comum/pessoas/detalhe.html',
        context,
        area='em_secpes',
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@require_GET
def em_secpes_pessoa_ficha_individual(request, pk):
    pessoa = get_object_or_404(PessoaVinculada.objects.select_related('user'), pk=pk)
    return resposta_ficha_individual(request, pessoa)


# Pessoas Vinculadas - Dados Biográficos - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada_geral = get_object_or_404(PessoaVinculada, user_id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaForm(request.POST, instance=pessoa_vinculada_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dados biográficos gerais editados com sucesso!')
            return HttpResponseRedirect(
                reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada_geral,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/dados_biograficos_geral_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaForm(instance=pessoa_vinculada_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada_geral,
            'form': form,
            "feriados_anuais": feriados_anuais,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/dados_biograficos_geral_editar.html',
                                 context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Elementos de Identificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_dados_biograficos_identificacao_editar(request, pk=None):
    template = "gestao/comum/pessoas/edicao/dados_biograficos_identificacao_editar_secpes.html"

    utilizador = get_object_or_404(User, id=pk)

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        ),
        user_id=pk
    )

    pessoa_vinculada_identificacao = get_object_or_404(
        PessoaVinculadaIdentificacao.objects.select_related(
            "situacao_atual",
            "posto_categoria_civil",
        ),
        user_id=pk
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
                    "em_secpes_pessoas_vinculadas_detalhe",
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

    return render_secretaria(request, template, context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Foto - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_foto_editar(request, pk=None):
    from modulos.gestao.services.fotos_pessoal import editar_fotos_perfil

    return editar_fotos_perfil(request, pk, area='em_secpes')


# Pessoas Vinculadas - Dados Biográficos - Filiação - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_filiacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_filiacao = get_object_or_404(PessoaVinculadaFiliacao, user_id=pk)
    form = PessoaVinculadaFiliacaoForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_filiacao)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Filiação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_filiacao_editar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_naturalidade_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_naturalidade = get_object_or_404(PessoaVinculadaNaturalidade, user_id=pk)
    form = PessoaVinculadaNaturalidadeForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_naturalidade)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Naturalidade editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_naturalidade_editar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Estado Civil - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_estado_civil_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_estado_civil = get_object_or_404(PessoaVinculadaEstadoCivil, user_id=pk)
    form = PessoaVinculadaEstadoCivilForm(request.POST or None, request.FILES or None,
                                          instance=pessoa_vinculada_estado_civil)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Estado Civil editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_estado_civil_editar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Descendentes
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_descendentes(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)
    context['pessoa_vinculada_descendentes'] = PessoaVinculadaDescendentes.objects.filter(user_id=pk)

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_descendentes_lista.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_descendentes_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    form = PessoaVinculadaDescendentesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.user_id = pk
        instance.save()
        messages.success(request, 'Descendente adicionado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_descendentes", kwargs={'pk': pk}))
    context = {
        "pessoa_vinculada": pessoa_vinculada,
        "user": user,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_descendentes_adicionar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_descendentes_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_descendentes = get_object_or_404(PessoaVinculadaDescendentes, id=pkk, user_id=pk)
    form = PessoaVinculadaDescendentesForm(request.POST or None, request.FILES or None,
                                           instance=pessoa_vinculada_descendentes)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.user_id = pk
        instance.save()
        messages.success(request, 'Descendente editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_dados_biograficos_descendentes", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_descendentes_editar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Descendentes - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_descendentes_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_descendente = get_object_or_404(PessoaVinculadaDescendentes, id=pkk, user_id=pk)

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
    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_descendentes_apagar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Residência - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_residencia_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_residencia = get_object_or_404(PessoaVinculadaResidencia, user_id=pk)
    form = PessoaVinculadaResidenciaForm(request.POST or None, request.FILES or None,
                                         instance=pessoa_vinculada_residencia)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Residência editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_residencia_editar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Contactos - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_contactos_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_contactos = get_object_or_404(PessoaVinculadaContactos, user_id=pk)
    form = PessoaVinculadaContactosForm(request.POST or None, request.FILES or None,
                                        instance=pessoa_vinculada_contactos)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Contactos editados com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_contactos_editar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Outros Dados - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_outros_dados_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_outros_dados = get_object_or_404(PessoaVinculadaOutrosDados, user_id=pk)
    form = PessoaVinculadaOutrosDadosForm(request.POST or None, request.FILES or None,
                                          instance=pessoa_vinculada_outros_dados)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Outros dados editados com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_outros_dados_editar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Dados Biográficos - Formação Académica - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_dados_biograficos_formacao_academica_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_outros_dados = get_object_or_404(PessoaVinculadaFormacaoAcademica, user_id=pk)
    form = PessoaVinculadaFormacaoAcademicaForm(request.POST or None, request.FILES or None, instance=pessoa_vinculada_outros_dados)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Formação Académica editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
    context = {
        "user": user,
        "pessoa_vinculada": pessoa_vinculada,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/dados_biograficos_formacao_academica_editar.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Colocação - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_colocacao_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, user_id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Colocação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/colocacao_geral_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/colocacao_geral_editar.html',
                                 context, area="em_secpes")


# Pessoas Vinculadas - Colocação - GMP ou AGPS - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_colocacao_gmp_agps_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_colocacao_geral = get_object_or_404(PessoaVinculadaColocacaoGeral, user_id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaColocacaoGeralForm(request.POST, instance=pessoa_vinculada_colocacao_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Guarnição/Área editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/colocacao_gmp_agps_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaColocacaoGeralForm(instance=pessoa_vinculada_colocacao_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/colocacao_gmp_agps_editar.html',
                                 context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Geral - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_geral_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_carreira_geral = get_object_or_404(PessoaVinculadaCarreiraGeral, user_id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraGeralForm(request.POST, instance=pessoa_vinculada_carreira_geral)
        if form.is_valid():
            form.save()
            messages.success(request, 'Elementos gerais da carreira editados com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/carreira_geral_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaCarreiraGeralForm(instance=pessoa_vinculada_carreira_geral)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/carreira_geral_editar.html',
                                 context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Qualificação - Editar

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_qualificacao_editar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    pessoa_vinculada_carreira_qualificacao = get_object_or_404(PessoaVinculadaCarreiraQualificacao, user_id=pk)
    if request.method == 'POST':
        form = PessoaVinculadaCarreiraQualificacaoForm(request.POST, instance=pessoa_vinculada_carreira_qualificacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Qualificação editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_pessoas_vinculadas_detalhe", kwargs={'pk': pk}))
        else:
            context = {
                'user': user,
                'pessoa_vinculada': pessoa_vinculada,
                'form': form,
                "feriados_anuais": feriados_anuais,
            }
            return render_secretaria(request,
                                     'gestao/comum/pessoas/edicao/carreira_qualificacao_editar.html',
                                     context, area="em_secpes")
    else:
        form = PessoaVinculadaCarreiraQualificacaoForm(instance=pessoa_vinculada_carreira_qualificacao)
        context = {
            'user': user,
            'pessoa_vinculada': pessoa_vinculada,
            'form': form,
        }
        return render_secretaria(request,
                                 'gestao/comum/pessoas/edicao/carreira_qualificacao_editar.html',
                                 context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Cursos

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_cursos(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)
    context['carreira_cursos'] = PessoaVinculadaCarreiraCursos.objects.filter(user_id=pk)

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/carreira_cursos_lista.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Cursos - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_cursos_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_cursos = PessoaVinculadaCarreiraCursos.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    form = PessoaVinculadaCarreiraCursosForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.user_id = pk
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

    return render_secretaria(request, 'gestao/comum/pessoas/edicao/carreira_cursos_adicionar.html', context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Cursos - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_cursos_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    carreira_cursos = get_object_or_404(PessoaVinculadaCarreiraCursos, id=pkk, user_id=pk)
    form = PessoaVinculadaCarreiraCursosForm(request.POST or None, request.FILES or None, instance=carreira_cursos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.user_id = pk
        instance.save()
        messages.success(request, 'Curso editado com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_carreira_cursos", kwargs={'pk': pk}))

    context = {
        "user": user,
        "carreira_cursos": carreira_cursos,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request, 'gestao/comum/pessoas/edicao/carreira_cursos_editar.html', context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Cursos - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_cursos_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    carreira_cursos = get_object_or_404(PessoaVinculadaCarreiraCursos, id=pkk, user_id=pk)

    if request.method == 'POST':
        carreira_cursos.delete()
        messages.success(request, 'Curso apagado com sucesso!')

        return HttpResponseRedirect(reverse("em_secpes_carreira_cursos", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "carreira_cursos": carreira_cursos,
        }

    return render_secretaria(request, 'gestao/comum/pessoas/edicao/carreira_cursos_apagar.html', context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Certificacoes

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_certificacoes(request, pk=None):
    context = {}
    context['user'] = get_object_or_404(User, id=pk)
    context['pessoa_vinculada'] = get_object_or_404(PessoaVinculada, user_id=pk)
    context['carreira_certificacoes'] = PessoaVinculadaCarreiraCertificacoes.objects.filter(user_id=pk)

    return render_secretaria(request,
                             'gestao/comum/pessoas/edicao/carreira_certificacoes_lista.html',
                             context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Certificacoes - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_certificacoes_adicionar(request, pk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    carreira_certificacoes = PessoaVinculadaCarreiraCertificacoes.objects.all()
    user = get_object_or_404(User, id=pk)
    pessoa_vinculada = get_object_or_404(PessoaVinculada, user_id=pk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, initial={'user': pk})
    if form.is_valid():
        instance = form.save(commit=False)
        instance.user_id = pk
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

    return render_secretaria(request, 'gestao/comum/pessoas/edicao/carreira_certificacoes_adicionar.html', context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Certificacoes - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_certificacoes_editar(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    carreira_certificacoes = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, id=pkk, user_id=pk)
    form = PessoaVinculadaCarreiraCertificacoesForm(request.POST or None, request.FILES or None, instance=carreira_certificacoes)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.user_id = pk
        instance.save()
        messages.success(request, 'Certificação editada com sucesso!')
        return HttpResponseRedirect(reverse("em_secpes_carreira_certificacoes", kwargs={'pk': pk}))

    context = {
        "user": user,
        "carreira_certificacoes": carreira_certificacoes,
        "form": form,
        "feriados_anuais": feriados_anuais,
    }

    return render_secretaria(request, 'gestao/comum/pessoas/edicao/carreira_certificacoes_editar.html', context, area="em_secpes")


# Pessoas Vinculadas - Carreira - Certificacoes - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_carreira_certificacoes_apagar(request, pk=None, pkk=None):
    user = get_object_or_404(User, id=pk)
    carreira_certificacoes = get_object_or_404(PessoaVinculadaCarreiraCertificacoes, id=pkk, user_id=pk)

    if request.method == 'POST':
        carreira_certificacoes.delete()
        messages.success(request, 'Certificação apagada com sucesso!')

        return HttpResponseRedirect(reverse("em_secpes_carreira_certificacoes", kwargs={'pk': pk}))
    else:
        context = {
            "user": user,
            "carreira_certificacoes": carreira_certificacoes,
        }

    return render_secretaria(request, 'gestao/comum/pessoas/edicao/carreira_certificacoes_apagar.html', context, area="em_secpes")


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

    return render_justica_perfil(
        request,
        "gestao/comum/pessoas_vinculadas/carreira/justica_disciplina/louvores_condecoracoes.html",
        context,
        area="em_secpes",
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
    pessoas_vinculadas = (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"],
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_foto",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_formacao_academica",
            "user__pessoa_vinculada_identificacao__situacao_geral",
        )
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa", "user__username")
    )

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
    }

    return render(request, 'gestao/comum/gestao_efetivos/formacao_academica/lista.html', context)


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
            "user__pessoa_vinculada_foto",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_identificacao__situacao_geral",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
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
        'gestao/comum/gestao_efetivos/formacao_academica/estatuto.html',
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
        "gestao/comum/gestao_efetivos/formacao_academica/modal_listar_pessoas.html",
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

    if request.GET.get("atribuicao_varios") == "1":
        return atribuicao_varios(request, subunidades_permitidas, situacoes_atuais_permitidas, mostrar_formacao=True)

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

    return render_situacao_acao(request, "autorizar_verificar_em_secpes.html", context, area="em_secpes")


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
    form = EditarSituacaoDiariaForm(request.POST or None, request.FILES or None, instance=situacao)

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

    return render_situacao_acao(request, "editar_em_secpes.html", context, area="em_secpes")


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
    return render_situacao_acao(request, "apagar.html", context, area="em_secpes")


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
                  'gestao/comum/situacoes_diarias/gestao/individual/situacao/licenca/passaporte/licenca.html',
                  context)


# SECRETARIA - SITUAÇÕES DIÁRIAS - INDIVIDUAL

# Situações Diárias - Individual - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_situacoes_diarias_individual_lista(request, pk=None, vista_anterior=None):
    if vista_anterior:
        parametros = request.GET.copy()
        parametros["vista"] = vista_anterior
        lista_url = reverse("em_secpes_situacoes_diarias_individual_lista", kwargs={"pk": pk})
        return HttpResponseRedirect(f"{lista_url}?{parametros.urlencode()}")

    estado_marcacao_ferias = get_object_or_404(ControloMarcacaoFerias, id=1)
    user = get_object_or_404(User, id=pk)
    vista = request.GET.get("vista", "atuais")
    if vista not in {"atuais", "global", "anuladas"}:
        vista = "atuais"

    situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(user_id=pk)
    if vista != "global":
        situacoes = situacoes.filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmiss\u00f5es",
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=(
                "CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp",
            ),
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=(
                "Ativo", "Adido", "Adido Permanente", "Soldado Recruta",
            ),
            anulado=vista == "anuladas",
        )
    if vista == "atuais":
        situacoes = situacoes.filter(data_hora_fim__gte=timezone.now())

    situacoes = situacoes.select_related("situacao_diaria", "artigo", "artigo_faltas_civis", "gestao_dia_merito")
    context = {
        "estado_marcacao_ferias": estado_marcacao_ferias,
        "user": user,
        "vista": vista,
        "pessoas_vinculadas_filter": PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=situacoes),
    }
    return render(request, "gestao/comum/situacoes_diarias/gestao/individual/situacao/lista_em_secpes.html", context)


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

    return render_situacao_acao(request, "autorizar_verificar_em_secpes.html", context, area="em_secpes", individual=True)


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

    form = EditarSituacaoDiariaForm(request.POST or None, request.FILES or None, instance=situacao)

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

    return render_situacao_acao(request, "editar_em_secpes.html", context, area="em_secpes", individual=True)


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
    return render_situacao_acao(request, "apagar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "servico/externo/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "servico/interno/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/para_ferias/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/para_ferias/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/por_merito/com_dispensa_servicos/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/por_merito/sem_dispensa_servicos/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/junta_medica_jhi/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/falecimento_familiar/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/por_casamento/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/registada/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/protecao_na_parentalidade/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/por_motivo_transferencia/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/para_estudos/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/especial/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/ilimitada/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "licenca/outras/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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
                  'gestao/comum/situacoes_diarias/gestao/individual/situacao/licenca/passaporte/licenca.html',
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

    return render_situacao_acao(request, "dispensa/com_dispensa_servicos/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "dispensa/sem_dispensa_servicos/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "guia_marcha/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "diligencia/outras/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "diligencia/fnd/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "diligencia/curso_estagio/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "curso_estagio/externo/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "curso_estagio/interno/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "fnd/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "convalescenca/domicilio/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "convalescenca/unidade/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "cit/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


# Situações Diárias - Individual - CIT - Civis - Adicionar
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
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

    return render_situacao_acao(request, "cit/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "consulta_externa/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "baixa_hospitalar/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "ausente_sem_licenca/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "preso_detido/adicionar.html", context, area="em_secpes", individual=True)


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

    return render_situacao_acao(request, "faltas_civis/adicionar_em_secpes.html", context, area="em_secpes", individual=True)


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
                  'gestao/comum/situacoes_diarias/gestao/coletivo/situacao/licenca/proximas_licencas.html',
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
                  'gestao/comum/situacoes_diarias/gestao/coletivo/situacao/licenca/autorizar_verificar_em_secpes.html',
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
                  'gestao/comum/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/inicio/inicio.html',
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
                  'gestao/comum/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/inicio/autorizar_verificar_em_secpes.html',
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
                  'gestao/comum/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/apresentacao/apresentacao.html',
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
                  'gestao/comum/situacoes_diarias/gestao/coletivo/situacao/lancamentos_ordem_servico/apresentacao/autorizar_verificar_em_secpes.html',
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
        "gestao/comum/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/index_em_secpes.html",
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

    return render_situacao_acao(request, "adicionar.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/", titulo="Controlo anual de f\u00e9rias", individual=True, voltar_url=reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={"pk": pk}))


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

    return render_situacao_acao(request, "editar.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/", titulo="Editar dias de f\u00e9rias", individual=True, voltar_url=reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={"pk": pk}))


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

    return render_situacao_acao(request, "apagar.html", context, area="em_secpes",
                                 pasta="gestao/comum/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/controlo_anual/", titulo="Apagar dias de f\u00e9rias", individual=True, voltar_url=reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={"pk": pk}))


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
                  'gestao/comum/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/gestao_licenca_ferias_adicionar_em_secpes.html',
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
                  'gestao/comum/situacoes_diarias/gestao/individual/situacao/licenca/para_ferias/gestao_licenca_ferias_adicionar_em_secpes.html',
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

    context["user"] = get_object_or_404(User, id=pk)
    return render_situacao_acao(request, "autorizar_verificar_em_secpes.html", context, area="em_secpes",
                                voltar_url=reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))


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

    context["user"] = get_object_or_404(User, id=pk)
    return render_situacao_acao(request, "editar_em_secpes.html", context, area="em_secpes",
                                voltar_url=reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))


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
    return render_situacao_acao(request, "apagar.html", context, area="em_secpes",
                                voltar_url=reverse("em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias", kwargs={'pk': pk}))


from modulos.gestao import impedimentos  # noqa: E402

IMPEDIMENTOS_SUBUNIDADES = ('CCS', 'CompGE', 'BTm/CCS', 'BTm/CTm', 'BTm/CTmAp')


# GESTÃO DE IMPEDIMENTOS
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_impedimentos(request):
    return impedimentos.pagina(request, IMPEDIMENTOS_SUBUNIDADES)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_impedimentos_adicionar(request, pk=None):
    return impedimentos.adicionar(request, IMPEDIMENTOS_SUBUNIDADES, pk)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_impedimentos_editar(request, pk=None, pkk=None):
    return impedimentos.editar(request, IMPEDIMENTOS_SUBUNIDADES, pk, pkk)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_impedimentos_apagar(request, pk=None, pkk=None):
    return impedimentos.apagar(request, IMPEDIMENTOS_SUBUNIDADES, pk, pkk)


from django.utils.timezone import now
from datetime import datetime


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos(request):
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
            'identificacao': user.pessoa_vinculada.nim_posto_forma_arma_nome_completo if hasattr(user, 'pessoa_vinculada') else user.username,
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

    return render(request, 'gestao/comum/gestao_efetivos/requerimentos/lista.html', {
        'requerimentos': requerimentos,
        'ano_atual': ano_atual,
    })


REQUERIMENTOS_TEMPLATE_BASE = 'gestao/comum/gestao_efetivos/requerimentos'


def _requerimentos_pessoas_unidade():
    return PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False),
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões"),
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]),
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente", "Soldado Recruta"])
    )


def _requerimentos_utilizadores(requerimento=None):
    """Pessoas que podem ser escolhidas no formulário (mantém o requerente atual ao editar)."""
    filtro = Q(pessoa_vinculada__in=_requerimentos_pessoas_unidade())
    if requerimento:
        filtro |= Q(pk=requerimento.user_id)
    return (
        User.objects.filter(filtro).distinct()
        .select_related(
            'pessoa_vinculada',
            'pessoa_vinculada_identificacao__posto_categoria_civil',
            'pessoa_vinculada_identificacao__forma_prestacao_servico',
            'pessoa_vinculada_carreira_qualificacao__arma_servico',
        )
        .order_by('pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'username')
    )


def _requerimentos_proximo_numero():
    ultimo = PessoaVinculadaRequerimentos.objects.order_by('-ano', '-numero').values_list('numero', flat=True).first()
    return (ultimo or 0) + 1


def _requerimentos_resposta_form(request, form, requerimento=None):
    html = render_to_string(f'{REQUERIMENTOS_TEMPLATE_BASE}/modals/_form.html', {
        'form': form,
        'requerimento': requerimento,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_adicionar(request):
    utilizadores = _requerimentos_utilizadores()
    if request.method == 'POST':
        form = PessoaVinculadaRequerimentosForm(request.POST, utilizadores=utilizadores)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Requerimento adicionado com sucesso.'})
    else:
        form = PessoaVinculadaRequerimentosForm(utilizadores=utilizadores, initial={
            'numero': _requerimentos_proximo_numero(),
            'ano': timezone.localdate().year,
            'data_entrada': timezone.localdate(),
        })
    return _requerimentos_resposta_form(request, form)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_editar(request, pk=None, pkk=None):
    requerimento = get_object_or_404(PessoaVinculadaRequerimentos, user_id=pk, id=pkk)
    utilizadores = _requerimentos_utilizadores(requerimento)
    if request.method == 'POST':
        form = PessoaVinculadaRequerimentosForm(request.POST, instance=requerimento, utilizadores=utilizadores)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Requerimento atualizado com sucesso.'})
    else:
        form = PessoaVinculadaRequerimentosForm(instance=requerimento, utilizadores=utilizadores)
    return _requerimentos_resposta_form(request, form, requerimento)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_apagar(request, pk=None, pkk=None):
    requerimento = get_object_or_404(PessoaVinculadaRequerimentos, user_id=pk, id=pkk)
    if request.method == 'POST':
        requerimento.delete()
        return JsonResponse({'success': True, 'message': 'Requerimento apagado com sucesso.'})
    html = render_to_string(f'{REQUERIMENTOS_TEMPLATE_BASE}/modals/_apagar.html', {
        'requerimento': requerimento,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_mod16_geral(request, pk=None, pkk=None):
    feriados_anuais = FeriadosGlobal.objects.all()
    user = get_object_or_404(User, id=pk)
    requerimento = get_object_or_404(PessoaVinculadaRequerimentos, id=pkk)

    from modulos.administracao.models import AssinaturaRequerimento
    from modulos.gestao.requerimentos_pdf import (
        CAMPOS_FUNCOES, dados_assinatura, funcoes_requerente, linhas_campos,
    )
    linhas_funcoes = linhas_campos(funcoes_requerente(requerimento.user), CAMPOS_FUNCOES)
    assinaturas = [
        dict(zip(('funcao', 'nome', 'posto'), dados_assinatura(assinatura)))
        for assinatura in AssinaturaRequerimento.objects.select_related('user')
    ]

    context = {
        "user": user,
        "requerimento": requerimento,
        "feriados_anuais": feriados_anuais,
        "assinaturas": assinaturas,
        "linhas_funcoes": linhas_funcoes,

    }

    return render(request, 'gestao/comum/gestao_efetivos/requerimentos/mod16_geral.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_mod16_pdf(request, pk=None, pkk=None):
    from django.http import HttpResponse
    from modulos.administracao.models import ModeloPropostaRequerimento
    from modulos.gestao.requerimentos_pdf import SEM_PROPOSTA, gerar_modelo_d5, nome_ficheiro_modelo_d5

    requerimento = get_object_or_404(PessoaVinculadaRequerimentos, user_id=pk, id=pkk)
    # ?proposta=<id> usa esse modelo; ?proposta= (vazio) gera sem proposta;
    # sem o parâmetro mantém-se a proposta automática dos requerimentos de curso.
    proposta = None
    if 'proposta' in request.GET:
        proposta_id = request.GET['proposta']
        proposta = (
            get_object_or_404(ModeloPropostaRequerimento, pk=proposta_id).texto
            if proposta_id.isdigit() else SEM_PROPOSTA
        )
    from modulos.administracao.models import AssinaturaRequerimento
    assinatura_id = request.GET.get('assinatura', '')
    assinatura = (
        get_object_or_404(AssinaturaRequerimento.objects.select_related('user'), pk=assinatura_id)
        if assinatura_id.isdigit() else None
    )
    resposta = HttpResponse(gerar_modelo_d5(requerimento, proposta, assinatura), content_type='application/pdf')
    resposta['Content-Disposition'] = f'attachment; filename="{nome_ficheiro_modelo_d5(requerimento)}"'
    return resposta


PROPOSTAS_TEMPLATE_BASE = 'gestao/comum/gestao_efetivos/requerimentos/modals/propostas'


def _propostas_lista_html(request, proposta=None, assinatura=None):
    """Conteúdo do modal «Gerar Modelo D5»: quem assina e proposta."""
    from modulos.administracao.models import AssinaturaRequerimento, ModeloPropostaRequerimento
    from modulos.gestao.requerimentos_pdf import dados_assinatura
    assinaturas = list(AssinaturaRequerimento.objects.select_related('user'))
    for item in assinaturas:
        _, item.nome, item.posto_final = dados_assinatura(item)
    assinatura = str(assinatura or '')
    if not any(str(item.pk) == assinatura for item in assinaturas):
        assinatura = str(assinaturas[0].pk) if assinaturas else ''
    return render_to_string(f'{PROPOSTAS_TEMPLATE_BASE}/_lista.html', {
        'propostas': ModeloPropostaRequerimento.objects.all(),
        'assinaturas': assinaturas,
        'selecionada': str(proposta or ''),
        'assinatura_selecionada': assinatura,
    }, request=request)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_propostas(request):
    return JsonResponse({'success': False, 'html': _propostas_lista_html(
        request, request.GET.get('selecionada'), request.GET.get('assinatura'),
    )})


def _modal_formulario(request, form_class, template, instancia, guardado, chave):
    """Formulário dentro do modal; ao gravar devolve a lista com o registo selecionado."""
    if request.method == 'POST':
        form = form_class(request.POST, instance=instancia)
        if form.is_valid():
            objeto = form.save()
            return JsonResponse({'success': True, 'message': guardado,
                                 'html': _propostas_lista_html(request, **{chave: objeto.pk})})
    else:
        form = form_class(instance=instancia)
    html = render_to_string(f'{PROPOSTAS_TEMPLATE_BASE}/{template}', {
        'form': form, 'objeto': instancia,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


def _modal_apagar(request, instancia, template, apagado):
    if request.method == 'POST':
        instancia.delete()
        return JsonResponse({'success': True, 'message': apagado, 'html': _propostas_lista_html(request)})
    html = render_to_string(f'{PROPOSTAS_TEMPLATE_BASE}/{template}', {'objeto': instancia}, request=request)
    return JsonResponse({'success': False, 'html': html})


def _form_proposta():
    from modulos.gestao.forms import ModeloPropostaRequerimentoForm
    return ModeloPropostaRequerimentoForm


def _form_assinatura():
    from modulos.gestao.forms import AssinaturaRequerimentoForm
    return AssinaturaRequerimentoForm


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_propostas_adicionar(request):
    return _modal_formulario(request, _form_proposta(), '_form.html', None, 'Modelo de proposta guardado.', 'proposta')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_propostas_editar(request, pk):
    from modulos.administracao.models import ModeloPropostaRequerimento
    return _modal_formulario(request, _form_proposta(), '_form.html',
                             get_object_or_404(ModeloPropostaRequerimento, pk=pk), 'Modelo de proposta guardado.', 'proposta')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_propostas_apagar(request, pk):
    from modulos.administracao.models import ModeloPropostaRequerimento
    return _modal_apagar(request, get_object_or_404(ModeloPropostaRequerimento, pk=pk),
                         '_apagar.html', 'Modelo de proposta apagado.')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_assinaturas_adicionar(request):
    return _modal_formulario(request, _form_assinatura(), '_form_assinatura.html', None, 'Assinatura guardada.', 'assinatura')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_assinaturas_editar(request, pk):
    from modulos.administracao.models import AssinaturaRequerimento
    return _modal_formulario(request, _form_assinatura(), '_form_assinatura.html',
                             get_object_or_404(AssinaturaRequerimento, pk=pk), 'Assinatura guardada.', 'assinatura')


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_gestao_efetivos_requerimentos_assinaturas_apagar(request, pk):
    from modulos.administracao.models import AssinaturaRequerimento
    return _modal_apagar(request, get_object_or_404(AssinaturaRequerimento, pk=pk),
                         '_apagar_assinatura.html', 'Assinatura apagada.')


CURSOS_TEMPLATE_BASE = 'gestao/comum/gestao_efetivos/cursos_formacoes'
CURSOS_SUBUNIDADES = ["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]
CURSOS_SITUACOES = ["Ativo", "Adido", "Adido Permanente", "Soldado Recruta"]


def _cursos_anos():
    """Anos dos filtros: de 2020 até ao ano atual + 10, do mais baixo para o mais alto."""
    return list(range(2020, timezone.localdate().year + 11))


def _cursos_ano_pedido(request, predefinido=None):
    try:
        ano = int(request.GET.get('ano', ''))
    except ValueError:
        ano = predefinido or timezone.localdate().year
    return ano


def _cursos_oferecimentos_unidade():
    return PessoaVinculadaOferecimentoCursosFormacoes.objects.filter(
        user__conta_administrativa=False,
        user__user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
        user__user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=CURSOS_SUBUNIDADES,
        user__user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=CURSOS_SITUACOES,
    )


CURSOS_DIAS_LIMITE_SIG_FORM = 61   # limite SIG-Form = início do curso - 61 dias
CURSOS_TOLERANCIA_PRAZO = 15       # no ano atual, mostra também até D + 15


def _cursos_lista(request, global_):
    hoje = timezone.localdate()
    ano = _cursos_ano_pedido(request)
    cursos = ControloCursosFormacoes.objects.all()
    if global_:
        # Global: todos os cursos com início no ano escolhido
        cursos = cursos.filter(data_inicio__year=ano)
    else:
        # Principal: cursos cujo limite SIG-Form é no ano escolhido
        desvio = timedelta(days=CURSOS_DIAS_LIMITE_SIG_FORM)
        no_ano = Q(data_inicio__gte=date(ano, 1, 1) + desvio, data_inicio__lte=date(ano, 12, 31) + desvio)
        if ano == hoje.year:
            # ...e, no ano atual, os que ainda estão no prazo (D - n) ou até D + 15, sejam de que ano forem
            no_ano |= Q(data_inicio__gte=hoje - timedelta(days=CURSOS_TOLERANCIA_PRAZO) + desvio)
        cursos = cursos.filter(no_ano)
    # N.º de oferecimentos de cada curso (contados na base de dados)
    contagens = dict(
        _cursos_oferecimentos_unidade()
        .filter(curso__in=cursos)
        .values_list('curso_id')
        .annotate(total=Count('id'))
        .values_list('curso_id', 'total')
    )
    cursos = list(cursos.order_by('data_inicio', 'curso'))
    for curso in cursos:
        curso.total_oferecimentos = contagens.get(curso.pk, 0)
        # Prazo face ao limite SIG-Form: negativo = faltam dias (D - n), 0 = D, positivo = ultrapassado (D + n)
        curso.prazo = (hoje - curso.data_limite_sig_form).days if curso.data_inicio else None
    cursos.sort(key=lambda c: (c.prazo is None, c.prazo if c.prazo is not None else 0, c.data_inicio or hoje, c.curso or ''))
    return {
        'cursos_formacoes': cursos,
        'cf_global': 1 if global_ else 0,
        'ano': ano,
        'anos': _cursos_anos(),
        'hoje': hoje,
    }


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes(request):
    return render(request, f'{CURSOS_TEMPLATE_BASE}/lista_em_secpes.html', _cursos_lista(request, False))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_global(request):
    return render(request, f'{CURSOS_TEMPLATE_BASE}/lista_em_secpes.html', _cursos_lista(request, True))


def _curso_modal_form(request, instancia):
    """Adicionar/editar curso/formação no modal (JSON {success, html})."""
    if request.method == 'POST':
        form = ControloCursosFormacoesForm(request.POST, instance=instancia)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Curso/Formação guardado.'})
    else:
        form = ControloCursosFormacoesForm(instance=instancia)
    html = render_to_string(f'{CURSOS_TEMPLATE_BASE}/modals/_form.html', {'form': form, 'curso': instancia}, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_adicionar(request):
    return _curso_modal_form(request, None)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_editar(request, pk=None):
    return _curso_modal_form(request, get_object_or_404(ControloCursosFormacoes, id=pk))


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_apagar(request, pk=None):
    curso = get_object_or_404(ControloCursosFormacoes, id=pk)
    if request.method == 'POST':
        curso.delete()
        return JsonResponse({'success': True, 'message': 'Curso/Formação apagado.'})
    html = render_to_string(f'{CURSOS_TEMPLATE_BASE}/modals/_apagar.html', {
        'curso': curso,
        'total_oferecimentos': curso.pessoavinculadaoferecimentocursosformacoes_set.count(),
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_pre_requisitos(request, pk=None):
    """Pré-requisitos do curso num modal (JSON {success, html}), com botão para imprimir."""
    import re as _re
    curso_formacao = get_object_or_404(ControloCursosFormacoes, id=pk)
    texto = curso_formacao.pre_requisitos or ''
    # Muda de linha depois de «:» e antes de « - » (os hífenes dentro das palavras ficam)
    texto = _re.sub(r':\s*', ':\n', texto)
    texto = _re.sub(r'(?:^|\s+)-\s*', '\n- ', texto)
    linhas = [linha.strip() for linha in texto.split('\n') if linha.strip()]
    html = render_to_string(f'{CURSOS_TEMPLATE_BASE}/modals/_pre_requisitos.html', {
        'curso': curso_formacao, 'linhas': linhas,
    }, request=request)
    return JsonResponse({'success': False, 'html': html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_cursos_formacoes_oferecimentos_lista(request):
    hoje = timezone.localdate()
    curso_escolhido = None
    get_curso = request.GET.get('curso') or ''
    if get_curso.isdigit():
        curso_escolhido = ControloCursosFormacoes.objects.filter(pk=int(get_curso)).first()
    # Com um curso escolhido (ex.: vindo da lista de cursos), o ano é o do início desse curso
    predefinido = curso_escolhido.data_inicio.year if curso_escolhido and curso_escolhido.data_inicio else None
    ano = _cursos_ano_pedido(request, predefinido) if 'ano' in request.GET else (predefinido or hoje.year)

    oferecimentos = (
        _cursos_oferecimentos_unidade()
        .filter(curso__data_inicio__year=ano)
        .select_related(
            'curso',
            'user__user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'user__user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'user__user__pessoa_vinculada_identificacao__situacao_geral',
            'user__user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'user__user__pessoa_vinculada_colocacao__subunidade',
        )
        .order_by('curso__data_inicio', 'curso__curso', 'prioridade', 'data_oferecimento')
    )
    if curso_escolhido:
        oferecimentos = oferecimentos.filter(curso=curso_escolhido)

    cursos = ControloCursosFormacoes.objects.filter(data_inicio__year=ano).order_by('data_inicio', 'curso')

    context = {
        "hoje": hoje,
        "ano": ano,
        "anos": _cursos_anos(),
        "cursos": cursos,
        "curso_escolhido": curso_escolhido,
        "oferecimentos": oferecimentos,
    }

    return render(request, f'{CURSOS_TEMPLATE_BASE}/lista_oferecimentos_em_secpes.html', context)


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
    context["sig_pode_verificar"] = bool(admin_em_secpes_pessoal(request.user))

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
    context["sig_pode_verificar"] = bool(admin_em_secpes_pessoal(request.user))

    return render(
        request,
        "gestao/em/secpes/pessoal/controlo/licencas/sig.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
@require_POST
def em_secpes_licencas_sig_verificar_lote(request):
    ano = _get_ano_sig(request)
    por_lancar = request.POST.get("por_lancar") == "1"
    estado = request.POST.get("estado")
    separador_id = request.POST.get("separador", "")
    try:
        separador_pk = int(separador_id)
        ids = {int(valor) for valor in request.POST.get("licencas", "").split(",") if valor}
    except ValueError:
        ids = set()
        separador_pk = None

    separador = SeparadorLicencasSIG.objects.filter(pk=separador_pk).first()
    if separador and ids and estado in {"lancado", "por_lancar"}:
        licencas = _query_base_licencas_sig(
            ano, separador.artigos.values_list("id", flat=True)
        ).filter(pk__in=ids)
        if por_lancar:
            licencas = licencas.filter(Q(lancado_sig=False) | Q(lancado_sig__isnull=True))
        lancado = estado == "lancado"
        atualizadas = licencas.exclude(lancado_sig=lancado).update(lancado_sig=lancado)
        messages.success(request, f"Estado SIG atualizado em {atualizadas} licença(s).", extra_tags="sig-lote")
    else:
        messages.error(request, "Selecione as licenças e o estado a aplicar.", extra_tags="sig-lote")

    rota = (
        "em_secpes_administracao_controlo_licencas_para_ferias_por_lancar_sig"
        if por_lancar else "em_secpes_administracao_controlo_licencas_para_ferias_sig"
    )
    destino = f"{reverse(rota)}?get_ano={ano}"
    if separador:
        destino += f"&separador={separador.pk}"
    return HttpResponseRedirect(destino)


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
        estado_anterior = bool(situacao.lancado_sig)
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
                "sig_pode_verificar": True,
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
            "estado_alterado": estado_anterior != situacao.lancado_sig,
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
from django.db.models import Prefetch  # noqa: E402

NOMEACAO_TEMPLATE_BASE = "gestao/comum/gestao_efetivos/nomeacao_pessoal"
NOMEACAO_RELACOES_PESSOA = (
    "pessoa__user",
    "pessoa__user__pessoa_vinculada_identificacao__situacao_atual",
    "pessoa__user__pessoa_vinculada_identificacao__posto_categoria_civil",
    "pessoa__user__pessoa_vinculada_identificacao__forma_prestacao_servico",
    "pessoa__user__pessoa_vinculada_carreira_qualificacao__arma_servico",
)


def _nomeacao_em_funcoes(atribuicao, hoje):
    """Ocupa a posição enquanto não tiver data de fim (ou enquanto a data de fim não passar)."""
    return not atribuicao.data_fim or atribuicao.data_fim >= hoje


def _nomeacao_pessoa_ativa(atribuicao):
    # «Ignorar Situação Atual»: nomeação válida de quem não é elemento ativo da Unidade (sem alerta).
    if atribuicao.ignorar_situacao_atual:
        return True
    ident = getattr(getattr(atribuicao.pessoa, "user", None), "pessoa_vinculada_identificacao", None) if atribuicao.pessoa else None
    return getattr(getattr(ident, "situacao_atual", None), "situacao_atual", None) == "Ativo"


def _nomeacao_ordem(atribuicao, hoje):
    """Primeiro quem está em funções, depois quem já terminou; dentro de cada grupo,
    os ativos pelo código de antiguidade relativa e os restantes pela ordem do posto."""
    ident = getattr(getattr(atribuicao.pessoa, "user", None), "pessoa_vinculada_identificacao", None) if atribuicao.pessoa else None
    ativo = _nomeacao_pessoa_ativa(atribuicao)
    if ativo:
        chave = float(getattr(ident, "codigo_antiguidade_relativa", None) or 999999)
    else:
        chave = float(getattr(getattr(ident, "posto_categoria_civil", None), "ordem", None) or 999999)
    return (not _nomeacao_em_funcoes(atribuicao, hoje), not ativo, chave, atribuicao.pk)


def _nomeacao_designacoes(incluir_desativados=False):
    qs = (
        NomeacaoPessoaDesignacao.objects
        .select_related("tipo")
        .prefetch_related(Prefetch(
            "atribuicoes",
            queryset=NomeacaoPessoaAtribuicao.objects.select_related(*NOMEACAO_RELACOES_PESSOA),
        ))
        .order_by("tipo__tipo", "designacao")
    )
    if not incluir_desativados:
        qs = qs.filter(desativado=False).exclude(tipo__desativado=True)
    return qs


# -------------------------------
# Páginas principais
# -------------------------------
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal(request):
    hoje = timezone.localdate()
    rows = []
    count_nao_ativos = 0
    count_ignorar = 0
    count_designacoes_incompletas = 0

    for d in _nomeacao_designacoes():
        # Designações com data de término alcançada estão no Histórico.
        if d.terminada(hoje):
            continue
        # Só quem ocupa a posição: a nomeação termina apenas com data de fim.
        atribuicoes = sorted(
            (a for a in d.atribuicoes.all() if _nomeacao_em_funcoes(a, hoje)),
            key=lambda a: _nomeacao_ordem(a, hoje),
        )
        nao_ativos = 0
        for a in atribuicoes:
            a.pessoa_ativa = not a.pessoa or _nomeacao_pessoa_ativa(a)
            nao_ativos += not a.pessoa_ativa
        count_nao_ativos += nao_ativos
        ignorar = sum(1 for a in atribuicoes if a.pessoa_id and a.ignorar_situacao_atual)
        count_ignorar += ignorar

        total_nomeados = sum(1 for a in atribuicoes if a.pessoa_id)
        is_incompleta = bool(d.nr_elementos and total_nomeados < d.nr_elementos)
        count_designacoes_incompletas += is_incompleta

        rows.append({
            "designacao": d,
            "atribuicoes": atribuicoes,
            "has_nao_ativo": nao_ativos > 0,
            "has_ignorar": ignorar > 0,
            "is_incompleta": is_incompleta,
        })

    context = {
        "rows": rows,
        "count_nao_ativos": count_nao_ativos,
        "count_ignorar": count_ignorar,
        "count_designacoes_incompletas": count_designacoes_incompletas,
    }
    return render(request, f"{NOMEACAO_TEMPLATE_BASE}/index.html", context)


def _nomeacao_historico_contexto(request):
    hoje = timezone.localdate()
    incluir_desativados = request.GET.get("desativados") == "1"
    tipo_id = request.GET.get("tipo", "")
    designacao_id = request.GET.get("designacao", "")

    tipos = NomeacaoPessoaTipo.objects.order_by("tipo")
    designacoes_filtro = NomeacaoPessoaDesignacao.objects.select_related("tipo").order_by("tipo__tipo", "designacao")
    if not incluir_desativados:
        tipos = tipos.filter(desativado=False)
        designacoes_filtro = designacoes_filtro.filter(desativado=False).exclude(tipo__desativado=True)

    designacoes = _nomeacao_designacoes(incluir_desativados)
    if tipo_id.isdigit():
        designacoes = designacoes.filter(tipo_id=tipo_id)
    if designacao_id.isdigit():
        designacoes = designacoes.filter(pk=designacao_id)

    rows = []
    total_registos = 0
    for d in designacoes:
        atribuicoes = sorted(d.atribuicoes.all(), key=lambda a: _nomeacao_ordem(a, hoje))
        for a in atribuicoes:
            a.em_funcoes = _nomeacao_em_funcoes(a, hoje)
            a.pessoa_ativa = not a.pessoa or _nomeacao_pessoa_ativa(a)
        total_registos += len(atribuicoes)
        rows.append({
            "designacao": d,
            "atribuicoes": atribuicoes,
            "desativada": d.desativado or bool(d.tipo and d.tipo.desativado),
            "terminada": d.terminada(hoje),
        })

    return {
        "rows": rows,
        "tipos": tipos,
        "designacoes_filtro": designacoes_filtro,
        "tipo_id": tipo_id,
        "designacao_id": designacao_id,
        "incluir_desativados": incluir_desativados,
        "total_registos": total_registos,
        "tipo_escolhido": tipos.filter(pk=tipo_id).first() if tipo_id.isdigit() else None,
        "designacao_escolhida": designacoes_filtro.filter(pk=designacao_id).first() if designacao_id.isdigit() else None,
    }


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal_historico(request):
    contexto = _nomeacao_historico_contexto(request)
    contexto["query_string"] = request.GET.urlencode()
    return render(request, f"{NOMEACAO_TEMPLATE_BASE}/historico.html", contexto)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal_historico_imprimir(request):
    contexto = _nomeacao_historico_contexto(request)
    contexto["hoje"] = timezone.localdate()
    return render(request, f"{NOMEACAO_TEMPLATE_BASE}/historico_imprimir.html", contexto)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal_administracao(request):
    """
    Administração: lista Tipos e, dentro, Designações (incluindo as desativadas).
    """
    tipos = NomeacaoPessoaTipo.objects.prefetch_related(
        Prefetch("designacoes", queryset=NomeacaoPessoaDesignacao.objects.order_by("designacao"))
    ).order_by("tipo")

    context = {"tipos": tipos}
    return render(request, f"{NOMEACAO_TEMPLATE_BASE}/administracao.html", context)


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
        return _json_modal_form(request, form, "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/tipo_form.html")

    form = NomeacaoPessoaTipoForm()
    return _json_modal_form(request, form, "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/tipo_form.html")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_tipo_update(request, pk):
    obj = get_object_or_404(NomeacaoPessoaTipo, pk=pk)

    if request.method == "POST":
        form = NomeacaoPessoaTipoForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return _json_success_reload("Tipo atualizado com sucesso.")
        return _json_modal_form(request, form, "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/tipo_form.html")

    form = NomeacaoPessoaTipoForm(instance=obj)
    return _json_modal_form(request, form, "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/tipo_form.html")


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
        return _json_modal_form(request, form, "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/designacao_form.html")

    form = NomeacaoPessoaDesignacaoForm(initial=initial)
    return _json_modal_form(request, form, "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/designacao_form.html")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_designacao_update(request, pk):
    obj = get_object_or_404(NomeacaoPessoaDesignacao, pk=pk)

    if request.method == "POST":
        form = NomeacaoPessoaDesignacaoForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            return _json_success_reload("Designação atualizada com sucesso.")
        return _json_modal_form(request, form, "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/designacao_form.html")

    form = NomeacaoPessoaDesignacaoForm(instance=obj)
    return _json_modal_form(request, form, "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/designacao_form.html")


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
@user_passes_test(consulta_mapa_nomeacoes, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal_mapa(request):
    """Distribuição dos militares da Unidade no mundo (FND/END/Cargos no Estrangeiro)."""
    return render(request, NOMEACAO_TEMPLATE_BASE + "/mapa.html", _mapa_nomeacoes_contexto(request))


NOMES_CATEGORIAS_MAPA = {1: "Oficial", 2: "Sargento", 3: "Praça"}


def _mapa_nomeacoes_contexto(request):
    """Dados do mapa e do relatório: forças destacadas (no terreno) e em aprontamento.
    Uma designação só conta como destacada depois da data de chegada ao TO (comparada com o dia escolhido)."""
    from datetime import date as _date
    from django.templatetags.static import static as _static
    from modulos.administracao.models import CategoriasMilitares

    try:
        dia = _date.fromisoformat(request.GET.get("data", ""))
    except ValueError:
        dia = timezone.localdate()

    # posto -> 1 Oficial, 2 Sargento, 3 Praça
    categoria_por_posto = {}
    for categoria in CategoriasMilitares.objects.prefetch_related("postos_categorias_civis"):
        for posto in categoria.postos_categorias_civis.all():
            categoria_por_posto.setdefault(posto.pk, int(categoria.ordem or 0))

    designacoes = (
        NomeacaoPessoaDesignacao.objects
        .filter(tipo__fnd_end_cargos_estrangeiro=True, tipo__desativado=False, desativado=False)
        .exclude(pais="")
        .exclude(data_termino__lte=dia)
        .select_related("tipo", "unidade_aprontadora")
        .prefetch_related(Prefetch(
            "atribuicoes",
            queryset=NomeacaoPessoaAtribuicao.objects.select_related(*NOMEACAO_RELACOES_PESSOA, "pessoa__user__pessoa_vinculada_colocacao__subunidade"),
        ))
        .order_by("pais", "designacao")
    )

    def entrada(d, militares, chegada, fnd):
        militares = sorted(militares, key=lambda a: _nomeacao_ordem(a, dia))
        contagem = {1: 0, 2: 0, 3: 0}
        pessoas, militares_info = [], []
        for a in militares:
            ident = getattr(a.pessoa.user, "pessoa_vinculada_identificacao", None)
            cat = categoria_por_posto.get(getattr(ident, "posto_categoria_civil_id", None), 0)
            if cat in contagem:
                contagem[cat] += 1
            chegada_propria = a.data_chegada_pais if (not fnd and a.data_chegada_pais and a.data_chegada_pais != chegada) else None
            texto = a.pessoa.nim_posto_forma_arma_primeiro_e_ultimo_nome
            if chegada_propria:
                texto += f" · chegada a {chegada_propria:%d/%m/%Y}"
            pessoas.append(texto)
            # END / Cargo Internacional: cada militar tem a sua data de chegada (sem ela, vale a da designação)
            chegada_militar = None if fnd else (a.data_chegada_pais or d.data_chegada_to)
            militares_info.append({
                "identificacao": a.pessoa.nim_posto_forma_arma_nome_completo,
                "categoria": NOMES_CATEGORIAS_MAPA.get(cat, "—"),
                "chegada": chegada_militar.strftime("%d/%m/%Y") if chegada_militar else "",
            })
        return {
            "id": d.pk,
            "pais": d.pais.upper(),
            "pais_nome": d.get_pais_display(),
            "bandeira": _static(d.bandeira),
            "designacao": d.designacao,
            "tipo": d.tipo.tipo if d.tipo else "",
            "categoria": d.get_categoria_estrangeiro_display() or "FND",
            "militares": militares_info,
            "fnd": fnd,
            "chegada": chegada.strftime("%d/%m/%Y") if chegada else "",
            "unidade": (d.unidade_aprontadora.abreviatura or d.unidade_aprontadora.nome) if fnd and d.unidade_aprontadora else "",
            "oficiais": contagem[1], "sargentos": contagem[2], "pracas": contagem[3],
            "pessoas": pessoas,
        }

    no_terreno, aprontamento = [], []
    for d in designacoes:
        # Nomeações em funções no dia escolhido (designações sem ninguém não aparecem no mapa)
        em_funcoes = [
            a for a in d.atribuicoes.all()
            if a.pessoa_id and (not a.data or a.data <= dia) and (not a.data_fim or a.data_fim >= dia)
        ]
        if not em_funcoes:
            continue
        if d.categoria_estrangeiro in (NomeacaoPessoaDesignacao.CATEGORIA_END, NomeacaoPessoaDesignacao.CATEGORIA_CARGO):
            # END / Cargo Internacional: conta cada militar a partir da sua data de chegada ao País
            # (sem data na nomeação, vale a data de chegada ao TO da designação)
            chegada_de = lambda a: a.data_chegada_pais or d.data_chegada_to
            militares = [a for a in em_funcoes if chegada_de(a) and chegada_de(a) <= dia]
            if militares:
                no_terreno.append(entrada(d, militares, min(chegada_de(a) for a in militares), False))
        elif d.data_chegada_to and d.data_chegada_to <= dia:
            # FND no Teatro de Operações
            no_terreno.append(entrada(d, em_funcoes, d.data_chegada_to, True))
        else:
            # FND em aprontamento: ainda não chegou ao TO (ligada a Portugal)
            aprontamento.append(entrada(d, em_funcoes, d.data_chegada_to, True))

    def resumo(lista):
        return {
            "designacoes": len(lista),
            "paises": len({x["pais"] for x in lista}),
            "oficiais": sum(x["oficiais"] for x in lista),
            "sargentos": sum(x["sargentos"] for x in lista),
            "pracas": sum(x["pracas"] for x in lista),
            "total": sum(x["oficiais"] + x["sargentos"] + x["pracas"] for x in lista),
        }

    context = {
        "dia": dia,
        "mapa_dados": {"terreno": no_terreno, "aprontamento": aprontamento},
        "resumo_terreno": resumo(no_terreno),
        "resumo_aprontamento": resumo(aprontamento),
    }
    context["resumos"] = [("terreno", context["resumo_terreno"]), ("aprontamento", context["resumo_aprontamento"])]
    r_t, r_a = context["resumo_terreno"], context["resumo_aprontamento"]
    context["resumo_total"] = {
        chave: r_t[chave] + r_a[chave] for chave in ("designacoes", "oficiais", "sargentos", "pracas", "total")
    }
    # Quadros por país (de destino): forças destacadas e forças em aprontamento
    def quadro_por_pais(lista):
        por_pais = {}
        for x in lista:
            linha = por_pais.setdefault(x["pais"], {"pais_nome": x["pais_nome"], "designacoes": 0, "oficiais": 0, "sargentos": 0, "pracas": 0})
            linha["designacoes"] += 1
            for chave in ("oficiais", "sargentos", "pracas"):
                linha[chave] += x[chave]
        for linha in por_pais.values():
            linha["total"] = linha["oficiais"] + linha["sargentos"] + linha["pracas"]
        return sorted(por_pais.values(), key=lambda l: l["pais_nome"])

    context["quadro_paises"] = quadro_por_pais(no_terreno)
    context["quadro_paises_aprontamento"] = quadro_por_pais(aprontamento)
    return context


@login_required(login_url="/login/")
@user_passes_test(consulta_mapa_nomeacoes, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal_mapa_imprimir(request):
    """Relatório para imprimir: quadro quantitativo e lista nominal das forças destacadas e em aprontamento."""
    context = _mapa_nomeacoes_contexto(request)
    context["agora"] = timezone.localtime()
    return render(request, NOMEACAO_TEMPLATE_BASE + "/mapa_imprimir.html", context)


@login_required(login_url="/login/")
@user_passes_test(consulta_mapa_nomeacoes, login_url="/acesso_negado/")
def em_secpes_gestao_efetivos_nomeacao_pessoal_mapa_excel(request):
    """O mesmo relatório em Excel: folha «Resumo» (quantitativos) e folha «Nominal»."""
    from django.http import HttpResponse
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    context = _mapa_nomeacoes_contexto(request)
    dia = context["dia"]
    livro = Workbook()
    negrito = Font(bold=True)
    cabecalho = PatternFill("solid", fgColor="E9ECEF")
    fino = Side(style="thin", color="BBBBBB")
    caixa = Border(left=fino, right=fino, top=fino, bottom=fino)

    def tabela(folha, linha, titulos, linhas, larguras=None):
        for coluna, titulo in enumerate(titulos, start=1):
            celula = folha.cell(row=linha, column=coluna, value=titulo)
            celula.font, celula.fill, celula.border = negrito, cabecalho, caixa
        for valores in linhas:
            linha += 1
            for coluna, valor in enumerate(valores, start=1):
                celula = folha.cell(row=linha, column=coluna, value=valor)
                celula.border = caixa
                celula.alignment = Alignment(vertical="top", wrap_text=True)
        return linha + 2

    def classificar(folha):
        """Classificação de segurança: RESERVADO na 1.ª linha e no cabeçalho/rodapé de impressão."""
        folha["A1"] = "RESERVADO"
        folha["A1"].font = Font(bold=True, size=12, color="D00000")
        for cabecalho_impressao in (folha.oddHeader, folha.oddFooter, folha.evenHeader, folha.evenFooter):
            cabecalho_impressao.center.text = "RESERVADO"
            cabecalho_impressao.center.font = "Arial,Bold"
            cabecalho_impressao.center.color = "D00000"

    # Folha 1: quantitativos
    resumo = livro.active
    resumo.title = "Resumo"
    classificar(resumo)
    resumo["A2"] = f"FND/END/Cargos Internacionais - situação em {dia:%d/%m/%Y}"
    resumo["A2"].font = Font(bold=True, size=13)
    r_t, r_a, r_tot = context["resumo_terreno"], context["resumo_aprontamento"], context["resumo_total"]
    linha = tabela(resumo, 4, ["Situação", "Forças", "Oficiais", "Sargentos", "Praças", "Total"], [
        ["Destacadas", r_t["designacoes"], r_t["oficiais"], r_t["sargentos"], r_t["pracas"], r_t["total"]],
        ["Em aprontamento", r_a["designacoes"], r_a["oficiais"], r_a["sargentos"], r_a["pracas"], r_a["total"]],
        ["Total fora da unidade", r_tot["designacoes"], r_tot["oficiais"], r_tot["sargentos"], r_tot["pracas"], r_tot["total"]],
    ])
    for coluna in range(1, 7):
        resumo.cell(row=7, column=coluna).font = negrito
    for titulo, quadro in (("Forças destacadas por país", context["quadro_paises"]),
                           ("Forças em aprontamento por país (destino)", context["quadro_paises_aprontamento"])):
        if quadro:
            resumo.cell(row=linha, column=1, value=titulo).font = negrito
            linha = tabela(resumo, linha + 1, ["País", "Forças", "Oficiais", "Sargentos", "Praças", "Total"], [
                [p["pais_nome"], p["designacoes"], p["oficiais"], p["sargentos"], p["pracas"], p["total"]]
                for p in quadro
            ])
    for coluna, largura in enumerate([28, 10, 10, 11, 10, 10], start=1):
        resumo.column_dimensions[get_column_letter(coluna)].width = largura

    # Folha 2: nominal
    nominal = livro.create_sheet("Nominal")
    classificar(nominal)
    linhas = []
    for situacao, lista in (("Destacada", context["mapa_dados"]["terreno"]), ("Em aprontamento", context["mapa_dados"]["aprontamento"])):
        for forca in lista:
            for militar in forca["militares"]:
                linhas.append([
                    situacao, forca["categoria"], forca["designacao"], forca["pais_nome"],
                    militar["chegada"] or forca["chegada"], forca["unidade"],
                    militar["categoria"], militar["identificacao"],
                ])
    tabela(nominal, 2, ["Situação", "Tipo", "Força/Designação", "Destino", "Chegada ao TO", "Un aprontadora", "Categoria", "Identificação"], linhas)
    for coluna, largura in enumerate([16, 18, 26, 22, 14, 14, 11, 55], start=1):
        nominal.column_dimensions[get_column_letter(coluna)].width = largura
    nominal.freeze_panes = "A3"

    resposta = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    resposta["Content-Disposition"] = f'attachment; filename="FND_END_Cargos_{dia:%Y%m%d}.xlsx"'
    livro.save(resposta)
    return resposta


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_pessoas(request):
    """Pesquisa de pessoas (todas, ativas ou não) para «Ignorar Situação Atual». Formato Select2."""
    from modulos.gestao.forms import NOMEACAO_PESSOA_RELACOES, nomeacao_pessoas_ativas

    termos = (request.GET.get("q") or "").split()
    if not termos or len("".join(termos)) < 2:
        return JsonResponse({"results": []})
    pessoas = PessoaVinculada.objects.filter(conta_administrativa=False)
    for termo in termos:
        pessoas = pessoas.filter(
            Q(user__username__icontains=termo) | Q(nome__icontains=termo) | Q(apelido_em_uso__icontains=termo)
        )
    pessoas = list(
        pessoas.select_related(*NOMEACAO_PESSOA_RELACOES)
        .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa", "user__username")[:30]
    )
    ativos = set(nomeacao_pessoas_ativas().filter(pk__in=[p.pk for p in pessoas]).values_list("pk", flat=True))
    return JsonResponse({"results": [
        {"id": p.pk, "text": str(p) + ("" if p.pk in ativos else " (não ativo)")} for p in pessoas
    ]})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url="/acesso_negado/")
def ajax_nomeacao_atribuicao_create(request, designacao_pk):
    designacao = get_object_or_404(NomeacaoPessoaDesignacao, pk=designacao_pk)

    if request.method == "POST":
        form = NomeacaoPessoaAtribuicaoForm(request.POST, designacao=designacao)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.designacao = designacao  # ✅ força sempre
            obj.save()
            return _json_success_reload("Nomeação criada com sucesso.")

        return _json_modal_form(
            request,
            form,
            "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/atribuicao_form.html",
            context_extra={"designacao": designacao},
        )

    # GET
    form = NomeacaoPessoaAtribuicaoForm(designacao=designacao)
    return _json_modal_form(
        request,
        form,
        "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/atribuicao_form.html",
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
            "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/atribuicao_form.html",
            context_extra={"designacao": obj.designacao},
        )

    form = NomeacaoPessoaAtribuicaoForm(instance=obj)
    return _json_modal_form(
        request,
        form,
        "gestao/comum/gestao_efetivos/nomeacao_pessoal/modals/atribuicao_form.html",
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
    return {
        "foto_url": foto_obj.url_frontal if foto_obj else "",
        "foto_lateral_url": foto_obj.url_lateral if foto_obj else "",
    }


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
            "all": request.GET.get("all") == "1",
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
            {"form": form, "obj": obj, "pessoa": pessoa, "identificacao": _identificacao_display(pessoa),
             "all": request.POST.get("all") == "1"},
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


@require_http_methods(["GET", "POST"])
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_atavio_apresentacao_delete(request, infracao_id):
    obj = get_object_or_404(PessoaVinculadaControloAtavioApresentacao, id=infracao_id)
    pessoa = obj.user

    if request.method == "GET":
        html = render_to_string(
            "gestao/em/secpes/pessoal/controlo/atavio_apresentacao/partials/modal_apagar.html",
            {"obj": obj, "pessoa": pessoa, "identificacao": _identificacao_display(pessoa),
             "all": request.GET.get("all") == "1"},
            request=request,
        )
        return JsonResponse({"ok": True, "html": html})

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

from modulos.permissoes import admin_em_secpes_pessoal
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
