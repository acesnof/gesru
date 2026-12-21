from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponseBadRequest, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.views.decorators.vary import vary_on_headers
from modulos.administracao.forms import *
from modulos.gestao.forms import *
from modulos.gestao.filters import *
from modulos.permissoes import admin_comando_secr_cmd
from modulos.pessoas.vinculadas.models import AnulacaoLicencaSecretaria, GuiaDeMarchaPedido, PessoaVinculadaSituacaoDiariaIndividual
from django.db.models import Q
from django.utils import timezone
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.http import JsonResponse
from django.db import transaction
from django.db.models import Case, When, IntegerField
from django.db.models import F, Max
from datetime import datetime, time


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_dashboard(request):
    hoje = timezone.now()

    # 🔹 GUIAS INTERNAS ATRASADAS
    guias_atrasadas = (
        GuiasMarcha.objects
        .filter(Q(data_hora_fim__lt=hoje) | Q(data_hora_fim__lt=hoje.date()))
        .filter(Q(ignorar_alertas=False) | Q(ignorar_alertas__isnull=True))
        .filter(Q(publicacao_regresso__isnull=True) | Q(publicacao_regresso='') | Q(data_publicacao_regresso__isnull=True))
        .select_related('individual_pedido')
        .order_by('-ano', '-numero')
    )
    total_guias_atrasadas = guias_atrasadas.count()

    # 🔹 GUIAS INTERNAS (NOVO) SEM PUBLICAÇÃO DO REGRESSO EM O.S.
    from modulos.pessoas.vinculadas.models import GuiaDeMarcha
    gm_novas_atrasadas = list(
        GuiaDeMarcha.objects.filter(data_hora_fim__lt=hoje).exclude(pedido__estado=GuiaDeMarchaPedido.ESTADO_ANULADO)
        .filter(Q(publicacao_regresso='') | Q(publicacao_regresso__isnull=True) | Q(data_publicacao_regresso__isnull=True))
        .select_related('titular', 'destino').order_by('-ano', '-numero')
    )

    # 🔹 GUIAS EXTERNAS NÃO CONCLUÍDAS
    guias_externas_pendentes = (
        GuiasMarchaExternas.objects
        .filter(conclusao=False, ignorar_alertas=False)
        .order_by('-data_hora_apresentacao')
    )
    total_guias_externas_pendentes = guias_externas_pendentes.count()

    # 🔹 GUIAS SECÇÃO FORMAÇÃO — PENDENTES DE PUBLICAÇÃO
    guias_formacao_pendentes = (
        FormandosFormacaoEmCurso.objects
        .filter(
            Q(data_fecho__lt=hoje) | Q(data_fecho__lt=hoje.date()),  # já passou a data de fecho
            Q(secr_cmd_fecho=False) | Q(secr_cmd_fecho__isnull=True)  # ainda não fechada
        )
        .select_related('formacao_em_curso', 'user')
        .order_by('-formacao_em_curso__pfa__data_inicio')
    )

    total_guias_formacao_pendentes = guias_formacao_pendentes.count()

    # 🔹 EFETIVOS INOPINADOS
    itens_inop = (
        EscalasServicoRegistoEscalaItem.objects
        .filter(~Q(efetivo_inopinado__isnull=True), ~Q(efetivo_inopinado__exact=""))
        .filter(Q(controlo_inopinado__isnull=True) | Q(controlo_inopinado__lancado_em_os=False))
        .select_related("registo", "escala_servico")
        .order_by("-registo__dia")
    )
    registros_inop = [
        {
            "dia": item.registo.dia,
            "escala_servico": item.escala_servico.nome,
            "texto_detalhe": f"Em {item.registo.dia.strftime('%d/%m/%Y')} entrou de Serviço de {item.escala_servico.nome} o {item.efetivo_inopinado} e não o {item.efetivo}, como publicado.",
        }
        for item in itens_inop
    ]
    total_registros_inop = len(registros_inop)

    # 🔹 GUIAS DE MARCHA (NOVO SISTEMA): pedidos acabados de chegar e pedidos de anulação por decidir
    gm_pedidos = list(
        GuiaDeMarchaPedido.objects.filter(Q(estado=GuiaDeMarchaPedido.ESTADO_ENVIADO) | GuiaDeMarchaPedido.filtro_anulacao_pendente())
        .select_related('titular', 'destino', 'criado_por__pessoa_vinculada', 'guia').order_by('-criado_em')
    )
    gm_pedidos_anulacao = [p for p in gm_pedidos if p.anulacao_pendente]
    gm_pedidos_novos = [p for p in gm_pedidos if not p.anulacao_pendente]
    gm_pedidos_escalas = list(
        GuiaDeMarchaPedido.objects.filter(GuiaDeMarchaPedido.filtro_sem_verificacao_escalas())
        .select_related('titular', 'destino', 'guia').order_by('data_hora_inicio')
    )

    context = {
        'guias_atrasadas': guias_atrasadas,
        'gm_novas_atrasadas': gm_novas_atrasadas,
        'total_guias_atrasadas': total_guias_atrasadas,
        'guias_externas_pendentes': guias_externas_pendentes,
        'total_guias_externas_pendentes': total_guias_externas_pendentes,
        'guias_formacao_pendentes': guias_formacao_pendentes,
        'total_guias_formacao_pendentes': total_guias_formacao_pendentes,
        'registros_inop': registros_inop,
        'total_registros_inop': total_registros_inop,
        'gm_pedidos_novos': gm_pedidos_novos,
        'gm_pedidos_anulacao': gm_pedidos_anulacao,
        'gm_pedidos_escalas': gm_pedidos_escalas,
        'total_pedidos_gm': len({p.pk for p in gm_pedidos} | {p.pk for p in gm_pedidos_escalas}),
    }
    return render(request, 'gestao/comando/secr_cmd/index.html', context)


def _get_dashboard_guias_queryset(tipo):
    hoje = timezone.now()

    if tipo == "internas":
        return (
            GuiasMarcha.objects
            .filter(Q(data_hora_fim__lt=hoje) | Q(data_hora_fim__lt=hoje.date()))
            .filter(Q(ignorar_alertas=False) | Q(ignorar_alertas__isnull=True))
            .filter(
                Q(publicacao_regresso__isnull=True) |
                Q(publicacao_regresso='') |
                Q(data_publicacao_regresso__isnull=True)
            )
            .select_related("individual_pedido")
        )

    if tipo == "externas":
        return (
            GuiasMarchaExternas.objects
            .filter(conclusao=False)
            .filter(Q(ignorar_alertas=False) | Q(ignorar_alertas__isnull=True))
        )

    return GuiasMarcha.objects.none()


