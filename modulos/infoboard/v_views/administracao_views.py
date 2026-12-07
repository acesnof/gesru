from modulos.infoboard.forms import *
from modulos.permissoes import (
    admin_infoboard_ementa,
    admin_infoboard_noticias_fotos,
    admin_infoboard_servicos,
)
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required, user_passes_test

from modulos.infoboard.models import *
from django.shortcuts import get_object_or_404, render
from modulos.gestao.filters import *
from django.db.models import Q
import os
from django.conf import settings
from contextlib import closing
from openpyxl import load_workbook
import datetime as _dt  # módulo (as importações com * trazem a classe datetime com o mesmo nome)
from modulos.anos import anos_aplicacao
import json
import logging

from django.core import signing
from django.db import transaction
from django.middleware.csrf import get_token
from django.views.decorators.http import require_http_methods

from ..importacao_ementa import CAMPOS as CAMPOS_IMPORTACAO, ler_ementa


def infoboard(request):
    return render(request, 'infoboard/inicio.html')


def infoboard_administracao(request):
    return render(request, 'infoboard/administracao/inicio.html')


from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from ..models import Noticias
from ..forms import NoticiasForm


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
def administracao_noticias(request):
    noticias = Noticias.objects.all()
    return render(request, "infoboard/administracao/noticias/noticias.html", {"noticias": noticias})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_GET
