from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Count
from django.shortcuts import redirect
from django.views.decorators.http import require_POST
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta
from modulos.permissoes import admin_em_secpes_pessoal
from modulos.gestao.forms import *


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo(request):
    return render(request, 'gestao/em/secpes/pessoal/controlo/index.html')


SUBUNIDADES_MEDALHAS_SECPES = [
    "CCS",
    "CompGE",
    "BTm/CCS",
    "BTm/CTm",
    "BTm/CTmAp",
]


def _base_pessoas_medalhas_queryset(scope="atual"):
    """
    Query única para Medalhas/Condecorações.

    scope='atual':
        Mostra só o efetivo atual da unidade.
    scope='global':
        Mostra todo o efetivo em BD, incluindo pessoas sem subunidade,
        mas mantém a pesquisa paginada para não ficar lento.
    """

    queryset = PessoaVinculada.objects.select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_carreira_qualificacao",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        "user__pessoa_vinculada_foto",
    ).filter(
        conta_administrativa=False
    ).exclude(
        nome__isnull=True
    ).exclude(
        nome=""
    )

    if scope == "global":
        queryset = queryset.filter(
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=SUBUNIDADES_MEDALHAS_SECPES) |
            Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True)
        ).order_by(
            "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
            "apelido_em_uso",
            "nome",
        )
    else:
        queryset = queryset.filter(
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=SUBUNIDADES_MEDALHAS_SECPES) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
        ).order_by(
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
        )

    queryset = queryset.annotate(
        total_medalhas=Count(
            "user__pessoa_vinculada_condecoracoes_medalhas",
            distinct=True
        )
    )

    return queryset


def _aplicar_pesquisa_medalhas(queryset, request):
    get_nim = (request.GET.get("get_nim") or "").strip()
    get_nome = (request.GET.get("get_nome") or "").strip()

    if get_nim:
        queryset = queryset.filter(user__username__icontains=get_nim)

    if get_nome:
        queryset = queryset.filter(nome__icontains=get_nome)

    return queryset, get_nim, get_nome


def _preparar_form_medalha(form, pessoa_vinculada):
    """
    Esconde o campo user no modal e garante que a medalha fica sempre
    associada ao User correto da PessoaVinculada.
    """
    if "user" in form.fields:
        form.fields["user"].widget = HiddenInput()
        form.fields["user"].initial = pessoa_vinculada.user_id

    return form


def _total_medalhas_pessoa(pessoa_vinculada):
    return PessoaVinculadaCondecoracoesMedalhas.objects.filter(
        user=pessoa_vinculada.user
    ).count()


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas(request):
    """
    View única:
        /medalhas/?scope=atual
        /medalhas/?scope=global

    - scope=atual  -> lista única, sem paginação
    - scope=global -> mantém paginação
    """

    scope = request.GET.get("scope", "atual")

    if scope not in ["atual", "global"]:
        scope = "atual"

    pessoas_queryset = _base_pessoas_medalhas_queryset(scope=scope)
    pessoas_queryset, pesquisa_nim, pesquisa_nome = _aplicar_pesquisa_medalhas(
        pessoas_queryset,
        request
    )

    total_filtrado = pessoas_queryset.count()
    total_com_medalhas = pessoas_queryset.filter(total_medalhas__gt=0).count()

    total_medalhas = PessoaVinculadaCondecoracoesMedalhas.objects.filter(
        user_id__in=pessoas_queryset.values_list("user_id", flat=True)
    ).count()

    if total_filtrado:
        media_medalhas = round(total_medalhas / total_filtrado, 1)
    else:
        media_medalhas = 0

    query_params = request.GET.copy()
    if "page" in query_params:
        query_params.pop("page")

    usa_paginacao = scope == "global"

    if usa_paginacao:
        page = request.GET.get("page", 1)
        por_pagina = 60

        paginator = Paginator(pessoas_queryset, por_pagina)

        try:
            pessoas = paginator.page(page)
        except PageNotAnInteger:
            pessoas = paginator.page(1)
        except EmptyPage:
            pessoas = paginator.page(paginator.num_pages)
    else:
        # Lista normal = tudo numa lista só
        pessoas = pessoas_queryset

    context = {
        "pessoas": pessoas,
        "scope": scope,
        "med_global": 1 if scope == "global" else 0,
        "usa_paginacao": usa_paginacao,
        "pesquisa_nim": pesquisa_nim,
        "pesquisa_nome": pesquisa_nome,
        "total_filtrado": total_filtrado,
        "total_com_medalhas": total_com_medalhas,
        "total_sem_medalhas": total_filtrado - total_com_medalhas,
        "total_medalhas": total_medalhas,
        "media_medalhas": media_medalhas,
        "querystring_sem_page": query_params.urlencode(),
    }

    return render(
        request,
        "gestao/em/secpes/pessoal/controlo/medalhas/index.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_global(request):
    """
    Mantém compatibilidade com o URL antigo /global/.
    Redireciona para a nova view única com scope=global.
    """

    query_params = request.GET.copy()
    query_params["scope"] = "global"

    return redirect(
        f"{reverse('em_secpes_pessoal_controlo_medalhas')}?{query_params.urlencode()}"
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_detalhes_ajax(request, pk):
    """
    Carrega por AJAX as medalhas de uma pessoa.
    pk = ID da PessoaVinculada.
    """

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        ),
        id=pk
    )

    condecoracoes = PessoaVinculadaCondecoracoesMedalhas.objects.select_related(
        "medalha",
        "classe",
    ).filter(
        user=pessoa_vinculada.user
    ).order_by(
        "medalha__ordem",
        "classe__ordem",
        "data_imposicao",
        "data_rececao",
    )

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/medalhas/partials/_detalhes_medalhas.html",
        {
            "pessoa_vinculada": pessoa_vinculada,
            "condecoracoes": condecoracoes,
        },
        request=request
    )

    return JsonResponse({
        "ok": True,
        "html": html,
        "total": condecoracoes.count(),
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_form_ajax(request, pk, pkk=None):
    """
    Modal AJAX para adicionar/editar medalha.
    pk = ID da PessoaVinculada.
    pkk = ID da PessoaVinculadaCondecoracoesMedalhas, quando é edição.
    """

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        ),
        id=pk
    )

    if pkk:
        medalha_instance = get_object_or_404(
            PessoaVinculadaCondecoracoesMedalhas,
            id=pkk,
            user=pessoa_vinculada.user
        )
        titulo = "Editar Medalha / Condecoração"
    else:
        medalha_instance = None
        titulo = "Adicionar Medalha / Condecoração"

    form = PessoaVinculadaCondecoracoesMedalhasForm(
        request.POST or None,
        request.FILES or None,
        instance=medalha_instance,
        initial={"user": pessoa_vinculada.user_id}
    )

    form = _preparar_form_medalha(form, pessoa_vinculada)

    # Necessário porque o formulário é carregado por AJAX.
    # A classe js-medalha-datepicker é usada pelo JavaScript do template principal.
    for campo_data in [
        "data_rececao",
        "data_imposicao",
        "data_treino",
        "data_cerimonia",
    ]:
        if campo_data in form.fields:
            css_atual = form.fields[campo_data].widget.attrs.get("class", "")
            form.fields[campo_data].widget.attrs["class"] = f"{css_atual} js-medalha-datepicker".strip()
            form.fields[campo_data].widget.attrs["autocomplete"] = "off"

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user = pessoa_vinculada.user
            instance.save()
            form.save_m2m()

            total = _total_medalhas_pessoa(pessoa_vinculada)

            return JsonResponse({
                "ok": True,
                "message": "Medalha gravada com sucesso!",
                "pessoa_id": pessoa_vinculada.id,
                "total": total,
                "detalhes_url": reverse(
                    "em_secpes_pessoal_controlo_medalhas_detalhes_ajax",
                    kwargs={"pk": pessoa_vinculada.id}
                ),
            })

        html = render_to_string(
            "gestao/em/secpes/pessoal/controlo/medalhas/modals/_modal_form_medalha.html",
            {
                "form": form,
                "pessoa_vinculada": pessoa_vinculada,
                "titulo": titulo,
                "pkk": pkk,
            },
            request=request
        )

        return JsonResponse({
            "ok": False,
            "html": html,
        }, status=400)

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/medalhas/modals/_modal_form_medalha.html",
        {
            "form": form,
            "pessoa_vinculada": pessoa_vinculada,
            "titulo": titulo,
            "pkk": pkk,
        },
        request=request
    )

    return JsonResponse({
        "ok": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
@require_POST
def em_secpes_pessoal_controlo_medalhas_apagar_ajax(request, pk, pkk):
    pessoa_vinculada = get_object_or_404(PessoaVinculada, id=pk)

    medalha = get_object_or_404(
        PessoaVinculadaCondecoracoesMedalhas,
        id=pkk,
        user=pessoa_vinculada.user
    )

    medalha.delete()

    total = _total_medalhas_pessoa(pessoa_vinculada)

    return JsonResponse({
        "ok": True,
        "message": "Medalha apagada com sucesso!",
        "pessoa_id": pessoa_vinculada.id,
        "total": total,
        "detalhes_url": reverse(
            "em_secpes_pessoal_controlo_medalhas_detalhes_ajax",
            kwargs={"pk": pessoa_vinculada.id}
        ),
    })


# MCE - MEDALHAS COMPORTAMENTO EXEMPLAR #

SUBUNIDADES_MCE_SECPES = [
    "CCS",
    "CompGE",
    "BTm/CCS",
    "BTm/CTm",
    "BTm/CTmAp",
]


def _base_pessoas_mce_queryset():
    """
    Query base para a MCE.

    Só traz:
    - militares;
    - ativos;
    - não administrativos;
    - não em formação;
    - das subunidades usadas no controlo.
    """

    return PessoaVinculada.objects.select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_identificacao__categoria_militar",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        "user__pessoa_vinculada_carreira_qualificacao",
        "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
        "user__pessoa_vinculada_carreira_geral",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao",
        "user__pessoa_vinculada_foto",
    ).filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso__in=["Oficial", "Sargento", "Praça"]) &
        Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=SUBUNIDADES_MCE_SECPES) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (
                Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) |
                Q(user__pessoa_vinculada_identificacao__em_formacao=False)
        )
    ).exclude(
        nome__isnull=True
    ).exclude(
        nome=""
    ).order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )


def _aplicar_pesquisa_mce(queryset, request):
    get_nim = (request.GET.get("get_nim") or "").strip()
    get_nome = (request.GET.get("get_nome") or "").strip()
    get_alertas = request.GET.get("get_alertas") == "1"

    if get_nim:
        queryset = queryset.filter(user__username__icontains=get_nim)

    if get_nome:
        queryset = queryset.filter(nome__icontains=get_nome)

    return queryset, get_nim, get_nome, get_alertas


def _dias_desconto_intervalo_mce(data_inicio, data_fim):
    """
    Calcula os dias de um desconto de tempo.

    Regra:
    - a data_inicio do desconto conta;
    - a data_fim do desconto conta.

    Exemplo:
    01/01/2026 a 01/01/2026 = 1 dia.
    01/01/2026 a 02/01/2026 = 2 dias.
    """

    if not data_inicio or not data_fim:
        return 0

    if data_fim < data_inicio:
        return 0

    return (data_fim - data_inicio).days + 1


def _calcular_dias_desconto_mce(periodos):
    """
    Calcula o total global dos descontos de tempo.

    Este total serve apenas para mostrar no ecrã/modal.
    O cálculo das datas das medalhas é feito por períodos próprios:
    - Incorporação -> Cobre;
    - Cobre -> Prata;
    - Prata -> Ouro.
    """

    total_dias_descontar = 0
    periodos_info = []

    for periodo in periodos:
        if not periodo.data_inicio or not periodo.data_fim:
            continue

        dias_desconto = _dias_desconto_intervalo_mce(
            periodo.data_inicio,
            periodo.data_fim
        )

        total_dias_descontar += dias_desconto

        periodos_info.append({
            "id": periodo.id,
            "data_inicio": periodo.data_inicio,
            "data_fim": periodo.data_fim,
            "total_dias": dias_desconto,
            "observacoes": periodo.observacoes,
        })

    return total_dias_descontar, periodos_info


def _calcular_dias_desconto_periodo_mce(periodos, data_inicio_periodo, data_fim_periodo):
    """
    Calcula os descontos que afetam uma medalha dentro de um período.

    Muito importante:
    O período é tratado como intervalo semiaberto:

        [data_inicio_periodo, data_fim_periodo)

    Isto quer dizer:
    - a data inicial do período conta;
    - a data final do período NÃO conta.

    Exemplo sem descontos:
    Incorporação em 20/09/1999.
    Cobre = 20/09/1999 + 6 anos = 20/09/2005.

    Para a Cobre, o período analisado é:
    20/09/1999 até antes de 20/09/2005.

    Assim a pessoa recebe a Cobre exatamente em 20/09/2005,
    e essa data não é descontada indevidamente no próprio cálculo da Cobre.
    """

    total_dias = 0
    periodos_aplicados = []

    if not data_inicio_periodo or not data_fim_periodo:
        return total_dias, periodos_aplicados

    if data_fim_periodo <= data_inicio_periodo:
        return total_dias, periodos_aplicados

    ultimo_dia_periodo = data_fim_periodo - timedelta(days=1)

    for periodo in periodos:
        if not periodo.data_inicio or not periodo.data_fim:
            continue

        inicio_desconto = periodo.data_inicio
        fim_desconto = periodo.data_fim

        if fim_desconto < inicio_desconto:
            continue

        # Sem sobreposição com o período da medalha.
        if fim_desconto < data_inicio_periodo or inicio_desconto > ultimo_dia_periodo:
            continue

        inicio_sobreposicao = max(inicio_desconto, data_inicio_periodo)
        fim_sobreposicao = min(fim_desconto, ultimo_dia_periodo)

        dias = _dias_desconto_intervalo_mce(
            inicio_sobreposicao,
            fim_sobreposicao
        )

        if dias <= 0:
            continue

        total_dias += dias

        periodos_aplicados.append({
            "id": periodo.id,
            "data_inicio": periodo.data_inicio,
            "data_fim": periodo.data_fim,
            "inicio_contabilizado": inicio_sobreposicao,
            "fim_contabilizado": fim_sobreposicao,
            "total_dias": dias,
            "observacoes": periodo.observacoes,
        })

    return total_dias, periodos_aplicados


def _calcular_data_atribuicao_mce(data_inicio_periodo, anos_para_atribuicao, periodos_desconto):
    """
    Calcula a data prevista de atribuição de uma medalha MCE.

    Regra simples:
    1. Soma os anos exigidos à data inicial do período.
    2. Verifica se existem descontos antes dessa data.
    3. Empurra a data para a frente pelos dias descontados.
    4. Repete, porque ao empurrar a data pode passar a abranger mais algum
       desconto que antes ficava fora.

    Sem descontos:
    - 20/09/1999 + 6 anos = 20/09/2005;
    - 20/09/2005 + 9 anos = 20/09/2014;
    - 20/09/2014 + 15 anos = 20/09/2029.
    """

    if not data_inicio_periodo:
        return None, 0, []

    data_base = data_inicio_periodo + relativedelta(years=anos_para_atribuicao)
    data_calculada = data_base

    total_dias_desconto = 0
    periodos_aplicados = []

    # Limite de segurança para evitar loop infinito em dados anómalos.
    for _ in range(100):
        total_dias_desconto, periodos_aplicados = _calcular_dias_desconto_periodo_mce(
            periodos=periodos_desconto,
            data_inicio_periodo=data_inicio_periodo,
            data_fim_periodo=data_calculada
        )

        nova_data = data_base + timedelta(days=total_dias_desconto)

        if nova_data == data_calculada:
            break

        data_calculada = nova_data

    return data_calculada, total_dias_desconto, periodos_aplicados


def _preparar_pessoa_mce(pessoa, hoje=None):
    """
    Prepara campos temporários usados no template para a MCE.

    Cálculo correto:

    - Cobre:
      data_incorporação + 6 anos + descontos existentes antes da Cobre.

    - Prata:
      data_cobre_calculada + 9 anos + descontos existentes entre a Cobre
      calculada e a Prata.

    - Ouro:
      data_prata_calculada + 15 anos + descontos existentes entre a Prata
      calculada e o Ouro.

    Nota importante:
    As datas registadas no formulário MCE servem para saber se a medalha já
    está registada e para guardar o histórico. Não são usadas como base para
    recalcular a próxima medalha, porque a previsão deve seguir a regra objetiva
    da data de incorporação e dos descontos de tempo.
    """

    if hoje is None:
        hoje = date.today()

    carreira = getattr(pessoa.user, "pessoa_vinculada_carreira_geral", None)
    data_incorporacao = getattr(carreira, "data_incorporacao", None)

    identificacao = getattr(pessoa.user, "pessoa_vinculada_identificacao", None)
    forma_prestacao = getattr(identificacao, "forma_prestacao_servico", None)
    forma_abreviatura = getattr(forma_prestacao, "abreviatura", "")

    pessoa.forma_prestacao_abreviatura_mce = forma_abreviatura

    # Regra que já existia:
    # - Cobre aparece para todos;
    # - Prata só QP ou RCE;
    # - Ouro só QP.
    pessoa.mostra_cobre_mce = True
    pessoa.mostra_prata_mce = forma_abreviatura in ["QP", "RCE"]
    pessoa.mostra_ouro_mce = forma_abreviatura == "QP"

    condecoracoes = getattr(pessoa.user, "condecoracoes_mce_cache", [])
    descontos = getattr(pessoa.user, "descontos_mce_cache", [])

    pessoa.condecoracao = condecoracoes[0] if condecoracoes else None
    pessoa.tem_condecoracao = pessoa.condecoracao is not None

    total_dias_descontar, periodos_info = _calcular_dias_desconto_mce(descontos)
    pessoa.total_dias_descontar_mce = total_dias_descontar
    pessoa.periodos_descontar_info = periodos_info

    pessoa.cobre_registada = bool(pessoa.condecoracao and pessoa.condecoracao.cobre)
    pessoa.prata_registada = bool(
        pessoa.condecoracao and pessoa.condecoracao.prata
    ) if pessoa.mostra_prata_mce else False
    pessoa.ouro_registada = bool(
        pessoa.condecoracao and pessoa.condecoracao.ouro
    ) if pessoa.mostra_ouro_mce else False

    if not data_incorporacao:
        pessoa.data_cobre = None
        pessoa.data_prata = None
        pessoa.data_ouro = None

        pessoa.dias_desconto_cobre_mce = 0
        pessoa.dias_desconto_prata_mce = 0
        pessoa.dias_desconto_ouro_mce = 0

        pessoa.periodos_desconto_cobre_mce = []
        pessoa.periodos_desconto_prata_mce = []
        pessoa.periodos_desconto_ouro_mce = []

        pessoa.cobre_vencida = False
        pessoa.prata_vencida = False
        pessoa.ouro_vencida = False

        pessoa.tem_alerta = False

        return pessoa

    # ============================================================
    # COBRE
    # Base: data de incorporação + 6 anos.
    # Exemplo sem descontos:
    # 20/09/1999 -> 20/09/2005.
    # ============================================================

    data_cobre_calculada, dias_cobre, periodos_cobre = _calcular_data_atribuicao_mce(
        data_inicio_periodo=data_incorporacao,
        anos_para_atribuicao=6,
        periodos_desconto=descontos
    )

    pessoa.data_cobre = data_cobre_calculada
    pessoa.dias_desconto_cobre_mce = dias_cobre
    pessoa.periodos_desconto_cobre_mce = periodos_cobre

    # ============================================================
    # PRATA
    # Base: data calculada da Cobre + 9 anos.
    # Exemplo sem descontos:
    # 20/09/2005 -> 20/09/2014.
    # ============================================================

    if pessoa.mostra_prata_mce and pessoa.data_cobre:
        data_prata_calculada, dias_prata, periodos_prata = _calcular_data_atribuicao_mce(
            data_inicio_periodo=pessoa.data_cobre,
            anos_para_atribuicao=9,
            periodos_desconto=descontos
        )

        pessoa.data_prata = data_prata_calculada
        pessoa.dias_desconto_prata_mce = dias_prata
        pessoa.periodos_desconto_prata_mce = periodos_prata
    else:
        pessoa.data_prata = None
        pessoa.dias_desconto_prata_mce = 0
        pessoa.periodos_desconto_prata_mce = []

    # ============================================================
    # OURO
    # Base: data calculada da Prata + 15 anos.
    # Exemplo sem descontos:
    # 20/09/2014 -> 20/09/2029.
    # ============================================================

    if pessoa.mostra_ouro_mce and pessoa.data_prata:
        data_ouro_calculada, dias_ouro, periodos_ouro = _calcular_data_atribuicao_mce(
            data_inicio_periodo=pessoa.data_prata,
            anos_para_atribuicao=15,
            periodos_desconto=descontos
        )

        pessoa.data_ouro = data_ouro_calculada
        pessoa.dias_desconto_ouro_mce = dias_ouro
        pessoa.periodos_desconto_ouro_mce = periodos_ouro
    else:
        pessoa.data_ouro = None
        pessoa.dias_desconto_ouro_mce = 0
        pessoa.periodos_desconto_ouro_mce = []

    # ============================================================
    # ESTADOS / ALERTAS
    # ============================================================

    pessoa.cobre_vencida = pessoa.data_cobre <= hoje if pessoa.data_cobre else False
    pessoa.prata_vencida = (
        pessoa.data_prata <= hoje
    ) if pessoa.mostra_prata_mce and pessoa.data_prata else False
    pessoa.ouro_vencida = (
        pessoa.data_ouro <= hoje
    ) if pessoa.mostra_ouro_mce and pessoa.data_ouro else False

    pessoa.tem_alerta = (
        (pessoa.cobre_vencida and not pessoa.cobre_registada) or
        (pessoa.mostra_prata_mce and pessoa.prata_vencida and not pessoa.prata_registada) or
        (pessoa.mostra_ouro_mce and pessoa.ouro_vencida and not pessoa.ouro_registada)
    )

    return pessoa