def _ordenar_guias_pela_ordem_dos_ids(queryset, ids):
    preserva_ordem = Case(
        *[When(id=guia_id, then=posicao) for posicao, guia_id in enumerate(ids)],
        output_field=IntegerField()
    )
    return queryset.order_by(preserva_ordem)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url="/acesso_negado/")
def ajax_comando_secr_cmd_guias_alertas_modal(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=405)

    tipo = request.POST.get("tipo")
    guia_ids = request.POST.getlist("guia_ids[]") or request.POST.getlist("guia_ids")

    if tipo not in ["internas", "externas"]:
        return JsonResponse({"success": False, "error": "Tipo de guia inválido."}, status=400)

    if not guia_ids:
        return JsonResponse({"success": False, "error": "Não foi selecionada nenhuma guia."}, status=400)

    try:
        guia_ids = [int(x) for x in guia_ids]
    except (TypeError, ValueError):
        return JsonResponse({"success": False, "error": "IDs inválidos."}, status=400)

    guias = _get_dashboard_guias_queryset(tipo).filter(id__in=guia_ids).distinct()
    guias = _ordenar_guias_pela_ordem_dos_ids(guias, guia_ids)

    if not guias.exists():
        return JsonResponse({"success": False, "error": "Nenhuma guia válida foi encontrada."}, status=400)

    html = render(
        request,
        "gestao/comando/secr_cmd/includes/modal_ignorar_alertas_guias.html",
        {
            "guias": guias,
            "tipo": tipo,
            "titulo": "Editar - GM Internas" if tipo == "internas" else "Editar - GM Externas",
        }
    ).content.decode("utf-8")

    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url="/acesso_negado/")
@transaction.atomic
def ajax_comando_secr_cmd_guias_alertas_gravar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=405)

    tipo = request.POST.get("tipo")
    valor = request.POST.get("ignorar_alertas")
    guia_ids = request.POST.getlist("guia_ids") or request.POST.getlist("guia_ids[]")

    if tipo not in ["internas", "externas"]:
        return JsonResponse({"success": False, "error": "Tipo de guia inválido."}, status=400)

    if valor not in ["true", "false"]:
        return JsonResponse({"success": False, "error": "Valor inválido."}, status=400)

    if not guia_ids:
        return JsonResponse({"success": False, "error": "Não foi selecionada nenhuma guia."}, status=400)

    try:
        guia_ids = [int(x) for x in guia_ids]
    except (TypeError, ValueError):
        return JsonResponse({"success": False, "error": "IDs inválidos."}, status=400)

    novo_valor = valor == "true"

    guias_validas_ids = list(
        _get_dashboard_guias_queryset(tipo)
        .filter(id__in=guia_ids)
        .values_list("id", flat=True)
        .distinct()
    )

    if not guias_validas_ids:
        return JsonResponse({"success": False, "error": "Nenhuma guia válida foi encontrada."}, status=400)

    if tipo == "internas":
        total = GuiasMarcha.objects.filter(id__in=guias_validas_ids).update(
            ignorar_alertas=novo_valor
        )
    else:
        total = GuiasMarchaExternas.objects.filter(id__in=guias_validas_ids).update(
            ignorar_alertas=novo_valor
        )

    return JsonResponse({
        "success": True,
        "message": f"Alertas atualizados com sucesso em {total} guia(s)."
    })


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_gestao(request):
    return render(request, 'gestao/comando/secr_cmd/gestao/index.html')


# Serviço Interno
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno(request):
    hoje = timezone.now().date()

    # Obter escalas ativas
    escalas_ativas = EscalasServicoUnidade.objects.filter(estado=True)

    # Contagem de pessoas em cada escala ativa
    contagem_por_escala = {
        escala.id: User.objects.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3=escala)
        ).count()
        for escala in escalas_ativas
    }

    # Filtros selecionados no formulário
    escala_ids_selecionadas = request.GET.getlist('escalas')
    sem_escala_selecionado = request.GET.get('sem_escala') == '1'
    com_dispensa_selecionado = request.GET.get('com_dispensa') == '1'

    # Pessoas vinculadas com os filtros gerais
    pessoas_vinculadas = User.objects.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
        Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"])
    )

    nr_pessoas_vinculadas = pessoas_vinculadas.count()

    # Filtro de pessoas sem escala atribuída
    pessoas_sem_escala = pessoas_vinculadas.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
        Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(pessoa_vinculada_servico_interno_unidade__escala_1__isnull=True) &
        Q(pessoa_vinculada_servico_interno_unidade__escala_2__isnull=True) &
        Q(pessoa_vinculada_servico_interno_unidade__escala_3__isnull=True)
    )
    contagem_sem_escala = pessoas_sem_escala.count()

    # Filtro de pessoas com dispensa
    pessoas_com_dispensa = PessoaVinculadaDispensaServico.objects.filter(
        data_hora_inicio__date__lte=hoje,
        data_hora_fim__date__gte=hoje
    ).values_list('user_id', flat=True)
    contagem_com_dispensa = pessoas_com_dispensa.count()

    # Aplicar filtros de escala
    if escala_ids_selecionadas:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1__id__in=escala_ids_selecionadas) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2__id__in=escala_ids_selecionadas) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3__id__in=escala_ids_selecionadas)
        )

    # Aplicar o filtro "Sem Escala" se selecionado
    if sem_escala_selecionado:
        pessoas_vinculadas = pessoas_sem_escala

    # Aplicar o filtro "Com Dispensa" se selecionado
    if com_dispensa_selecionado:
        pessoas_vinculadas = pessoas_vinculadas.filter(id__in=pessoas_com_dispensa)

    # Consultar dispensas para cada pessoa vinculada no dia atual
    pessoas_com_dispensas = {
        pessoa.id: PessoaVinculadaDispensaServico.objects.filter(
            user=pessoa,
            data_hora_inicio__date__lte=hoje,
            data_hora_fim__date__gte=hoje
        ).first()
        for pessoa in pessoas_vinculadas
    }

    # Consultar dispensas para cada pessoa vinculada no dia atual
    pessoas_com_dispensas = {
        pessoa.id: PessoaVinculadaDispensaServico.objects.filter(
            user=pessoa,
            data_hora_inicio__date__lte=hoje,
            data_hora_fim__date__gte=hoje
        ).first()
        for pessoa in pessoas_vinculadas
    }

    # Contagem de dispensas por escala
    dispensas_por_escala = {
        escala.id: User.objects.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3=escala),
            id__in=pessoas_com_dispensa
        ).count()
        for escala in escalas_ativas
    }

    # Calcular pessoas disponíveis por escala
    disponiveis_por_escala = {
        escala.id: contagem_por_escala[escala.id] - dispensas_por_escala.get(escala.id, 0)
        for escala in escalas_ativas
    }

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'hoje': hoje,
        'escalas_ativas': escalas_ativas,
        'pessoas_com_dispensas': pessoas_com_dispensas,
        'escala_ids_selecionadas': escala_ids_selecionadas,
        'sem_escala_selecionado': sem_escala_selecionado,
        'com_dispensa_selecionado': com_dispensa_selecionado,
        'contagem_por_escala': contagem_por_escala,
        'dispensas_por_escala': dispensas_por_escala,
        'disponiveis_por_escala': disponiveis_por_escala,
        'contagem_sem_escala': contagem_sem_escala,
        'contagem_com_dispensa': contagem_com_dispensa,
        'nr_pessoas_vinculadas': nr_pessoas_vinculadas,
    }
    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/index.html', context)


