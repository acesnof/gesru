from datetime import date
from io import BytesIO

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from django.contrib.auth.decorators import login_required
from django.db.models import Max, Min, Prefetch, Q
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone
from modulos.administracao.models import EscalasServico, SeccaoGrupo
from modulos.pessoas.vinculadas.models import PessoaVinculada, PessoaVinculadaPedidosAutorizacao
from modulos.unidade.models import PASSARExpediente, ListaTelefonica
from modulos.unidade.v_views.views_unidade_passar_expediente import (
    anos_filtro_passar,
    data_hora_em_vigor_passar,
    filtrar_passar_em_vigor,
    filtrar_passar_por_ano,
)
from modulos.infoboard.v_views.visualizacao_views import get_infoboard_escalas_servico_context


def _autorizacoes_saida_queryset(modo, agora, ano=None):
    autorizacoes = PessoaVinculadaPedidosAutorizacao.objects.filter(
        estado=PessoaVinculadaPedidosAutorizacao.ESTADO_APROVADO,
        tipo__controlo_saida_unidade=True,
    ).select_related(
        'tipo', 'quem_pede_autorizacao', 'quem_pede_autorizacao__pessoa_vinculada',
        'decidido_por', 'decidido_por__pessoa_vinculada',
    )
    if modo == 'em_vigor':
        autorizacoes = autorizacoes.filter(data_hora_inicio__lte=agora, data_hora_fim__gte=agora)
    elif modo == 'futuras':
        autorizacoes = autorizacoes.filter(data_hora_inicio__gt=agora)
    elif modo == 'todas' and ano:
        # Autorizações cujo período (início → fim) toca o ano escolhido.
        autorizacoes = autorizacoes.filter(
            data_hora_inicio__date__lte=date(ano, 12, 31),
            data_hora_fim__date__gte=date(ano, 1, 1),
        )
    return autorizacoes.order_by('data_hora_inicio')


def _anos_filtro_autorizacoes(request):
    """
    Anos do filtro «Todas» das Autorizações Saída (mais recente primeiro)
    e o ano escolhido em ?ano_autorizacoes= (por defeito, o ano atual).
    """

    ano_atual = timezone.localdate().year
    limites = PessoaVinculadaPedidosAutorizacao.objects.filter(
        estado=PessoaVinculadaPedidosAutorizacao.ESTADO_APROVADO,
        tipo__controlo_saida_unidade=True,
    ).aggregate(primeiro=Min('data_hora_inicio'), ultimo=Max('data_hora_fim'))
    ano_min = timezone.localtime(limites['primeiro']).year if limites['primeiro'] else ano_atual
    ano_max = timezone.localtime(limites['ultimo']).year if limites['ultimo'] else ano_atual
    anos = list(range(max(ano_max, ano_atual), min(ano_min, ano_atual) - 1, -1))

    try:
        ano_escolhido = int(request.GET.get('ano_autorizacoes') or ano_atual)
    except (TypeError, ValueError):
        ano_escolhido = ano_atual

    return anos, ano_escolhido


def _pessoa_vinculada_do_request(request):
    try:
        return request.user.pessoa_vinculada
    except PessoaVinculada.DoesNotExist:
        return None
    except Exception:
        return None


def _passars_queryset():
    """
    Queryset base das PASSAR.

    A ordenação final NÃO é feita aqui, porque:
    - quando mostramos só ativas, queremos ordenar por data_hora_fim ascendente;
    - quando mostramos todas, queremos primeiro as ativas por data_hora_fim ascendente
      e depois as inativas por data_hora_fim descendente.

    Essa lógica fica em _contexto_passar().
    """

    return (
        PASSARExpediente.objects
        .select_related(
            'entidade',
            'entidade__user',
            'entidade__user__pessoa_vinculada_identificacao',
            'entidade__user__pessoa_vinculada_identificacao__posto_categoria_civil',
            'entidade__user__pessoa_vinculada_identificacao__forma_prestacao_servico',
            'entidade__user__pessoa_vinculada_identificacao__situacao_geral',
            'entidade__user__pessoa_vinculada_carreira_qualificacao',
            'entidade__user__pessoa_vinculada_carreira_qualificacao__arma_servico',
            'seccao_grupo',
        )
        .prefetch_related(
            Prefetch(
                'acoes',
                queryset=EscalasServico.objects.all().order_by('ordem', 'nome')
            ),
            'anexos',
        )
    )