def _get_pessoa_mce_preparada(user_id):
    """
    Devolve uma PessoaVinculada já com MCE e descontos em cache,
    pronta para renderizar uma linha/partial.
    """

    pessoa = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_identificacao__situacao_geral",
            "user__pessoa_vinculada_identificacao__categoria_militar",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_carreira_geral",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        ).prefetch_related(
            Prefetch(
                "user__pessoa_vinculada_condecoracoes_mce",
                queryset=PessoaVinculadaCondecoracoesMCE.objects.all(),
                to_attr="condecoracoes_mce_cache"
            ),
            Prefetch(
                "user__pessoa_vinculada_condecoracoes_periodos_descontar_mce",
                queryset=PessoaVinculadaCondecoracoesDescontosTempoMCE.objects.order_by("data_inicio", "data_fim"),
                to_attr="descontos_mce_cache"
            ),
        ),
        user_id=user_id
    )

    return _preparar_pessoa_mce(pessoa)


def _preparar_form_mce(form, user_id):
    if "user" in form.fields:
        form.fields["user"].widget = HiddenInput()
        form.fields["user"].initial = user_id

    return form


def _preparar_form_desconto_mce(form, user_id):
    if "user" in form.fields:
        form.fields["user"].widget = HiddenInput()
        form.fields["user"].initial = user_id

    return form


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce(request):
    """
    Página principal da MCE.
    Tudo abre em modal AJAX:
    - editar/criar MCE;
    - gerir descontos;
    - adicionar desconto;
    - editar desconto;
    - apagar desconto.
    """

    pessoas_queryset = _base_pessoas_mce_queryset()
    pessoas_queryset, pesquisa_nim, pesquisa_nome, get_alertas = _aplicar_pesquisa_mce(
        pessoas_queryset,
        request
    )

    condecoracoes_prefetch = Prefetch(
        "user__pessoa_vinculada_condecoracoes_mce",
        queryset=PessoaVinculadaCondecoracoesMCE.objects.all(),
        to_attr="condecoracoes_mce_cache"
    )

    descontos_prefetch = Prefetch(
        "user__pessoa_vinculada_condecoracoes_periodos_descontar_mce",
        queryset=PessoaVinculadaCondecoracoesDescontosTempoMCE.objects.order_by("data_inicio", "data_fim"),
        to_attr="descontos_mce_cache"
    )

    pessoas_queryset = pessoas_queryset.prefetch_related(
        condecoracoes_prefetch,
        descontos_prefetch
    )

    hoje = date.today()
    pessoas_vinculadas = []

    total_alertas = 0
    total_cobre_pendente = 0
    total_prata_pendente = 0
    total_ouro_pendente = 0

    for pessoa in pessoas_queryset:
        pessoa = _preparar_pessoa_mce(pessoa, hoje=hoje)

        if pessoa.tem_alerta:
            total_alertas += 1

        if pessoa.cobre_vencida and not pessoa.cobre_registada:
            total_cobre_pendente += 1

        if pessoa.mostra_prata_mce and pessoa.prata_vencida and not pessoa.prata_registada:
            total_prata_pendente += 1

        if pessoa.mostra_ouro_mce and pessoa.ouro_vencida and not pessoa.ouro_registada:
            total_ouro_pendente += 1

        if get_alertas and not pessoa.tem_alerta:
            continue

        pessoas_vinculadas.append(pessoa)

    feriados_anuais = FeriadosGlobal.objects.all()

    context = {
        "pessoas_vinculadas": pessoas_vinculadas,
        "hoje": hoje,
        "feriados_anuais": feriados_anuais,

        "pesquisa_nim": pesquisa_nim,
        "pesquisa_nome": pesquisa_nome,
        "get_alertas": get_alertas,

        "total_pessoas": len(pessoas_vinculadas),
        "total_alertas": total_alertas,
        "total_cobre_pendente": total_cobre_pendente,
        "total_prata_pendente": total_prata_pendente,
        "total_ouro_pendente": total_ouro_pendente,
    }

    return render(
        request,
        "gestao/em/secpes/pessoal/controlo/medalhas/controlo_mce.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_form_ajax(request, pk=None, pkk=None):
    """
    Modal AJAX para criar/editar MCE.
    pk = user.id
    pkk = id do registo PessoaVinculadaCondecoracoesMCE, quando existir.
    """

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        ),
        user_id=pk
    )

    identificacao = getattr(pessoa_vinculada.user, "pessoa_vinculada_identificacao", None)
    forma_prestacao = getattr(identificacao, "forma_prestacao_servico", None)
    forma_abreviatura = getattr(forma_prestacao, "abreviatura", "")

    mostra_prata_mce = forma_abreviatura in ["QP", "RCE"]
    mostra_ouro_mce = forma_abreviatura == "QP"

    if pkk:
        mce_instance = get_object_or_404(
            PessoaVinculadaCondecoracoesMCE,
            id=pkk,
            user_id=pk
        )
    else:
        mce_instance = PessoaVinculadaCondecoracoesMCE.objects.filter(
            user_id=pk
        ).first()

    titulo = "Editar Medalha de Comportamento Exemplar" if mce_instance else "Adicionar Medalha de Comportamento Exemplar"

    form = PessoaVinculadaCondecoracoesMCEForm(
        request.POST or None,
        request.FILES or None,
        instance=mce_instance,
        initial={"user": pk}
    )

    form = _preparar_form_mce(form, pk)

    # Acrescenta classe para o datepicker funcionar dentro do modal AJAX.
    for campo_data in ["data_cobre", "data_prata", "data_ouro"]:
        if campo_data in form.fields:
            css_atual = form.fields[campo_data].widget.attrs.get("class", "")
            form.fields[campo_data].widget.attrs["class"] = f"{css_atual} js-mce-datepicker".strip()
            form.fields[campo_data].widget.attrs["autocomplete"] = "off"

    feriados_anuais = FeriadosGlobal.objects.all()

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user_id = pk

            # Mantém a regra original:
            # quem não deve ter Prata/Ouro não grava esses campos.
            if not mostra_prata_mce:
                instance.prata = False
                instance.data_prata = None
                instance.observacoes_prata = ""

            if not mostra_ouro_mce:
                instance.ouro = False
                instance.data_ouro = None
                instance.observacoes_ouro = ""

            instance.save()
            form.save_m2m()

            pessoa_preparada = _get_pessoa_mce_preparada(pk)

            row_html = render_to_string(
                "gestao/em/secpes/pessoal/controlo/medalhas/partials/_linha_mce.html",
                {
                    "pessoa": pessoa_preparada,
                    "hoje": date.today(),
                },
                request=request
            )

            return JsonResponse({
                "ok": True,
                "message": "MCE gravada com sucesso!",
                "user_id": pk,
                "row_html": row_html,
            })

        html = render_to_string(
            "gestao/em/secpes/pessoal/controlo/medalhas/modals/_modal_form_mce.html",
            {
                "form": form,
                "pessoa_vinculada": pessoa_vinculada,
                "titulo": titulo,
                "pkk": pkk,
                "feriados_anuais": feriados_anuais,
                "mostra_prata_mce": mostra_prata_mce,
                "mostra_ouro_mce": mostra_ouro_mce,
                "forma_abreviatura": forma_abreviatura,
            },
            request=request
        )

        return JsonResponse({
            "ok": False,
            "html": html,
        }, status=400)

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/medalhas/modals/_modal_form_mce.html",
        {
            "form": form,
            "pessoa_vinculada": pessoa_vinculada,
            "titulo": titulo,
            "pkk": pkk,
            "feriados_anuais": feriados_anuais,
            "mostra_prata_mce": mostra_prata_mce,
            "mostra_ouro_mce": mostra_ouro_mce,
            "forma_abreviatura": forma_abreviatura,
        },
        request=request
    )

    return JsonResponse({
        "ok": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_descontos_modal_ajax(request, pk=None):
    """
    Modal AJAX de gestão dos descontos de tempo.
    pk = user.id
    """

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        ),
        user_id=pk
    )

    descontos_tempo = PessoaVinculadaCondecoracoesDescontosTempoMCE.objects.filter(
        user_id=pk
    ).order_by(
        "data_inicio",
        "data_fim"
    )

    total_dias_descontar, periodos_info = _calcular_dias_desconto_mce(descontos_tempo)

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/medalhas/modals/_modal_descontos_mce.html",
        {
            "pessoa_vinculada": pessoa_vinculada,
            "descontos_tempo": descontos_tempo,
            "total_dias_descontar": total_dias_descontar,
            "periodos_info": periodos_info,
        },
        request=request
    )

    return JsonResponse({
        "ok": True,
        "html": html,
        "user_id": pk,
        "total_dias_descontar": total_dias_descontar,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_desconto_form_ajax(request, pk=None, pkk=None):
    """
    Modal AJAX para adicionar/editar desconto de tempo.
    pk = user.id
    pkk = id do desconto, quando é edição.
    """

    pessoa_vinculada = get_object_or_404(
        PessoaVinculada.objects.select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "user__pessoa_vinculada_foto",
        ),
        user_id=pk
    )

    if pkk:
        desconto_instance = get_object_or_404(
            PessoaVinculadaCondecoracoesDescontosTempoMCE,
            id=pkk,
            user_id=pk
        )
        titulo = "Editar Desconto de Tempo"
    else:
        desconto_instance = None
        titulo = "Adicionar Desconto de Tempo"

    form = PessoaVinculadaCondecoracoesDescontosTempoMCEForm(
        request.POST or None,
        request.FILES or None,
        instance=desconto_instance,
        initial={"user": pk}
    )

    form = _preparar_form_desconto_mce(form, pk)

    # Datepicker dentro do modal AJAX.
    for campo_data in ["data_inicio", "data_fim"]:
        if campo_data in form.fields:
            css_atual = form.fields[campo_data].widget.attrs.get("class", "")
            form.fields[campo_data].widget.attrs["class"] = f"{css_atual} js-mce-datepicker".strip()
            form.fields[campo_data].widget.attrs["autocomplete"] = "off"

    feriados_anuais = FeriadosGlobal.objects.all()

    if request.method == "POST":
        if form.is_valid():
            instance = form.save(commit=False)
            instance.user_id = pk
            instance.save()
            form.save_m2m()

            pessoa_preparada = _get_pessoa_mce_preparada(pk)

            row_html = render_to_string(
                "gestao/em/secpes/pessoal/controlo/medalhas/partials/_linha_mce.html",
                {
                    "pessoa": pessoa_preparada,
                    "hoje": date.today(),
                },
                request=request
            )

            return JsonResponse({
                "ok": True,
                "message": "Desconto de tempo gravado com sucesso!",
                "user_id": pk,
                "row_html": row_html,
                "descontos_url": reverse(
                    "em_secpes_pessoal_controlo_medalhas_mce_descontos_modal_ajax",
                    kwargs={"pk": pk}
                ),
            })

        html = render_to_string(
            "gestao/em/secpes/pessoal/controlo/medalhas/modals/_modal_form_desconto_mce.html",
            {
                "form": form,
                "pessoa_vinculada": pessoa_vinculada,
                "titulo": titulo,
                "pkk": pkk,
                "feriados_anuais": feriados_anuais,
            },
            request=request
        )

        return JsonResponse({
            "ok": False,
            "html": html,
        }, status=400)

    html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/medalhas/modals/_modal_form_desconto_mce.html",
        {
            "form": form,
            "pessoa_vinculada": pessoa_vinculada,
            "titulo": titulo,
            "pkk": pkk,
            "feriados_anuais": feriados_anuais,
        },
        request=request
    )

    return JsonResponse({
        "ok": True,
        "html": html,
    })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
