import json
import openpyxl
import csv
from datetime import datetime, timedelta
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.dateparse import parse_datetime, parse_date
from django.db import transaction

from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from modulos.unidade.models import (
    ImportLog, AppUser, AppGroup, AppCompartment, AppTask, AppIndication, AppCleaning
)

import json
import openpyxl
from datetime import datetime, timedelta
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.dateparse import parse_datetime, parse_date
from django.db import transaction

from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from modulos.unidade.models import (
    ImportLog, AppUser, AppGroup, AppCompartment, AppTask, AppIndication, AppCleaning
)
import json
from datetime import date

from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.db.models import Sum

from modulos.unidade.models import GastosMensaisImpressao


def _formatar_mes(data):
    """
    Recebe uma data e devolve o mês no formato Jan/26, Fev/26, etc.
    """
    meses = {
        1: "Jan",
        2: "Fev",
        3: "Mar",
        4: "Abr",
        5: "Mai",
        6: "Jun",
        7: "Jul",
        8: "Ago",
        9: "Set",
        10: "Out",
        11: "Nov",
        12: "Dez",
    }

    return f"{meses[data.month]}/{str(data.year)[-2:]}"


def _criar_resumo_gasto(titulo, unidade, dados, cor_principal=None):
    """
    Cria o resumo de cada tipo de gasto.

    Exemplo:
    - Impressões
    - Água
    - Gás
    - Eletricidade
    """

    total = sum(item["valor"] for item in dados)
    media = total / len(dados) if dados else 0
    ultimo = dados[-1]["valor"] if dados else 0
    anterior = dados[-2]["valor"] if len(dados) >= 2 else 0
    variacao = ultimo - anterior

    return {
        "titulo": titulo,
        "unidade": unidade,
        "total": round(total, 2),
        "media": round(media, 2),
        "ultimo": round(ultimo, 2),
        "variacao": round(variacao, 2),
        "dados": dados,
        "cor_principal": cor_principal,
    }


def _fake_data_ultimos_12_meses(valores):
    """
    Dados temporários para Água, Gás e Eletricidade.

    Depois, quando criares os models reais, basta substituir esta função
    por queries à base de dados.
    """

    meses = [
        "Ago/25", "Set/25", "Out/25", "Nov/25",
        "Dez/25", "Jan/26", "Fev/26", "Mar/26",
        "Abr/26", "Mai/26", "Jun/26", "Jul/26",
    ]

    dados = []

    for mes, valor in zip(meses, valores):
        dados.append({
            "mes": mes,
            "valor": valor,
        })

    return dados


@login_required(login_url="/login/")
def unidade_registo_analise_gastos_mensais(request):
    """
    Dashboard de gastos mensais da unidade.

    Para já:
    - Impressões vem do model real GastosMensaisImpressao;
    - Água, Gás e Eletricidade usam fake data;
    - Tudo fica preparado para no futuro trocar fake data por models reais.
    """

    impressoes_queryset = GastosMensaisImpressao.objects.all().order_by("-data")[:12]
    impressoes_queryset = list(reversed(impressoes_queryset))

    dados_impressoes = []

    for registo in impressoes_queryset:
        pb = registo.pb or 0
        cores = registo.cores or 0

        dados_impressoes.append({
            "mes": _formatar_mes(registo.data),
            "valor": pb + cores,
            "pb": pb,
            "cores": cores,
        })

    gastos_dashboard = {
        "impressoes": _criar_resumo_gasto(
            titulo="Impressões",
            unidade="impressões",
            dados=dados_impressoes,
        ),

        "agua": _criar_resumo_gasto(
            titulo="Água",
            unidade="m³",
            dados=_fake_data_ultimos_12_meses([
                124, 118, 132, 127,
                140, 136, 129, 144,
                151, 148, 156, 149,
            ]),
        ),

        "gas": _criar_resumo_gasto(
            titulo="Gás",
            unidade="m³",
            dados=_fake_data_ultimos_12_meses([
                82, 79, 95, 108,
                132, 146, 139, 118,
                92, 76, 68, 71,
            ]),
        ),

        "eletricidade": _criar_resumo_gasto(
            titulo="Eletricidade",
            unidade="kWh",
            dados=_fake_data_ultimos_12_meses([
                2450, 2380, 2525, 2690,
                2840, 2965, 2890, 2740,
                2610, 2550, 2665, 2720,
            ]),
        ),
    }

    ultima_atualizacao = GastosMensaisImpressao.objects.order_by("-data").first()

    context = {
        "gastos_dashboard": gastos_dashboard,
        "ultima_atualizacao": ultima_atualizacao,
    }

    return render(
        request,
        "unidade/registo_analise/gastos_mensais/gastos_mensais.html",
        context
    )