# Comando - Secretaria de Comando - Gestão - Serviço Interno - Escalas
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_escalas(request):
    escalas = EscalasServicoUnidade.objects.all()

    context = {
        'escalas': escalas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/escalas/index.html', context)


# Comando - Secretaria de Comando - Gestão - Serviço Interno - Escalas - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_escalas_editar(request, pk=None):
    escalas = get_object_or_404(EscalasServicoUnidade, id=pk)
    form = EscalasServicoUnidadeForm(request.POST or None, request.FILES or None, instance=escalas)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Escala editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_interno_escalas"))
    context = {
        "escalas": escalas,
        "form": form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/escalas/editar.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado(request):
    hoje = timezone.now().date()

    # Obter escalas ativas
    escalas_ativas = EscalasServicoUnidade.objects.filter(estado=True)

    # Contagem de pessoas em cada escala ativa
    contagem_por_escala = {
        escala.id: User.objects.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3=escala)
        ).count()
        for escala in escalas_ativas
    }

    # Filtros selecionados no formulário
    escala_ids_selecionadas = request.GET.getlist('escalas')
    sem_escala_selecionado = request.GET.get('sem_escala') == '1'
    com_dispensa_selecionado = request.GET.get('com_dispensa') == '1'

    # Pessoas vinculadas com os filtros gerais
    pessoas_vinculadas = User.objects.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
        Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"])
    )

    nr_pessoas_vinculadas = pessoas_vinculadas.count()

    # Filtro de pessoas sem escala atribuída
    pessoas_sem_escala = pessoas_vinculadas.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
        Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(pessoa_vinculada_servico_interno_unidade__escala_1__isnull=True) &
        Q(pessoa_vinculada_servico_interno_unidade__escala_2__isnull=True) &
        Q(pessoa_vinculada_servico_interno_unidade__escala_3__isnull=True)
    )
    contagem_sem_escala = pessoas_sem_escala.count()

    # Filtro de pessoas com dispensa
    pessoas_com_dispensa = PessoaVinculadaDispensaServico.objects.filter(
        data_hora_inicio__date__lte=hoje,
        data_hora_fim__date__gte=hoje
    ).values_list('user_id', flat=True)
    contagem_com_dispensa = pessoas_com_dispensa.count()

    # Aplicar filtros de escala
    if escala_ids_selecionadas:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1__id__in=escala_ids_selecionadas) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2__id__in=escala_ids_selecionadas) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3__id__in=escala_ids_selecionadas)
        )

    # Aplicar o filtro "Sem Escala" se selecionado
    if sem_escala_selecionado:
        pessoas_vinculadas = pessoas_sem_escala

    # Aplicar o filtro "Com Dispensa" se selecionado
    if com_dispensa_selecionado:
        pessoas_vinculadas = pessoas_vinculadas.filter(id__in=pessoas_com_dispensa)

    # Consultar dispensas para cada pessoa vinculada no dia atual
    pessoas_com_dispensas = {
        pessoa.id: PessoaVinculadaDispensaServico.objects.filter(
            user=pessoa,
            data_hora_inicio__date__lte=hoje,
            data_hora_fim__date__gte=hoje
        ).first()
        for pessoa in pessoas_vinculadas
    }

    # Consultar dispensas para cada pessoa vinculada no dia atual
    pessoas_com_dispensas = {
        pessoa.id: PessoaVinculadaDispensaServico.objects.filter(
            user=pessoa,
            data_hora_inicio__date__lte=hoje,
            data_hora_fim__date__gte=hoje
        ).first()
        for pessoa in pessoas_vinculadas
    }

    # Contagem de dispensas por escala
    dispensas_por_escala = {
        escala.id: User.objects.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3=escala),
            id__in=pessoas_com_dispensa
        ).count()
        for escala in escalas_ativas
    }

    # Calcular pessoas disponíveis por escala
    disponiveis_por_escala = {
        escala.id: contagem_por_escala[escala.id] - dispensas_por_escala.get(escala.id, 0)
        for escala in escalas_ativas
    }

    context = {
        'pessoas_vinculadas': pessoas_vinculadas,
        'hoje': hoje,
        'escalas_ativas': escalas_ativas,
        'pessoas_com_dispensas': pessoas_com_dispensas,
        'escala_ids_selecionadas': escala_ids_selecionadas,
        'sem_escala_selecionado': sem_escala_selecionado,
        'com_dispensa_selecionado': com_dispensa_selecionado,
        'contagem_por_escala': contagem_por_escala,
        'dispensas_por_escala': dispensas_por_escala,
        'disponiveis_por_escala': disponiveis_por_escala,
        'contagem_sem_escala': contagem_sem_escala,
        'contagem_com_dispensa': contagem_com_dispensa,
        'nr_pessoas_vinculadas': nr_pessoas_vinculadas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/pessoal_escalado/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_global(request):
    pessoal_escalado_global = 1

    hoje = timezone.now().date()

    # Obter escalas ativas
    escalas_ativas = EscalasServicoUnidade.objects.filter(estado=True)

    # Contagem de pessoas em cada escala ativa
    contagem_por_escala = {
        escala.id: User.objects.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente"]) &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3=escala)
        ).count()
        for escala in escalas_ativas
    }

    # Filtros selecionados no formulário
    escala_ids_selecionadas = request.GET.getlist('escalas')
    sem_escala_selecionado = request.GET.get('sem_escala') == '1'
    com_dispensa_selecionado = request.GET.get('com_dispensa') == '1'

    # Pessoas vinculadas com os filtros gerais
    pessoas_vinculadas = User.objects.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
        Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente"]) &
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"])
    )

    nr_pessoas_vinculadas = pessoas_vinculadas.count()

    # Filtro de pessoas sem escala atribuída
    pessoas_sem_escala = pessoas_vinculadas.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
        Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente"]) &
        Q(pessoa_vinculada_servico_interno_unidade__escala_1__isnull=True) &
        Q(pessoa_vinculada_servico_interno_unidade__escala_2__isnull=True) &
        Q(pessoa_vinculada_servico_interno_unidade__escala_3__isnull=True)
    )
    contagem_sem_escala = pessoas_sem_escala.count()

    # Filtro de pessoas com dispensa
    pessoas_com_dispensa = PessoaVinculadaDispensaServico.objects.filter(
        data_hora_inicio__date__lte=hoje,
        data_hora_fim__date__gte=hoje
    ).values_list('user_id', flat=True)
    contagem_com_dispensa = pessoas_com_dispensa.count()

    # Aplicar filtros de escala
    if escala_ids_selecionadas:
        pessoas_vinculadas = pessoas_vinculadas.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente"]) &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1__id__in=escala_ids_selecionadas) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2__id__in=escala_ids_selecionadas) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3__id__in=escala_ids_selecionadas)
        )

    # Aplicar o filtro "Sem Escala" se selecionado
    if sem_escala_selecionado:
        pessoas_vinculadas = pessoas_sem_escala

    # Aplicar o filtro "Com Dispensa" se selecionado
    if com_dispensa_selecionado:
        pessoas_vinculadas = pessoas_vinculadas.filter(id__in=pessoas_com_dispensa)

    # Consultar dispensas para cada pessoa vinculada no dia atual
    pessoas_com_dispensas = {
        pessoa.id: PessoaVinculadaDispensaServico.objects.filter(
            user=pessoa,
            data_hora_inicio__date__lte=hoje,
            data_hora_fim__date__gte=hoje
        ).first()
        for pessoa in pessoas_vinculadas
    }

    # Consultar dispensas para cada pessoa vinculada no dia atual
    pessoas_com_dispensas = {
        pessoa.id: PessoaVinculadaDispensaServico.objects.filter(
            user=pessoa,
            data_hora_inicio__date__lte=hoje,
            data_hora_fim__date__gte=hoje
        ).first()
        for pessoa in pessoas_vinculadas
    }

    # Contagem de dispensas por escala
    dispensas_por_escala = {
        escala.id: User.objects.filter(
            Q(pessoa_vinculada__conta_administrativa=False) &
            Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(pessoa_vinculada_colocacao__subunidade__abreviatura__in=["CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"]) &
            Q(pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=["TCor", "Maj", "Cap", "Ten", "Alf", "AspOf", "1Sarg", "2Sarg", "Furr", "2Furr", "CbSec", "CbAdj", "1Cb", "2Cb", "Sold"]) &
            Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente"]) &
            Q(pessoa_vinculada_servico_interno_unidade__escala_1=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_2=escala) |
            Q(pessoa_vinculada_servico_interno_unidade__escala_3=escala),
            id__in=pessoas_com_dispensa
        ).count()
        for escala in escalas_ativas
    }

    # Calcular pessoas disponíveis por escala
    disponiveis_por_escala = {
        escala.id: contagem_por_escala[escala.id] - dispensas_por_escala.get(escala.id, 0)
        for escala in escalas_ativas
    }

    context = {
        'pessoal_escalado_global': pessoal_escalado_global,
        'pessoas_vinculadas': pessoas_vinculadas,
        'hoje': hoje,
        'escalas_ativas': escalas_ativas,
        'pessoas_com_dispensas': pessoas_com_dispensas,
        'escala_ids_selecionadas': escala_ids_selecionadas,
        'sem_escala_selecionado': sem_escala_selecionado,
        'com_dispensa_selecionado': com_dispensa_selecionado,
        'contagem_por_escala': contagem_por_escala,
        'dispensas_por_escala': dispensas_por_escala,
        'disponiveis_por_escala': disponiveis_por_escala,
        'contagem_sem_escala': contagem_sem_escala,
        'contagem_com_dispensa': contagem_com_dispensa,
        'nr_pessoas_vinculadas': nr_pessoas_vinculadas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/pessoal_escalado/lista.html', context)


# Serviço Interno - Pessoal Escalado - Dispensas de Escala
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala(request, pk=None):
    user = get_object_or_404(User, id=pk)
    dispensas = PessoaVinculadaDispensaServico.objects.filter(Q(user_id=pk)).order_by('-data_hora_inicio')
    form = PessoaVinculadaDispensaServicoForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.user = user
        instance.save()
        messages.success(request, 'Dispensa adicionada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala", kwargs={'pk': pk}))

    context = {
        'dispensas': dispensas,
        'form': form,
        'user': user,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/pessoal_escalado/dispensas_escala/index.html', context)


# Serviço Interno - Pessoal Escalado - Dispensas de Escala - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala_editar(request, pk=None, pkk=None):
    editar = 1
    user = get_object_or_404(User, id=pk)
    dispensas = PessoaVinculadaDispensaServico.objects.filter(Q(user_id=pk)).order_by('-data_hora_inicio')
    dispensa = get_object_or_404(PessoaVinculadaDispensaServico, id=pkk)
    form = PessoaVinculadaDispensaServicoForm(request.POST or None, request.FILES or None, instance=dispensa)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Dispensa editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala", kwargs={'pk': pk}))

    context = {
        'dispensas': dispensas,
        'form': form,
        'user': user,
        'editar': editar,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/pessoal_escalado/dispensas_escala/index.html', context)


# Serviço Interno - Pessoal Escalado - Dispensas de Escala - Apagar
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala_apagar(request, pk=None, pkk=None):
    dispensa = get_object_or_404(PessoaVinculadaDispensaServico, id=pkk).delete()

    context = {
        'dispensa': dispensa,
    }
    return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala", kwargs={'pk': pk}))


# Serviço Interno - Pessoal Escalado - Atribuir Escalas
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_atribuir(request, pk=None):
    user = get_object_or_404(User, id=pk)
    servico_interno = get_object_or_404(PessoaVinculadaServicoInternoUnidade, user_id=pk)
    form = PessoaVinculadaServicoInternoUnidadeForm(request.POST or None, request.FILES or None,
                                                    instance=servico_interno)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Escalas editadas com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado"))

    context = {
        "user": user,
        "form": form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/interno/pessoal_escalado/atribuir_escalas.html',
                  context)


# Serviço Externo

@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comandosecr_cmd_gestao_servico_externo(request):
    return render(request, 'gestao/comando/secr_cmd/gestao/servico/externo/index.html')


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex(request):
    pessoas_escaladas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(user__pessoa_vinculada_servico_externo__escala_1__escala__estado=True) |
         Q(user__pessoa_vinculada_servico_externo__escala_2__escala__estado=True) |
         Q(user__pessoa_vinculada_servico_externo__escala_3__escala__estado=True)
         )
        &
        (Q(user__pessoa_vinculada_servico_externo__escala_1__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(user__pessoa_vinculada_servico_externo__escala_1__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(user__pessoa_vinculada_servico_externo__escala_1__codigo="PAMEEX-LIRA-PRACAS") |
         Q(user__pessoa_vinculada_servico_externo__escala_2__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(user__pessoa_vinculada_servico_externo__escala_2__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(user__pessoa_vinculada_servico_externo__escala_2__codigo="PAMEEX-LIRA-PRACAS") |
         Q(user__pessoa_vinculada_servico_externo__escala_3__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(user__pessoa_vinculada_servico_externo__escala_3__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(user__pessoa_vinculada_servico_externo__escala_3__codigo="PAMEEX-LIRA-PRACAS") |
         Q(user__pessoa_vinculada_servico_externo__escala_1__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(user__pessoa_vinculada_servico_externo__escala_1__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(user__pessoa_vinculada_servico_externo__escala_2__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(user__pessoa_vinculada_servico_externo__escala_2__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(user__pessoa_vinculada_servico_externo__escala_3__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(user__pessoa_vinculada_servico_externo__escala_3__codigo="PAMEEX-FAUNOS-CONDUTOR"))
    )

    pessoas_escaladas_pameex_lira = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_1__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_1__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_2__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_3__codigo="PAMEEX-LIRA-PRACAS"))
    )

    pessoas_escaladas_pameex_lira_cmdt_pel = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-PEL"))
    )

    pessoas_escaladas_pameex_lira_cmdt_sec = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-SEC"))
    )

    pessoas_escaladas_pameex_lira_pracas = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_2__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_3__codigo="PAMEEX-LIRA-PRACAS"))
    )

    pessoas_escaladas_pameex_faunos = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_1__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(escala_2__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_2__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(escala_3__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_3__codigo="PAMEEX-FAUNOS-CONDUTOR"))
    )

    pessoas_escaladas_pameex_faunos_ch_patrulha = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_2__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_3__codigo="PAMEEX-FAUNOS-CH-PATRULHA"))
    )

    pessoas_escaladas_pameex_faunos_condutor = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(escala_2__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(escala_3__codigo="PAMEEX-FAUNOS-CONDUTOR"))
    )

    fora_de_escala_pameex = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        Q(user__pessoa_vinculada_servico_externo__escala_1__isnull=True)
        &
        Q(user__pessoa_vinculada_servico_externo__escala_2__isnull=True)
        &
        Q(user__pessoa_vinculada_servico_externo__escala_3__isnull=True)

    )

    nr_pessoas_escaladas_pameex_lira = pessoas_escaladas_pameex_lira.count()

    nr_pessoas_escaladas_pameex = pessoas_escaladas.count()

    nr_pessoas_escaladas_pameex_lira_cmdt_pel = pessoas_escaladas_pameex_lira_cmdt_pel.count()
    nr_pessoas_escaladas_pameex_lira_cmdt_sec = pessoas_escaladas_pameex_lira_cmdt_sec.count()
    nr_pessoas_escaladas_pameex_lira_pracas = pessoas_escaladas_pameex_lira_pracas.count()

    nr_pessoas_escaladas_pameex_faunos = pessoas_escaladas_pameex_faunos.count()
    nr_pessoas_escaladas_pameex_faunos_ch_patrulha = pessoas_escaladas_pameex_faunos_ch_patrulha.count()
    nr_pessoas_escaladas_pameex_faunos_condutor = pessoas_escaladas_pameex_faunos_condutor.count()

    total_fora_de_escala_pameex = fora_de_escala_pameex.count()

    escalas = EscalasServicoExterno.objects.all()

    subescalas_funcoes = EscalaServicoExternoFuncoes.objects.all()

    context = {
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'total_fora_de_escala_pameex': total_fora_de_escala_pameex,
        'nr_pessoas_escaladas_pameex_lira': nr_pessoas_escaladas_pameex_lira,
        'nr_pessoas_escaladas_pameex_lira_cmdt_pel': nr_pessoas_escaladas_pameex_lira_cmdt_pel,
        'nr_pessoas_escaladas_pameex_lira_cmdt_sec': nr_pessoas_escaladas_pameex_lira_cmdt_sec,
        'nr_pessoas_escaladas_pameex_lira_pracas': nr_pessoas_escaladas_pameex_lira_pracas,
        'nr_pessoas_escaladas_pameex_faunos': nr_pessoas_escaladas_pameex_faunos,
        'nr_pessoas_escaladas_pameex_faunos_ch_patrulha': nr_pessoas_escaladas_pameex_faunos_ch_patrulha,
        'nr_pessoas_escaladas_pameex_faunos_condutor': nr_pessoas_escaladas_pameex_faunos_condutor,
        'escalas': escalas,
        'subescalas_funcoes': subescalas_funcoes,
        'pessoas_escaladas_pameex_faunos': pessoas_escaladas_pameex_faunos,
        'pessoas_escaladas_pameex_lira': pessoas_escaladas_pameex_lira,

    }
    return render(request, 'gestao/comando/secr_cmd/gestao/servico/externo/pameex/index.html', context)