@require_POST
def em_secpes_pessoal_controlo_medalhas_mce_desconto_apagar_ajax(request, pk=None, pkk=None):
    """
    Apaga desconto de tempo por AJAX.
    pk = user.id
    pkk = id do desconto.
    """

    desconto = get_object_or_404(
        PessoaVinculadaCondecoracoesDescontosTempoMCE,
        user_id=pk,
        id=pkk
    )

    desconto.delete()

    pessoa_preparada = _get_pessoa_mce_preparada(pk)

    row_html = render_to_string(
        "gestao/em/secpes/pessoal/controlo/medalhas/partials/_linha_mce.html",
        {
            "pessoa": pessoa_preparada,
            "hoje": date.today(),
        },
        request=request
    )

    return JsonResponse({
        "ok": True,
        "message": "Desconto de tempo apagado com sucesso!",
        "user_id": pk,
        "row_html": row_html,
        "descontos_url": reverse(
            "em_secpes_pessoal_controlo_medalhas_mce_descontos_modal_ajax",
            kwargs={"pk": pk}
        ),
    })


# Estas views antigas ficam só para compatibilidade, caso algum link antigo ainda exista.
# Já não são usadas pelo template novo.

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_adicionar(request, pk=None):
    return redirect("em_secpes_pessoal_controlo_medalhas_mce")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_editar(request, pk=None, pkk=None):
    return redirect("em_secpes_pessoal_controlo_medalhas_mce")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo(request, pk=None):
    return redirect("em_secpes_pessoal_controlo_medalhas_mce")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_adicionar(request, pk=None):
    return redirect("em_secpes_pessoal_controlo_medalhas_mce")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_editar(request, pk=None, pkk=None):
    return redirect("em_secpes_pessoal_controlo_medalhas_mce")


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_apagar(request, pk=None, pkk=None):
    return redirect("em_secpes_pessoal_controlo_medalhas_mce")


def _parse_data_medalhas_pesquisa(valor):
    """
    Aceita datas em dd/mm/yyyy.
    Se vier vazia ou inválida, devolve None.
    """

    if not valor:
        return None

    try:
        return datetime.strptime(valor.strip(), "%d/%m/%Y").date()
    except ValueError:
        return None


def _sim_nao_booleano(valor):
    """
    Converte os filtros 'todos/sim/nao' para:
    - True
    - False
    - None
    """

    if valor == "sim":
        return True

    if valor == "nao":
        return False

    return None


def _data_fmt_medalhas(data):
    if not data:
        return ""

    return data.strftime("%d/%m/%Y")


def _data_curta_fmt_medalhas(data):
    if not data:
        return ""

    meses = {
        1: "JAN",
        2: "FEV",
        3: "MAR",
        4: "ABR",
        5: "MAI",
        6: "JUN",
        7: "JUL",
        8: "AGO",
        9: "SET",
        10: "OUT",
        11: "NOV",
        12: "DEZ",
    }

    return f"{data.day:02d}{meses.get(data.month, '')}{str(data.year)[-2:]}"


def _texto_identificacao_medalhas(user):
    pessoa = getattr(user, "pessoa_vinculada", None)

    if not pessoa:
        return user.username

    try:
        return pessoa.nim_posto_forma_arma_primeiro_e_ultimo_nome
    except Exception:
        return pessoa.nome or user.username


def _texto_subunidade_medalhas(user):
    colocacao = getattr(user, "pessoa_vinculada_colocacao", None)

    if colocacao and colocacao.subunidade:
        return colocacao.subunidade.abreviatura_interna or colocacao.subunidade.abreviatura

    return ""


def _texto_medalha_classe(condecoracao):
    medalha = condecoracao.medalha.nome if condecoracao.medalha else ""

    if condecoracao.classe and condecoracao.classe.nome:
        return f"{medalha} / {condecoracao.classe.nome}"

    return medalha


def _despacho_medalha(condecoracao):
    return condecoracao.despacho_nota or ""


def _observacoes_medalha(condecoracao):
    return condecoracao.observacoes or ""


