from django.contrib import messages
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required, user_passes_test
from modulos.administracao.forms import *
from modulos.gestao.filters import *
from modulos.gestao.decorators import *
from django.db.models import Q, Count, F, Max
from modulos.gestao.forms import *
from datetime import timedelta, date
from django.db.models import Sum
from django.db.models import Count
from django.db.models.functions import TruncMonth, TruncDay
import json
from django.http import JsonResponse


# Pedido Alimentação

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_pedido(request):
    data = request.GET.get('data')

    hoje = timezone.now()
    semana_atual = hoje.strftime("%V")

    data_convertida = timezone.now()

    if data != '' and data is not None:
        data_convertida = datetime.datetime.strptime(data, "%d/%m/%Y %H:%M")

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    dia_um = data_convertida
    dia_dois = data_convertida + timedelta(days=1)
    dia_tres = data_convertida + timedelta(days=2)
    dia_quatro = data_convertida + timedelta(days=3)
    dia_cinco = data_convertida + timedelta(days=4)
    dia_seis = data_convertida + timedelta(days=5)
    dia_sete = data_convertida + timedelta(days=6)

    dia_um_data = dia_um.date()
    dia_dois_data = dia_dois.date()
    dia_tres_data = dia_tres.date()
    dia_quatro_data = dia_quatro.date()
    dia_cinco_data = dia_cinco.date()
    dia_seis_data = dia_seis.date()
    dia_sete_data = dia_sete.date()

    dia_feriado_um = dia_um_data in feriados
    dia_feriado_dois = dia_dois_data in feriados
    dia_feriado_tres = dia_tres_data in feriados
    dia_feriado_quatro = dia_quatro_data in feriados
    dia_feriado_cinco = dia_cinco_data in feriados
    dia_feriado_seis = dia_seis_data in feriados
    dia_feriado_sete = dia_sete_data in feriados

    atividade_reduzida_um = (dia_um_data.isoweekday() == 6 or dia_um_data.isoweekday() == 7) or dia_feriado_um
    atividade_reduzida_dois = (dia_dois_data.isoweekday() == 6 or dia_dois_data.isoweekday() == 7) or dia_feriado_dois
    atividade_reduzida_tres = (dia_tres_data.isoweekday() == 6 or dia_tres_data.isoweekday() == 7) or dia_feriado_tres
    atividade_reduzida_quatro = (
                                        dia_quatro_data.isoweekday() == 6 or dia_quatro_data.isoweekday() == 7) or dia_feriado_quatro
    atividade_reduzida_cinco = (
                                       dia_cinco_data.isoweekday() == 6 or dia_cinco_data.isoweekday() == 7) or dia_feriado_cinco
    atividade_reduzida_seis = (dia_seis_data.isoweekday() == 6 or dia_seis_data.isoweekday() == 7) or dia_feriado_seis
    atividade_reduzida_sete = (dia_sete_data.isoweekday() == 6 or dia_sete_data.isoweekday() == 7) or dia_feriado_sete

    dia_um_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_um_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_um_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_um_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_um_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_um_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_um_em_secpes_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_um_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_um_em_secpes_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_um_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_um_em_secpes_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_um_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_um_em_secpes_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_um_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_um_em_secpes_nr_oficiais_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_um_em_secpes_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_um_em_secpes_nr_sargentos_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_um_em_secpes_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_um_em_secpes_nr_pracas_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_um_em_secpes_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_um_em_secpes_nr_civis_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_um_em_secpes_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_um)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_um_em_secpes_nr_oficiais_alimentacao_dinheiro = dia_um_em_secpes_nr_oficiais_efetivos_presentes_total - dia_um_em_secpes_nr_oficiais_efetivos_presentes

    dia_um_em_secpes_nr_sargentos_alimentacao_dinheiro = dia_um_em_secpes_nr_sargentos_efetivos_presentes_total - dia_um_em_secpes_nr_sargentos_efetivos_presentes

    dia_um_em_secpes_nr_pracas_alimentacao_dinheiro = dia_um_em_secpes_nr_pracas_efetivos_presentes_total - dia_um_em_secpes_nr_pracas_efetivos_presentes

    dia_um_em_secpes_nr_civis_alimentacao_dinheiro = dia_um_em_secpes_nr_civis_efetivos_presentes_total - dia_um_em_secpes_nr_civis_efetivos_presentes



    dia_um_em_secpes_nr_total_alimentacao_dinheiro = (dia_um_em_secpes_nr_oficiais_alimentacao_dinheiro + dia_um_em_secpes_nr_sargentos_alimentacao_dinheiro + dia_um_em_secpes_nr_pracas_alimentacao_dinheiro + dia_um_em_secpes_nr_civis_alimentacao_dinheiro) > 0

    dia_um_total_inst_form = dia_um_oficiais_direito_alimentacao + dia_um_sargentos_direito_alimentacao + dia_um_pracas_direito_alimentacao
    dia_um_total_curso_estagio = dia_um_em_secpes_nr_oficiais_efetivos_curso_estagio + dia_um_em_secpes_nr_sargentos_efetivos_curso_estagio + dia_um_em_secpes_nr_pracas_efetivos_curso_estagio + dia_um_em_secpes_nr_civis_efetivos_curso_estagio

    dia_um_refeicoes_restante_efetivo_oficiais = dia_um_em_secpes_nr_oficiais_efetivos_presentes - dia_um_oficiais_direito_alimentacao - dia_um_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_um_refeicoes_restante_efetivo_sargentos = dia_um_em_secpes_nr_sargentos_efetivos_presentes - dia_um_sargentos_direito_alimentacao - dia_um_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_um_refeicoes_restante_efetivo_pracas = dia_um_em_secpes_nr_pracas_efetivos_presentes - dia_um_pracas_direito_alimentacao - dia_um_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_um_refeicoes_restante_efetivo_civis = dia_um_em_secpes_nr_civis_efetivos_presentes - dia_um_em_secpes_nr_civis_efetivos_curso_estagio
    dia_um_total_restante_efetivo = dia_um_refeicoes_restante_efetivo_oficiais + dia_um_refeicoes_restante_efetivo_sargentos + dia_um_refeicoes_restante_efetivo_pracas + dia_um_refeicoes_restante_efetivo_civis

    dia_um_refeicoes_total_oficiais = dia_um_refeicoes_restante_efetivo_oficiais + dia_um_oficiais_direito_alimentacao + dia_um_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_um_refeicoes_total_sargentos = dia_um_refeicoes_restante_efetivo_sargentos + dia_um_sargentos_direito_alimentacao + dia_um_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_um_refeicoes_total_pracas = dia_um_refeicoes_restante_efetivo_pracas + dia_um_pracas_direito_alimentacao + dia_um_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_um_refeicoes_total_civis = dia_um_refeicoes_restante_efetivo_civis + dia_um_em_secpes_nr_civis_efetivos_curso_estagio

    dia_um_refeicoes_totais_efetivo = dia_um_refeicoes_total_oficiais + dia_um_refeicoes_total_sargentos + dia_um_refeicoes_total_pracas + dia_um_refeicoes_total_civis

    dia_um_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_um_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_um_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_um_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_um_atividade_reduzida_refeicoes_total_oficiais = dia_um_oficiais_direito_alimentacao + dia_um_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_um_atividade_reduzida_refeicoes_total_sargentos = dia_um_sargentos_direito_alimentacao + dia_um_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_um_atividade_reduzida_refeicoes_total_pracas = dia_um_pracas_direito_alimentacao + dia_um_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_um_atividade_reduzida_refeicoes_total_civis = dia_um_em_secpes_nr_civis_efetivos_curso_estagio

    dia_um_atividade_reduzida_refeicoes_totais_efetivo = dia_um_atividade_reduzida_refeicoes_total_oficiais + dia_um_atividade_reduzida_refeicoes_total_sargentos + dia_um_atividade_reduzida_refeicoes_total_pracas + dia_um_atividade_reduzida_refeicoes_total_civis

    dia_dois_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_dois_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_dois_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_dois_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_dois_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_dois_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_dois_em_secpes_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_dois_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_dois_em_secpes_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_dois_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_dois_em_secpes_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_dois_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_dois_em_secpes_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_dois_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_dois_em_secpes_nr_oficiais_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_dois_em_secpes_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_dois_em_secpes_nr_sargentos_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_dois_em_secpes_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_dois_em_secpes_nr_pracas_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_dois_em_secpes_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_dois_em_secpes_nr_civis_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_dois_em_secpes_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_dois)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_dois_em_secpes_nr_oficiais_alimentacao_dinheiro = dia_dois_em_secpes_nr_oficiais_efetivos_presentes_total - dia_dois_em_secpes_nr_oficiais_efetivos_presentes

    dia_dois_em_secpes_nr_sargentos_alimentacao_dinheiro = dia_dois_em_secpes_nr_sargentos_efetivos_presentes_total - dia_dois_em_secpes_nr_sargentos_efetivos_presentes

    dia_dois_em_secpes_nr_pracas_alimentacao_dinheiro = dia_dois_em_secpes_nr_pracas_efetivos_presentes_total - dia_dois_em_secpes_nr_pracas_efetivos_presentes

    dia_dois_em_secpes_nr_civis_alimentacao_dinheiro = dia_dois_em_secpes_nr_civis_efetivos_presentes_total - dia_dois_em_secpes_nr_civis_efetivos_presentes

    dia_dois_em_secpes_nr_total_alimentacao_dinheiro = (
                                                             dia_dois_em_secpes_nr_oficiais_alimentacao_dinheiro + dia_dois_em_secpes_nr_sargentos_alimentacao_dinheiro + dia_dois_em_secpes_nr_pracas_alimentacao_dinheiro + dia_dois_em_secpes_nr_civis_alimentacao_dinheiro) > 0

    dia_dois_total_inst_form = dia_dois_oficiais_direito_alimentacao + dia_dois_sargentos_direito_alimentacao + dia_dois_pracas_direito_alimentacao
    dia_dois_total_curso_estagio = dia_dois_em_secpes_nr_oficiais_efetivos_curso_estagio + dia_dois_em_secpes_nr_sargentos_efetivos_curso_estagio + dia_dois_em_secpes_nr_pracas_efetivos_curso_estagio + dia_dois_em_secpes_nr_civis_efetivos_curso_estagio

    dia_dois_refeicoes_restante_efetivo_oficiais = dia_dois_em_secpes_nr_oficiais_efetivos_presentes - dia_dois_oficiais_direito_alimentacao - dia_dois_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_dois_refeicoes_restante_efetivo_sargentos = dia_dois_em_secpes_nr_sargentos_efetivos_presentes - dia_dois_sargentos_direito_alimentacao - dia_dois_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_dois_refeicoes_restante_efetivo_pracas = dia_dois_em_secpes_nr_pracas_efetivos_presentes - dia_dois_pracas_direito_alimentacao - dia_dois_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_dois_refeicoes_restante_efetivo_civis = dia_dois_em_secpes_nr_civis_efetivos_presentes - dia_dois_em_secpes_nr_civis_efetivos_curso_estagio
    dia_dois_total_restante_efetivo = dia_dois_refeicoes_restante_efetivo_oficiais + dia_dois_refeicoes_restante_efetivo_sargentos + dia_dois_refeicoes_restante_efetivo_pracas + dia_dois_refeicoes_restante_efetivo_civis

    dia_dois_refeicoes_total_oficiais = dia_dois_refeicoes_restante_efetivo_oficiais + dia_dois_oficiais_direito_alimentacao + dia_dois_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_dois_refeicoes_total_sargentos = dia_dois_refeicoes_restante_efetivo_sargentos + dia_dois_sargentos_direito_alimentacao + dia_dois_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_dois_refeicoes_total_pracas = dia_dois_refeicoes_restante_efetivo_pracas + dia_dois_pracas_direito_alimentacao + dia_dois_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_dois_refeicoes_total_civis = dia_dois_refeicoes_restante_efetivo_civis + dia_dois_em_secpes_nr_civis_efetivos_curso_estagio

    dia_dois_refeicoes_totais_efetivo = dia_dois_refeicoes_total_oficiais + dia_dois_refeicoes_total_sargentos + dia_dois_refeicoes_total_pracas + dia_dois_refeicoes_total_civis

    dia_dois_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_dois_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_dois_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_dois_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_dois_atividade_reduzida_refeicoes_total_oficiais = dia_dois_oficiais_direito_alimentacao + dia_dois_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_dois_atividade_reduzida_refeicoes_total_sargentos = dia_dois_sargentos_direito_alimentacao + dia_dois_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_dois_atividade_reduzida_refeicoes_total_pracas = dia_dois_pracas_direito_alimentacao + dia_dois_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_dois_atividade_reduzida_refeicoes_total_civis = dia_dois_em_secpes_nr_civis_efetivos_curso_estagio

    dia_dois_atividade_reduzida_refeicoes_totais_efetivo = dia_dois_atividade_reduzida_refeicoes_total_oficiais + dia_dois_atividade_reduzida_refeicoes_total_sargentos + dia_dois_atividade_reduzida_refeicoes_total_pracas + dia_dois_atividade_reduzida_refeicoes_total_civis

    dia_tres_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_tres_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_tres_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_tres_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_tres_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_tres_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_tres_em_secpes_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_tres_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_tres_em_secpes_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_tres_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_tres_em_secpes_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_tres_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_tres_em_secpes_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_tres_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_tres_em_secpes_nr_oficiais_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_tres_em_secpes_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_tres_em_secpes_nr_sargentos_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_tres_em_secpes_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_tres_em_secpes_nr_pracas_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_tres_em_secpes_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_tres_em_secpes_nr_civis_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_tres_em_secpes_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_tres)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_tres_em_secpes_nr_oficiais_alimentacao_dinheiro = dia_tres_em_secpes_nr_oficiais_efetivos_presentes_total - dia_tres_em_secpes_nr_oficiais_efetivos_presentes

    dia_tres_em_secpes_nr_sargentos_alimentacao_dinheiro = dia_tres_em_secpes_nr_sargentos_efetivos_presentes_total - dia_tres_em_secpes_nr_sargentos_efetivos_presentes

    dia_tres_em_secpes_nr_pracas_alimentacao_dinheiro = dia_tres_em_secpes_nr_pracas_efetivos_presentes_total - dia_tres_em_secpes_nr_pracas_efetivos_presentes

    dia_tres_em_secpes_nr_civis_alimentacao_dinheiro = dia_tres_em_secpes_nr_civis_efetivos_presentes_total - dia_tres_em_secpes_nr_civis_efetivos_presentes

    dia_tres_em_secpes_nr_total_alimentacao_dinheiro = (
                                                             dia_tres_em_secpes_nr_oficiais_alimentacao_dinheiro + dia_tres_em_secpes_nr_sargentos_alimentacao_dinheiro + dia_tres_em_secpes_nr_pracas_alimentacao_dinheiro + dia_tres_em_secpes_nr_civis_alimentacao_dinheiro) > 0

    dia_tres_total_inst_form = dia_tres_oficiais_direito_alimentacao + dia_tres_sargentos_direito_alimentacao + dia_tres_pracas_direito_alimentacao
    dia_tres_total_curso_estagio = dia_tres_em_secpes_nr_oficiais_efetivos_curso_estagio + dia_tres_em_secpes_nr_sargentos_efetivos_curso_estagio + dia_tres_em_secpes_nr_pracas_efetivos_curso_estagio + dia_tres_em_secpes_nr_civis_efetivos_curso_estagio

    dia_tres_refeicoes_restante_efetivo_oficiais = dia_tres_em_secpes_nr_oficiais_efetivos_presentes - dia_tres_oficiais_direito_alimentacao - dia_tres_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_tres_refeicoes_restante_efetivo_sargentos = dia_tres_em_secpes_nr_sargentos_efetivos_presentes - dia_tres_sargentos_direito_alimentacao - dia_tres_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_tres_refeicoes_restante_efetivo_pracas = dia_tres_em_secpes_nr_pracas_efetivos_presentes - dia_tres_pracas_direito_alimentacao - dia_tres_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_tres_refeicoes_restante_efetivo_civis = dia_tres_em_secpes_nr_civis_efetivos_presentes - dia_tres_em_secpes_nr_civis_efetivos_curso_estagio
    dia_tres_total_restante_efetivo = dia_tres_refeicoes_restante_efetivo_oficiais + dia_tres_refeicoes_restante_efetivo_sargentos + dia_tres_refeicoes_restante_efetivo_pracas + dia_tres_refeicoes_restante_efetivo_civis

    dia_tres_refeicoes_total_oficiais = dia_tres_refeicoes_restante_efetivo_oficiais + dia_tres_oficiais_direito_alimentacao + dia_tres_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_tres_refeicoes_total_sargentos = dia_tres_refeicoes_restante_efetivo_sargentos + dia_tres_sargentos_direito_alimentacao + dia_tres_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_tres_refeicoes_total_pracas = dia_tres_refeicoes_restante_efetivo_pracas + dia_tres_pracas_direito_alimentacao + dia_tres_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_tres_refeicoes_total_civis = dia_tres_refeicoes_restante_efetivo_civis + dia_tres_em_secpes_nr_civis_efetivos_curso_estagio

    dia_tres_refeicoes_totais_efetivo = dia_tres_refeicoes_total_oficiais + dia_tres_refeicoes_total_sargentos + dia_tres_refeicoes_total_pracas + dia_tres_refeicoes_total_civis

    dia_tres_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_tres_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_tres_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_tres_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_tres_atividade_reduzida_refeicoes_total_oficiais = dia_tres_oficiais_direito_alimentacao + dia_tres_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_tres_atividade_reduzida_refeicoes_total_sargentos = dia_tres_sargentos_direito_alimentacao + dia_tres_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_tres_atividade_reduzida_refeicoes_total_pracas = dia_tres_pracas_direito_alimentacao + dia_tres_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_tres_atividade_reduzida_refeicoes_total_civis = dia_tres_em_secpes_nr_civis_efetivos_curso_estagio

    dia_tres_atividade_reduzida_refeicoes_totais_efetivo = dia_tres_atividade_reduzida_refeicoes_total_oficiais + dia_tres_atividade_reduzida_refeicoes_total_sargentos + dia_tres_atividade_reduzida_refeicoes_total_pracas + dia_tres_atividade_reduzida_refeicoes_total_civis

    dia_quatro_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_quatro_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_quatro_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_quatro_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_quatro_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_quatro_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_quatro_em_secpes_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_quatro_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_quatro_em_secpes_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_quatro_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_quatro_em_secpes_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_quatro_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_quatro_em_secpes_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_quatro_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_quatro_em_secpes_nr_oficiais_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_quatro_em_secpes_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_quatro_em_secpes_nr_sargentos_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_quatro_em_secpes_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_quatro_em_secpes_nr_pracas_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_quatro_em_secpes_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_quatro_em_secpes_nr_civis_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_quatro_em_secpes_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_quatro)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_quatro_em_secpes_nr_oficiais_alimentacao_dinheiro = dia_quatro_em_secpes_nr_oficiais_efetivos_presentes_total - dia_quatro_em_secpes_nr_oficiais_efetivos_presentes

    dia_quatro_em_secpes_nr_sargentos_alimentacao_dinheiro = dia_quatro_em_secpes_nr_sargentos_efetivos_presentes_total - dia_quatro_em_secpes_nr_sargentos_efetivos_presentes

    dia_quatro_em_secpes_nr_pracas_alimentacao_dinheiro = dia_quatro_em_secpes_nr_pracas_efetivos_presentes_total - dia_quatro_em_secpes_nr_pracas_efetivos_presentes

    dia_quatro_em_secpes_nr_civis_alimentacao_dinheiro = dia_quatro_em_secpes_nr_civis_efetivos_presentes_total - dia_quatro_em_secpes_nr_civis_efetivos_presentes

    dia_quatro_em_secpes_nr_total_alimentacao_dinheiro = (
                                                               dia_quatro_em_secpes_nr_oficiais_alimentacao_dinheiro + dia_quatro_em_secpes_nr_sargentos_alimentacao_dinheiro + dia_quatro_em_secpes_nr_pracas_alimentacao_dinheiro + dia_quatro_em_secpes_nr_civis_alimentacao_dinheiro) > 0

    dia_quatro_total_inst_form = dia_quatro_oficiais_direito_alimentacao + dia_quatro_sargentos_direito_alimentacao + dia_quatro_pracas_direito_alimentacao
    dia_quatro_total_curso_estagio = dia_quatro_em_secpes_nr_oficiais_efetivos_curso_estagio + dia_quatro_em_secpes_nr_sargentos_efetivos_curso_estagio + dia_quatro_em_secpes_nr_pracas_efetivos_curso_estagio + dia_quatro_em_secpes_nr_civis_efetivos_curso_estagio

    dia_quatro_refeicoes_restante_efetivo_oficiais = dia_quatro_em_secpes_nr_oficiais_efetivos_presentes - dia_quatro_oficiais_direito_alimentacao - dia_quatro_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_quatro_refeicoes_restante_efetivo_sargentos = dia_quatro_em_secpes_nr_sargentos_efetivos_presentes - dia_quatro_sargentos_direito_alimentacao - dia_quatro_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_quatro_refeicoes_restante_efetivo_pracas = dia_quatro_em_secpes_nr_pracas_efetivos_presentes - dia_quatro_pracas_direito_alimentacao - dia_quatro_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_quatro_refeicoes_restante_efetivo_civis = dia_quatro_em_secpes_nr_civis_efetivos_presentes - dia_quatro_em_secpes_nr_civis_efetivos_curso_estagio
    dia_quatro_total_restante_efetivo = dia_quatro_refeicoes_restante_efetivo_oficiais + dia_quatro_refeicoes_restante_efetivo_sargentos + dia_quatro_refeicoes_restante_efetivo_pracas + dia_quatro_refeicoes_restante_efetivo_civis

    dia_quatro_refeicoes_total_oficiais = dia_quatro_refeicoes_restante_efetivo_oficiais + dia_quatro_oficiais_direito_alimentacao + dia_quatro_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_quatro_refeicoes_total_sargentos = dia_quatro_refeicoes_restante_efetivo_sargentos + dia_quatro_sargentos_direito_alimentacao + dia_quatro_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_quatro_refeicoes_total_pracas = dia_quatro_refeicoes_restante_efetivo_pracas + dia_quatro_pracas_direito_alimentacao + dia_quatro_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_quatro_refeicoes_total_civis = dia_quatro_refeicoes_restante_efetivo_civis + dia_quatro_em_secpes_nr_civis_efetivos_curso_estagio

    dia_quatro_refeicoes_totais_efetivo = dia_quatro_refeicoes_total_oficiais + dia_quatro_refeicoes_total_sargentos + dia_quatro_refeicoes_total_pracas + dia_quatro_refeicoes_total_civis

    dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_quatro_atividade_reduzida_refeicoes_total_oficiais = dia_quatro_oficiais_direito_alimentacao + dia_quatro_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_quatro_atividade_reduzida_refeicoes_total_sargentos = dia_quatro_sargentos_direito_alimentacao + dia_quatro_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_quatro_atividade_reduzida_refeicoes_total_pracas = dia_quatro_pracas_direito_alimentacao + dia_quatro_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_quatro_atividade_reduzida_refeicoes_total_civis = dia_quatro_em_secpes_nr_civis_efetivos_curso_estagio

    dia_quatro_atividade_reduzida_refeicoes_totais_efetivo = dia_quatro_atividade_reduzida_refeicoes_total_oficiais + dia_quatro_atividade_reduzida_refeicoes_total_sargentos + dia_quatro_atividade_reduzida_refeicoes_total_pracas + dia_quatro_atividade_reduzida_refeicoes_total_civis

    dia_cinco_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_cinco_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_cinco_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_cinco_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_cinco_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_cinco_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_cinco_em_secpes_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_cinco_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_cinco_em_secpes_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_cinco_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_cinco_em_secpes_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_cinco_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_cinco_em_secpes_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_cinco_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_cinco_em_secpes_nr_oficiais_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_cinco_em_secpes_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_cinco_em_secpes_nr_sargentos_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_cinco_em_secpes_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_cinco_em_secpes_nr_pracas_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_cinco_em_secpes_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_cinco_em_secpes_nr_civis_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_cinco_em_secpes_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_cinco)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_cinco_em_secpes_nr_oficiais_alimentacao_dinheiro = dia_cinco_em_secpes_nr_oficiais_efetivos_presentes_total - dia_cinco_em_secpes_nr_oficiais_efetivos_presentes

    dia_cinco_em_secpes_nr_sargentos_alimentacao_dinheiro = dia_cinco_em_secpes_nr_sargentos_efetivos_presentes_total - dia_cinco_em_secpes_nr_sargentos_efetivos_presentes

    dia_cinco_em_secpes_nr_pracas_alimentacao_dinheiro = dia_cinco_em_secpes_nr_pracas_efetivos_presentes_total - dia_cinco_em_secpes_nr_pracas_efetivos_presentes

    dia_cinco_em_secpes_nr_civis_alimentacao_dinheiro = dia_cinco_em_secpes_nr_civis_efetivos_presentes_total - dia_cinco_em_secpes_nr_civis_efetivos_presentes

    dia_cinco_em_secpes_nr_total_alimentacao_dinheiro = (
                                                              dia_cinco_em_secpes_nr_oficiais_alimentacao_dinheiro + dia_cinco_em_secpes_nr_sargentos_alimentacao_dinheiro + dia_cinco_em_secpes_nr_pracas_alimentacao_dinheiro + dia_cinco_em_secpes_nr_civis_alimentacao_dinheiro) > 0

    dia_cinco_total_inst_form = dia_cinco_oficiais_direito_alimentacao + dia_cinco_sargentos_direito_alimentacao + dia_cinco_pracas_direito_alimentacao
    dia_cinco_total_curso_estagio = dia_cinco_em_secpes_nr_oficiais_efetivos_curso_estagio + dia_cinco_em_secpes_nr_sargentos_efetivos_curso_estagio + dia_cinco_em_secpes_nr_pracas_efetivos_curso_estagio + dia_cinco_em_secpes_nr_civis_efetivos_curso_estagio

    dia_cinco_refeicoes_restante_efetivo_oficiais = dia_cinco_em_secpes_nr_oficiais_efetivos_presentes - dia_cinco_oficiais_direito_alimentacao - dia_cinco_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_cinco_refeicoes_restante_efetivo_sargentos = dia_cinco_em_secpes_nr_sargentos_efetivos_presentes - dia_cinco_sargentos_direito_alimentacao - dia_cinco_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_cinco_refeicoes_restante_efetivo_pracas = dia_cinco_em_secpes_nr_pracas_efetivos_presentes - dia_cinco_pracas_direito_alimentacao - dia_cinco_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_cinco_refeicoes_restante_efetivo_civis = dia_cinco_em_secpes_nr_civis_efetivos_presentes - dia_cinco_em_secpes_nr_civis_efetivos_curso_estagio
    dia_cinco_total_restante_efetivo = dia_cinco_refeicoes_restante_efetivo_oficiais + dia_cinco_refeicoes_restante_efetivo_sargentos + dia_cinco_refeicoes_restante_efetivo_pracas + dia_cinco_refeicoes_restante_efetivo_civis

    dia_cinco_refeicoes_total_oficiais = dia_cinco_refeicoes_restante_efetivo_oficiais + dia_cinco_oficiais_direito_alimentacao + dia_cinco_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_cinco_refeicoes_total_sargentos = dia_cinco_refeicoes_restante_efetivo_sargentos + dia_cinco_sargentos_direito_alimentacao + dia_cinco_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_cinco_refeicoes_total_pracas = dia_cinco_refeicoes_restante_efetivo_pracas + dia_cinco_pracas_direito_alimentacao + dia_cinco_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_cinco_refeicoes_total_civis = dia_cinco_refeicoes_restante_efetivo_civis + dia_cinco_em_secpes_nr_civis_efetivos_curso_estagio

    dia_cinco_refeicoes_totais_efetivo = dia_cinco_refeicoes_total_oficiais + dia_cinco_refeicoes_total_sargentos + dia_cinco_refeicoes_total_pracas + dia_cinco_refeicoes_total_civis

    dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_cinco_atividade_reduzida_refeicoes_total_oficiais = dia_cinco_oficiais_direito_alimentacao + dia_cinco_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_cinco_atividade_reduzida_refeicoes_total_sargentos = dia_cinco_sargentos_direito_alimentacao + dia_cinco_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_cinco_atividade_reduzida_refeicoes_total_pracas = dia_cinco_pracas_direito_alimentacao + dia_cinco_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_cinco_atividade_reduzida_refeicoes_total_civis = dia_cinco_em_secpes_nr_civis_efetivos_curso_estagio

    dia_cinco_atividade_reduzida_refeicoes_totais_efetivo = dia_cinco_atividade_reduzida_refeicoes_total_oficiais + dia_cinco_atividade_reduzida_refeicoes_total_sargentos + dia_cinco_atividade_reduzida_refeicoes_total_pracas + dia_cinco_atividade_reduzida_refeicoes_total_civis

    dia_seis_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_seis_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_seis_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_seis_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_seis_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_seis_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_seis_em_secpes_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_seis_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_seis_em_secpes_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_seis_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_seis_em_secpes_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_seis_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_seis_em_secpes_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_seis_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_seis_em_secpes_nr_oficiais_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_seis_em_secpes_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_seis_em_secpes_nr_sargentos_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_seis_em_secpes_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_seis_em_secpes_nr_pracas_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_seis_em_secpes_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_seis_em_secpes_nr_civis_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_seis_em_secpes_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_seis)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_seis_em_secpes_nr_oficiais_alimentacao_dinheiro = dia_seis_em_secpes_nr_oficiais_efetivos_presentes_total - dia_seis_em_secpes_nr_oficiais_efetivos_presentes

    dia_seis_em_secpes_nr_sargentos_alimentacao_dinheiro = dia_seis_em_secpes_nr_sargentos_efetivos_presentes_total - dia_seis_em_secpes_nr_sargentos_efetivos_presentes

    dia_seis_em_secpes_nr_pracas_alimentacao_dinheiro = dia_seis_em_secpes_nr_pracas_efetivos_presentes_total - dia_seis_em_secpes_nr_pracas_efetivos_presentes

    dia_seis_em_secpes_nr_civis_alimentacao_dinheiro = dia_seis_em_secpes_nr_civis_efetivos_presentes_total - dia_seis_em_secpes_nr_civis_efetivos_presentes

    dia_seis_em_secpes_nr_total_alimentacao_dinheiro = (
                                                             dia_seis_em_secpes_nr_oficiais_alimentacao_dinheiro + dia_seis_em_secpes_nr_sargentos_alimentacao_dinheiro + dia_seis_em_secpes_nr_pracas_alimentacao_dinheiro + dia_seis_em_secpes_nr_civis_alimentacao_dinheiro) > 0

    dia_seis_total_inst_form = dia_seis_oficiais_direito_alimentacao + dia_seis_sargentos_direito_alimentacao + dia_seis_pracas_direito_alimentacao
    dia_seis_total_curso_estagio = dia_seis_em_secpes_nr_oficiais_efetivos_curso_estagio + dia_seis_em_secpes_nr_sargentos_efetivos_curso_estagio + dia_seis_em_secpes_nr_pracas_efetivos_curso_estagio + dia_seis_em_secpes_nr_civis_efetivos_curso_estagio

    dia_seis_refeicoes_restante_efetivo_oficiais = dia_seis_em_secpes_nr_oficiais_efetivos_presentes - dia_seis_oficiais_direito_alimentacao - dia_seis_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_seis_refeicoes_restante_efetivo_sargentos = dia_seis_em_secpes_nr_sargentos_efetivos_presentes - dia_seis_sargentos_direito_alimentacao - dia_seis_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_seis_refeicoes_restante_efetivo_pracas = dia_seis_em_secpes_nr_pracas_efetivos_presentes - dia_seis_pracas_direito_alimentacao - dia_seis_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_seis_refeicoes_restante_efetivo_civis = dia_seis_em_secpes_nr_civis_efetivos_presentes - dia_seis_em_secpes_nr_civis_efetivos_curso_estagio
    dia_seis_total_restante_efetivo = dia_seis_refeicoes_restante_efetivo_oficiais + dia_seis_refeicoes_restante_efetivo_sargentos + dia_seis_refeicoes_restante_efetivo_pracas + dia_seis_refeicoes_restante_efetivo_civis

    dia_seis_refeicoes_total_oficiais = dia_seis_refeicoes_restante_efetivo_oficiais + dia_seis_oficiais_direito_alimentacao + dia_seis_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_seis_refeicoes_total_sargentos = dia_seis_refeicoes_restante_efetivo_sargentos + dia_seis_sargentos_direito_alimentacao + dia_seis_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_seis_refeicoes_total_pracas = dia_seis_refeicoes_restante_efetivo_pracas + dia_seis_pracas_direito_alimentacao + dia_seis_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_seis_refeicoes_total_civis = dia_seis_refeicoes_restante_efetivo_civis + dia_seis_em_secpes_nr_civis_efetivos_curso_estagio

    dia_seis_refeicoes_totais_efetivo = dia_seis_refeicoes_total_oficiais + dia_seis_refeicoes_total_sargentos + dia_seis_refeicoes_total_pracas + dia_seis_refeicoes_total_civis

    dia_seis_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_seis_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_seis_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_seis_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_seis_atividade_reduzida_refeicoes_total_oficiais = dia_seis_oficiais_direito_alimentacao + dia_seis_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_seis_atividade_reduzida_refeicoes_total_sargentos = dia_seis_sargentos_direito_alimentacao + dia_seis_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_seis_atividade_reduzida_refeicoes_total_pracas = dia_seis_pracas_direito_alimentacao + dia_seis_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_seis_atividade_reduzida_refeicoes_total_civis = dia_seis_em_secpes_nr_civis_efetivos_curso_estagio

    dia_seis_atividade_reduzida_refeicoes_totais_efetivo = dia_seis_atividade_reduzida_refeicoes_total_oficiais + dia_seis_atividade_reduzida_refeicoes_total_sargentos + dia_seis_atividade_reduzida_refeicoes_total_pracas + dia_seis_atividade_reduzida_refeicoes_total_civis

    dia_sete_oficiais_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_sete_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_sete_sargentos_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_sete_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_sete_pracas_direito_alimentacao = PessoaVinculadaGestaoContratual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        Q(data_incorporacao__gt=dia_sete_data - relativedelta(years=1))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_sete_em_secpes_nr_oficiais_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_sete_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_sete_em_secpes_nr_sargentos_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_sete_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_sete_em_secpes_nr_pracas_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_sete_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_sete_em_secpes_nr_civis_efetivos_curso_estagio = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
        &
        Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        (~Q(user__pessoa_vinculada_gestao_contratual__data_incorporacao__gt=dia_sete_data - relativedelta(years=1)))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    ).count()

    dia_sete_em_secpes_nr_oficiais_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_sete_em_secpes_nr_oficiais_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_sete_em_secpes_nr_sargentos_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_sete_em_secpes_nr_sargentos_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_sete_em_secpes_nr_pracas_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_sete_em_secpes_nr_pracas_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_sete_em_secpes_nr_civis_efetivos_presentes_total = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )))).count()

    dia_sete_em_secpes_nr_civis_efetivos_presentes = ((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
        &
        Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="False")
    )).difference((PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil")
        &
        (Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=dia_sete)
         &
         Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(user__pessoa_vinculada_situacao_diaria_individual__anulado=False))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente"))
    )).exclude(Q(user__pessoa_vinculada_alimentacao_dinheiro__estado="True")))).count()

    dia_sete_em_secpes_nr_oficiais_alimentacao_dinheiro = dia_sete_em_secpes_nr_oficiais_efetivos_presentes_total - dia_sete_em_secpes_nr_oficiais_efetivos_presentes

    dia_sete_em_secpes_nr_sargentos_alimentacao_dinheiro = dia_sete_em_secpes_nr_sargentos_efetivos_presentes_total - dia_sete_em_secpes_nr_sargentos_efetivos_presentes

    dia_sete_em_secpes_nr_pracas_alimentacao_dinheiro = dia_sete_em_secpes_nr_pracas_efetivos_presentes_total - dia_sete_em_secpes_nr_pracas_efetivos_presentes

    dia_sete_em_secpes_nr_civis_alimentacao_dinheiro = dia_sete_em_secpes_nr_civis_efetivos_presentes_total - dia_sete_em_secpes_nr_civis_efetivos_presentes

    dia_sete_em_secpes_nr_total_alimentacao_dinheiro = (
                                                             dia_sete_em_secpes_nr_oficiais_alimentacao_dinheiro + dia_sete_em_secpes_nr_sargentos_alimentacao_dinheiro + dia_sete_em_secpes_nr_pracas_alimentacao_dinheiro + dia_sete_em_secpes_nr_civis_alimentacao_dinheiro) > 0

    dia_sete_total_inst_form = dia_sete_oficiais_direito_alimentacao + dia_sete_sargentos_direito_alimentacao + dia_sete_pracas_direito_alimentacao
    dia_sete_total_curso_estagio = dia_sete_em_secpes_nr_oficiais_efetivos_curso_estagio + dia_sete_em_secpes_nr_sargentos_efetivos_curso_estagio + dia_sete_em_secpes_nr_pracas_efetivos_curso_estagio + dia_sete_em_secpes_nr_civis_efetivos_curso_estagio

    dia_sete_refeicoes_restante_efetivo_oficiais = dia_sete_em_secpes_nr_oficiais_efetivos_presentes - dia_sete_oficiais_direito_alimentacao - dia_sete_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_sete_refeicoes_restante_efetivo_sargentos = dia_sete_em_secpes_nr_sargentos_efetivos_presentes - dia_sete_sargentos_direito_alimentacao - dia_sete_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_sete_refeicoes_restante_efetivo_pracas = dia_sete_em_secpes_nr_pracas_efetivos_presentes - dia_sete_pracas_direito_alimentacao - dia_sete_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_sete_refeicoes_restante_efetivo_civis = dia_sete_em_secpes_nr_civis_efetivos_presentes - dia_sete_em_secpes_nr_civis_efetivos_curso_estagio
    dia_sete_total_restante_efetivo = dia_sete_refeicoes_restante_efetivo_oficiais + dia_sete_refeicoes_restante_efetivo_sargentos + dia_sete_refeicoes_restante_efetivo_pracas + dia_sete_refeicoes_restante_efetivo_civis

    dia_sete_refeicoes_total_oficiais = dia_sete_refeicoes_restante_efetivo_oficiais + dia_sete_oficiais_direito_alimentacao + dia_sete_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_sete_refeicoes_total_sargentos = dia_sete_refeicoes_restante_efetivo_sargentos + dia_sete_sargentos_direito_alimentacao + dia_sete_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_sete_refeicoes_total_pracas = dia_sete_refeicoes_restante_efetivo_pracas + dia_sete_pracas_direito_alimentacao + dia_sete_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_sete_refeicoes_total_civis = dia_sete_refeicoes_restante_efetivo_civis + dia_sete_em_secpes_nr_civis_efetivos_curso_estagio

    dia_sete_refeicoes_totais_efetivo = dia_sete_refeicoes_total_oficiais + dia_sete_refeicoes_total_sargentos + dia_sete_refeicoes_total_pracas + dia_sete_refeicoes_total_civis

    dia_sete_atividade_reduzida_refeicoes_restante_efetivo_oficiais = 0
    dia_sete_atividade_reduzida_refeicoes_restante_efetivo_sargentos = 0
    dia_sete_atividade_reduzida_refeicoes_restante_efetivo_pracas = 0
    dia_sete_atividade_reduzida_refeicoes_restante_efetivo_civis = 0

    dia_sete_atividade_reduzida_refeicoes_total_oficiais = dia_sete_oficiais_direito_alimentacao + dia_sete_em_secpes_nr_oficiais_efetivos_curso_estagio
    dia_sete_atividade_reduzida_refeicoes_total_sargentos = dia_sete_sargentos_direito_alimentacao + dia_sete_em_secpes_nr_sargentos_efetivos_curso_estagio
    dia_sete_atividade_reduzida_refeicoes_total_pracas = dia_sete_pracas_direito_alimentacao + dia_sete_em_secpes_nr_pracas_efetivos_curso_estagio
    dia_sete_atividade_reduzida_refeicoes_total_civis = dia_sete_em_secpes_nr_civis_efetivos_curso_estagio

    dia_sete_atividade_reduzida_refeicoes_totais_efetivo = dia_sete_atividade_reduzida_refeicoes_total_oficiais + dia_sete_atividade_reduzida_refeicoes_total_sargentos + dia_sete_atividade_reduzida_refeicoes_total_pracas + dia_sete_atividade_reduzida_refeicoes_total_civis

    dia_um_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_um)
        &
        Q(data_hora_fim__gt=dia_um)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_um = dia_um_efetivos_diligencia.count()

    dia_dois_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_dois)
        &
        Q(data_hora_fim__gt=dia_dois)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_dois = dia_dois_efetivos_diligencia.count()

    dia_tres_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_tres)
        &
        Q(data_hora_fim__gt=dia_tres)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_tres = dia_tres_efetivos_diligencia.count()

    dia_quatro_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_quatro)
        &
        Q(data_hora_fim__gt=dia_quatro)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_quatro = dia_quatro_efetivos_diligencia.count()

    dia_cinco_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_cinco)
        &
        Q(data_hora_fim__gt=dia_cinco)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_cinco = dia_cinco_efetivos_diligencia.count()

    dia_seis_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_seis)
        &
        Q(data_hora_fim__gt=dia_seis)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_seis = dia_seis_efetivos_diligencia.count()

    dia_sete_efetivos_diligencia = PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        ((Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))
        &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"))
        &
        (Q(situacao_diaria__situacao="Diligência"))
        &
        Q(data_hora_inicio__lte=dia_sete)
        &
        Q(data_hora_fim__gt=dia_sete)
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    nr_efetivos_diligencia_dia_sete = dia_sete_efetivos_diligencia.count()

    semana = get_object_or_404(ControloSemanasSubunidades, subunidade__abreviatura="CCS")
    form = ControloSemanasSubunidadesCCSForm(request.POST or None, request.FILES or None, instance=semana)
    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, '')
        return HttpResponseRedirect(reverse("em_secpes_alimentacao_pedido"))

    context = {
        'semana_atual': semana_atual,
        'semana': semana,
        'form': form,
        'dia_um_efetivos_diligencia': dia_um_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_um': nr_efetivos_diligencia_dia_um,
        'dia_dois_efetivos_diligencia': dia_dois_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_dois': nr_efetivos_diligencia_dia_dois,
        'dia_tres_efetivos_diligencia': dia_tres_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_tres': nr_efetivos_diligencia_dia_tres,
        'dia_quatro_efetivos_diligencia': dia_quatro_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_quatro': nr_efetivos_diligencia_dia_quatro,
        'dia_cinco_efetivos_diligencia': dia_cinco_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_cinco': nr_efetivos_diligencia_dia_cinco,
        'dia_seis_efetivos_diligencia': dia_seis_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_seis': nr_efetivos_diligencia_dia_seis,
        'dia_sete_efetivos_diligencia': dia_sete_efetivos_diligencia,
        'nr_efetivos_diligencia_dia_sete': nr_efetivos_diligencia_dia_sete,

        'data_convertida': data_convertida,
        'atividade_reduzida_um': atividade_reduzida_um,
        'atividade_reduzida_dois': atividade_reduzida_dois,
        'atividade_reduzida_tres': atividade_reduzida_tres,
        'atividade_reduzida_quatro': atividade_reduzida_quatro,
        'atividade_reduzida_cinco': atividade_reduzida_cinco,
        'atividade_reduzida_seis': atividade_reduzida_seis,
        'atividade_reduzida_sete': atividade_reduzida_sete,

        'dia_um': dia_um,
        'dia_dois': dia_dois,
        'dia_tres': dia_tres,
        'dia_quatro': dia_quatro,
        'dia_cinco': dia_cinco,
        'dia_seis': dia_seis,
        'dia_sete': dia_sete,

        'dia_um_data': dia_um_data,
        'dia_dois_data': dia_dois_data,
        'dia_tres_data': dia_tres_data,
        'dia_quatro_data': dia_quatro_data,
        'dia_cinco_data': dia_cinco_data,
        'dia_seis_data': dia_seis_data,
        'dia_sete_data': dia_sete_data,

        'dia_um_oficiais_direito_alimentacao': dia_um_oficiais_direito_alimentacao,
        'dia_um_sargentos_direito_alimentacao': dia_um_sargentos_direito_alimentacao,
        'dia_um_pracas_direito_alimentacao': dia_um_pracas_direito_alimentacao,
        'dia_um_total_inst_form': dia_um_total_inst_form,

        'dia_um_em_secpes_nr_oficiais_efetivos_curso_estagio': dia_um_em_secpes_nr_oficiais_efetivos_curso_estagio,
        'dia_um_em_secpes_nr_sargentos_efetivos_curso_estagio': dia_um_em_secpes_nr_sargentos_efetivos_curso_estagio,
        'dia_um_em_secpes_nr_pracas_efetivos_curso_estagio': dia_um_em_secpes_nr_pracas_efetivos_curso_estagio,
        'dia_um_em_secpes_nr_civis_efetivos_curso_estagio': dia_um_em_secpes_nr_civis_efetivos_curso_estagio,
        'dia_um_total_curso_estagio': dia_um_total_curso_estagio,

        'dia_um_refeicoes_restante_efetivo_oficiais': dia_um_refeicoes_restante_efetivo_oficiais,
        'dia_um_refeicoes_restante_efetivo_sargentos': dia_um_refeicoes_restante_efetivo_sargentos,
        'dia_um_refeicoes_restante_efetivo_pracas': dia_um_refeicoes_restante_efetivo_pracas,
        'dia_um_refeicoes_restante_efetivo_civis': dia_um_refeicoes_restante_efetivo_civis,
        'dia_um_total_restante_efetivo': dia_um_total_restante_efetivo,

        'dia_um_refeicoes_total_oficiais': dia_um_refeicoes_total_oficiais,
        'dia_um_refeicoes_total_sargentos': dia_um_refeicoes_total_sargentos,
        'dia_um_refeicoes_total_pracas': dia_um_refeicoes_total_pracas,
        'dia_um_refeicoes_total_civis': dia_um_refeicoes_total_civis,

        'dia_um_refeicoes_totais_efetivo': dia_um_refeicoes_totais_efetivo,

        'dia_um_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_um_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_um_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_um_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_um_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_um_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_um_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_um_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_um_atividade_reduzida_refeicoes_total_oficiais': dia_um_atividade_reduzida_refeicoes_total_oficiais,
        'dia_um_atividade_reduzida_refeicoes_total_sargentos': dia_um_atividade_reduzida_refeicoes_total_sargentos,
        'dia_um_atividade_reduzida_refeicoes_total_pracas': dia_um_atividade_reduzida_refeicoes_total_pracas,
        'dia_um_atividade_reduzida_refeicoes_total_civis': dia_um_atividade_reduzida_refeicoes_total_civis,

        'dia_um_atividade_reduzida_refeicoes_totais_efetivo': dia_um_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_dois_oficiais_direito_alimentacao': dia_dois_oficiais_direito_alimentacao,
        'dia_dois_sargentos_direito_alimentacao': dia_dois_sargentos_direito_alimentacao,
        'dia_dois_pracas_direito_alimentacao': dia_dois_pracas_direito_alimentacao,
        'dia_dois_total_inst_form': dia_dois_total_inst_form,

        'dia_dois_em_secpes_nr_oficiais_efetivos_curso_estagio': dia_dois_em_secpes_nr_oficiais_efetivos_curso_estagio,
        'dia_dois_em_secpes_nr_sargentos_efetivos_curso_estagio': dia_dois_em_secpes_nr_sargentos_efetivos_curso_estagio,
        'dia_dois_em_secpes_nr_pracas_efetivos_curso_estagio': dia_dois_em_secpes_nr_pracas_efetivos_curso_estagio,
        'dia_dois_em_secpes_nr_civis_efetivos_curso_estagio': dia_dois_em_secpes_nr_civis_efetivos_curso_estagio,
        'dia_dois_total_curso_estagio': dia_dois_total_curso_estagio,

        'dia_dois_refeicoes_restante_efetivo_oficiais': dia_dois_refeicoes_restante_efetivo_oficiais,
        'dia_dois_refeicoes_restante_efetivo_sargentos': dia_dois_refeicoes_restante_efetivo_sargentos,
        'dia_dois_refeicoes_restante_efetivo_pracas': dia_dois_refeicoes_restante_efetivo_pracas,
        'dia_dois_refeicoes_restante_efetivo_civis': dia_dois_refeicoes_restante_efetivo_civis,
        'dia_dois_total_restante_efetivo': dia_dois_total_restante_efetivo,

        'dia_dois_refeicoes_total_oficiais': dia_dois_refeicoes_total_oficiais,
        'dia_dois_refeicoes_total_sargentos': dia_dois_refeicoes_total_sargentos,
        'dia_dois_refeicoes_total_pracas': dia_dois_refeicoes_total_pracas,
        'dia_dois_refeicoes_total_civis': dia_dois_refeicoes_total_civis,

        'dia_dois_refeicoes_totais_efetivo': dia_dois_refeicoes_totais_efetivo,

        'dia_dois_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_dois_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_dois_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_dois_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_dois_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_dois_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_dois_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_dois_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_dois_atividade_reduzida_refeicoes_total_oficiais': dia_dois_atividade_reduzida_refeicoes_total_oficiais,
        'dia_dois_atividade_reduzida_refeicoes_total_sargentos': dia_dois_atividade_reduzida_refeicoes_total_sargentos,
        'dia_dois_atividade_reduzida_refeicoes_total_pracas': dia_dois_atividade_reduzida_refeicoes_total_pracas,
        'dia_dois_atividade_reduzida_refeicoes_total_civis': dia_dois_atividade_reduzida_refeicoes_total_civis,

        'dia_dois_atividade_reduzida_refeicoes_totais_efetivo': dia_dois_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_tres_oficiais_direito_alimentacao': dia_tres_oficiais_direito_alimentacao,
        'dia_tres_sargentos_direito_alimentacao': dia_tres_sargentos_direito_alimentacao,
        'dia_tres_pracas_direito_alimentacao': dia_tres_pracas_direito_alimentacao,
        'dia_tres_total_inst_form': dia_tres_total_inst_form,

        'dia_tres_em_secpes_nr_oficiais_efetivos_curso_estagio': dia_tres_em_secpes_nr_oficiais_efetivos_curso_estagio,
        'dia_tres_em_secpes_nr_sargentos_efetivos_curso_estagio': dia_tres_em_secpes_nr_sargentos_efetivos_curso_estagio,
        'dia_tres_em_secpes_nr_pracas_efetivos_curso_estagio': dia_tres_em_secpes_nr_pracas_efetivos_curso_estagio,
        'dia_tres_em_secpes_nr_civis_efetivos_curso_estagio': dia_tres_em_secpes_nr_civis_efetivos_curso_estagio,
        'dia_tres_total_curso_estagio': dia_tres_total_curso_estagio,

        'dia_tres_refeicoes_restante_efetivo_oficiais': dia_tres_refeicoes_restante_efetivo_oficiais,
        'dia_tres_refeicoes_restante_efetivo_sargentos': dia_tres_refeicoes_restante_efetivo_sargentos,
        'dia_tres_refeicoes_restante_efetivo_pracas': dia_tres_refeicoes_restante_efetivo_pracas,
        'dia_tres_refeicoes_restante_efetivo_civis': dia_tres_refeicoes_restante_efetivo_civis,
        'dia_tres_total_restante_efetivo': dia_tres_total_restante_efetivo,

        'dia_tres_refeicoes_total_oficiais': dia_tres_refeicoes_total_oficiais,
        'dia_tres_refeicoes_total_sargentos': dia_tres_refeicoes_total_sargentos,
        'dia_tres_refeicoes_total_pracas': dia_tres_refeicoes_total_pracas,
        'dia_tres_refeicoes_total_civis': dia_tres_refeicoes_total_civis,

        'dia_tres_refeicoes_totais_efetivo': dia_tres_refeicoes_totais_efetivo,

        'dia_tres_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_tres_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_tres_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_tres_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_tres_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_tres_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_tres_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_tres_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_tres_atividade_reduzida_refeicoes_total_oficiais': dia_tres_atividade_reduzida_refeicoes_total_oficiais,
        'dia_tres_atividade_reduzida_refeicoes_total_sargentos': dia_tres_atividade_reduzida_refeicoes_total_sargentos,
        'dia_tres_atividade_reduzida_refeicoes_total_pracas': dia_tres_atividade_reduzida_refeicoes_total_pracas,
        'dia_tres_atividade_reduzida_refeicoes_total_civis': dia_tres_atividade_reduzida_refeicoes_total_civis,

        'dia_tres_atividade_reduzida_refeicoes_totais_efetivo': dia_tres_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_quatro_oficiais_direito_alimentacao': dia_quatro_oficiais_direito_alimentacao,
        'dia_quatro_sargentos_direito_alimentacao': dia_quatro_sargentos_direito_alimentacao,
        'dia_quatro_pracas_direito_alimentacao': dia_quatro_pracas_direito_alimentacao,
        'dia_quatro_total_inst_form': dia_quatro_total_inst_form,

        'dia_quatro_em_secpes_nr_oficiais_efetivos_curso_estagio': dia_quatro_em_secpes_nr_oficiais_efetivos_curso_estagio,
        'dia_quatro_em_secpes_nr_sargentos_efetivos_curso_estagio': dia_quatro_em_secpes_nr_sargentos_efetivos_curso_estagio,
        'dia_quatro_em_secpes_nr_pracas_efetivos_curso_estagio': dia_quatro_em_secpes_nr_pracas_efetivos_curso_estagio,
        'dia_quatro_em_secpes_nr_civis_efetivos_curso_estagio': dia_quatro_em_secpes_nr_civis_efetivos_curso_estagio,
        'dia_quatro_total_curso_estagio': dia_quatro_total_curso_estagio,

        'dia_quatro_refeicoes_restante_efetivo_oficiais': dia_quatro_refeicoes_restante_efetivo_oficiais,
        'dia_quatro_refeicoes_restante_efetivo_sargentos': dia_quatro_refeicoes_restante_efetivo_sargentos,
        'dia_quatro_refeicoes_restante_efetivo_pracas': dia_quatro_refeicoes_restante_efetivo_pracas,
        'dia_quatro_refeicoes_restante_efetivo_civis': dia_quatro_refeicoes_restante_efetivo_civis,
        'dia_quatro_total_restante_efetivo': dia_quatro_total_restante_efetivo,

        'dia_quatro_refeicoes_total_oficiais': dia_quatro_refeicoes_total_oficiais,
        'dia_quatro_refeicoes_total_sargentos': dia_quatro_refeicoes_total_sargentos,
        'dia_quatro_refeicoes_total_pracas': dia_quatro_refeicoes_total_pracas,
        'dia_quatro_refeicoes_total_civis': dia_quatro_refeicoes_total_civis,

        'dia_quatro_refeicoes_totais_efetivo': dia_quatro_refeicoes_totais_efetivo,

        'dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_quatro_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_quatro_atividade_reduzida_refeicoes_total_oficiais': dia_quatro_atividade_reduzida_refeicoes_total_oficiais,
        'dia_quatro_atividade_reduzida_refeicoes_total_sargentos': dia_quatro_atividade_reduzida_refeicoes_total_sargentos,
        'dia_quatro_atividade_reduzida_refeicoes_total_pracas': dia_quatro_atividade_reduzida_refeicoes_total_pracas,
        'dia_quatro_atividade_reduzida_refeicoes_total_civis': dia_quatro_atividade_reduzida_refeicoes_total_civis,

        'dia_quatro_atividade_reduzida_refeicoes_totais_efetivo': dia_quatro_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_cinco_oficiais_direito_alimentacao': dia_cinco_oficiais_direito_alimentacao,
        'dia_cinco_sargentos_direito_alimentacao': dia_cinco_sargentos_direito_alimentacao,
        'dia_cinco_pracas_direito_alimentacao': dia_cinco_pracas_direito_alimentacao,
        'dia_cinco_total_inst_form': dia_cinco_total_inst_form,

        'dia_cinco_em_secpes_nr_oficiais_efetivos_curso_estagio': dia_cinco_em_secpes_nr_oficiais_efetivos_curso_estagio,
        'dia_cinco_em_secpes_nr_sargentos_efetivos_curso_estagio': dia_cinco_em_secpes_nr_sargentos_efetivos_curso_estagio,
        'dia_cinco_em_secpes_nr_pracas_efetivos_curso_estagio': dia_cinco_em_secpes_nr_pracas_efetivos_curso_estagio,
        'dia_cinco_em_secpes_nr_civis_efetivos_curso_estagio': dia_cinco_em_secpes_nr_civis_efetivos_curso_estagio,
        'dia_cinco_total_curso_estagio': dia_cinco_total_curso_estagio,

        'dia_cinco_refeicoes_restante_efetivo_oficiais': dia_cinco_refeicoes_restante_efetivo_oficiais,
        'dia_cinco_refeicoes_restante_efetivo_sargentos': dia_cinco_refeicoes_restante_efetivo_sargentos,
        'dia_cinco_refeicoes_restante_efetivo_pracas': dia_cinco_refeicoes_restante_efetivo_pracas,
        'dia_cinco_refeicoes_restante_efetivo_civis': dia_cinco_refeicoes_restante_efetivo_civis,
        'dia_cinco_total_restante_efetivo': dia_cinco_total_restante_efetivo,

        'dia_cinco_refeicoes_total_oficiais': dia_cinco_refeicoes_total_oficiais,
        'dia_cinco_refeicoes_total_sargentos': dia_cinco_refeicoes_total_sargentos,
        'dia_cinco_refeicoes_total_pracas': dia_cinco_refeicoes_total_pracas,
        'dia_cinco_refeicoes_total_civis': dia_cinco_refeicoes_total_civis,

        'dia_cinco_refeicoes_totais_efetivo': dia_cinco_refeicoes_totais_efetivo,

        'dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_cinco_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_cinco_atividade_reduzida_refeicoes_total_oficiais': dia_cinco_atividade_reduzida_refeicoes_total_oficiais,
        'dia_cinco_atividade_reduzida_refeicoes_total_sargentos': dia_cinco_atividade_reduzida_refeicoes_total_sargentos,
        'dia_cinco_atividade_reduzida_refeicoes_total_pracas': dia_cinco_atividade_reduzida_refeicoes_total_pracas,
        'dia_cinco_atividade_reduzida_refeicoes_total_civis': dia_cinco_atividade_reduzida_refeicoes_total_civis,

        'dia_cinco_atividade_reduzida_refeicoes_totais_efetivo': dia_cinco_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_seis_oficiais_direito_alimentacao': dia_seis_oficiais_direito_alimentacao,
        'dia_seis_sargentos_direito_alimentacao': dia_seis_sargentos_direito_alimentacao,
        'dia_seis_pracas_direito_alimentacao': dia_seis_pracas_direito_alimentacao,
        'dia_seis_total_inst_form': dia_seis_total_inst_form,

        'dia_seis_em_secpes_nr_oficiais_efetivos_curso_estagio': dia_seis_em_secpes_nr_oficiais_efetivos_curso_estagio,
        'dia_seis_em_secpes_nr_sargentos_efetivos_curso_estagio': dia_seis_em_secpes_nr_sargentos_efetivos_curso_estagio,
        'dia_seis_em_secpes_nr_pracas_efetivos_curso_estagio': dia_seis_em_secpes_nr_pracas_efetivos_curso_estagio,
        'dia_seis_em_secpes_nr_civis_efetivos_curso_estagio': dia_seis_em_secpes_nr_civis_efetivos_curso_estagio,
        'dia_seis_total_curso_estagio': dia_seis_total_curso_estagio,

        'dia_seis_refeicoes_restante_efetivo_oficiais': dia_seis_refeicoes_restante_efetivo_oficiais,
        'dia_seis_refeicoes_restante_efetivo_sargentos': dia_seis_refeicoes_restante_efetivo_sargentos,
        'dia_seis_refeicoes_restante_efetivo_pracas': dia_seis_refeicoes_restante_efetivo_pracas,
        'dia_seis_refeicoes_restante_efetivo_civis': dia_seis_refeicoes_restante_efetivo_civis,
        'dia_seis_total_restante_efetivo': dia_seis_total_restante_efetivo,

        'dia_seis_refeicoes_total_oficiais': dia_seis_refeicoes_total_oficiais,
        'dia_seis_refeicoes_total_sargentos': dia_seis_refeicoes_total_sargentos,
        'dia_seis_refeicoes_total_pracas': dia_seis_refeicoes_total_pracas,
        'dia_seis_refeicoes_total_civis': dia_seis_refeicoes_total_civis,

        'dia_seis_refeicoes_totais_efetivo': dia_seis_refeicoes_totais_efetivo,

        'dia_seis_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_seis_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_seis_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_seis_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_seis_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_seis_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_seis_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_seis_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_seis_atividade_reduzida_refeicoes_total_oficiais': dia_seis_atividade_reduzida_refeicoes_total_oficiais,
        'dia_seis_atividade_reduzida_refeicoes_total_sargentos': dia_seis_atividade_reduzida_refeicoes_total_sargentos,
        'dia_seis_atividade_reduzida_refeicoes_total_pracas': dia_seis_atividade_reduzida_refeicoes_total_pracas,
        'dia_seis_atividade_reduzida_refeicoes_total_civis': dia_seis_atividade_reduzida_refeicoes_total_civis,

        'dia_seis_atividade_reduzida_refeicoes_totais_efetivo': dia_seis_atividade_reduzida_refeicoes_totais_efetivo,

        'dia_sete_oficiais_direito_alimentacao': dia_sete_oficiais_direito_alimentacao,
        'dia_sete_sargentos_direito_alimentacao': dia_sete_sargentos_direito_alimentacao,
        'dia_sete_pracas_direito_alimentacao': dia_sete_pracas_direito_alimentacao,
        'dia_sete_total_inst_form': dia_sete_total_inst_form,

        'dia_sete_em_secpes_nr_oficiais_efetivos_curso_estagio': dia_sete_em_secpes_nr_oficiais_efetivos_curso_estagio,
        'dia_sete_em_secpes_nr_sargentos_efetivos_curso_estagio': dia_sete_em_secpes_nr_sargentos_efetivos_curso_estagio,
        'dia_sete_em_secpes_nr_pracas_efetivos_curso_estagio': dia_sete_em_secpes_nr_pracas_efetivos_curso_estagio,
        'dia_sete_em_secpes_nr_civis_efetivos_curso_estagio': dia_sete_em_secpes_nr_civis_efetivos_curso_estagio,
        'dia_sete_total_curso_estagio': dia_sete_total_curso_estagio,

        'dia_sete_refeicoes_restante_efetivo_oficiais': dia_sete_refeicoes_restante_efetivo_oficiais,
        'dia_sete_refeicoes_restante_efetivo_sargentos': dia_sete_refeicoes_restante_efetivo_sargentos,
        'dia_sete_refeicoes_restante_efetivo_pracas': dia_sete_refeicoes_restante_efetivo_pracas,
        'dia_sete_refeicoes_restante_efetivo_civis': dia_sete_refeicoes_restante_efetivo_civis,
        'dia_sete_total_restante_efetivo': dia_sete_total_restante_efetivo,

        'dia_sete_refeicoes_total_oficiais': dia_sete_refeicoes_total_oficiais,
        'dia_sete_refeicoes_total_sargentos': dia_sete_refeicoes_total_sargentos,
        'dia_sete_refeicoes_total_pracas': dia_sete_refeicoes_total_pracas,
        'dia_sete_refeicoes_total_civis': dia_sete_refeicoes_total_civis,

        'dia_sete_refeicoes_totais_efetivo': dia_sete_refeicoes_totais_efetivo,

        'dia_sete_atividade_reduzida_refeicoes_restante_efetivo_oficiais': dia_sete_atividade_reduzida_refeicoes_restante_efetivo_oficiais,
        'dia_sete_atividade_reduzida_refeicoes_restante_efetivo_sargentos': dia_sete_atividade_reduzida_refeicoes_restante_efetivo_sargentos,
        'dia_sete_atividade_reduzida_refeicoes_restante_efetivo_pracas': dia_sete_atividade_reduzida_refeicoes_restante_efetivo_pracas,
        'dia_sete_atividade_reduzida_refeicoes_restante_efetivo_civis': dia_sete_atividade_reduzida_refeicoes_restante_efetivo_civis,

        'dia_sete_atividade_reduzida_refeicoes_total_oficiais': dia_sete_atividade_reduzida_refeicoes_total_oficiais,
        'dia_sete_atividade_reduzida_refeicoes_total_sargentos': dia_sete_atividade_reduzida_refeicoes_total_sargentos,
        'dia_sete_atividade_reduzida_refeicoes_total_pracas': dia_sete_atividade_reduzida_refeicoes_total_pracas,
        'dia_sete_atividade_reduzida_refeicoes_total_civis': dia_sete_atividade_reduzida_refeicoes_total_civis,

        'dia_sete_atividade_reduzida_refeicoes_totais_efetivo': dia_sete_atividade_reduzida_refeicoes_totais_efetivo,

        # Alimentação a Dinheiro

        'dia_um_em_secpes_nr_oficiais_alimentacao_dinheiro': dia_um_em_secpes_nr_oficiais_alimentacao_dinheiro,
        'dia_um_em_secpes_nr_sargentos_alimentacao_dinheiro': dia_um_em_secpes_nr_sargentos_alimentacao_dinheiro,
        'dia_um_em_secpes_nr_pracas_alimentacao_dinheiro': dia_um_em_secpes_nr_pracas_alimentacao_dinheiro,
        'dia_um_em_secpes_nr_civis_alimentacao_dinheiro': dia_um_em_secpes_nr_civis_alimentacao_dinheiro,
        'dia_um_em_secpes_nr_total_alimentacao_dinheiro': dia_um_em_secpes_nr_total_alimentacao_dinheiro,

        'dia_um_em_secpes_nr_pracas_efetivos_presentes': dia_um_em_secpes_nr_pracas_efetivos_presentes,

        'dia_dois_em_secpes_nr_oficiais_alimentacao_dinheiro': dia_dois_em_secpes_nr_oficiais_alimentacao_dinheiro,
        'dia_dois_em_secpes_nr_sargentos_alimentacao_dinheiro': dia_dois_em_secpes_nr_sargentos_alimentacao_dinheiro,
        'dia_dois_em_secpes_nr_pracas_alimentacao_dinheiro': dia_dois_em_secpes_nr_pracas_alimentacao_dinheiro,
        'dia_dois_em_secpes_nr_civis_alimentacao_dinheiro': dia_dois_em_secpes_nr_civis_alimentacao_dinheiro,
        'dia_dois_em_secpes_nr_total_alimentacao_dinheiro': dia_dois_em_secpes_nr_total_alimentacao_dinheiro,

        'dia_dois_em_secpes_nr_pracas_efetivos_presentes': dia_dois_em_secpes_nr_pracas_efetivos_presentes,

        'dia_tres_em_secpes_nr_oficiais_alimentacao_dinheiro': dia_tres_em_secpes_nr_oficiais_alimentacao_dinheiro,
        'dia_tres_em_secpes_nr_sargentos_alimentacao_dinheiro': dia_tres_em_secpes_nr_sargentos_alimentacao_dinheiro,
        'dia_tres_em_secpes_nr_pracas_alimentacao_dinheiro': dia_tres_em_secpes_nr_pracas_alimentacao_dinheiro,
        'dia_tres_em_secpes_nr_civis_alimentacao_dinheiro': dia_tres_em_secpes_nr_civis_alimentacao_dinheiro,
        'dia_tres_em_secpes_nr_total_alimentacao_dinheiro': dia_tres_em_secpes_nr_total_alimentacao_dinheiro,

        'dia_tres_em_secpes_nr_pracas_efetivos_presentes': dia_tres_em_secpes_nr_pracas_efetivos_presentes,

        'dia_quatro_em_secpes_nr_oficiais_alimentacao_dinheiro': dia_quatro_em_secpes_nr_oficiais_alimentacao_dinheiro,
        'dia_quatro_em_secpes_nr_sargentos_alimentacao_dinheiro': dia_quatro_em_secpes_nr_sargentos_alimentacao_dinheiro,
        'dia_quatro_em_secpes_nr_pracas_alimentacao_dinheiro': dia_quatro_em_secpes_nr_pracas_alimentacao_dinheiro,
        'dia_quatro_em_secpes_nr_civis_alimentacao_dinheiro': dia_quatro_em_secpes_nr_civis_alimentacao_dinheiro,
        'dia_quatro_em_secpes_nr_total_alimentacao_dinheiro': dia_quatro_em_secpes_nr_total_alimentacao_dinheiro,

        'dia_quatro_em_secpes_nr_pracas_efetivos_presentes': dia_quatro_em_secpes_nr_pracas_efetivos_presentes,

        'dia_cinco_em_secpes_nr_oficiais_alimentacao_dinheiro': dia_cinco_em_secpes_nr_oficiais_alimentacao_dinheiro,
        'dia_cinco_em_secpes_nr_sargentos_alimentacao_dinheiro': dia_cinco_em_secpes_nr_sargentos_alimentacao_dinheiro,
        'dia_cinco_em_secpes_nr_pracas_alimentacao_dinheiro': dia_cinco_em_secpes_nr_pracas_alimentacao_dinheiro,
        'dia_cinco_em_secpes_nr_civis_alimentacao_dinheiro': dia_cinco_em_secpes_nr_civis_alimentacao_dinheiro,
        'dia_cinco_em_secpes_nr_total_alimentacao_dinheiro': dia_cinco_em_secpes_nr_total_alimentacao_dinheiro,

        'dia_cinco_em_secpes_nr_pracas_efetivos_presentes': dia_cinco_em_secpes_nr_pracas_efetivos_presentes,

        'dia_seis_em_secpes_nr_oficiais_alimentacao_dinheiro': dia_seis_em_secpes_nr_oficiais_alimentacao_dinheiro,
        'dia_seis_em_secpes_nr_sargentos_alimentacao_dinheiro': dia_seis_em_secpes_nr_sargentos_alimentacao_dinheiro,
        'dia_seis_em_secpes_nr_pracas_alimentacao_dinheiro': dia_seis_em_secpes_nr_pracas_alimentacao_dinheiro,
        'dia_seis_em_secpes_nr_civis_alimentacao_dinheiro': dia_seis_em_secpes_nr_civis_alimentacao_dinheiro,
        'dia_seis_em_secpes_nr_total_alimentacao_dinheiro': dia_seis_em_secpes_nr_total_alimentacao_dinheiro,

        'dia_seis_em_secpes_nr_pracas_efetivos_presentes': dia_seis_em_secpes_nr_pracas_efetivos_presentes,

        'dia_sete_em_secpes_nr_oficiais_alimentacao_dinheiro': dia_sete_em_secpes_nr_oficiais_alimentacao_dinheiro,
        'dia_sete_em_secpes_nr_sargentos_alimentacao_dinheiro': dia_sete_em_secpes_nr_sargentos_alimentacao_dinheiro,
        'dia_sete_em_secpes_nr_pracas_alimentacao_dinheiro': dia_sete_em_secpes_nr_pracas_alimentacao_dinheiro,
        'dia_sete_em_secpes_nr_civis_alimentacao_dinheiro': dia_sete_em_secpes_nr_civis_alimentacao_dinheiro,
        'dia_sete_em_secpes_nr_total_alimentacao_dinheiro': dia_sete_em_secpes_nr_total_alimentacao_dinheiro,

        'dia_sete_em_secpes_nr_pracas_efetivos_presentes': dia_sete_em_secpes_nr_pracas_efetivos_presentes,

    }

    return render(request,
                  'gestao/em/secpes/pessoal/alimentacao/pedido/imprimir.html', context)