def _contexto_passar(request):
    """
    Contexto das PASSAR.

    Regras de ordenação:

    1. Modo normal:
       Mostra apenas PASSAR ativas.
       Ordena por data_hora_fim ascendente.
       Assim, a PASSAR que termina mais perto da data/hora atual aparece primeiro.

    2. Modo todas:
       Mostra primeiro as ativas, também por data_hora_fim ascendente.
       Depois mostra as inativas, por data_hora_fim descendente.
       Assim, nas inativas, aparece primeiro a que terminou mais recentemente.
    """

    agora = timezone.now()
    mostrar_todas = request.GET.get('todas') == '1'

    passars_base = _passars_queryset()

    total_todas = PASSARExpediente.objects.count()
    total_ativas = PASSARExpediente.objects.filter(data_hora_fim__gte=agora).count()

    anos, ano_escolhido = anos_filtro_passar(request)
    em_vigor, em_vigor_texto = data_hora_em_vigor_passar(request)

    if mostrar_todas:
        passars_base = filtrar_passar_por_ano(passars_base, ano_escolhido)

        passars_ativas = (
            passars_base
            .filter(data_hora_fim__gte=agora)
            .order_by(
                'data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        passars_inativas = (
            passars_base
            .filter(data_hora_fim__lt=agora)
            .order_by(
                '-data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        passars = list(passars_ativas) + list(passars_inativas)
        total_visiveis = len(passars)

    else:
        # Filtro «Em vigor em» (por defeito, a data/hora atual).
        passars_filtradas = filtrar_passar_em_vigor(passars_base, em_vigor)

        passars = (
            passars_filtradas
            .order_by(
                'data_hora_fim',
                'data_hora_inicio',
                'seccao_grupo__ordem',
                'assunto',
                'id'
            )
        )

        total_visiveis = passars.count()

    seccoes_grupos = SeccaoGrupo.objects.all().order_by('ordem', 'nome')

    escalas = (
        EscalasServico.objects
        .filter(
            ativa=True,
            espelho_os=True,
            tipo_servico__nome='Serviço Interno'
        )
        .order_by('ordem', 'nome')
    )

    return {
        'passars': passars,
        'mostrar_todas': mostrar_todas,
        'total_todas': total_todas,
        'total_ativas': total_ativas,
        'total_visiveis': total_visiveis,
        'seccoes_grupos': seccoes_grupos,
        'escalas': escalas,
        'agora': agora,
        'anos': anos,
        'ano_escolhido': ano_escolhido,
        'em_vigor_texto': em_vigor_texto,
    }


def _contexto_dashboard_servico_diario(request):
    context = _contexto_passar(request)

    context.update({
        'lista_telefonica': ListaTelefonica.objects.order_by('-data', '-id').first(),
    })

    context.update(get_infoboard_escalas_servico_context())

    agora = timezone.now()
    modo_autorizacoes = request.GET.get('autorizacoes', 'em_vigor')
    if modo_autorizacoes not in ('em_vigor', 'futuras', 'todas'):
        modo_autorizacoes = 'em_vigor'
    anos_autorizacoes, ano_autorizacoes = _anos_filtro_autorizacoes(request)
    autorizacoes = _autorizacoes_saida_queryset(modo_autorizacoes, agora, ano_autorizacoes)
    context.update({
        'autorizacoes_saida': autorizacoes,
        'modo_autorizacoes': modo_autorizacoes,
        'anos_autorizacoes': anos_autorizacoes,
        'ano_autorizacoes': ano_autorizacoes,
        'total_autorizacoes_em_vigor': PessoaVinculadaPedidosAutorizacao.objects.filter(
            estado=PessoaVinculadaPedidosAutorizacao.ESTADO_APROVADO,
            tipo__controlo_saida_unidade=True,
            data_hora_inicio__lte=agora,
            data_hora_fim__gte=agora,
        ).count(),
    })

    return context


@login_required(login_url="/login/")
def unidade_servico_diario_dashboard(request):
    context = _contexto_dashboard_servico_diario(request)
    return render(request, 'unidade/servico_diario/dashboard.html', context)


@login_required(login_url="/login/")
def unidade_servico_diario_autorizacoes_saida_excel(request):
    agora = timezone.now()
    modo = request.GET.get('autorizacoes', 'em_vigor')
    if modo not in ('em_vigor', 'futuras', 'todas'):
        modo = 'em_vigor'

    _, ano = _anos_filtro_autorizacoes(request)
    autorizacoes = _autorizacoes_saida_queryset(modo, agora, ano)
    ids = [valor for valor in (request.GET.get('ids') or '').split(',') if valor.isdigit()]
    pesquisa = (request.GET.get('pesquisa') or '').strip()
    if 'ids' in request.GET:
        autorizacoes = autorizacoes.filter(pk__in=ids)
    elif pesquisa:
        autorizacoes = autorizacoes.filter(
            Q(tipo__nome__icontains=pesquisa)
            | Q(descricao__icontains=pesquisa)
            | Q(quem_pede_autorizacao__username__icontains=pesquisa)
            | Q(quem_pede_autorizacao__first_name__icontains=pesquisa)
            | Q(quem_pede_autorizacao__last_name__icontains=pesquisa)
            | Q(decidido_por__username__icontains=pesquisa)
            | Q(decidido_por__first_name__icontains=pesquisa)
            | Q(decidido_por__last_name__icontains=pesquisa)
        ).distinct()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Autorizações Saída'
    ws.sheet_view.showGridLines = False

    titulo = f"Autorizações Saída no dia {timezone.localtime(agora).strftime('%d/%m/%Y às %Hh%M')}."
    ws.merge_cells('A1:F1')
    ws['A1'] = titulo
    ws['A1'].font = Font(name='Arial', size=14, bold=True, color='FFFFFF')
    ws['A1'].fill = PatternFill('solid', fgColor='2EB395')
    ws['A1'].alignment = Alignment(horizontal='left', vertical='center')
    ws.row_dimensions[1].height = 26

    headers = ['Entidade', 'Tipo', 'Descrição', 'Início', 'Fim', 'Aprovado por']
    for coluna, cabecalho in enumerate(headers, 1):
        cell = ws.cell(row=3, column=coluna, value=cabecalho)
        cell.font = Font(name='Arial', size=10, bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='2F4050')
        cell.alignment = Alignment(horizontal='left', vertical='center')

    for linha, autorizacao in enumerate(autorizacoes, 4):
        requerente = getattr(autorizacao.quem_pede_autorizacao, 'pessoa_vinculada', None)
        decisor = getattr(autorizacao.decidido_por, 'pessoa_vinculada', None)
        valores = [
            requerente.nim_posto_forma_arma_nome if requerente else str(autorizacao.quem_pede_autorizacao),
            str(autorizacao.tipo),
            autorizacao.descricao,
            timezone.localtime(autorizacao.data_hora_inicio).strftime('%d/%m/%Y %H:%M'),
            timezone.localtime(autorizacao.data_hora_fim).strftime('%d/%m/%Y %H:%M'),
            decisor.nim_posto_forma_arma_nome if decisor else str(autorizacao.decidido_por or ''),
        ]
        for coluna, valor in enumerate(valores, 1):
            cell = ws.cell(row=linha, column=coluna, value=valor)
            cell.font = Font(name='Arial', size=10, color='2F4050')
            cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)

    larguras = [38, 25, 48, 19, 19, 38]
    for coluna, largura in enumerate(larguras, 1):
        ws.column_dimensions[get_column_letter(coluna)].width = largura
    ws.freeze_panes = 'A4'
    ws.auto_filter.ref = f'A3:F{max(ws.max_row, 3)}'

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    nome = f"autorizacoes_saida_{timezone.localtime(agora).strftime('%Y%m%d_%H%M')}.xlsx"
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename="{nome}"'
    return response