def _passadeira_medalha(condecoracao):
    if condecoracao.medalha and condecoracao.medalha.passadeira:
        return f"/mediafiles/{condecoracao.medalha.passadeira}"

    return ""


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_medalhas_pesquisa_geral(request):
    """
    Pesquisa/impressão de Medalhas e Condecorações.

    Melhorias:
    - Query única otimizada com select_related.
    - Sem django-filter para esta página, para ficar mais rápido.
    - Filtros dinâmicos.
    - Escolha de colunas.
    - Exportação Word/Excel no template.
    - Visual semelhante ao geral.html.
    """

    pesquisa_geral = 1

    # ============================================================
    # Compatibilidade com os parâmetros antigos
    # ============================================================

    if request.GET.get("get_imposicao"):
        estado_imposicao_default = "sim"
    elif request.GET.get("get_nimposicao"):
        estado_imposicao_default = "nao"
    else:
        estado_imposicao_default = "todos"

    if request.GET.get("get_cerimonia"):
        estado_cerimonia_default = "sim"
    elif request.GET.get("get_ncerimonia"):
        estado_cerimonia_default = "nao"
    else:
        estado_cerimonia_default = "todos"

    estado_imposicao = request.GET.get("estado_imposicao", estado_imposicao_default)
    estado_cerimonia = request.GET.get("estado_cerimonia", estado_cerimonia_default)
    estado_notificacao = request.GET.get("estado_notificacao", "todos")
    estado_dia_unidade = request.GET.get("estado_dia_unidade", "todos")
    estado_disponibilidade = request.GET.get("estado_disponibilidade", "todos")

    get_nim = (request.GET.get("get_nim") or "").strip()
    get_nome = (request.GET.get("get_nome") or "").strip()
    get_despacho = (request.GET.get("get_despacho") or "").strip()
    get_observacoes = (request.GET.get("get_observacoes") or "").strip()

    medalhas_selecionadas = request.GET.getlist("medalha")
    classes_selecionadas = request.GET.getlist("classe")
    subunidades_selecionadas = request.GET.getlist("subunidade")

    data_rececao_inicio = _parse_data_medalhas_pesquisa(request.GET.get("data_rececao_inicio"))
    data_rececao_fim = _parse_data_medalhas_pesquisa(request.GET.get("data_rececao_fim"))

    data_imposicao_inicio = _parse_data_medalhas_pesquisa(request.GET.get("data_imposicao_inicio"))
    data_imposicao_fim = _parse_data_medalhas_pesquisa(request.GET.get("data_imposicao_fim"))

    data_cerimonia_inicio = _parse_data_medalhas_pesquisa(request.GET.get("data_cerimonia_inicio"))
    data_cerimonia_fim = _parse_data_medalhas_pesquisa(request.GET.get("data_cerimonia_fim"))

    # ============================================================
    # Query base otimizada
    # ============================================================

    base_queryset = (
        PessoaVinculadaCondecoracoesMedalhas.objects
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_carreira_qualificacao__arma_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "medalha",
            "classe",
        )
        .filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
        )
        .exclude(
            user__pessoa_vinculada__nome__isnull=True
        )
        .exclude(
            user__pessoa_vinculada__nome=""
        )
    )

    # ============================================================
    # Opções dos filtros antes de aplicar filtros específicos
    # ============================================================

    medalha_model = PessoaVinculadaCondecoracoesMedalhas._meta.get_field("medalha").remote_field.model
    classe_model = PessoaVinculadaCondecoracoesMedalhas._meta.get_field("classe").remote_field.model

    medalhas_ids_disponiveis = (
        base_queryset
        .exclude(medalha_id__isnull=True)
        .values_list("medalha_id", flat=True)
        .distinct()
    )

    classes_ids_disponiveis = (
        base_queryset
        .exclude(classe_id__isnull=True)
        .values_list("classe_id", flat=True)
        .distinct()
    )

    medalhas_opcoes = []

    for medalha in medalha_model.objects.filter(id__in=medalhas_ids_disponiveis).order_by("ordem", "nome"):
        medalhas_opcoes.append({
            "id": str(medalha.id),
            "nome": medalha.nome,
            "selected": str(medalha.id) in medalhas_selecionadas,
        })

    classes_opcoes = []

    for classe in classe_model.objects.filter(id__in=classes_ids_disponiveis).order_by("ordem", "nome"):
        classes_opcoes.append({
            "id": str(classe.id),
            "nome": classe.nome,
            "selected": str(classe.id) in classes_selecionadas,
        })

    subunidades_opcoes = []

    labels_subunidades_medalhas = {
        "CCS": "CCS",
        "CompGE": "CompGE",
        "BTm/CCS": "CCS/BTm",
        "BTm/CTm": "CTm",
        "BTm/CTmAp": "CTmAp",
    }

    for subunidade in SUBUNIDADES_MEDALHAS_SECPES:
        subunidades_opcoes.append({
            "valor": subunidade,
            "label": labels_subunidades_medalhas.get(subunidade, subunidade),
            "selected": subunidade in subunidades_selecionadas,
        })

    # ============================================================
    # Aplicar filtros
    # ============================================================

    queryset = base_queryset

    if medalhas_selecionadas:
        queryset = queryset.filter(medalha_id__in=medalhas_selecionadas)

    if classes_selecionadas:
        queryset = queryset.filter(classe_id__in=classes_selecionadas)

    if subunidades_selecionadas:
        queryset = queryset.filter(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_selecionadas
        )

    if get_nim:
        queryset = queryset.filter(user__username__icontains=get_nim)

    if get_nome:
        queryset = queryset.filter(user__pessoa_vinculada__nome__icontains=get_nome)

    if get_despacho:
        queryset = queryset.filter(despacho_nota__icontains=get_despacho)

    if get_observacoes:
        queryset = queryset.filter(observacoes__icontains=get_observacoes)

    if estado_imposicao == "sim":
        queryset = queryset.filter(data_imposicao__isnull=False)
    elif estado_imposicao == "nao":
        queryset = queryset.filter(data_imposicao__isnull=True)

    if estado_cerimonia == "sim":
        queryset = queryset.filter(data_cerimonia__isnull=False)
    elif estado_cerimonia == "nao":
        queryset = queryset.filter(data_cerimonia__isnull=True)

    notificacao_bool = _sim_nao_booleano(estado_notificacao)
    if notificacao_bool is not None:
        queryset = queryset.filter(notificacao=notificacao_bool)

    dia_unidade_bool = _sim_nao_booleano(estado_dia_unidade)
    if dia_unidade_bool is not None:
        queryset = queryset.filter(impor_dia_unidade=dia_unidade_bool)

    disponibilidade_bool = _sim_nao_booleano(estado_disponibilidade)
    if disponibilidade_bool is not None:
        queryset = queryset.filter(disponibilidade=disponibilidade_bool)

    if data_rececao_inicio:
        queryset = queryset.filter(data_rececao__gte=data_rececao_inicio)

    if data_rececao_fim:
        queryset = queryset.filter(data_rececao__lte=data_rececao_fim)

    if data_imposicao_inicio:
        queryset = queryset.filter(data_imposicao__gte=data_imposicao_inicio)

    if data_imposicao_fim:
        queryset = queryset.filter(data_imposicao__lte=data_imposicao_fim)

    if data_cerimonia_inicio:
        queryset = queryset.filter(data_cerimonia__gte=data_cerimonia_inicio)

    if data_cerimonia_fim:
        queryset = queryset.filter(data_cerimonia__lte=data_cerimonia_fim)

    queryset = queryset.order_by(
        "medalha__ordem",
        "classe__ordem",
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        "data_rececao",
        "data_imposicao",
    )

    # ============================================================
    # Colunas dinâmicas
    # ============================================================

    colunas_disponiveis = [
        {"key": "passadeira", "param": "col_passadeira", "label": "Passadeira", "ativa_default": True},
        {"key": "medalha", "param": "col_medalha", "label": "Medalha/Classe", "ativa_default": True},
        {"key": "atribuida", "param": "col_atribuida", "label": "Atribuída", "ativa_default": True},
        {"key": "subunidade", "param": "col_subunidade", "label": "Subunidade", "ativa_default": True},
        {"key": "despacho", "param": "col_despacho", "label": "Despacho/Nota", "ativa_default": True},
        {"key": "rececao", "param": "col_rececao", "label": "Receção", "ativa_default": True},
        {"key": "imposicao", "param": "col_imposicao", "label": "Imposição", "ativa_default": True},
        {"key": "notificacao", "param": "col_notificacao", "label": "Notificação", "ativa_default": True},
        {"key": "cerimonia", "param": "col_cerimonia", "label": "Cerimónia", "ativa_default": True},
        {"key": "dia_unidade", "param": "col_dia_unidade", "label": "Dia Unidade", "ativa_default": True},
        {"key": "observacoes", "param": "col_observacoes", "label": "Observações", "ativa_default": True},
    ]

    tem_colunas_get = any(coluna["param"] in request.GET for coluna in colunas_disponiveis)

    colunas_ativas = []

    for coluna in colunas_disponiveis:
        if tem_colunas_get:
            coluna["ativa"] = request.GET.get(coluna["param"]) == "1"
        else:
            coluna["ativa"] = coluna["ativa_default"]

        if coluna["ativa"]:
            colunas_ativas.append(coluna)

    # Segurança: se o utilizador desmarcar tudo, mostra as essenciais.
    if not colunas_ativas:
        for coluna in colunas_disponiveis:
            coluna["ativa"] = coluna["key"] in ["medalha", "atribuida", "rececao", "imposicao"]
            if coluna["ativa"]:
                colunas_ativas.append(coluna)

    # ============================================================
    # Construir linhas já prontas para o template
    # ============================================================

    condecoracoes = list(queryset)

    linhas = []

    for condecoracao in condecoracoes:
        cells = []

        for coluna in colunas_ativas:
            key = coluna["key"]

            if key == "passadeira":
                cells.append({
                    "tipo": "imagem",
                    "valor": _passadeira_medalha(condecoracao),
                })

            elif key == "medalha":
                cells.append({
                    "tipo": "texto",
                    "valor": _texto_medalha_classe(condecoracao),
                })

            elif key == "atribuida":
                cells.append({
                    "tipo": "texto",
                    "valor": _texto_identificacao_medalhas(condecoracao.user),
                })

            elif key == "subunidade":
                cells.append({
                    "tipo": "texto",
                    "valor": _texto_subunidade_medalhas(condecoracao.user),
                })

            elif key == "despacho":
                cells.append({
                    "tipo": "texto",
                    "valor": _despacho_medalha(condecoracao),
                })

            elif key == "rececao":
                cells.append({
                    "tipo": "data",
                    "valor": _data_curta_fmt_medalhas(condecoracao.data_rececao),
                    "valor_longo": _data_fmt_medalhas(condecoracao.data_rececao),
                })

            elif key == "imposicao":
                cells.append({
                    "tipo": "data",
                    "valor": _data_curta_fmt_medalhas(condecoracao.data_imposicao),
                    "valor_longo": _data_fmt_medalhas(condecoracao.data_imposicao),
                })

            elif key == "notificacao":
                cells.append({
                    "tipo": "check",
                    "valor": condecoracao.notificacao,
                })

            elif key == "cerimonia":
                cells.append({
                    "tipo": "data",
                    "valor": _data_curta_fmt_medalhas(condecoracao.data_cerimonia),
                    "valor_longo": _data_fmt_medalhas(condecoracao.data_cerimonia),
                })

            elif key == "dia_unidade":
                cells.append({
                    "tipo": "check",
                    "valor": condecoracao.impor_dia_unidade,
                })

            elif key == "observacoes":
                cells.append({
                    "tipo": "texto",
                    "valor": _observacoes_medalha(condecoracao),
                })

        linhas.append({
            "id": condecoracao.id,
            "cells": cells,
        })

    # ============================================================
    # Estatísticas
    # ============================================================

    total_registos = len(condecoracoes)
    total_pessoas = queryset.values("user_id").distinct().count()
    total_notificadas = queryset.filter(notificacao=True).count()
    total_dia_unidade = queryset.filter(impor_dia_unidade=True).count()
    total_sem_imposicao = queryset.filter(data_imposicao__isnull=True).count()
    total_sem_cerimonia = queryset.filter(data_cerimonia__isnull=True).count()

    filtros_resumo = []

    if medalhas_selecionadas:
        filtros_resumo.append("Medalhas selecionadas")

    if classes_selecionadas:
        filtros_resumo.append("Classes selecionadas")

    if subunidades_selecionadas:
        filtros_resumo.append("Subunidades selecionadas")

    if estado_imposicao != "todos":
        filtros_resumo.append(f"Imposição: {'Sim' if estado_imposicao == 'sim' else 'Não'}")

    if estado_cerimonia != "todos":
        filtros_resumo.append(f"Cerimónia: {'Sim' if estado_cerimonia == 'sim' else 'Não'}")

    if estado_notificacao != "todos":
        filtros_resumo.append(f"Notificação: {'Sim' if estado_notificacao == 'sim' else 'Não'}")

    if estado_dia_unidade != "todos":
        filtros_resumo.append(f"Dia Unidade: {'Sim' if estado_dia_unidade == 'sim' else 'Não'}")

    if estado_disponibilidade != "todos":
        filtros_resumo.append(f"Disponibilidade: {'Sim' if estado_disponibilidade == 'sim' else 'Não'}")

    if get_nim:
        filtros_resumo.append(f"NIM contém: {get_nim}")

    if get_nome:
        filtros_resumo.append(f"Nome contém: {get_nome}")

    if get_despacho:
        filtros_resumo.append(f"Despacho contém: {get_despacho}")

    if get_observacoes:
        filtros_resumo.append(f"Observações contém: {get_observacoes}")

    context = {
        "pesquisa_geral": pesquisa_geral,

        "titulo_unidade": "REGIMENTO DE TRANSMISSÕES",
        "subtitulo": "REGISTO DE MEDALHAS E CONDECORAÇÕES",

        "linhas": linhas,
        "colunas_disponiveis": colunas_disponiveis,
        "colunas_ativas": colunas_ativas,

        "medalhas_opcoes": medalhas_opcoes,
        "classes_opcoes": classes_opcoes,
        "subunidades_opcoes": subunidades_opcoes,

        "estado_imposicao": estado_imposicao,
        "estado_cerimonia": estado_cerimonia,
        "estado_notificacao": estado_notificacao,
        "estado_dia_unidade": estado_dia_unidade,
        "estado_disponibilidade": estado_disponibilidade,

        "get_nim": get_nim,
        "get_nome": get_nome,
        "get_despacho": get_despacho,
        "get_observacoes": get_observacoes,

        "data_rececao_inicio_get": request.GET.get("data_rececao_inicio", ""),
        "data_rececao_fim_get": request.GET.get("data_rececao_fim", ""),
        "data_imposicao_inicio_get": request.GET.get("data_imposicao_inicio", ""),
        "data_imposicao_fim_get": request.GET.get("data_imposicao_fim", ""),
        "data_cerimonia_inicio_get": request.GET.get("data_cerimonia_inicio", ""),
        "data_cerimonia_fim_get": request.GET.get("data_cerimonia_fim", ""),

        "total_registos": total_registos,
        "total_pessoas": total_pessoas,
        "total_notificadas": total_notificadas,
        "total_dia_unidade": total_dia_unidade,
        "total_sem_imposicao": total_sem_imposicao,
        "total_sem_cerimonia": total_sem_cerimonia,

        "filtros_resumo": filtros_resumo,
    }

    return render(
        request,
        "gestao/em/secpes/pessoal/controlo/medalhas/imprimir.html",
        context
    )


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_aniversarios_mensais(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data_filtro = request.GET.get('data_filtro')
    incluir_mes_atual = request.GET.get('incluir_mes_atual') == 'on'  # Captura o estado da checkbox
    aniversariantes = []
    pessoas_disponiveis = 0

    if data_filtro:
        try:
            data_filtro = datetime.strptime(data_filtro, '%d/%m/%Y')
            mes_filtro = data_filtro.month  # Mês da festa
            mes_anterior = 12 if mes_filtro == 1 else mes_filtro - 1  # Mês anterior

            # Criar filtro para incluir apenas o mês correto
            filtro_mes = Q(user__pessoa_vinculada_naturalidade__data_nascimento__month=mes_anterior)
            if incluir_mes_atual:
                filtro_mes |= Q(user__pessoa_vinculada_naturalidade__data_nascimento__month=mes_filtro)

            # Buscar apenas pessoas ativas e sem repetições
            pessoas_vinculadas = PessoaVinculada.objects.filter(
                (Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) | Q(user__pessoa_vinculada_identificacao__em_formacao=False)),
                filtro_mes,
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            ).distinct().order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

            MESES_PT = {
                1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril",
                5: "maio", 6: "junho", 7: "julho", 8: "agosto",
                9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro"
            }

            # Criar lista única de aniversariantes
            pessoas_processadas = set()
            for pessoa in pessoas_vinculadas:
                aniversario = pessoa.user.pessoa_vinculada_naturalidade.data_nascimento
                nome_mes = MESES_PT[aniversario.month]  # Nome do mês por extenso

                if pessoa.user.id not in pessoas_processadas:  # Evita duplicatas
                    pessoas_processadas.add(pessoa.user.id)  # Marca como processado

                    situacao_diaria = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
                        user=pessoa.user,
                        data_hora_inicio__lte=data_filtro,
                        data_hora_fim__gte=data_filtro,
                        anulado=False
                    ).first()

                    aniversariantes.append({
                        "identificacao": pessoa.nim_posto_nome_apelido_em_uso(),
                        "dia_aniversario": aniversario.day,
                        "mes_aniversario": nome_mes,  # Mês por extenso
                        "situacao": situacao_diaria.situacao_diaria.situacao if situacao_diaria else None,
                        "situacao_inicio": situacao_diaria.data_hora_inicio if situacao_diaria else None,
                        "situacao_fim": situacao_diaria.data_hora_fim if situacao_diaria else None,
                        "observacoes": situacao_diaria.observacoes if situacao_diaria else None
                    })

                    # Se não houver situação diária ativa, a pessoa está disponível
                    if not situacao_diaria:
                        pessoas_disponiveis += 1

        except ValueError:
            pass  # Caso a data seja inválida

    context = {
        'feriados_anuais': feriados_anuais,
        'aniversariantes': aniversariantes,
        'pessoas_disponiveis': pessoas_disponiveis,
        'data_filtro': data_filtro.strftime('%d/%m/%Y') if data_filtro else '',
        'incluir_mes_atual': 'checked' if incluir_mes_atual else '',
    }

    return render(request, 'gestao/em/secpes/pessoal/controlo/aniversarios_mensais/index.html', context)