@login_required(login_url="/login/")
def unidade_registo_analise(request):
    context = {}
    return render(request, 'unidade/registo_analise/index.html', context)


@login_required(login_url="/login/")
def unidade_registo_analise_limpezas(request):
    last_import = ImportLog.objects.order_by('-imported_at').first()

    # Dados para alimentar os filtros iniciais das abas
    grupos = AppGroup.objects.all().order_by('name')
    compartimentos_sem_grupo = AppCompartment.objects.filter(group__isnull=True, is_active=True).order_by('name')
    funcionarios = AppUser.objects.filter(role="USER").order_by('full_name')

    context = {
        'last_import': last_import.imported_at if last_import else None,
        'grupos': grupos,
        'compartimentos_sem_grupo': compartimentos_sem_grupo,
        'funcionarios': funcionarios,
    }
    return render(request, 'unidade/registo_analise/limpezas/index.html', context)


@login_required
@require_POST
def importar_json_limpezas(request):
    if 'json_file' not in request.FILES:
        return JsonResponse({'success': False, 'message': 'Nenhum ficheiro enviado.'}, status=400)

    try:
        file = request.FILES['json_file']
        data = json.load(file)
        export_date = parse_datetime(data.get('exportDate'))

        with transaction.atomic():
            # 1. LIMPEZA CONTROLADA DAS TABELAS
            AppCleaning.performed_tasks.through.objects.all().delete()
            AppCleaning.objects.all().delete()

            AppIndication.users.through.objects.all().delete()
            AppIndication.tasks.through.objects.all().delete()
            AppIndication.objects.all().delete()

            AppCompartment.objects.all().delete()
            AppGroup.objects.all().delete()
            AppTask.objects.all().delete()
            AppUser.objects.all().delete()

            # 2. CARGA DE NOVOS DADOS
            for u in data.get('users', []):
                AppUser.objects.create(
                    id=u['id'],
                    username=u.get('username'),
                    pin=u.get('pin'),
                    description=u.get('description'),
                    full_name=u.get('full_name'),
                    photo_url=u.get('photo_url'),
                    role=u.get('role'),
                    is_active=u.get('is_active', True)
                )

            for g in data.get('groups', []):
                AppGroup.objects.create(
                    id=g['id'],
                    name=g.get('name'),
                    created_at=parse_datetime(g.get('created_at'))
                )

            for c in data.get('compartments', []):
                AppCompartment.objects.create(
                    id=c['id'],
                    name=c.get('name'),
                    group_id=c.get('group_id'),
                    description=c.get('description'),
                    qr_code_key=c.get('qr_code_key'),
                    is_active=c.get('is_active', True),
                    created_at=parse_datetime(c.get('created_at'))
                )

            for t in data.get('tasks', []):
                AppTask.objects.create(
                    id=t['id'],
                    name=t.get('name'),
                    description=t.get('description'),
                    created_at=parse_datetime(t.get('created_at'))
                )

            for ind in data.get('indications', []):
                AppIndication.objects.create(
                    id=ind['id'],
                    compartment_id=ind.get('compartment_id'),
                    urgency=ind.get('urgency'),
                    instructions=ind.get('instructions'),
                    scheduled_date=parse_date(ind.get('scheduled_date')),
                    is_completed=ind.get('is_completed', False),
                    created_at=parse_datetime(ind.get('created_at'))
                )

            for iu in data.get('indicationUsers', []):
                try:
                    ind_obj = AppIndication.objects.get(id=iu['indication_id'])
                    ind_obj.users.add(iu['user_id'])
                except AppIndication.DoesNotExist:
                    pass

            for it in data.get('indicationTasks', []):
                try:
                    ind_obj = AppIndication.objects.get(id=it['indication_id'])
                    ind_obj.tasks.add(it['task_id'])
                except AppIndication.DoesNotExist:
                    pass

            for cl in data.get('cleanings', []):
                AppCleaning.objects.create(
                    id=cl['id'],
                    user_id=cl.get('user_id'),
                    compartment_id=cl.get('compartment_id'),
                    indication_id=cl.get('indication_id'),
                    start_time=parse_datetime(cl.get('start_time')),
                    end_time=parse_datetime(cl.get('end_time')),
                    pause_duration_seconds=cl.get('pause_duration_seconds', 0),
                    observations=cl.get('observations'),
                    created_at=parse_datetime(cl.get('created_at'))
                )

            for cpt in data.get('cleaningPerformedTasks', []):
                try:
                    cl_obj = AppCleaning.objects.get(id=cpt['cleaning_id'])
                    cl_obj.performed_tasks.add(cpt['task_id'])
                except AppCleaning.DoesNotExist:
                    pass

            ImportLog.objects.create(export_date=export_date or datetime.now())

        return JsonResponse({'success': True, 'message': 'Base de dados limpa e sincronizada com sucesso!'})

    except Exception as e:
        return JsonResponse({'success': False, 'message': f'Erro crítico no processamento. Operação cancelada: {str(e)}'}, status=500)