# ALIMENTAÇÃO DA SUBUNIDADE

# Alimentação
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_alimentacao(request):
    contas_administrativas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=True)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        &
        (
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo")
                |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido")
                |
                Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")
        )
    )

    context = {
        'contas_administrativas': contas_administrativas,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/index.html', context)


# Alimentação - Controlo de Marcações - Semanas - Lista
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas(request):
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(Q(semana__data_fim__gte=timezone.now()))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/lista.html', context)


# Alimentação - Controlo de Marcações - Semanas - Lista Global
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas_global(request):
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.all()
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.all()
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/lista_global.html',
                  context)


# Alimentação - Marcações Semanais - Dia 1
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas_dia_um(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/dias/um.html', context)


# Alimentação - Marcações Semanais - Dia 2
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas_dia_dois(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/dias/dois.html', context)


# Alimentação - Marcações Semanais - Dia 3
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas_dia_tres(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/dias/tres.html', context)


# Alimentação - Marcações Semanais - Dia 4
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas_dia_quatro(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/dias/quatro.html', context)


# Alimentação - Marcações Semanais - Dia 5
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas_dia_cinco(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/dias/cinco.html', context)


# Alimentação - Marcações Semanais - Dia 6
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas_dia_seis(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/dias/seis.html', context)


# Alimentação - Marcações Semanais - Dia 7
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_controlo_marcacoes_semanas_dia_sete(request, pk=None):
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)

    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana_id=pk)
        &
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS")
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    marcacao_semanal_coletiva = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(
        Q(semana_id=pk) & (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")))

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    marcacao_semanal_filter = AlimentacaoMarcacoesDiariasFilter(request.GET, queryset=marcacao_semanal)

    context = {
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,
        "marcacao_semanal_coletiva": marcacao_semanal_coletiva,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,

        "marcacao_semanal_filter": marcacao_semanal_filter,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/dias/sete.html', context)


# ALIMENTAÇÃO INDIVIDUAL DAS PESSOAS DA SUBUNIDADE

# Alimentação - Controlo Semanal
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_controlo_semanal(request, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana__data_fim__gte=timezone.now()) & Q(user_id=user))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_semanal/individual/lista.html', context)


# Alimentação - Controlo Semanal - Global
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_controlo_semanal_global(request, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.all()
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(Q(user_id=user))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_semanal/individual/lista_global.html',
                  context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_controlo_semanal_marcacao(request, pk=None, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)
    marcacao_semanal = AlimentacaoMarcacoesSemanais.objects.filter(semana_id=pk, user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    feriado_data_inicio = AlimentacaoSemanas.objects.filter(id=pk, data_inicio__in=feriados)
    feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_um__in=feriados)
    feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_dois__in=feriados)
    feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_tres__in=feriados)
    feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_quatro__in=feriados)
    feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_cinco__in=feriados)
    feriado_data_fim = AlimentacaoSemanas.objects.filter(id=pk, data_fim__in=feriados)

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    form = AlimentacaoMarcacoesSemanaisForm(request.POST or None, request.FILES or None,
                                            initial={'user': user, 'semana': controlo_semanal.id})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal efetuada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_alimentacao_controlo_semanal_marcacao", kwargs={'pk': pk, 'pkkk': pkkk}))

    context = {
        'user': user,
        "form": form,
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,

        "feriado_data_inicio": feriado_data_inicio,
        "feriado_data_inicio_mais_um": feriado_data_inicio_mais_um,
        "feriado_data_inicio_mais_dois": feriado_data_inicio_mais_dois,
        "feriado_data_inicio_mais_tres": feriado_data_inicio_mais_tres,
        "feriado_data_inicio_mais_quatro": feriado_data_inicio_mais_quatro,
        "feriado_data_inicio_mais_cinco": feriado_data_inicio_mais_cinco,
        "feriado_data_fim": feriado_data_fim,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_semanal/individual/marcacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_controlo_semanal_marcacao_editar(request, pk=None, pkk=None, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    marcacao_semanal = get_object_or_404(AlimentacaoMarcacoesSemanais, id=pkk)

    form = AlimentacaoMarcacoesSemanaisForm(request.POST or None, request.FILES or None, instance=marcacao_semanal)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)

    feriado_data_inicio = AlimentacaoSemanas.objects.filter(id=pk, data_inicio__in=feriados)
    feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_um__in=feriados)
    feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_dois__in=feriados)
    feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_tres__in=feriados)
    feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_quatro__in=feriados)
    feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(id=pk, data_inicio_mais_cinco__in=feriados)
    feriado_data_fim = AlimentacaoSemanas.objects.filter(id=pk, data_fim__in=feriados)

    fim_de_semana_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(data_inicio__week_day=7) | Q(data_inicio__week_day=1))
    fim_de_semana_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_dois__week_day=7) | Q(data_inicio_mais_dois__week_day=1))
    fim_de_semana_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_tres__week_day=7) | Q(data_inicio_mais_tres__week_day=1))
    fim_de_semana_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_quatro__week_day=7) | Q(data_inicio_mais_quatro__week_day=1))
    fim_de_semana_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(
        Q(data_inicio_mais_cinco__week_day=7) | Q(data_inicio_mais_cinco__week_day=1))
    fim_de_semana_data_fim = AlimentacaoSemanas.objects.filter(Q(data_fim__week_day=7) | Q(data_fim__week_day=1))

    if user.id == marcacao_semanal.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal editada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_alimentacao_controlo_semanal_marcacao", kwargs={'pk': pk, 'pkkk': pkkk}))

    context = {
        "user": user,
        "form": form,
        "marcacao_semanal": marcacao_semanal,
        "controlo_semanal": controlo_semanal,

        "feriado_data_inicio": feriado_data_inicio,
        "feriado_data_inicio_mais_um": feriado_data_inicio_mais_um,
        "feriado_data_inicio_mais_dois": feriado_data_inicio_mais_dois,
        "feriado_data_inicio_mais_tres": feriado_data_inicio_mais_tres,
        "feriado_data_inicio_mais_quatro": feriado_data_inicio_mais_quatro,
        "feriado_data_inicio_mais_cinco": feriado_data_inicio_mais_cinco,
        "feriado_data_fim": feriado_data_fim,

        "fim_de_semana_data_inicio": fim_de_semana_data_inicio,
        "fim_de_semana_data_inicio_mais_um": fim_de_semana_data_inicio_mais_um,
        "fim_de_semana_data_inicio_mais_dois": fim_de_semana_data_inicio_mais_dois,
        "fim_de_semana_data_inicio_mais_tres": fim_de_semana_data_inicio_mais_tres,
        "fim_de_semana_data_inicio_mais_quatro": fim_de_semana_data_inicio_mais_quatro,
        "fim_de_semana_data_inicio_mais_cinco": fim_de_semana_data_inicio_mais_cinco,
        "fim_de_semana_data_fim": fim_de_semana_data_fim,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_semanal/individual/marcacao_editar.html',
                  context)