SUBUNIDADES_JD = [
    ("get_ccs", "CCS", "CCS"),
    ("get_compge", "CompGE", "CompGE"),
    ("get_ccs_btm", "BTm/CCS", "CCS/BTm"),
    ("get_ctm", "BTm/CTm", "CTm"),
    ("get_ctmap", "BTm/CTmAp", "CTmAp"),
]


def _param_ativo(request, nome):
    valor = request.GET.get(nome)
    return valor is not None and valor != ""


def _cor_por_data(data):
    if not data:
        return "sem-data"

    hoje = timezone.now().date()
    diff = hoje - data

    if diff < timedelta(days=730):
        return "menos-2"
    if timedelta(days=730) < diff < timedelta(days=1095):
        return "entre-2-3"
    if diff > timedelta(days=1095):
        return "mais-3"

    return "menos-2"


def _data_pt(data):
    if not data:
        return ""
    return data.strftime("%d/%m/%Y")


from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.db.models import Q, Prefetch
from django.utils import timezone

from modulos.gestao.filters import *
from modulos.permissoes import admin_em_secpes_pessoal
from modulos.administracao.models import PostosCategoriasCivisFiltros, CategoriasMilitares


def _normalizar_texto_jd(valor):
    """
    Normaliza texto para comparação:
    - remove espaços antes/depois;
    - coloca em minúsculas;
    - remove acentuação.

    Isto permite comparar "Praças" com "Pracas".
    """
    import unicodedata

    if valor in [None, ""]:
        return ""

    texto = str(valor).strip().lower()
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(caracter for caracter in texto if not unicodedata.combining(caracter))
    return texto