# ==========================================
# ENDPOINTS AJAX PARA O LAYOUT PREMIUM
# ==========================================

@login_required
def api_calendario_dados(request):
    ano = int(request.GET.get('ano', datetime.now().year))
    mes = int(request.GET.get('mes', datetime.now().month))
    cleanings = AppCleaning.objects.filter(start_time__year=ano, start_time__month=mes)
    dias_com_limpeza = list(set([c.start_time.day for c in cleanings]))
    return JsonResponse({'dias': dias_com_limpeza})


@login_required
def api_limpezas_por_dia(request):
    data_str = request.GET.get('data')
    target_date = datetime.strptime(data_str, '%Y-%m-%d').date()
    cleanings = AppCleaning.objects.filter(start_time__date=target_date).order_by('start_time')

    res = []
    for c in cleanings:
        res.append({
            'id': c.id,
            'funcionario': c.user.full_name or c.user.username,
            'grupo': c.compartment.group.name if c.compartment.group else '',
            'compartimento': c.compartment.name,
            'inicio': c.start_time.strftime('%H:%M:%S'),
            'fim': c.end_time.strftime('%H:%M:%S'),
            'duracao': c.duration_minutes,
            'obs': c.observations or '',
            'tarefas': ", ".join([t.name for t in c.performed_tasks.all()])
        })
    return JsonResponse({'cleanings': res})


@login_required
def api_compartimentos_dados(request):
    grupo_id = request.GET.get('grupo_id', None)
    compartimento_id = request.GET.get('compartimento_id', None)

    start_str = request.GET.get('start')
    end_str = request.GET.get('end')

    if start_str and end_str:
        start_date = datetime.strptime(start_str, '%Y-%m-%d')
        end_date = datetime.strptime(end_str, '%Y-%m-%d') + timedelta(days=1)
    else:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)

    cleanings = AppCleaning.objects.filter(start_time__range=(start_date, end_date))

    compartimentos_html = []
    if grupo_id:
        cleanings = cleanings.filter(compartment__group_id=grupo_id)
        comps = AppCompartment.objects.filter(group_id=grupo_id).order_by('name')
        for cp in comps:
            compartimentos_html.append({'id': str(cp.id), 'name': cp.name})

    if compartimento_id:
        cleanings = cleanings.filter(compartment_id=compartimento_id)

    cleanings = cleanings.order_by('-start_time')

    cleanings_data = []
    for c in cleanings:
        cleanings_data.append({
            'funcionario': c.user.full_name or c.user.username,
            'grupo': c.compartment.group.name if c.compartment.group else '',
            'compartimento': c.compartment.name,
            'inicio': c.start_time.strftime('%d/%m/%Y %H:%M'),
            'duracao': c.duration_minutes,
            'tarefas': ", ".join([t.name for t in c.performed_tasks.all()])
        })

    return JsonResponse({
        'compartimentos': compartimentos_html,
        'cleanings': cleanings_data
    })


@login_required
def api_funcionarios_dados(request):
    user_id = request.GET.get('user_id', None)
    start_str = request.GET.get('start')
    end_str = request.GET.get('end')

    if start_str and end_str:
        start_date = datetime.strptime(start_str, '%Y-%m-%d')
        end_date = datetime.strptime(end_str, '%Y-%m-%d') + timedelta(days=1)
    else:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)

    cleanings = AppCleaning.objects.filter(start_time__range=(start_date, end_date))

    if user_id:
        cleanings = cleanings.filter(user_id=user_id)

    cleanings = cleanings.order_by('-start_time')

    cleanings_data = []
    for c in cleanings:
        cleanings_data.append({
            'funcionario': c.user.full_name or c.user.username,
            'grupo': c.compartment.group.name if c.compartment.group else '',
            'compartimento': c.compartment.name,
            'inicio': c.start_time.strftime('%d/%m/%Y %H:%M'),
            'duracao': c.duration_minutes,
            'tarefas': ", ".join([t.name for t in c.performed_tasks.all()])
        })

    return JsonResponse({'cleanings': cleanings_data})


