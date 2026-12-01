from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.http import FileResponse
from django.shortcuts import render

from openpyxl import load_workbook

from modulos.administracao.models import FeriadosGlobal
from modulos.gestao.mdu import contar_pessoas_mdu, data_referencia_mdu
from modulos.permissoes import admin_em_secpes_pessoal


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_situacoes_diarias_mdu(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data_convertida = data_referencia_mdu(request)
    contagens = contar_pessoas_mdu({
        "btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_cmd_sec_cmd_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_cmd_sec_cmd_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_cmd_sec_cmd_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_cmd_sec_cmd_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_cmd_sec_cmd_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_cmd_sec_cmd_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_cmd_sec_cmd_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_cmd_sec_cmd_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_cmd_sec_cmd_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_cmd_sec_cmd_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_cmd_sec_cmd_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_cmd_sec_cmd_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ccs_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ccs_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ccs_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ccs_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ccs_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ccs_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ccs_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ccs_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ccs_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ccs_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ccs_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ccs_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ccs_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ccs_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ccs_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ccs_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ccs_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ccs_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ccs_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ccs_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ccs_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ccs_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ccs_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctm_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ctm_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ctm_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ctm_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ctm_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ctm_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ctm_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ctm_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ctm_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ctm_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ctm_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ctm_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ctm_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ctm_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ctm_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ctm_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctm_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctm_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctm_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctm_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctm_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctm_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctm_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctmap_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ctmap_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ctmap_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ctmap_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "btm_ctmap_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ctmap_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ctmap_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "btm_ctmap_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ctmap_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ctmap_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ctmap_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "btm_ctmap_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ctmap_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ctmap_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ctmap_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "btm_ctmap_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctmap_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctmap_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctmap_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctmap_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctmap_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctmap_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_ctmap_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_cmd_sec_cmd_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_cmd_sec_cmd_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_cmd_sec_cmd_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_cmd_sec_cmd_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_cmd_sec_cmd_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_cmd_sec_cmd_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_cmd_sec_cmd_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_cmd_sec_cmd_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_cmd_sec_cmd_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_cmd_sec_cmd_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_cmd_sec_cmd_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_cmd_sec_cmd_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_cmd_seccmd=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelap_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelap_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelap_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelap_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelap_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelap_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelap_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelap_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelap_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelap_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelap_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelap_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelap_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelap_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelap_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelap_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelap_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelap_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelap_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelap_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelap_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelap_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelap_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_med_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelge_med_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelge_med_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelge_med_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelge_med_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelge_med_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelge_med_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelge_med_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelge_med_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelge_med_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelge_med_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelge_med_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelge_med_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelge_med_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelge_med_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelge_med_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_med_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_med_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_med_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_med_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_med_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_med_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_med_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel2=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_lig_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelge_lig_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelge_lig_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelge_lig_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "compge_pelge_lig_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelge_lig_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelge_lig_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "compge_pelge_lig_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelge_lig_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelge_lig_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelge_lig_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "compge_pelge_lig_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelge_lig_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelge_lig_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelge_lig_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "compge_pelge_lig_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_lig_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_lig_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_lig_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_lig_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_lig_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_lig_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "compge_pelge_lig_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") & Q(user__pessoa_vinculada_colocacao__compge_pel3=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "cmd_sec_cmd_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "cmd_sec_cmd_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "cmd_sec_cmd_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "cmd_sec_cmd_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "cmd_sec_cmd_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "cmd_sec_cmd_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "cmd_sec_cmd_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cmd_sec_cmd_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cenge_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "cenge_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "cenge_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "cenge_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "cenge_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "cenge_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "cenge_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "cenge_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "cenge_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "cenge_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "cenge_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "cenge_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "cenge_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "cenge_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "cenge_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "cenge_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cenge_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cenge_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cenge_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cenge_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cenge_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cenge_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "cenge_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "ccs_efetivo_organico_oficiais_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_efetivo_organico_oficiais_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_efetivo_organico_sargentos_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_efetivo_organico_sargentos_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_efetivo_organico_pracas_masculinos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Masculino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_efetivo_organico_pracas_femininos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada__genero__extenso="Feminino") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_efetivo_organico_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_efetivo_adido_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "ccs_efetivo_adido_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "ccs_efetivo_adido_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "ccs_efetivo_adido_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & (Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") | Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente")),
        "ccs_sit_admin_colocado_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "ccs_sit_admin_colocado_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "ccs_sit_admin_colocado_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_colocacao__gmp__guarnicao="PORTO") | Q(
            user__pessoa_vinculada_colocacao__agps__area="PORTO")),
        "ccs_indisponiveis_diligencias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "ccs_indisponiveis_diligencias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "ccs_indisponiveis_diligencias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "ccs_indisponiveis_diligencias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL01") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="DL03")),
        "ccs_indisponiveis_doentes_conv_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "ccs_indisponiveis_doentes_conv_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "ccs_indisponiveis_doentes_conv_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "ccs_indisponiveis_doentes_conv_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & (Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CO02") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CIT1") | Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="BH01")) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida),
        "ccs_indisponiveis_licenca_ferias_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "ccs_indisponiveis_licenca_ferias_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "ccs_indisponiveis_licenca_ferias_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "ccs_indisponiveis_licenca_ferias_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="L001") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "ccs_efetivo_organico_ausentes_oficiais": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "ccs_efetivo_organico_ausentes_sargentos": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "ccs_efetivo_organico_ausentes_pracas": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "ccs_efetivo_organico_ausentes_civis": Q(
            user__pessoa_vinculada__conta_administrativa=False) & Q(
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") & Q(
            user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") & Q(
            user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
            user__pessoa_vinculada_colocacao__cmd_seccmd=False) & Q(
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__presente=False) & Q(
            user__pessoa_vinculada_situacao_diaria_individual__anulado=False),
        "btm_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__compge_pel1=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__compge_pel1=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__compge_pel2=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__compge_pel2=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__compge_pel3=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") & Q(
                user__pessoa_vinculada_colocacao__compge_pel3=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_nr_oficiais_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_nr_oficiais_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Oficial") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_nr_sargentos_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_nr_sargentos_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Sargento") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel1=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel2=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") & Q(
            user__pessoa_vinculada_colocacao__compge_pel3=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_nr_pracas_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_nr_pracas_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__categoria_militar__extenso="Praça") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_cmd_sec_cmd_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ccs_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctm_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "btm_ctmap_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_cmd_sec_cmd_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__compge_pel1=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelap_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__compge_pel1=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__compge_pel2=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_med_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__compge_pel2=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__compge_pel3=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "compge_pelge_lig_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") & Q(
                user__pessoa_vinculada_colocacao__compge_pel3=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cmd_sec_cmd_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "cenge_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=True) & Q(user__pessoa_vinculada_colocacao__cenge=True) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_nr_civis_efetivos_curso_estagio": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__codigo_situacao="CE01") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
        "ccs_nr_civis_efetivos_servico_interno": Q(user__pessoa_vinculada__conta_administrativa=False) &
            Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") &
            Q(user__pessoa_vinculada_identificacao__situacao_geral__situacao_geral="Civil") &
            Q(user__pessoa_vinculada_colocacao__cmd_seccmd=False) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio__lte=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__data_hora_fim__gt=data_convertida) &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao="Serviço") &
            Q(user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__tipo="Interno") &
            Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo"),
    })

    data_convertida_dezembro = data_convertida.month == 12

    # Quantitativos QO nº 09.03.02 - BTm

    btm_cmd_sec_cmd_qop_of = 6
    btm_cmd_sec_cmd_qop_sarg = 9
    btm_cmd_sec_cmd_qop_pr = 8
    btm_cmd_sec_cmd_qop_civ = 0

    btm_ccs_qop_of = 5
    btm_ccs_qop_sarg = 20
    btm_ccs_qop_pr = 58
    btm_ccs_qop_civ = 0

    btm_ctm_qop_of = 5
    btm_ctm_qop_sarg = 24
    btm_ctm_qop_pr = 44
    btm_ctm_qop_civ = 0

    btm_ctmap_qop_of = 7
    btm_ctmap_qop_sarg = 30
    btm_ctmap_qop_pr = 46
    btm_ctmap_qop_civ = 0

    btm_geral_soma_qop_of = btm_cmd_sec_cmd_qop_of + btm_ccs_qop_of + btm_ctm_qop_of + btm_ctmap_qop_of
    btm_geral_soma_qop_sarg = btm_cmd_sec_cmd_qop_sarg + btm_ccs_qop_sarg + btm_ctm_qop_sarg + btm_ctmap_qop_sarg
    btm_geral_soma_qop_pr = btm_cmd_sec_cmd_qop_pr + btm_ccs_qop_pr + btm_ctm_qop_pr + btm_ctmap_qop_pr
    btm_geral_soma_qop_civ = btm_cmd_sec_cmd_qop_civ + btm_ccs_qop_civ + btm_ctm_qop_civ + btm_ctmap_qop_civ

    btm_geral_soma_qop = btm_geral_soma_qop_of + btm_geral_soma_qop_sarg + btm_geral_soma_qop_pr + btm_geral_soma_qop_civ

    # Quantitativos QO nº 09.02.08 - CompGE

    compge_cmd_sec_cmd_qop_of = 2
    compge_cmd_sec_cmd_qop_sarg = 6
    compge_cmd_sec_cmd_qop_pr = 4
    compge_cmd_sec_cmd_qop_civ = 0

    compge_pelap_qop_of = 0
    compge_pelap_qop_sarg = 6
    compge_pelap_qop_pr = 12
    compge_pelap_qop_civ = 0

    compge_pelge_med_qop_of = 1
    compge_pelge_med_qop_sarg = 15
    compge_pelge_med_qop_pr = 29
    compge_pelge_med_qop_civ = 0

    compge_pelge_lig_qop_of = 1
    compge_pelge_lig_qop_sarg = 9
    compge_pelge_lig_qop_pr = 19
    compge_pelge_lig_qop_civ = 0

    compge_geral_soma_qop_of = compge_cmd_sec_cmd_qop_of + compge_pelap_qop_of + compge_pelge_med_qop_of + compge_pelge_lig_qop_of
    compge_geral_soma_qop_sarg = compge_cmd_sec_cmd_qop_sarg + compge_pelap_qop_sarg + compge_pelge_med_qop_sarg + compge_pelge_lig_qop_sarg
    compge_geral_soma_qop_pr = compge_cmd_sec_cmd_qop_pr + compge_pelap_qop_pr + compge_pelge_med_qop_pr + compge_pelge_lig_qop_pr
    compge_geral_soma_qop_civ = compge_cmd_sec_cmd_qop_civ + compge_pelap_qop_civ + compge_pelge_med_qop_civ + compge_pelge_lig_qop_civ

    compge_geral_soma_qop = compge_geral_soma_qop_of + compge_geral_soma_qop_sarg + compge_geral_soma_qop_pr + compge_geral_soma_qop_civ

    # Quantitativos QO nº 07.02.22 - RTm

    cmd_sec_cmd_qop_of = 10
    cmd_sec_cmd_qop_sarg = 8
    cmd_sec_cmd_qop_pr = 1
    cmd_sec_cmd_qop_civ = 8

    cenge_qop_of = 1
    cenge_qop_sarg = 1
    cenge_qop_pr = 0
    cenge_qop_civ = 0

    ccs_qop_of = 2
    ccs_qop_sarg = 10
    ccs_qop_pr = 37
    ccs_qop_civ = 9

    ccs_geral_soma_qop_of = cmd_sec_cmd_qop_of + cenge_qop_of + ccs_qop_of
    ccs_geral_soma_qop_sarg = cmd_sec_cmd_qop_sarg + cenge_qop_sarg + ccs_qop_sarg
    ccs_geral_soma_qop_pr = cmd_sec_cmd_qop_pr + cenge_qop_pr + ccs_qop_pr
    ccs_geral_soma_qop_civ = cmd_sec_cmd_qop_civ + cenge_qop_civ + ccs_qop_civ

    ccs_geral_soma_qop = ccs_geral_soma_qop_of + ccs_geral_soma_qop_sarg + ccs_geral_soma_qop_pr + ccs_geral_soma_qop_civ

    # RTm - TOTAL

    rtm_geral_soma_qop_of = btm_geral_soma_qop_of + compge_geral_soma_qop_of + ccs_geral_soma_qop_of
    rtm_geral_soma_qop_sarg = btm_geral_soma_qop_sarg + compge_geral_soma_qop_sarg + ccs_geral_soma_qop_sarg
    rtm_geral_soma_qop_pr = btm_geral_soma_qop_pr + compge_geral_soma_qop_pr + ccs_geral_soma_qop_pr
    rtm_geral_soma_qop_civ = btm_geral_soma_qop_civ + compge_geral_soma_qop_civ + ccs_geral_soma_qop_civ

    rtm_geral_soma_qop = rtm_geral_soma_qop_of + rtm_geral_soma_qop_sarg + rtm_geral_soma_qop_pr + rtm_geral_soma_qop_civ


    # BTm - CMD / Sec CMD

    btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos = contagens["btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos"]

    btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos = contagens["btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos"]

    btm_cmd_sec_cmd_efetivo_organico_oficiais = btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos

    btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos = contagens["btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos"]

    btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos = contagens["btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos"]

    btm_cmd_sec_cmd_efetivo_organico_sargentos = btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos

    btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos = contagens["btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos"]

    btm_cmd_sec_cmd_efetivo_organico_pracas_femininos = contagens["btm_cmd_sec_cmd_efetivo_organico_pracas_femininos"]

    btm_cmd_sec_cmd_efetivo_organico_pracas = btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos + btm_cmd_sec_cmd_efetivo_organico_pracas_femininos

    btm_cmd_sec_cmd_efetivo_organico_civis = contagens["btm_cmd_sec_cmd_efetivo_organico_civis"]

    btm_cmd_sec_cmd_efetivo_adido_oficiais = contagens["btm_cmd_sec_cmd_efetivo_adido_oficiais"]

    btm_cmd_sec_cmd_efetivo_adido_sargentos = contagens["btm_cmd_sec_cmd_efetivo_adido_sargentos"]

    btm_cmd_sec_cmd_efetivo_adido_pracas = contagens["btm_cmd_sec_cmd_efetivo_adido_pracas"]

    btm_cmd_sec_cmd_efetivo_adido_civis = contagens["btm_cmd_sec_cmd_efetivo_adido_civis"]

    btm_cmd_sec_cmd_sit_admin_colocado_oficiais = contagens["btm_cmd_sec_cmd_sit_admin_colocado_oficiais"]

    btm_cmd_sec_cmd_sit_admin_colocado_sargentos = contagens["btm_cmd_sec_cmd_sit_admin_colocado_sargentos"]

    btm_cmd_sec_cmd_sit_admin_colocado_pracas = contagens["btm_cmd_sec_cmd_sit_admin_colocado_pracas"]

    btm_cmd_sec_cmd_sit_admin_deslocado_oficiais = btm_cmd_sec_cmd_efetivo_organico_oficiais - btm_cmd_sec_cmd_sit_admin_colocado_oficiais

    btm_cmd_sec_cmd_sit_admin_deslocado_sargentos = btm_cmd_sec_cmd_efetivo_organico_sargentos - btm_cmd_sec_cmd_sit_admin_colocado_sargentos

    btm_cmd_sec_cmd_sit_admin_deslocado_pracas = btm_cmd_sec_cmd_efetivo_organico_pracas - btm_cmd_sec_cmd_sit_admin_colocado_pracas

    btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais = contagens["btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais"]

    btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos = contagens["btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos"]

    btm_cmd_sec_cmd_indisponiveis_diligencias_pracas = contagens["btm_cmd_sec_cmd_indisponiveis_diligencias_pracas"]

    btm_cmd_sec_cmd_indisponiveis_diligencias_civis = contagens["btm_cmd_sec_cmd_indisponiveis_diligencias_civis"]

    btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais = contagens["btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais"]

    btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos = contagens["btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos"]

    btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas = contagens["btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas"]

    btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis = contagens["btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis"]

    btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais = contagens["btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais"]

    btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos = contagens["btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos"]

    btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas = contagens["btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas"]

    btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis = contagens["btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis"]

    btm_cmd_sec_cmd_efetivo_organico_ausentes_oficiais = contagens["btm_cmd_sec_cmd_efetivo_organico_ausentes_oficiais"]

    btm_cmd_sec_cmd_efetivo_organico_ausentes_sargentos = contagens["btm_cmd_sec_cmd_efetivo_organico_ausentes_sargentos"]

    btm_cmd_sec_cmd_efetivo_organico_ausentes_pracas = contagens["btm_cmd_sec_cmd_efetivo_organico_ausentes_pracas"]

    btm_cmd_sec_cmd_efetivo_organico_ausentes_civis = contagens["btm_cmd_sec_cmd_efetivo_organico_ausentes_civis"]

    btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais = btm_cmd_sec_cmd_efetivo_organico_ausentes_oficiais - (btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais + btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais)

    btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos = btm_cmd_sec_cmd_efetivo_organico_ausentes_sargentos - (btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos + btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos)

    btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas = btm_cmd_sec_cmd_efetivo_organico_ausentes_pracas - (btm_cmd_sec_cmd_indisponiveis_diligencias_pracas + btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas)

    btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis = btm_cmd_sec_cmd_efetivo_organico_ausentes_civis - (btm_cmd_sec_cmd_indisponiveis_diligencias_civis + btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis)

    btm_cmd_sec_cmd_existencias_oficiais = (btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos + btm_cmd_sec_cmd_efetivo_adido_oficiais) - (btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais + btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais)

    btm_cmd_sec_cmd_existencias_sargentos = (btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos + btm_cmd_sec_cmd_efetivo_adido_sargentos) - (btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos + btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos)

    btm_cmd_sec_cmd_existencias_pracas = (btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos + btm_cmd_sec_cmd_efetivo_organico_pracas_femininos + btm_cmd_sec_cmd_efetivo_adido_pracas) - (btm_cmd_sec_cmd_indisponiveis_diligencias_pracas + btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas)

    btm_cmd_sec_cmd_existencias_civis = (btm_cmd_sec_cmd_efetivo_organico_civis + btm_cmd_sec_cmd_efetivo_adido_civis) - (btm_cmd_sec_cmd_indisponiveis_diligencias_civis + btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis + btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis + btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis)


    # BTm - CCS

    btm_ccs_efetivo_organico_oficiais_masculinos = contagens["btm_ccs_efetivo_organico_oficiais_masculinos"]

    btm_ccs_efetivo_organico_oficiais_femininos = contagens["btm_ccs_efetivo_organico_oficiais_femininos"]

    btm_ccs_efetivo_organico_oficiais = btm_ccs_efetivo_organico_oficiais_masculinos + btm_ccs_efetivo_organico_oficiais_femininos

    btm_ccs_efetivo_organico_sargentos_masculinos = contagens["btm_ccs_efetivo_organico_sargentos_masculinos"]

    btm_ccs_efetivo_organico_sargentos_femininos = contagens["btm_ccs_efetivo_organico_sargentos_femininos"]

    btm_ccs_efetivo_organico_sargentos = btm_ccs_efetivo_organico_sargentos_masculinos + btm_ccs_efetivo_organico_sargentos_femininos

    btm_ccs_efetivo_organico_pracas_masculinos = contagens["btm_ccs_efetivo_organico_pracas_masculinos"]

    btm_ccs_efetivo_organico_pracas_femininos = contagens["btm_ccs_efetivo_organico_pracas_femininos"]

    btm_ccs_efetivo_organico_pracas = btm_ccs_efetivo_organico_pracas_masculinos + btm_ccs_efetivo_organico_pracas_femininos

    btm_ccs_efetivo_organico_civis = contagens["btm_ccs_efetivo_organico_civis"]

    btm_ccs_efetivo_adido_oficiais = contagens["btm_ccs_efetivo_adido_oficiais"]

    btm_ccs_efetivo_adido_sargentos = contagens["btm_ccs_efetivo_adido_sargentos"]

    btm_ccs_efetivo_adido_pracas = contagens["btm_ccs_efetivo_adido_pracas"]

    btm_ccs_efetivo_adido_civis = contagens["btm_ccs_efetivo_adido_civis"]

    btm_ccs_sit_admin_colocado_oficiais = contagens["btm_ccs_sit_admin_colocado_oficiais"]

    btm_ccs_sit_admin_colocado_sargentos = contagens["btm_ccs_sit_admin_colocado_sargentos"]

    btm_ccs_sit_admin_colocado_pracas = contagens["btm_ccs_sit_admin_colocado_pracas"]

    btm_ccs_sit_admin_deslocado_oficiais = btm_ccs_efetivo_organico_oficiais - btm_ccs_sit_admin_colocado_oficiais

    btm_ccs_sit_admin_deslocado_sargentos = btm_ccs_efetivo_organico_sargentos - btm_ccs_sit_admin_colocado_sargentos

    btm_ccs_sit_admin_deslocado_pracas = btm_ccs_efetivo_organico_pracas - btm_ccs_sit_admin_colocado_pracas

    btm_ccs_indisponiveis_diligencias_oficiais = contagens["btm_ccs_indisponiveis_diligencias_oficiais"]

    btm_ccs_indisponiveis_diligencias_sargentos = contagens["btm_ccs_indisponiveis_diligencias_sargentos"]

    btm_ccs_indisponiveis_diligencias_pracas = contagens["btm_ccs_indisponiveis_diligencias_pracas"]

    btm_ccs_indisponiveis_diligencias_civis = contagens["btm_ccs_indisponiveis_diligencias_civis"]

    btm_ccs_indisponiveis_doentes_conv_oficiais = contagens["btm_ccs_indisponiveis_doentes_conv_oficiais"]

    btm_ccs_indisponiveis_doentes_conv_sargentos = contagens["btm_ccs_indisponiveis_doentes_conv_sargentos"]

    btm_ccs_indisponiveis_doentes_conv_pracas = contagens["btm_ccs_indisponiveis_doentes_conv_pracas"]

    btm_ccs_indisponiveis_doentes_conv_civis = contagens["btm_ccs_indisponiveis_doentes_conv_civis"]

    btm_ccs_indisponiveis_licenca_ferias_oficiais = contagens["btm_ccs_indisponiveis_licenca_ferias_oficiais"]

    btm_ccs_indisponiveis_licenca_ferias_sargentos = contagens["btm_ccs_indisponiveis_licenca_ferias_sargentos"]

    btm_ccs_indisponiveis_licenca_ferias_pracas = contagens["btm_ccs_indisponiveis_licenca_ferias_pracas"]

    btm_ccs_indisponiveis_licenca_ferias_civis = contagens["btm_ccs_indisponiveis_licenca_ferias_civis"]

    btm_ccs_efetivo_organico_ausentes_oficiais = contagens["btm_ccs_efetivo_organico_ausentes_oficiais"]

    btm_ccs_efetivo_organico_ausentes_sargentos = contagens["btm_ccs_efetivo_organico_ausentes_sargentos"]

    btm_ccs_efetivo_organico_ausentes_pracas = contagens["btm_ccs_efetivo_organico_ausentes_pracas"]

    btm_ccs_efetivo_organico_ausentes_civis = contagens["btm_ccs_efetivo_organico_ausentes_civis"]

    btm_ccs_indisponiveis_outras_situacoes_oficiais = btm_ccs_efetivo_organico_ausentes_oficiais - (btm_ccs_indisponiveis_diligencias_oficiais + btm_ccs_indisponiveis_doentes_conv_oficiais + btm_ccs_indisponiveis_licenca_ferias_oficiais)

    btm_ccs_indisponiveis_outras_situacoes_sargentos = btm_ccs_efetivo_organico_ausentes_sargentos - (btm_ccs_indisponiveis_diligencias_sargentos + btm_ccs_indisponiveis_doentes_conv_sargentos + btm_ccs_indisponiveis_licenca_ferias_sargentos)

    btm_ccs_indisponiveis_outras_situacoes_pracas = btm_ccs_efetivo_organico_ausentes_pracas - (btm_ccs_indisponiveis_diligencias_pracas + btm_ccs_indisponiveis_doentes_conv_pracas + btm_ccs_indisponiveis_licenca_ferias_pracas)

    btm_ccs_indisponiveis_outras_situacoes_civis = btm_ccs_efetivo_organico_ausentes_civis - (btm_ccs_indisponiveis_diligencias_civis + btm_ccs_indisponiveis_doentes_conv_civis + btm_ccs_indisponiveis_licenca_ferias_civis)

    btm_ccs_existencias_oficiais = (btm_ccs_efetivo_organico_oficiais_masculinos + btm_ccs_efetivo_organico_oficiais_femininos + btm_ccs_efetivo_adido_oficiais) - (btm_ccs_indisponiveis_diligencias_oficiais + btm_ccs_indisponiveis_doentes_conv_oficiais + btm_ccs_indisponiveis_licenca_ferias_oficiais + btm_ccs_indisponiveis_outras_situacoes_oficiais)

    btm_ccs_existencias_sargentos = (btm_ccs_efetivo_organico_sargentos_masculinos + btm_ccs_efetivo_organico_sargentos_femininos + btm_ccs_efetivo_adido_sargentos) - (btm_ccs_indisponiveis_diligencias_sargentos + btm_ccs_indisponiveis_doentes_conv_sargentos + btm_ccs_indisponiveis_licenca_ferias_sargentos + btm_ccs_indisponiveis_outras_situacoes_sargentos)

    btm_ccs_existencias_pracas = (btm_ccs_efetivo_organico_pracas_masculinos + btm_ccs_efetivo_organico_pracas_femininos + btm_ccs_efetivo_adido_pracas) - (btm_ccs_indisponiveis_diligencias_pracas + btm_ccs_indisponiveis_doentes_conv_pracas + btm_ccs_indisponiveis_licenca_ferias_pracas + btm_ccs_indisponiveis_outras_situacoes_pracas)

    btm_ccs_existencias_civis = (btm_ccs_efetivo_organico_civis + btm_ccs_efetivo_adido_civis) - (btm_ccs_indisponiveis_diligencias_civis + btm_ccs_indisponiveis_doentes_conv_civis + btm_ccs_indisponiveis_licenca_ferias_civis + btm_ccs_indisponiveis_outras_situacoes_civis)


    # BTm - CTm

    btm_ctm_efetivo_organico_oficiais_masculinos = contagens["btm_ctm_efetivo_organico_oficiais_masculinos"]

    btm_ctm_efetivo_organico_oficiais_femininos = contagens["btm_ctm_efetivo_organico_oficiais_femininos"]

    btm_ctm_efetivo_organico_oficiais = btm_ctm_efetivo_organico_oficiais_masculinos + btm_ctm_efetivo_organico_oficiais_femininos

    btm_ctm_efetivo_organico_sargentos_masculinos = contagens["btm_ctm_efetivo_organico_sargentos_masculinos"]

    btm_ctm_efetivo_organico_sargentos_femininos = contagens["btm_ctm_efetivo_organico_sargentos_femininos"]

    btm_ctm_efetivo_organico_sargentos = btm_ctm_efetivo_organico_sargentos_masculinos + btm_ctm_efetivo_organico_sargentos_femininos

    btm_ctm_efetivo_organico_pracas_masculinos = contagens["btm_ctm_efetivo_organico_pracas_masculinos"]

    btm_ctm_efetivo_organico_pracas_femininos = contagens["btm_ctm_efetivo_organico_pracas_femininos"]

    btm_ctm_efetivo_organico_pracas = btm_ctm_efetivo_organico_pracas_masculinos + btm_ctm_efetivo_organico_pracas_femininos

    btm_ctm_efetivo_organico_civis = contagens["btm_ctm_efetivo_organico_civis"]

    btm_ctm_efetivo_adido_oficiais = contagens["btm_ctm_efetivo_adido_oficiais"]

    btm_ctm_efetivo_adido_sargentos = contagens["btm_ctm_efetivo_adido_sargentos"]

    btm_ctm_efetivo_adido_pracas = contagens["btm_ctm_efetivo_adido_pracas"]

    btm_ctm_efetivo_adido_civis = contagens["btm_ctm_efetivo_adido_civis"]

    btm_ctm_sit_admin_colocado_oficiais = contagens["btm_ctm_sit_admin_colocado_oficiais"]

    btm_ctm_sit_admin_colocado_sargentos = contagens["btm_ctm_sit_admin_colocado_sargentos"]

    btm_ctm_sit_admin_colocado_pracas = contagens["btm_ctm_sit_admin_colocado_pracas"]

    btm_ctm_sit_admin_deslocado_oficiais = btm_ctm_efetivo_organico_oficiais - btm_ctm_sit_admin_colocado_oficiais

    btm_ctm_sit_admin_deslocado_sargentos = btm_ctm_efetivo_organico_sargentos - btm_ctm_sit_admin_colocado_sargentos

    btm_ctm_sit_admin_deslocado_pracas = btm_ctm_efetivo_organico_pracas - btm_ctm_sit_admin_colocado_pracas

    btm_ctm_indisponiveis_diligencias_oficiais = contagens["btm_ctm_indisponiveis_diligencias_oficiais"]

    btm_ctm_indisponiveis_diligencias_sargentos = contagens["btm_ctm_indisponiveis_diligencias_sargentos"]

    btm_ctm_indisponiveis_diligencias_pracas = contagens["btm_ctm_indisponiveis_diligencias_pracas"]

    btm_ctm_indisponiveis_diligencias_civis = contagens["btm_ctm_indisponiveis_diligencias_civis"]

    btm_ctm_indisponiveis_doentes_conv_oficiais = contagens["btm_ctm_indisponiveis_doentes_conv_oficiais"]

    btm_ctm_indisponiveis_doentes_conv_sargentos = contagens["btm_ctm_indisponiveis_doentes_conv_sargentos"]

    btm_ctm_indisponiveis_doentes_conv_pracas = contagens["btm_ctm_indisponiveis_doentes_conv_pracas"]

    btm_ctm_indisponiveis_doentes_conv_civis = contagens["btm_ctm_indisponiveis_doentes_conv_civis"]

    btm_ctm_indisponiveis_licenca_ferias_oficiais = contagens["btm_ctm_indisponiveis_licenca_ferias_oficiais"]

    btm_ctm_indisponiveis_licenca_ferias_sargentos = contagens["btm_ctm_indisponiveis_licenca_ferias_sargentos"]

    btm_ctm_indisponiveis_licenca_ferias_pracas = contagens["btm_ctm_indisponiveis_licenca_ferias_pracas"]

    btm_ctm_indisponiveis_licenca_ferias_civis = contagens["btm_ctm_indisponiveis_licenca_ferias_civis"]

    btm_ctm_efetivo_organico_ausentes_oficiais = contagens["btm_ctm_efetivo_organico_ausentes_oficiais"]

    btm_ctm_efetivo_organico_ausentes_sargentos = contagens["btm_ctm_efetivo_organico_ausentes_sargentos"]

    btm_ctm_efetivo_organico_ausentes_pracas = contagens["btm_ctm_efetivo_organico_ausentes_pracas"]

    btm_ctm_efetivo_organico_ausentes_civis = contagens["btm_ctm_efetivo_organico_ausentes_civis"]

    btm_ctm_indisponiveis_outras_situacoes_oficiais = btm_ctm_efetivo_organico_ausentes_oficiais - (btm_ctm_indisponiveis_diligencias_oficiais + btm_ctm_indisponiveis_doentes_conv_oficiais + btm_ctm_indisponiveis_licenca_ferias_oficiais)

    btm_ctm_indisponiveis_outras_situacoes_sargentos = btm_ctm_efetivo_organico_ausentes_sargentos - (btm_ctm_indisponiveis_diligencias_sargentos + btm_ctm_indisponiveis_doentes_conv_sargentos + btm_ctm_indisponiveis_licenca_ferias_sargentos)

    btm_ctm_indisponiveis_outras_situacoes_pracas = btm_ctm_efetivo_organico_ausentes_pracas - (btm_ctm_indisponiveis_diligencias_pracas + btm_ctm_indisponiveis_doentes_conv_pracas + btm_ctm_indisponiveis_licenca_ferias_pracas)

    btm_ctm_indisponiveis_outras_situacoes_civis = btm_ctm_efetivo_organico_ausentes_civis - (btm_ctm_indisponiveis_diligencias_civis + btm_ctm_indisponiveis_doentes_conv_civis + btm_ctm_indisponiveis_licenca_ferias_civis)

    btm_ctm_existencias_oficiais = (btm_ctm_efetivo_organico_oficiais_masculinos + btm_ctm_efetivo_organico_oficiais_femininos + btm_ctm_efetivo_adido_oficiais) - (btm_ctm_indisponiveis_diligencias_oficiais + btm_ctm_indisponiveis_doentes_conv_oficiais + btm_ctm_indisponiveis_licenca_ferias_oficiais + btm_ctm_indisponiveis_outras_situacoes_oficiais)

    btm_ctm_existencias_sargentos = (btm_ctm_efetivo_organico_sargentos_masculinos + btm_ctm_efetivo_organico_sargentos_femininos + btm_ctm_efetivo_adido_sargentos) - (btm_ctm_indisponiveis_diligencias_sargentos + btm_ctm_indisponiveis_doentes_conv_sargentos + btm_ctm_indisponiveis_licenca_ferias_sargentos + btm_ctm_indisponiveis_outras_situacoes_sargentos)

    btm_ctm_existencias_pracas = (btm_ctm_efetivo_organico_pracas_masculinos + btm_ctm_efetivo_organico_pracas_femininos + btm_ctm_efetivo_adido_pracas) - (btm_ctm_indisponiveis_diligencias_pracas + btm_ctm_indisponiveis_doentes_conv_pracas + btm_ctm_indisponiveis_licenca_ferias_pracas + btm_ctm_indisponiveis_outras_situacoes_pracas)

    btm_ctm_existencias_civis = (btm_ctm_efetivo_organico_civis + btm_ctm_efetivo_adido_civis) - (btm_ctm_indisponiveis_diligencias_civis + btm_ctm_indisponiveis_doentes_conv_civis + btm_ctm_indisponiveis_licenca_ferias_civis + btm_ctm_indisponiveis_outras_situacoes_civis)

   # BTm - CTmAp

    btm_ctmap_efetivo_organico_oficiais_masculinos = contagens["btm_ctmap_efetivo_organico_oficiais_masculinos"]

    btm_ctmap_efetivo_organico_oficiais_femininos = contagens["btm_ctmap_efetivo_organico_oficiais_femininos"]

    btm_ctmap_efetivo_organico_oficiais = btm_ctmap_efetivo_organico_oficiais_masculinos + btm_ctmap_efetivo_organico_oficiais_femininos

    btm_ctmap_efetivo_organico_sargentos_masculinos = contagens["btm_ctmap_efetivo_organico_sargentos_masculinos"]

    btm_ctmap_efetivo_organico_sargentos_femininos = contagens["btm_ctmap_efetivo_organico_sargentos_femininos"]

    btm_ctmap_efetivo_organico_sargentos = btm_ctmap_efetivo_organico_sargentos_masculinos + btm_ctmap_efetivo_organico_sargentos_femininos

    btm_ctmap_efetivo_organico_pracas_masculinos = contagens["btm_ctmap_efetivo_organico_pracas_masculinos"]

    btm_ctmap_efetivo_organico_pracas_femininos = contagens["btm_ctmap_efetivo_organico_pracas_femininos"]

    btm_ctmap_efetivo_organico_pracas = btm_ctmap_efetivo_organico_pracas_masculinos + btm_ctmap_efetivo_organico_pracas_femininos

    btm_ctmap_efetivo_organico_civis = contagens["btm_ctmap_efetivo_organico_civis"]

    btm_ctmap_efetivo_adido_oficiais = contagens["btm_ctmap_efetivo_adido_oficiais"]

    btm_ctmap_efetivo_adido_sargentos = contagens["btm_ctmap_efetivo_adido_sargentos"]

    btm_ctmap_efetivo_adido_pracas = contagens["btm_ctmap_efetivo_adido_pracas"]

    btm_ctmap_efetivo_adido_civis = contagens["btm_ctmap_efetivo_adido_civis"]

    btm_ctmap_sit_admin_colocado_oficiais = contagens["btm_ctmap_sit_admin_colocado_oficiais"]

    btm_ctmap_sit_admin_colocado_sargentos = contagens["btm_ctmap_sit_admin_colocado_sargentos"]

    btm_ctmap_sit_admin_colocado_pracas = contagens["btm_ctmap_sit_admin_colocado_pracas"]

    btm_ctmap_sit_admin_deslocado_oficiais = btm_ctmap_efetivo_organico_oficiais - btm_ctmap_sit_admin_colocado_oficiais

    btm_ctmap_sit_admin_deslocado_sargentos = btm_ctmap_efetivo_organico_sargentos - btm_ctmap_sit_admin_colocado_sargentos

    btm_ctmap_sit_admin_deslocado_pracas = btm_ctmap_efetivo_organico_pracas - btm_ctmap_sit_admin_colocado_pracas

    btm_ctmap_indisponiveis_diligencias_oficiais = contagens["btm_ctmap_indisponiveis_diligencias_oficiais"]

    btm_ctmap_indisponiveis_diligencias_sargentos = contagens["btm_ctmap_indisponiveis_diligencias_sargentos"]

    btm_ctmap_indisponiveis_diligencias_pracas = contagens["btm_ctmap_indisponiveis_diligencias_pracas"]

    btm_ctmap_indisponiveis_diligencias_civis = contagens["btm_ctmap_indisponiveis_diligencias_civis"]

    btm_ctmap_indisponiveis_doentes_conv_oficiais = contagens["btm_ctmap_indisponiveis_doentes_conv_oficiais"]

    btm_ctmap_indisponiveis_doentes_conv_sargentos = contagens["btm_ctmap_indisponiveis_doentes_conv_sargentos"]

    btm_ctmap_indisponiveis_doentes_conv_pracas = contagens["btm_ctmap_indisponiveis_doentes_conv_pracas"]

    btm_ctmap_indisponiveis_doentes_conv_civis = contagens["btm_ctmap_indisponiveis_doentes_conv_civis"]

    btm_ctmap_indisponiveis_licenca_ferias_oficiais = contagens["btm_ctmap_indisponiveis_licenca_ferias_oficiais"]

    btm_ctmap_indisponiveis_licenca_ferias_sargentos = contagens["btm_ctmap_indisponiveis_licenca_ferias_sargentos"]

    btm_ctmap_indisponiveis_licenca_ferias_pracas = contagens["btm_ctmap_indisponiveis_licenca_ferias_pracas"]

    btm_ctmap_indisponiveis_licenca_ferias_civis = contagens["btm_ctmap_indisponiveis_licenca_ferias_civis"]

    btm_ctmap_efetivo_organico_ausentes_oficiais = contagens["btm_ctmap_efetivo_organico_ausentes_oficiais"]

    btm_ctmap_efetivo_organico_ausentes_sargentos = contagens["btm_ctmap_efetivo_organico_ausentes_sargentos"]

    btm_ctmap_efetivo_organico_ausentes_pracas = contagens["btm_ctmap_efetivo_organico_ausentes_pracas"]

    btm_ctmap_efetivo_organico_ausentes_civis = contagens["btm_ctmap_efetivo_organico_ausentes_civis"]

    btm_ctmap_indisponiveis_outras_situacoes_oficiais = btm_ctmap_efetivo_organico_ausentes_oficiais - (btm_ctmap_indisponiveis_diligencias_oficiais + btm_ctmap_indisponiveis_doentes_conv_oficiais + btm_ctmap_indisponiveis_licenca_ferias_oficiais)
    btm_ctmap_indisponiveis_outras_situacoes_sargentos = btm_ctmap_efetivo_organico_ausentes_sargentos - (btm_ctmap_indisponiveis_diligencias_sargentos + btm_ctmap_indisponiveis_doentes_conv_sargentos + btm_ctmap_indisponiveis_licenca_ferias_sargentos)
    btm_ctmap_indisponiveis_outras_situacoes_pracas = btm_ctmap_efetivo_organico_ausentes_pracas - (btm_ctmap_indisponiveis_diligencias_pracas + btm_ctmap_indisponiveis_doentes_conv_pracas + btm_ctmap_indisponiveis_licenca_ferias_pracas)
    btm_ctmap_indisponiveis_outras_situacoes_civis = btm_ctmap_efetivo_organico_ausentes_civis - (btm_ctmap_indisponiveis_diligencias_civis + btm_ctmap_indisponiveis_doentes_conv_civis + btm_ctmap_indisponiveis_licenca_ferias_civis)
    btm_ctmap_existencias_oficiais = (btm_ctmap_efetivo_organico_oficiais_masculinos + btm_ctmap_efetivo_organico_oficiais_femininos + btm_ctmap_efetivo_adido_oficiais) - (btm_ctmap_indisponiveis_diligencias_oficiais + btm_ctmap_indisponiveis_doentes_conv_oficiais + btm_ctmap_indisponiveis_licenca_ferias_oficiais + btm_ctmap_indisponiveis_outras_situacoes_oficiais)
    btm_ctmap_existencias_sargentos = (btm_ctmap_efetivo_organico_sargentos_masculinos + btm_ctmap_efetivo_organico_sargentos_femininos + btm_ctmap_efetivo_adido_sargentos) - (btm_ctmap_indisponiveis_diligencias_sargentos + btm_ctmap_indisponiveis_doentes_conv_sargentos + btm_ctmap_indisponiveis_licenca_ferias_sargentos + btm_ctmap_indisponiveis_outras_situacoes_sargentos)
    btm_ctmap_existencias_pracas = (btm_ctmap_efetivo_organico_pracas_masculinos + btm_ctmap_efetivo_organico_pracas_femininos + btm_ctmap_efetivo_adido_pracas) - (btm_ctmap_indisponiveis_diligencias_pracas + btm_ctmap_indisponiveis_doentes_conv_pracas + btm_ctmap_indisponiveis_licenca_ferias_pracas + btm_ctmap_indisponiveis_outras_situacoes_pracas)
    btm_ctmap_existencias_civis = (btm_ctmap_efetivo_organico_civis + btm_ctmap_efetivo_adido_civis) - (btm_ctmap_indisponiveis_diligencias_civis + btm_ctmap_indisponiveis_doentes_conv_civis + btm_ctmap_indisponiveis_licenca_ferias_civis + btm_ctmap_indisponiveis_outras_situacoes_civis)

    btm_geral_soma_efetivo_organico_oficiais_masculinos = btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + btm_ccs_efetivo_organico_oficiais_masculinos + btm_ctm_efetivo_organico_oficiais_masculinos + btm_ctmap_efetivo_organico_oficiais_masculinos
    btm_geral_soma_efetivo_organico_oficiais_femininos = btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos + btm_ccs_efetivo_organico_oficiais_femininos + btm_ctm_efetivo_organico_oficiais_femininos + btm_ctmap_efetivo_organico_oficiais_femininos
    btm_geral_soma_efetivo_organico_sargentos_masculinos = btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + btm_ccs_efetivo_organico_sargentos_masculinos + btm_ctm_efetivo_organico_sargentos_masculinos + btm_ctmap_efetivo_organico_sargentos_masculinos
    btm_geral_soma_efetivo_organico_sargentos_femininos = btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos + btm_ccs_efetivo_organico_sargentos_femininos + btm_ctm_efetivo_organico_sargentos_femininos + btm_ctmap_efetivo_organico_sargentos_femininos
    btm_geral_soma_efetivo_organico_pracas_masculinos = btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos + btm_ccs_efetivo_organico_pracas_masculinos + btm_ctm_efetivo_organico_pracas_masculinos + btm_ctmap_efetivo_organico_pracas_masculinos
    btm_geral_soma_efetivo_organico_pracas_femininos = btm_cmd_sec_cmd_efetivo_organico_pracas_femininos + btm_ccs_efetivo_organico_pracas_femininos + btm_ctm_efetivo_organico_pracas_femininos + btm_ctmap_efetivo_organico_pracas_femininos
    btm_geral_soma_efetivo_organico_civis = btm_cmd_sec_cmd_efetivo_organico_civis + btm_ccs_efetivo_organico_civis + btm_ctm_efetivo_organico_civis + btm_ctmap_efetivo_organico_civis

    btm_geral_soma_efetivo_adido_oficiais = btm_cmd_sec_cmd_efetivo_adido_oficiais + btm_ccs_efetivo_adido_oficiais + btm_ctm_efetivo_adido_oficiais + btm_ctmap_efetivo_adido_oficiais
    btm_geral_soma_efetivo_adido_sargentos = btm_cmd_sec_cmd_efetivo_adido_sargentos + btm_ccs_efetivo_adido_sargentos + btm_ctm_efetivo_adido_sargentos + btm_ctmap_efetivo_adido_sargentos
    btm_geral_soma_efetivo_adido_pracas = btm_cmd_sec_cmd_efetivo_adido_pracas + btm_ccs_efetivo_adido_pracas + btm_ctm_efetivo_adido_pracas + btm_ctmap_efetivo_adido_pracas
    btm_geral_soma_efetivo_adido_civis = btm_cmd_sec_cmd_efetivo_adido_civis + btm_ccs_efetivo_adido_civis + btm_ctm_efetivo_adido_civis + btm_ctmap_efetivo_adido_civis

    btm_geral_soma_sit_admin_colocado_oficiais = btm_cmd_sec_cmd_sit_admin_colocado_oficiais + btm_ccs_sit_admin_colocado_oficiais + btm_ctm_sit_admin_colocado_oficiais + btm_ctmap_sit_admin_colocado_oficiais
    btm_geral_soma_sit_admin_colocado_sargentos = btm_cmd_sec_cmd_sit_admin_colocado_sargentos + btm_ccs_sit_admin_colocado_sargentos + btm_ctm_sit_admin_colocado_sargentos + btm_ctmap_sit_admin_colocado_sargentos
    btm_geral_soma_sit_admin_colocado_pracas = btm_cmd_sec_cmd_sit_admin_colocado_pracas + btm_ccs_sit_admin_colocado_pracas + btm_ctm_sit_admin_colocado_pracas + btm_ctmap_sit_admin_colocado_pracas

    btm_geral_soma_sit_admin_deslocado_oficiais = btm_cmd_sec_cmd_sit_admin_deslocado_oficiais + btm_ccs_sit_admin_deslocado_oficiais + btm_ctm_sit_admin_deslocado_oficiais + btm_ctmap_sit_admin_deslocado_oficiais
    btm_geral_soma_sit_admin_deslocado_sargentos = btm_cmd_sec_cmd_sit_admin_deslocado_sargentos + btm_ccs_sit_admin_deslocado_sargentos + btm_ctm_sit_admin_deslocado_sargentos + btm_ctmap_sit_admin_deslocado_sargentos
    btm_geral_soma_sit_admin_deslocado_pracas = btm_cmd_sec_cmd_sit_admin_deslocado_pracas + btm_ccs_sit_admin_deslocado_pracas + btm_ctm_sit_admin_deslocado_pracas + btm_ctmap_sit_admin_deslocado_pracas

    btm_geral_soma_indisponiveis_diligencias_oficiais = btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais + btm_ccs_indisponiveis_diligencias_oficiais + btm_ctm_indisponiveis_diligencias_oficiais + btm_ctmap_indisponiveis_diligencias_oficiais
    btm_geral_soma_indisponiveis_diligencias_sargentos = btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos + btm_ccs_indisponiveis_diligencias_sargentos + btm_ctm_indisponiveis_diligencias_sargentos + btm_ctmap_indisponiveis_diligencias_sargentos
    btm_geral_soma_indisponiveis_diligencias_pracas = btm_cmd_sec_cmd_indisponiveis_diligencias_pracas + btm_ccs_indisponiveis_diligencias_pracas + btm_ctm_indisponiveis_diligencias_pracas + btm_ctmap_indisponiveis_diligencias_pracas
    btm_geral_soma_indisponiveis_diligencias_civis = btm_cmd_sec_cmd_indisponiveis_diligencias_civis + btm_ccs_indisponiveis_diligencias_civis + btm_ctm_indisponiveis_diligencias_civis + btm_ctmap_indisponiveis_diligencias_civis

    btm_geral_soma_indisponiveis_doentes_conv_oficiais = btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + btm_ccs_indisponiveis_doentes_conv_oficiais + btm_ctm_indisponiveis_doentes_conv_oficiais + btm_ctmap_indisponiveis_doentes_conv_oficiais
    btm_geral_soma_indisponiveis_doentes_conv_sargentos = btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + btm_ccs_indisponiveis_doentes_conv_sargentos + btm_ctm_indisponiveis_doentes_conv_sargentos + btm_ctmap_indisponiveis_doentes_conv_sargentos
    btm_geral_soma_indisponiveis_doentes_conv_pracas = btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + btm_ccs_indisponiveis_doentes_conv_pracas + btm_ctm_indisponiveis_doentes_conv_pracas + btm_ctmap_indisponiveis_doentes_conv_pracas
    btm_geral_soma_indisponiveis_doentes_conv_civis = btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis + btm_ccs_indisponiveis_doentes_conv_civis + btm_ctm_indisponiveis_doentes_conv_civis + btm_ctmap_indisponiveis_doentes_conv_civis

    btm_geral_soma_indisponiveis_licenca_ferias_oficiais = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + btm_ccs_indisponiveis_licenca_ferias_oficiais + btm_ctm_indisponiveis_licenca_ferias_oficiais + btm_ctmap_indisponiveis_licenca_ferias_oficiais
    btm_geral_soma_indisponiveis_licenca_ferias_sargentos = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + btm_ccs_indisponiveis_licenca_ferias_sargentos + btm_ctm_indisponiveis_licenca_ferias_sargentos + btm_ctmap_indisponiveis_licenca_ferias_sargentos
    btm_geral_soma_indisponiveis_licenca_ferias_pracas = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + btm_ccs_indisponiveis_licenca_ferias_pracas + btm_ctm_indisponiveis_licenca_ferias_pracas + btm_ctmap_indisponiveis_licenca_ferias_pracas
    btm_geral_soma_indisponiveis_licenca_ferias_civis = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis + btm_ccs_indisponiveis_licenca_ferias_civis + btm_ctm_indisponiveis_licenca_ferias_civis + btm_ctmap_indisponiveis_licenca_ferias_civis

    btm_geral_soma_indisponiveis_outras_situacoes_oficiais = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais + btm_ccs_indisponiveis_outras_situacoes_oficiais + btm_ctm_indisponiveis_outras_situacoes_oficiais + btm_ctmap_indisponiveis_outras_situacoes_oficiais
    btm_geral_soma_indisponiveis_outras_situacoes_sargentos = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos + btm_ccs_indisponiveis_outras_situacoes_sargentos + btm_ctm_indisponiveis_outras_situacoes_sargentos + btm_ctmap_indisponiveis_outras_situacoes_sargentos
    btm_geral_soma_indisponiveis_outras_situacoes_pracas = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas + btm_ccs_indisponiveis_outras_situacoes_pracas + btm_ctm_indisponiveis_outras_situacoes_pracas + btm_ctmap_indisponiveis_outras_situacoes_pracas
    btm_geral_soma_indisponiveis_outras_situacoes_civis = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis + btm_ccs_indisponiveis_outras_situacoes_civis + btm_ctm_indisponiveis_outras_situacoes_civis + btm_ctmap_indisponiveis_outras_situacoes_civis

    btm_geral_soma_existencias_oficiais = btm_cmd_sec_cmd_existencias_oficiais + btm_ccs_existencias_oficiais + btm_ctm_existencias_oficiais + btm_ctmap_existencias_oficiais
    btm_geral_soma_existencias_sargentos = btm_cmd_sec_cmd_existencias_sargentos + btm_ccs_existencias_sargentos + btm_ctm_existencias_sargentos + btm_ctmap_existencias_sargentos
    btm_geral_soma_existencias_pracas = btm_cmd_sec_cmd_existencias_pracas + btm_ccs_existencias_pracas + btm_ctm_existencias_pracas + btm_ctmap_existencias_pracas
    btm_geral_soma_existencias_civis = btm_cmd_sec_cmd_existencias_civis + btm_ccs_existencias_civis + btm_ctm_existencias_civis + btm_ctmap_existencias_civis

    btm_geral_soma_efetivo_organico = btm_geral_soma_efetivo_organico_oficiais_masculinos + btm_geral_soma_efetivo_organico_oficiais_femininos + btm_geral_soma_efetivo_organico_sargentos_masculinos + btm_geral_soma_efetivo_organico_sargentos_femininos + btm_geral_soma_efetivo_organico_pracas_masculinos + btm_geral_soma_efetivo_organico_pracas_femininos + btm_geral_soma_efetivo_organico_civis
    btm_geral_soma_efetivo_adido = btm_geral_soma_efetivo_adido_oficiais + btm_geral_soma_efetivo_adido_sargentos + btm_geral_soma_efetivo_adido_pracas + btm_geral_soma_efetivo_adido_civis
    btm_geral_soma_sit_admin_colocado = btm_geral_soma_sit_admin_colocado_oficiais + btm_geral_soma_sit_admin_colocado_sargentos + btm_geral_soma_sit_admin_colocado_pracas
    btm_geral_soma_sit_admin_deslocado = btm_geral_soma_sit_admin_deslocado_oficiais + btm_geral_soma_sit_admin_deslocado_sargentos + btm_geral_soma_sit_admin_deslocado_pracas
    btm_geral_soma_indisponiveis_diligencias = btm_geral_soma_indisponiveis_diligencias_oficiais + btm_geral_soma_indisponiveis_diligencias_sargentos + btm_geral_soma_indisponiveis_diligencias_pracas + btm_geral_soma_indisponiveis_diligencias_civis
    btm_geral_soma_indisponiveis_doentes_conv = btm_geral_soma_indisponiveis_doentes_conv_oficiais + btm_geral_soma_indisponiveis_doentes_conv_sargentos + btm_geral_soma_indisponiveis_doentes_conv_pracas + btm_geral_soma_indisponiveis_doentes_conv_civis
    btm_geral_soma_indisponiveis_licenca_ferias = btm_geral_soma_indisponiveis_licenca_ferias_oficiais + btm_geral_soma_indisponiveis_licenca_ferias_sargentos + btm_geral_soma_indisponiveis_licenca_ferias_pracas + btm_geral_soma_indisponiveis_licenca_ferias_civis
    btm_geral_soma_indisponiveis_outras_situacoes = btm_geral_soma_indisponiveis_outras_situacoes_oficiais + btm_geral_soma_indisponiveis_outras_situacoes_sargentos + btm_geral_soma_indisponiveis_outras_situacoes_pracas + btm_geral_soma_indisponiveis_outras_situacoes_civis
    btm_geral_soma_existencias = btm_geral_soma_existencias_oficiais + btm_geral_soma_existencias_sargentos + btm_geral_soma_existencias_pracas + btm_geral_soma_existencias_civis


    # CompGE - CMD / Sec CMD

    compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos = contagens["compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos"]

    compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos = contagens["compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos"]

    compge_cmd_sec_cmd_efetivo_organico_oficiais=compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos

    compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos = contagens["compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos"]

    compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos = contagens["compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos"]

    compge_cmd_sec_cmd_efetivo_organico_sargentos=compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos

    compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos = contagens["compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos"]

    compge_cmd_sec_cmd_efetivo_organico_pracas_femininos = contagens["compge_cmd_sec_cmd_efetivo_organico_pracas_femininos"]

    compge_cmd_sec_cmd_efetivo_organico_pracas=compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos + compge_cmd_sec_cmd_efetivo_organico_pracas_femininos

    compge_cmd_sec_cmd_efetivo_organico_civis = contagens["compge_cmd_sec_cmd_efetivo_organico_civis"]

    compge_cmd_sec_cmd_efetivo_adido_oficiais = contagens["compge_cmd_sec_cmd_efetivo_adido_oficiais"]

    compge_cmd_sec_cmd_efetivo_adido_sargentos = contagens["compge_cmd_sec_cmd_efetivo_adido_sargentos"]

    compge_cmd_sec_cmd_efetivo_adido_pracas = contagens["compge_cmd_sec_cmd_efetivo_adido_pracas"]

    compge_cmd_sec_cmd_efetivo_adido_civis = contagens["compge_cmd_sec_cmd_efetivo_adido_civis"]

    compge_cmd_sec_cmd_sit_admin_colocado_oficiais = contagens["compge_cmd_sec_cmd_sit_admin_colocado_oficiais"]

    compge_cmd_sec_cmd_sit_admin_colocado_sargentos = contagens["compge_cmd_sec_cmd_sit_admin_colocado_sargentos"]

    compge_cmd_sec_cmd_sit_admin_colocado_pracas = contagens["compge_cmd_sec_cmd_sit_admin_colocado_pracas"]

    compge_cmd_sec_cmd_sit_admin_deslocado_oficiais=compge_cmd_sec_cmd_efetivo_organico_oficiais - compge_cmd_sec_cmd_sit_admin_colocado_oficiais

    compge_cmd_sec_cmd_sit_admin_deslocado_sargentos=compge_cmd_sec_cmd_efetivo_organico_sargentos - compge_cmd_sec_cmd_sit_admin_colocado_sargentos

    compge_cmd_sec_cmd_sit_admin_deslocado_pracas=compge_cmd_sec_cmd_efetivo_organico_pracas - compge_cmd_sec_cmd_sit_admin_colocado_pracas

    compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais = contagens["compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais"]

    compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos = contagens["compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos"]

    compge_cmd_sec_cmd_indisponiveis_diligencias_pracas = contagens["compge_cmd_sec_cmd_indisponiveis_diligencias_pracas"]

    compge_cmd_sec_cmd_indisponiveis_diligencias_civis = contagens["compge_cmd_sec_cmd_indisponiveis_diligencias_civis"]

    compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais = contagens["compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais"]

    compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos = contagens["compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos"]

    compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas = contagens["compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas"]

    compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis = contagens["compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis"]

    compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais = contagens["compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais"]

    compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos = contagens["compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos"]

    compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas = contagens["compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas"]

    compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis = contagens["compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis"]

    compge_cmd_sec_cmd_efetivo_organico_ausentes_oficiais = contagens["compge_cmd_sec_cmd_efetivo_organico_ausentes_oficiais"]

    compge_cmd_sec_cmd_efetivo_organico_ausentes_sargentos = contagens["compge_cmd_sec_cmd_efetivo_organico_ausentes_sargentos"]

    compge_cmd_sec_cmd_efetivo_organico_ausentes_pracas = contagens["compge_cmd_sec_cmd_efetivo_organico_ausentes_pracas"]

    compge_cmd_sec_cmd_efetivo_organico_ausentes_civis = contagens["compge_cmd_sec_cmd_efetivo_organico_ausentes_civis"]

    compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais=compge_cmd_sec_cmd_efetivo_organico_ausentes_oficiais - (compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais + compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais)

    compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos=compge_cmd_sec_cmd_efetivo_organico_ausentes_sargentos - (compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos + compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos)

    compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas=compge_cmd_sec_cmd_efetivo_organico_ausentes_pracas - (compge_cmd_sec_cmd_indisponiveis_diligencias_pracas + compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas)

    compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis=compge_cmd_sec_cmd_efetivo_organico_ausentes_civis - (compge_cmd_sec_cmd_indisponiveis_diligencias_civis + compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis)

    compge_cmd_sec_cmd_existencias_oficiais=(compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos + compge_cmd_sec_cmd_efetivo_adido_oficiais) - (compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais + compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais)

    compge_cmd_sec_cmd_existencias_sargentos=(compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos + compge_cmd_sec_cmd_efetivo_adido_sargentos) - (compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos + compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos)

    compge_cmd_sec_cmd_existencias_pracas=(compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos + compge_cmd_sec_cmd_efetivo_organico_pracas_femininos + compge_cmd_sec_cmd_efetivo_adido_pracas) - (compge_cmd_sec_cmd_indisponiveis_diligencias_pracas + compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas)

    compge_cmd_sec_cmd_existencias_civis=(compge_cmd_sec_cmd_efetivo_organico_civis + compge_cmd_sec_cmd_efetivo_adido_civis) - (compge_cmd_sec_cmd_indisponiveis_diligencias_civis + compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis + compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis + compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis)


    # CompGE - PelAp

    compge_pelap_efetivo_organico_oficiais_masculinos = contagens["compge_pelap_efetivo_organico_oficiais_masculinos"]

    compge_pelap_efetivo_organico_oficiais_femininos = contagens["compge_pelap_efetivo_organico_oficiais_femininos"]

    compge_pelap_efetivo_organico_oficiais=compge_pelap_efetivo_organico_oficiais_masculinos + compge_pelap_efetivo_organico_oficiais_femininos

    compge_pelap_efetivo_organico_sargentos_masculinos = contagens["compge_pelap_efetivo_organico_sargentos_masculinos"]

    compge_pelap_efetivo_organico_sargentos_femininos = contagens["compge_pelap_efetivo_organico_sargentos_femininos"]

    compge_pelap_efetivo_organico_sargentos=compge_pelap_efetivo_organico_sargentos_masculinos + compge_pelap_efetivo_organico_sargentos_femininos

    compge_pelap_efetivo_organico_pracas_masculinos = contagens["compge_pelap_efetivo_organico_pracas_masculinos"]

    compge_pelap_efetivo_organico_pracas_femininos = contagens["compge_pelap_efetivo_organico_pracas_femininos"]

    compge_pelap_efetivo_organico_pracas=compge_pelap_efetivo_organico_pracas_masculinos + compge_pelap_efetivo_organico_pracas_femininos

    compge_pelap_efetivo_organico_civis = contagens["compge_pelap_efetivo_organico_civis"]

    compge_pelap_efetivo_adido_oficiais = contagens["compge_pelap_efetivo_adido_oficiais"]

    compge_pelap_efetivo_adido_sargentos = contagens["compge_pelap_efetivo_adido_sargentos"]

    compge_pelap_efetivo_adido_pracas = contagens["compge_pelap_efetivo_adido_pracas"]

    compge_pelap_efetivo_adido_civis = contagens["compge_pelap_efetivo_adido_civis"]

    compge_pelap_sit_admin_colocado_oficiais = contagens["compge_pelap_sit_admin_colocado_oficiais"]

    compge_pelap_sit_admin_colocado_sargentos = contagens["compge_pelap_sit_admin_colocado_sargentos"]

    compge_pelap_sit_admin_colocado_pracas = contagens["compge_pelap_sit_admin_colocado_pracas"]

    compge_pelap_sit_admin_deslocado_oficiais=compge_pelap_efetivo_organico_oficiais - compge_pelap_sit_admin_colocado_oficiais

    compge_pelap_sit_admin_deslocado_sargentos=compge_pelap_efetivo_organico_sargentos - compge_pelap_sit_admin_colocado_sargentos

    compge_pelap_sit_admin_deslocado_pracas=compge_pelap_efetivo_organico_pracas - compge_pelap_sit_admin_colocado_pracas

    compge_pelap_indisponiveis_diligencias_oficiais = contagens["compge_pelap_indisponiveis_diligencias_oficiais"]

    compge_pelap_indisponiveis_diligencias_sargentos = contagens["compge_pelap_indisponiveis_diligencias_sargentos"]

    compge_pelap_indisponiveis_diligencias_pracas = contagens["compge_pelap_indisponiveis_diligencias_pracas"]

    compge_pelap_indisponiveis_diligencias_civis = contagens["compge_pelap_indisponiveis_diligencias_civis"]

    compge_pelap_indisponiveis_doentes_conv_oficiais = contagens["compge_pelap_indisponiveis_doentes_conv_oficiais"]

    compge_pelap_indisponiveis_doentes_conv_sargentos = contagens["compge_pelap_indisponiveis_doentes_conv_sargentos"]

    compge_pelap_indisponiveis_doentes_conv_pracas = contagens["compge_pelap_indisponiveis_doentes_conv_pracas"]

    compge_pelap_indisponiveis_doentes_conv_civis = contagens["compge_pelap_indisponiveis_doentes_conv_civis"]

    compge_pelap_indisponiveis_licenca_ferias_oficiais = contagens["compge_pelap_indisponiveis_licenca_ferias_oficiais"]

    compge_pelap_indisponiveis_licenca_ferias_sargentos = contagens["compge_pelap_indisponiveis_licenca_ferias_sargentos"]

    compge_pelap_indisponiveis_licenca_ferias_pracas = contagens["compge_pelap_indisponiveis_licenca_ferias_pracas"]

    compge_pelap_indisponiveis_licenca_ferias_civis = contagens["compge_pelap_indisponiveis_licenca_ferias_civis"]

    compge_pelap_efetivo_organico_ausentes_oficiais = contagens["compge_pelap_efetivo_organico_ausentes_oficiais"]

    compge_pelap_efetivo_organico_ausentes_sargentos = contagens["compge_pelap_efetivo_organico_ausentes_sargentos"]

    compge_pelap_efetivo_organico_ausentes_pracas = contagens["compge_pelap_efetivo_organico_ausentes_pracas"]

    compge_pelap_efetivo_organico_ausentes_civis = contagens["compge_pelap_efetivo_organico_ausentes_civis"]

    compge_pelap_indisponiveis_outras_situacoes_oficiais=compge_pelap_efetivo_organico_ausentes_oficiais - (compge_pelap_indisponiveis_diligencias_oficiais + compge_pelap_indisponiveis_doentes_conv_oficiais + compge_pelap_indisponiveis_licenca_ferias_oficiais)

    compge_pelap_indisponiveis_outras_situacoes_sargentos=compge_pelap_efetivo_organico_ausentes_sargentos - (compge_pelap_indisponiveis_diligencias_sargentos + compge_pelap_indisponiveis_doentes_conv_sargentos + compge_pelap_indisponiveis_licenca_ferias_sargentos)

    compge_pelap_indisponiveis_outras_situacoes_pracas=compge_pelap_efetivo_organico_ausentes_pracas - (compge_pelap_indisponiveis_diligencias_pracas + compge_pelap_indisponiveis_doentes_conv_pracas + compge_pelap_indisponiveis_licenca_ferias_pracas)

    compge_pelap_indisponiveis_outras_situacoes_civis=compge_pelap_efetivo_organico_ausentes_civis - (compge_pelap_indisponiveis_diligencias_civis + compge_pelap_indisponiveis_doentes_conv_civis + compge_pelap_indisponiveis_licenca_ferias_civis)

    compge_pelap_existencias_oficiais=(compge_pelap_efetivo_organico_oficiais_masculinos + compge_pelap_efetivo_organico_oficiais_femininos + compge_pelap_efetivo_adido_oficiais) - (compge_pelap_indisponiveis_diligencias_oficiais + compge_pelap_indisponiveis_doentes_conv_oficiais + compge_pelap_indisponiveis_licenca_ferias_oficiais + compge_pelap_indisponiveis_outras_situacoes_oficiais)

    compge_pelap_existencias_sargentos=(compge_pelap_efetivo_organico_sargentos_masculinos + compge_pelap_efetivo_organico_sargentos_femininos + compge_pelap_efetivo_adido_sargentos) - (compge_pelap_indisponiveis_diligencias_sargentos + compge_pelap_indisponiveis_doentes_conv_sargentos + compge_pelap_indisponiveis_licenca_ferias_sargentos + compge_pelap_indisponiveis_outras_situacoes_sargentos)

    compge_pelap_existencias_pracas=(compge_pelap_efetivo_organico_pracas_masculinos + compge_pelap_efetivo_organico_pracas_femininos + compge_pelap_efetivo_adido_pracas) - (compge_pelap_indisponiveis_diligencias_pracas + compge_pelap_indisponiveis_doentes_conv_pracas + compge_pelap_indisponiveis_licenca_ferias_pracas + compge_pelap_indisponiveis_outras_situacoes_pracas)

    compge_pelap_existencias_civis=(compge_pelap_efetivo_organico_civis + compge_pelap_efetivo_adido_civis) - (compge_pelap_indisponiveis_diligencias_civis + compge_pelap_indisponiveis_doentes_conv_civis + compge_pelap_indisponiveis_licenca_ferias_civis + compge_pelap_indisponiveis_outras_situacoes_civis)


    # CompGE - PelGE Méd

    compge_pelge_med_efetivo_organico_oficiais_masculinos = contagens["compge_pelge_med_efetivo_organico_oficiais_masculinos"]

    compge_pelge_med_efetivo_organico_oficiais_femininos = contagens["compge_pelge_med_efetivo_organico_oficiais_femininos"]

    compge_pelge_med_efetivo_organico_oficiais=compge_pelge_med_efetivo_organico_oficiais_masculinos + compge_pelge_med_efetivo_organico_oficiais_femininos

    compge_pelge_med_efetivo_organico_sargentos_masculinos = contagens["compge_pelge_med_efetivo_organico_sargentos_masculinos"]

    compge_pelge_med_efetivo_organico_sargentos_femininos = contagens["compge_pelge_med_efetivo_organico_sargentos_femininos"]

    compge_pelge_med_efetivo_organico_sargentos=compge_pelge_med_efetivo_organico_sargentos_masculinos + compge_pelge_med_efetivo_organico_sargentos_femininos

    compge_pelge_med_efetivo_organico_pracas_masculinos = contagens["compge_pelge_med_efetivo_organico_pracas_masculinos"]

    compge_pelge_med_efetivo_organico_pracas_femininos = contagens["compge_pelge_med_efetivo_organico_pracas_femininos"]

    compge_pelge_med_efetivo_organico_pracas=compge_pelge_med_efetivo_organico_pracas_masculinos + compge_pelge_med_efetivo_organico_pracas_femininos

    compge_pelge_med_efetivo_organico_civis = contagens["compge_pelge_med_efetivo_organico_civis"]

    compge_pelge_med_efetivo_adido_oficiais = contagens["compge_pelge_med_efetivo_adido_oficiais"]

    compge_pelge_med_efetivo_adido_sargentos = contagens["compge_pelge_med_efetivo_adido_sargentos"]

    compge_pelge_med_efetivo_adido_pracas = contagens["compge_pelge_med_efetivo_adido_pracas"]

    compge_pelge_med_efetivo_adido_civis = contagens["compge_pelge_med_efetivo_adido_civis"]

    compge_pelge_med_sit_admin_colocado_oficiais = contagens["compge_pelge_med_sit_admin_colocado_oficiais"]

    compge_pelge_med_sit_admin_colocado_sargentos = contagens["compge_pelge_med_sit_admin_colocado_sargentos"]

    compge_pelge_med_sit_admin_colocado_pracas = contagens["compge_pelge_med_sit_admin_colocado_pracas"]

    compge_pelge_med_sit_admin_deslocado_oficiais=compge_pelge_med_efetivo_organico_oficiais - compge_pelge_med_sit_admin_colocado_oficiais

    compge_pelge_med_sit_admin_deslocado_sargentos=compge_pelge_med_efetivo_organico_sargentos - compge_pelge_med_sit_admin_colocado_sargentos

    compge_pelge_med_sit_admin_deslocado_pracas=compge_pelge_med_efetivo_organico_pracas - compge_pelge_med_sit_admin_colocado_pracas

    compge_pelge_med_indisponiveis_diligencias_oficiais = contagens["compge_pelge_med_indisponiveis_diligencias_oficiais"]

    compge_pelge_med_indisponiveis_diligencias_sargentos = contagens["compge_pelge_med_indisponiveis_diligencias_sargentos"]

    compge_pelge_med_indisponiveis_diligencias_pracas = contagens["compge_pelge_med_indisponiveis_diligencias_pracas"]

    compge_pelge_med_indisponiveis_diligencias_civis = contagens["compge_pelge_med_indisponiveis_diligencias_civis"]

    compge_pelge_med_indisponiveis_doentes_conv_oficiais = contagens["compge_pelge_med_indisponiveis_doentes_conv_oficiais"]

    compge_pelge_med_indisponiveis_doentes_conv_sargentos = contagens["compge_pelge_med_indisponiveis_doentes_conv_sargentos"]

    compge_pelge_med_indisponiveis_doentes_conv_pracas = contagens["compge_pelge_med_indisponiveis_doentes_conv_pracas"]

    compge_pelge_med_indisponiveis_doentes_conv_civis = contagens["compge_pelge_med_indisponiveis_doentes_conv_civis"]

    compge_pelge_med_indisponiveis_licenca_ferias_oficiais = contagens["compge_pelge_med_indisponiveis_licenca_ferias_oficiais"]

    compge_pelge_med_indisponiveis_licenca_ferias_sargentos = contagens["compge_pelge_med_indisponiveis_licenca_ferias_sargentos"]

    compge_pelge_med_indisponiveis_licenca_ferias_pracas = contagens["compge_pelge_med_indisponiveis_licenca_ferias_pracas"]

    compge_pelge_med_indisponiveis_licenca_ferias_civis = contagens["compge_pelge_med_indisponiveis_licenca_ferias_civis"]

    compge_pelge_med_efetivo_organico_ausentes_oficiais = contagens["compge_pelge_med_efetivo_organico_ausentes_oficiais"]

    compge_pelge_med_efetivo_organico_ausentes_sargentos = contagens["compge_pelge_med_efetivo_organico_ausentes_sargentos"]

    compge_pelge_med_efetivo_organico_ausentes_pracas = contagens["compge_pelge_med_efetivo_organico_ausentes_pracas"]

    compge_pelge_med_efetivo_organico_ausentes_civis = contagens["compge_pelge_med_efetivo_organico_ausentes_civis"]

    compge_pelge_med_indisponiveis_outras_situacoes_oficiais=compge_pelge_med_efetivo_organico_ausentes_oficiais - (compge_pelge_med_indisponiveis_diligencias_oficiais + compge_pelge_med_indisponiveis_doentes_conv_oficiais + compge_pelge_med_indisponiveis_licenca_ferias_oficiais)

    compge_pelge_med_indisponiveis_outras_situacoes_sargentos=compge_pelge_med_efetivo_organico_ausentes_sargentos - (compge_pelge_med_indisponiveis_diligencias_sargentos + compge_pelge_med_indisponiveis_doentes_conv_sargentos + compge_pelge_med_indisponiveis_licenca_ferias_sargentos)

    compge_pelge_med_indisponiveis_outras_situacoes_pracas=compge_pelge_med_efetivo_organico_ausentes_pracas - (compge_pelge_med_indisponiveis_diligencias_pracas + compge_pelge_med_indisponiveis_doentes_conv_pracas + compge_pelge_med_indisponiveis_licenca_ferias_pracas)

    compge_pelge_med_indisponiveis_outras_situacoes_civis=compge_pelge_med_efetivo_organico_ausentes_civis - (compge_pelge_med_indisponiveis_diligencias_civis + compge_pelge_med_indisponiveis_doentes_conv_civis + compge_pelge_med_indisponiveis_licenca_ferias_civis)

    compge_pelge_med_existencias_oficiais=(compge_pelge_med_efetivo_organico_oficiais_masculinos + compge_pelge_med_efetivo_organico_oficiais_femininos + compge_pelge_med_efetivo_adido_oficiais) - (compge_pelge_med_indisponiveis_diligencias_oficiais + compge_pelge_med_indisponiveis_doentes_conv_oficiais + compge_pelge_med_indisponiveis_licenca_ferias_oficiais + compge_pelge_med_indisponiveis_outras_situacoes_oficiais)

    compge_pelge_med_existencias_sargentos=(compge_pelge_med_efetivo_organico_sargentos_masculinos + compge_pelge_med_efetivo_organico_sargentos_femininos + compge_pelge_med_efetivo_adido_sargentos) - (compge_pelge_med_indisponiveis_diligencias_sargentos + compge_pelge_med_indisponiveis_doentes_conv_sargentos + compge_pelge_med_indisponiveis_licenca_ferias_sargentos + compge_pelge_med_indisponiveis_outras_situacoes_sargentos)

    compge_pelge_med_existencias_pracas=(compge_pelge_med_efetivo_organico_pracas_masculinos + compge_pelge_med_efetivo_organico_pracas_femininos + compge_pelge_med_efetivo_adido_pracas) - (compge_pelge_med_indisponiveis_diligencias_pracas + compge_pelge_med_indisponiveis_doentes_conv_pracas + compge_pelge_med_indisponiveis_licenca_ferias_pracas + compge_pelge_med_indisponiveis_outras_situacoes_pracas)

    compge_pelge_med_existencias_civis=(compge_pelge_med_efetivo_organico_civis + compge_pelge_med_efetivo_adido_civis) - (compge_pelge_med_indisponiveis_diligencias_civis + compge_pelge_med_indisponiveis_doentes_conv_civis + compge_pelge_med_indisponiveis_licenca_ferias_civis + compge_pelge_med_indisponiveis_outras_situacoes_civis)

    # CompGE - PelGE Lig

    compge_pelge_lig_efetivo_organico_oficiais_masculinos = contagens["compge_pelge_lig_efetivo_organico_oficiais_masculinos"]

    compge_pelge_lig_efetivo_organico_oficiais_femininos = contagens["compge_pelge_lig_efetivo_organico_oficiais_femininos"]

    compge_pelge_lig_efetivo_organico_oficiais=compge_pelge_lig_efetivo_organico_oficiais_masculinos + compge_pelge_lig_efetivo_organico_oficiais_femininos

    compge_pelge_lig_efetivo_organico_sargentos_masculinos = contagens["compge_pelge_lig_efetivo_organico_sargentos_masculinos"]

    compge_pelge_lig_efetivo_organico_sargentos_femininos = contagens["compge_pelge_lig_efetivo_organico_sargentos_femininos"]

    compge_pelge_lig_efetivo_organico_sargentos=compge_pelge_lig_efetivo_organico_sargentos_masculinos + compge_pelge_lig_efetivo_organico_sargentos_femininos

    compge_pelge_lig_efetivo_organico_pracas_masculinos = contagens["compge_pelge_lig_efetivo_organico_pracas_masculinos"]

    compge_pelge_lig_efetivo_organico_pracas_femininos = contagens["compge_pelge_lig_efetivo_organico_pracas_femininos"]

    compge_pelge_lig_efetivo_organico_pracas=compge_pelge_lig_efetivo_organico_pracas_masculinos + compge_pelge_lig_efetivo_organico_pracas_femininos

    compge_pelge_lig_efetivo_organico_civis = contagens["compge_pelge_lig_efetivo_organico_civis"]

    compge_pelge_lig_efetivo_adido_oficiais = contagens["compge_pelge_lig_efetivo_adido_oficiais"]

    compge_pelge_lig_efetivo_adido_sargentos = contagens["compge_pelge_lig_efetivo_adido_sargentos"]

    compge_pelge_lig_efetivo_adido_pracas = contagens["compge_pelge_lig_efetivo_adido_pracas"]

    compge_pelge_lig_efetivo_adido_civis = contagens["compge_pelge_lig_efetivo_adido_civis"]

    compge_pelge_lig_sit_admin_colocado_oficiais = contagens["compge_pelge_lig_sit_admin_colocado_oficiais"]

    compge_pelge_lig_sit_admin_colocado_sargentos = contagens["compge_pelge_lig_sit_admin_colocado_sargentos"]

    compge_pelge_lig_sit_admin_colocado_pracas = contagens["compge_pelge_lig_sit_admin_colocado_pracas"]

    compge_pelge_lig_sit_admin_deslocado_oficiais=compge_pelge_lig_efetivo_organico_oficiais - compge_pelge_lig_sit_admin_colocado_oficiais

    compge_pelge_lig_sit_admin_deslocado_sargentos=compge_pelge_lig_efetivo_organico_sargentos - compge_pelge_lig_sit_admin_colocado_sargentos

    compge_pelge_lig_sit_admin_deslocado_pracas=compge_pelge_lig_efetivo_organico_pracas - compge_pelge_lig_sit_admin_colocado_pracas

    compge_pelge_lig_indisponiveis_diligencias_oficiais = contagens["compge_pelge_lig_indisponiveis_diligencias_oficiais"]

    compge_pelge_lig_indisponiveis_diligencias_sargentos = contagens["compge_pelge_lig_indisponiveis_diligencias_sargentos"]

    compge_pelge_lig_indisponiveis_diligencias_pracas = contagens["compge_pelge_lig_indisponiveis_diligencias_pracas"]

    compge_pelge_lig_indisponiveis_diligencias_civis = contagens["compge_pelge_lig_indisponiveis_diligencias_civis"]

    compge_pelge_lig_indisponiveis_doentes_conv_oficiais = contagens["compge_pelge_lig_indisponiveis_doentes_conv_oficiais"]

    compge_pelge_lig_indisponiveis_doentes_conv_sargentos = contagens["compge_pelge_lig_indisponiveis_doentes_conv_sargentos"]

    compge_pelge_lig_indisponiveis_doentes_conv_pracas = contagens["compge_pelge_lig_indisponiveis_doentes_conv_pracas"]

    compge_pelge_lig_indisponiveis_doentes_conv_civis = contagens["compge_pelge_lig_indisponiveis_doentes_conv_civis"]

    compge_pelge_lig_indisponiveis_licenca_ferias_oficiais = contagens["compge_pelge_lig_indisponiveis_licenca_ferias_oficiais"]

    compge_pelge_lig_indisponiveis_licenca_ferias_sargentos = contagens["compge_pelge_lig_indisponiveis_licenca_ferias_sargentos"]

    compge_pelge_lig_indisponiveis_licenca_ferias_pracas = contagens["compge_pelge_lig_indisponiveis_licenca_ferias_pracas"]

    compge_pelge_lig_indisponiveis_licenca_ferias_civis = contagens["compge_pelge_lig_indisponiveis_licenca_ferias_civis"]

    compge_pelge_lig_efetivo_organico_ausentes_oficiais = contagens["compge_pelge_lig_efetivo_organico_ausentes_oficiais"]

    compge_pelge_lig_efetivo_organico_ausentes_sargentos = contagens["compge_pelge_lig_efetivo_organico_ausentes_sargentos"]

    compge_pelge_lig_efetivo_organico_ausentes_pracas = contagens["compge_pelge_lig_efetivo_organico_ausentes_pracas"]

    compge_pelge_lig_efetivo_organico_ausentes_civis = contagens["compge_pelge_lig_efetivo_organico_ausentes_civis"]

    compge_pelge_lig_indisponiveis_outras_situacoes_oficiais=compge_pelge_lig_efetivo_organico_ausentes_oficiais - (compge_pelge_lig_indisponiveis_diligencias_oficiais + compge_pelge_lig_indisponiveis_doentes_conv_oficiais + compge_pelge_lig_indisponiveis_licenca_ferias_oficiais)
    compge_pelge_lig_indisponiveis_outras_situacoes_sargentos=compge_pelge_lig_efetivo_organico_ausentes_sargentos - (compge_pelge_lig_indisponiveis_diligencias_sargentos + compge_pelge_lig_indisponiveis_doentes_conv_sargentos + compge_pelge_lig_indisponiveis_licenca_ferias_sargentos)
    compge_pelge_lig_indisponiveis_outras_situacoes_pracas=compge_pelge_lig_efetivo_organico_ausentes_pracas - (compge_pelge_lig_indisponiveis_diligencias_pracas + compge_pelge_lig_indisponiveis_doentes_conv_pracas + compge_pelge_lig_indisponiveis_licenca_ferias_pracas)
    compge_pelge_lig_indisponiveis_outras_situacoes_civis=compge_pelge_lig_efetivo_organico_ausentes_civis - (compge_pelge_lig_indisponiveis_diligencias_civis + compge_pelge_lig_indisponiveis_doentes_conv_civis + compge_pelge_lig_indisponiveis_licenca_ferias_civis)
    compge_pelge_lig_existencias_oficiais=(compge_pelge_lig_efetivo_organico_oficiais_masculinos + compge_pelge_lig_efetivo_organico_oficiais_femininos + compge_pelge_lig_efetivo_adido_oficiais) - (compge_pelge_lig_indisponiveis_diligencias_oficiais + compge_pelge_lig_indisponiveis_doentes_conv_oficiais + compge_pelge_lig_indisponiveis_licenca_ferias_oficiais + compge_pelge_lig_indisponiveis_outras_situacoes_oficiais)
    compge_pelge_lig_existencias_sargentos=(compge_pelge_lig_efetivo_organico_sargentos_masculinos + compge_pelge_lig_efetivo_organico_sargentos_femininos + compge_pelge_lig_efetivo_adido_sargentos) - (compge_pelge_lig_indisponiveis_diligencias_sargentos + compge_pelge_lig_indisponiveis_doentes_conv_sargentos + compge_pelge_lig_indisponiveis_licenca_ferias_sargentos + compge_pelge_lig_indisponiveis_outras_situacoes_sargentos)
    compge_pelge_lig_existencias_pracas=(compge_pelge_lig_efetivo_organico_pracas_masculinos + compge_pelge_lig_efetivo_organico_pracas_femininos + compge_pelge_lig_efetivo_adido_pracas) - (compge_pelge_lig_indisponiveis_diligencias_pracas + compge_pelge_lig_indisponiveis_doentes_conv_pracas + compge_pelge_lig_indisponiveis_licenca_ferias_pracas + compge_pelge_lig_indisponiveis_outras_situacoes_pracas)
    compge_pelge_lig_existencias_civis=(compge_pelge_lig_efetivo_organico_civis + compge_pelge_lig_efetivo_adido_civis) - (compge_pelge_lig_indisponiveis_diligencias_civis + compge_pelge_lig_indisponiveis_doentes_conv_civis + compge_pelge_lig_indisponiveis_licenca_ferias_civis + compge_pelge_lig_indisponiveis_outras_situacoes_civis)

    compge_geral_soma_efetivo_organico_oficiais_masculinos=compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos + compge_pelap_efetivo_organico_oficiais_masculinos + compge_pelge_med_efetivo_organico_oficiais_masculinos + compge_pelge_lig_efetivo_organico_oficiais_masculinos
    compge_geral_soma_efetivo_organico_oficiais_femininos=compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos + compge_pelap_efetivo_organico_oficiais_femininos + compge_pelge_med_efetivo_organico_oficiais_femininos + compge_pelge_lig_efetivo_organico_oficiais_femininos
    compge_geral_soma_efetivo_organico_sargentos_masculinos=compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos + compge_pelap_efetivo_organico_sargentos_masculinos + compge_pelge_med_efetivo_organico_sargentos_masculinos + compge_pelge_lig_efetivo_organico_sargentos_masculinos
    compge_geral_soma_efetivo_organico_sargentos_femininos=compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos + compge_pelap_efetivo_organico_sargentos_femininos + compge_pelge_med_efetivo_organico_sargentos_femininos + compge_pelge_lig_efetivo_organico_sargentos_femininos
    compge_geral_soma_efetivo_organico_pracas_masculinos=compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos + compge_pelap_efetivo_organico_pracas_masculinos + compge_pelge_med_efetivo_organico_pracas_masculinos + compge_pelge_lig_efetivo_organico_pracas_masculinos
    compge_geral_soma_efetivo_organico_pracas_femininos=compge_cmd_sec_cmd_efetivo_organico_pracas_femininos + compge_pelap_efetivo_organico_pracas_femininos + compge_pelge_med_efetivo_organico_pracas_femininos + compge_pelge_lig_efetivo_organico_pracas_femininos
    compge_geral_soma_efetivo_organico_civis=compge_cmd_sec_cmd_efetivo_organico_civis + compge_pelap_efetivo_organico_civis + compge_pelge_med_efetivo_organico_civis + compge_pelge_lig_efetivo_organico_civis

    compge_geral_soma_efetivo_adido_oficiais=compge_cmd_sec_cmd_efetivo_adido_oficiais + compge_pelap_efetivo_adido_oficiais + compge_pelge_med_efetivo_adido_oficiais + compge_pelge_lig_efetivo_adido_oficiais
    compge_geral_soma_efetivo_adido_sargentos=compge_cmd_sec_cmd_efetivo_adido_sargentos + compge_pelap_efetivo_adido_sargentos + compge_pelge_med_efetivo_adido_sargentos + compge_pelge_lig_efetivo_adido_sargentos
    compge_geral_soma_efetivo_adido_pracas=compge_cmd_sec_cmd_efetivo_adido_pracas + compge_pelap_efetivo_adido_pracas + compge_pelge_med_efetivo_adido_pracas + compge_pelge_lig_efetivo_adido_pracas
    compge_geral_soma_efetivo_adido_civis=compge_cmd_sec_cmd_efetivo_adido_civis + compge_pelap_efetivo_adido_civis + compge_pelge_med_efetivo_adido_civis + compge_pelge_lig_efetivo_adido_civis

    compge_geral_soma_sit_admin_colocado_oficiais=compge_cmd_sec_cmd_sit_admin_colocado_oficiais + compge_pelap_sit_admin_colocado_oficiais + compge_pelge_med_sit_admin_colocado_oficiais + compge_pelge_lig_sit_admin_colocado_oficiais
    compge_geral_soma_sit_admin_colocado_sargentos=compge_cmd_sec_cmd_sit_admin_colocado_sargentos + compge_pelap_sit_admin_colocado_sargentos + compge_pelge_med_sit_admin_colocado_sargentos + compge_pelge_lig_sit_admin_colocado_sargentos
    compge_geral_soma_sit_admin_colocado_pracas=compge_cmd_sec_cmd_sit_admin_colocado_pracas + compge_pelap_sit_admin_colocado_pracas + compge_pelge_med_sit_admin_colocado_pracas + compge_pelge_lig_sit_admin_colocado_pracas

    compge_geral_soma_sit_admin_deslocado_oficiais=compge_cmd_sec_cmd_sit_admin_deslocado_oficiais + compge_pelap_sit_admin_deslocado_oficiais + compge_pelge_med_sit_admin_deslocado_oficiais + compge_pelge_lig_sit_admin_deslocado_oficiais
    compge_geral_soma_sit_admin_deslocado_sargentos=compge_cmd_sec_cmd_sit_admin_deslocado_sargentos + compge_pelap_sit_admin_deslocado_sargentos + compge_pelge_med_sit_admin_deslocado_sargentos + compge_pelge_lig_sit_admin_deslocado_sargentos
    compge_geral_soma_sit_admin_deslocado_pracas=compge_cmd_sec_cmd_sit_admin_deslocado_pracas + compge_pelap_sit_admin_deslocado_pracas + compge_pelge_med_sit_admin_deslocado_pracas + compge_pelge_lig_sit_admin_deslocado_pracas

    compge_geral_soma_indisponiveis_diligencias_oficiais=compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais + compge_pelap_indisponiveis_diligencias_oficiais + compge_pelge_med_indisponiveis_diligencias_oficiais + compge_pelge_lig_indisponiveis_diligencias_oficiais
    compge_geral_soma_indisponiveis_diligencias_sargentos=compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos + compge_pelap_indisponiveis_diligencias_sargentos + compge_pelge_med_indisponiveis_diligencias_sargentos + compge_pelge_lig_indisponiveis_diligencias_sargentos
    compge_geral_soma_indisponiveis_diligencias_pracas=compge_cmd_sec_cmd_indisponiveis_diligencias_pracas + compge_pelap_indisponiveis_diligencias_pracas + compge_pelge_med_indisponiveis_diligencias_pracas + compge_pelge_lig_indisponiveis_diligencias_pracas
    compge_geral_soma_indisponiveis_diligencias_civis=compge_cmd_sec_cmd_indisponiveis_diligencias_civis + compge_pelap_indisponiveis_diligencias_civis + compge_pelge_med_indisponiveis_diligencias_civis + compge_pelge_lig_indisponiveis_diligencias_civis

    compge_geral_soma_indisponiveis_doentes_conv_oficiais=compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + compge_pelap_indisponiveis_doentes_conv_oficiais + compge_pelge_med_indisponiveis_doentes_conv_oficiais + compge_pelge_lig_indisponiveis_doentes_conv_oficiais
    compge_geral_soma_indisponiveis_doentes_conv_sargentos=compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + compge_pelap_indisponiveis_doentes_conv_sargentos + compge_pelge_med_indisponiveis_doentes_conv_sargentos + compge_pelge_lig_indisponiveis_doentes_conv_sargentos
    compge_geral_soma_indisponiveis_doentes_conv_pracas=compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas + compge_pelap_indisponiveis_doentes_conv_pracas + compge_pelge_med_indisponiveis_doentes_conv_pracas + compge_pelge_lig_indisponiveis_doentes_conv_pracas
    compge_geral_soma_indisponiveis_doentes_conv_civis=compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis + compge_pelap_indisponiveis_doentes_conv_civis + compge_pelge_med_indisponiveis_doentes_conv_civis + compge_pelge_lig_indisponiveis_doentes_conv_civis

    compge_geral_soma_indisponiveis_licenca_ferias_oficiais=compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + compge_pelap_indisponiveis_licenca_ferias_oficiais + compge_pelge_med_indisponiveis_licenca_ferias_oficiais + compge_pelge_lig_indisponiveis_licenca_ferias_oficiais
    compge_geral_soma_indisponiveis_licenca_ferias_sargentos=compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + compge_pelap_indisponiveis_licenca_ferias_sargentos + compge_pelge_med_indisponiveis_licenca_ferias_sargentos + compge_pelge_lig_indisponiveis_licenca_ferias_sargentos
    compge_geral_soma_indisponiveis_licenca_ferias_pracas=compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + compge_pelap_indisponiveis_licenca_ferias_pracas + compge_pelge_med_indisponiveis_licenca_ferias_pracas + compge_pelge_lig_indisponiveis_licenca_ferias_pracas
    compge_geral_soma_indisponiveis_licenca_ferias_civis=compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis + compge_pelap_indisponiveis_licenca_ferias_civis + compge_pelge_med_indisponiveis_licenca_ferias_civis + compge_pelge_lig_indisponiveis_licenca_ferias_civis

    compge_geral_soma_indisponiveis_outras_situacoes_oficiais=compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais + compge_pelap_indisponiveis_outras_situacoes_oficiais + compge_pelge_med_indisponiveis_outras_situacoes_oficiais + compge_pelge_lig_indisponiveis_outras_situacoes_oficiais
    compge_geral_soma_indisponiveis_outras_situacoes_sargentos=compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos + compge_pelap_indisponiveis_outras_situacoes_sargentos + compge_pelge_med_indisponiveis_outras_situacoes_sargentos + compge_pelge_lig_indisponiveis_outras_situacoes_sargentos
    compge_geral_soma_indisponiveis_outras_situacoes_pracas=compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas + compge_pelap_indisponiveis_outras_situacoes_pracas + compge_pelge_med_indisponiveis_outras_situacoes_pracas + compge_pelge_lig_indisponiveis_outras_situacoes_pracas
    compge_geral_soma_indisponiveis_outras_situacoes_civis=compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis + compge_pelap_indisponiveis_outras_situacoes_civis + compge_pelge_med_indisponiveis_outras_situacoes_civis + compge_pelge_lig_indisponiveis_outras_situacoes_civis

    compge_geral_soma_existencias_oficiais=compge_cmd_sec_cmd_existencias_oficiais + compge_pelap_existencias_oficiais + compge_pelge_med_existencias_oficiais + compge_pelge_lig_existencias_oficiais
    compge_geral_soma_existencias_sargentos=compge_cmd_sec_cmd_existencias_sargentos + compge_pelap_existencias_sargentos + compge_pelge_med_existencias_sargentos + compge_pelge_lig_existencias_sargentos
    compge_geral_soma_existencias_pracas=compge_cmd_sec_cmd_existencias_pracas + compge_pelap_existencias_pracas + compge_pelge_med_existencias_pracas + compge_pelge_lig_existencias_pracas
    compge_geral_soma_existencias_civis=compge_cmd_sec_cmd_existencias_civis + compge_pelap_existencias_civis + compge_pelge_med_existencias_civis + compge_pelge_lig_existencias_civis

    compge_geral_soma_efetivo_organico=compge_geral_soma_efetivo_organico_oficiais_masculinos + compge_geral_soma_efetivo_organico_oficiais_femininos + compge_geral_soma_efetivo_organico_sargentos_masculinos + compge_geral_soma_efetivo_organico_sargentos_femininos + compge_geral_soma_efetivo_organico_pracas_masculinos + compge_geral_soma_efetivo_organico_pracas_femininos + compge_geral_soma_efetivo_organico_civis
    compge_geral_soma_efetivo_adido=compge_geral_soma_efetivo_adido_oficiais + compge_geral_soma_efetivo_adido_sargentos + compge_geral_soma_efetivo_adido_pracas + compge_geral_soma_efetivo_adido_civis
    compge_geral_soma_sit_admin_colocado=compge_geral_soma_sit_admin_colocado_oficiais + compge_geral_soma_sit_admin_colocado_sargentos + compge_geral_soma_sit_admin_colocado_pracas
    compge_geral_soma_sit_admin_deslocado=compge_geral_soma_sit_admin_deslocado_oficiais + compge_geral_soma_sit_admin_deslocado_sargentos + compge_geral_soma_sit_admin_deslocado_pracas
    compge_geral_soma_indisponiveis_diligencias=compge_geral_soma_indisponiveis_diligencias_oficiais + compge_geral_soma_indisponiveis_diligencias_sargentos + compge_geral_soma_indisponiveis_diligencias_pracas + compge_geral_soma_indisponiveis_diligencias_civis
    compge_geral_soma_indisponiveis_doentes_conv=compge_geral_soma_indisponiveis_doentes_conv_oficiais + compge_geral_soma_indisponiveis_doentes_conv_sargentos + compge_geral_soma_indisponiveis_doentes_conv_pracas + compge_geral_soma_indisponiveis_doentes_conv_civis
    compge_geral_soma_indisponiveis_licenca_ferias=compge_geral_soma_indisponiveis_licenca_ferias_oficiais + compge_geral_soma_indisponiveis_licenca_ferias_sargentos + compge_geral_soma_indisponiveis_licenca_ferias_pracas + compge_geral_soma_indisponiveis_licenca_ferias_civis
    compge_geral_soma_indisponiveis_outras_situacoes=compge_geral_soma_indisponiveis_outras_situacoes_oficiais + compge_geral_soma_indisponiveis_outras_situacoes_sargentos + compge_geral_soma_indisponiveis_outras_situacoes_pracas + compge_geral_soma_indisponiveis_outras_situacoes_civis
    compge_geral_soma_existencias=compge_geral_soma_existencias_oficiais + compge_geral_soma_existencias_sargentos + compge_geral_soma_existencias_pracas + compge_geral_soma_existencias_civis

    # CMD / Sec CMD

    cmd_sec_cmd_efetivo_organico_oficiais_masculinos = contagens["cmd_sec_cmd_efetivo_organico_oficiais_masculinos"]

    cmd_sec_cmd_efetivo_organico_oficiais_femininos = contagens["cmd_sec_cmd_efetivo_organico_oficiais_femininos"]

    cmd_sec_cmd_efetivo_organico_oficiais = cmd_sec_cmd_efetivo_organico_oficiais_masculinos + cmd_sec_cmd_efetivo_organico_oficiais_femininos

    cmd_sec_cmd_efetivo_organico_sargentos_masculinos = contagens["cmd_sec_cmd_efetivo_organico_sargentos_masculinos"]

    cmd_sec_cmd_efetivo_organico_sargentos_femininos = contagens["cmd_sec_cmd_efetivo_organico_sargentos_femininos"]

    cmd_sec_cmd_efetivo_organico_sargentos = cmd_sec_cmd_efetivo_organico_sargentos_masculinos + cmd_sec_cmd_efetivo_organico_sargentos_femininos

    cmd_sec_cmd_efetivo_organico_pracas_masculinos = contagens["cmd_sec_cmd_efetivo_organico_pracas_masculinos"]

    cmd_sec_cmd_efetivo_organico_pracas_femininos = contagens["cmd_sec_cmd_efetivo_organico_pracas_femininos"]

    cmd_sec_cmd_efetivo_organico_pracas = cmd_sec_cmd_efetivo_organico_pracas_masculinos + cmd_sec_cmd_efetivo_organico_pracas_femininos

    cmd_sec_cmd_efetivo_organico_civis = contagens["cmd_sec_cmd_efetivo_organico_civis"]

    cmd_sec_cmd_efetivo_adido_oficiais = contagens["cmd_sec_cmd_efetivo_adido_oficiais"]

    cmd_sec_cmd_efetivo_adido_sargentos = contagens["cmd_sec_cmd_efetivo_adido_sargentos"]

    cmd_sec_cmd_efetivo_adido_pracas = contagens["cmd_sec_cmd_efetivo_adido_pracas"]

    cmd_sec_cmd_efetivo_adido_civis = contagens["cmd_sec_cmd_efetivo_adido_civis"]

    cmd_sec_cmd_sit_admin_colocado_oficiais = contagens["cmd_sec_cmd_sit_admin_colocado_oficiais"]

    cmd_sec_cmd_sit_admin_colocado_sargentos = contagens["cmd_sec_cmd_sit_admin_colocado_sargentos"]

    cmd_sec_cmd_sit_admin_colocado_pracas = contagens["cmd_sec_cmd_sit_admin_colocado_pracas"]

    cmd_sec_cmd_sit_admin_deslocado_oficiais = cmd_sec_cmd_efetivo_organico_oficiais - cmd_sec_cmd_sit_admin_colocado_oficiais

    cmd_sec_cmd_sit_admin_deslocado_sargentos = cmd_sec_cmd_efetivo_organico_sargentos - cmd_sec_cmd_sit_admin_colocado_sargentos

    cmd_sec_cmd_sit_admin_deslocado_pracas = cmd_sec_cmd_efetivo_organico_pracas - cmd_sec_cmd_sit_admin_colocado_pracas

    cmd_sec_cmd_indisponiveis_diligencias_oficiais = contagens["cmd_sec_cmd_indisponiveis_diligencias_oficiais"]

    cmd_sec_cmd_indisponiveis_diligencias_sargentos = contagens["cmd_sec_cmd_indisponiveis_diligencias_sargentos"]

    cmd_sec_cmd_indisponiveis_diligencias_pracas = contagens["cmd_sec_cmd_indisponiveis_diligencias_pracas"]

    cmd_sec_cmd_indisponiveis_diligencias_civis = contagens["cmd_sec_cmd_indisponiveis_diligencias_civis"]

    cmd_sec_cmd_indisponiveis_doentes_conv_oficiais = contagens["cmd_sec_cmd_indisponiveis_doentes_conv_oficiais"]

    cmd_sec_cmd_indisponiveis_doentes_conv_sargentos = contagens["cmd_sec_cmd_indisponiveis_doentes_conv_sargentos"]

    cmd_sec_cmd_indisponiveis_doentes_conv_pracas = contagens["cmd_sec_cmd_indisponiveis_doentes_conv_pracas"]

    cmd_sec_cmd_indisponiveis_doentes_conv_civis = contagens["cmd_sec_cmd_indisponiveis_doentes_conv_civis"]

    cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais = contagens["cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais"]

    cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos = contagens["cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos"]

    cmd_sec_cmd_indisponiveis_licenca_ferias_pracas = contagens["cmd_sec_cmd_indisponiveis_licenca_ferias_pracas"]

    cmd_sec_cmd_indisponiveis_licenca_ferias_civis = contagens["cmd_sec_cmd_indisponiveis_licenca_ferias_civis"]

    cmd_sec_cmd_efetivo_organico_ausentes_oficiais = contagens["cmd_sec_cmd_efetivo_organico_ausentes_oficiais"]

    cmd_sec_cmd_efetivo_organico_ausentes_sargentos = contagens["cmd_sec_cmd_efetivo_organico_ausentes_sargentos"]

    cmd_sec_cmd_efetivo_organico_ausentes_pracas = contagens["cmd_sec_cmd_efetivo_organico_ausentes_pracas"]

    cmd_sec_cmd_efetivo_organico_ausentes_civis = contagens["cmd_sec_cmd_efetivo_organico_ausentes_civis"]

    cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais = cmd_sec_cmd_efetivo_organico_ausentes_oficiais - (cmd_sec_cmd_indisponiveis_diligencias_oficiais + cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais)

    cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos = cmd_sec_cmd_efetivo_organico_ausentes_sargentos - (cmd_sec_cmd_indisponiveis_diligencias_sargentos + cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos)

    cmd_sec_cmd_indisponiveis_outras_situacoes_pracas = cmd_sec_cmd_efetivo_organico_ausentes_pracas - (cmd_sec_cmd_indisponiveis_diligencias_pracas + cmd_sec_cmd_indisponiveis_doentes_conv_pracas + cmd_sec_cmd_indisponiveis_licenca_ferias_pracas)

    cmd_sec_cmd_indisponiveis_outras_situacoes_civis = cmd_sec_cmd_efetivo_organico_ausentes_civis - (cmd_sec_cmd_indisponiveis_diligencias_civis + cmd_sec_cmd_indisponiveis_doentes_conv_civis + cmd_sec_cmd_indisponiveis_licenca_ferias_civis)

    cmd_sec_cmd_existencias_oficiais = (cmd_sec_cmd_efetivo_organico_oficiais_masculinos + cmd_sec_cmd_efetivo_organico_oficiais_femininos + cmd_sec_cmd_efetivo_adido_oficiais) - (cmd_sec_cmd_indisponiveis_diligencias_oficiais + cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais)

    cmd_sec_cmd_existencias_sargentos = (cmd_sec_cmd_efetivo_organico_sargentos_masculinos + cmd_sec_cmd_efetivo_organico_sargentos_femininos + cmd_sec_cmd_efetivo_adido_sargentos) - (cmd_sec_cmd_indisponiveis_diligencias_sargentos + cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos)

    cmd_sec_cmd_existencias_pracas = (cmd_sec_cmd_efetivo_organico_pracas_masculinos + cmd_sec_cmd_efetivo_organico_pracas_femininos + cmd_sec_cmd_efetivo_adido_pracas) - (cmd_sec_cmd_indisponiveis_diligencias_pracas + cmd_sec_cmd_indisponiveis_doentes_conv_pracas + cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + cmd_sec_cmd_indisponiveis_outras_situacoes_pracas)

    cmd_sec_cmd_existencias_civis = (cmd_sec_cmd_efetivo_organico_civis + cmd_sec_cmd_efetivo_adido_civis) - (cmd_sec_cmd_indisponiveis_diligencias_civis + cmd_sec_cmd_indisponiveis_doentes_conv_civis + cmd_sec_cmd_indisponiveis_licenca_ferias_civis + cmd_sec_cmd_indisponiveis_outras_situacoes_civis)

    # CenGE

    cenge_efetivo_organico_oficiais_masculinos = contagens["cenge_efetivo_organico_oficiais_masculinos"]

    cenge_efetivo_organico_oficiais_femininos = contagens["cenge_efetivo_organico_oficiais_femininos"]

    cenge_efetivo_organico_oficiais = cenge_efetivo_organico_oficiais_masculinos + cenge_efetivo_organico_oficiais_femininos

    cenge_efetivo_organico_sargentos_masculinos = contagens["cenge_efetivo_organico_sargentos_masculinos"]

    cenge_efetivo_organico_sargentos_femininos = contagens["cenge_efetivo_organico_sargentos_femininos"]

    cenge_efetivo_organico_sargentos = cenge_efetivo_organico_sargentos_masculinos + cenge_efetivo_organico_sargentos_femininos

    cenge_efetivo_organico_pracas_masculinos = contagens["cenge_efetivo_organico_pracas_masculinos"]

    cenge_efetivo_organico_pracas_femininos = contagens["cenge_efetivo_organico_pracas_femininos"]

    cenge_efetivo_organico_pracas = cenge_efetivo_organico_pracas_masculinos + cenge_efetivo_organico_pracas_femininos

    cenge_efetivo_organico_civis = contagens["cenge_efetivo_organico_civis"]

    cenge_efetivo_adido_oficiais = contagens["cenge_efetivo_adido_oficiais"]

    cenge_efetivo_adido_sargentos = contagens["cenge_efetivo_adido_sargentos"]

    cenge_efetivo_adido_pracas = contagens["cenge_efetivo_adido_pracas"]

    cenge_efetivo_adido_civis = contagens["cenge_efetivo_adido_civis"]

    cenge_sit_admin_colocado_oficiais = contagens["cenge_sit_admin_colocado_oficiais"]

    cenge_sit_admin_colocado_sargentos = contagens["cenge_sit_admin_colocado_sargentos"]

    cenge_sit_admin_colocado_pracas = contagens["cenge_sit_admin_colocado_pracas"]

    cenge_sit_admin_deslocado_oficiais = cenge_efetivo_organico_oficiais - cenge_sit_admin_colocado_oficiais

    cenge_sit_admin_deslocado_sargentos = cenge_efetivo_organico_sargentos - cenge_sit_admin_colocado_sargentos

    cenge_sit_admin_deslocado_pracas = cenge_efetivo_organico_pracas - cenge_sit_admin_colocado_pracas

    cenge_indisponiveis_diligencias_oficiais = contagens["cenge_indisponiveis_diligencias_oficiais"]

    cenge_indisponiveis_diligencias_sargentos = contagens["cenge_indisponiveis_diligencias_sargentos"]

    cenge_indisponiveis_diligencias_pracas = contagens["cenge_indisponiveis_diligencias_pracas"]

    cenge_indisponiveis_diligencias_civis = contagens["cenge_indisponiveis_diligencias_civis"]

    cenge_indisponiveis_doentes_conv_oficiais = contagens["cenge_indisponiveis_doentes_conv_oficiais"]

    cenge_indisponiveis_doentes_conv_sargentos = contagens["cenge_indisponiveis_doentes_conv_sargentos"]

    cenge_indisponiveis_doentes_conv_pracas = contagens["cenge_indisponiveis_doentes_conv_pracas"]

    cenge_indisponiveis_doentes_conv_civis = contagens["cenge_indisponiveis_doentes_conv_civis"]

    cenge_indisponiveis_licenca_ferias_oficiais = contagens["cenge_indisponiveis_licenca_ferias_oficiais"]

    cenge_indisponiveis_licenca_ferias_sargentos = contagens["cenge_indisponiveis_licenca_ferias_sargentos"]

    cenge_indisponiveis_licenca_ferias_pracas = contagens["cenge_indisponiveis_licenca_ferias_pracas"]

    cenge_indisponiveis_licenca_ferias_civis = contagens["cenge_indisponiveis_licenca_ferias_civis"]

    cenge_efetivo_organico_ausentes_oficiais = contagens["cenge_efetivo_organico_ausentes_oficiais"]

    cenge_efetivo_organico_ausentes_sargentos = contagens["cenge_efetivo_organico_ausentes_sargentos"]

    cenge_efetivo_organico_ausentes_pracas = contagens["cenge_efetivo_organico_ausentes_pracas"]

    cenge_efetivo_organico_ausentes_civis = contagens["cenge_efetivo_organico_ausentes_civis"]

    cenge_indisponiveis_outras_situacoes_oficiais = cenge_efetivo_organico_ausentes_oficiais - (cenge_indisponiveis_diligencias_oficiais + cenge_indisponiveis_doentes_conv_oficiais + cenge_indisponiveis_licenca_ferias_oficiais)

    cenge_indisponiveis_outras_situacoes_sargentos = cenge_efetivo_organico_ausentes_sargentos - (cenge_indisponiveis_diligencias_sargentos + cenge_indisponiveis_doentes_conv_sargentos + cenge_indisponiveis_licenca_ferias_sargentos)

    cenge_indisponiveis_outras_situacoes_pracas = cenge_efetivo_organico_ausentes_pracas - (cenge_indisponiveis_diligencias_pracas + cenge_indisponiveis_doentes_conv_pracas + cenge_indisponiveis_licenca_ferias_pracas)

    cenge_indisponiveis_outras_situacoes_civis = cenge_efetivo_organico_ausentes_civis - (cenge_indisponiveis_diligencias_civis + cenge_indisponiveis_doentes_conv_civis + cenge_indisponiveis_licenca_ferias_civis)

    cenge_existencias_oficiais = (cenge_efetivo_organico_oficiais_masculinos + cenge_efetivo_organico_oficiais_femininos + cenge_efetivo_adido_oficiais) - (cenge_indisponiveis_diligencias_oficiais + cenge_indisponiveis_doentes_conv_oficiais + cenge_indisponiveis_licenca_ferias_oficiais + cenge_indisponiveis_outras_situacoes_oficiais)

    cenge_existencias_sargentos = (cenge_efetivo_organico_sargentos_masculinos + cenge_efetivo_organico_sargentos_femininos + cenge_efetivo_adido_sargentos) - (cenge_indisponiveis_diligencias_sargentos + cenge_indisponiveis_doentes_conv_sargentos + cenge_indisponiveis_licenca_ferias_sargentos + cenge_indisponiveis_outras_situacoes_sargentos)

    cenge_existencias_pracas = (cenge_efetivo_organico_pracas_masculinos + cenge_efetivo_organico_pracas_femininos + cenge_efetivo_adido_pracas) - (cenge_indisponiveis_diligencias_pracas + cenge_indisponiveis_doentes_conv_pracas + cenge_indisponiveis_licenca_ferias_pracas + cenge_indisponiveis_outras_situacoes_pracas)

    cenge_existencias_civis = (cenge_efetivo_organico_civis + cenge_efetivo_adido_civis) - (cenge_indisponiveis_diligencias_civis + cenge_indisponiveis_doentes_conv_civis + cenge_indisponiveis_licenca_ferias_civis + cenge_indisponiveis_outras_situacoes_civis)


    # CCS

    ccs_efetivo_organico_oficiais_masculinos = contagens["ccs_efetivo_organico_oficiais_masculinos"]

    ccs_efetivo_organico_oficiais_femininos = contagens["ccs_efetivo_organico_oficiais_femininos"]

    ccs_efetivo_organico_oficiais = ccs_efetivo_organico_oficiais_masculinos + ccs_efetivo_organico_oficiais_femininos

    ccs_efetivo_organico_sargentos_masculinos = contagens["ccs_efetivo_organico_sargentos_masculinos"]

    ccs_efetivo_organico_sargentos_femininos = contagens["ccs_efetivo_organico_sargentos_femininos"]

    ccs_efetivo_organico_sargentos = ccs_efetivo_organico_sargentos_masculinos + ccs_efetivo_organico_sargentos_femininos

    ccs_efetivo_organico_pracas_masculinos = contagens["ccs_efetivo_organico_pracas_masculinos"]

    ccs_efetivo_organico_pracas_femininos = contagens["ccs_efetivo_organico_pracas_femininos"]

    ccs_efetivo_organico_pracas = ccs_efetivo_organico_pracas_masculinos + ccs_efetivo_organico_pracas_femininos

    ccs_efetivo_organico_civis = contagens["ccs_efetivo_organico_civis"]

    ccs_efetivo_adido_oficiais = contagens["ccs_efetivo_adido_oficiais"]

    ccs_efetivo_adido_sargentos = contagens["ccs_efetivo_adido_sargentos"]

    ccs_efetivo_adido_pracas = contagens["ccs_efetivo_adido_pracas"]

    ccs_efetivo_adido_civis = contagens["ccs_efetivo_adido_civis"]

    ccs_sit_admin_colocado_oficiais = contagens["ccs_sit_admin_colocado_oficiais"]

    ccs_sit_admin_colocado_sargentos = contagens["ccs_sit_admin_colocado_sargentos"]

    ccs_sit_admin_colocado_pracas = contagens["ccs_sit_admin_colocado_pracas"]

    ccs_sit_admin_deslocado_oficiais = ccs_efetivo_organico_oficiais - ccs_sit_admin_colocado_oficiais

    ccs_sit_admin_deslocado_sargentos = ccs_efetivo_organico_sargentos - ccs_sit_admin_colocado_sargentos

    ccs_sit_admin_deslocado_pracas = ccs_efetivo_organico_pracas - ccs_sit_admin_colocado_pracas

    ccs_indisponiveis_diligencias_oficiais = contagens["ccs_indisponiveis_diligencias_oficiais"]

    ccs_indisponiveis_diligencias_sargentos = contagens["ccs_indisponiveis_diligencias_sargentos"]

    ccs_indisponiveis_diligencias_pracas = contagens["ccs_indisponiveis_diligencias_pracas"]

    ccs_indisponiveis_diligencias_civis = contagens["ccs_indisponiveis_diligencias_civis"]

    ccs_indisponiveis_doentes_conv_oficiais = contagens["ccs_indisponiveis_doentes_conv_oficiais"]

    ccs_indisponiveis_doentes_conv_sargentos = contagens["ccs_indisponiveis_doentes_conv_sargentos"]

    ccs_indisponiveis_doentes_conv_pracas = contagens["ccs_indisponiveis_doentes_conv_pracas"]

    ccs_indisponiveis_doentes_conv_civis = contagens["ccs_indisponiveis_doentes_conv_civis"]

    ccs_indisponiveis_licenca_ferias_oficiais = contagens["ccs_indisponiveis_licenca_ferias_oficiais"]

    ccs_indisponiveis_licenca_ferias_sargentos = contagens["ccs_indisponiveis_licenca_ferias_sargentos"]

    ccs_indisponiveis_licenca_ferias_pracas = contagens["ccs_indisponiveis_licenca_ferias_pracas"]

    ccs_indisponiveis_licenca_ferias_civis = contagens["ccs_indisponiveis_licenca_ferias_civis"]

    ccs_efetivo_organico_ausentes_oficiais = contagens["ccs_efetivo_organico_ausentes_oficiais"]

    ccs_efetivo_organico_ausentes_sargentos = contagens["ccs_efetivo_organico_ausentes_sargentos"]

    ccs_efetivo_organico_ausentes_pracas = contagens["ccs_efetivo_organico_ausentes_pracas"]

    ccs_efetivo_organico_ausentes_civis = contagens["ccs_efetivo_organico_ausentes_civis"]

    ccs_indisponiveis_outras_situacoes_oficiais = ccs_efetivo_organico_ausentes_oficiais - (ccs_indisponiveis_diligencias_oficiais + ccs_indisponiveis_doentes_conv_oficiais + ccs_indisponiveis_licenca_ferias_oficiais)

    ccs_indisponiveis_outras_situacoes_sargentos = ccs_efetivo_organico_ausentes_sargentos - (ccs_indisponiveis_diligencias_sargentos + ccs_indisponiveis_doentes_conv_sargentos + ccs_indisponiveis_licenca_ferias_sargentos)

    ccs_indisponiveis_outras_situacoes_pracas = ccs_efetivo_organico_ausentes_pracas - (ccs_indisponiveis_diligencias_pracas + ccs_indisponiveis_doentes_conv_pracas + ccs_indisponiveis_licenca_ferias_pracas)

    ccs_indisponiveis_outras_situacoes_civis = ccs_efetivo_organico_ausentes_civis - (ccs_indisponiveis_diligencias_civis + ccs_indisponiveis_doentes_conv_civis + ccs_indisponiveis_licenca_ferias_civis)

    ccs_existencias_oficiais = (ccs_efetivo_organico_oficiais_masculinos + ccs_efetivo_organico_oficiais_femininos + ccs_efetivo_adido_oficiais) - (ccs_indisponiveis_diligencias_oficiais + ccs_indisponiveis_doentes_conv_oficiais + ccs_indisponiveis_licenca_ferias_oficiais + ccs_indisponiveis_outras_situacoes_oficiais)

    ccs_existencias_sargentos = (ccs_efetivo_organico_sargentos_masculinos + ccs_efetivo_organico_sargentos_femininos + ccs_efetivo_adido_sargentos) - (ccs_indisponiveis_diligencias_sargentos + ccs_indisponiveis_doentes_conv_sargentos + ccs_indisponiveis_licenca_ferias_sargentos + ccs_indisponiveis_outras_situacoes_sargentos)

    ccs_existencias_pracas = (ccs_efetivo_organico_pracas_masculinos + ccs_efetivo_organico_pracas_femininos + ccs_efetivo_adido_pracas) - (ccs_indisponiveis_diligencias_pracas + ccs_indisponiveis_doentes_conv_pracas + ccs_indisponiveis_licenca_ferias_pracas + ccs_indisponiveis_outras_situacoes_pracas)

    ccs_existencias_civis = (ccs_efetivo_organico_civis + ccs_efetivo_adido_civis) - (ccs_indisponiveis_diligencias_civis + ccs_indisponiveis_doentes_conv_civis + ccs_indisponiveis_licenca_ferias_civis + ccs_indisponiveis_outras_situacoes_civis)

    ccs_geral_soma_efetivo_organico_oficiais_masculinos = cmd_sec_cmd_efetivo_organico_oficiais_masculinos + cenge_efetivo_organico_oficiais_masculinos + ccs_efetivo_organico_oficiais_masculinos
    ccs_geral_soma_efetivo_organico_oficiais_femininos = cmd_sec_cmd_efetivo_organico_oficiais_femininos + cenge_efetivo_organico_oficiais_femininos + ccs_efetivo_organico_oficiais_femininos
    ccs_geral_soma_efetivo_organico_sargentos_masculinos = cmd_sec_cmd_efetivo_organico_sargentos_masculinos + cenge_efetivo_organico_sargentos_masculinos + ccs_efetivo_organico_sargentos_masculinos
    ccs_geral_soma_efetivo_organico_sargentos_femininos = cmd_sec_cmd_efetivo_organico_sargentos_femininos + cenge_efetivo_organico_sargentos_femininos + ccs_efetivo_organico_sargentos_femininos
    ccs_geral_soma_efetivo_organico_pracas_masculinos = cmd_sec_cmd_efetivo_organico_pracas_masculinos + cenge_efetivo_organico_pracas_masculinos + ccs_efetivo_organico_pracas_masculinos
    ccs_geral_soma_efetivo_organico_pracas_femininos = cmd_sec_cmd_efetivo_organico_pracas_femininos + cenge_efetivo_organico_pracas_femininos + ccs_efetivo_organico_pracas_femininos
    ccs_geral_soma_efetivo_organico_civis = cmd_sec_cmd_efetivo_organico_civis + cenge_efetivo_organico_civis + ccs_efetivo_organico_civis

    ccs_geral_soma_efetivo_adido_oficiais = cmd_sec_cmd_efetivo_adido_oficiais + cenge_efetivo_adido_oficiais + ccs_efetivo_adido_oficiais
    ccs_geral_soma_efetivo_adido_sargentos = cmd_sec_cmd_efetivo_adido_sargentos + cenge_efetivo_adido_sargentos + ccs_efetivo_adido_sargentos
    ccs_geral_soma_efetivo_adido_pracas = cmd_sec_cmd_efetivo_adido_pracas + cenge_efetivo_adido_pracas + ccs_efetivo_adido_pracas
    ccs_geral_soma_efetivo_adido_civis = cmd_sec_cmd_efetivo_adido_civis + cenge_efetivo_adido_civis + ccs_efetivo_adido_civis

    ccs_geral_soma_sit_admin_colocado_oficiais = cmd_sec_cmd_sit_admin_colocado_oficiais + cenge_sit_admin_colocado_oficiais + ccs_sit_admin_colocado_oficiais
    ccs_geral_soma_sit_admin_colocado_sargentos = cmd_sec_cmd_sit_admin_colocado_sargentos + cenge_sit_admin_colocado_sargentos + ccs_sit_admin_colocado_sargentos
    ccs_geral_soma_sit_admin_colocado_pracas = cmd_sec_cmd_sit_admin_colocado_pracas + cenge_sit_admin_colocado_pracas + ccs_sit_admin_colocado_pracas

    ccs_geral_soma_sit_admin_deslocado_oficiais = cmd_sec_cmd_sit_admin_deslocado_oficiais + cenge_sit_admin_deslocado_oficiais + ccs_sit_admin_deslocado_oficiais
    ccs_geral_soma_sit_admin_deslocado_sargentos = cmd_sec_cmd_sit_admin_deslocado_sargentos + cenge_sit_admin_deslocado_sargentos + ccs_sit_admin_deslocado_sargentos
    ccs_geral_soma_sit_admin_deslocado_pracas = cmd_sec_cmd_sit_admin_deslocado_pracas + cenge_sit_admin_deslocado_pracas + ccs_sit_admin_deslocado_pracas

    ccs_geral_soma_indisponiveis_diligencias_oficiais = cmd_sec_cmd_indisponiveis_diligencias_oficiais + cenge_indisponiveis_diligencias_oficiais + ccs_indisponiveis_diligencias_oficiais
    ccs_geral_soma_indisponiveis_diligencias_sargentos = cmd_sec_cmd_indisponiveis_diligencias_sargentos + cenge_indisponiveis_diligencias_sargentos + ccs_indisponiveis_diligencias_sargentos
    ccs_geral_soma_indisponiveis_diligencias_pracas = cmd_sec_cmd_indisponiveis_diligencias_pracas + cenge_indisponiveis_diligencias_pracas + ccs_indisponiveis_diligencias_pracas
    ccs_geral_soma_indisponiveis_diligencias_civis = cmd_sec_cmd_indisponiveis_diligencias_civis + cenge_indisponiveis_diligencias_civis + ccs_indisponiveis_diligencias_civis

    ccs_geral_soma_indisponiveis_doentes_conv_oficiais = cmd_sec_cmd_indisponiveis_doentes_conv_oficiais + cenge_indisponiveis_doentes_conv_oficiais + ccs_indisponiveis_doentes_conv_oficiais
    ccs_geral_soma_indisponiveis_doentes_conv_sargentos = cmd_sec_cmd_indisponiveis_doentes_conv_sargentos + cenge_indisponiveis_doentes_conv_sargentos + ccs_indisponiveis_doentes_conv_sargentos
    ccs_geral_soma_indisponiveis_doentes_conv_pracas = cmd_sec_cmd_indisponiveis_doentes_conv_pracas + cenge_indisponiveis_doentes_conv_pracas + ccs_indisponiveis_doentes_conv_pracas
    ccs_geral_soma_indisponiveis_doentes_conv_civis = cmd_sec_cmd_indisponiveis_doentes_conv_civis + cenge_indisponiveis_doentes_conv_civis + ccs_indisponiveis_doentes_conv_civis

    ccs_geral_soma_indisponiveis_licenca_ferias_oficiais = cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais + cenge_indisponiveis_licenca_ferias_oficiais + ccs_indisponiveis_licenca_ferias_oficiais
    ccs_geral_soma_indisponiveis_licenca_ferias_sargentos = cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos + cenge_indisponiveis_licenca_ferias_sargentos + ccs_indisponiveis_licenca_ferias_sargentos
    ccs_geral_soma_indisponiveis_licenca_ferias_pracas = cmd_sec_cmd_indisponiveis_licenca_ferias_pracas + cenge_indisponiveis_licenca_ferias_pracas + ccs_indisponiveis_licenca_ferias_pracas
    ccs_geral_soma_indisponiveis_licenca_ferias_civis = cmd_sec_cmd_indisponiveis_licenca_ferias_civis + cenge_indisponiveis_licenca_ferias_civis + ccs_indisponiveis_licenca_ferias_civis

    ccs_geral_soma_indisponiveis_outras_situacoes_oficiais = cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais + cenge_indisponiveis_outras_situacoes_oficiais + ccs_indisponiveis_outras_situacoes_oficiais
    ccs_geral_soma_indisponiveis_outras_situacoes_sargentos = cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos + cenge_indisponiveis_outras_situacoes_sargentos + ccs_indisponiveis_outras_situacoes_sargentos
    ccs_geral_soma_indisponiveis_outras_situacoes_pracas = cmd_sec_cmd_indisponiveis_outras_situacoes_pracas + cenge_indisponiveis_outras_situacoes_pracas + ccs_indisponiveis_outras_situacoes_pracas
    ccs_geral_soma_indisponiveis_outras_situacoes_civis = cmd_sec_cmd_indisponiveis_outras_situacoes_civis + cenge_indisponiveis_outras_situacoes_civis + ccs_indisponiveis_outras_situacoes_civis

    ccs_geral_soma_existencias_oficiais = cmd_sec_cmd_existencias_oficiais + cenge_existencias_oficiais + ccs_existencias_oficiais
    ccs_geral_soma_existencias_sargentos = cmd_sec_cmd_existencias_sargentos + cenge_existencias_sargentos + ccs_existencias_sargentos
    ccs_geral_soma_existencias_pracas = cmd_sec_cmd_existencias_pracas + cenge_existencias_pracas + ccs_existencias_pracas
    ccs_geral_soma_existencias_civis = cmd_sec_cmd_existencias_civis + cenge_existencias_civis + ccs_existencias_civis

    ccs_geral_soma_efetivo_organico = ccs_geral_soma_efetivo_organico_oficiais_masculinos + ccs_geral_soma_efetivo_organico_oficiais_femininos + ccs_geral_soma_efetivo_organico_sargentos_masculinos + ccs_geral_soma_efetivo_organico_sargentos_femininos + ccs_geral_soma_efetivo_organico_pracas_masculinos + ccs_geral_soma_efetivo_organico_pracas_femininos + ccs_geral_soma_efetivo_organico_civis
    ccs_geral_soma_efetivo_adido = ccs_geral_soma_efetivo_adido_oficiais + ccs_geral_soma_efetivo_adido_sargentos + ccs_geral_soma_efetivo_adido_pracas + ccs_geral_soma_efetivo_adido_civis
    ccs_geral_soma_sit_admin_colocado = ccs_geral_soma_sit_admin_colocado_oficiais + ccs_geral_soma_sit_admin_colocado_sargentos + ccs_geral_soma_sit_admin_colocado_pracas
    ccs_geral_soma_sit_admin_deslocado = ccs_geral_soma_sit_admin_deslocado_oficiais + ccs_geral_soma_sit_admin_deslocado_sargentos + ccs_geral_soma_sit_admin_deslocado_pracas
    ccs_geral_soma_indisponiveis_diligencias = ccs_geral_soma_indisponiveis_diligencias_oficiais + ccs_geral_soma_indisponiveis_diligencias_sargentos + ccs_geral_soma_indisponiveis_diligencias_pracas + ccs_geral_soma_indisponiveis_diligencias_civis
    ccs_geral_soma_indisponiveis_doentes_conv = ccs_geral_soma_indisponiveis_doentes_conv_oficiais + ccs_geral_soma_indisponiveis_doentes_conv_sargentos + ccs_geral_soma_indisponiveis_doentes_conv_pracas + ccs_geral_soma_indisponiveis_doentes_conv_civis
    ccs_geral_soma_indisponiveis_licenca_ferias = ccs_geral_soma_indisponiveis_licenca_ferias_oficiais + ccs_geral_soma_indisponiveis_licenca_ferias_sargentos + ccs_geral_soma_indisponiveis_licenca_ferias_pracas + ccs_geral_soma_indisponiveis_licenca_ferias_civis
    ccs_geral_soma_indisponiveis_outras_situacoes = ccs_geral_soma_indisponiveis_outras_situacoes_oficiais + ccs_geral_soma_indisponiveis_outras_situacoes_sargentos + ccs_geral_soma_indisponiveis_outras_situacoes_pracas + ccs_geral_soma_indisponiveis_outras_situacoes_civis
    ccs_geral_soma_existencias = ccs_geral_soma_existencias_oficiais + ccs_geral_soma_existencias_sargentos + ccs_geral_soma_existencias_pracas + ccs_geral_soma_existencias_civis

    # RTm - TOTAL

    rtm_geral_soma_efetivo_organico_oficiais_masculinos = btm_geral_soma_efetivo_organico_oficiais_masculinos + compge_geral_soma_efetivo_organico_oficiais_masculinos + ccs_geral_soma_efetivo_organico_oficiais_masculinos
    rtm_geral_soma_efetivo_organico_oficiais_femininos = btm_geral_soma_efetivo_organico_oficiais_femininos + compge_geral_soma_efetivo_organico_oficiais_femininos + ccs_geral_soma_efetivo_organico_oficiais_femininos
    rtm_geral_soma_efetivo_organico_sargentos_masculinos = btm_geral_soma_efetivo_organico_sargentos_masculinos + compge_geral_soma_efetivo_organico_sargentos_masculinos + ccs_geral_soma_efetivo_organico_sargentos_masculinos
    rtm_geral_soma_efetivo_organico_sargentos_femininos = btm_geral_soma_efetivo_organico_sargentos_femininos + compge_geral_soma_efetivo_organico_sargentos_femininos + ccs_geral_soma_efetivo_organico_sargentos_femininos
    rtm_geral_soma_efetivo_organico_pracas_masculinos = btm_geral_soma_efetivo_organico_pracas_masculinos + compge_geral_soma_efetivo_organico_pracas_masculinos + ccs_geral_soma_efetivo_organico_pracas_masculinos
    rtm_geral_soma_efetivo_organico_pracas_femininos = btm_geral_soma_efetivo_organico_pracas_femininos + compge_geral_soma_efetivo_organico_pracas_femininos + ccs_geral_soma_efetivo_organico_pracas_femininos
    rtm_geral_soma_efetivo_organico_civis = btm_geral_soma_efetivo_organico_civis + compge_geral_soma_efetivo_organico_civis + ccs_geral_soma_efetivo_organico_civis

    rtm_geral_soma_efetivo_adido_oficiais = btm_geral_soma_efetivo_adido_oficiais + compge_geral_soma_efetivo_adido_oficiais + ccs_geral_soma_efetivo_adido_oficiais
    rtm_geral_soma_efetivo_adido_sargentos = btm_geral_soma_efetivo_adido_sargentos + compge_geral_soma_efetivo_adido_sargentos + ccs_geral_soma_efetivo_adido_sargentos
    rtm_geral_soma_efetivo_adido_pracas = btm_geral_soma_efetivo_adido_pracas + compge_geral_soma_efetivo_adido_pracas + ccs_geral_soma_efetivo_adido_pracas
    rtm_geral_soma_efetivo_adido_civis = btm_geral_soma_efetivo_adido_civis + compge_geral_soma_efetivo_adido_civis + ccs_geral_soma_efetivo_adido_civis

    rtm_geral_soma_sit_admin_colocado_oficiais = btm_geral_soma_sit_admin_colocado_oficiais + compge_geral_soma_sit_admin_colocado_oficiais + ccs_geral_soma_sit_admin_colocado_oficiais
    rtm_geral_soma_sit_admin_colocado_sargentos = btm_geral_soma_sit_admin_colocado_sargentos + compge_geral_soma_sit_admin_colocado_sargentos + ccs_geral_soma_sit_admin_colocado_sargentos
    rtm_geral_soma_sit_admin_colocado_pracas = btm_geral_soma_sit_admin_colocado_pracas + compge_geral_soma_sit_admin_colocado_pracas + ccs_geral_soma_sit_admin_colocado_pracas

    rtm_geral_soma_sit_admin_deslocado_oficiais = btm_geral_soma_sit_admin_deslocado_oficiais + compge_geral_soma_sit_admin_deslocado_oficiais + ccs_geral_soma_sit_admin_deslocado_oficiais
    rtm_geral_soma_sit_admin_deslocado_sargentos = btm_geral_soma_sit_admin_deslocado_sargentos + compge_geral_soma_sit_admin_deslocado_sargentos + ccs_geral_soma_sit_admin_deslocado_sargentos
    rtm_geral_soma_sit_admin_deslocado_pracas = btm_geral_soma_sit_admin_deslocado_pracas + compge_geral_soma_sit_admin_deslocado_pracas + ccs_geral_soma_sit_admin_deslocado_pracas

    rtm_geral_soma_indisponiveis_diligencias_oficiais = btm_geral_soma_indisponiveis_diligencias_oficiais + compge_geral_soma_indisponiveis_diligencias_oficiais + ccs_geral_soma_indisponiveis_diligencias_oficiais
    rtm_geral_soma_indisponiveis_diligencias_sargentos = btm_geral_soma_indisponiveis_diligencias_sargentos + compge_geral_soma_indisponiveis_diligencias_sargentos + ccs_geral_soma_indisponiveis_diligencias_sargentos
    rtm_geral_soma_indisponiveis_diligencias_pracas = btm_geral_soma_indisponiveis_diligencias_pracas + compge_geral_soma_indisponiveis_diligencias_pracas + ccs_geral_soma_indisponiveis_diligencias_pracas
    rtm_geral_soma_indisponiveis_diligencias_civis = btm_geral_soma_indisponiveis_diligencias_civis + compge_geral_soma_indisponiveis_diligencias_civis + ccs_geral_soma_indisponiveis_diligencias_civis

    rtm_geral_soma_indisponiveis_doentes_conv_oficiais = btm_geral_soma_indisponiveis_doentes_conv_oficiais + compge_geral_soma_indisponiveis_doentes_conv_oficiais + ccs_geral_soma_indisponiveis_doentes_conv_oficiais
    rtm_geral_soma_indisponiveis_doentes_conv_sargentos = btm_geral_soma_indisponiveis_doentes_conv_sargentos + compge_geral_soma_indisponiveis_doentes_conv_sargentos + ccs_geral_soma_indisponiveis_doentes_conv_sargentos
    rtm_geral_soma_indisponiveis_doentes_conv_pracas = btm_geral_soma_indisponiveis_doentes_conv_pracas + compge_geral_soma_indisponiveis_doentes_conv_pracas + ccs_geral_soma_indisponiveis_doentes_conv_pracas
    rtm_geral_soma_indisponiveis_doentes_conv_civis = btm_geral_soma_indisponiveis_doentes_conv_civis + compge_geral_soma_indisponiveis_doentes_conv_civis + ccs_geral_soma_indisponiveis_doentes_conv_civis

    rtm_geral_soma_indisponiveis_licenca_ferias_oficiais = btm_geral_soma_indisponiveis_licenca_ferias_oficiais + compge_geral_soma_indisponiveis_licenca_ferias_oficiais + ccs_geral_soma_indisponiveis_licenca_ferias_oficiais
    rtm_geral_soma_indisponiveis_licenca_ferias_sargentos = btm_geral_soma_indisponiveis_licenca_ferias_sargentos + compge_geral_soma_indisponiveis_licenca_ferias_sargentos + ccs_geral_soma_indisponiveis_licenca_ferias_sargentos
    rtm_geral_soma_indisponiveis_licenca_ferias_pracas = btm_geral_soma_indisponiveis_licenca_ferias_pracas + compge_geral_soma_indisponiveis_licenca_ferias_pracas + ccs_geral_soma_indisponiveis_licenca_ferias_pracas
    rtm_geral_soma_indisponiveis_licenca_ferias_civis = btm_geral_soma_indisponiveis_licenca_ferias_civis + compge_geral_soma_indisponiveis_licenca_ferias_civis + ccs_geral_soma_indisponiveis_licenca_ferias_civis

    rtm_geral_soma_indisponiveis_outras_situacoes_oficiais = btm_geral_soma_indisponiveis_outras_situacoes_oficiais + compge_geral_soma_indisponiveis_outras_situacoes_oficiais + ccs_geral_soma_indisponiveis_outras_situacoes_oficiais
    rtm_geral_soma_indisponiveis_outras_situacoes_sargentos = btm_geral_soma_indisponiveis_outras_situacoes_sargentos + compge_geral_soma_indisponiveis_outras_situacoes_sargentos + ccs_geral_soma_indisponiveis_outras_situacoes_sargentos
    rtm_geral_soma_indisponiveis_outras_situacoes_pracas = btm_geral_soma_indisponiveis_outras_situacoes_pracas + compge_geral_soma_indisponiveis_outras_situacoes_pracas + ccs_geral_soma_indisponiveis_outras_situacoes_pracas
    rtm_geral_soma_indisponiveis_outras_situacoes_civis = btm_geral_soma_indisponiveis_outras_situacoes_civis + compge_geral_soma_indisponiveis_outras_situacoes_civis + ccs_geral_soma_indisponiveis_outras_situacoes_civis

    rtm_geral_soma_existencias_oficiais = btm_geral_soma_existencias_oficiais + compge_geral_soma_existencias_oficiais + ccs_geral_soma_existencias_oficiais
    rtm_geral_soma_existencias_sargentos = btm_geral_soma_existencias_sargentos + compge_geral_soma_existencias_sargentos + ccs_geral_soma_existencias_sargentos
    rtm_geral_soma_existencias_pracas = btm_geral_soma_existencias_pracas + compge_geral_soma_existencias_pracas + ccs_geral_soma_existencias_pracas
    rtm_geral_soma_existencias_civis = btm_geral_soma_existencias_civis + compge_geral_soma_existencias_civis + ccs_geral_soma_existencias_civis

    rtm_geral_soma_efetivo_organico = rtm_geral_soma_efetivo_organico_oficiais_masculinos + rtm_geral_soma_efetivo_organico_oficiais_femininos + rtm_geral_soma_efetivo_organico_sargentos_masculinos + rtm_geral_soma_efetivo_organico_sargentos_femininos + rtm_geral_soma_efetivo_organico_pracas_masculinos + rtm_geral_soma_efetivo_organico_pracas_femininos + rtm_geral_soma_efetivo_organico_civis
    rtm_geral_soma_efetivo_adido = rtm_geral_soma_efetivo_adido_oficiais + rtm_geral_soma_efetivo_adido_sargentos + rtm_geral_soma_efetivo_adido_pracas + rtm_geral_soma_efetivo_adido_civis
    rtm_geral_soma_sit_admin_colocado = rtm_geral_soma_sit_admin_colocado_oficiais + rtm_geral_soma_sit_admin_colocado_sargentos + rtm_geral_soma_sit_admin_colocado_pracas
    rtm_geral_soma_sit_admin_deslocado = rtm_geral_soma_sit_admin_deslocado_oficiais + rtm_geral_soma_sit_admin_deslocado_sargentos + rtm_geral_soma_sit_admin_deslocado_pracas
    rtm_geral_soma_indisponiveis_diligencias = rtm_geral_soma_indisponiveis_diligencias_oficiais + rtm_geral_soma_indisponiveis_diligencias_sargentos + rtm_geral_soma_indisponiveis_diligencias_pracas + rtm_geral_soma_indisponiveis_diligencias_civis
    rtm_geral_soma_indisponiveis_doentes_conv = rtm_geral_soma_indisponiveis_doentes_conv_oficiais + rtm_geral_soma_indisponiveis_doentes_conv_sargentos + rtm_geral_soma_indisponiveis_doentes_conv_pracas + rtm_geral_soma_indisponiveis_doentes_conv_civis
    rtm_geral_soma_indisponiveis_licenca_ferias = rtm_geral_soma_indisponiveis_licenca_ferias_oficiais + rtm_geral_soma_indisponiveis_licenca_ferias_sargentos + rtm_geral_soma_indisponiveis_licenca_ferias_pracas + rtm_geral_soma_indisponiveis_licenca_ferias_civis
    rtm_geral_soma_indisponiveis_outras_situacoes = rtm_geral_soma_indisponiveis_outras_situacoes_oficiais + rtm_geral_soma_indisponiveis_outras_situacoes_sargentos + rtm_geral_soma_indisponiveis_outras_situacoes_pracas + rtm_geral_soma_indisponiveis_outras_situacoes_civis
    rtm_geral_soma_existencias = rtm_geral_soma_existencias_oficiais + rtm_geral_soma_existencias_sargentos + rtm_geral_soma_existencias_pracas + rtm_geral_soma_existencias_civis

    btm_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio = contagens["btm_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio"]

    btm_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno = contagens["btm_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno"]

    btm_ccs_nr_oficiais_efetivos_curso_estagio = contagens["btm_ccs_nr_oficiais_efetivos_curso_estagio"]

    btm_ccs_nr_oficiais_efetivos_servico_interno = contagens["btm_ccs_nr_oficiais_efetivos_servico_interno"]

    btm_ctm_nr_oficiais_efetivos_curso_estagio = contagens["btm_ctm_nr_oficiais_efetivos_curso_estagio"]

    btm_ctm_nr_oficiais_efetivos_servico_interno = contagens["btm_ctm_nr_oficiais_efetivos_servico_interno"]

    btm_ctmap_nr_oficiais_efetivos_curso_estagio = contagens["btm_ctmap_nr_oficiais_efetivos_curso_estagio"]

    btm_ctmap_nr_oficiais_efetivos_servico_interno = contagens["btm_ctmap_nr_oficiais_efetivos_servico_interno"]

    compge_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio = contagens["compge_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio"]

    compge_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno = contagens["compge_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno"]

    compge_pelap_nr_oficiais_efetivos_curso_estagio = contagens["compge_pelap_nr_oficiais_efetivos_curso_estagio"]

    compge_pelap_nr_oficiais_efetivos_servico_interno = contagens["compge_pelap_nr_oficiais_efetivos_servico_interno"]

    compge_pelge_med_nr_oficiais_efetivos_curso_estagio = contagens["compge_pelge_med_nr_oficiais_efetivos_curso_estagio"]

    compge_pelge_med_nr_oficiais_efetivos_servico_interno = contagens["compge_pelge_med_nr_oficiais_efetivos_servico_interno"]

    compge_pelge_lig_nr_oficiais_efetivos_curso_estagio = contagens["compge_pelge_lig_nr_oficiais_efetivos_curso_estagio"]

    compge_pelge_lig_nr_oficiais_efetivos_servico_interno = contagens["compge_pelge_lig_nr_oficiais_efetivos_servico_interno"]

    cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio = contagens["cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio"]

    cmd_sec_cmd_nr_oficiais_efetivos_servico_interno = contagens["cmd_sec_cmd_nr_oficiais_efetivos_servico_interno"]

    cenge_nr_oficiais_efetivos_curso_estagio = contagens["cenge_nr_oficiais_efetivos_curso_estagio"]

    cenge_nr_oficiais_efetivos_servico_interno = contagens["cenge_nr_oficiais_efetivos_servico_interno"]

    ccs_nr_oficiais_efetivos_curso_estagio = contagens["ccs_nr_oficiais_efetivos_curso_estagio"]

    ccs_nr_oficiais_efetivos_servico_interno = contagens["ccs_nr_oficiais_efetivos_servico_interno"]

    btm_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio = contagens["btm_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio"]

    btm_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno = contagens["btm_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno"]

    btm_ccs_nr_sargentos_efetivos_curso_estagio = contagens["btm_ccs_nr_sargentos_efetivos_curso_estagio"]

    btm_ccs_nr_sargentos_efetivos_servico_interno = contagens["btm_ccs_nr_sargentos_efetivos_servico_interno"]

    btm_ctm_nr_sargentos_efetivos_curso_estagio = contagens["btm_ctm_nr_sargentos_efetivos_curso_estagio"]

    btm_ctm_nr_sargentos_efetivos_servico_interno = contagens["btm_ctm_nr_sargentos_efetivos_servico_interno"]

    btm_ctmap_nr_sargentos_efetivos_curso_estagio = contagens["btm_ctmap_nr_sargentos_efetivos_curso_estagio"]

    btm_ctmap_nr_sargentos_efetivos_servico_interno = contagens["btm_ctmap_nr_sargentos_efetivos_servico_interno"]

    compge_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio = contagens["compge_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio"]

    compge_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno = contagens["compge_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno"]

    compge_pelap_nr_sargentos_efetivos_curso_estagio = contagens["compge_pelap_nr_sargentos_efetivos_curso_estagio"]

    compge_pelap_nr_sargentos_efetivos_servico_interno = contagens["compge_pelap_nr_sargentos_efetivos_servico_interno"]

    compge_pelge_med_nr_sargentos_efetivos_curso_estagio = contagens["compge_pelge_med_nr_sargentos_efetivos_curso_estagio"]

    compge_pelge_med_nr_sargentos_efetivos_servico_interno = contagens["compge_pelge_med_nr_sargentos_efetivos_servico_interno"]

    compge_pelge_lig_nr_sargentos_efetivos_curso_estagio = contagens["compge_pelge_lig_nr_sargentos_efetivos_curso_estagio"]

    compge_pelge_lig_nr_sargentos_efetivos_servico_interno = contagens["compge_pelge_lig_nr_sargentos_efetivos_servico_interno"]

    cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio = contagens["cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio"]

    cmd_sec_cmd_nr_sargentos_efetivos_servico_interno = contagens["cmd_sec_cmd_nr_sargentos_efetivos_servico_interno"]

    cenge_nr_sargentos_efetivos_curso_estagio = contagens["cenge_nr_sargentos_efetivos_curso_estagio"]

    cenge_nr_sargentos_efetivos_servico_interno = contagens["cenge_nr_sargentos_efetivos_servico_interno"]

    ccs_nr_sargentos_efetivos_curso_estagio = contagens["ccs_nr_sargentos_efetivos_curso_estagio"]

    ccs_nr_sargentos_efetivos_servico_interno = contagens["ccs_nr_sargentos_efetivos_servico_interno"]

    btm_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio = contagens["btm_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio"]

    btm_cmd_sec_cmd_nr_pracas_efetivos_servico_interno = contagens["btm_cmd_sec_cmd_nr_pracas_efetivos_servico_interno"]

    btm_ccs_nr_pracas_efetivos_curso_estagio = contagens["btm_ccs_nr_pracas_efetivos_curso_estagio"]

    btm_ccs_nr_pracas_efetivos_servico_interno = contagens["btm_ccs_nr_pracas_efetivos_servico_interno"]

    btm_ctm_nr_pracas_efetivos_curso_estagio = contagens["btm_ctm_nr_pracas_efetivos_curso_estagio"]

    btm_ctm_nr_pracas_efetivos_servico_interno = contagens["btm_ctm_nr_pracas_efetivos_servico_interno"]

    btm_ctmap_nr_pracas_efetivos_curso_estagio = contagens["btm_ctmap_nr_pracas_efetivos_curso_estagio"]

    btm_ctmap_nr_pracas_efetivos_servico_interno = contagens["btm_ctmap_nr_pracas_efetivos_servico_interno"]

    compge_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio = contagens["compge_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio"]

    compge_cmd_sec_cmd_nr_pracas_efetivos_servico_interno = contagens["compge_cmd_sec_cmd_nr_pracas_efetivos_servico_interno"]

    compge_pelap_nr_pracas_efetivos_curso_estagio = contagens["compge_pelap_nr_pracas_efetivos_curso_estagio"]

    compge_pelap_nr_pracas_efetivos_servico_interno = contagens["compge_pelap_nr_pracas_efetivos_servico_interno"]

    compge_pelge_med_nr_pracas_efetivos_curso_estagio = contagens["compge_pelge_med_nr_pracas_efetivos_curso_estagio"]

    compge_pelge_med_nr_pracas_efetivos_servico_interno = contagens["compge_pelge_med_nr_pracas_efetivos_servico_interno"]

    compge_pelge_lig_nr_pracas_efetivos_curso_estagio = contagens["compge_pelge_lig_nr_pracas_efetivos_curso_estagio"]

    compge_pelge_lig_nr_pracas_efetivos_servico_interno = contagens["compge_pelge_lig_nr_pracas_efetivos_servico_interno"]

    cmd_sec_cmd_nr_pracas_efetivos_curso_estagio = contagens["cmd_sec_cmd_nr_pracas_efetivos_curso_estagio"]

    cmd_sec_cmd_nr_pracas_efetivos_servico_interno = contagens["cmd_sec_cmd_nr_pracas_efetivos_servico_interno"]

    cenge_nr_pracas_efetivos_curso_estagio = contagens["cenge_nr_pracas_efetivos_curso_estagio"]

    cenge_nr_pracas_efetivos_servico_interno = contagens["cenge_nr_pracas_efetivos_servico_interno"]

    ccs_nr_pracas_efetivos_curso_estagio = contagens["ccs_nr_pracas_efetivos_curso_estagio"]

    ccs_nr_pracas_efetivos_servico_interno = contagens["ccs_nr_pracas_efetivos_servico_interno"]

    btm_cmd_sec_cmd_nr_civis_efetivos_curso_estagio = contagens["btm_cmd_sec_cmd_nr_civis_efetivos_curso_estagio"]

    btm_cmd_sec_cmd_nr_civis_efetivos_servico_interno = contagens["btm_cmd_sec_cmd_nr_civis_efetivos_servico_interno"]

    btm_ccs_nr_civis_efetivos_curso_estagio = contagens["btm_ccs_nr_civis_efetivos_curso_estagio"]

    btm_ccs_nr_civis_efetivos_servico_interno = contagens["btm_ccs_nr_civis_efetivos_servico_interno"]

    btm_ctm_nr_civis_efetivos_curso_estagio = contagens["btm_ctm_nr_civis_efetivos_curso_estagio"]

    btm_ctm_nr_civis_efetivos_servico_interno = contagens["btm_ctm_nr_civis_efetivos_servico_interno"]

    btm_ctmap_nr_civis_efetivos_curso_estagio = contagens["btm_ctmap_nr_civis_efetivos_curso_estagio"]

    btm_ctmap_nr_civis_efetivos_servico_interno = contagens["btm_ctmap_nr_civis_efetivos_servico_interno"]

    compge_cmd_sec_cmd_nr_civis_efetivos_curso_estagio = contagens["compge_cmd_sec_cmd_nr_civis_efetivos_curso_estagio"]

    compge_cmd_sec_cmd_nr_civis_efetivos_servico_interno = contagens["compge_cmd_sec_cmd_nr_civis_efetivos_servico_interno"]

    compge_pelap_nr_civis_efetivos_curso_estagio = contagens["compge_pelap_nr_civis_efetivos_curso_estagio"]

    compge_pelap_nr_civis_efetivos_servico_interno = contagens["compge_pelap_nr_civis_efetivos_servico_interno"]

    compge_pelge_med_nr_civis_efetivos_curso_estagio = contagens["compge_pelge_med_nr_civis_efetivos_curso_estagio"]

    compge_pelge_med_nr_civis_efetivos_servico_interno = contagens["compge_pelge_med_nr_civis_efetivos_servico_interno"]

    compge_pelge_lig_nr_civis_efetivos_curso_estagio = contagens["compge_pelge_lig_nr_civis_efetivos_curso_estagio"]

    compge_pelge_lig_nr_civis_efetivos_servico_interno = contagens["compge_pelge_lig_nr_civis_efetivos_servico_interno"]

    cmd_sec_cmd_nr_civis_efetivos_curso_estagio = contagens["cmd_sec_cmd_nr_civis_efetivos_curso_estagio"]

    cmd_sec_cmd_nr_civis_efetivos_servico_interno = contagens["cmd_sec_cmd_nr_civis_efetivos_servico_interno"]

    cenge_nr_civis_efetivos_curso_estagio = contagens["cenge_nr_civis_efetivos_curso_estagio"]

    cenge_nr_civis_efetivos_servico_interno = contagens["cenge_nr_civis_efetivos_servico_interno"]

    ccs_nr_civis_efetivos_curso_estagio = contagens["ccs_nr_civis_efetivos_curso_estagio"]

    ccs_nr_civis_efetivos_servico_interno = contagens["ccs_nr_civis_efetivos_servico_interno"]


    btm_cmd_sec_cmd_disponiveis_oficiais = btm_cmd_sec_cmd_existencias_oficiais - btm_cmd_sec_cmd_efetivo_adido_oficiais - btm_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio - btm_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno
    btm_cmd_sec_cmd_disponiveis_sargentos = btm_cmd_sec_cmd_existencias_sargentos - btm_cmd_sec_cmd_efetivo_adido_sargentos - btm_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio - btm_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno
    btm_cmd_sec_cmd_disponiveis_pracas = btm_cmd_sec_cmd_existencias_pracas - btm_cmd_sec_cmd_efetivo_adido_pracas - btm_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio - btm_cmd_sec_cmd_nr_pracas_efetivos_servico_interno
    btm_cmd_sec_cmd_disponiveis_civis = btm_cmd_sec_cmd_existencias_civis - btm_cmd_sec_cmd_efetivo_adido_civis - btm_cmd_sec_cmd_nr_civis_efetivos_curso_estagio - btm_cmd_sec_cmd_nr_civis_efetivos_servico_interno

    btm_ccs_disponiveis_oficiais = btm_ccs_existencias_oficiais - btm_ccs_efetivo_adido_oficiais - btm_ccs_nr_oficiais_efetivos_curso_estagio - btm_ccs_nr_oficiais_efetivos_servico_interno
    btm_ccs_disponiveis_sargentos = btm_ccs_existencias_sargentos - btm_ccs_efetivo_adido_sargentos - btm_ccs_nr_sargentos_efetivos_curso_estagio - btm_ccs_nr_sargentos_efetivos_servico_interno
    btm_ccs_disponiveis_pracas = btm_ccs_existencias_pracas - btm_ccs_efetivo_adido_pracas - btm_ccs_nr_pracas_efetivos_curso_estagio - btm_ccs_nr_pracas_efetivos_servico_interno
    btm_ccs_disponiveis_civis = btm_ccs_existencias_civis - btm_ccs_efetivo_adido_civis - btm_ccs_nr_civis_efetivos_curso_estagio - btm_ccs_nr_civis_efetivos_servico_interno

    btm_ctm_disponiveis_oficiais = btm_ctm_existencias_oficiais - btm_ctm_efetivo_adido_oficiais - btm_ctm_nr_oficiais_efetivos_curso_estagio - btm_ctm_nr_oficiais_efetivos_servico_interno
    btm_ctm_disponiveis_sargentos = btm_ctm_existencias_sargentos - btm_ctm_efetivo_adido_sargentos - btm_ctm_nr_sargentos_efetivos_curso_estagio - btm_ctm_nr_sargentos_efetivos_servico_interno
    btm_ctm_disponiveis_pracas = btm_ctm_existencias_pracas - btm_ctm_efetivo_adido_pracas - btm_ctm_nr_pracas_efetivos_curso_estagio - btm_ctm_nr_pracas_efetivos_servico_interno
    btm_ctm_disponiveis_civis = btm_ctm_existencias_civis - btm_ctm_efetivo_adido_civis - btm_ctm_nr_civis_efetivos_curso_estagio - btm_ctm_nr_civis_efetivos_servico_interno

    btm_ctmap_disponiveis_oficiais = btm_ctmap_existencias_oficiais - btm_ctmap_efetivo_adido_oficiais - btm_ctmap_nr_oficiais_efetivos_curso_estagio - btm_ctmap_nr_oficiais_efetivos_servico_interno
    btm_ctmap_disponiveis_sargentos = btm_ctmap_existencias_sargentos - btm_ctmap_efetivo_adido_sargentos - btm_ctmap_nr_sargentos_efetivos_curso_estagio - btm_ctmap_nr_sargentos_efetivos_servico_interno
    btm_ctmap_disponiveis_pracas = btm_ctmap_existencias_pracas - btm_ctmap_efetivo_adido_pracas - btm_ctmap_nr_pracas_efetivos_curso_estagio - btm_ctmap_nr_pracas_efetivos_servico_interno
    btm_ctmap_disponiveis_civis = btm_ctmap_existencias_civis - btm_ctmap_efetivo_adido_civis - btm_ctmap_nr_civis_efetivos_curso_estagio - btm_ctmap_nr_civis_efetivos_servico_interno

    compge_cmd_sec_cmd_disponiveis_oficiais = compge_cmd_sec_cmd_existencias_oficiais - compge_cmd_sec_cmd_efetivo_adido_oficiais - compge_cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio - compge_cmd_sec_cmd_nr_oficiais_efetivos_servico_interno
    compge_cmd_sec_cmd_disponiveis_sargentos = compge_cmd_sec_cmd_existencias_sargentos - compge_cmd_sec_cmd_efetivo_adido_sargentos - compge_cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio - compge_cmd_sec_cmd_nr_sargentos_efetivos_servico_interno
    compge_cmd_sec_cmd_disponiveis_pracas = compge_cmd_sec_cmd_existencias_pracas - compge_cmd_sec_cmd_efetivo_adido_pracas - compge_cmd_sec_cmd_nr_pracas_efetivos_curso_estagio - compge_cmd_sec_cmd_nr_pracas_efetivos_servico_interno
    compge_cmd_sec_cmd_disponiveis_civis = compge_cmd_sec_cmd_existencias_civis - compge_cmd_sec_cmd_efetivo_adido_civis - compge_cmd_sec_cmd_nr_civis_efetivos_curso_estagio - compge_cmd_sec_cmd_nr_civis_efetivos_servico_interno

    compge_pelap_disponiveis_oficiais = compge_pelap_existencias_oficiais - compge_pelap_efetivo_adido_oficiais - compge_pelap_nr_oficiais_efetivos_curso_estagio - compge_pelap_nr_oficiais_efetivos_servico_interno
    compge_pelap_disponiveis_sargentos = compge_pelap_existencias_sargentos - compge_pelap_efetivo_adido_sargentos - compge_pelap_nr_sargentos_efetivos_curso_estagio - compge_pelap_nr_sargentos_efetivos_servico_interno
    compge_pelap_disponiveis_pracas = compge_pelap_existencias_pracas - compge_pelap_efetivo_adido_pracas - compge_pelap_nr_pracas_efetivos_curso_estagio - compge_pelap_nr_pracas_efetivos_servico_interno
    compge_pelap_disponiveis_civis = compge_pelap_existencias_civis - compge_pelap_efetivo_adido_civis - compge_pelap_nr_civis_efetivos_curso_estagio - compge_pelap_nr_civis_efetivos_servico_interno

    compge_pelge_med_disponiveis_oficiais = compge_pelge_med_existencias_oficiais - compge_pelge_med_efetivo_adido_oficiais - compge_pelge_med_nr_oficiais_efetivos_curso_estagio - compge_pelge_med_nr_oficiais_efetivos_servico_interno
    compge_pelge_med_disponiveis_sargentos = compge_pelge_med_existencias_sargentos - compge_pelge_med_efetivo_adido_sargentos - compge_pelge_med_nr_sargentos_efetivos_curso_estagio - compge_pelge_med_nr_sargentos_efetivos_servico_interno
    compge_pelge_med_disponiveis_pracas = compge_pelge_med_existencias_pracas - compge_pelge_med_efetivo_adido_pracas - compge_pelge_med_nr_pracas_efetivos_curso_estagio - compge_pelge_med_nr_pracas_efetivos_servico_interno
    compge_pelge_med_disponiveis_civis = compge_pelge_med_existencias_civis - compge_pelge_med_efetivo_adido_civis - compge_pelge_med_nr_civis_efetivos_curso_estagio - compge_pelge_med_nr_civis_efetivos_servico_interno

    compge_pelge_lig_disponiveis_oficiais = compge_pelge_lig_existencias_oficiais - compge_pelge_lig_efetivo_adido_oficiais - compge_pelge_lig_nr_oficiais_efetivos_curso_estagio - compge_pelge_lig_nr_oficiais_efetivos_servico_interno
    compge_pelge_lig_disponiveis_sargentos = compge_pelge_lig_existencias_sargentos - compge_pelge_lig_efetivo_adido_sargentos - compge_pelge_lig_nr_sargentos_efetivos_curso_estagio - compge_pelge_lig_nr_sargentos_efetivos_servico_interno
    compge_pelge_lig_disponiveis_pracas = compge_pelge_lig_existencias_pracas - compge_pelge_lig_efetivo_adido_pracas - compge_pelge_lig_nr_pracas_efetivos_curso_estagio - compge_pelge_lig_nr_pracas_efetivos_servico_interno
    compge_pelge_lig_disponiveis_civis = compge_pelge_lig_existencias_civis - compge_pelge_lig_efetivo_adido_civis - compge_pelge_lig_nr_civis_efetivos_curso_estagio - compge_pelge_lig_nr_civis_efetivos_servico_interno

    cmd_sec_cmd_disponiveis_oficiais = cmd_sec_cmd_existencias_oficiais - cmd_sec_cmd_efetivo_adido_oficiais - cmd_sec_cmd_nr_oficiais_efetivos_curso_estagio - cmd_sec_cmd_nr_oficiais_efetivos_servico_interno
    cmd_sec_cmd_disponiveis_sargentos = cmd_sec_cmd_existencias_sargentos - cmd_sec_cmd_efetivo_adido_sargentos - cmd_sec_cmd_nr_sargentos_efetivos_curso_estagio - cmd_sec_cmd_nr_sargentos_efetivos_servico_interno
    cmd_sec_cmd_disponiveis_pracas = cmd_sec_cmd_existencias_pracas - cmd_sec_cmd_efetivo_adido_pracas - cmd_sec_cmd_nr_pracas_efetivos_curso_estagio - cmd_sec_cmd_nr_pracas_efetivos_servico_interno
    cmd_sec_cmd_disponiveis_civis = cmd_sec_cmd_existencias_civis - cmd_sec_cmd_efetivo_adido_civis - cmd_sec_cmd_nr_civis_efetivos_curso_estagio - cmd_sec_cmd_nr_civis_efetivos_servico_interno

    cenge_disponiveis_oficiais = cenge_existencias_oficiais - cenge_efetivo_adido_oficiais - cenge_nr_oficiais_efetivos_curso_estagio - cenge_nr_oficiais_efetivos_servico_interno
    cenge_disponiveis_sargentos = cenge_existencias_sargentos - cenge_efetivo_adido_sargentos - cenge_nr_sargentos_efetivos_curso_estagio - cenge_nr_sargentos_efetivos_servico_interno
    cenge_disponiveis_pracas = cenge_existencias_pracas - cenge_efetivo_adido_pracas - cenge_nr_pracas_efetivos_curso_estagio - cenge_nr_pracas_efetivos_servico_interno
    cenge_disponiveis_civis = cenge_existencias_civis - cenge_efetivo_adido_civis - cenge_nr_civis_efetivos_curso_estagio - cenge_nr_civis_efetivos_servico_interno

    ccs_disponiveis_oficiais = ccs_existencias_oficiais - ccs_efetivo_adido_oficiais - ccs_nr_oficiais_efetivos_curso_estagio - ccs_nr_oficiais_efetivos_servico_interno
    ccs_disponiveis_sargentos = ccs_existencias_sargentos - ccs_efetivo_adido_sargentos - ccs_nr_sargentos_efetivos_curso_estagio - ccs_nr_sargentos_efetivos_servico_interno
    ccs_disponiveis_pracas = ccs_existencias_pracas - ccs_efetivo_adido_pracas - ccs_nr_pracas_efetivos_curso_estagio - ccs_nr_pracas_efetivos_servico_interno
    ccs_disponiveis_civis = ccs_existencias_civis - ccs_efetivo_adido_civis - ccs_nr_civis_efetivos_curso_estagio - ccs_nr_civis_efetivos_servico_interno

    data_mdu = data_convertida.date()

    if request.GET.get("formato") == "excel":
        mdu_template = load_workbook(Path(settings.MEDIA_ROOT) / "excel_files" / "mdu.xlsx")
        em_escrita = mdu_template.active


        em_escrita["C2"] = data_mdu

        em_escrita["C7"] = btm_cmd_sec_cmd_qop_of
        em_escrita["D7"] = btm_cmd_sec_cmd_qop_sarg
        em_escrita["E7"] = btm_cmd_sec_cmd_qop_pr
        em_escrita["F7"] = btm_cmd_sec_cmd_qop_civ

        em_escrita["H7"] = btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos
        em_escrita["I7"] = btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos
        em_escrita["J7"] = btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos
        em_escrita["K7"] = btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos
        em_escrita["L7"] = btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos
        em_escrita["M7"] = btm_cmd_sec_cmd_efetivo_organico_pracas_femininos
        em_escrita["N7"] = btm_cmd_sec_cmd_efetivo_organico_civis

        em_escrita["O7"] = btm_cmd_sec_cmd_efetivo_adido_oficiais
        em_escrita["P7"] = btm_cmd_sec_cmd_efetivo_adido_sargentos
        em_escrita["Q7"] = btm_cmd_sec_cmd_efetivo_adido_pracas
        em_escrita["R7"] = btm_cmd_sec_cmd_efetivo_adido_civis

        em_escrita["S7"] = btm_cmd_sec_cmd_sit_admin_colocado_oficiais
        em_escrita["T7"] = btm_cmd_sec_cmd_sit_admin_colocado_sargentos
        em_escrita["U7"] = btm_cmd_sec_cmd_sit_admin_colocado_pracas

        em_escrita["V7"] = btm_cmd_sec_cmd_sit_admin_deslocado_oficiais
        em_escrita["W7"] = btm_cmd_sec_cmd_sit_admin_deslocado_sargentos
        em_escrita["X7"] = btm_cmd_sec_cmd_sit_admin_deslocado_pracas

        em_escrita["Y7"] = btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais
        em_escrita["Z7"] = btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos
        em_escrita["AA7"] = btm_cmd_sec_cmd_indisponiveis_diligencias_pracas
        em_escrita["AB7"] = btm_cmd_sec_cmd_indisponiveis_diligencias_civis

        em_escrita["AC7"] = btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais
        em_escrita["AD7"] = btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos
        em_escrita["AE7"] = btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas
        em_escrita["AF7"] = btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis

        em_escrita["AG7"] = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH7"] = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI7"] = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ7"] = btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis

        em_escrita["AK7"] = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL7"] = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM7"] = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas
        em_escrita["AN7"] = btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis

        em_escrita["AU7"] = btm_cmd_sec_cmd_disponiveis_oficiais
        em_escrita["AV7"] = btm_cmd_sec_cmd_disponiveis_sargentos
        em_escrita["AW7"] = btm_cmd_sec_cmd_disponiveis_pracas
        em_escrita["AX7"] = btm_cmd_sec_cmd_disponiveis_civis

        em_escrita["C8"] = btm_ccs_qop_of
        em_escrita["D8"] = btm_ccs_qop_sarg
        em_escrita["E8"] = btm_ccs_qop_pr
        em_escrita["F8"] = btm_ccs_qop_civ

        em_escrita["H8"] = btm_ccs_efetivo_organico_oficiais_masculinos
        em_escrita["I8"] = btm_ccs_efetivo_organico_oficiais_femininos
        em_escrita["J8"] = btm_ccs_efetivo_organico_sargentos_masculinos
        em_escrita["K8"] = btm_ccs_efetivo_organico_sargentos_femininos
        em_escrita["L8"] = btm_ccs_efetivo_organico_pracas_masculinos
        em_escrita["M8"] = btm_ccs_efetivo_organico_pracas_femininos
        em_escrita["N8"] = btm_ccs_efetivo_organico_civis

        em_escrita["O8"] = btm_ccs_efetivo_adido_oficiais
        em_escrita["P8"] = btm_ccs_efetivo_adido_sargentos
        em_escrita["Q8"] = btm_ccs_efetivo_adido_pracas
        em_escrita["R8"] = btm_ccs_efetivo_adido_civis

        em_escrita["S8"] = btm_ccs_sit_admin_colocado_oficiais
        em_escrita["T8"] = btm_ccs_sit_admin_colocado_sargentos
        em_escrita["U8"] = btm_ccs_sit_admin_colocado_pracas

        em_escrita["V8"] = btm_ccs_sit_admin_deslocado_oficiais
        em_escrita["W8"] = btm_ccs_sit_admin_deslocado_sargentos
        em_escrita["X8"] = btm_ccs_sit_admin_deslocado_pracas

        em_escrita["Y8"] = btm_ccs_indisponiveis_diligencias_oficiais
        em_escrita["Z8"] = btm_ccs_indisponiveis_diligencias_sargentos
        em_escrita["AA8"] = btm_ccs_indisponiveis_diligencias_pracas
        em_escrita["AB8"] = btm_ccs_indisponiveis_diligencias_civis

        em_escrita["AC8"] = btm_ccs_indisponiveis_doentes_conv_oficiais
        em_escrita["AD8"] = btm_ccs_indisponiveis_doentes_conv_sargentos
        em_escrita["AE8"] = btm_ccs_indisponiveis_doentes_conv_pracas
        em_escrita["AF8"] = btm_ccs_indisponiveis_doentes_conv_civis

        em_escrita["AG8"] = btm_ccs_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH8"] = btm_ccs_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI8"] = btm_ccs_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ8"] = btm_ccs_indisponiveis_licenca_ferias_civis

        em_escrita["AK8"] = btm_ccs_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL8"] = btm_ccs_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM8"] = btm_ccs_indisponiveis_outras_situacoes_pracas
        em_escrita["AN8"] = btm_ccs_indisponiveis_outras_situacoes_civis

        em_escrita["AU8"] = btm_ccs_disponiveis_oficiais
        em_escrita["AV8"] = btm_ccs_disponiveis_sargentos
        em_escrita["AW8"] = btm_ccs_disponiveis_pracas
        em_escrita["AX8"] = btm_ccs_disponiveis_civis

        em_escrita["C9"] = btm_ctm_qop_of
        em_escrita["D9"] = btm_ctm_qop_sarg
        em_escrita["E9"] = btm_ctm_qop_pr
        em_escrita["F9"] = btm_ctm_qop_civ

        em_escrita["H9"] = btm_ctm_efetivo_organico_oficiais_masculinos
        em_escrita["I9"] = btm_ctm_efetivo_organico_oficiais_femininos
        em_escrita["J9"] = btm_ctm_efetivo_organico_sargentos_masculinos
        em_escrita["K9"] = btm_ctm_efetivo_organico_sargentos_femininos
        em_escrita["L9"] = btm_ctm_efetivo_organico_pracas_masculinos
        em_escrita["M9"] = btm_ctm_efetivo_organico_pracas_femininos
        em_escrita["N9"] = btm_ctm_efetivo_organico_civis

        em_escrita["O9"] = btm_ctm_efetivo_adido_oficiais
        em_escrita["P9"] = btm_ctm_efetivo_adido_sargentos
        em_escrita["Q9"] = btm_ctm_efetivo_adido_pracas
        em_escrita["R9"] = btm_ctm_efetivo_adido_civis

        em_escrita["S9"] = btm_ctm_sit_admin_colocado_oficiais
        em_escrita["T9"] = btm_ctm_sit_admin_colocado_sargentos
        em_escrita["U9"] = btm_ctm_sit_admin_colocado_pracas

        em_escrita["V9"] = btm_ctm_sit_admin_deslocado_oficiais
        em_escrita["W9"] = btm_ctm_sit_admin_deslocado_sargentos
        em_escrita["X9"] = btm_ctm_sit_admin_deslocado_pracas

        em_escrita["Y9"] = btm_ctm_indisponiveis_diligencias_oficiais
        em_escrita["Z9"] = btm_ctm_indisponiveis_diligencias_sargentos
        em_escrita["AA9"] = btm_ctm_indisponiveis_diligencias_pracas
        em_escrita["AB9"] = btm_ctm_indisponiveis_diligencias_civis

        em_escrita["AC9"] = btm_ctm_indisponiveis_doentes_conv_oficiais
        em_escrita["AD9"] = btm_ctm_indisponiveis_doentes_conv_sargentos
        em_escrita["AE9"] = btm_ctm_indisponiveis_doentes_conv_pracas
        em_escrita["AF9"] = btm_ctm_indisponiveis_doentes_conv_civis

        em_escrita["AG9"] = btm_ctm_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH9"] = btm_ctm_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI9"] = btm_ctm_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ9"] = btm_ctm_indisponiveis_licenca_ferias_civis

        em_escrita["AK9"] = btm_ctm_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL9"] = btm_ctm_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM9"] = btm_ctm_indisponiveis_outras_situacoes_pracas
        em_escrita["AN9"] = btm_ctm_indisponiveis_outras_situacoes_civis

        em_escrita["AU9"] = btm_ctm_disponiveis_oficiais
        em_escrita["AV9"] = btm_ctm_disponiveis_sargentos
        em_escrita["AW9"] = btm_ctm_disponiveis_pracas
        em_escrita["AX9"] = btm_ctm_disponiveis_civis

        em_escrita["C10"] = btm_ctmap_qop_of
        em_escrita["D10"] = btm_ctmap_qop_sarg
        em_escrita["E10"] = btm_ctmap_qop_pr
        em_escrita["F10"] = btm_ctmap_qop_civ

        em_escrita["H10"] = btm_ctmap_efetivo_organico_oficiais_masculinos
        em_escrita["I10"] = btm_ctmap_efetivo_organico_oficiais_femininos
        em_escrita["J10"] = btm_ctmap_efetivo_organico_sargentos_masculinos
        em_escrita["K10"] = btm_ctmap_efetivo_organico_sargentos_femininos
        em_escrita["L10"] = btm_ctmap_efetivo_organico_pracas_masculinos
        em_escrita["M10"] = btm_ctmap_efetivo_organico_pracas_femininos
        em_escrita["N10"] = btm_ctmap_efetivo_organico_civis

        em_escrita["O10"] = btm_ctmap_efetivo_adido_oficiais
        em_escrita["P10"] = btm_ctmap_efetivo_adido_sargentos
        em_escrita["Q10"] = btm_ctmap_efetivo_adido_pracas
        em_escrita["R10"] = btm_ctmap_efetivo_adido_civis

        em_escrita["S10"] = btm_ctmap_sit_admin_colocado_oficiais
        em_escrita["T10"] = btm_ctmap_sit_admin_colocado_sargentos
        em_escrita["U10"] = btm_ctmap_sit_admin_colocado_pracas

        em_escrita["V10"] = btm_ctmap_sit_admin_deslocado_oficiais
        em_escrita["W10"] = btm_ctmap_sit_admin_deslocado_sargentos
        em_escrita["X10"] = btm_ctmap_sit_admin_deslocado_pracas

        em_escrita["Y10"] = btm_ctmap_indisponiveis_diligencias_oficiais
        em_escrita["Z10"] = btm_ctmap_indisponiveis_diligencias_sargentos
        em_escrita["AA10"] = btm_ctmap_indisponiveis_diligencias_pracas
        em_escrita["AB10"] = btm_ctmap_indisponiveis_diligencias_civis

        em_escrita["AC10"] = btm_ctmap_indisponiveis_doentes_conv_oficiais
        em_escrita["AD10"] = btm_ctmap_indisponiveis_doentes_conv_sargentos
        em_escrita["AE10"] = btm_ctmap_indisponiveis_doentes_conv_pracas
        em_escrita["AF10"] = btm_ctmap_indisponiveis_doentes_conv_civis

        em_escrita["AG10"] = btm_ctmap_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH10"] = btm_ctmap_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI10"] = btm_ctmap_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ10"] = btm_ctmap_indisponiveis_licenca_ferias_civis

        em_escrita["AK10"] = btm_ctmap_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL10"] = btm_ctmap_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM10"] = btm_ctmap_indisponiveis_outras_situacoes_pracas
        em_escrita["AN10"] = btm_ctmap_indisponiveis_outras_situacoes_civis

        em_escrita["AU10"] = btm_ctmap_disponiveis_oficiais
        em_escrita["AV10"] = btm_ctmap_disponiveis_sargentos
        em_escrita["AW10"] = btm_ctmap_disponiveis_pracas
        em_escrita["AX10"] = btm_ctmap_disponiveis_civis

        em_escrita["C13"] = compge_cmd_sec_cmd_qop_of
        em_escrita["D13"] = compge_cmd_sec_cmd_qop_sarg
        em_escrita["E13"] = compge_cmd_sec_cmd_qop_pr
        em_escrita["F13"] = compge_cmd_sec_cmd_qop_civ

        em_escrita["H13"] = compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos
        em_escrita["I13"] = compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos
        em_escrita["J13"] = compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos
        em_escrita["K13"] = compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos
        em_escrita["L13"] = compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos
        em_escrita["M13"] = compge_cmd_sec_cmd_efetivo_organico_pracas_femininos
        em_escrita["N13"] = compge_cmd_sec_cmd_efetivo_organico_civis

        em_escrita["O13"] = compge_cmd_sec_cmd_efetivo_adido_oficiais
        em_escrita["P13"] = compge_cmd_sec_cmd_efetivo_adido_sargentos
        em_escrita["Q13"] = compge_cmd_sec_cmd_efetivo_adido_pracas
        em_escrita["R13"] = compge_cmd_sec_cmd_efetivo_adido_civis

        em_escrita["S13"] = compge_cmd_sec_cmd_sit_admin_colocado_oficiais
        em_escrita["T13"] = compge_cmd_sec_cmd_sit_admin_colocado_sargentos
        em_escrita["U13"] = compge_cmd_sec_cmd_sit_admin_colocado_pracas

        em_escrita["V13"] = compge_cmd_sec_cmd_sit_admin_deslocado_oficiais
        em_escrita["W13"] = compge_cmd_sec_cmd_sit_admin_deslocado_sargentos
        em_escrita["X13"] = compge_cmd_sec_cmd_sit_admin_deslocado_pracas

        em_escrita["Y13"] = compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais
        em_escrita["Z13"] = compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos
        em_escrita["AA13"] = compge_cmd_sec_cmd_indisponiveis_diligencias_pracas
        em_escrita["AB13"] = compge_cmd_sec_cmd_indisponiveis_diligencias_civis

        em_escrita["AC13"] = compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais
        em_escrita["AD13"] = compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos
        em_escrita["AE13"] = compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas
        em_escrita["AF13"] = compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis

        em_escrita["AG13"] = compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH13"] = compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI13"] = compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ13"] = compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis

        em_escrita["AK13"] = compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL13"] = compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM13"] = compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas
        em_escrita["AN13"] = compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis

        em_escrita["AU13"] = compge_cmd_sec_cmd_disponiveis_oficiais
        em_escrita["AV13"] = compge_cmd_sec_cmd_disponiveis_sargentos
        em_escrita["AW13"] = compge_cmd_sec_cmd_disponiveis_pracas
        em_escrita["AX13"] = compge_cmd_sec_cmd_disponiveis_civis

        em_escrita["C14"] = compge_pelap_qop_of
        em_escrita["D14"] = compge_pelap_qop_sarg
        em_escrita["E14"] = compge_pelap_qop_pr
        em_escrita["F14"] = compge_pelap_qop_civ

        em_escrita["H14"] = compge_pelap_efetivo_organico_oficiais_masculinos
        em_escrita["I14"] = compge_pelap_efetivo_organico_oficiais_femininos
        em_escrita["J14"] = compge_pelap_efetivo_organico_sargentos_masculinos
        em_escrita["K14"] = compge_pelap_efetivo_organico_sargentos_femininos
        em_escrita["L14"] = compge_pelap_efetivo_organico_pracas_masculinos
        em_escrita["M14"] = compge_pelap_efetivo_organico_pracas_femininos
        em_escrita["N14"] = compge_pelap_efetivo_organico_civis

        em_escrita["O14"] = compge_pelap_efetivo_adido_oficiais
        em_escrita["P14"] = compge_pelap_efetivo_adido_sargentos
        em_escrita["Q14"] = compge_pelap_efetivo_adido_pracas
        em_escrita["R14"] = compge_pelap_efetivo_adido_civis

        em_escrita["S14"] = compge_pelap_sit_admin_colocado_oficiais
        em_escrita["T14"] = compge_pelap_sit_admin_colocado_sargentos
        em_escrita["U14"] = compge_pelap_sit_admin_colocado_pracas

        em_escrita["V14"] = compge_pelap_sit_admin_deslocado_oficiais
        em_escrita["W14"] = compge_pelap_sit_admin_deslocado_sargentos
        em_escrita["X14"] = compge_pelap_sit_admin_deslocado_pracas

        em_escrita["Y14"] = compge_pelap_indisponiveis_diligencias_oficiais
        em_escrita["Z14"] = compge_pelap_indisponiveis_diligencias_sargentos
        em_escrita["AA14"] = compge_pelap_indisponiveis_diligencias_pracas
        em_escrita["AB14"] = compge_pelap_indisponiveis_diligencias_civis

        em_escrita["AC14"] = compge_pelap_indisponiveis_doentes_conv_oficiais
        em_escrita["AD14"] = compge_pelap_indisponiveis_doentes_conv_sargentos
        em_escrita["AE14"] = compge_pelap_indisponiveis_doentes_conv_pracas
        em_escrita["AF14"] = compge_pelap_indisponiveis_doentes_conv_civis

        em_escrita["AG14"] = compge_pelap_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH14"] = compge_pelap_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI14"] = compge_pelap_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ14"] = compge_pelap_indisponiveis_licenca_ferias_civis

        em_escrita["AK14"] = compge_pelap_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL14"] = compge_pelap_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM14"] = compge_pelap_indisponiveis_outras_situacoes_pracas
        em_escrita["AN14"] = compge_pelap_indisponiveis_outras_situacoes_civis

        em_escrita["AU14"] = compge_pelap_disponiveis_oficiais
        em_escrita["AV14"] = compge_pelap_disponiveis_sargentos
        em_escrita["AW14"] = compge_pelap_disponiveis_pracas
        em_escrita["AX14"] = compge_pelap_disponiveis_civis

        em_escrita["C15"] = compge_pelge_med_qop_of
        em_escrita["D15"] = compge_pelge_med_qop_sarg
        em_escrita["E15"] = compge_pelge_med_qop_pr
        em_escrita["F15"] = compge_pelge_med_qop_civ

        em_escrita["H15"] = compge_pelge_med_efetivo_organico_oficiais_masculinos
        em_escrita["I15"] = compge_pelge_med_efetivo_organico_oficiais_femininos
        em_escrita["J15"] = compge_pelge_med_efetivo_organico_sargentos_masculinos
        em_escrita["K15"] = compge_pelge_med_efetivo_organico_sargentos_femininos
        em_escrita["L15"] = compge_pelge_med_efetivo_organico_pracas_masculinos
        em_escrita["M15"] = compge_pelge_med_efetivo_organico_pracas_femininos
        em_escrita["N15"] = compge_pelge_med_efetivo_organico_civis

        em_escrita["O15"] = compge_pelge_med_efetivo_adido_oficiais
        em_escrita["P15"] = compge_pelge_med_efetivo_adido_sargentos
        em_escrita["Q15"] = compge_pelge_med_efetivo_adido_pracas
        em_escrita["R15"] = compge_pelge_med_efetivo_adido_civis

        em_escrita["S15"] = compge_pelge_med_sit_admin_colocado_oficiais
        em_escrita["T15"] = compge_pelge_med_sit_admin_colocado_sargentos
        em_escrita["U15"] = compge_pelge_med_sit_admin_colocado_pracas

        em_escrita["V15"] = compge_pelge_med_sit_admin_deslocado_oficiais
        em_escrita["W15"] = compge_pelge_med_sit_admin_deslocado_sargentos
        em_escrita["X15"] = compge_pelge_med_sit_admin_deslocado_pracas

        em_escrita["Y15"] = compge_pelge_med_indisponiveis_diligencias_oficiais
        em_escrita["Z15"] = compge_pelge_med_indisponiveis_diligencias_sargentos
        em_escrita["AA15"] = compge_pelge_med_indisponiveis_diligencias_pracas
        em_escrita["AB15"] = compge_pelge_med_indisponiveis_diligencias_civis

        em_escrita["AC15"] = compge_pelge_med_indisponiveis_doentes_conv_oficiais
        em_escrita["AD15"] = compge_pelge_med_indisponiveis_doentes_conv_sargentos
        em_escrita["AE15"] = compge_pelge_med_indisponiveis_doentes_conv_pracas
        em_escrita["AF15"] = compge_pelge_med_indisponiveis_doentes_conv_civis

        em_escrita["AG15"] = compge_pelge_med_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH15"] = compge_pelge_med_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI15"] = compge_pelge_med_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ15"] = compge_pelge_med_indisponiveis_licenca_ferias_civis

        em_escrita["AK15"] = compge_pelge_med_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL15"] = compge_pelge_med_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM15"] = compge_pelge_med_indisponiveis_outras_situacoes_pracas
        em_escrita["AN15"] = compge_pelge_med_indisponiveis_outras_situacoes_civis

        em_escrita["AU15"] = compge_pelge_med_disponiveis_oficiais
        em_escrita["AV15"] = compge_pelge_med_disponiveis_sargentos
        em_escrita["AW15"] = compge_pelge_med_disponiveis_pracas
        em_escrita["AX15"] = compge_pelge_med_disponiveis_civis

        em_escrita["C16"] = compge_pelge_lig_qop_of
        em_escrita["D16"] = compge_pelge_lig_qop_sarg
        em_escrita["E16"] = compge_pelge_lig_qop_pr
        em_escrita["F16"] = compge_pelge_lig_qop_civ

        em_escrita["H16"] = compge_pelge_lig_efetivo_organico_oficiais_masculinos
        em_escrita["I16"] = compge_pelge_lig_efetivo_organico_oficiais_femininos
        em_escrita["J16"] = compge_pelge_lig_efetivo_organico_sargentos_masculinos
        em_escrita["K16"] = compge_pelge_lig_efetivo_organico_sargentos_femininos
        em_escrita["L16"] = compge_pelge_lig_efetivo_organico_pracas_masculinos
        em_escrita["M16"] = compge_pelge_lig_efetivo_organico_pracas_femininos
        em_escrita["N16"] = compge_pelge_lig_efetivo_organico_civis

        em_escrita["O16"] = compge_pelge_lig_efetivo_adido_oficiais
        em_escrita["P16"] = compge_pelge_lig_efetivo_adido_sargentos
        em_escrita["Q16"] = compge_pelge_lig_efetivo_adido_pracas
        em_escrita["R16"] = compge_pelge_lig_efetivo_adido_civis

        em_escrita["S16"] = compge_pelge_lig_sit_admin_colocado_oficiais
        em_escrita["T16"] = compge_pelge_lig_sit_admin_colocado_sargentos
        em_escrita["U16"] = compge_pelge_lig_sit_admin_colocado_pracas

        em_escrita["V16"] = compge_pelge_lig_sit_admin_deslocado_oficiais
        em_escrita["W16"] = compge_pelge_lig_sit_admin_deslocado_sargentos
        em_escrita["X16"] = compge_pelge_lig_sit_admin_deslocado_pracas

        em_escrita["Y16"] = compge_pelge_lig_indisponiveis_diligencias_oficiais
        em_escrita["Z16"] = compge_pelge_lig_indisponiveis_diligencias_sargentos
        em_escrita["AA16"] = compge_pelge_lig_indisponiveis_diligencias_pracas
        em_escrita["AB16"] = compge_pelge_lig_indisponiveis_diligencias_civis

        em_escrita["AC16"] = compge_pelge_lig_indisponiveis_doentes_conv_oficiais
        em_escrita["AD16"] = compge_pelge_lig_indisponiveis_doentes_conv_sargentos
        em_escrita["AE16"] = compge_pelge_lig_indisponiveis_doentes_conv_pracas
        em_escrita["AF16"] = compge_pelge_lig_indisponiveis_doentes_conv_civis

        em_escrita["AG16"] = compge_pelge_lig_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH16"] = compge_pelge_lig_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI16"] = compge_pelge_lig_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ16"] = compge_pelge_lig_indisponiveis_licenca_ferias_civis

        em_escrita["AK16"] = compge_pelge_lig_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL16"] = compge_pelge_lig_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM16"] = compge_pelge_lig_indisponiveis_outras_situacoes_pracas
        em_escrita["AN16"] = compge_pelge_lig_indisponiveis_outras_situacoes_civis

        em_escrita["AU16"] = compge_pelge_lig_disponiveis_oficiais
        em_escrita["AV16"] = compge_pelge_lig_disponiveis_sargentos
        em_escrita["AW16"] = compge_pelge_lig_disponiveis_pracas
        em_escrita["AX16"] = compge_pelge_lig_disponiveis_civis

        em_escrita["C19"] = cmd_sec_cmd_qop_of
        em_escrita["D19"] = cmd_sec_cmd_qop_sarg
        em_escrita["E19"] = cmd_sec_cmd_qop_pr
        em_escrita["F19"] = cmd_sec_cmd_qop_civ

        em_escrita["H19"] = cmd_sec_cmd_efetivo_organico_oficiais_masculinos
        em_escrita["I19"] = cmd_sec_cmd_efetivo_organico_oficiais_femininos
        em_escrita["J19"] = cmd_sec_cmd_efetivo_organico_sargentos_masculinos
        em_escrita["K19"] = cmd_sec_cmd_efetivo_organico_sargentos_femininos
        em_escrita["L19"] = cmd_sec_cmd_efetivo_organico_pracas_masculinos
        em_escrita["M19"] = cmd_sec_cmd_efetivo_organico_pracas_femininos
        em_escrita["N19"] = cmd_sec_cmd_efetivo_organico_civis

        em_escrita["O19"] = cmd_sec_cmd_efetivo_adido_oficiais
        em_escrita["P19"] = cmd_sec_cmd_efetivo_adido_sargentos
        em_escrita["Q19"] = cmd_sec_cmd_efetivo_adido_pracas
        em_escrita["R19"] = cmd_sec_cmd_efetivo_adido_civis

        em_escrita["S19"] = cmd_sec_cmd_sit_admin_colocado_oficiais
        em_escrita["T19"] = cmd_sec_cmd_sit_admin_colocado_sargentos
        em_escrita["U19"] = cmd_sec_cmd_sit_admin_colocado_pracas

        em_escrita["V19"] = cmd_sec_cmd_sit_admin_deslocado_oficiais
        em_escrita["W19"] = cmd_sec_cmd_sit_admin_deslocado_sargentos
        em_escrita["X19"] = cmd_sec_cmd_sit_admin_deslocado_pracas

        em_escrita["Y19"] = cmd_sec_cmd_indisponiveis_diligencias_oficiais
        em_escrita["Z19"] = cmd_sec_cmd_indisponiveis_diligencias_sargentos
        em_escrita["AA19"] = cmd_sec_cmd_indisponiveis_diligencias_pracas
        em_escrita["AB19"] = cmd_sec_cmd_indisponiveis_diligencias_civis

        em_escrita["AC19"] = cmd_sec_cmd_indisponiveis_doentes_conv_oficiais
        em_escrita["AD19"] = cmd_sec_cmd_indisponiveis_doentes_conv_sargentos
        em_escrita["AE19"] = cmd_sec_cmd_indisponiveis_doentes_conv_pracas
        em_escrita["AF19"] = cmd_sec_cmd_indisponiveis_doentes_conv_civis

        em_escrita["AG19"] = cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH19"] = cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI19"] = cmd_sec_cmd_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ19"] = cmd_sec_cmd_indisponiveis_licenca_ferias_civis

        em_escrita["AK19"] = cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL19"] = cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM19"] = cmd_sec_cmd_indisponiveis_outras_situacoes_pracas
        em_escrita["AN19"] = cmd_sec_cmd_indisponiveis_outras_situacoes_civis

        em_escrita["AU19"] = cmd_sec_cmd_disponiveis_oficiais
        em_escrita["AV19"] = cmd_sec_cmd_disponiveis_sargentos
        em_escrita["AW19"] = cmd_sec_cmd_disponiveis_pracas
        em_escrita["AX19"] = cmd_sec_cmd_disponiveis_civis

        em_escrita["C20"] = cenge_qop_of
        em_escrita["D20"] = cenge_qop_sarg
        em_escrita["E20"] = cenge_qop_pr
        em_escrita["F20"] = cenge_qop_civ

        em_escrita["H20"] = cenge_efetivo_organico_oficiais_masculinos
        em_escrita["I20"] = cenge_efetivo_organico_oficiais_femininos
        em_escrita["J20"] = cenge_efetivo_organico_sargentos_masculinos
        em_escrita["K20"] = cenge_efetivo_organico_sargentos_femininos
        em_escrita["L20"] = cenge_efetivo_organico_pracas_masculinos
        em_escrita["M20"] = cenge_efetivo_organico_pracas_femininos
        em_escrita["N20"] = cenge_efetivo_organico_civis

        em_escrita["O20"] = cenge_efetivo_adido_oficiais
        em_escrita["P20"] = cenge_efetivo_adido_sargentos
        em_escrita["Q20"] = cenge_efetivo_adido_pracas
        em_escrita["R20"] = cenge_efetivo_adido_civis

        em_escrita["S20"] = cenge_sit_admin_colocado_oficiais
        em_escrita["T20"] = cenge_sit_admin_colocado_sargentos
        em_escrita["U20"] = cenge_sit_admin_colocado_pracas

        em_escrita["V20"] = cenge_sit_admin_deslocado_oficiais
        em_escrita["W20"] = cenge_sit_admin_deslocado_sargentos
        em_escrita["X20"] = cenge_sit_admin_deslocado_pracas

        em_escrita["Y20"] = cenge_indisponiveis_diligencias_oficiais
        em_escrita["Z20"] = cenge_indisponiveis_diligencias_sargentos
        em_escrita["AA20"] = cenge_indisponiveis_diligencias_pracas
        em_escrita["AB20"] = cenge_indisponiveis_diligencias_civis

        em_escrita["AC20"] = cenge_indisponiveis_doentes_conv_oficiais
        em_escrita["AD20"] = cenge_indisponiveis_doentes_conv_sargentos
        em_escrita["AE20"] = cenge_indisponiveis_doentes_conv_pracas
        em_escrita["AF20"] = cenge_indisponiveis_doentes_conv_civis

        em_escrita["AG20"] = cenge_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH20"] = cenge_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI20"] = cenge_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ20"] = cenge_indisponiveis_licenca_ferias_civis

        em_escrita["AK20"] = cenge_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL20"] = cenge_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM20"] = cenge_indisponiveis_outras_situacoes_pracas
        em_escrita["AN20"] = cenge_indisponiveis_outras_situacoes_civis

        em_escrita["AU20"] = cenge_disponiveis_oficiais
        em_escrita["AV20"] = cenge_disponiveis_sargentos
        em_escrita["AW20"] = cenge_disponiveis_pracas
        em_escrita["AX20"] = cenge_disponiveis_civis

        em_escrita["C21"] = ccs_qop_of
        em_escrita["D21"] = ccs_qop_sarg
        em_escrita["E21"] = ccs_qop_pr
        em_escrita["F21"] = ccs_qop_civ

        em_escrita["H21"] = ccs_efetivo_organico_oficiais_masculinos
        em_escrita["I21"] = ccs_efetivo_organico_oficiais_femininos
        em_escrita["J21"] = ccs_efetivo_organico_sargentos_masculinos
        em_escrita["K21"] = ccs_efetivo_organico_sargentos_femininos
        em_escrita["L21"] = ccs_efetivo_organico_pracas_masculinos
        em_escrita["M21"] = ccs_efetivo_organico_pracas_femininos
        em_escrita["N21"] = ccs_efetivo_organico_civis

        em_escrita["O21"] = ccs_efetivo_adido_oficiais
        em_escrita["P21"] = ccs_efetivo_adido_sargentos
        em_escrita["Q21"] = ccs_efetivo_adido_pracas
        em_escrita["R21"] = ccs_efetivo_adido_civis

        em_escrita["S21"] = ccs_sit_admin_colocado_oficiais
        em_escrita["T21"] = ccs_sit_admin_colocado_sargentos
        em_escrita["U21"] = ccs_sit_admin_colocado_pracas

        em_escrita["V21"] = ccs_sit_admin_deslocado_oficiais
        em_escrita["W21"] = ccs_sit_admin_deslocado_sargentos
        em_escrita["X21"] = ccs_sit_admin_deslocado_pracas

        em_escrita["Y21"] = ccs_indisponiveis_diligencias_oficiais
        em_escrita["Z21"] = ccs_indisponiveis_diligencias_sargentos
        em_escrita["AA21"] = ccs_indisponiveis_diligencias_pracas
        em_escrita["AB21"] = ccs_indisponiveis_diligencias_civis

        em_escrita["AC21"] = ccs_indisponiveis_doentes_conv_oficiais
        em_escrita["AD21"] = ccs_indisponiveis_doentes_conv_sargentos
        em_escrita["AE21"] = ccs_indisponiveis_doentes_conv_pracas
        em_escrita["AF21"] = ccs_indisponiveis_doentes_conv_civis

        em_escrita["AG21"] = ccs_indisponiveis_licenca_ferias_oficiais
        em_escrita["AH21"] = ccs_indisponiveis_licenca_ferias_sargentos
        em_escrita["AI21"] = ccs_indisponiveis_licenca_ferias_pracas
        em_escrita["AJ21"] = ccs_indisponiveis_licenca_ferias_civis

        em_escrita["AK21"] = ccs_indisponiveis_outras_situacoes_oficiais
        em_escrita["AL21"] = ccs_indisponiveis_outras_situacoes_sargentos
        em_escrita["AM21"] = ccs_indisponiveis_outras_situacoes_pracas
        em_escrita["AN21"] = ccs_indisponiveis_outras_situacoes_civis

        em_escrita["AU21"] = ccs_disponiveis_oficiais
        em_escrita["AV21"] = ccs_disponiveis_sargentos
        em_escrita["AW21"] = ccs_disponiveis_pracas
        em_escrita["AX21"] = ccs_disponiveis_civis

        ficheiro = BytesIO()
        mdu_template.save(ficheiro)
        mdu_template.close()
        ficheiro.seek(0)
        resposta = FileResponse(
            ficheiro,
            as_attachment=True,
            filename=f"MDU_RTm_{data_convertida:%Y%m%d_%H%M%S}.xlsx",
        )
        resposta["Cache-Control"] = "private, no-store"
        return resposta


    context = {
        "instante_exportacao": data_convertida.isoformat(),

        # RTm

        'rtm_geral_soma_efetivo_organico_oficiais_masculinos': rtm_geral_soma_efetivo_organico_oficiais_masculinos,
        'rtm_geral_soma_efetivo_organico_oficiais_femininos': rtm_geral_soma_efetivo_organico_oficiais_femininos,
        'rtm_geral_soma_efetivo_organico_sargentos_masculinos': rtm_geral_soma_efetivo_organico_sargentos_masculinos,
        'rtm_geral_soma_efetivo_organico_sargentos_femininos': rtm_geral_soma_efetivo_organico_sargentos_femininos,
        'rtm_geral_soma_efetivo_organico_pracas_masculinos': rtm_geral_soma_efetivo_organico_pracas_masculinos,
        'rtm_geral_soma_efetivo_organico_pracas_femininos': rtm_geral_soma_efetivo_organico_pracas_femininos,
        'rtm_geral_soma_efetivo_organico_civis': rtm_geral_soma_efetivo_organico_civis,

        'rtm_geral_soma_efetivo_adido_oficiais': rtm_geral_soma_efetivo_adido_oficiais,
        'rtm_geral_soma_efetivo_adido_sargentos': rtm_geral_soma_efetivo_adido_sargentos,
        'rtm_geral_soma_efetivo_adido_pracas': rtm_geral_soma_efetivo_adido_pracas,
        'rtm_geral_soma_efetivo_adido_civis': rtm_geral_soma_efetivo_adido_civis,

        'rtm_geral_soma_sit_admin_colocado_oficiais': rtm_geral_soma_sit_admin_colocado_oficiais,
        'rtm_geral_soma_sit_admin_colocado_sargentos': rtm_geral_soma_sit_admin_colocado_sargentos,
        'rtm_geral_soma_sit_admin_colocado_pracas': rtm_geral_soma_sit_admin_colocado_pracas,

        'rtm_geral_soma_sit_admin_deslocado_oficiais': rtm_geral_soma_sit_admin_deslocado_oficiais,
        'rtm_geral_soma_sit_admin_deslocado_sargentos': rtm_geral_soma_sit_admin_deslocado_sargentos,
        'rtm_geral_soma_sit_admin_deslocado_pracas': rtm_geral_soma_sit_admin_deslocado_pracas,

        'rtm_geral_soma_indisponiveis_diligencias_oficiais': rtm_geral_soma_indisponiveis_diligencias_oficiais,
        'rtm_geral_soma_indisponiveis_diligencias_sargentos': rtm_geral_soma_indisponiveis_diligencias_sargentos,
        'rtm_geral_soma_indisponiveis_diligencias_pracas': rtm_geral_soma_indisponiveis_diligencias_pracas,
        'rtm_geral_soma_indisponiveis_diligencias_civis': rtm_geral_soma_indisponiveis_diligencias_civis,

        'rtm_geral_soma_indisponiveis_doentes_conv_oficiais': rtm_geral_soma_indisponiveis_doentes_conv_oficiais,
        'rtm_geral_soma_indisponiveis_doentes_conv_sargentos': rtm_geral_soma_indisponiveis_doentes_conv_sargentos,
        'rtm_geral_soma_indisponiveis_doentes_conv_pracas': rtm_geral_soma_indisponiveis_doentes_conv_pracas,
        'rtm_geral_soma_indisponiveis_doentes_conv_civis': rtm_geral_soma_indisponiveis_doentes_conv_civis,

        'rtm_geral_soma_indisponiveis_licenca_ferias_oficiais': rtm_geral_soma_indisponiveis_licenca_ferias_oficiais,
        'rtm_geral_soma_indisponiveis_licenca_ferias_sargentos': rtm_geral_soma_indisponiveis_licenca_ferias_sargentos,
        'rtm_geral_soma_indisponiveis_licenca_ferias_pracas': rtm_geral_soma_indisponiveis_licenca_ferias_pracas,
        'rtm_geral_soma_indisponiveis_licenca_ferias_civis': rtm_geral_soma_indisponiveis_licenca_ferias_civis,

        'rtm_geral_soma_indisponiveis_outras_situacoes_oficiais': rtm_geral_soma_indisponiveis_outras_situacoes_oficiais,
        'rtm_geral_soma_indisponiveis_outras_situacoes_sargentos': rtm_geral_soma_indisponiveis_outras_situacoes_sargentos,
        'rtm_geral_soma_indisponiveis_outras_situacoes_pracas': rtm_geral_soma_indisponiveis_outras_situacoes_pracas,
        'rtm_geral_soma_indisponiveis_outras_situacoes_civis': rtm_geral_soma_indisponiveis_outras_situacoes_civis,

        'rtm_geral_soma_existencias_oficiais': rtm_geral_soma_existencias_oficiais,
        'rtm_geral_soma_existencias_sargentos': rtm_geral_soma_existencias_sargentos,
        'rtm_geral_soma_existencias_pracas': rtm_geral_soma_existencias_pracas,
        'rtm_geral_soma_existencias_civis': rtm_geral_soma_existencias_civis,

        'rtm_geral_soma_efetivo_organico': rtm_geral_soma_efetivo_organico,
        'rtm_geral_soma_efetivo_adido': rtm_geral_soma_efetivo_adido,
        'rtm_geral_soma_sit_admin_colocado': rtm_geral_soma_sit_admin_colocado,
        'rtm_geral_soma_sit_admin_deslocado': rtm_geral_soma_sit_admin_deslocado,
        'rtm_geral_soma_indisponiveis_diligencias': rtm_geral_soma_indisponiveis_diligencias,
        'rtm_geral_soma_indisponiveis_doentes_conv': rtm_geral_soma_indisponiveis_doentes_conv,
        'rtm_geral_soma_indisponiveis_licenca_ferias': rtm_geral_soma_indisponiveis_licenca_ferias,
        'rtm_geral_soma_indisponiveis_outras_situacoes': rtm_geral_soma_indisponiveis_outras_situacoes,
        'rtm_geral_soma_existencias': rtm_geral_soma_existencias,



        # QUANTITTIVOS QOP

        # BTm

        'btm_cmd_sec_cmd_qop_of': btm_cmd_sec_cmd_qop_of,
        'btm_cmd_sec_cmd_qop_sarg': btm_cmd_sec_cmd_qop_sarg,
        'btm_cmd_sec_cmd_qop_pr': btm_cmd_sec_cmd_qop_pr,
        'btm_cmd_sec_cmd_qop_civ': btm_cmd_sec_cmd_qop_civ,

        'btm_ccs_qop_of': btm_ccs_qop_of,
        'btm_ccs_qop_sarg': btm_ccs_qop_sarg,
        'btm_ccs_qop_pr': btm_ccs_qop_pr,
        'btm_ccs_qop_civ': btm_ccs_qop_civ,

        'btm_ctm_qop_of': btm_ctm_qop_of,
        'btm_ctm_qop_sarg': btm_ctm_qop_sarg,
        'btm_ctm_qop_pr': btm_ctm_qop_pr,
        'btm_ctm_qop_civ': btm_ctm_qop_civ,

        'btm_ctmap_qop_of': btm_ctmap_qop_of,
        'btm_ctmap_qop_sarg': btm_ctmap_qop_sarg,
        'btm_ctmap_qop_pr': btm_ctmap_qop_pr,
        'btm_ctmap_qop_civ': btm_ctmap_qop_civ,

        'btm_geral_soma_qop_of': btm_geral_soma_qop_of,
        'btm_geral_soma_qop_sarg': btm_geral_soma_qop_sarg,
        'btm_geral_soma_qop_pr': btm_geral_soma_qop_pr,
        'btm_geral_soma_qop_civ': btm_geral_soma_qop_civ,

        'btm_geral_soma_qop': btm_geral_soma_qop,

        # CompGE

        'compge_cmd_sec_cmd_qop_of': compge_cmd_sec_cmd_qop_of,
        'compge_cmd_sec_cmd_qop_sarg': compge_cmd_sec_cmd_qop_sarg,
        'compge_cmd_sec_cmd_qop_pr': compge_cmd_sec_cmd_qop_pr,
        'compge_cmd_sec_cmd_qop_civ': compge_cmd_sec_cmd_qop_civ,

        'compge_pelap_qop_of': compge_pelap_qop_of,
        'compge_pelap_qop_sarg': compge_pelap_qop_sarg,
        'compge_pelap_qop_pr': compge_pelap_qop_pr,
        'compge_pelap_qop_civ': compge_pelap_qop_civ,

        'compge_pelge_med_qop_of': compge_pelge_med_qop_of,
        'compge_pelge_med_qop_sarg': compge_pelge_med_qop_sarg,
        'compge_pelge_med_qop_pr': compge_pelge_med_qop_pr,
        'compge_pelge_med_qop_civ': compge_pelge_med_qop_civ,

        'compge_pelge_lig_qop_of': compge_pelge_lig_qop_of,
        'compge_pelge_lig_qop_sarg': compge_pelge_lig_qop_sarg,
        'compge_pelge_lig_qop_pr': compge_pelge_lig_qop_pr,
        'compge_pelge_lig_qop_civ': compge_pelge_lig_qop_civ,

        'compge_geral_soma_qop_of': compge_geral_soma_qop_of,
        'compge_geral_soma_qop_sarg': compge_geral_soma_qop_sarg,
        'compge_geral_soma_qop_pr': compge_geral_soma_qop_pr,
        'compge_geral_soma_qop_civ': compge_geral_soma_qop_civ,

        'compge_geral_soma_qop': compge_geral_soma_qop,

        'rtm_geral_soma_qop_of': rtm_geral_soma_qop_of,
        'rtm_geral_soma_qop_sarg': rtm_geral_soma_qop_sarg,
        'rtm_geral_soma_qop_pr': rtm_geral_soma_qop_pr,
        'rtm_geral_soma_qop_civ': rtm_geral_soma_qop_civ,

        'rtm_geral_soma_qop': rtm_geral_soma_qop,

        # RTm

        'cmd_sec_cmd_qop_of': cmd_sec_cmd_qop_of,
        'cmd_sec_cmd_qop_sarg': cmd_sec_cmd_qop_sarg,
        'cmd_sec_cmd_qop_pr': cmd_sec_cmd_qop_pr,
        'cmd_sec_cmd_qop_civ': cmd_sec_cmd_qop_civ,

        'cenge_qop_of': cenge_qop_of,
        'cenge_qop_sarg': cenge_qop_sarg,
        'cenge_qop_pr': cenge_qop_pr,
        'cenge_qop_civ': cenge_qop_civ,

        'ccs_qop_of': ccs_qop_of,
        'ccs_qop_sarg': ccs_qop_sarg,
        'ccs_qop_pr': ccs_qop_pr,
        'ccs_qop_civ': ccs_qop_civ,

        'ccs_geral_soma_qop_of': ccs_geral_soma_qop_of,
        'ccs_geral_soma_qop_sarg': ccs_geral_soma_qop_sarg,
        'ccs_geral_soma_qop_pr': ccs_geral_soma_qop_pr,
        'ccs_geral_soma_qop_civ': ccs_geral_soma_qop_civ,

        'ccs_geral_soma_qop': ccs_geral_soma_qop,

        # Datas

        'data_convertida': data_convertida,
        'data_convertida_dezembro': data_convertida_dezembro,

        # BTm - CMD / Sec CMD

        'btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos': btm_cmd_sec_cmd_efetivo_organico_oficiais_masculinos,
        'btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos': btm_cmd_sec_cmd_efetivo_organico_oficiais_femininos,
        'btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos': btm_cmd_sec_cmd_efetivo_organico_sargentos_masculinos,
        'btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos': btm_cmd_sec_cmd_efetivo_organico_sargentos_femininos,
        'btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos': btm_cmd_sec_cmd_efetivo_organico_pracas_masculinos,
        'btm_cmd_sec_cmd_efetivo_organico_pracas_femininos': btm_cmd_sec_cmd_efetivo_organico_pracas_femininos,
        'btm_cmd_sec_cmd_efetivo_organico_civis': btm_cmd_sec_cmd_efetivo_organico_civis,

        'btm_cmd_sec_cmd_efetivo_adido_oficiais': btm_cmd_sec_cmd_efetivo_adido_oficiais,
        'btm_cmd_sec_cmd_efetivo_adido_sargentos': btm_cmd_sec_cmd_efetivo_adido_sargentos,
        'btm_cmd_sec_cmd_efetivo_adido_pracas': btm_cmd_sec_cmd_efetivo_adido_pracas,
        'btm_cmd_sec_cmd_efetivo_adido_civis': btm_cmd_sec_cmd_efetivo_adido_civis,

        'btm_cmd_sec_cmd_sit_admin_colocado_oficiais': btm_cmd_sec_cmd_sit_admin_colocado_oficiais,
        'btm_cmd_sec_cmd_sit_admin_colocado_sargentos': btm_cmd_sec_cmd_sit_admin_colocado_sargentos,
        'btm_cmd_sec_cmd_sit_admin_colocado_pracas': btm_cmd_sec_cmd_sit_admin_colocado_pracas,

        'btm_cmd_sec_cmd_sit_admin_deslocado_oficiais': btm_cmd_sec_cmd_sit_admin_deslocado_oficiais,
        'btm_cmd_sec_cmd_sit_admin_deslocado_sargentos': btm_cmd_sec_cmd_sit_admin_deslocado_sargentos,
        'btm_cmd_sec_cmd_sit_admin_deslocado_pracas': btm_cmd_sec_cmd_sit_admin_deslocado_pracas,

        'btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais': btm_cmd_sec_cmd_indisponiveis_diligencias_oficiais,
        'btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos': btm_cmd_sec_cmd_indisponiveis_diligencias_sargentos,
        'btm_cmd_sec_cmd_indisponiveis_diligencias_pracas': btm_cmd_sec_cmd_indisponiveis_diligencias_pracas,
        'btm_cmd_sec_cmd_indisponiveis_diligencias_civis': btm_cmd_sec_cmd_indisponiveis_diligencias_civis,

        'btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais': btm_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais,
        'btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos': btm_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos,
        'btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas': btm_cmd_sec_cmd_indisponiveis_doentes_conv_pracas,
        'btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis': btm_cmd_sec_cmd_indisponiveis_doentes_conv_civis,

        'btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais': btm_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais,
        'btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos': btm_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos,
        'btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas': btm_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas,
        'btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis': btm_cmd_sec_cmd_indisponiveis_licenca_ferias_civis,

        'btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais': btm_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais,
        'btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos': btm_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos,
        'btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas': btm_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas,
        'btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis': btm_cmd_sec_cmd_indisponiveis_outras_situacoes_civis,

        'btm_cmd_sec_cmd_existencias_oficiais': btm_cmd_sec_cmd_existencias_oficiais,
        'btm_cmd_sec_cmd_existencias_sargentos': btm_cmd_sec_cmd_existencias_sargentos,
        'btm_cmd_sec_cmd_existencias_pracas': btm_cmd_sec_cmd_existencias_pracas,
        'btm_cmd_sec_cmd_existencias_civis': btm_cmd_sec_cmd_existencias_civis,

        # BTm - CCS

        'btm_ccs_efetivo_organico_oficiais_masculinos': btm_ccs_efetivo_organico_oficiais_masculinos,
        'btm_ccs_efetivo_organico_oficiais_femininos': btm_ccs_efetivo_organico_oficiais_femininos,
        'btm_ccs_efetivo_organico_sargentos_masculinos': btm_ccs_efetivo_organico_sargentos_masculinos,
        'btm_ccs_efetivo_organico_sargentos_femininos': btm_ccs_efetivo_organico_sargentos_femininos,
        'btm_ccs_efetivo_organico_pracas_masculinos': btm_ccs_efetivo_organico_pracas_masculinos,
        'btm_ccs_efetivo_organico_pracas_femininos': btm_ccs_efetivo_organico_pracas_femininos,
        'btm_ccs_efetivo_organico_civis': btm_ccs_efetivo_organico_civis,

        'btm_ccs_efetivo_adido_oficiais': btm_ccs_efetivo_adido_oficiais,
        'btm_ccs_efetivo_adido_sargentos': btm_ccs_efetivo_adido_sargentos,
        'btm_ccs_efetivo_adido_pracas': btm_ccs_efetivo_adido_pracas,
        'btm_ccs_efetivo_adido_civis': btm_ccs_efetivo_adido_civis,

        'btm_ccs_sit_admin_colocado_oficiais': btm_ccs_sit_admin_colocado_oficiais,
        'btm_ccs_sit_admin_colocado_sargentos': btm_ccs_sit_admin_colocado_sargentos,
        'btm_ccs_sit_admin_colocado_pracas': btm_ccs_sit_admin_colocado_pracas,

        'btm_ccs_sit_admin_deslocado_oficiais': btm_ccs_sit_admin_deslocado_oficiais,
        'btm_ccs_sit_admin_deslocado_sargentos': btm_ccs_sit_admin_deslocado_sargentos,
        'btm_ccs_sit_admin_deslocado_pracas': btm_ccs_sit_admin_deslocado_pracas,

        'btm_ccs_indisponiveis_diligencias_oficiais': btm_ccs_indisponiveis_diligencias_oficiais,
        'btm_ccs_indisponiveis_diligencias_sargentos': btm_ccs_indisponiveis_diligencias_sargentos,
        'btm_ccs_indisponiveis_diligencias_pracas': btm_ccs_indisponiveis_diligencias_pracas,
        'btm_ccs_indisponiveis_diligencias_civis': btm_ccs_indisponiveis_diligencias_civis,

        'btm_ccs_indisponiveis_doentes_conv_oficiais': btm_ccs_indisponiveis_doentes_conv_oficiais,
        'btm_ccs_indisponiveis_doentes_conv_sargentos': btm_ccs_indisponiveis_doentes_conv_sargentos,
        'btm_ccs_indisponiveis_doentes_conv_pracas': btm_ccs_indisponiveis_doentes_conv_pracas,
        'btm_ccs_indisponiveis_doentes_conv_civis': btm_ccs_indisponiveis_doentes_conv_civis,

        'btm_ccs_indisponiveis_licenca_ferias_oficiais': btm_ccs_indisponiveis_licenca_ferias_oficiais,
        'btm_ccs_indisponiveis_licenca_ferias_sargentos': btm_ccs_indisponiveis_licenca_ferias_sargentos,
        'btm_ccs_indisponiveis_licenca_ferias_pracas': btm_ccs_indisponiveis_licenca_ferias_pracas,
        'btm_ccs_indisponiveis_licenca_ferias_civis': btm_ccs_indisponiveis_licenca_ferias_civis,

        'btm_ccs_indisponiveis_outras_situacoes_oficiais': btm_ccs_indisponiveis_outras_situacoes_oficiais,
        'btm_ccs_indisponiveis_outras_situacoes_sargentos': btm_ccs_indisponiveis_outras_situacoes_sargentos,
        'btm_ccs_indisponiveis_outras_situacoes_pracas': btm_ccs_indisponiveis_outras_situacoes_pracas,
        'btm_ccs_indisponiveis_outras_situacoes_civis': btm_ccs_indisponiveis_outras_situacoes_civis,

        'btm_ccs_existencias_oficiais': btm_ccs_existencias_oficiais,
        'btm_ccs_existencias_sargentos': btm_ccs_existencias_sargentos,
        'btm_ccs_existencias_pracas': btm_ccs_existencias_pracas,
        'btm_ccs_existencias_civis': btm_ccs_existencias_civis,

        # BTm - CTm

        'btm_ctm_efetivo_organico_oficiais_masculinos': btm_ctm_efetivo_organico_oficiais_masculinos,
        'btm_ctm_efetivo_organico_oficiais_femininos': btm_ctm_efetivo_organico_oficiais_femininos,
        'btm_ctm_efetivo_organico_sargentos_masculinos': btm_ctm_efetivo_organico_sargentos_masculinos,
        'btm_ctm_efetivo_organico_sargentos_femininos': btm_ctm_efetivo_organico_sargentos_femininos,
        'btm_ctm_efetivo_organico_pracas_masculinos': btm_ctm_efetivo_organico_pracas_masculinos,
        'btm_ctm_efetivo_organico_pracas_femininos': btm_ctm_efetivo_organico_pracas_femininos,
        'btm_ctm_efetivo_organico_civis': btm_ctm_efetivo_organico_civis,

        'btm_ctm_efetivo_adido_oficiais': btm_ctm_efetivo_adido_oficiais,
        'btm_ctm_efetivo_adido_sargentos': btm_ctm_efetivo_adido_sargentos,
        'btm_ctm_efetivo_adido_pracas': btm_ctm_efetivo_adido_pracas,
        'btm_ctm_efetivo_adido_civis': btm_ctm_efetivo_adido_civis,

        'btm_ctm_sit_admin_colocado_oficiais': btm_ctm_sit_admin_colocado_oficiais,
        'btm_ctm_sit_admin_colocado_sargentos': btm_ctm_sit_admin_colocado_sargentos,
        'btm_ctm_sit_admin_colocado_pracas': btm_ctm_sit_admin_colocado_pracas,

        'btm_ctm_sit_admin_deslocado_oficiais': btm_ctm_sit_admin_deslocado_oficiais,
        'btm_ctm_sit_admin_deslocado_sargentos': btm_ctm_sit_admin_deslocado_sargentos,
        'btm_ctm_sit_admin_deslocado_pracas': btm_ctm_sit_admin_deslocado_pracas,

        'btm_ctm_indisponiveis_diligencias_oficiais': btm_ctm_indisponiveis_diligencias_oficiais,
        'btm_ctm_indisponiveis_diligencias_sargentos': btm_ctm_indisponiveis_diligencias_sargentos,
        'btm_ctm_indisponiveis_diligencias_pracas': btm_ctm_indisponiveis_diligencias_pracas,
        'btm_ctm_indisponiveis_diligencias_civis': btm_ctm_indisponiveis_diligencias_civis,

        'btm_ctm_indisponiveis_doentes_conv_oficiais': btm_ctm_indisponiveis_doentes_conv_oficiais,
        'btm_ctm_indisponiveis_doentes_conv_sargentos': btm_ctm_indisponiveis_doentes_conv_sargentos,
        'btm_ctm_indisponiveis_doentes_conv_pracas': btm_ctm_indisponiveis_doentes_conv_pracas,
        'btm_ctm_indisponiveis_doentes_conv_civis': btm_ctm_indisponiveis_doentes_conv_civis,

        'btm_ctm_indisponiveis_licenca_ferias_oficiais': btm_ctm_indisponiveis_licenca_ferias_oficiais,
        'btm_ctm_indisponiveis_licenca_ferias_sargentos': btm_ctm_indisponiveis_licenca_ferias_sargentos,
        'btm_ctm_indisponiveis_licenca_ferias_pracas': btm_ctm_indisponiveis_licenca_ferias_pracas,
        'btm_ctm_indisponiveis_licenca_ferias_civis': btm_ctm_indisponiveis_licenca_ferias_civis,

        'btm_ctm_indisponiveis_outras_situacoes_oficiais': btm_ctm_indisponiveis_outras_situacoes_oficiais,
        'btm_ctm_indisponiveis_outras_situacoes_sargentos': btm_ctm_indisponiveis_outras_situacoes_sargentos,
        'btm_ctm_indisponiveis_outras_situacoes_pracas': btm_ctm_indisponiveis_outras_situacoes_pracas,
        'btm_ctm_indisponiveis_outras_situacoes_civis': btm_ctm_indisponiveis_outras_situacoes_civis,

        'btm_ctm_existencias_oficiais': btm_ctm_existencias_oficiais,
        'btm_ctm_existencias_sargentos': btm_ctm_existencias_sargentos,
        'btm_ctm_existencias_pracas': btm_ctm_existencias_pracas,
        'btm_ctm_existencias_civis': btm_ctm_existencias_civis,

        # BTm - CTmAp

        'btm_ctmap_efetivo_organico_oficiais_masculinos': btm_ctmap_efetivo_organico_oficiais_masculinos,
        'btm_ctmap_efetivo_organico_oficiais_femininos': btm_ctmap_efetivo_organico_oficiais_femininos,
        'btm_ctmap_efetivo_organico_sargentos_masculinos': btm_ctmap_efetivo_organico_sargentos_masculinos,
        'btm_ctmap_efetivo_organico_sargentos_femininos': btm_ctmap_efetivo_organico_sargentos_femininos,
        'btm_ctmap_efetivo_organico_pracas_masculinos': btm_ctmap_efetivo_organico_pracas_masculinos,
        'btm_ctmap_efetivo_organico_pracas_femininos': btm_ctmap_efetivo_organico_pracas_femininos,
        'btm_ctmap_efetivo_organico_civis': btm_ctmap_efetivo_organico_civis,

        'btm_ctmap_efetivo_adido_oficiais': btm_ctmap_efetivo_adido_oficiais,
        'btm_ctmap_efetivo_adido_sargentos': btm_ctmap_efetivo_adido_sargentos,
        'btm_ctmap_efetivo_adido_pracas': btm_ctmap_efetivo_adido_pracas,
        'btm_ctmap_efetivo_adido_civis': btm_ctmap_efetivo_adido_civis,

        'btm_ctmap_sit_admin_colocado_oficiais': btm_ctmap_sit_admin_colocado_oficiais,
        'btm_ctmap_sit_admin_colocado_sargentos': btm_ctmap_sit_admin_colocado_sargentos,
        'btm_ctmap_sit_admin_colocado_pracas': btm_ctmap_sit_admin_colocado_pracas,

        'btm_ctmap_sit_admin_deslocado_oficiais': btm_ctmap_sit_admin_deslocado_oficiais,
        'btm_ctmap_sit_admin_deslocado_sargentos': btm_ctmap_sit_admin_deslocado_sargentos,
        'btm_ctmap_sit_admin_deslocado_pracas': btm_ctmap_sit_admin_deslocado_pracas,

        'btm_ctmap_indisponiveis_diligencias_oficiais': btm_ctmap_indisponiveis_diligencias_oficiais,
        'btm_ctmap_indisponiveis_diligencias_sargentos': btm_ctmap_indisponiveis_diligencias_sargentos,
        'btm_ctmap_indisponiveis_diligencias_pracas': btm_ctmap_indisponiveis_diligencias_pracas,
        'btm_ctmap_indisponiveis_diligencias_civis': btm_ctmap_indisponiveis_diligencias_civis,

        'btm_ctmap_indisponiveis_doentes_conv_oficiais': btm_ctmap_indisponiveis_doentes_conv_oficiais,
        'btm_ctmap_indisponiveis_doentes_conv_sargentos': btm_ctmap_indisponiveis_doentes_conv_sargentos,
        'btm_ctmap_indisponiveis_doentes_conv_pracas': btm_ctmap_indisponiveis_doentes_conv_pracas,
        'btm_ctmap_indisponiveis_doentes_conv_civis': btm_ctmap_indisponiveis_doentes_conv_civis,

        'btm_ctmap_indisponiveis_licenca_ferias_oficiais': btm_ctmap_indisponiveis_licenca_ferias_oficiais,
        'btm_ctmap_indisponiveis_licenca_ferias_sargentos': btm_ctmap_indisponiveis_licenca_ferias_sargentos,
        'btm_ctmap_indisponiveis_licenca_ferias_pracas': btm_ctmap_indisponiveis_licenca_ferias_pracas,
        'btm_ctmap_indisponiveis_licenca_ferias_civis': btm_ctmap_indisponiveis_licenca_ferias_civis,

        'btm_ctmap_indisponiveis_outras_situacoes_oficiais': btm_ctmap_indisponiveis_outras_situacoes_oficiais,
        'btm_ctmap_indisponiveis_outras_situacoes_sargentos': btm_ctmap_indisponiveis_outras_situacoes_sargentos,
        'btm_ctmap_indisponiveis_outras_situacoes_pracas': btm_ctmap_indisponiveis_outras_situacoes_pracas,
        'btm_ctmap_indisponiveis_outras_situacoes_civis': btm_ctmap_indisponiveis_outras_situacoes_civis,

        'btm_ctmap_existencias_oficiais': btm_ctmap_existencias_oficiais,
        'btm_ctmap_existencias_sargentos': btm_ctmap_existencias_sargentos,
        'btm_ctmap_existencias_pracas': btm_ctmap_existencias_pracas,
        'btm_ctmap_existencias_civis': btm_ctmap_existencias_civis,


        # TOTAL - BTm

        'btm_geral_soma_efetivo_organico_oficiais_masculinos': btm_geral_soma_efetivo_organico_oficiais_masculinos,
        'btm_geral_soma_efetivo_organico_oficiais_femininos': btm_geral_soma_efetivo_organico_oficiais_femininos,
        'btm_geral_soma_efetivo_organico_sargentos_masculinos': btm_geral_soma_efetivo_organico_sargentos_masculinos,
        'btm_geral_soma_efetivo_organico_sargentos_femininos': btm_geral_soma_efetivo_organico_sargentos_femininos,
        'btm_geral_soma_efetivo_organico_pracas_masculinos': btm_geral_soma_efetivo_organico_pracas_masculinos,
        'btm_geral_soma_efetivo_organico_pracas_femininos': btm_geral_soma_efetivo_organico_pracas_femininos,
        'btm_geral_soma_efetivo_organico_civis': btm_geral_soma_efetivo_organico_civis,

        'btm_geral_soma_efetivo_adido_oficiais': btm_geral_soma_efetivo_adido_oficiais,
        'btm_geral_soma_efetivo_adido_sargentos': btm_geral_soma_efetivo_adido_sargentos,
        'btm_geral_soma_efetivo_adido_pracas': btm_geral_soma_efetivo_adido_pracas,
        'btm_geral_soma_efetivo_adido_civis': btm_geral_soma_efetivo_adido_civis,

        'btm_geral_soma_sit_admin_colocado_oficiais': btm_geral_soma_sit_admin_colocado_oficiais,
        'btm_geral_soma_sit_admin_colocado_sargentos': btm_geral_soma_sit_admin_colocado_sargentos,
        'btm_geral_soma_sit_admin_colocado_pracas': btm_geral_soma_sit_admin_colocado_pracas,

        'btm_geral_soma_sit_admin_deslocado_oficiais': btm_geral_soma_sit_admin_deslocado_oficiais,
        'btm_geral_soma_sit_admin_deslocado_sargentos': btm_geral_soma_sit_admin_deslocado_sargentos,
        'btm_geral_soma_sit_admin_deslocado_pracas': btm_geral_soma_sit_admin_deslocado_pracas,

        'btm_geral_soma_indisponiveis_diligencias_oficiais': btm_geral_soma_indisponiveis_diligencias_oficiais,
        'btm_geral_soma_indisponiveis_diligencias_sargentos': btm_geral_soma_indisponiveis_diligencias_sargentos,
        'btm_geral_soma_indisponiveis_diligencias_pracas': btm_geral_soma_indisponiveis_diligencias_pracas,
        'btm_geral_soma_indisponiveis_diligencias_civis': btm_geral_soma_indisponiveis_diligencias_civis,

        'btm_geral_soma_indisponiveis_doentes_conv_oficiais': btm_geral_soma_indisponiveis_doentes_conv_oficiais,
        'btm_geral_soma_indisponiveis_doentes_conv_sargentos': btm_geral_soma_indisponiveis_doentes_conv_sargentos,
        'btm_geral_soma_indisponiveis_doentes_conv_pracas': btm_geral_soma_indisponiveis_doentes_conv_pracas,
        'btm_geral_soma_indisponiveis_doentes_conv_civis': btm_geral_soma_indisponiveis_doentes_conv_civis,

        'btm_geral_soma_indisponiveis_licenca_ferias_oficiais': btm_geral_soma_indisponiveis_licenca_ferias_oficiais,
        'btm_geral_soma_indisponiveis_licenca_ferias_sargentos': btm_geral_soma_indisponiveis_licenca_ferias_sargentos,
        'btm_geral_soma_indisponiveis_licenca_ferias_pracas': btm_geral_soma_indisponiveis_licenca_ferias_pracas,
        'btm_geral_soma_indisponiveis_licenca_ferias_civis': btm_geral_soma_indisponiveis_licenca_ferias_civis,

        'btm_geral_soma_indisponiveis_outras_situacoes_oficiais': btm_geral_soma_indisponiveis_outras_situacoes_oficiais,
        'btm_geral_soma_indisponiveis_outras_situacoes_sargentos': btm_geral_soma_indisponiveis_outras_situacoes_sargentos,
        'btm_geral_soma_indisponiveis_outras_situacoes_pracas': btm_geral_soma_indisponiveis_outras_situacoes_pracas,
        'btm_geral_soma_indisponiveis_outras_situacoes_civis': btm_geral_soma_indisponiveis_outras_situacoes_civis,

        'btm_geral_soma_existencias_oficiais': btm_geral_soma_existencias_oficiais,
        'btm_geral_soma_existencias_sargentos': btm_geral_soma_existencias_sargentos,
        'btm_geral_soma_existencias_pracas': btm_geral_soma_existencias_pracas,
        'btm_geral_soma_existencias_civis': btm_geral_soma_existencias_civis,

        'btm_geral_soma_efetivo_organico': btm_geral_soma_efetivo_organico,
        'btm_geral_soma_efetivo_adido': btm_geral_soma_efetivo_adido,
        'btm_geral_soma_sit_admin_colocado': btm_geral_soma_sit_admin_colocado,
        'btm_geral_soma_sit_admin_deslocado': btm_geral_soma_sit_admin_deslocado,
        'btm_geral_soma_indisponiveis_diligencias': btm_geral_soma_indisponiveis_diligencias,
        'btm_geral_soma_indisponiveis_doentes_conv': btm_geral_soma_indisponiveis_doentes_conv,
        'btm_geral_soma_indisponiveis_licenca_ferias': btm_geral_soma_indisponiveis_licenca_ferias,
        'btm_geral_soma_indisponiveis_outras_situacoes': btm_geral_soma_indisponiveis_outras_situacoes,
        'btm_geral_soma_existencias': btm_geral_soma_existencias,

        # CompGE - CMD / Sec CMD

        'compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos': compge_cmd_sec_cmd_efetivo_organico_oficiais_masculinos,
        'compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos': compge_cmd_sec_cmd_efetivo_organico_oficiais_femininos,
        'compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos': compge_cmd_sec_cmd_efetivo_organico_sargentos_masculinos,
        'compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos': compge_cmd_sec_cmd_efetivo_organico_sargentos_femininos,
        'compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos': compge_cmd_sec_cmd_efetivo_organico_pracas_masculinos,
        'compge_cmd_sec_cmd_efetivo_organico_pracas_femininos': compge_cmd_sec_cmd_efetivo_organico_pracas_femininos,
        'compge_cmd_sec_cmd_efetivo_organico_civis': compge_cmd_sec_cmd_efetivo_organico_civis,

        'compge_cmd_sec_cmd_efetivo_adido_oficiais': compge_cmd_sec_cmd_efetivo_adido_oficiais,
        'compge_cmd_sec_cmd_efetivo_adido_sargentos': compge_cmd_sec_cmd_efetivo_adido_sargentos,
        'compge_cmd_sec_cmd_efetivo_adido_pracas': compge_cmd_sec_cmd_efetivo_adido_pracas,
        'compge_cmd_sec_cmd_efetivo_adido_civis': compge_cmd_sec_cmd_efetivo_adido_civis,

        'compge_cmd_sec_cmd_sit_admin_colocado_oficiais': compge_cmd_sec_cmd_sit_admin_colocado_oficiais,
        'compge_cmd_sec_cmd_sit_admin_colocado_sargentos': compge_cmd_sec_cmd_sit_admin_colocado_sargentos,
        'compge_cmd_sec_cmd_sit_admin_colocado_pracas': compge_cmd_sec_cmd_sit_admin_colocado_pracas,

        'compge_cmd_sec_cmd_sit_admin_deslocado_oficiais': compge_cmd_sec_cmd_sit_admin_deslocado_oficiais,
        'compge_cmd_sec_cmd_sit_admin_deslocado_sargentos': compge_cmd_sec_cmd_sit_admin_deslocado_sargentos,
        'compge_cmd_sec_cmd_sit_admin_deslocado_pracas': compge_cmd_sec_cmd_sit_admin_deslocado_pracas,

        'compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais': compge_cmd_sec_cmd_indisponiveis_diligencias_oficiais,
        'compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos': compge_cmd_sec_cmd_indisponiveis_diligencias_sargentos,
        'compge_cmd_sec_cmd_indisponiveis_diligencias_pracas': compge_cmd_sec_cmd_indisponiveis_diligencias_pracas,
        'compge_cmd_sec_cmd_indisponiveis_diligencias_civis': compge_cmd_sec_cmd_indisponiveis_diligencias_civis,

        'compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais': compge_cmd_sec_cmd_indisponiveis_doentes_conv_oficiais,
        'compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos': compge_cmd_sec_cmd_indisponiveis_doentes_conv_sargentos,
        'compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas': compge_cmd_sec_cmd_indisponiveis_doentes_conv_pracas,
        'compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis': compge_cmd_sec_cmd_indisponiveis_doentes_conv_civis,

        'compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais': compge_cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais,
        'compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos': compge_cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos,
        'compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas': compge_cmd_sec_cmd_indisponiveis_licenca_ferias_pracas,
        'compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis': compge_cmd_sec_cmd_indisponiveis_licenca_ferias_civis,

        'compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais': compge_cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais,
        'compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos': compge_cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos,
        'compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas': compge_cmd_sec_cmd_indisponiveis_outras_situacoes_pracas,
        'compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis': compge_cmd_sec_cmd_indisponiveis_outras_situacoes_civis,

        'compge_cmd_sec_cmd_existencias_oficiais': compge_cmd_sec_cmd_existencias_oficiais,
        'compge_cmd_sec_cmd_existencias_sargentos': compge_cmd_sec_cmd_existencias_sargentos,
        'compge_cmd_sec_cmd_existencias_pracas': compge_cmd_sec_cmd_existencias_pracas,
        'compge_cmd_sec_cmd_existencias_civis': compge_cmd_sec_cmd_existencias_civis,

        # CompGE - PelAp

        'compge_pelap_efetivo_organico_oficiais_masculinos': compge_pelap_efetivo_organico_oficiais_masculinos,
        'compge_pelap_efetivo_organico_oficiais_femininos': compge_pelap_efetivo_organico_oficiais_femininos,
        'compge_pelap_efetivo_organico_sargentos_masculinos': compge_pelap_efetivo_organico_sargentos_masculinos,
        'compge_pelap_efetivo_organico_sargentos_femininos': compge_pelap_efetivo_organico_sargentos_femininos,
        'compge_pelap_efetivo_organico_pracas_masculinos': compge_pelap_efetivo_organico_pracas_masculinos,
        'compge_pelap_efetivo_organico_pracas_femininos': compge_pelap_efetivo_organico_pracas_femininos,
        'compge_pelap_efetivo_organico_civis': compge_pelap_efetivo_organico_civis,

        'compge_pelap_efetivo_adido_oficiais': compge_pelap_efetivo_adido_oficiais,
        'compge_pelap_efetivo_adido_sargentos': compge_pelap_efetivo_adido_sargentos,
        'compge_pelap_efetivo_adido_pracas': compge_pelap_efetivo_adido_pracas,
        'compge_pelap_efetivo_adido_civis': compge_pelap_efetivo_adido_civis,

        'compge_pelap_sit_admin_colocado_oficiais': compge_pelap_sit_admin_colocado_oficiais,
        'compge_pelap_sit_admin_colocado_sargentos': compge_pelap_sit_admin_colocado_sargentos,
        'compge_pelap_sit_admin_colocado_pracas': compge_pelap_sit_admin_colocado_pracas,

        'compge_pelap_sit_admin_deslocado_oficiais': compge_pelap_sit_admin_deslocado_oficiais,
        'compge_pelap_sit_admin_deslocado_sargentos': compge_pelap_sit_admin_deslocado_sargentos,
        'compge_pelap_sit_admin_deslocado_pracas': compge_pelap_sit_admin_deslocado_pracas,

        'compge_pelap_indisponiveis_diligencias_oficiais': compge_pelap_indisponiveis_diligencias_oficiais,
        'compge_pelap_indisponiveis_diligencias_sargentos': compge_pelap_indisponiveis_diligencias_sargentos,
        'compge_pelap_indisponiveis_diligencias_pracas': compge_pelap_indisponiveis_diligencias_pracas,
        'compge_pelap_indisponiveis_diligencias_civis': compge_pelap_indisponiveis_diligencias_civis,

        'compge_pelap_indisponiveis_doentes_conv_oficiais': compge_pelap_indisponiveis_doentes_conv_oficiais,
        'compge_pelap_indisponiveis_doentes_conv_sargentos': compge_pelap_indisponiveis_doentes_conv_sargentos,
        'compge_pelap_indisponiveis_doentes_conv_pracas': compge_pelap_indisponiveis_doentes_conv_pracas,
        'compge_pelap_indisponiveis_doentes_conv_civis': compge_pelap_indisponiveis_doentes_conv_civis,

        'compge_pelap_indisponiveis_licenca_ferias_oficiais': compge_pelap_indisponiveis_licenca_ferias_oficiais,
        'compge_pelap_indisponiveis_licenca_ferias_sargentos': compge_pelap_indisponiveis_licenca_ferias_sargentos,
        'compge_pelap_indisponiveis_licenca_ferias_pracas': compge_pelap_indisponiveis_licenca_ferias_pracas,
        'compge_pelap_indisponiveis_licenca_ferias_civis': compge_pelap_indisponiveis_licenca_ferias_civis,

        'compge_pelap_indisponiveis_outras_situacoes_oficiais': compge_pelap_indisponiveis_outras_situacoes_oficiais,
        'compge_pelap_indisponiveis_outras_situacoes_sargentos': compge_pelap_indisponiveis_outras_situacoes_sargentos,
        'compge_pelap_indisponiveis_outras_situacoes_pracas': compge_pelap_indisponiveis_outras_situacoes_pracas,
        'compge_pelap_indisponiveis_outras_situacoes_civis': compge_pelap_indisponiveis_outras_situacoes_civis,

        'compge_pelap_existencias_oficiais': compge_pelap_existencias_oficiais,
        'compge_pelap_existencias_sargentos': compge_pelap_existencias_sargentos,
        'compge_pelap_existencias_pracas': compge_pelap_existencias_pracas,
        'compge_pelap_existencias_civis': compge_pelap_existencias_civis,

        # CompGE - PelGE Méd

        'compge_pelge_med_efetivo_organico_oficiais_masculinos': compge_pelge_med_efetivo_organico_oficiais_masculinos,
        'compge_pelge_med_efetivo_organico_oficiais_femininos': compge_pelge_med_efetivo_organico_oficiais_femininos,
        'compge_pelge_med_efetivo_organico_sargentos_masculinos': compge_pelge_med_efetivo_organico_sargentos_masculinos,
        'compge_pelge_med_efetivo_organico_sargentos_femininos': compge_pelge_med_efetivo_organico_sargentos_femininos,
        'compge_pelge_med_efetivo_organico_pracas_masculinos': compge_pelge_med_efetivo_organico_pracas_masculinos,
        'compge_pelge_med_efetivo_organico_pracas_femininos': compge_pelge_med_efetivo_organico_pracas_femininos,
        'compge_pelge_med_efetivo_organico_civis': compge_pelge_med_efetivo_organico_civis,

        'compge_pelge_med_efetivo_adido_oficiais': compge_pelge_med_efetivo_adido_oficiais,
        'compge_pelge_med_efetivo_adido_sargentos': compge_pelge_med_efetivo_adido_sargentos,
        'compge_pelge_med_efetivo_adido_pracas': compge_pelge_med_efetivo_adido_pracas,
        'compge_pelge_med_efetivo_adido_civis': compge_pelge_med_efetivo_adido_civis,

        'compge_pelge_med_sit_admin_colocado_oficiais': compge_pelge_med_sit_admin_colocado_oficiais,
        'compge_pelge_med_sit_admin_colocado_sargentos': compge_pelge_med_sit_admin_colocado_sargentos,
        'compge_pelge_med_sit_admin_colocado_pracas': compge_pelge_med_sit_admin_colocado_pracas,

        'compge_pelge_med_sit_admin_deslocado_oficiais': compge_pelge_med_sit_admin_deslocado_oficiais,
        'compge_pelge_med_sit_admin_deslocado_sargentos': compge_pelge_med_sit_admin_deslocado_sargentos,
        'compge_pelge_med_sit_admin_deslocado_pracas': compge_pelge_med_sit_admin_deslocado_pracas,

        'compge_pelge_med_indisponiveis_diligencias_oficiais': compge_pelge_med_indisponiveis_diligencias_oficiais,
        'compge_pelge_med_indisponiveis_diligencias_sargentos': compge_pelge_med_indisponiveis_diligencias_sargentos,
        'compge_pelge_med_indisponiveis_diligencias_pracas': compge_pelge_med_indisponiveis_diligencias_pracas,
        'compge_pelge_med_indisponiveis_diligencias_civis': compge_pelge_med_indisponiveis_diligencias_civis,

        'compge_pelge_med_indisponiveis_doentes_conv_oficiais': compge_pelge_med_indisponiveis_doentes_conv_oficiais,
        'compge_pelge_med_indisponiveis_doentes_conv_sargentos': compge_pelge_med_indisponiveis_doentes_conv_sargentos,
        'compge_pelge_med_indisponiveis_doentes_conv_pracas': compge_pelge_med_indisponiveis_doentes_conv_pracas,
        'compge_pelge_med_indisponiveis_doentes_conv_civis': compge_pelge_med_indisponiveis_doentes_conv_civis,

        'compge_pelge_med_indisponiveis_licenca_ferias_oficiais': compge_pelge_med_indisponiveis_licenca_ferias_oficiais,
        'compge_pelge_med_indisponiveis_licenca_ferias_sargentos': compge_pelge_med_indisponiveis_licenca_ferias_sargentos,
        'compge_pelge_med_indisponiveis_licenca_ferias_pracas': compge_pelge_med_indisponiveis_licenca_ferias_pracas,
        'compge_pelge_med_indisponiveis_licenca_ferias_civis': compge_pelge_med_indisponiveis_licenca_ferias_civis,

        'compge_pelge_med_indisponiveis_outras_situacoes_oficiais': compge_pelge_med_indisponiveis_outras_situacoes_oficiais,
        'compge_pelge_med_indisponiveis_outras_situacoes_sargentos': compge_pelge_med_indisponiveis_outras_situacoes_sargentos,
        'compge_pelge_med_indisponiveis_outras_situacoes_pracas': compge_pelge_med_indisponiveis_outras_situacoes_pracas,
        'compge_pelge_med_indisponiveis_outras_situacoes_civis': compge_pelge_med_indisponiveis_outras_situacoes_civis,

        'compge_pelge_med_existencias_oficiais': compge_pelge_med_existencias_oficiais,
        'compge_pelge_med_existencias_sargentos': compge_pelge_med_existencias_sargentos,
        'compge_pelge_med_existencias_pracas': compge_pelge_med_existencias_pracas,
        'compge_pelge_med_existencias_civis': compge_pelge_med_existencias_civis,

        # CompGE - PelGE Lig

        'compge_pelge_lig_efetivo_organico_oficiais_masculinos': compge_pelge_lig_efetivo_organico_oficiais_masculinos,
        'compge_pelge_lig_efetivo_organico_oficiais_femininos': compge_pelge_lig_efetivo_organico_oficiais_femininos,
        'compge_pelge_lig_efetivo_organico_sargentos_masculinos': compge_pelge_lig_efetivo_organico_sargentos_masculinos,
        'compge_pelge_lig_efetivo_organico_sargentos_femininos': compge_pelge_lig_efetivo_organico_sargentos_femininos,
        'compge_pelge_lig_efetivo_organico_pracas_masculinos': compge_pelge_lig_efetivo_organico_pracas_masculinos,
        'compge_pelge_lig_efetivo_organico_pracas_femininos': compge_pelge_lig_efetivo_organico_pracas_femininos,
        'compge_pelge_lig_efetivo_organico_civis': compge_pelge_lig_efetivo_organico_civis,

        'compge_pelge_lig_efetivo_adido_oficiais': compge_pelge_lig_efetivo_adido_oficiais,
        'compge_pelge_lig_efetivo_adido_sargentos': compge_pelge_lig_efetivo_adido_sargentos,
        'compge_pelge_lig_efetivo_adido_pracas': compge_pelge_lig_efetivo_adido_pracas,
        'compge_pelge_lig_efetivo_adido_civis': compge_pelge_lig_efetivo_adido_civis,

        'compge_pelge_lig_sit_admin_colocado_oficiais': compge_pelge_lig_sit_admin_colocado_oficiais,
        'compge_pelge_lig_sit_admin_colocado_sargentos': compge_pelge_lig_sit_admin_colocado_sargentos,
        'compge_pelge_lig_sit_admin_colocado_pracas': compge_pelge_lig_sit_admin_colocado_pracas,

        'compge_pelge_lig_sit_admin_deslocado_oficiais': compge_pelge_lig_sit_admin_deslocado_oficiais,
        'compge_pelge_lig_sit_admin_deslocado_sargentos': compge_pelge_lig_sit_admin_deslocado_sargentos,
        'compge_pelge_lig_sit_admin_deslocado_pracas': compge_pelge_lig_sit_admin_deslocado_pracas,

        'compge_pelge_lig_indisponiveis_diligencias_oficiais': compge_pelge_lig_indisponiveis_diligencias_oficiais,
        'compge_pelge_lig_indisponiveis_diligencias_sargentos': compge_pelge_lig_indisponiveis_diligencias_sargentos,
        'compge_pelge_lig_indisponiveis_diligencias_pracas': compge_pelge_lig_indisponiveis_diligencias_pracas,
        'compge_pelge_lig_indisponiveis_diligencias_civis': compge_pelge_lig_indisponiveis_diligencias_civis,

        'compge_pelge_lig_indisponiveis_doentes_conv_oficiais': compge_pelge_lig_indisponiveis_doentes_conv_oficiais,
        'compge_pelge_lig_indisponiveis_doentes_conv_sargentos': compge_pelge_lig_indisponiveis_doentes_conv_sargentos,
        'compge_pelge_lig_indisponiveis_doentes_conv_pracas': compge_pelge_lig_indisponiveis_doentes_conv_pracas,
        'compge_pelge_lig_indisponiveis_doentes_conv_civis': compge_pelge_lig_indisponiveis_doentes_conv_civis,

        'compge_pelge_lig_indisponiveis_licenca_ferias_oficiais': compge_pelge_lig_indisponiveis_licenca_ferias_oficiais,
        'compge_pelge_lig_indisponiveis_licenca_ferias_sargentos': compge_pelge_lig_indisponiveis_licenca_ferias_sargentos,
        'compge_pelge_lig_indisponiveis_licenca_ferias_pracas': compge_pelge_lig_indisponiveis_licenca_ferias_pracas,
        'compge_pelge_lig_indisponiveis_licenca_ferias_civis': compge_pelge_lig_indisponiveis_licenca_ferias_civis,

        'compge_pelge_lig_indisponiveis_outras_situacoes_oficiais': compge_pelge_lig_indisponiveis_outras_situacoes_oficiais,
        'compge_pelge_lig_indisponiveis_outras_situacoes_sargentos': compge_pelge_lig_indisponiveis_outras_situacoes_sargentos,
        'compge_pelge_lig_indisponiveis_outras_situacoes_pracas': compge_pelge_lig_indisponiveis_outras_situacoes_pracas,
        'compge_pelge_lig_indisponiveis_outras_situacoes_civis': compge_pelge_lig_indisponiveis_outras_situacoes_civis,

        'compge_pelge_lig_existencias_oficiais': compge_pelge_lig_existencias_oficiais,
        'compge_pelge_lig_existencias_sargentos': compge_pelge_lig_existencias_sargentos,
        'compge_pelge_lig_existencias_pracas': compge_pelge_lig_existencias_pracas,
        'compge_pelge_lig_existencias_civis': compge_pelge_lig_existencias_civis,

        # TOTAL - CompGE

        'compge_geral_soma_efetivo_organico_oficiais_masculinos': compge_geral_soma_efetivo_organico_oficiais_masculinos,
        'compge_geral_soma_efetivo_organico_oficiais_femininos': compge_geral_soma_efetivo_organico_oficiais_femininos,
        'compge_geral_soma_efetivo_organico_sargentos_masculinos': compge_geral_soma_efetivo_organico_sargentos_masculinos,
        'compge_geral_soma_efetivo_organico_sargentos_femininos': compge_geral_soma_efetivo_organico_sargentos_femininos,
        'compge_geral_soma_efetivo_organico_pracas_masculinos': compge_geral_soma_efetivo_organico_pracas_masculinos,
        'compge_geral_soma_efetivo_organico_pracas_femininos': compge_geral_soma_efetivo_organico_pracas_femininos,
        'compge_geral_soma_efetivo_organico_civis': compge_geral_soma_efetivo_organico_civis,

        'compge_geral_soma_efetivo_adido_oficiais': compge_geral_soma_efetivo_adido_oficiais,
        'compge_geral_soma_efetivo_adido_sargentos': compge_geral_soma_efetivo_adido_sargentos,
        'compge_geral_soma_efetivo_adido_pracas': compge_geral_soma_efetivo_adido_pracas,
        'compge_geral_soma_efetivo_adido_civis': compge_geral_soma_efetivo_adido_civis,

        'compge_geral_soma_sit_admin_colocado_oficiais': compge_geral_soma_sit_admin_colocado_oficiais,
        'compge_geral_soma_sit_admin_colocado_sargentos': compge_geral_soma_sit_admin_colocado_sargentos,
        'compge_geral_soma_sit_admin_colocado_pracas': compge_geral_soma_sit_admin_colocado_pracas,

        'compge_geral_soma_sit_admin_deslocado_oficiais': compge_geral_soma_sit_admin_deslocado_oficiais,
        'compge_geral_soma_sit_admin_deslocado_sargentos': compge_geral_soma_sit_admin_deslocado_sargentos,
        'compge_geral_soma_sit_admin_deslocado_pracas': compge_geral_soma_sit_admin_deslocado_pracas,

        'compge_geral_soma_indisponiveis_diligencias_oficiais': compge_geral_soma_indisponiveis_diligencias_oficiais,
        'compge_geral_soma_indisponiveis_diligencias_sargentos': compge_geral_soma_indisponiveis_diligencias_sargentos,
        'compge_geral_soma_indisponiveis_diligencias_pracas': compge_geral_soma_indisponiveis_diligencias_pracas,
        'compge_geral_soma_indisponiveis_diligencias_civis': compge_geral_soma_indisponiveis_diligencias_civis,

        'compge_geral_soma_indisponiveis_doentes_conv_oficiais': compge_geral_soma_indisponiveis_doentes_conv_oficiais,
        'compge_geral_soma_indisponiveis_doentes_conv_sargentos': compge_geral_soma_indisponiveis_doentes_conv_sargentos,
        'compge_geral_soma_indisponiveis_doentes_conv_pracas': compge_geral_soma_indisponiveis_doentes_conv_pracas,
        'compge_geral_soma_indisponiveis_doentes_conv_civis': compge_geral_soma_indisponiveis_doentes_conv_civis,

        'compge_geral_soma_indisponiveis_licenca_ferias_oficiais': compge_geral_soma_indisponiveis_licenca_ferias_oficiais,
        'compge_geral_soma_indisponiveis_licenca_ferias_sargentos': compge_geral_soma_indisponiveis_licenca_ferias_sargentos,
        'compge_geral_soma_indisponiveis_licenca_ferias_pracas': compge_geral_soma_indisponiveis_licenca_ferias_pracas,
        'compge_geral_soma_indisponiveis_licenca_ferias_civis': compge_geral_soma_indisponiveis_licenca_ferias_civis,

        'compge_geral_soma_indisponiveis_outras_situacoes_oficiais': compge_geral_soma_indisponiveis_outras_situacoes_oficiais,
        'compge_geral_soma_indisponiveis_outras_situacoes_sargentos': compge_geral_soma_indisponiveis_outras_situacoes_sargentos,
        'compge_geral_soma_indisponiveis_outras_situacoes_pracas': compge_geral_soma_indisponiveis_outras_situacoes_pracas,
        'compge_geral_soma_indisponiveis_outras_situacoes_civis': compge_geral_soma_indisponiveis_outras_situacoes_civis,

        'compge_geral_soma_existencias_oficiais': compge_geral_soma_existencias_oficiais,
        'compge_geral_soma_existencias_sargentos': compge_geral_soma_existencias_sargentos,
        'compge_geral_soma_existencias_pracas': compge_geral_soma_existencias_pracas,
        'compge_geral_soma_existencias_civis': compge_geral_soma_existencias_civis,

        'compge_geral_soma_efetivo_organico': compge_geral_soma_efetivo_organico,
        'compge_geral_soma_efetivo_adido': compge_geral_soma_efetivo_adido,
        'compge_geral_soma_sit_admin_colocado': compge_geral_soma_sit_admin_colocado,
        'compge_geral_soma_sit_admin_deslocado': compge_geral_soma_sit_admin_deslocado,
        'compge_geral_soma_indisponiveis_diligencias': compge_geral_soma_indisponiveis_diligencias,
        'compge_geral_soma_indisponiveis_doentes_conv': compge_geral_soma_indisponiveis_doentes_conv,
        'compge_geral_soma_indisponiveis_licenca_ferias': compge_geral_soma_indisponiveis_licenca_ferias,
        'compge_geral_soma_indisponiveis_outras_situacoes': compge_geral_soma_indisponiveis_outras_situacoes,
        'compge_geral_soma_existencias': compge_geral_soma_existencias,

        # CMD / Sec CMD

        'cmd_sec_cmd_efetivo_organico_oficiais_masculinos': cmd_sec_cmd_efetivo_organico_oficiais_masculinos,
        'cmd_sec_cmd_efetivo_organico_oficiais_femininos': cmd_sec_cmd_efetivo_organico_oficiais_femininos,
        'cmd_sec_cmd_efetivo_organico_sargentos_masculinos': cmd_sec_cmd_efetivo_organico_sargentos_masculinos,
        'cmd_sec_cmd_efetivo_organico_sargentos_femininos': cmd_sec_cmd_efetivo_organico_sargentos_femininos,
        'cmd_sec_cmd_efetivo_organico_pracas_masculinos': cmd_sec_cmd_efetivo_organico_pracas_masculinos,
        'cmd_sec_cmd_efetivo_organico_pracas_femininos': cmd_sec_cmd_efetivo_organico_pracas_femininos,
        'cmd_sec_cmd_efetivo_organico_civis': cmd_sec_cmd_efetivo_organico_civis,

        'cmd_sec_cmd_efetivo_adido_oficiais': cmd_sec_cmd_efetivo_adido_oficiais,
        'cmd_sec_cmd_efetivo_adido_sargentos': cmd_sec_cmd_efetivo_adido_sargentos,
        'cmd_sec_cmd_efetivo_adido_pracas': cmd_sec_cmd_efetivo_adido_pracas,
        'cmd_sec_cmd_efetivo_adido_civis': cmd_sec_cmd_efetivo_adido_civis,

        'cmd_sec_cmd_sit_admin_colocado_oficiais': cmd_sec_cmd_sit_admin_colocado_oficiais,
        'cmd_sec_cmd_sit_admin_colocado_sargentos': cmd_sec_cmd_sit_admin_colocado_sargentos,
        'cmd_sec_cmd_sit_admin_colocado_pracas': cmd_sec_cmd_sit_admin_colocado_pracas,

        'cmd_sec_cmd_sit_admin_deslocado_oficiais': cmd_sec_cmd_sit_admin_deslocado_oficiais,
        'cmd_sec_cmd_sit_admin_deslocado_sargentos': cmd_sec_cmd_sit_admin_deslocado_sargentos,
        'cmd_sec_cmd_sit_admin_deslocado_pracas': cmd_sec_cmd_sit_admin_deslocado_pracas,

        'cmd_sec_cmd_indisponiveis_diligencias_oficiais': cmd_sec_cmd_indisponiveis_diligencias_oficiais,
        'cmd_sec_cmd_indisponiveis_diligencias_sargentos': cmd_sec_cmd_indisponiveis_diligencias_sargentos,
        'cmd_sec_cmd_indisponiveis_diligencias_pracas': cmd_sec_cmd_indisponiveis_diligencias_pracas,
        'cmd_sec_cmd_indisponiveis_diligencias_civis': cmd_sec_cmd_indisponiveis_diligencias_civis,

        'cmd_sec_cmd_indisponiveis_doentes_conv_oficiais': cmd_sec_cmd_indisponiveis_doentes_conv_oficiais,
        'cmd_sec_cmd_indisponiveis_doentes_conv_sargentos': cmd_sec_cmd_indisponiveis_doentes_conv_sargentos,
        'cmd_sec_cmd_indisponiveis_doentes_conv_pracas': cmd_sec_cmd_indisponiveis_doentes_conv_pracas,
        'cmd_sec_cmd_indisponiveis_doentes_conv_civis': cmd_sec_cmd_indisponiveis_doentes_conv_civis,

        'cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais': cmd_sec_cmd_indisponiveis_licenca_ferias_oficiais,
        'cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos': cmd_sec_cmd_indisponiveis_licenca_ferias_sargentos,
        'cmd_sec_cmd_indisponiveis_licenca_ferias_pracas': cmd_sec_cmd_indisponiveis_licenca_ferias_pracas,
        'cmd_sec_cmd_indisponiveis_licenca_ferias_civis': cmd_sec_cmd_indisponiveis_licenca_ferias_civis,

        'cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais': cmd_sec_cmd_indisponiveis_outras_situacoes_oficiais,
        'cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos': cmd_sec_cmd_indisponiveis_outras_situacoes_sargentos,
        'cmd_sec_cmd_indisponiveis_outras_situacoes_pracas': cmd_sec_cmd_indisponiveis_outras_situacoes_pracas,
        'cmd_sec_cmd_indisponiveis_outras_situacoes_civis': cmd_sec_cmd_indisponiveis_outras_situacoes_civis,

        'cmd_sec_cmd_existencias_oficiais': cmd_sec_cmd_existencias_oficiais,
        'cmd_sec_cmd_existencias_sargentos': cmd_sec_cmd_existencias_sargentos,
        'cmd_sec_cmd_existencias_pracas': cmd_sec_cmd_existencias_pracas,
        'cmd_sec_cmd_existencias_civis': cmd_sec_cmd_existencias_civis,

        # CenGE

        'cenge_efetivo_organico_oficiais_masculinos': cenge_efetivo_organico_oficiais_masculinos,
        'cenge_efetivo_organico_oficiais_femininos': cenge_efetivo_organico_oficiais_femininos,
        'cenge_efetivo_organico_sargentos_masculinos': cenge_efetivo_organico_sargentos_masculinos,
        'cenge_efetivo_organico_sargentos_femininos': cenge_efetivo_organico_sargentos_femininos,
        'cenge_efetivo_organico_pracas_masculinos': cenge_efetivo_organico_pracas_masculinos,
        'cenge_efetivo_organico_pracas_femininos': cenge_efetivo_organico_pracas_femininos,
        'cenge_efetivo_organico_civis': cenge_efetivo_organico_civis,

        'cenge_efetivo_adido_oficiais': cenge_efetivo_adido_oficiais,
        'cenge_efetivo_adido_sargentos': cenge_efetivo_adido_sargentos,
        'cenge_efetivo_adido_pracas': cenge_efetivo_adido_pracas,
        'cenge_efetivo_adido_civis': cenge_efetivo_adido_civis,

        'cenge_sit_admin_colocado_oficiais': cenge_sit_admin_colocado_oficiais,
        'cenge_sit_admin_colocado_sargentos': cenge_sit_admin_colocado_sargentos,
        'cenge_sit_admin_colocado_pracas': cenge_sit_admin_colocado_pracas,

        'cenge_sit_admin_deslocado_oficiais': cenge_sit_admin_deslocado_oficiais,
        'cenge_sit_admin_deslocado_sargentos': cenge_sit_admin_deslocado_sargentos,
        'cenge_sit_admin_deslocado_pracas': cenge_sit_admin_deslocado_pracas,

        'cenge_indisponiveis_diligencias_oficiais': cenge_indisponiveis_diligencias_oficiais,
        'cenge_indisponiveis_diligencias_sargentos': cenge_indisponiveis_diligencias_sargentos,
        'cenge_indisponiveis_diligencias_pracas': cenge_indisponiveis_diligencias_pracas,
        'cenge_indisponiveis_diligencias_civis': cenge_indisponiveis_diligencias_civis,

        'cenge_indisponiveis_doentes_conv_oficiais': cenge_indisponiveis_doentes_conv_oficiais,
        'cenge_indisponiveis_doentes_conv_sargentos': cenge_indisponiveis_doentes_conv_sargentos,
        'cenge_indisponiveis_doentes_conv_pracas': cenge_indisponiveis_doentes_conv_pracas,
        'cenge_indisponiveis_doentes_conv_civis': cenge_indisponiveis_doentes_conv_civis,

        'cenge_indisponiveis_licenca_ferias_oficiais': cenge_indisponiveis_licenca_ferias_oficiais,
        'cenge_indisponiveis_licenca_ferias_sargentos': cenge_indisponiveis_licenca_ferias_sargentos,
        'cenge_indisponiveis_licenca_ferias_pracas': cenge_indisponiveis_licenca_ferias_pracas,
        'cenge_indisponiveis_licenca_ferias_civis': cenge_indisponiveis_licenca_ferias_civis,

        'cenge_indisponiveis_outras_situacoes_oficiais': cenge_indisponiveis_outras_situacoes_oficiais,
        'cenge_indisponiveis_outras_situacoes_sargentos': cenge_indisponiveis_outras_situacoes_sargentos,
        'cenge_indisponiveis_outras_situacoes_pracas': cenge_indisponiveis_outras_situacoes_pracas,
        'cenge_indisponiveis_outras_situacoes_civis': cenge_indisponiveis_outras_situacoes_civis,

        'cenge_existencias_oficiais': cenge_existencias_oficiais,
        'cenge_existencias_sargentos': cenge_existencias_sargentos,
        'cenge_existencias_pracas': cenge_existencias_pracas,
        'cenge_existencias_civis': cenge_existencias_civis,

        # CCS

        'ccs_efetivo_organico_oficiais_masculinos': ccs_efetivo_organico_oficiais_masculinos,
        'ccs_efetivo_organico_oficiais_femininos': ccs_efetivo_organico_oficiais_femininos,
        'ccs_efetivo_organico_sargentos_masculinos': ccs_efetivo_organico_sargentos_masculinos,
        'ccs_efetivo_organico_sargentos_femininos': ccs_efetivo_organico_sargentos_femininos,
        'ccs_efetivo_organico_pracas_masculinos': ccs_efetivo_organico_pracas_masculinos,
        'ccs_efetivo_organico_pracas_femininos': ccs_efetivo_organico_pracas_femininos,
        'ccs_efetivo_organico_civis': ccs_efetivo_organico_civis,

        'ccs_efetivo_adido_oficiais': ccs_efetivo_adido_oficiais,
        'ccs_efetivo_adido_sargentos': ccs_efetivo_adido_sargentos,
        'ccs_efetivo_adido_pracas': ccs_efetivo_adido_pracas,
        'ccs_efetivo_adido_civis': ccs_efetivo_adido_civis,

        'ccs_sit_admin_colocado_oficiais': ccs_sit_admin_colocado_oficiais,
        'ccs_sit_admin_colocado_sargentos': ccs_sit_admin_colocado_sargentos,
        'ccs_sit_admin_colocado_pracas': ccs_sit_admin_colocado_pracas,

        'ccs_sit_admin_deslocado_oficiais': ccs_sit_admin_deslocado_oficiais,
        'ccs_sit_admin_deslocado_sargentos': ccs_sit_admin_deslocado_sargentos,
        'ccs_sit_admin_deslocado_pracas': ccs_sit_admin_deslocado_pracas,

        'ccs_indisponiveis_diligencias_oficiais': ccs_indisponiveis_diligencias_oficiais,
        'ccs_indisponiveis_diligencias_sargentos': ccs_indisponiveis_diligencias_sargentos,
        'ccs_indisponiveis_diligencias_pracas': ccs_indisponiveis_diligencias_pracas,
        'ccs_indisponiveis_diligencias_civis': ccs_indisponiveis_diligencias_civis,

        'ccs_indisponiveis_doentes_conv_oficiais': ccs_indisponiveis_doentes_conv_oficiais,
        'ccs_indisponiveis_doentes_conv_sargentos': ccs_indisponiveis_doentes_conv_sargentos,
        'ccs_indisponiveis_doentes_conv_pracas': ccs_indisponiveis_doentes_conv_pracas,
        'ccs_indisponiveis_doentes_conv_civis': ccs_indisponiveis_doentes_conv_civis,

        'ccs_indisponiveis_licenca_ferias_oficiais': ccs_indisponiveis_licenca_ferias_oficiais,
        'ccs_indisponiveis_licenca_ferias_sargentos': ccs_indisponiveis_licenca_ferias_sargentos,
        'ccs_indisponiveis_licenca_ferias_pracas': ccs_indisponiveis_licenca_ferias_pracas,
        'ccs_indisponiveis_licenca_ferias_civis': ccs_indisponiveis_licenca_ferias_civis,

        'ccs_indisponiveis_outras_situacoes_oficiais': ccs_indisponiveis_outras_situacoes_oficiais,
        'ccs_indisponiveis_outras_situacoes_sargentos': ccs_indisponiveis_outras_situacoes_sargentos,
        'ccs_indisponiveis_outras_situacoes_pracas': ccs_indisponiveis_outras_situacoes_pracas,
        'ccs_indisponiveis_outras_situacoes_civis': ccs_indisponiveis_outras_situacoes_civis,

        'ccs_existencias_oficiais': ccs_existencias_oficiais,
        'ccs_existencias_sargentos': ccs_existencias_sargentos,
        'ccs_existencias_pracas': ccs_existencias_pracas,
        'ccs_existencias_civis': ccs_existencias_civis,

		# TOTAL - CCS

        'ccs_geral_soma_efetivo_organico_oficiais_masculinos': ccs_geral_soma_efetivo_organico_oficiais_masculinos,
        'ccs_geral_soma_efetivo_organico_oficiais_femininos': ccs_geral_soma_efetivo_organico_oficiais_femininos,
        'ccs_geral_soma_efetivo_organico_sargentos_masculinos': ccs_geral_soma_efetivo_organico_sargentos_masculinos,
        'ccs_geral_soma_efetivo_organico_sargentos_femininos': ccs_geral_soma_efetivo_organico_sargentos_femininos,
        'ccs_geral_soma_efetivo_organico_pracas_masculinos': ccs_geral_soma_efetivo_organico_pracas_masculinos,
        'ccs_geral_soma_efetivo_organico_pracas_femininos': ccs_geral_soma_efetivo_organico_pracas_femininos,
        'ccs_geral_soma_efetivo_organico_civis': ccs_geral_soma_efetivo_organico_civis,

        'ccs_geral_soma_efetivo_adido_oficiais': ccs_geral_soma_efetivo_adido_oficiais,
        'ccs_geral_soma_efetivo_adido_sargentos': ccs_geral_soma_efetivo_adido_sargentos,
        'ccs_geral_soma_efetivo_adido_pracas': ccs_geral_soma_efetivo_adido_pracas,
        'ccs_geral_soma_efetivo_adido_civis': ccs_geral_soma_efetivo_adido_civis,

        'ccs_geral_soma_sit_admin_colocado_oficiais': ccs_geral_soma_sit_admin_colocado_oficiais,
        'ccs_geral_soma_sit_admin_colocado_sargentos': ccs_geral_soma_sit_admin_colocado_sargentos,
        'ccs_geral_soma_sit_admin_colocado_pracas': ccs_geral_soma_sit_admin_colocado_pracas,

        'ccs_geral_soma_sit_admin_deslocado_oficiais': ccs_geral_soma_sit_admin_deslocado_oficiais,
        'ccs_geral_soma_sit_admin_deslocado_sargentos': ccs_geral_soma_sit_admin_deslocado_sargentos,
        'ccs_geral_soma_sit_admin_deslocado_pracas': ccs_geral_soma_sit_admin_deslocado_pracas,

        'ccs_geral_soma_indisponiveis_diligencias_oficiais': ccs_geral_soma_indisponiveis_diligencias_oficiais,
        'ccs_geral_soma_indisponiveis_diligencias_sargentos': ccs_geral_soma_indisponiveis_diligencias_sargentos,
        'ccs_geral_soma_indisponiveis_diligencias_pracas': ccs_geral_soma_indisponiveis_diligencias_pracas,
        'ccs_geral_soma_indisponiveis_diligencias_civis': ccs_geral_soma_indisponiveis_diligencias_civis,

        'ccs_geral_soma_indisponiveis_doentes_conv_oficiais': ccs_geral_soma_indisponiveis_doentes_conv_oficiais,
        'ccs_geral_soma_indisponiveis_doentes_conv_sargentos': ccs_geral_soma_indisponiveis_doentes_conv_sargentos,
        'ccs_geral_soma_indisponiveis_doentes_conv_pracas': ccs_geral_soma_indisponiveis_doentes_conv_pracas,
        'ccs_geral_soma_indisponiveis_doentes_conv_civis': ccs_geral_soma_indisponiveis_doentes_conv_civis,

        'ccs_geral_soma_indisponiveis_licenca_ferias_oficiais': ccs_geral_soma_indisponiveis_licenca_ferias_oficiais,
        'ccs_geral_soma_indisponiveis_licenca_ferias_sargentos': ccs_geral_soma_indisponiveis_licenca_ferias_sargentos,
        'ccs_geral_soma_indisponiveis_licenca_ferias_pracas': ccs_geral_soma_indisponiveis_licenca_ferias_pracas,
        'ccs_geral_soma_indisponiveis_licenca_ferias_civis': ccs_geral_soma_indisponiveis_licenca_ferias_civis,

        'ccs_geral_soma_indisponiveis_outras_situacoes_oficiais': ccs_geral_soma_indisponiveis_outras_situacoes_oficiais,
        'ccs_geral_soma_indisponiveis_outras_situacoes_sargentos': ccs_geral_soma_indisponiveis_outras_situacoes_sargentos,
        'ccs_geral_soma_indisponiveis_outras_situacoes_pracas': ccs_geral_soma_indisponiveis_outras_situacoes_pracas,
        'ccs_geral_soma_indisponiveis_outras_situacoes_civis': ccs_geral_soma_indisponiveis_outras_situacoes_civis,

        'ccs_geral_soma_existencias_oficiais': ccs_geral_soma_existencias_oficiais,
        'ccs_geral_soma_existencias_sargentos': ccs_geral_soma_existencias_sargentos,
        'ccs_geral_soma_existencias_pracas': ccs_geral_soma_existencias_pracas,
        'ccs_geral_soma_existencias_civis': ccs_geral_soma_existencias_civis,

        'ccs_geral_soma_efetivo_organico': ccs_geral_soma_efetivo_organico,
        'ccs_geral_soma_efetivo_adido': ccs_geral_soma_efetivo_adido,
        'ccs_geral_soma_sit_admin_colocado': ccs_geral_soma_sit_admin_colocado,
        'ccs_geral_soma_sit_admin_deslocado': ccs_geral_soma_sit_admin_deslocado,
        'ccs_geral_soma_indisponiveis_diligencias': ccs_geral_soma_indisponiveis_diligencias,
        'ccs_geral_soma_indisponiveis_doentes_conv': ccs_geral_soma_indisponiveis_doentes_conv,
        'ccs_geral_soma_indisponiveis_licenca_ferias': ccs_geral_soma_indisponiveis_licenca_ferias,
        'ccs_geral_soma_indisponiveis_outras_situacoes': ccs_geral_soma_indisponiveis_outras_situacoes,
        'ccs_geral_soma_existencias': ccs_geral_soma_existencias,
        'feriados_anuais': feriados_anuais,
    }

    return render(request, 'gestao/comum/situacoes_diarias/mdu/mdu.html', context)
