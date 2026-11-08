from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from datetime import datetime, timedelta, date
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q, Prefetch
from django.db.models import Value, CharField
from django.db.models.functions import Concat
from django.utils.timezone import now
from django.utils.timezone import localtime

from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render

from modulos.gestao.decorators import admin_em_secpes_pessoal
from modulos.gestao.models import (
    PessoaVinculada,
    PessoaVinculadaIdentificacao,
    PessoaVinculadaColocacaoGeral,
    SituacoesAtuais,
    Subunidades,
    FormandosFormacaoEmCurso,
    GestaoContratualMilitar
)

from datetime import date
from django.db.models import Q
from django.db.models import Case, When, IntegerField
from modulos.gestao.utils import get_dashboard_prefixo


def _get_dashboard_verificacoes_queryset():
    """
    Universo da tabela 'SITUAÇÕES A VERIFICAR':
      - adidos_sem_formacao
      - passagem_disponibilidade com último contrato terminado
    """
    hoje = date.today()

    adidos_sem_formacao_qs = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada_colocacao__subunidade__isnull=False) &
        (
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Adido", "Adido Permanente"]) |
                (
                        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
                        Q(user__pessoa_vinculada_identificacao__em_formacao=True)
                )
        )
    ).exclude(
        user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=hoje,
        user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=hoje
    )

    passagem_disponibilidade_expirada_qs = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura__in=["RV", "RC", "RCE"])
    ).filter(
        (
                Q(user__pessoa_vinculada_gestao_contratual__regime_inicial="RV") &
                Q(user__pessoa_vinculada_gestao_contratual__inicio_rv_fim_quinto_contrato__lt=hoje)
        ) |
        (
                Q(user__pessoa_vinculada_gestao_contratual__regime_inicial="RC") &
                Q(user__pessoa_vinculada_gestao_contratual__inicio_rc_fim_quinto_contrato__lt=hoje)
        )
    )

    qs = (adidos_sem_formacao_qs | passagem_disponibilidade_expirada_qs).distinct().order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'
    )

    return qs


def _get_queryset_por_origem(origem):
    if origem == "formandos":
        return _get_dashboard_formandos_queryset()
    elif origem == "verificacoes":
        return _get_dashboard_verificacoes_queryset()
    return PessoaVinculada.objects.none()


def _get_dashboard_formandos_queryset():
    """
    Devolve exatamente o universo de pessoas que aparece na tabela
    COLOCAÇÕES CURSOS/FORMAÇÕES do dashboard.

    Assim garantimos que só se conseguem alterar pessoas válidas
    e apenas do contexto desta tabela.
    """
    from datetime import date
    hoje = date.today()

    qs = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=hoje) &
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=hoje) &
        (
                Q(user__formando_formacao_em_curso__aumento_abate="Aumento") |
                Q(user__formando_formacao_em_curso__aumento_abate__isnull=True) |
                Q(user__formando_formacao_em_curso__aumento_abate="")
        )
    ).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'
    ).distinct()

    return qs