# ==========================================
# EXPORTAÇÃO EXCEL EM FORMATO NATIVO .XLSX
# ==========================================
@login_required
def exportar_limpezas_excel(request):
    tipo = request.GET.get('tipo')
    start_str = request.GET.get('start')
    end_str = request.GET.get('end')
    target_id = request.GET.get('target_id')

    cleanings = AppCleaning.objects.all()
    titulo_filtro = "Filtro Aplicado: Geral"

    if tipo == 'dia' and start_str:
        target_date = datetime.strptime(start_str, '%Y-%m-%d').date()
        cleanings = cleanings.filter(start_time__date=target_date).order_by('start_time')
        titulo_filtro = f"Relatório do Dia: {target_date.strftime('%d/%m/%Y')}"

    elif tipo == 'compartimento':
        if start_str and end_str:
            cleanings = cleanings.filter(start_time__range=(start_str, end_str + " 23:59:59"))
        if target_id:
            if AppGroup.objects.filter(id=target_id).exists():
                cleanings = cleanings.filter(compartment__group_id=target_id)
                titulo_filtro = f"Grupo: {AppGroup.objects.get(id=target_id).name} | Período: {start_str} a {end_str}"
            else:
                cleanings = cleanings.filter(compartment_id=target_id)
                titulo_filtro = f"Compartimento: {AppCompartment.objects.get(id=target_id).name} | Período: {start_str} a {end_str}"

    elif tipo == 'funcionario':
        if start_str and end_str:
            cleanings = cleanings.filter(start_time__range=(start_str, end_str + " 23:59:59"))
        if target_id:
            cleanings = cleanings.filter(user_id=target_id)
            titulo_filtro = f"Funcionário: {AppUser.objects.get(id=target_id).full_name} | Período: {start_str} a {end_str}"

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Registos de Limpeza"
    ws.views.sheetView[0].showGridLines = True

    fill_titulo = PatternFill(start_color="F3F3F4", end_color="F3F3F4", fill_type="solid")
    fill_header = PatternFill(start_color="1AB394", end_color="1AB394", fill_type="solid")
    font_titulo = Font(name="Arial", size=12, bold=True, color="2F4050")
    font_header = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    font_body = Font(name="Arial", size=10, color="676A6C")

    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")

    thin_border = Border(
        left=Side(style='thin', color='E7EAEC'), right=Side(style='thin', color='E7EAEC'),
        top=Side(style='thin', color='E7EAEC'), bottom=Side(style='thin', color='E7EAEC')
    )

    ws.merge_cells('A1:H1')
    ws['A1'] = titulo_filtro
    ws['A1'].font = font_titulo
    ws['A1'].alignment = align_left
    ws['A1'].fill = fill_titulo
    ws.row_dimensions[1].height = 35

    ws.append([])

    headers = ['Funcionário', 'Grupo / Edifício', 'Compartimento', 'Data Início', 'Data Fim', 'Duração', 'Tarefas Executadas', 'Observações']
    ws.append(headers)
    ws.row_dimensions[3].height = 26

    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col_num)
        cell.font = font_header
        cell.fill = fill_header
        cell.alignment = align_center
        cell.border = thin_border

    row_idx = 4
    for c in cleanings:
        row_data = [
            c.user.full_name or c.user.username,
            c.compartment.group.name if c.compartment.group else '',
            c.compartment.name,
            c.start_time.strftime('%d/%m/%Y %H:%M:%S'),
            c.end_time.strftime('%d/%m/%Y %H:%M:%S'),
            f"{c.duration_minutes} min",
            ", ".join([t.name for t in c.performed_tasks.all()]),
            c.observations or ''
        ]
        ws.append(row_data)
        ws.row_dimensions[row_idx].height = 20

        for col_num in range(1, 9):
            cell = ws.cell(row=row_idx, column=col_num)
            cell.font = font_body
            cell.border = thin_border
            cell.alignment = align_center if col_num in [4, 5, 6] else align_left

        row_idx += 1

    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.row == 1:
                continue
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 4, 15)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="Relatorio_Limpezas.xlsx"'
    wb.save(response)

    return response