# Serviço Externo - PAMEEx - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex_imprimir(request):
    pessoas_escaladas_pameex = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_1__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_1__codigo="PAMEEX-LIRA-CMDT-ESQ") |
         Q(escala_1__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-ESQ") |
         Q(escala_2__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-ESQ") |
         Q(escala_3__codigo="PAMEEX-LIRA-PRACAS"))
    )

    nr_pessoas_escaladas_pameex = pessoas_escaladas_pameex.count()

    escalas = EscalasServicoUnidade.objects.all()

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_escaladas_pameex)

    context = {
        'pessoas_escaladas_pameex': pessoas_escaladas_pameex,
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'escalas': escalas,

    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/imprimir/pessoal_escalado_pameex.html',
                  context)


# Serviço Externo - PAMEEx - Lira - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_imprimir(request):
    pessoas_escaladas_pameex = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_1__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_1__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_2__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_3__codigo="PAMEEX-LIRA-PRACAS"))
    )

    nr_pessoas_escaladas_pameex = pessoas_escaladas_pameex.count()

    escalas = EscalasServicoUnidade.objects.all()

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_escaladas_pameex)

    context = {
        'pessoas_escaladas_pameex': pessoas_escaladas_pameex,
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'escalas': escalas,

    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/imprimir/pessoal_escalado_pameex_lira.html',
                  context)