# MARCAÇÃO COLETIVA DE REFEIÇÕES - CONTA ADMINISTRATIVA

# Alimentação - Controlo Semanal - Coletivo
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_controlo_semanal_coletivo(request, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.filter(Q(data_fim__gte=timezone.now()))
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(
        Q(semana__data_fim__gte=timezone.now()) & Q(user_id=user))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_semanal/coletivo/lista.html', context)


# Alimentação - Controlo Semanal - Coletivo - Global
@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_controlo_semanal_coletivo_global(request, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal_global = AlimentacaoSemanas.objects.all()
    controlo_semanal = AlimentacaoSemanas.objects.all()
    marcacoes_semanais = AlimentacaoMarcacoesSemanais.objects.filter(Q(user_id=user))
    marcacoes_semanais_global = AlimentacaoMarcacoesSemanais.objects.all()

    context = {
        'user': user,
        'controlo_semanal': controlo_semanal,
        'controlo_semanal_global': controlo_semanal_global,
        'marcacoes_semanais': marcacoes_semanais,
        'marcacoes_semanais_global': marcacoes_semanais_global,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_semanal/coletivo/lista_global.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_controlo_semanal_coletivo_marcacao(request, pk=None, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    semana_ativa = AlimentacaoSemanas.objects.filter(id=pk, ativa=True)
    marcacao_semanal = AlimentacaoMarcacoesSemanaisColetivas.objects.filter(semana_id=pk, user_id=user)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)
    fim_de_semana_ou_feriado_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio__in=feriados) | Q(data_inicio__week_day=1) | Q(data_inicio__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_um__in=feriados) | Q(data_inicio__week_day=1) | Q(data_inicio__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(Q(id=pk) & (
            Q(data_inicio_mais_dois__in=feriados) | Q(data_inicio_mais_dois__week_day=1) | Q(
        data_inicio_mais_dois__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(Q(id=pk) & (
            Q(data_inicio_mais_tres__in=feriados) | Q(data_inicio_mais_tres__week_day=1) | Q(
        data_inicio_mais_tres__week_day=2)))
    fim_de_semana_ou_feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(Q(id=pk) & (
            Q(data_inicio_mais_quatro__in=feriados) | Q(data_inicio_mais_quatro__week_day=5) | Q(
        data_inicio_mais_quatro__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(Q(id=pk) & (
            Q(data_inicio_mais_cinco__in=feriados) | Q(data_inicio_mais_cinco__week_day=1) | Q(
        data_inicio_mais_cinco__week_day=7)))
    fim_de_semana_ou_feriado_data_fim = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_fim__in=feriados) | Q(data_fim__week_day=1) | Q(data_fim__week_day=7)))

    form = AlimentacaoMarcacoesSemanaisColetivasForm(request.POST or None, request.FILES or None,
                                                     initial={'user': user, 'semana': controlo_semanal.id})

    if form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal coletiva efetuada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_alimentacao_controlo_semanal_coletivo_marcacao", kwargs={'pk': pk, 'pkkk': pkkk}))

    context = {
        'user': user,
        "form": form,
        "controlo_semanal": controlo_semanal,
        "semana_ativa": semana_ativa,
        "marcacao_semanal": marcacao_semanal,

        "fim_de_semana_ou_feriado_data_inicio": fim_de_semana_ou_feriado_data_inicio,
        "fim_de_semana_ou_feriado_data_inicio_mais_um": fim_de_semana_ou_feriado_data_inicio_mais_um,
        "fim_de_semana_ou_feriado_data_inicio_mais_dois": fim_de_semana_ou_feriado_data_inicio_mais_dois,
        "fim_de_semana_ou_feriado_data_inicio_mais_tres": fim_de_semana_ou_feriado_data_inicio_mais_tres,
        "fim_de_semana_ou_feriado_data_inicio_mais_quatro": fim_de_semana_ou_feriado_data_inicio_mais_quatro,
        "fim_de_semana_ou_feriado_data_inicio_mais_cinco": fim_de_semana_ou_feriado_data_inicio_mais_cinco,
        "fim_de_semana_ou_feriado_data_fim": fim_de_semana_ou_feriado_data_fim,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_semanal/coletivo/marcacao.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_controlo_semanal_coletivo_marcacao_editar(request, pk=None, pkk=None, pkkk=None):
    user = get_object_or_404(User, id=pkkk)
    controlo_semanal = get_object_or_404(AlimentacaoSemanas, id=pk)
    marcacao_semanal = get_object_or_404(AlimentacaoMarcacoesSemanaisColetivas, id=pkk)
    form = AlimentacaoMarcacoesSemanaisColetivasForm(request.POST or None, request.FILES or None,
                                                     instance=marcacao_semanal)

    feriados = FeriadosGlobal.objects.values_list('data', flat=True)
    fim_de_semana_ou_feriado_data_inicio = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio__in=feriados) | Q(data_inicio__week_day=1) | Q(data_inicio__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_um = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_inicio_mais_um__in=feriados) | Q(data_inicio__week_day=1) | Q(data_inicio__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_dois = AlimentacaoSemanas.objects.filter(Q(id=pk) & (
            Q(data_inicio_mais_dois__in=feriados) | Q(data_inicio_mais_dois__week_day=1) | Q(
        data_inicio_mais_dois__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_tres = AlimentacaoSemanas.objects.filter(Q(id=pk) & (
            Q(data_inicio_mais_tres__in=feriados) | Q(data_inicio_mais_tres__week_day=1) | Q(
        data_inicio_mais_tres__week_day=2)))
    fim_de_semana_ou_feriado_data_inicio_mais_quatro = AlimentacaoSemanas.objects.filter(Q(id=pk) & (
            Q(data_inicio_mais_quatro__in=feriados) | Q(data_inicio_mais_quatro__week_day=5) | Q(
        data_inicio_mais_quatro__week_day=7)))
    fim_de_semana_ou_feriado_data_inicio_mais_cinco = AlimentacaoSemanas.objects.filter(Q(id=pk) & (
            Q(data_inicio_mais_cinco__in=feriados) | Q(data_inicio_mais_cinco__week_day=1) | Q(
        data_inicio_mais_cinco__week_day=7)))
    fim_de_semana_ou_feriado_data_fim = AlimentacaoSemanas.objects.filter(
        Q(id=pk) & (Q(data_fim__in=feriados) | Q(data_fim__week_day=1) | Q(data_fim__week_day=7)))

    if user.id == marcacao_semanal.user_id and form.is_valid():
        instance = form.save(commit=False)
        instance.save()
        messages.success(request, 'Marcação semanal editada com sucesso!')
        return HttpResponseRedirect(
            reverse("em_secpes_alimentacao_controlo_semanal_coletivo_marcacao", kwargs={'pk': pk, 'pkkk': pkkk}))

    context = {
        "user": user,
        "form": form,
        "marcacao_semanal": marcacao_semanal,
        "controlo_semanal": controlo_semanal,

        "fim_de_semana_ou_feriado_data_inicio": fim_de_semana_ou_feriado_data_inicio,
        "fim_de_semana_ou_feriado_data_inicio_mais_um": fim_de_semana_ou_feriado_data_inicio_mais_um,
        "fim_de_semana_ou_feriado_data_inicio_mais_dois": fim_de_semana_ou_feriado_data_inicio_mais_dois,
        "fim_de_semana_ou_feriado_data_inicio_mais_tres": fim_de_semana_ou_feriado_data_inicio_mais_tres,
        "fim_de_semana_ou_feriado_data_inicio_mais_quatro": fim_de_semana_ou_feriado_data_inicio_mais_quatro,
        "fim_de_semana_ou_feriado_data_inicio_mais_cinco": fim_de_semana_ou_feriado_data_inicio_mais_cinco,
        "fim_de_semana_ou_feriado_data_fim": fim_de_semana_ou_feriado_data_fim,
    }

    return render(request, 'gestao/em/secpes/pessoal/alimentacao/controlo_semanal/coletivo/marcacao_editar.html',
                  context)


# ALIMENTAÇÃO A DINHEIRO

@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_dinheiro_lista(request):
    pessoas_vinculadas = PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False)
        &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões")
        &
        (Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") | Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp"))
        & (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    )

    pessoas_vinculadas_filter = PessoasVinculadasFilter(request.GET, queryset=pessoas_vinculadas)

    context = {
        'pessoas_vinculadas_filter': pessoas_vinculadas_filter,
    }

    return render(request,
                  'gestao/em/secpes/pessoal/alimentacao/a_dinheiro/lista.html', context)


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal_sarg_pessoal, login_url='/acesso_negado/')
def em_secpes_alimentacao_dinheiro_editar(request, pk=None):
    user = get_object_or_404(User, id=pk)

    alimentacao_dinheiro = get_object_or_404(PessoaVinculadaAlimentacaoDinheiro, id=pk)

    if request.method == 'POST':
        form = PessoaVinculadaAlimentacaoDinheiroForm(request.POST, instance=alimentacao_dinheiro)
        if form.is_valid():
            form.save()
            messages.success(request, 'Alimentação em dinheiro editada com sucesso!')
            return HttpResponseRedirect(reverse("em_secpes_alimentacao_dinheiro_lista"))
        else:
            context = {
                'user': user,
                'alimentacao_dinheiro': alimentacao_dinheiro,
                'form': form,
            }
            return render(request,
                          'gestao/em/secpes/pessoal/alimentacao/a_dinheiro/editar.html',
                          context)
    else:
        form = PessoaVinculadaAlimentacaoDinheiroForm(instance=alimentacao_dinheiro)
        context = {
            'user': user,
            'alimentacao_dinheiro': alimentacao_dinheiro,
            'form': form,
        }
        return render(request,
                      'gestao/em/secpes/pessoal/alimentacao/a_dinheiro/editar.html',
                      context)