def _obter_key_categoria_militar_jd(categoria):
    """
    Devolve a key interna do grupo com base no extenso/abreviatura
    da Categoria Militar.

    Categorias aceites:
    - Oficiais
    - Sargentos
    - Praças

    Tudo o que não pertencer a estas três categorias será tratado como Civil
    na função _obter_grupos_postos_jd_dinamicos.
    """
    texto = " ".join([
        _normalizar_texto_jd(getattr(categoria, "extenso", "")),
        _normalizar_texto_jd(getattr(categoria, "abreviatura", "")),
    ])

    if "oficial" in texto or "oficiais" in texto:
        return "oficiais"

    if "sargento" in texto or "sargentos" in texto:
        return "sargentos"

    if "praca" in texto or "pracas" in texto:
        return "pracas"

    return ""


def _obter_grupos_postos_jd_dinamicos(request):
    """
    Cria os grupos de Postos/Categorias para os filtros do mapa de Justiça e Disciplina.

    Regras:
    1. Só aparecem postos escolhidos no model PostosCategoriasCivisFiltros.
    2. A abreviatura apresentada é PostosCategoriasCivis.abreviatura.
    3. A ordenação é PostosCategoriasCivis.ordem.
    4. Oficiais/Sargentos/Praças são obtidos pelo model CategoriasMilitares.
    5. Se não for Oficial, Sargento ou Praça, entra em Civis.
    6. Não existe grupo "Outros".
    """

    grupos_postos_dict = {
        "oficiais": {
            "key": "oficiais",
            "titulo": "Oficiais",
            "classe": "text-danger",
            "postos": [],
        },
        "sargentos": {
            "key": "sargentos",
            "titulo": "Sargentos",
            "classe": "text-navy",
            "postos": [],
        },
        "pracas": {
            "key": "pracas",
            "titulo": "Praças",
            "classe": "text-warning",
            "postos": [],
        },
        "civis": {
            "key": "civis",
            "titulo": "Civis",
            "classe": "text-success",
            "postos": [],
        },
    }

    postos_filtro_config = PostosCategoriasCivisFiltros.objects.first()

    if postos_filtro_config:
        postos_visiveis_filtro = (
            postos_filtro_config.postos_categorias_civis
            .filter(abreviatura__isnull=False)
            .exclude(abreviatura="")
            .order_by("ordem", "id")
        )
    else:
        postos_visiveis_filtro = []

    # Mapa: PostosCategoriasCivis.id -> grupo militar
    mapa_posto_para_grupo_militar = {}

    categorias_militares = (
        CategoriasMilitares.objects
        .prefetch_related("postos_categorias_civis")
        .order_by("ordem", "id")
    )

    for categoria in categorias_militares:
        grupo_key = _obter_key_categoria_militar_jd(categoria)

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            continue

        for posto_categoria_civil in categoria.postos_categorias_civis.all():
            mapa_posto_para_grupo_militar[posto_categoria_civil.id] = grupo_key

    postos_selecionados = []

    for posto in postos_visiveis_filtro:
        abreviatura = (posto.abreviatura or "").strip()

        if not abreviatura:
            continue

        # Regra pedida:
        # se o posto/categoria não estiver ligado a Oficiais, Sargentos ou Praças,
        # entra automaticamente em Civis.
        grupo_key = mapa_posto_para_grupo_militar.get(posto.id, "civis")

        if grupo_key not in ["oficiais", "sargentos", "pracas"]:
            grupo_key = "civis"

        param = f"get_posto_{posto.id}"
        selecionado = _param_ativo(request, param)

        grupos_postos_dict[grupo_key]["postos"].append({
            "id": posto.id,
            "param": param,
            "abreviatura": abreviatura,
            "ordem": posto.ordem,
            "selecionado": selecionado,
        })

        if selecionado:
            postos_selecionados.append(abreviatura)

    grupos_postos = []

    for key in ["oficiais", "sargentos", "pracas", "civis"]:
        grupo = grupos_postos_dict[key]

        if not grupo["postos"]:
            continue

        grupo["algum"] = any(posto["selecionado"] for posto in grupo["postos"])
        grupo["todos"] = all(posto["selecionado"] for posto in grupo["postos"])
        grupos_postos.append(grupo)

    return grupos_postos, postos_selecionados


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url="/acesso_negado/")
def em_secpes_pessoal_controlo_justica_disciplina_condecoracoes_louvores(request):
    em_secpes_pessoal = 1
    mostrar_condecoracoes = _param_ativo(request, "get_cond")
    mostrar_louvores = _param_ativo(request, "get_louv")

    # ============================================================
    # Postos / Categorias
    # ============================================================

    grupos_postos, postos_selecionados = _obter_grupos_postos_jd_dinamicos(request)

    # ============================================================
    # Subunidades
    # ============================================================
    subunidades_selecionadas = []
    subunidades = []

    for param, valor, label in SUBUNIDADES_JD:
        selecionado = _param_ativo(request, param)

        subunidades.append({
            "param": param,
            "valor": valor,
            "label": label,
            "selecionado": selecionado,
        })

        if selecionado:
            subunidades_selecionadas.append(valor)

    tem_filtros_base = bool(postos_selecionados and subunidades_selecionadas)

    tipos_condecoracoes = list(TiposCondecoracoes.objects.all().order_by("ordem", "abreviatura"))
    entidades_louvores = list(EntidadesLouvores.objects.all().order_by("ordem", "abreviatura"))

    dados = []

    if tem_filtros_base:
        pessoas = (
            PessoaVinculada.objects
            .filter(
                conta_administrativa=False,
                user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
                user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=subunidades_selecionadas,
                user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
                user__pessoa_vinculada_identificacao__posto_categoria_civil__abreviatura__in=postos_selecionados,
            )
            .filter(
                Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) |
                Q(user__pessoa_vinculada_identificacao__em_formacao=False)
            )
            .select_related(
                "user",
                "user__pessoa_vinculada_identificacao",
                "user__pessoa_vinculada_identificacao__posto_categoria_civil",
                "user__pessoa_vinculada_colocacao",
                "user__pessoa_vinculada_colocacao__subunidade",
            )
            .prefetch_related(
                Prefetch(
                    "user__pessoa_vinculada_jd_condecoracoes",
                    queryset=PessoaVinculadaCarreiraJDCondecoracoes.objects
                    .select_related("condecoracao")
                    .prefetch_related(
                        Prefetch(
                            "louvores_cativos",
                            queryset=PessoaVinculadaCarreiraJDLouvores.objects.select_related("entidade"),
                        )
                    )
                    .order_by("-data"),
                    to_attr="jd_condecoracoes_prefetch",
                ),
                Prefetch(
                    "user__pessoa_vinculada_jd_louvores",
                    queryset=PessoaVinculadaCarreiraJDLouvores.objects
                    .select_related("entidade")
                    .filter(verificacao=True)
                    .order_by("-data"),
                    to_attr="jd_louvores_prefetch",
                ),
            )
            .order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
        )

        for pessoa in pessoas:
            user = pessoa.user
            identificacao = getattr(user, "pessoa_vinculada_identificacao", None)
            colocacao = getattr(user, "pessoa_vinculada_colocacao", None)

            condecoracoes_user = getattr(user, "jd_condecoracoes_prefetch", [])
            louvores_user = getattr(user, "jd_louvores_prefetch", [])

            condecoracoes_por_tipo = {tipo.id: [] for tipo in tipos_condecoracoes}
            louvores_por_entidade = {entidade.id: [] for entidade in entidades_louvores}

            louvores_cativos_ids = set()

            for condecoracao in condecoracoes_user:
                if not condecoracao.condecoracao:
                    continue

                louvores_cativos_info = []

                for louvor_cativo in condecoracao.louvores_cativos.all():
                    louvores_cativos_ids.add(louvor_cativo.id)

                    louvores_cativos_info.append({
                        "data": louvor_cativo.data,
                        "data_fmt": _data_pt(louvor_cativo.data),
                        "elegivel_para": louvor_cativo.elegivel_para,
                        "entidade": louvor_cativo.entidade.abreviatura if louvor_cativo.entidade else "Desconhecida",
                    })

                condecoracoes_por_tipo[condecoracao.condecoracao.id].append({
                    "data": condecoracao.data,
                    "data_fmt": _data_pt(condecoracao.data),
                    "louvores_cativos": louvores_cativos_info,
                })

            for louvor in louvores_user:
                if not louvor.entidade:
                    continue

                cativo_para = [
                    condecoracao.condecoracao.abreviatura
                    for condecoracao in condecoracoes_user
                    if condecoracao.condecoracao and louvor in list(condecoracao.louvores_cativos.all())
                ]

                louvores_por_entidade[louvor.entidade.id].append({
                    "data": louvor.data,
                    "data_fmt": _data_pt(louvor.data),
                    "elegivel_para": louvor.elegivel_para,
                    "cativo_para": cativo_para,
                })

            datas_condecoracoes = [c.data for c in condecoracoes_user if c.data]
            datas_louvores = [l.data for l in louvores_user if l.data]
            datas_louvores_unidade = [
                l.data for l in louvores_user
                if l.data and (l.louvor_fora_un is False or l.louvor_fora_un is None)
            ]

            ultima_condecoracao = max(datas_condecoracoes) if datas_condecoracoes else None
            ultimo_louvor = max(datas_louvores) if datas_louvores else None
            ultimo_louvor_unidade = max(datas_louvores_unidade) if datas_louvores_unidade else None

            louvores_mmm_nao_cativos = [
                louvor for louvor in louvores_user
                if louvor.elegivel_para == "MMM" and louvor.id not in louvores_cativos_ids
            ]

            dados.append({
                "id": user.id,
                "nome": pessoa.nome_apelido_em_uso(),
                "posto": identificacao.posto_categoria_civil if identificacao else "",
                "subunidade": colocacao.subunidade.abreviatura if colocacao and colocacao.subunidade else "",
                "data_colocacao": colocacao.data_colocacao_unidade_estabelecimento_orgao if colocacao else None,
                "data_colocacao_btm": colocacao.data_colocacao_btm if colocacao else None,

                "condecoracoes_colunas": [
                    condecoracoes_por_tipo.get(tipo.id, [])
                    for tipo in tipos_condecoracoes
                ],
                "louvores_colunas": [
                    louvores_por_entidade.get(entidade.id, [])
                    for entidade in entidades_louvores
                ],

                "ultima_condecoracao": ultima_condecoracao,
                "ultimo_louvor": ultimo_louvor,
                "ultimo_louvor_unidade": ultimo_louvor_unidade,

                "cor_ultima_condecoracao": _cor_por_data(ultima_condecoracao),
                "cor_ultimo_louvor": _cor_por_data(ultimo_louvor),
                "cor_ultimo_louvor_unidade": _cor_por_data(ultimo_louvor_unidade),

                "louvores_mmm": len(louvores_mmm_nao_cativos) >= 3,
                "louvores_mmm_nao_cativos_count": len(louvores_mmm_nao_cativos),
            })

    context = {
        "em_secpes_pessoal": em_secpes_pessoal,
        "mostrar_filtro_subunidades": True,

        "dados": dados,
        "tipos_condecoracoes": tipos_condecoracoes,
        "entidades_louvores": entidades_louvores,

        "grupos_postos": grupos_postos,
        "subunidades": subunidades,

        "mostrar_condecoracoes": mostrar_condecoracoes,
        "mostrar_louvores": mostrar_louvores,
        "tem_filtros_base": tem_filtros_base,
        "tem_resultado_visivel": tem_filtros_base and (mostrar_condecoracoes or mostrar_louvores),

        "total_pessoas": len(dados),
        "hoje": timezone.now().date(),
    }

    return render(
        request,
        "gestao/comum/controlo/justica_disciplina/condecoracoes_louvores.html",
        context
    )