# Serviço Externo - PAMEEx - Lira - Cmdt Pel Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_cmdt_pel_imprimir(request):
    pessoas_escaladas_pameex = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-PEL") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-PEL"))
    )

    nr_pessoas_escaladas_pameex = pessoas_escaladas_pameex.count()

    escalas = EscalasServicoUnidade.objects.all()

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_escaladas_pameex)

    context = {
        'pessoas_escaladas_pameex': pessoas_escaladas_pameex,
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'escalas': escalas,

    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/imprimir/pessoal_escalado_pameex_lira.html',
                  context)


# Serviço Externo - PAMEEx - Lira - Cmdt Sec - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_cmdt_sec_imprimir(request):
    pessoas_escaladas_pameex = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_2__codigo="PAMEEX-LIRA-CMDT-SEC") |
         Q(escala_3__codigo="PAMEEX-LIRA-CMDT-SEC"))
    )

    nr_pessoas_escaladas_pameex = pessoas_escaladas_pameex.count()

    escalas = EscalasServicoUnidade.objects.all()

    subescalas_funcoes = EscalaServicoExternoFuncoes.objects.all()

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_escaladas_pameex)

    context = {
        'pessoas_escaladas_pameex': pessoas_escaladas_pameex,
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'escalas': escalas,
        'subescalas_funcoes': subescalas_funcoes,

    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/imprimir/pessoal_escalado_pameex_lira.html',
                  context)