def administracao_noticias_modal_form(request):
    """
    Abre modal para Adicionar (sem pk) ou Editar (com pk).
    """
    pk = request.GET.get("pk")
    if pk:
        noticia = get_object_or_404(Noticias, pk=pk)
        form = NoticiasForm(instance=noticia)
        titulo = "Editar Notícia"
    else:
        noticia = None
        form = NoticiasForm()
        titulo = "Adicionar Notícia"

    html = render_to_string(
        "infoboard/administracao/noticias/partials/_modal_form.html",
        {"form": form, "noticia": noticia, "titulo_modal": titulo},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_POST
def administracao_noticias_guardar(request):
    """
    POST para criar/editar.
    - Se vier pk -> update
    - Se não -> create
    Retorna: linha HTML atualizada para substituir/inserir na tabela.
    """
    pk = request.POST.get("pk")
    if pk:
        noticia = get_object_or_404(Noticias, pk=pk)
        form = NoticiasForm(request.POST, request.FILES, instance=noticia)
        a_criar = False
    else:
        noticia = None
        form = NoticiasForm(request.POST, request.FILES)
        a_criar = True

    if not form.is_valid():
        html = render_to_string(
            "infoboard/administracao/noticias/partials/_modal_form.html",
            {"form": form, "noticia": noticia, "titulo_modal": "Guardar Notícia"},
            request=request,
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    instancia = form.save()
    msg = "Notícia adicionada com sucesso!" if a_criar else "Notícia editada com sucesso!"

    linha_html = render_to_string(
        "infoboard/administracao/noticias/partials/_linha.html",
        {"noticia": instancia},
        request=request,
    )

    return JsonResponse({
        "ok": True,
        "a_criar": a_criar,
        "id": instancia.id,
        "linha_html": linha_html,
        "message": msg,
    })


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_GET
def administracao_noticias_modal_apagar(request):
    pk = request.GET.get("pk")
    if not pk:
        return HttpResponseBadRequest("Falta pk")

    noticia = get_object_or_404(Noticias, pk=pk)
    html = render_to_string(
        "infoboard/administracao/noticias/partials/_modal_apagar.html",
        {"noticia": noticia},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_POST
def administracao_noticias_apagar_ajax(request):
    pk = request.POST.get("pk")
    if not pk:
        return HttpResponseBadRequest("Falta pk")

    noticia = get_object_or_404(Noticias, pk=pk)
    noticia.delete()
    msg = "Notícia apagada com sucesso!"

    return JsonResponse({"ok": True, "id": int(pk), "message": msg})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
def administracao_fotos(request):
    controlo = ControloVisualizacaoFotos.objects.filter(id=1).first()
    em_visualizacao = ControloVisualizacaoFotos.objects.filter(controlo=True)
    fotos = Fotos.objects.all()

    return render(request, "infoboard/administracao/fotos/fotos.html", {
        "controlo": controlo,
        "em_visualizacao": em_visualizacao,
        "fotos": fotos,
    })


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_GET
def administracao_fotos_modal_adicionar(request):
    form = FotosForm()
    html = render_to_string(
        "infoboard/administracao/fotos/partials/_modal_adicionar.html",
        {"form": form},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_POST
def administracao_fotos_adicionar_ajax(request):
    form = FotosForm(request.POST or None, request.FILES or None)
    if not form.is_valid():
        html = render_to_string(
            "infoboard/administracao/fotos/partials/_modal_adicionar.html",
            {"form": form},
            request=request,
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    foto = form.save()
    msg = "Foto adicionada com sucesso!"

    card_html = render_to_string(
        "infoboard/administracao/fotos/partials/_card.html",
        {"foto": foto},
        request=request,
    )

    return JsonResponse({"ok": True, "id": foto.id, "card_html": card_html, "message": msg})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_GET
def administracao_fotos_modal_apagar(request):
    pk = request.GET.get("pk")
    if not pk:
        return HttpResponseBadRequest("Falta pk")

    foto = get_object_or_404(Fotos, pk=pk)
    html = render_to_string(
        "infoboard/administracao/fotos/partials/_modal_apagar.html",
        {"foto": foto},
        request=request,
    )
    return JsonResponse({"ok": True, "html": html})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_POST
def administracao_fotos_apagar_ajax(request):
    pk = request.POST.get("pk")
    if not pk:
        return HttpResponseBadRequest("Falta pk")

    foto = get_object_or_404(Fotos, pk=pk)
    foto.delete()

    msg = "Foto apagada com sucesso!"

    return JsonResponse({"ok": True, "id": int(pk), "message": msg})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_GET
def administracao_controlo_visualizacao_fotos_modal(request):
    """
    Abre modal para editar o Controlo de Visualização.
    Vamos assumir que é SEMPRE o registo id=1.
    """
    controlo = get_object_or_404(ControloVisualizacaoFotos, id=1)
    form = ControloVisualizacaoFotosForm(instance=controlo)

    html = render_to_string(
        "infoboard/administracao/fotos/controlo_visualizacao/partials/_modal_form.html",
        {"form": form, "controlo": controlo},
        request=request
    )
    return JsonResponse({"ok": True, "html": html})


@login_required()
@user_passes_test(admin_infoboard_noticias_fotos, login_url="/acesso_negado/")
@require_POST
def administracao_controlo_visualizacao_fotos_guardar_ajax(request):
    controlo = get_object_or_404(ControloVisualizacaoFotos, id=1)
    form = ControloVisualizacaoFotosForm(request.POST, instance=controlo)

    if not form.is_valid():
        html = render_to_string(
            "infoboard/administracao/fotos/controlo_visualizacao/partials/_modal_form.html",
            {"form": form, "controlo": controlo},
            request=request
        )
        return JsonResponse({"ok": False, "html": html}, status=400)

    instancia = form.save()
    estado = bool(instancia.controlo)

    msg = "Controlo de visualização alterado com sucesso!"

    # devolvemos também o HTML do widget para atualizar a UI sem refresh
    widget_html = render_to_string(
        "infoboard/administracao/fotos/partials/_widget_estado.html",
        {"em_visualizacao": estado},
        request=request
    )

    return JsonResponse({
        "ok": True,
        "message": msg,
        "estado": estado,
        "widget_html": widget_html,
    })


# SERVIÇOS

from openpyxl import Workbook


@login_required()
@user_passes_test(admin_infoboard_servicos, login_url='/acesso_negado/')
def administracao_servicos(request):
    hoje = timezone.now().date()
    feriados = set(FeriadosGlobal.objects.values_list('data', flat=True))

    escalas = EscalasServico.objects.filter(
        Q(ativa=True) & Q(infoboard=True)
    ).order_by('infoboard_posicao')

    filename = 'previsao_escalas_servico_trocas_destrocas.xlsx'
    path = os.path.join(settings.MEDIA_ROOT, 'excel_files', filename)

    # defaults seguros (modo manutenção) — todas as chaves que o template usa
    def _defaults():
        base = {
            'erro_sheetnames': 1,
            # flags de erro de data
            'd1c_erro_data': 0, 'd2c_erro_data': 0, 'd3c_erro_data': 0, 'd4c_erro_data': 0, 'd5c_erro_data': 0,
            'd6c_erro_data': 0, 'd7c_erro_data': 0, 'd8c_erro_data': 0, 'd9c_erro_data': 0, 'd10c_erro_data': 0,
        }
        # datas c/b
        for k in ('d1c', 'd2c', 'd3c', 'd4c', 'd5c', 'd6c', 'd7c', 'd8c', 'd9c', 'd10c',
                  'd1b', 'd2b', 'd3b', 'd4b', 'd5b', 'd6b', 'd7b', 'd8b', 'd9b', 'd10b'):
            base[k] = hoje
        # fim‑de‑semana/feriado (ar_d#c)
        for i in range(1, 11):
            d = base[f'd{i}c']
            base[f'ar_d{i}c'] = (d.isoweekday() in (6, 7)) or (d in feriados)

        # helper para preencher "N/A" em Efetivo/Reserva de um prefixo
        def set_na(prefix):
            for i in range(1, 10 + 1):
                base[f'd{i}e_{prefix}'] = "N/A"
                base[f'd{i}r_{prefix}'] = "N/A"

        for p in (
                'of_sup_ass', 'grad_dia', 'of_dia',
                'cmdt_guarda_sarg_dia', 'cmdt_guarda',
                'sarg_dia', 'pl_guarda', 'cond_dia',
                'socor_dia', 'quart_amg'
        ):
            set_na(p)
        return base

    ctx_calc = _defaults()

    # Função de normalização de datas (aceita date/datetime; resto => erro=1)
    def norm_date(v):
        if v in (None, ''):
            return None, 1
        if isinstance(v, _dt.datetime):
            return v.date(), 0
        if isinstance(v, _dt.date):
            return v, 0
        return None, 1

    if os.path.exists(path):
        try:
            # Apenas os valores das celulas sao usados; ignorar desenhos do Excel.
            with closing(load_workbook(path, data_only=True, read_only=True)) as wb:

                required = {
                    'Oficial Sup Assistência',
                    'Graduado de Dia',
                    'Oficial de Dia',
                    'Cmdt Guarda_Sarg Dia',
                    'Comandante da Guarda',
                    'Sargento de Dia',
                    'Plantão da Guarda',
                    'Condutor de Dia',
                    'Socorrista de Dia',
                    'Quarteleiro AMG',
                }

                if required.issubset(set(wb.sheetnames)):
                    ctx_calc['erro_sheetnames'] = 0

                    ws_of_sup_ass = wb['Oficial Sup Assistência']
                    ws_grad_dia = wb['Graduado de Dia']
                    ws_of_dia = wb['Oficial de Dia']
                    ws_cmdt_guarda_sarg_dia = wb['Cmdt Guarda_Sarg Dia']
                    ws_cmdt_guarda = wb['Comandante da Guarda']
                    ws_sarg_dia = wb['Sargento de Dia']
                    ws_pl_guarda = wb['Plantão da Guarda']
                    ws_cond_dia = wb['Condutor de Dia']
                    ws_socor_dia = wb['Socorrista de Dia']
                    ws_quart_amg = wb['Quarteleiro AMG']

                    # Datas A2..A11 (10 linhas) a partir de "Oficial Sup Assistência"
                    for idx, row in enumerate(range(2, 12), start=1):
                        raw = ws_of_sup_ass[f'A{row}'].value
                        d, erro = norm_date(raw)
                        if d is None:
                            d = hoje
                        ctx_calc[f'd{idx}c'] = d
                        ctx_calc[f'd{idx}b'] = d
                        ctx_calc[f'd{idx}c_erro_data'] = erro
                        ctx_calc[f'ar_d{idx}c'] = (d.isoweekday() in (6, 7)) or (d in feriados)

                    # Helper para ler Efetivo/Reserva (colunas customizadas por folha)
                    def read_ef_res(ws, ef_col, res_col, prefix):
                        for idx, row in enumerate(range(2, 12), start=1):
                            ctx_calc[f'd{idx}e_{prefix}'] = ws[f'{ef_col}{row}'].value
                            ctx_calc[f'd{idx}r_{prefix}'] = ws[f'{res_col}{row}'].value

                    # Blocos
                    read_ef_res(ws_of_sup_ass, 'B', 'F', 'of_sup_ass')
                    read_ef_res(ws_grad_dia, 'B', 'F', 'grad_dia')
                    read_ef_res(ws_of_dia, 'B', 'F', 'of_dia')
                    read_ef_res(ws_cmdt_guarda_sarg_dia, 'B', 'F', 'cmdt_guarda_sarg_dia')
                    read_ef_res(ws_cmdt_guarda, 'B', 'F', 'cmdt_guarda')
                    read_ef_res(ws_sarg_dia, 'B', 'F', 'sarg_dia')
                    read_ef_res(ws_pl_guarda, 'B', 'F', 'pl_guarda')
                    read_ef_res(ws_cond_dia, 'B', 'F', 'cond_dia')

                    # Estes dois têm colunas B/C (efetivo/reserva) no teu código
                    read_ef_res(ws_socor_dia, 'B', 'C', 'socor_dia')
                    read_ef_res(ws_quart_amg, 'B', 'C', 'quart_amg')

                # se faltar alguma folha => mantemos defaults
        except Exception:
            # qualquer erro ao abrir/ler mantém defaults
            ctx_calc = _defaults()

    servicos = Servicos.objects.all()

    # mapeamento final para o contexto que o template espera
    context = {
        'hoje': hoje,
        'escalas': escalas,
        'servicos': servicos,

        'erro_sheetnames': ctx_calc['erro_sheetnames'],

        # flags erro de data
        'd1c_erro_data': ctx_calc['d1c_erro_data'],
        'd2c_erro_data': ctx_calc['d2c_erro_data'],
        'd3c_erro_data': ctx_calc['d3c_erro_data'],
        'd4c_erro_data': ctx_calc['d4c_erro_data'],
        'd5c_erro_data': ctx_calc['d5c_erro_data'],
        'd6c_erro_data': ctx_calc['d6c_erro_data'],
        'd7c_erro_data': ctx_calc['d7c_erro_data'],
        'd8c_erro_data': ctx_calc['d8c_erro_data'],
        'd9c_erro_data': ctx_calc['d9c_erro_data'],
        'd10c_erro_data': ctx_calc['d10c_erro_data'],

        # datas c/b
        "d1c": ctx_calc['d1c'], "d2c": ctx_calc['d2c'], "d3c": ctx_calc['d3c'], "d4c": ctx_calc['d4c'], "d5c": ctx_calc['d5c'],
        "d6c": ctx_calc['d6c'], "d7c": ctx_calc['d7c'], "d8c": ctx_calc['d8c'], "d9c": ctx_calc['d9c'], "d10c": ctx_calc['d10c'],

        "d1b": ctx_calc['d1b'], "d2b": ctx_calc['d2b'], "d3b": ctx_calc['d3b'], "d4b": ctx_calc['d4b'], "d5b": ctx_calc['d5b'],
        "d6b": ctx_calc['d6b'], "d7b": ctx_calc['d7b'], "d8b": ctx_calc['d8b'], "d9b": ctx_calc['d9b'], "d10b": ctx_calc['d10b'],

        # ar flags
        "ar_d1c": ctx_calc['ar_d1c'], "ar_d2c": ctx_calc['ar_d2c'], "ar_d3c": ctx_calc['ar_d3c'], "ar_d4c": ctx_calc['ar_d4c'], "ar_d5c": ctx_calc['ar_d5c'],
        "ar_d6c": ctx_calc['ar_d6c'], "ar_d7c": ctx_calc['ar_d7c'], "ar_d8c": ctx_calc['ar_d8c'], "ar_d9c": ctx_calc['ar_d9c'], "ar_d10c": ctx_calc['ar_d10c'],

        # Para o template, ar_d#b = ar_d#c (mantendo compatibilidade com a tua lógica original)
        "ar_d1b": ctx_calc['ar_d1c'], "ar_d2b": ctx_calc['ar_d2c'], "ar_d3b": ctx_calc['ar_d3c'], "ar_d4b": ctx_calc['ar_d4c'], "ar_d5b": ctx_calc['ar_d5c'],
        "ar_d6b": ctx_calc['ar_d6c'], "ar_d7b": ctx_calc['ar_d7c'], "ar_d8b": ctx_calc['ar_d8c'], "ar_d9b": ctx_calc['ar_d9c'], "ar_d10b": ctx_calc['ar_d10c'],

        # Efetivo/Reserva — TODOS os blocos usados nesta view admin
        # Oficial Sup. Assistência
        "d1e_of_sup_ass": ctx_calc['d1e_of_sup_ass'], "d1r_of_sup_ass": ctx_calc['d1r_of_sup_ass'],
        "d2e_of_sup_ass": ctx_calc['d2e_of_sup_ass'], "d2r_of_sup_ass": ctx_calc['d2r_of_sup_ass'],
        "d3e_of_sup_ass": ctx_calc['d3e_of_sup_ass'], "d3r_of_sup_ass": ctx_calc['d3r_of_sup_ass'],
        "d4e_of_sup_ass": ctx_calc['d4e_of_sup_ass'], "d4r_of_sup_ass": ctx_calc['d4r_of_sup_ass'],
        "d5e_of_sup_ass": ctx_calc['d5e_of_sup_ass'], "d5r_of_sup_ass": ctx_calc['d5r_of_sup_ass'],
        "d6e_of_sup_ass": ctx_calc['d6e_of_sup_ass'], "d6r_of_sup_ass": ctx_calc['d6r_of_sup_ass'],
        "d7e_of_sup_ass": ctx_calc['d7e_of_sup_ass'], "d7r_of_sup_ass": ctx_calc['d7r_of_sup_ass'],
        "d8e_of_sup_ass": ctx_calc['d8e_of_sup_ass'], "d8r_of_sup_ass": ctx_calc['d8r_of_sup_ass'],
        "d9e_of_sup_ass": ctx_calc['d9e_of_sup_ass'], "d9r_of_sup_ass": ctx_calc['d9r_of_sup_ass'],
        "d10e_of_sup_ass": ctx_calc['d10e_of_sup_ass'], "d10r_of_sup_ass": ctx_calc['d10r_of_sup_ass'],

        # Graduado de Dia
        "d1e_grad_dia": ctx_calc['d1e_grad_dia'], "d1r_grad_dia": ctx_calc['d1r_grad_dia'],
        "d2e_grad_dia": ctx_calc['d2e_grad_dia'], "d2r_grad_dia": ctx_calc['d2r_grad_dia'],
        "d3e_grad_dia": ctx_calc['d3e_grad_dia'], "d3r_grad_dia": ctx_calc['d3r_grad_dia'],
        "d4e_grad_dia": ctx_calc['d4e_grad_dia'], "d4r_grad_dia": ctx_calc['d4r_grad_dia'],
        "d5e_grad_dia": ctx_calc['d5e_grad_dia'], "d5r_grad_dia": ctx_calc['d5r_grad_dia'],
        "d6e_grad_dia": ctx_calc['d6e_grad_dia'], "d6r_grad_dia": ctx_calc['d6r_grad_dia'],
        "d7e_grad_dia": ctx_calc['d7e_grad_dia'], "d7r_grad_dia": ctx_calc['d7r_grad_dia'],
        "d8e_grad_dia": ctx_calc['d8e_grad_dia'], "d8r_grad_dia": ctx_calc['d8r_grad_dia'],
        "d9e_grad_dia": ctx_calc['d9e_grad_dia'], "d9r_grad_dia": ctx_calc['d9r_grad_dia'],
        "d10e_grad_dia": ctx_calc['d10e_grad_dia'], "d10r_grad_dia": ctx_calc['d10r_grad_dia'],

        # Oficial de Dia
        "d1e_of_dia": ctx_calc['d1e_of_dia'], "d1r_of_dia": ctx_calc['d1r_of_dia'],
        "d2e_of_dia": ctx_calc['d2e_of_dia'], "d2r_of_dia": ctx_calc['d2r_of_dia'],
        "d3e_of_dia": ctx_calc['d3e_of_dia'], "d3r_of_dia": ctx_calc['d3r_of_dia'],
        "d4e_of_dia": ctx_calc['d4e_of_dia'], "d4r_of_dia": ctx_calc['d4r_of_dia'],
        "d5e_of_dia": ctx_calc['d5e_of_dia'], "d5r_of_dia": ctx_calc['d5r_of_dia'],
        "d6e_of_dia": ctx_calc['d6e_of_dia'], "d6r_of_dia": ctx_calc['d6r_of_dia'],
        "d7e_of_dia": ctx_calc['d7e_of_dia'], "d7r_of_dia": ctx_calc['d7r_of_dia'],
        "d8e_of_dia": ctx_calc['d8e_of_dia'], "d8r_of_dia": ctx_calc['d8r_of_dia'],
        "d9e_of_dia": ctx_calc['d9e_of_dia'], "d9r_of_dia": ctx_calc['d9r_of_dia'],
        "d10e_of_dia": ctx_calc['d10e_of_dia'], "d10r_of_dia": ctx_calc['d10r_of_dia'],

        # Cmdt Guarda + Sargento de Dia agrupados
        "d1e_cmdt_guarda_sarg_dia": ctx_calc['d1e_cmdt_guarda_sarg_dia'], "d1r_cmdt_guarda_sarg_dia": ctx_calc['d1r_cmdt_guarda_sarg_dia'],
        "d2e_cmdt_guarda_sarg_dia": ctx_calc['d2e_cmdt_guarda_sarg_dia'], "d2r_cmdt_guarda_sarg_dia": ctx_calc['d2r_cmdt_guarda_sarg_dia'],
        "d3e_cmdt_guarda_sarg_dia": ctx_calc['d3e_cmdt_guarda_sarg_dia'], "d3r_cmdt_guarda_sarg_dia": ctx_calc['d3r_cmdt_guarda_sarg_dia'],
        "d4e_cmdt_guarda_sarg_dia": ctx_calc['d4e_cmdt_guarda_sarg_dia'], "d4r_cmdt_guarda_sarg_dia": ctx_calc['d4r_cmdt_guarda_sarg_dia'],
        "d5e_cmdt_guarda_sarg_dia": ctx_calc['d5e_cmdt_guarda_sarg_dia'], "d5r_cmdt_guarda_sarg_dia": ctx_calc['d5r_cmdt_guarda_sarg_dia'],
        "d6e_cmdt_guarda_sarg_dia": ctx_calc['d6e_cmdt_guarda_sarg_dia'], "d6r_cmdt_guarda_sarg_dia": ctx_calc['d6r_cmdt_guarda_sarg_dia'],
        "d7e_cmdt_guarda_sarg_dia": ctx_calc['d7e_cmdt_guarda_sarg_dia'], "d7r_cmdt_guarda_sarg_dia": ctx_calc['d7r_cmdt_guarda_sarg_dia'],
        "d8e_cmdt_guarda_sarg_dia": ctx_calc['d8e_cmdt_guarda_sarg_dia'], "d8r_cmdt_guarda_sarg_dia": ctx_calc['d8r_cmdt_guarda_sarg_dia'],
        "d9e_cmdt_guarda_sarg_dia": ctx_calc['d9e_cmdt_guarda_sarg_dia'], "d9r_cmdt_guarda_sarg_dia": ctx_calc['d9r_cmdt_guarda_sarg_dia'],
        "d10e_cmdt_guarda_sarg_dia": ctx_calc['d10e_cmdt_guarda_sarg_dia'], "d10r_cmdt_guarda_sarg_dia": ctx_calc['d10r_cmdt_guarda_sarg_dia'],

        "d1e_cmdt_guarda": ctx_calc['d1e_cmdt_guarda'], "d1r_cmdt_guarda": ctx_calc['d1r_cmdt_guarda'],
        "d2e_cmdt_guarda": ctx_calc['d2e_cmdt_guarda'], "d2r_cmdt_guarda": ctx_calc['d2r_cmdt_guarda'],
        "d3e_cmdt_guarda": ctx_calc['d3e_cmdt_guarda'], "d3r_cmdt_guarda": ctx_calc['d3r_cmdt_guarda'],
        "d4e_cmdt_guarda": ctx_calc['d4e_cmdt_guarda'], "d4r_cmdt_guarda": ctx_calc['d4r_cmdt_guarda'],
        "d5e_cmdt_guarda": ctx_calc['d5e_cmdt_guarda'], "d5r_cmdt_guarda": ctx_calc['d5r_cmdt_guarda'],
        "d6e_cmdt_guarda": ctx_calc['d6e_cmdt_guarda'], "d6r_cmdt_guarda": ctx_calc['d6r_cmdt_guarda'],
        "d7e_cmdt_guarda": ctx_calc['d7e_cmdt_guarda'], "d7r_cmdt_guarda": ctx_calc['d7r_cmdt_guarda'],
        "d8e_cmdt_guarda": ctx_calc['d8e_cmdt_guarda'], "d8r_cmdt_guarda": ctx_calc['d8r_cmdt_guarda'],
        "d9e_cmdt_guarda": ctx_calc['d9e_cmdt_guarda'], "d9r_cmdt_guarda": ctx_calc['d9r_cmdt_guarda'],
        "d10e_cmdt_guarda": ctx_calc['d10e_cmdt_guarda'], "d10r_cmdt_guarda": ctx_calc['d10r_cmdt_guarda'],

        # Plantão / Condutor / Socorrista / Quarteleiro
        "d1e_sarg_dia": ctx_calc['d1e_sarg_dia'], "d1r_sarg_dia": ctx_calc['d1r_sarg_dia'],
        "d2e_sarg_dia": ctx_calc['d2e_sarg_dia'], "d2r_sarg_dia": ctx_calc['d2r_sarg_dia'],
        "d3e_sarg_dia": ctx_calc['d3e_sarg_dia'], "d3r_sarg_dia": ctx_calc['d3r_sarg_dia'],
        "d4e_sarg_dia": ctx_calc['d4e_sarg_dia'], "d4r_sarg_dia": ctx_calc['d4r_sarg_dia'],
        "d5e_sarg_dia": ctx_calc['d5e_sarg_dia'], "d5r_sarg_dia": ctx_calc['d5r_sarg_dia'],
        "d6e_sarg_dia": ctx_calc['d6e_sarg_dia'], "d6r_sarg_dia": ctx_calc['d6r_sarg_dia'],
        "d7e_sarg_dia": ctx_calc['d7e_sarg_dia'], "d7r_sarg_dia": ctx_calc['d7r_sarg_dia'],
        "d8e_sarg_dia": ctx_calc['d8e_sarg_dia'], "d8r_sarg_dia": ctx_calc['d8r_sarg_dia'],
        "d9e_sarg_dia": ctx_calc['d9e_sarg_dia'], "d9r_sarg_dia": ctx_calc['d9r_sarg_dia'],
        "d10e_sarg_dia": ctx_calc['d10e_sarg_dia'], "d10r_sarg_dia": ctx_calc['d10r_sarg_dia'],

        "d1e_pl_guarda": ctx_calc['d1e_pl_guarda'], "d1r_pl_guarda": ctx_calc['d1r_pl_guarda'],
        "d2e_pl_guarda": ctx_calc['d2e_pl_guarda'], "d2r_pl_guarda": ctx_calc['d2r_pl_guarda'],
        "d3e_pl_guarda": ctx_calc['d3e_pl_guarda'], "d3r_pl_guarda": ctx_calc['d3r_pl_guarda'],
        "d4e_pl_guarda": ctx_calc['d4e_pl_guarda'], "d4r_pl_guarda": ctx_calc['d4r_pl_guarda'],
        "d5e_pl_guarda": ctx_calc['d5e_pl_guarda'], "d5r_pl_guarda": ctx_calc['d5r_pl_guarda'],
        "d6e_pl_guarda": ctx_calc['d6e_pl_guarda'], "d6r_pl_guarda": ctx_calc['d6r_pl_guarda'],
        "d7e_pl_guarda": ctx_calc['d7e_pl_guarda'], "d7r_pl_guarda": ctx_calc['d7r_pl_guarda'],
        "d8e_pl_guarda": ctx_calc['d8e_pl_guarda'], "d8r_pl_guarda": ctx_calc['d8r_pl_guarda'],
        "d9e_pl_guarda": ctx_calc['d9e_pl_guarda'], "d9r_pl_guarda": ctx_calc['d9r_pl_guarda'],
        "d10e_pl_guarda": ctx_calc['d10e_pl_guarda'], "d10r_pl_guarda": ctx_calc['d10r_pl_guarda'],

        "d1e_cond_dia": ctx_calc['d1e_cond_dia'], "d1r_cond_dia": ctx_calc['d1r_cond_dia'],
        "d2e_cond_dia": ctx_calc['d2e_cond_dia'], "d2r_cond_dia": ctx_calc['d2r_cond_dia'],
        "d3e_cond_dia": ctx_calc['d3e_cond_dia'], "d3r_cond_dia": ctx_calc['d3r_cond_dia'],
        "d4e_cond_dia": ctx_calc['d4e_cond_dia'], "d4r_cond_dia": ctx_calc['d4r_cond_dia'],
        "d5e_cond_dia": ctx_calc['d5e_cond_dia'], "d5r_cond_dia": ctx_calc['d5r_cond_dia'],
        "d6e_cond_dia": ctx_calc['d6e_cond_dia'], "d6r_cond_dia": ctx_calc['d6r_cond_dia'],
        "d7e_cond_dia": ctx_calc['d7e_cond_dia'], "d7r_cond_dia": ctx_calc['d7r_cond_dia'],
        "d8e_cond_dia": ctx_calc['d8e_cond_dia'], "d8r_cond_dia": ctx_calc['d8r_cond_dia'],
        "d9e_cond_dia": ctx_calc['d9e_cond_dia'], "d9r_cond_dia": ctx_calc['d9r_cond_dia'],
        "d10e_cond_dia": ctx_calc['d10e_cond_dia'], "d10r_cond_dia": ctx_calc['d10r_cond_dia'],

        "d1e_socor_dia": ctx_calc['d1e_socor_dia'], "d1r_socor_dia": ctx_calc['d1r_socor_dia'],
        "d2e_socor_dia": ctx_calc['d2e_socor_dia'], "d2r_socor_dia": ctx_calc['d2r_socor_dia'],
        "d3e_socor_dia": ctx_calc['d3e_socor_dia'], "d3r_socor_dia": ctx_calc['d3r_socor_dia'],
        "d4e_socor_dia": ctx_calc['d4e_socor_dia'], "d4r_socor_dia": ctx_calc['d4r_socor_dia'],
        "d5e_socor_dia": ctx_calc['d5e_socor_dia'], "d5r_socor_dia": ctx_calc['d5r_socor_dia'],
        "d6e_socor_dia": ctx_calc['d6e_socor_dia'], "d6r_socor_dia": ctx_calc['d6r_socor_dia'],
        "d7e_socor_dia": ctx_calc['d7e_socor_dia'], "d7r_socor_dia": ctx_calc['d7r_socor_dia'],
        "d8e_socor_dia": ctx_calc['d8e_socor_dia'], "d8r_socor_dia": ctx_calc['d8r_socor_dia'],
        "d9e_socor_dia": ctx_calc['d9e_socor_dia'], "d9r_socor_dia": ctx_calc['d9r_socor_dia'],
        "d10e_socor_dia": ctx_calc['d10e_socor_dia'], "d10r_socor_dia": ctx_calc['d10r_socor_dia'],

        "d1e_quart_amg": ctx_calc['d1e_quart_amg'], "d1r_quart_amg": ctx_calc['d1r_quart_amg'],
        "d2e_quart_amg": ctx_calc['d2e_quart_amg'], "d2r_quart_amg": ctx_calc['d2r_quart_amg'],
        "d3e_quart_amg": ctx_calc['d3e_quart_amg'], "d3r_quart_amg": ctx_calc['d3r_quart_amg'],
        "d4e_quart_amg": ctx_calc['d4e_quart_amg'], "d4r_quart_amg": ctx_calc['d4r_quart_amg'],
        "d5e_quart_amg": ctx_calc['d5e_quart_amg'], "d5r_quart_amg": ctx_calc['d5r_quart_amg'],
        "d6e_quart_amg": ctx_calc['d6e_quart_amg'], "d6r_quart_amg": ctx_calc['d6r_quart_amg'],
        "d7e_quart_amg": ctx_calc['d7e_quart_amg'], "d7r_quart_amg": ctx_calc['d7r_quart_amg'],
        "d8e_quart_amg": ctx_calc['d8e_quart_amg'], "d8r_quart_amg": ctx_calc['d8r_quart_amg'],
        "d9e_quart_amg": ctx_calc['d9e_quart_amg'], "d9r_quart_amg": ctx_calc['d9r_quart_amg'],
        "d10e_quart_amg": ctx_calc['d10e_quart_amg'], "d10r_quart_amg": ctx_calc['d10r_quart_amg'],
    }

    return render(request, "infoboard/administracao/servicos/lista.html", context)


@login_required()
@user_passes_test(admin_infoboard_servicos, login_url='/acesso_negado/')
def administracao_servicos_editar(request, pk=None):
    hoje = timezone.now().date()
    feriados = set(FeriadosGlobal.objects.values_list('data', flat=True))

    escalas = EscalasServico.objects.filter(
        Q(ativa=True) & Q(infoboard=True)
    ).order_by('infoboard_posicao')

    filename = 'previsao_escalas_servico_trocas_destrocas.xlsx'
    path = os.path.join(settings.MEDIA_ROOT, 'excel_files', filename)

    # defaults seguros – todas as chaves que o template usa
    def _defaults():
        base = {
            'erro_sheetnames': 1,
            'd1c_erro_data': 0, 'd2c_erro_data': 0, 'd3c_erro_data': 0, 'd4c_erro_data': 0, 'd5c_erro_data': 0,
            'd6c_erro_data': 0, 'd7c_erro_data': 0, 'd8c_erro_data': 0, 'd9c_erro_data': 0, 'd10c_erro_data': 0,
        }
        # datas c/b
        for k in ('d1c', 'd2c', 'd3c', 'd4c', 'd5c', 'd6c', 'd7c', 'd8c', 'd9c', 'd10c',
                  'd1b', 'd2b', 'd3b', 'd4b', 'd5b', 'd6b', 'd7b', 'd8b', 'd9b', 'd10b'):
            base[k] = hoje
        # flags ar
        for i in range(1, 11):
            d = base[f'd{i}c']
            base[f'ar_d{i}c'] = (d.isoweekday() in (6, 7)) or (d in feriados)

        # preencher pares Efetivo/Reserva com "N/A"
        def set_na(prefix):
            for i in range(1, 11):
                base[f'd{i}e_{prefix}'] = "N/A"
                base[f'd{i}r_{prefix}'] = "N/A"

        for p in (
                'of_sup_ass', 'grad_dia', 'of_dia',
                'cmdt_guarda_sarg_dia', 'cmdt_guarda',
                'sarg_dia', 'pl_guarda', 'cond_dia',
                'socor_dia', 'quart_amg'
        ):
            set_na(p)
        return base

    ctx_calc = _defaults()

    def norm_date(v):
        if v in (None, ''):
            return None, 1
        if isinstance(v, _dt.datetime):
            return v.date(), 0
        if isinstance(v, _dt.date):
            return v, 0
        return None, 1

    if os.path.exists(path):
        try:
            # Apenas os valores das celulas sao usados; ignorar desenhos do Excel.
            with closing(load_workbook(path, data_only=True, read_only=True)) as wb:
                required = {
                    'Oficial Sup Assistência', 'Graduado de Dia', 'Oficial de Dia', 'Cmdt Guarda_Sarg Dia',
                    'Comandante da Guarda', 'Sargento de Dia', 'Plantão da Guarda', 'Condutor de Dia',
                    'Socorrista de Dia', 'Quarteleiro AMG',
                }
                if required.issubset(set(wb.sheetnames)):
                    ctx_calc['erro_sheetnames'] = 0

                    ws_of_sup_ass = wb['Oficial Sup Assistência']
                    ws_grad_dia = wb['Graduado de Dia']
                    ws_of_dia = wb['Oficial de Dia']
                    ws_cmdt_guarda_sarg_dia = wb['Cmdt Guarda_Sarg Dia']
                    ws_cmdt_guarda = wb['Comandante da Guarda']
                    ws_sarg_dia = wb['Sargento de Dia']
                    ws_pl_guarda = wb['Plantão da Guarda']
                    ws_cond_dia = wb['Condutor de Dia']
                    ws_socor_dia = wb['Socorrista de Dia']
                    ws_quart_amg = wb['Quarteleiro AMG']

                    # Datas A2..A11
                    for idx, row in enumerate(range(2, 12), start=1):
                        raw = ws_of_sup_ass[f'A{row}'].value
                        d, erro = norm_date(raw)
                        if d is None:
                            d = hoje
                        ctx_calc[f'd{idx}c'] = d
                        ctx_calc[f'd{idx}b'] = d
                        ctx_calc[f'd{idx}c_erro_data'] = erro
                        ctx_calc[f'ar_d{idx}c'] = (d.isoweekday() in (6, 7)) or (d in feriados)

                    # leitor de Efetivo/Reserva
                    def read_ef_res(ws, ef_col, res_col, prefix):
                        for idx, row in enumerate(range(2, 12), start=1):
                            ctx_calc[f'd{idx}e_{prefix}'] = ws[f'{ef_col}{row}'].value
                            ctx_calc[f'd{idx}r_{prefix}'] = ws[f'{res_col}{row}'].value

                    read_ef_res(ws_of_sup_ass, 'B', 'F', 'of_sup_ass')
                    read_ef_res(ws_grad_dia, 'B', 'F', 'grad_dia')
                    read_ef_res(ws_of_dia, 'B', 'F', 'of_dia')
                    read_ef_res(ws_cmdt_guarda_sarg_dia, 'B', 'F', 'cmdt_guarda_sarg_dia')
                    read_ef_res(ws_cmdt_guarda, 'B', 'F', 'cmdt_guarda')
                    read_ef_res(ws_sarg_dia, 'B', 'F', 'sarg_dia')
                    read_ef_res(ws_pl_guarda, 'B', 'F', 'pl_guarda')
                    read_ef_res(ws_cond_dia, 'B', 'F', 'cond_dia')
                    read_ef_res(ws_socor_dia, 'B', 'C', 'socor_dia')
                    read_ef_res(ws_quart_amg, 'B', 'C', 'quart_amg')

                # se faltarem folhas: mantém defaults
        except Exception:
            ctx_calc = _defaults()

    # objeto a editar + formulário
    servicos = get_object_or_404(Servicos, id=pk)
    form = ServicosForm(request.POST or None, request.FILES or None, instance=servicos)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Escalas de Serviço alteradas com sucesso!")
        return HttpResponseRedirect(reverse('administracao_servicos'))

    # contexto final (mantém nomes esperados pelo template)
    context = {
        'hoje': hoje,
        'escalas': escalas,
        "form": form,
        "servicos": servicos,

        'erro_sheetnames': ctx_calc['erro_sheetnames'],

        'd1c_erro_data': ctx_calc['d1c_erro_data'],
        'd2c_erro_data': ctx_calc['d2c_erro_data'],
        'd3c_erro_data': ctx_calc['d3c_erro_data'],
        'd4c_erro_data': ctx_calc['d4c_erro_data'],
        'd5c_erro_data': ctx_calc['d5c_erro_data'],
        'd6c_erro_data': ctx_calc['d6c_erro_data'],
        'd7c_erro_data': ctx_calc['d7c_erro_data'],
        'd8c_erro_data': ctx_calc['d8c_erro_data'],
        'd9c_erro_data': ctx_calc['d9c_erro_data'],
        'd10c_erro_data': ctx_calc['d10c_erro_data'],

        "d1c": ctx_calc['d1c'], "d2c": ctx_calc['d2c'], "d3c": ctx_calc['d3c'], "d4c": ctx_calc['d4c'], "d5c": ctx_calc['d5c'],
        "d6c": ctx_calc['d6c'], "d7c": ctx_calc['d7c'], "d8c": ctx_calc['d8c'], "d9c": ctx_calc['d9c'], "d10c": ctx_calc['d10c'],

        "d1b": ctx_calc['d1b'], "d2b": ctx_calc['d2b'], "d3b": ctx_calc['d3b'], "d4b": ctx_calc['d4b'], "d5b": ctx_calc['d5b'],
        "d6b": ctx_calc['d6b'], "d7b": ctx_calc['d7b'], "d8b": ctx_calc['d8b'], "d9b": ctx_calc['d9b'], "d10b": ctx_calc['d10b'],

        "ar_d1c": ctx_calc['ar_d1c'], "ar_d2c": ctx_calc['ar_d2c'], "ar_d3c": ctx_calc['ar_d3c'], "ar_d4c": ctx_calc['ar_d4c'], "ar_d5c": ctx_calc['ar_d5c'],
        "ar_d6c": ctx_calc['ar_d6c'], "ar_d7c": ctx_calc['ar_d7c'], "ar_d8c": ctx_calc['ar_d8c'], "ar_d9c": ctx_calc['ar_d9c'], "ar_d10c": ctx_calc['ar_d10c'],

        "ar_d1b": ctx_calc['ar_d1c'], "ar_d2b": ctx_calc['ar_d2c'], "ar_d3b": ctx_calc['ar_d3c'], "ar_d4b": ctx_calc['ar_d4c'], "ar_d5b": ctx_calc['ar_d5c'],
        "ar_d6b": ctx_calc['ar_d6c'], "ar_d7b": ctx_calc['ar_d7c'], "ar_d8b": ctx_calc['ar_d8c'], "ar_d9b": ctx_calc['ar_d9c'], "ar_d10b": ctx_calc['ar_d10c'],

        # Efetivo/Reserva – todos os blocos
        "d1e_of_sup_ass": ctx_calc['d1e_of_sup_ass'], "d1r_of_sup_ass": ctx_calc['d1r_of_sup_ass'],
        "d2e_of_sup_ass": ctx_calc['d2e_of_sup_ass'], "d2r_of_sup_ass": ctx_calc['d2r_of_sup_ass'],
        "d3e_of_sup_ass": ctx_calc['d3e_of_sup_ass'], "d3r_of_sup_ass": ctx_calc['d3r_of_sup_ass'],
        "d4e_of_sup_ass": ctx_calc['d4e_of_sup_ass'], "d4r_of_sup_ass": ctx_calc['d4r_of_sup_ass'],
        "d5e_of_sup_ass": ctx_calc['d5e_of_sup_ass'], "d5r_of_sup_ass": ctx_calc['d5r_of_sup_ass'],
        "d6e_of_sup_ass": ctx_calc['d6e_of_sup_ass'], "d6r_of_sup_ass": ctx_calc['d6r_of_sup_ass'],
        "d7e_of_sup_ass": ctx_calc['d7e_of_sup_ass'], "d7r_of_sup_ass": ctx_calc['d7r_of_sup_ass'],
        "d8e_of_sup_ass": ctx_calc['d8e_of_sup_ass'], "d8r_of_sup_ass": ctx_calc['d8r_of_sup_ass'],
        "d9e_of_sup_ass": ctx_calc['d9e_of_sup_ass'], "d9r_of_sup_ass": ctx_calc['d9r_of_sup_ass'],
        "d10e_of_sup_ass": ctx_calc['d10e_of_sup_ass'], "d10r_of_sup_ass": ctx_calc['d10r_of_sup_ass'],

        "d1e_grad_dia": ctx_calc['d1e_grad_dia'], "d1r_grad_dia": ctx_calc['d1r_grad_dia'],
        "d2e_grad_dia": ctx_calc['d2e_grad_dia'], "d2r_grad_dia": ctx_calc['d2r_grad_dia'],
        "d3e_grad_dia": ctx_calc['d3e_grad_dia'], "d3r_grad_dia": ctx_calc['d3r_grad_dia'],
        "d4e_grad_dia": ctx_calc['d4e_grad_dia'], "d4r_grad_dia": ctx_calc['d4r_grad_dia'],
        "d5e_grad_dia": ctx_calc['d5e_grad_dia'], "d5r_grad_dia": ctx_calc['d5r_grad_dia'],
        "d6e_grad_dia": ctx_calc['d6e_grad_dia'], "d6r_grad_dia": ctx_calc['d6r_grad_dia'],
        "d7e_grad_dia": ctx_calc['d7e_grad_dia'], "d7r_grad_dia": ctx_calc['d7r_grad_dia'],
        "d8e_grad_dia": ctx_calc['d8e_grad_dia'], "d8r_grad_dia": ctx_calc['d8r_grad_dia'],
        "d9e_grad_dia": ctx_calc['d9e_grad_dia'], "d9r_grad_dia": ctx_calc['d9r_grad_dia'],
        "d10e_grad_dia": ctx_calc['d10e_grad_dia'], "d10r_grad_dia": ctx_calc['d10r_grad_dia'],

        "d1e_of_dia": ctx_calc['d1e_of_dia'], "d1r_of_dia": ctx_calc['d1r_of_dia'],
        "d2e_of_dia": ctx_calc['d2e_of_dia'], "d2r_of_dia": ctx_calc['d2r_of_dia'],
        "d3e_of_dia": ctx_calc['d3e_of_dia'], "d3r_of_dia": ctx_calc['d3r_of_dia'],
        "d4e_of_dia": ctx_calc['d4e_of_dia'], "d4r_of_dia": ctx_calc['d4r_of_dia'],
        "d5e_of_dia": ctx_calc['d5e_of_dia'], "d5r_of_dia": ctx_calc['d5r_of_dia'],
        "d6e_of_dia": ctx_calc['d6e_of_dia'], "d6r_of_dia": ctx_calc['d6r_of_dia'],
        "d7e_of_dia": ctx_calc['d7e_of_dia'], "d7r_of_dia": ctx_calc['d7r_of_dia'],
        "d8e_of_dia": ctx_calc['d8e_of_dia'], "d8r_of_dia": ctx_calc['d8r_of_dia'],
        "d9e_of_dia": ctx_calc['d9e_of_dia'], "d9r_of_dia": ctx_calc['d9r_of_dia'],
        "d10e_of_dia": ctx_calc['d10e_of_dia'], "d10r_of_dia": ctx_calc['d10r_of_dia'],

        "d1e_cmdt_guarda_sarg_dia": ctx_calc['d1e_cmdt_guarda_sarg_dia'], "d1r_cmdt_guarda_sarg_dia": ctx_calc['d1r_cmdt_guarda_sarg_dia'],
        "d2e_cmdt_guarda_sarg_dia": ctx_calc['d2e_cmdt_guarda_sarg_dia'], "d2r_cmdt_guarda_sarg_dia": ctx_calc['d2r_cmdt_guarda_sarg_dia'],
        "d3e_cmdt_guarda_sarg_dia": ctx_calc['d3e_cmdt_guarda_sarg_dia'], "d3r_cmdt_guarda_sarg_dia": ctx_calc['d3r_cmdt_guarda_sarg_dia'],
        "d4e_cmdt_guarda_sarg_dia": ctx_calc['d4e_cmdt_guarda_sarg_dia'], "d4r_cmdt_guarda_sarg_dia": ctx_calc['d4r_cmdt_guarda_sarg_dia'],
        "d5e_cmdt_guarda_sarg_dia": ctx_calc['d5e_cmdt_guarda_sarg_dia'], "d5r_cmdt_guarda_sarg_dia": ctx_calc['d5r_cmdt_guarda_sarg_dia'],
        "d6e_cmdt_guarda_sarg_dia": ctx_calc['d6e_cmdt_guarda_sarg_dia'], "d6r_cmdt_guarda_sarg_dia": ctx_calc['d6r_cmdt_guarda_sarg_dia'],
        "d7e_cmdt_guarda_sarg_dia": ctx_calc['d7e_cmdt_guarda_sarg_dia'], "d7r_cmdt_guarda_sarg_dia": ctx_calc['d7r_cmdt_guarda_sarg_dia'],
        "d8e_cmdt_guarda_sarg_dia": ctx_calc['d8e_cmdt_guarda_sarg_dia'], "d8r_cmdt_guarda_sarg_dia": ctx_calc['d8r_cmdt_guarda_sarg_dia'],
        "d9e_cmdt_guarda_sarg_dia": ctx_calc['d9e_cmdt_guarda_sarg_dia'], "d9r_cmdt_guarda_sarg_dia": ctx_calc['d9r_cmdt_guarda_sarg_dia'],
        "d10e_cmdt_guarda_sarg_dia": ctx_calc['d10e_cmdt_guarda_sarg_dia'], "d10r_cmdt_guarda_sarg_dia": ctx_calc['d10r_cmdt_guarda_sarg_dia'],

        "d1e_cmdt_guarda": ctx_calc['d1e_cmdt_guarda'], "d1r_cmdt_guarda": ctx_calc['d1r_cmdt_guarda'],
        "d2e_cmdt_guarda": ctx_calc['d2e_cmdt_guarda'], "d2r_cmdt_guarda": ctx_calc['d2r_cmdt_guarda'],
        "d3e_cmdt_guarda": ctx_calc['d3e_cmdt_guarda'], "d3r_cmdt_guarda": ctx_calc['d3r_cmdt_guarda'],
        "d4e_cmdt_guarda": ctx_calc['d4e_cmdt_guarda'], "d4r_cmdt_guarda": ctx_calc['d4r_cmdt_guarda'],
        "d5e_cmdt_guarda": ctx_calc['d5e_cmdt_guarda'], "d5r_cmdt_guarda": ctx_calc['d5r_cmdt_guarda'],
        "d6e_cmdt_guarda": ctx_calc['d6e_cmdt_guarda'], "d6r_cmdt_guarda": ctx_calc['d6r_cmdt_guarda'],
        "d7e_cmdt_guarda": ctx_calc['d7e_cmdt_guarda'], "d7r_cmdt_guarda": ctx_calc['d7r_cmdt_guarda'],
        "d8e_cmdt_guarda": ctx_calc['d8e_cmdt_guarda'], "d8r_cmdt_guarda": ctx_calc['d8r_cmdt_guarda'],
        "d9e_cmdt_guarda": ctx_calc['d9e_cmdt_guarda'], "d9r_cmdt_guarda": ctx_calc['d9r_cmdt_guarda'],
        "d10e_cmdt_guarda": ctx_calc['d10e_cmdt_guarda'], "d10r_cmdt_guarda": ctx_calc['d10r_cmdt_guarda'],

        "d1e_sarg_dia": ctx_calc['d1e_sarg_dia'], "d1r_sarg_dia": ctx_calc['d1r_sarg_dia'],
        "d2e_sarg_dia": ctx_calc['d2e_sarg_dia'], "d2r_sarg_dia": ctx_calc['d2r_sarg_dia'],
        "d3e_sarg_dia": ctx_calc['d3e_sarg_dia'], "d3r_sarg_dia": ctx_calc['d3r_sarg_dia'],
        "d4e_sarg_dia": ctx_calc['d4e_sarg_dia'], "d4r_sarg_dia": ctx_calc['d4r_sarg_dia'],
        "d5e_sarg_dia": ctx_calc['d5e_sarg_dia'], "d5r_sarg_dia": ctx_calc['d5r_sarg_dia'],
        "d6e_sarg_dia": ctx_calc['d6e_sarg_dia'], "d6r_sarg_dia": ctx_calc['d6r_sarg_dia'],
        "d7e_sarg_dia": ctx_calc['d7e_sarg_dia'], "d7r_sarg_dia": ctx_calc['d7r_sarg_dia'],
        "d8e_sarg_dia": ctx_calc['d8e_sarg_dia'], "d8r_sarg_dia": ctx_calc['d8r_sarg_dia'],
        "d9e_sarg_dia": ctx_calc['d9e_sarg_dia'], "d9r_sarg_dia": ctx_calc['d9r_sarg_dia'],
        "d10e_sarg_dia": ctx_calc['d10e_sarg_dia'], "d10r_sarg_dia": ctx_calc['d10r_sarg_dia'],

        "d1e_pl_guarda": ctx_calc['d1e_pl_guarda'], "d1r_pl_guarda": ctx_calc['d1r_pl_guarda'],
        "d2e_pl_guarda": ctx_calc['d2e_pl_guarda'], "d2r_pl_guarda": ctx_calc['d2r_pl_guarda'],
        "d3e_pl_guarda": ctx_calc['d3e_pl_guarda'], "d3r_pl_guarda": ctx_calc['d3r_pl_guarda'],
        "d4e_pl_guarda": ctx_calc['d4e_pl_guarda'], "d4r_pl_guarda": ctx_calc['d4r_pl_guarda'],
        "d5e_pl_guarda": ctx_calc['d5e_pl_guarda'], "d5r_pl_guarda": ctx_calc['d5r_pl_guarda'],
        "d6e_pl_guarda": ctx_calc['d6e_pl_guarda'], "d6r_pl_guarda": ctx_calc['d6r_pl_guarda'],
        "d7e_pl_guarda": ctx_calc['d7e_pl_guarda'], "d7r_pl_guarda": ctx_calc['d7r_pl_guarda'],
        "d8e_pl_guarda": ctx_calc['d8e_pl_guarda'], "d8r_pl_guarda": ctx_calc['d8r_pl_guarda'],
        "d9e_pl_guarda": ctx_calc['d9e_pl_guarda'], "d9r_pl_guarda": ctx_calc['d9r_pl_guarda'],
        "d10e_pl_guarda": ctx_calc['d10e_pl_guarda'], "d10r_pl_guarda": ctx_calc['d10r_pl_guarda'],

        "d1e_cond_dia": ctx_calc['d1e_cond_dia'], "d1r_cond_dia": ctx_calc['d1r_cond_dia'],
        "d2e_cond_dia": ctx_calc['d2e_cond_dia'], "d2r_cond_dia": ctx_calc['d2r_cond_dia'],
        "d3e_cond_dia": ctx_calc['d3e_cond_dia'], "d3r_cond_dia": ctx_calc['d3r_cond_dia'],
        "d4e_cond_dia": ctx_calc['d4e_cond_dia'], "d4r_cond_dia": ctx_calc['d4r_cond_dia'],
        "d5e_cond_dia": ctx_calc['d5e_cond_dia'], "d5r_cond_dia": ctx_calc['d5r_cond_dia'],
        "d6e_cond_dia": ctx_calc['d6e_cond_dia'], "d6r_cond_dia": ctx_calc['d6r_cond_dia'],
        "d7e_cond_dia": ctx_calc['d7e_cond_dia'], "d7r_cond_dia": ctx_calc['d7r_cond_dia'],
        "d8e_cond_dia": ctx_calc['d8e_cond_dia'], "d8r_cond_dia": ctx_calc['d8r_cond_dia'],
        "d9e_cond_dia": ctx_calc['d9e_cond_dia'], "d9r_cond_dia": ctx_calc['d9r_cond_dia'],
        "d10e_cond_dia": ctx_calc['d10e_cond_dia'], "d10r_cond_dia": ctx_calc['d10r_cond_dia'],

        "d1e_socor_dia": ctx_calc['d1e_socor_dia'], "d1r_socor_dia": ctx_calc['d1r_socor_dia'],
        "d2e_socor_dia": ctx_calc['d2e_socor_dia'], "d2r_socor_dia": ctx_calc['d2r_socor_dia'],
        "d3e_socor_dia": ctx_calc['d3e_socor_dia'], "d3r_socor_dia": ctx_calc['d3r_socor_dia'],
        "d4e_socor_dia": ctx_calc['d4e_socor_dia'], "d4r_socor_dia": ctx_calc['d4r_socor_dia'],
        "d5e_socor_dia": ctx_calc['d5e_socor_dia'], "d5r_socor_dia": ctx_calc['d5r_socor_dia'],
        "d6e_socor_dia": ctx_calc['d6e_socor_dia'], "d6r_socor_dia": ctx_calc['d6r_socor_dia'],
        "d7e_socor_dia": ctx_calc['d7e_socor_dia'], "d7r_socor_dia": ctx_calc['d7r_socor_dia'],
        "d8e_socor_dia": ctx_calc['d8e_socor_dia'], "d8r_socor_dia": ctx_calc['d8r_socor_dia'],
        "d9e_socor_dia": ctx_calc['d9e_socor_dia'], "d9r_socor_dia": ctx_calc['d9r_socor_dia'],
        "d10e_socor_dia": ctx_calc['d10e_socor_dia'], "d10r_socor_dia": ctx_calc['d10r_socor_dia'],

        "d1e_quart_amg": ctx_calc['d1e_quart_amg'], "d1r_quart_amg": ctx_calc['d1r_quart_amg'],
        "d2e_quart_amg": ctx_calc['d2e_quart_amg'], "d2r_quart_amg": ctx_calc['d2r_quart_amg'],
        "d3e_quart_amg": ctx_calc['d3e_quart_amg'], "d3r_quart_amg": ctx_calc['d3r_quart_amg'],
        "d4e_quart_amg": ctx_calc['d4e_quart_amg'], "d4r_quart_amg": ctx_calc['d4r_quart_amg'],
        "d5e_quart_amg": ctx_calc['d5e_quart_amg'], "d5r_quart_amg": ctx_calc['d5r_quart_amg'],
        "d6e_quart_amg": ctx_calc['d6e_quart_amg'], "d6r_quart_amg": ctx_calc['d6r_quart_amg'],
        "d7e_quart_amg": ctx_calc['d7e_quart_amg'], "d7r_quart_amg": ctx_calc['d7r_quart_amg'],
        "d8e_quart_amg": ctx_calc['d8e_quart_amg'], "d8r_quart_amg": ctx_calc['d8r_quart_amg'],
        "d9e_quart_amg": ctx_calc['d9e_quart_amg'], "d9r_quart_amg": ctx_calc['d9r_quart_amg'],
        "d10e_quart_amg": ctx_calc['d10e_quart_amg'], "d10r_quart_amg": ctx_calc['d10r_quart_amg'],
    }

    return render(request, "infoboard/administracao/servicos/editar.html", context)


# EMENTA


@login_required()
@user_passes_test(admin_infoboard_ementa, login_url='/acesso_negado/')
def administracao_ementa(request):
    # -------------------------
    # 1️⃣ ANO ATUAL
    # -------------------------
    ano_atual = date.today().year

    # -------------------------
    # 2️⃣ LISTA DE ANOS (2019 → atual+10)
    # -------------------------
    anos = anos_aplicacao()

    # -------------------------
    # 3️⃣ ANO SELECIONADO (GET)
    # -------------------------
    ano_selecionado = request.GET.get("ano")

    if ano_selecionado:
        try:
            ano_selecionado = int(ano_selecionado)
        except ValueError:
            ano_selecionado = ano_atual
    else:
        ano_selecionado = ano_atual

    # Garantia de segurança
    if ano_selecionado not in anos:
        ano_selecionado = ano_atual

    # -------------------------
    # 4️⃣ FILTRAR EMENTAS POR ANO
    # -------------------------
    ementa = Ementa.objects.filter(data__year=ano_selecionado)

    # -------------------------
    # 5️⃣ FERIADOS DO ANO
    # -------------------------
    feriados_set = set(
        FeriadosGlobal.objects
        .exclude(data__isnull=True)
        .filter(data__year=ano_selecionado)
        .values_list("data", flat=True)
    )

    feriados_str_set = {d.strftime("%Y-%m-%d") for d in feriados_set}

    # -------------------------
    # 6️⃣ CONTEXT
    # -------------------------
    context = {
        "ementa": ementa,
        "feriados_str_set": feriados_str_set,
        "anos": anos,
        "ano_selecionado": ano_selecionado,
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({
            "html": render_to_string("infoboard/administracao/ementa/_linhas.html", context, request=request),
        })
    return render(request, "infoboard/administracao/ementa/lista.html", context)


def _modal_importacao_ementa(request, ano, *, erro="", linhas=None, existentes=0):
    colunas = [
        (nome, limite, Ementa._meta.get_field(nome).verbose_name)
        for nome, limite in CAMPOS_IMPORTACAO.items()
    ]
    registos = []
    cortados = 0
    token = ""
    if linhas is not None:
        feriados = set(FeriadosGlobal.objects.filter(data__in=linhas).values_list("data", flat=True))
        token = signing.dumps([dia.isoformat() for dia in linhas], salt="infoboard.ementa.importacao")
        for dia, valores in linhas.items():
            campos = []
            for nome, limite, rotulo in colunas:
                sobremesa = nome.startswith("sobremesa_")
                valor = "Fruta ou doce" if sobremesa else valores[nome]
                cortado = len(valor) > limite
                cortados += cortado
                campos.append((valor[:limite].rstrip(), limite, rotulo, cortado, sobremesa))
            registos.append((dia, dia.weekday() >= 5 or dia in feriados, campos))
    html = render_to_string(
        "infoboard/administracao/ementa/_modal_importar.html",
        dict(ano=ano, erro=erro, registos=registos, token=token, csrf_token=get_token(request),
             existentes=existentes, cortados=cortados, previsualizacao=linhas is not None),
    )
    return JsonResponse({"html": html}, status=422 if erro else 200)


@login_required()
@user_passes_test(admin_infoboard_ementa, login_url='/acesso_negado/')
@require_http_methods(["GET", "POST"])
def administracao_ementa_importar(request):
    ano_atual = date.today().year
    try:
        ano = int(request.POST.get("ano", request.GET.get("ano", ano_atual)))
    except ValueError:
        ano = ano_atual
    if ano not in anos_aplicacao():
        ano = ano_atual
    if request.method == "GET":
        return _modal_importacao_ementa(request, ano)

    if request.POST.get("etapa") == "gravar":
        try:
            dias = signing.loads(request.POST.get("token", ""), salt="infoboard.ementa.importacao")
            valores = json.loads(request.POST.get("linhas", ""))
            if not isinstance(valores, list) or not dias or len(dias) != len(valores):
                raise ValueError
            novos = []
            for dia, campos in zip(dias, valores):
                if (not isinstance(campos, list) or len(campos) != len(CAMPOS_IMPORTACAO)
                        or any(not isinstance(valor, str) for valor in campos)):
                    raise ValueError
                novos.append((_dt.date.fromisoformat(dia), {
                    campo: valor.replace("\x00", "").strip()[:limite].rstrip()
                    for (campo, limite), valor in zip(CAMPOS_IMPORTACAO.items(), campos)
                }))
        except (ValueError, signing.BadSignature):
            return JsonResponse({"erro": "A pré-visualização é inválida. Volta a carregar o ficheiro."}, status=422)
        criados = 0
        with transaction.atomic():
            for dia, campos in novos:
                _, criado = Ementa.objects.get_or_create(data=dia, defaults=campos)
                criados += criado
        ignorados = len(novos) - criados
        mensagem = f"Ementas importadas: {criados}."
        if ignorados:
            mensagem += f" Datas entretanto registadas e ignoradas: {ignorados}."
        return JsonResponse({"mensagem": mensagem})

    ficheiro = request.FILES.get("ficheiro")
    if not ficheiro:
        return _modal_importacao_ementa(request, ano, erro="Escolhe o ficheiro da ementa.")
    try:
        linhas = ler_ementa(ficheiro, ano)
    except ValueError as exc:
        return _modal_importacao_ementa(request, ano, erro=str(exc))
    except Exception:
        logging.getLogger(__name__).exception("Falha na leitura do ficheiro de ementa")
        return _modal_importacao_ementa(request, ano, erro="Não foi possível ler o ficheiro da ementa.")
    existentes = set(Ementa.objects.filter(data__in=linhas).values_list("data", flat=True))
    return _modal_importacao_ementa(
        request, ano, linhas={dia: valores for dia, valores in linhas.items() if dia not in existentes},
        existentes=len(existentes),
    )


def _resposta_modal_ementa(request, titulo, mensagem, form=None, ementa=None):
    if request.method == "POST" and (form is None or form.is_valid()):
        if form is None:
            ementa.delete()
        else:
            form.save()
        return JsonResponse({"mensagem": mensagem})

    html = render_to_string(
        "infoboard/administracao/ementa/_modal_form.html",
        {"titulo": titulo, "form": form, "registo": ementa},
        request=request,
    )
    return JsonResponse({"html": html}, status=422 if request.method == "POST" else 200)


@login_required()
@user_passes_test(admin_infoboard_ementa, login_url='/acesso_negado/')
def administracao_ementa_adicionar(request):
    form = EmentaForm(request.POST if request.method == "POST" else None, request.FILES or None)
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return _resposta_modal_ementa(request, "Adicionar ementa", "Ementa adicionada.", form=form)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Ementa adicionada com sucesso!")
        return HttpResponseRedirect(reverse('administracao_ementa'))
    context = {
        "form": form,
        "feriados_anuais": FeriadosGlobal.objects.all(),
    }

    return render(request, "infoboard/administracao/ementa/adicionar.html",
                  context)


@login_required()
@user_passes_test(admin_infoboard_ementa, login_url='/acesso_negado/')
def administracao_ementa_editar(request, pk=None):
    ementa = get_object_or_404(Ementa, id=pk)
    form = EmentaForm(request.POST if request.method == "POST" else None, request.FILES or None, instance=ementa)
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return _resposta_modal_ementa(request, "Editar ementa", "Ementa atualizada.", form=form, ementa=ementa)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, "Ementa editada sucesso!")
        return HttpResponseRedirect(reverse('administracao_ementa'))
    context = {
        "ementa": ementa,
        "form": form,
        "feriados_anuais": FeriadosGlobal.objects.all(),
    }

    return render(request, "infoboard/administracao/ementa/editar.html",
                  context)


@login_required()
@user_passes_test(admin_infoboard_ementa, login_url='/acesso_negado/')
def administracao_ementa_apagar(request, pk):
    ementa = get_object_or_404(Ementa, id=pk)
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return _resposta_modal_ementa(request, "Apagar ementa", "Ementa apagada.", ementa=ementa)
    if request.method == "POST":
        ementa.delete()
        messages.success(request, "Ementa apagada.")
        return HttpResponseRedirect(reverse("administracao_ementa"))
    return render(request, "infoboard/administracao/ementa/apagar.html", {"registo": ementa})