from datetime import date, datetime


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_justica_disciplina_condecoracoes_louvores_lista(request):
    em_secpes_pessoal = 1

    hoje = date.today()
    data_inicio_default = date(hoje.year, 1, 1)
    data_fim_default = hoje

    data_inicio_get = request.GET.get("data_inicio")
    data_fim_get = request.GET.get("data_fim")

    try:
        data_inicio = datetime.strptime(data_inicio_get, "%Y-%m-%d").date() if data_inicio_get else data_inicio_default
    except ValueError:
        data_inicio = data_inicio_default

    try:
        data_fim = datetime.strptime(data_fim_get, "%Y-%m-%d").date() if data_fim_get else data_fim_default
    except ValueError:
        data_fim = data_fim_default

    if data_inicio > data_fim:
        data_inicio, data_fim = data_fim, data_inicio

    louvores = (
        PessoaVinculadaCarreiraJDLouvores.objects
        .filter(data__gte=data_inicio, data__lte=data_fim, entidade__isnull=False, user__pessoa_vinculada__conta_administrativa=False)
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
            "entidade",
        )
        .order_by("-data", "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")
    )

    context = {
        "em_secpes_pessoal": em_secpes_pessoal,
        "louvores": louvores,
        "data_inicio": data_inicio,
        "data_fim": data_fim,
    }

    return render(
        request,
        "gestao/comum/controlo/justica_disciplina/lista_louvores.html",
        context
    )


from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import JsonResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.utils import timezone


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_horario_civis_lista(request):
    em_secpes_pessoal = 1
    hoje = timezone.localdate()

    mostrar_todos = request.GET.get("mostrar", "atuais") == "todos"

    civis = PessoaVinculada.objects.filter(
        Q(conta_administrativa=False) &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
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
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__isnull=True)
        )
    ).select_related(
        "user",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__situacao_geral",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
        "user__pessoa_vinculada_foto",
    ).prefetch_related(
        "user__pessoa_vinculada_horario_civis",
        "user__pessoa_vinculada_horario_civis__periodos",
    ).order_by(
        "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa"
    )

    linhas = []

    for pessoa in civis:
        user = pessoa.user

        horarios = list(
            user.pessoa_vinculada_horario_civis.all().order_by("-data_inicio", "-id")
        )

        horario_atual = None

        for horario in horarios:
            if horario.data_inicio <= hoje <= horario.data_fim:
                horario_atual = horario
                break

        if mostrar_todos:
            if horarios:
                for horario in horarios:
                    linhas.append({
                        "user": user,
                        "pessoa": pessoa,
                        "horario": horario,
                        "horario_atual": horario_atual,
                        "linha_atual": horario_atual and horario.id == horario_atual.id,
                        "mostrar_botao_adicionar": horario_atual and horario.id == horario_atual.id,
                    })
            else:
                linhas.append({
                    "user": user,
                    "pessoa": pessoa,
                    "horario": None,
                    "horario_atual": None,
                    "linha_atual": False,
                    "mostrar_botao_adicionar": True,
                })
        else:
            linhas.append({
                "user": user,
                "pessoa": pessoa,
                "horario": horario_atual,
                "horario_atual": horario_atual,
                "linha_atual": bool(horario_atual),
                "mostrar_botao_adicionar": True,
            })

    context = {
        "em_secpes_pessoal": em_secpes_pessoal,
        "linhas": linhas,
        "mostrar_todos": mostrar_todos,
        "hoje": hoje,

        "url_lista": "em_secpes_pessoal_controlo_horario_civis_lista",
        "url_adicionar": "em_secpes_pessoal_controlo_horario_civis_adicionar",
        "url_editar": "em_secpes_pessoal_controlo_horario_civis_editar",
        "url_apagar": "em_secpes_pessoal_controlo_horario_civis_apagar",
    }

    return render(
        request,
        "gestao/comum/controlo/horario_civis/lista.html",
        context
    )


def _user_civil_ou_404(user_id):
    return get_object_or_404(
        User.objects.select_related(
            "pessoa_vinculada",
            "pessoa_vinculada_identificacao",
            "pessoa_vinculada_identificacao__situacao_geral",
        ),
        id=user_id,
        pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil"
    )


def _ajax_obrigatorio(request):
    if request.headers.get("x-requested-with") != "XMLHttpRequest":
        raise Http404


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_horario_civis_adicionar(request, user_id):
    _ajax_obrigatorio(request)

    user_civil = _user_civil_ou_404(user_id)

    horario = PessoaVinculadaHorarioCivis(user=user_civil)

    if request.method == "POST":
        form = PessoaVinculadaHorarioCivisForm(
            request.POST,
            instance=horario,
            user_civil=user_civil
        )

        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            request.POST,
            instance=horario,
            prefix="periodos"
        )

        if form.is_valid() and formset.is_valid():
            horario = form.save(commit=False)
            horario.user = user_civil
            horario.save()

            formset.instance = horario
            formset.save()

            return JsonResponse({"success": True})

    else:
        form = PessoaVinculadaHorarioCivisForm(
            instance=horario,
            user_civil=user_civil
        )

        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            instance=horario,
            prefix="periodos"
        )

    html = render_to_string(
        "gestao/comum/controlo/horario_civis/modal_form.html",
        {
            "form": form,
            "formset": formset,
            "user_civil": user_civil,
            "titulo_modal": "Adicionar Horário Civil",
            "url_submit": request.path,
            "horario": None,
        },
        request=request
    )

    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_horario_civis_editar(request, user_id, horario_id):
    _ajax_obrigatorio(request)

    user_civil = _user_civil_ou_404(user_id)

    horario = get_object_or_404(
        PessoaVinculadaHorarioCivis.objects.prefetch_related("periodos"),
        id=horario_id,
        user=user_civil
    )

    if request.method == "POST":
        form = PessoaVinculadaHorarioCivisForm(
            request.POST,
            instance=horario,
            user_civil=user_civil
        )
        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(
            request.POST,
            instance=horario
        )

        if form.is_valid() and formset.is_valid():
            horario = form.save(commit=False)
            horario.user = user_civil
            horario.full_clean()
            horario.save()
            formset.save()

            return JsonResponse({"success": True})

    else:
        form = PessoaVinculadaHorarioCivisForm(
            instance=horario,
            user_civil=user_civil
        )
        formset = PessoaVinculadaHorarioCivisPeriodoFormSet(instance=horario)

    html = render_to_string(
        "gestao/comum/controlo/horario_civis/modal_form.html",
        {
            "form": form,
            "formset": formset,
            "user_civil": user_civil,
            "titulo_modal": "Editar Horário Civil",
            "url_submit": request.path,
            "horario": horario,
        },
        request=request
    )

    return JsonResponse({"html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_horario_civis_apagar(request, user_id, horario_id):
    _ajax_obrigatorio(request)

    if request.method != "POST":
        return JsonResponse({"success": False}, status=405)

    user_civil = _user_civil_ou_404(user_id)

    horario = get_object_or_404(
        PessoaVinculadaHorarioCivis,
        id=horario_id,
        user=user_civil
    )

    horario.delete()

    return JsonResponse({"success": True})