# Serviço Externo - PAMEEx - Lira - Outros - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_pracas_imprimir(request):
    pessoas_escaladas_pameex = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_2__codigo="PAMEEX-LIRA-PRACAS") |
         Q(escala_3__codigo="PAMEEX-LIRA-PRACAS"))
    )

    nr_pessoas_escaladas_pameex = pessoas_escaladas_pameex.count()

    escalas = EscalasServicoExterno.objects.all()

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_escaladas_pameex)

    context = {
        'pessoas_escaladas_pameex': pessoas_escaladas_pameex,
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'escalas': escalas,

    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/imprimir/pessoal_escalado_pameex_lira.html',
                  context)


# Serviço Externo - PAMEEx - Faunos - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_imprimir(request):
    pessoas_escaladas_pameex = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_1__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(escala_2__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_2__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(escala_3__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_3__codigo="PAMEEX-FAUNOS-CONDUTOR"))
    )

    nr_pessoas_escaladas_pameex = pessoas_escaladas_pameex.count()

    escalas = EscalasServicoExterno.objects.all()

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_escaladas_pameex)

    context = {
        'pessoas_escaladas_pameex': pessoas_escaladas_pameex,
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'escalas': escalas,

    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/imprimir/pessoal_escalado_pameex_faunos.html',
                  context)


# Serviço Externo - PAMEEx - Faunos - Ch Patrulha - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_ch_patrulha_imprimir(request):
    pessoas_escaladas_pameex = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_2__codigo="PAMEEX-FAUNOS-CH-PATRULHA") |
         Q(escala_3__codigo="PAMEEX-FAUNOS-CH-PATRULHA"))
    )

    nr_pessoas_escaladas_pameex = pessoas_escaladas_pameex.count()

    escalas = EscalasServicoExterno.objects.all()

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_escaladas_pameex)

    context = {
        'pessoas_escaladas_pameex': pessoas_escaladas_pameex,
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'escalas': escalas,

    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/imprimir/pessoal_escalado_pameex_faunos.html',
                  context)


# Serviço Externo - PAMEEx - Faunos - Condutor - Imprimir
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_condutor_imprimir(request):
    pessoas_escaladas_pameex = PessoaVinculadaServicoExterno.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
        &
        (Q(escala_1__escala__estado=True) |
         Q(escala_2__escala__estado=True) |
         Q(escala_3__escala__estado=True))
        &
        (Q(escala_1__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(escala_2__codigo="PAMEEX-FAUNOS-CONDUTOR") |
         Q(escala_3__codigo="PAMEEX-FAUNOS-CONDUTOR"))
    )

    nr_pessoas_escaladas_pameex = pessoas_escaladas_pameex.count()

    escalas = EscalasServicoExterno.objects.all()

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_escaladas_pameex)

    context = {
        'pessoas_escaladas_pameex': pessoas_escaladas_pameex,
        'nr_pessoas_escaladas_pameex': nr_pessoas_escaladas_pameex,
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
        'escalas': escalas,

    }
    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/imprimir/pessoal_escalado_pameex_faunos.html',
                  context)