def _ordenar_queryset_pela_ordem_dos_ids(queryset, user_ids):
    """
    Ordena o queryset pela ordem exata dos user_ids recebidos do frontend.

    Isto garante que o modal mostra os militares pela mesma ordem
    em que aparecem selecionados na página principal.
    """
    preserva_ordem = Case(
        *[When(user_id=user_id, then=posicao) for posicao, user_id in enumerate(user_ids)],
        output_field=IntegerField()
    )
    return queryset.order_by(preserva_ordem)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def ajax_dashboard_alteracao_massa_modal(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=405)

    tipo = request.POST.get("tipo")
    origem = request.POST.get("origem", "formandos")
    user_ids = request.POST.getlist("user_ids[]") or request.POST.getlist("user_ids")

    if tipo not in ["situacao", "subunidade"]:
        return JsonResponse({"success": False, "error": "Tipo de alteração inválido."}, status=400)

    if origem not in ["formandos", "verificacoes"]:
        return JsonResponse({"success": False, "error": "Origem inválida."}, status=400)

    if not user_ids:
        return JsonResponse({"success": False, "error": "Não foi selecionado nenhum militar."}, status=400)

    try:
        user_ids = [int(x) for x in user_ids]
    except (TypeError, ValueError):
        return JsonResponse({"success": False, "error": "IDs inválidos."}, status=400)

    if origem == "formandos":
        pessoas = _get_dashboard_formandos_queryset().filter(user_id__in=user_ids)
    elif origem == "verificacoes":
        pessoas = PessoaVinculada.objects.filter(user_id__in=user_ids)
    else:
        return JsonResponse({"success": False, "error": "Origem inválida."}, status=400)

    pessoas = pessoas.select_related(
        "user",
        "user__pessoa_vinculada",
        "user__pessoa_vinculada_identificacao",
        "user__pessoa_vinculada_identificacao__situacao_atual",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_colocacao",
        "user__pessoa_vinculada_colocacao__subunidade",
    ).distinct()

    # manter no modal a mesma ordem em que aparecem/foram selecionados na página
    pessoas = _ordenar_queryset_pela_ordem_dos_ids(pessoas, user_ids)

    if not pessoas.exists():
        return JsonResponse({"success": False, "error": "Nenhum militar válido foi encontrado."}, status=400)

    if tipo == "situacao":
        opcoes = SituacoesAtuais.objects.all().order_by("ordem", "situacao_atual")
        titulo = "Alteração em massa - Situação Atual"
        campo_label = "Nova Situação Atual"
    else:
        opcoes = Subunidades.objects.filter(
            unidade_estabelecimento_orgao__extenso="Regimento de Transmissões"
        ).order_by("ordem", "abreviatura", "extenso")
        titulo = "Alteração em massa - Subunidade"
        campo_label = "Nova Subunidade"

    html = render(
        request,
        "gestao/comum/dashboard/includes/modal_alteracao_massa.html",
        {
            "pessoas": pessoas,
            "tipo": tipo,
            "origem": origem,
            "opcoes": opcoes,
            "titulo": titulo,
            "campo_label": campo_label,
        }
    ).content.decode("utf-8")

    return JsonResponse({"success": True, "html": html})


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
@transaction.atomic
def ajax_dashboard_alteracao_massa_gravar(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método inválido."}, status=405)

    tipo = request.POST.get("tipo")
    origem = request.POST.get("origem", "formandos")
    valor_id = request.POST.get("valor_id")
    user_ids = request.POST.getlist("user_ids[]") or request.POST.getlist("user_ids")

    if tipo not in ["situacao", "subunidade"]:
        return JsonResponse({"success": False, "error": "Tipo de alteração inválido."}, status=400)

    if origem not in ["formandos", "verificacoes"]:
        return JsonResponse({"success": False, "error": "Origem inválida."}, status=400)

    if not valor_id:
        return JsonResponse({"success": False, "error": "Tem de selecionar um valor."}, status=400)

    if not user_ids:
        return JsonResponse({"success": False, "error": "Não foi selecionado nenhum militar."}, status=400)

    try:
        valor_id = int(valor_id)
        user_ids = [int(x) for x in user_ids]
    except (TypeError, ValueError):
        return JsonResponse({"success": False, "error": "Dados inválidos."}, status=400)

    if origem == "formandos":
        pessoas_validas = _get_dashboard_formandos_queryset().filter(user_id__in=user_ids)
    elif origem == "verificacoes":
        pessoas_validas = PessoaVinculada.objects.filter(user_id__in=user_ids)
    else:
        return JsonResponse({"success": False, "error": "Origem inválida."}, status=400)

    users_validos_ids = list(
        pessoas_validas.distinct().values_list("user_id", flat=True)
    )

    if not users_validos_ids:
        return JsonResponse({"success": False, "error": "Nenhum militar válido foi encontrado."}, status=400)

    if tipo == "situacao":
        try:
            situacao = SituacoesAtuais.objects.get(pk=valor_id)
        except SituacoesAtuais.DoesNotExist:
            return JsonResponse({"success": False, "error": "Situação atual inválida."}, status=400)

        identificacoes = PessoaVinculadaIdentificacao.objects.filter(
            user_id__in=users_validos_ids
        )
        total = 0
        for identificacao in identificacoes:
            identificacao.situacao_atual = situacao
            identificacao.save(update_fields=['situacao_atual'])
            total += 1

        return JsonResponse({
            "success": True,
            "message": f"Situação atual atualizada com sucesso em {total} militar(es)."
        })

    else:
        try:
            subunidade = Subunidades.objects.get(pk=valor_id) if valor_id != 0 else None
        except Subunidades.DoesNotExist:
            return JsonResponse({"success": False, "error": "Subunidade inválida."}, status=400)

        colocacoes = PessoaVinculadaColocacaoGeral.objects.filter(
            user_id__in=users_validos_ids
        )
        total = 0
        for colocacao in colocacoes:
            colocacao.subunidade = subunidade
            colocacao.save(update_fields=['subunidade'])
            total += 1

        return JsonResponse({
            "success": True,
            "message": f"Subunidade atualizada com sucesso em {total} militar(es)."
        })


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_dashboard(request):
    em_secpes_pessoal = 1

    feriados_anuais = list(FeriadosGlobal.objects.values_list('data', flat=True))

    data = request.GET.get('data')

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")
    else:
        data_convertida = timezone.now()

    # Obter a data de hoje
    hoje = datetime.now().date()

    # Gerar os 31 dias para as colunas
    dias = [
        {
            'data': (hoje - timedelta(days=1)) + timedelta(days=i),
            'is_feriado': (hoje - timedelta(days=1)) + timedelta(days=i) in feriados_anuais,
            'is_fim_de_semana': ((hoje - timedelta(days=1)) + timedelta(days=i)).weekday() in [5, 6]
        }
        for i in range(31)
    ]

    # Obter as pessoas conforme o filtro fornecido
    pessoas = User.objects.filter(
        Q(pessoa_vinculada__conta_administrativa=False) &
        Q(pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(pessoa_vinculada_identificacao__em_formacao__isnull=True) | Q(pessoa_vinculada_identificacao__em_formacao=False))
    ).order_by('pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    # Criar um dicionário para armazenar a situação diária de cada pessoa
    tabela = []
    for pessoa in pessoas:
        linha = {
            'nome': pessoa.pessoa_vinculada.nim_posto_nome_apelido_em_uso,
            'dias': []
        }

        # Verificar as situações diárias desta pessoa
        situacoes = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            Q(user=pessoa) &
            Q(data_hora_inicio__date__lte=dias[-1]['data']) &
            Q(data_hora_fim__date__gte=dias[0]['data']) &
            Q(anulado=False)
        )

        for dia in dias:
            situacao_do_dia = None
            for situacao in situacoes:
                inicio = situacao.data_hora_inicio
                fim = situacao.data_hora_fim

                # Ajustar condições para ignorar o último dia ou o início, conforme requisitos
                if fim.date() == dia['data'] and fim.time() <= datetime.strptime("08:30", "%H:%M").time():
                    continue
                if inicio.date() == dia['data'] and inicio.time() >= datetime.strptime("14:30", "%H:%M").time():
                    continue

                if inicio.date() <= dia['data'] <= fim.date():
                    situacao_do_dia = situacao
                    break

            # Adicionar ao contexto diário a abreviatura e cor, se aplicável
            if situacao_do_dia:
                linha['dias'].append({
                    'abreviatura': situacao_do_dia.situacao_diaria.abreviatura,
                    'classe': 'classe',
                    'title': f"De: {localtime(situacao_do_dia.data_hora_inicio).strftime('%d/%m/%Y %H:%M')} às {localtime(situacao_do_dia.data_hora_fim).strftime('%d/%m/%Y %H:%M')}"
                })
            else:
                linha['dias'].append(None)

        tabela.append(linha)

    aniversariantes = PessoaVinculadaNaturalidade.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(user__pessoa_vinculada_identificacao__em_formacao__isnull=True) | Q(user__pessoa_vinculada_identificacao__em_formacao=False)) &
        Q(data_nascimento__month=timezone.now().month) & Q(data_nascimento__day=timezone.now().day)
    )

    gestao_contratual = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC")))

    sem_gestao_contratual_check = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        (Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RV") |
         Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura="RC")) &
        Q(data_incorporacao__isnull=True)).count()

    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__situacao_atual__ordem', 'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    def contar_efetivos(categoria, situacao=None, situacao_diaria=None, situacao_diaria_b=None, em_formacao=None, conta_administrativa=False):
        """
        Função para filtrar e contar efetivos com base nos critérios fornecidos.
        """
        filtros = Q(user__pessoa_vinculada__conta_administrativa=conta_administrativa) & \
                  Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & \
                  (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))

        if categoria:
            if categoria == "Civil":
                filtros &= Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
            else:
                filtros &= Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso=categoria)

        if situacao:
            filtros &= Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual=situacao)

        if em_formacao is not None:
            filtros &= Q(user__pessoa_vinculada_identificacao__em_formacao=em_formacao)

        if situacao_diaria:
            filtros &= Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao__in=situacao_diaria) & \
                       Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & \
                       Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & \
                       Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False) & \
                       Q(user__pessoa_vinculada_situacao_diaria_individual__transitar=False) & \
                       Q(user__pessoa_vinculada_situacao_diaria_individual__verificacao=True)

        if situacao_diaria_b:
            filtros &= Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao__in=situacao_diaria_b) & \
                       Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & \
                       Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida)

        return PessoaVinculada.objects.filter(filtros).count()

    categorias = ["Oficial", "Sargento", "Praça", "Civil"]
    situacoes_gerais = ["Ativo", "Adido", "Adido Permanente", "Soldado Recruta"]

    nr_efetivo_total = {cat: sum(contar_efetivos(cat, situacao) for situacao in situacoes_gerais) for cat in categorias}
    nr_efetivo_total["Total"] = sum(nr_efetivo_total.values())

    nr_efetivo_ativo = {cat: contar_efetivos(cat, "Ativo") for cat in categorias}
    nr_efetivo_ativo["Total"] = sum(nr_efetivo_ativo.values())

    nr_efetivo_ativo_em_formacao = {cat: contar_efetivos(cat, "Ativo", em_formacao=True) for cat in categorias}
    nr_efetivo_ativo_em_formacao["Total"] = sum(nr_efetivo_ativo_em_formacao.values())

    nr_efetivo_adido_em_formacao = {cat: contar_efetivos(cat, "Adido", em_formacao=True) for cat in categorias}
    nr_efetivo_adido_em_formacao["Total"] = sum(nr_efetivo_adido_em_formacao.values())

    nr_efetivo_adido = {cat: contar_efetivos(cat, "Adido") for cat in categorias}
    nr_efetivo_adido["Total"] = sum(nr_efetivo_adido.values())

    nr_efetivo_ativo_licenca_para_ferias = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L001"]) for cat in categorias}
    nr_efetivo_ativo_licenca_para_ferias["Total"] = sum(nr_efetivo_ativo_licenca_para_ferias.values())

    nr_efetivo_ativo_licenca_por_merito = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L002", "L003"]) for cat in categorias}
    nr_efetivo_ativo_licenca_por_merito["Total"] = sum(nr_efetivo_ativo_licenca_por_merito.values())

    nr_efetivo_ativo_licenca_junta_medica = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L004"]) for cat in categorias}
    nr_efetivo_ativo_licenca_junta_medica["Total"] = sum(nr_efetivo_ativo_licenca_junta_medica.values())

    nr_efetivo_ativo_licenca_falecimento_familiar = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L005"]) for cat in categorias}
    nr_efetivo_ativo_licenca_falecimento_familiar["Total"] = sum(nr_efetivo_ativo_licenca_falecimento_familiar.values())

    nr_efetivo_ativo_licenca_por_casamento = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L006"]) for cat in categorias}
    nr_efetivo_ativo_licenca_por_casamento["Total"] = sum(nr_efetivo_ativo_licenca_por_casamento.values())

    nr_efetivo_ativo_licenca_registada = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L007"]) for cat in categorias}
    nr_efetivo_ativo_licenca_registada["Total"] = sum(nr_efetivo_ativo_licenca_registada.values())

    nr_efetivo_ativo_licenca_protecao_parentalidade = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L008"]) for cat in categorias}
    nr_efetivo_ativo_licenca_protecao_parentalidade["Total"] = sum(nr_efetivo_ativo_licenca_protecao_parentalidade.values())

    nr_efetivo_ativo_licenca_motivo_transferencia = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L009"]) for cat in categorias}
    nr_efetivo_ativo_licenca_motivo_transferencia["Total"] = sum(nr_efetivo_ativo_licenca_motivo_transferencia.values())

    nr_efetivo_ativo_licenca_para_estudos = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L010"]) for cat in categorias}
    nr_efetivo_ativo_licenca_para_estudos["Total"] = sum(nr_efetivo_ativo_licenca_para_estudos.values())

    nr_efetivo_ativo_licenca_especial = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L011"]) for cat in categorias}
    nr_efetivo_ativo_licenca_especial["Total"] = sum(nr_efetivo_ativo_licenca_especial.values())

    nr_efetivo_ativo_licenca_ilimitada = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L012"]) for cat in categorias}
    nr_efetivo_ativo_licenca_ilimitada["Total"] = sum(nr_efetivo_ativo_licenca_ilimitada.values())

    nr_efetivo_ativo_licenca_outras = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria=["L013"]) for cat in categorias}
    nr_efetivo_ativo_licenca_outras["Total"] = sum(nr_efetivo_ativo_licenca_outras.values())

    nr_efetivo_ativo_dispensa = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["DI01", "DI02"]) for cat in categorias}
    nr_efetivo_ativo_dispensa["Total"] = sum(nr_efetivo_ativo_dispensa.values())

    nr_efetivo_ativo_diligencia_fnd = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["DL01"]) for cat in categorias}
    nr_efetivo_ativo_diligencia_fnd["Total"] = sum(nr_efetivo_ativo_diligencia_fnd.values())

    nr_efetivo_ativo_diligencia_curso_estagio = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["DL02"]) for cat in categorias}
    nr_efetivo_ativo_diligencia_curso_estagio["Total"] = sum(nr_efetivo_ativo_diligencia_curso_estagio.values())

    nr_efetivo_ativo_diligencia_outras = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["DL03"]) for cat in categorias}
    nr_efetivo_ativo_diligencia_outras["Total"] = sum(nr_efetivo_ativo_diligencia_outras.values())

    nr_efetivo_ativo_guia_marcha = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["GM01"]) for cat in categorias}
    nr_efetivo_ativo_guia_marcha["Total"] = sum(nr_efetivo_ativo_guia_marcha.values())

    nr_efetivo_ativo_curso_estagio = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["CE01"]) for cat in categorias}
    nr_efetivo_ativo_curso_estagio["Total"] = sum(nr_efetivo_ativo_curso_estagio.values())

    nr_efetivo_ativo_consulta_externa = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["CEX01"]) for cat in categorias}
    nr_efetivo_ativo_consulta_externa["Total"] = sum(nr_efetivo_ativo_consulta_externa.values())

    nr_efetivo_ativo_convalescenca = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["CO02"]) for cat in categorias}
    nr_efetivo_ativo_convalescenca["Total"] = sum(nr_efetivo_ativo_convalescenca.values())

    nr_efetivo_ativo_baixa_hospitalar = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["BH01"]) for cat in categorias}
    nr_efetivo_ativo_baixa_hospitalar["Total"] = sum(nr_efetivo_ativo_baixa_hospitalar.values())

    nr_efetivo_ativo_cit = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["CIT1"]) for cat in categorias}
    nr_efetivo_ativo_cit["Total"] = sum(nr_efetivo_ativo_cit.values())

    nr_efetivo_ativo_ausente_sem_lic = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["ASL01"]) for cat in categorias}
    nr_efetivo_ativo_ausente_sem_lic["Total"] = sum(nr_efetivo_ativo_ausente_sem_lic.values())

    nr_efetivo_ativo_preso_detido = {cat: contar_efetivos(cat, situacao="Ativo", situacao_diaria_b=["PRDT"]) for cat in categorias}
    nr_efetivo_ativo_preso_detido["Total"] = sum(nr_efetivo_ativo_preso_detido.values())

    nr_efetivo_ativo_presente = {
        cat: nr_efetivo_ativo[cat] - (
                nr_efetivo_ativo_licenca_para_ferias[cat] +
                nr_efetivo_ativo_licenca_por_merito[cat] +
                nr_efetivo_ativo_licenca_junta_medica[cat] +
                nr_efetivo_ativo_licenca_falecimento_familiar[cat] +
                nr_efetivo_ativo_licenca_por_casamento[cat] +
                nr_efetivo_ativo_licenca_registada[cat] +
                nr_efetivo_ativo_licenca_protecao_parentalidade[cat] +
                nr_efetivo_ativo_licenca_motivo_transferencia[cat] +
                nr_efetivo_ativo_licenca_para_estudos[cat] +
                nr_efetivo_ativo_licenca_especial[cat] +
                nr_efetivo_ativo_licenca_ilimitada[cat] +
                nr_efetivo_ativo_licenca_outras[cat] +
                nr_efetivo_ativo_dispensa[cat] +
                nr_efetivo_ativo_diligencia_fnd[cat] +
                nr_efetivo_ativo_diligencia_curso_estagio[cat] +
                nr_efetivo_ativo_diligencia_outras[cat] +
                nr_efetivo_ativo_guia_marcha[cat] +
                nr_efetivo_ativo_consulta_externa[cat] +
                nr_efetivo_ativo_convalescenca[cat] +
                nr_efetivo_ativo_baixa_hospitalar[cat] +
                nr_efetivo_ativo_cit[cat] +
                nr_efetivo_ativo_ausente_sem_lic[cat] +
                nr_efetivo_ativo_preso_detido[cat]
        )
        for cat in categorias
    }

    # Cálculo do total
    nr_efetivo_ativo_presente["Total"] = sum(nr_efetivo_ativo_presente.values())

    # Data atual
    hoje = date.today()

    # Consulta para buscar pessoas vinculadas e os cursos que estão frequentando
    pessoas_cursos = []
    for pessoa in PessoaVinculada.objects.filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")) &
            (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
             Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))).order_by('user__pessoa_vinculada_identificacao__situacao_atual__ordem', 'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa', 'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'):

        # Verifica se a pessoa está associada a um curso em andamento
        formando = FormandosFormacaoEmCurso.objects.filter(
            user=pessoa.user,
            formacao_em_curso__pfa__data_inicio__lte=hoje,
            formacao_em_curso__pfa__data_fim__gte=hoje
        ).first()

        # Obter funções/cargos/impedimentos associados com dependências
        funcoes = PessoaVinculadaImpedimentoFuncaoCargo.objects.filter(
            user=pessoa.user
        ).annotate(
            funcao_dependencia=Concat(
                Value('<strong>'),
                'funcao__nome',
                Value('</strong>'),
                Value(' - '),
                'funcao__dependencia__nome',
                output_field=CharField()
            )
        ).values_list('funcao_dependencia', flat=True)

        funcoes_listadas = ", ".join(funcoes) if funcoes else ""

        # Obter a situação diária atual da pessoa
        situacao_atual = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            user=pessoa.user,
            data_hora_inicio__lte=now(),  # Situação que já começou
            data_hora_fim__gte=now(),  # Situação que ainda não acabou
            anulado=False,
        ).order_by('-data_hora_inicio').first()  # Garantir que pegue a situação mais recente

        # Adicionar a situação diária ao contexto
        if situacao_atual:
            situacao_diaria = situacao_atual.situacao_diaria.situacao
            situacao_diaria_tipo = situacao_atual.situacao_diaria.tipo
            situacao_diaria_presente = situacao_atual.situacao_diaria.presente
            periodo = f"De: {situacao_atual.data_hora_inicio.strftime('%d/%m/%Y %H:%M')} até {situacao_atual.data_hora_fim.strftime('%d/%m/%Y %H:%M')}"
            observacoes = situacao_atual.observacoes
        else:
            situacao_diaria = ''
            situacao_diaria_tipo = ''
            situacao_diaria_presente = ''
            periodo = ''
            observacoes = ''

        if formando:
            curso = formando.formacao_em_curso.pfa
            pessoas_cursos.append({
                'id': pessoa.id,
                'nim': pessoa.user.username,
                'posto': pessoa.user.pessoa_vinculada_identificacao.posto_abreviatura,
                'forma_prestacao_servico': pessoa.user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura,
                'arma_servico': pessoa.user.pessoa_vinculada_carreira_qualificacao.arma_servico,
                'nome': pessoa.nome,
                'subunidade': pessoa.user.pessoa_vinculada_colocacao.subunidade.abreviatura_interna,
                'situacao_geral': pessoa.user.pessoa_vinculada_identificacao.situacao_geral.situacao_geral,
                'situacao_atual': pessoa.user.pessoa_vinculada_identificacao.situacao_atual.situacao_atual,
                'em_formacao': pessoa.user.pessoa_vinculada_identificacao.em_formacao,
                'observacoes': pessoa.user.pessoa_vinculada_identificacao.observacoes,
                'foto': pessoa.user.pessoa_vinculada_foto.foto,
                'curso': curso.oferta_formativa.designacao_abreviada,
                'data_inicio': curso.data_inicio,
                'data_fim': curso.data_fim,
                'funcoes': funcoes_listadas,
                'situacao_diaria': situacao_diaria,
                'situacao_diaria_tipo': situacao_diaria_tipo,
                'situacao_diaria_presente': situacao_diaria_presente,
                'situacao_periodo': periodo,
                'situacao_observacoes': observacoes,
            })
        else:
            pessoas_cursos.append({
                'id': pessoa.id,
                'nim': pessoa.user.username,
                'posto': pessoa.user.pessoa_vinculada_identificacao.posto_abreviatura,
                'forma_prestacao_servico': pessoa.user.pessoa_vinculada_identificacao.forma_prestacao_servico.abreviatura,
                'arma_servico': pessoa.user.pessoa_vinculada_carreira_qualificacao.arma_servico,
                'nome': pessoa.nome,
                'subunidade': pessoa.user.pessoa_vinculada_colocacao.subunidade.abreviatura_interna,
                'situacao_geral': pessoa.user.pessoa_vinculada_identificacao.situacao_geral.situacao_geral,
                'situacao_atual': pessoa.user.pessoa_vinculada_identificacao.situacao_atual.situacao_atual,
                'em_formacao': pessoa.user.pessoa_vinculada_identificacao.em_formacao,
                'observacoes': pessoa.user.pessoa_vinculada_identificacao.observacoes,
                'foto': pessoa.user.pessoa_vinculada_foto.foto,
                'curso': '-',
                'data_inicio': '-',
                'data_fim': '-',
                'funcoes': funcoes_listadas,
                'situacao_diaria': situacao_diaria,
                'situacao_diaria_tipo': situacao_diaria_tipo,
                'situacao_diaria_presente': situacao_diaria_presente,
                'situacao_periodo': periodo,
                'situacao_observacoes': observacoes,
            })

    # PREVISÃO EFETIVO

    check_seg = hoje.isoweekday() == 1
    check_ter = hoje.isoweekday() == 2
    check_qua = hoje.isoweekday() == 3
    check_qui = hoje.isoweekday() == 4
    check_sex = hoje.isoweekday() == 5
    check_sab = hoje.isoweekday() == 6
    check_dom = hoje.isoweekday() == 7

    formandos = PessoaVinculada.objects.filter(
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=hoje) &
        Q(user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=hoje) &
        (Q(user__formando_formacao_em_curso__aumento_abate="Aumento") |
         Q(user__formando_formacao_em_curso__aumento_abate__isnull=True) |
         Q(user__formando_formacao_em_curso__aumento_abate=""))
    ).filter(
        Q(user__pessoa_vinculada_colocacao__subunidade__isnull=True) |
        ~Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=["Ativo", "Adido", "Adido Permanente"])
    ).order_by('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem')

    adidos_sem_formacao = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
            "Adido",
            "Adido Permanente",
        ])
    ).exclude(
        user__formando_formacao_em_curso__formacao_em_curso__pfa__data_inicio__lte=hoje,
        user__formando_formacao_em_curso__formacao_em_curso__pfa__data_fim__gte=hoje
    ).select_related(
        'user',
        'user__pessoa_vinculada_identificacao',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__situacao_atual',
        'user__pessoa_vinculada_colocacao',
        'user__pessoa_vinculada_colocacao__subunidade',
    ).order_by(
        'user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem',
        'user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa'
    ).distinct()

    adidos_sem_formacao = adidos_sem_formacao.prefetch_related(
        Prefetch(
            'user__formando_formacao_em_curso',
            queryset=FormandosFormacaoEmCurso.objects.filter(
                formacao_em_curso__pfa__data_inicio__gt=hoje,
            ).exclude(aumento_abate="Abate").select_related(
                'formacao_em_curso__pfa__oferta_formativa',
            ).order_by('formacao_em_curso__pfa__data_inicio', 'pk'),
            to_attr='formacoes_futuras_dashboard',
        )
    )

    situacoes_verificar_contratos = []

    gestoes_para_verificacao_contratos = (
        GestaoContratualMilitar.objects
        .filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura__in=["RV", "RC", "RCE"],
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=[
                "CCS",
                "CompGE",
                "BTm/CCS",
                "BTm/CTm",
                "BTm/CTmAp",
            ],
        )
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__situacao_atual",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
        )
        .prefetch_related("contratos", "contratos__intervalos")
        .order_by(
            "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        )
    )

    for gestao in gestoes_para_verificacao_contratos:
        contratos = list(
            gestao.contratos.all().order_by("ordem_visualizacao", "id")
        )

        if not contratos:
            continue

        contrato_valido_hoje = None

        for contrato in contratos:
            if contrato.data_inicio and contrato.fim_visual:
                if contrato.data_inicio <= hoje <= contrato.fim_visual:
                    contrato_valido_hoje = contrato
                    break

        if contrato_valido_hoje:
            continue

        ultimo_contrato = contratos[-1]

        contratos_terminados = [c for c in contratos if c.fim_visual and c.fim_visual < hoje]
        contratos_futuros = [c for c in contratos if c.data_inicio and c.data_inicio > hoje]
        if contratos_terminados and contratos_futuros:
            ultimo_contrato = contratos_terminados[-1]
        if ultimo_contrato.fim_visual and ultimo_contrato.fim_visual < hoje:
            situacoes_verificar_contratos.append({
                "pessoa": gestao.user.pessoa_vinculada,
                "gestao": gestao,
                "contrato": ultimo_contrato,
                "motivo": "Intervalo entre contratos: sem contrato em vigor" if contratos_futuros else "Terminou o último contrato",
                "data": ultimo_contrato.fim_visual,
                "url": f"/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={gestao.user.pessoa_vinculada.pk}",
            })

    alertas_contratos_renovacao = []

    gestoes_contratuais_novas = (
        GestaoContratualMilitar.objects
        .filter(
            Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            (
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
                    Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
            ) &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
            Q(user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura__in=["RV", "RC", "RCE"])
        )
        .select_related(
            "user",
            "user__pessoa_vinculada",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
        )
        .prefetch_related("contratos", "contratos__intervalos")
        .order_by(
            "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        )
    )

    for gestao in gestoes_contratuais_novas:
        for contrato in gestao.contratos.all().order_by("ordem_visualizacao", "id"):
            if contrato.mostrar_alerta_renovacao_index:
                itens_em_falta = []

                if not contrato.declaracao_ok:
                    itens_em_falta.append("Declaração")

                if not contrato.fav_ok:
                    itens_em_falta.append("FAV")

                if not contrato.publicacao_os_ok:
                    itens_em_falta.append("OS")

                if itens_em_falta:
                    alertas_contratos_renovacao.append({
                        "gestao": gestao,
                        "contrato": contrato,
                        "pessoa": gestao.user.pessoa_vinculada,
                        "itens_em_falta": itens_em_falta,
                        "url": f"/gestao/em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/?pk={gestao.user.pessoa_vinculada.pk}",
                    })

    pessoas_alvo_gestao_contratual = (
        PessoaVinculada.objects
        .filter(
            conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo",
            user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura__in=["RV", "RC", "RCE"],
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=[
                "CCS",
                "CompGE",
                "BTm/CCS",
                "BTm/CTm",
                "BTm/CTmAp",
            ],
        )
        .filter(
            Q(user__gestao_contratual_militar__isnull=True) |
            Q(user__gestao_contratual_militar__data_incorporacao__isnull=True)
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
            "user__pessoa_vinculada_identificacao__forma_prestacao_servico",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_colocacao__subunidade",
        )
        .order_by(
            "user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem",
            "user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa",
        )
        .distinct()
    )

    dashboard_prefixo = get_dashboard_prefixo(
        em_secpes_pessoal=em_secpes_pessoal,
    )

    context = {
        'dashboard_prefixo': dashboard_prefixo,

        'formandos': formandos,
        'adidos_sem_formacao': adidos_sem_formacao,
        'situacoes_verificar_contratos': situacoes_verificar_contratos,

        'check_seg': check_seg,
        'check_ter': check_ter,
        'check_qua': check_qua,
        'check_qui': check_qui,
        'check_sex': check_sex,
        'check_sab': check_sab,
        'check_dom': check_dom,

        'pessoas_cursos': pessoas_cursos,

        'em_secpes_pessoal': em_secpes_pessoal,

        'pessoas': pessoas,
        'feriados_anuais': feriados_anuais,
        'data_convertida': data_convertida,
        'hoje': hoje,
        'aniversariantes': aniversariantes,
        'gestao_contratual': gestao_contratual,
        'sem_gestao_contratual_check': sem_gestao_contratual_check,

        'tabela_com_dias': [
            {
                'nome': linha['nome'],
                'dias': list(zip(dias, linha['dias']))
            }
            for linha in tabela
        ],
        'dias': [
            {
                'data': (hoje - timedelta(days=1)) + timedelta(days=i),
                'is_feriado': (hoje - timedelta(days=1)) + timedelta(days=i) in feriados_anuais,
                'is_fim_de_semana': ((hoje - timedelta(days=1)) + timedelta(days=i)).weekday() in [5, 6]  # Sábado e domingo
            }
            for i in range(31)
        ],

        'pessoas_vinculadas': pessoas_vinculadas,

        "alertas_contratos_renovacao": alertas_contratos_renovacao,
        "pessoas_alvo_gestao_contratual": pessoas_alvo_gestao_contratual,

        'nr_efetivo_total': nr_efetivo_total,
        'nr_efetivo_ativo': nr_efetivo_ativo,
        'nr_efetivo_ativo_em_formacao': nr_efetivo_ativo_em_formacao,
        'nr_efetivo_adido_em_formacao': nr_efetivo_adido_em_formacao,
        'nr_efetivo_adido': nr_efetivo_adido,

        "efetivo_licenca_para_ferias": nr_efetivo_ativo_licenca_para_ferias,
        "efetivo_licenca_por_merito": nr_efetivo_ativo_licenca_por_merito,
        "nr_efetivo_ativo_licenca_junta_medica": nr_efetivo_ativo_licenca_junta_medica,
        "nr_efetivo_ativo_licenca_falecimento_familiar": nr_efetivo_ativo_licenca_falecimento_familiar,
        "nr_efetivo_ativo_licenca_por_casamento": nr_efetivo_ativo_licenca_por_casamento,
        "nr_efetivo_ativo_licenca_registada": nr_efetivo_ativo_licenca_registada,
        "nr_efetivo_ativo_licenca_protecao_parentalidade": nr_efetivo_ativo_licenca_protecao_parentalidade,
        "nr_efetivo_ativo_licenca_motivo_transferencia": nr_efetivo_ativo_licenca_motivo_transferencia,
        "nr_efetivo_ativo_licenca_para_estudos": nr_efetivo_ativo_licenca_para_estudos,
        "nr_efetivo_ativo_licenca_especial": nr_efetivo_ativo_licenca_especial,
        "nr_efetivo_ativo_licenca_ilimitada": nr_efetivo_ativo_licenca_ilimitada,
        "nr_efetivo_ativo_licenca_outras": nr_efetivo_ativo_licenca_outras,

        "nr_efetivo_ativo_dispensa": nr_efetivo_ativo_dispensa,

        "nr_efetivo_ativo_diligencia_fnd": nr_efetivo_ativo_diligencia_fnd,
        "nr_efetivo_ativo_diligencia_curso_estagio": nr_efetivo_ativo_diligencia_curso_estagio,
        "nr_efetivo_ativo_diligencia_outras": nr_efetivo_ativo_diligencia_outras,

        "nr_efetivo_ativo_guia_marcha": nr_efetivo_ativo_guia_marcha,

        "nr_efetivo_ativo_curso_estagio": nr_efetivo_ativo_curso_estagio,

        "nr_efetivo_ativo_consulta_externa": nr_efetivo_ativo_consulta_externa,
        "nr_efetivo_ativo_convalescenca": nr_efetivo_ativo_convalescenca,
        "nr_efetivo_ativo_baixa_hospitalar": nr_efetivo_ativo_baixa_hospitalar,
        "nr_efetivo_ativo_cit": nr_efetivo_ativo_cit,
        "nr_efetivo_ativo_ausente_sem_lic": nr_efetivo_ativo_ausente_sem_lic,
        "nr_efetivo_ativo_preso_detido": nr_efetivo_ativo_preso_detido,

        "nr_efetivo_ativo_presente": nr_efetivo_ativo_presente,

    }

    return render(request, 'gestao/comum/dashboard/dashboard.html', context)