# Comando - Secretaria de Comando - Gestão - Serviço Externo - Escalas
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_escalas(request):
    escalas = EscalasServicoExterno.objects.all()

    context = {
        'escalas': escalas,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/externo/pameex/escalas/index.html', context)


# Comando - Secretaria de Comando - Gestão - Serviço Externo - Escalas - Editar
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_escalas_editar(request, pk=None):
    escalas = get_object_or_404(EscalasServicoExterno, id=pk)
    form = EscalasServicoExternoForm(request.POST or None, request.FILES or None, instance=escalas)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Escala editada com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_externo_escalas"))
    context = {
        "escalas": escalas,
        "form": form,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/externo/pameex/escalas/editar.html', context)


# Serviço Externo - PAMEEx - Pessoal Escalado
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pessoal_escalado(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoaVinculadaSituacaoDiariaIndividualFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request, 'gestao/comando/secr_cmd/gestao/servico/externo/pameex/pessoal_escalado/lista.html', context)


# Serviço Externo - PAMEEx - Pessoal Escalado - Atribuir Escalas
@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_escalas_servico_externo_pessoal_escalado_atribuir(request, pk=None):
    user = get_object_or_404(User, id=pk)
    servico_externo = get_object_or_404(PessoaVinculadaServicoExterno, user_id=pk)
    form = PessoaVinculadaServicoExternoForm(request.POST or None, request.FILES or None,
                                             instance=servico_externo)

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Escalas editadas com sucesso!')
        return HttpResponseRedirect(reverse("comando_secrcmd_gestao_escalas_servico_externo_pessoal_escalado"))

    context = {
        "user": user,
        "form": form,
    }

    return render(request,
                  'gestao/comando/secr_cmd/gestao/servico/externo/pameex/pessoal_escalado/atribuir_escalas.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secrcmd_gestao_efetivos_condutores(request):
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
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
def comando_secr_cmd_consultas_ultimo_contrato(request):
    from .views_em_secpes_gestao_contratual import _get_ultimo_contrato_context

    return render(
        request,
        'gestao/comando/secr_cmd/consultas/ultimo_contrato.html',
        _get_ultimo_contrato_context(),
    )


ANULACOES_ATIVAS = Q(
    reativada_em__isnull=True, licenca__anulado=True, licenca__situacao_diaria__codigo_situacao='L001',
)


def _pesquisar_licencas_anuladas(queryset, pesquisa):
    for termo in pesquisa.split():
        filtro = (
            Q(licenca__user__username__icontains=termo)
            | Q(licenca__user__pessoa_vinculada__nome__icontains=termo)
            | Q(licenca__user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna__icontains=termo)
            | Q(licenca__artigo__tipo__icontains=termo)
            | Q(licenca__artigo__artigo__icontains=termo)
            | Q(motivo__icontains=termo)
            | Q(anulada_por__pessoa_vinculada__nome__icontains=termo)
            | Q(anulada_por__username__icontains=termo)
        )
        if termo.isascii() and termo.isdecimal() and len(termo) <= 19:
            filtro |= Q(licenca_id=int(termo))
        queryset = queryset.filter(filtro)
    return queryset


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
@vary_on_headers('X-Requested-With')
def comando_secr_cmd_consultas_licencas_anuladas(request):
    dados_identificacao = (
        'pessoa_vinculada',
        'pessoa_vinculada_identificacao__posto_categoria_civil',
        'pessoa_vinculada_identificacao__forma_prestacao_servico',
        'pessoa_vinculada_identificacao__situacao_geral',
        'pessoa_vinculada_carreira_qualificacao__arma_servico',
    )
    registos = AnulacaoLicencaSecretaria.abrangidas().select_related(
        'licenca__artigo',
        'licenca__user__pessoa_vinculada_colocacao__subunidade',
        *(
            f'{utilizador}__{dado}'
            for utilizador in ('licenca__user', 'anulada_por', 'tratada_por', 'reativacao_vista_por')
            for dado in dados_identificacao
        ),
    )
    context = {}
    parametros_consulta = request.GET.copy()
    for chave in set(parametros_consulta).difference((
        'q_anuladas', 'q_reativadas', 'p_anuladas', 'p_reativadas', 'estado_anuladas',
    )):
        parametros_consulta.pop(chave)
    estado = parametros_consulta.get('estado_anuladas', 'nao_tratadas')
    if estado not in ('nao_tratadas', 'tratadas', 'todas'):
        estado = 'nao_tratadas'
        parametros_consulta.pop('estado_anuladas', None)
    tabelas = {
        'anuladas': registos.filter(ANULACOES_ATIVAS).order_by(
            F('anulada_em').desc(nulls_last=True), '-pk',
        ),
        'reativadas': registos.filter(reativada_em__isnull=False, tratada_em__isnull=False).order_by(
            '-reativada_em', '-pk',
        ),
    }
    for nome, queryset in tabelas.items():
        campo_pesquisa = f'q_{nome}'
        campo_pagina = f'p_{nome}'
        pesquisa = request.GET.get(campo_pesquisa, '').strip()[:255]
        queryset = _pesquisar_licencas_anuladas(queryset, pesquisa)
        pendentes = 0
        registadas = 0
        if nome == 'anuladas':
            if estado == 'todas':
                registadas = queryset.filter(tratada_em__isnull=False).count()
            else:
                queryset = queryset.filter(tratada_em__isnull=estado == 'nao_tratadas')
        pagina = Paginator(queryset, 50).get_page(request.GET.get(campo_pagina))
        if nome == 'reativadas':
            context['mostrar_reativadas'] = bool(
                pagina.paginator.count or (pesquisa and tabelas[nome].exists())
            )
        if nome == 'anuladas' and estado == 'nao_tratadas':
            pendentes = pagina.paginator.count
        elif nome == 'anuladas' and estado == 'tratadas':
            registadas = pagina.paginator.count
        elif nome == 'anuladas':
            pendentes = pagina.paginator.count - registadas
        parametros = parametros_consulta.copy()
        parametros.pop(campo_pagina, None)
        parametros.pop(campo_pesquisa, None)
        if nome == 'anuladas':
            parametros.pop('estado_anuladas', None)
        limpar_url = '?' + parametros.urlencode() + '#' + nome
        if nome == 'anuladas' and estado != 'nao_tratadas':
            parametros['estado_anuladas'] = estado
        if pesquisa:
            parametros[campo_pesquisa] = pesquisa
        ligacoes = {}
        for direcao, existe, obter_numero in (
            ('anterior', pagina.has_previous(), pagina.previous_page_number),
            ('seguinte', pagina.has_next(), pagina.next_page_number),
        ):
            if existe:
                parametros[campo_pagina] = obter_numero()
                ligacoes[direcao] = '?' + parametros.urlencode() + '#' + nome
        context[nome] = {
            'pagina': pagina,
            'pesquisa': pesquisa,
            'campo_pesquisa': campo_pesquisa,
            'preservar': [(chave, valor) for chave, valor in parametros_consulta.items()
                         if chave not in (campo_pesquisa, campo_pagina)
                         and (nome != 'anuladas' or chave != 'estado_anuladas')],
            'limpar_url': limpar_url,
            'querystring': parametros_consulta.urlencode(),
            'estado': estado,
            'pendentes': pendentes,
            'registadas': registadas,
            **ligacoes,
        }
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render(request, 'gestao/comando/secr_cmd/consultas/_tabelas_licencas_anuladas.html', context)
    return render(request, 'gestao/comando/secr_cmd/consultas/licencas_anuladas.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
@require_POST
def comando_secr_cmd_licenca_anulada_visto(request, pk):
    acao = request.POST.get('acao')
    if acao not in ('anulacao', 'reativacao', 'reativar_alerta'):
        return HttpResponseBadRequest('Ação inválida.')
    registos = AnulacaoLicencaSecretaria.abrangidas()
    registo = get_object_or_404(registos.only('licenca'), pk=pk)
    reativacao = acao == 'reativacao'
    with transaction.atomic():
        get_object_or_404(PessoaVinculadaSituacaoDiariaIndividual.objects.select_for_update(), pk=registo.licenca_id)
        acompanhamento = registos.filter(pk=pk)
        if reativacao:
            acompanhamento.filter(
                tratada_em__isnull=False, reativada_em__isnull=False, reativacao_vista_em__isnull=True,
            ).update(reativacao_vista_em=timezone.now(), reativacao_vista_por=request.user)
        elif acao == 'reativar_alerta':
            acompanhamento.filter(ANULACOES_ATIVAS, tratada_em__isnull=False).update(
                tratada_em=None, tratada_por=None, alerta_reativado=True,
            )
        else:
            acompanhamento.filter(ANULACOES_ATIVAS, tratada_em__isnull=True).update(
                tratada_em=timezone.now(), tratada_por=request.user,
            )
    ancora = '#reativadas' if reativacao else '#anuladas'
    resposta = redirect('comando_secr_cmd_consultas_licencas_anuladas')
    querystring = request.GET.urlencode()
    resposta['Location'] += ('?' + querystring if querystring else '') + ancora
    return resposta


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
@require_POST
def comando_secr_cmd_licenca_anulada_reativar(request, pk):
    reativadas = AnulacaoLicencaSecretaria.abrangidas().filter(
        reativada_em__isnull=False, tratada_em__isnull=False,
    )
    registo = get_object_or_404(reativadas.only('licenca'), pk=pk)
    with transaction.atomic():
        licenca = get_object_or_404(
            PessoaVinculadaSituacaoDiariaIndividual.objects.select_for_update(), pk=registo.licenca_id,
        )
        if licenca.anulado:
            messages.warning(request, 'A licença voltou a ser anulada entretanto.')
        elif reativadas.filter(pk=pk).exists():
            if licenca.anulado_motivo:
                licenca.anulado_motivo = None
                licenca.save(update_fields=['anulado_motivo'])
            licenca.anulacoes_secretaria.all().delete()
            messages.success(request, 'Licença reativada e registos de anulação removidos da consulta.')

    resposta = redirect('comando_secr_cmd_consultas_licencas_anuladas')
    querystring = request.GET.urlencode()
    resposta['Location'] += ('?' + querystring if querystring else '') + '#reativadas'
    return resposta


@login_required(login_url="/login/")
@user_passes_test(admin_comando_secr_cmd, login_url='/acesso_negado/')
@require_POST
def comando_secr_cmd_licencas_anuladas_tratar_todas(request):
    parametros = request.GET.copy()
    pesquisa = parametros.get('q_anuladas', '').strip()[:255]
    reativar_alertas = request.POST.get('acao') == 'reativar_alertas'
    elegiveis = AnulacaoLicencaSecretaria.abrangidas().filter(ANULACOES_ATIVAS, tratada_em__isnull=not reativar_alertas)
    registos = _pesquisar_licencas_anuladas(elegiveis, pesquisa)
    with transaction.atomic():
        candidatos = list(registos.values_list('pk', 'licenca_id'))
        if candidatos:
            # A anulação e o visto individual bloqueiam primeiro a mesma licença.
            licencas = PessoaVinculadaSituacaoDiariaIndividual.objects.select_for_update().filter(
                pk__in=[licenca_id for _, licenca_id in candidatos],
            ).order_by('pk')
            list(licencas.values_list('pk', flat=True))
        alteracoes = (
            {'tratada_em': None, 'tratada_por': None, 'alerta_reativado': True}
            if reativar_alertas else {'tratada_em': timezone.now(), 'tratada_por': request.user}
        )
        total = elegiveis.filter(pk__in=[pk for pk, _ in candidatos]).update(**alteracoes)
    if reativar_alertas:
        if total:
            messages.success(request, '1 alerta reativado.' if total == 1 else f'{total} alertas reativados.')
        else:
            messages.info(request, 'Não há alertas para reativar nesta pesquisa.')
    elif total == 1:
        messages.success(request, '1 anulação registada.')
    elif total:
        messages.success(request, f'{total} anulações registadas.')
    else:
        messages.info(request, 'Já não há anulações por registar nesta pesquisa.')
    parametros.pop('p_anuladas', None)
    resposta = redirect('comando_secr_cmd_consultas_licencas_anuladas')
    querystring = parametros.urlencode()
    resposta['Location'] += ('?' + querystring if querystring else '') + '#anuladas'
    return resposta
