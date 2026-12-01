from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import render

from modulos.administracao.models import FeriadosGlobal
from modulos.gestao.mdu import contar_pessoas_mdu, data_referencia_mdu
from modulos.permissoes import admin_compge_mdu


@login_required(login_url="/login/")
@user_passes_test(admin_compge_mdu, login_url='/acesso_negado/')
def compge_secretaria_situacoes_diarias_mdu(request):
    feriados_anuais = FeriadosGlobal.objects.all()
    data_convertida = data_referencia_mdu(request)
    contagens = contar_pessoas_mdu({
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
    })

    data_convertida_dezembro=data_convertida.month == 12

    # Quantitativos QO nº 09.03.02 - BTm

    btm_cmd_sec_cmd_qop_of=6
    btm_cmd_sec_cmd_qop_sarg=9
    btm_cmd_sec_cmd_qop_pr=8
    btm_cmd_sec_cmd_qop_civ=0

    btm_ccs_qop_of=5
    btm_ccs_qop_sarg=20
    btm_ccs_qop_pr=58
    btm_ccs_qop_civ=0

    btm_ctm_qop_of=5
    btm_ctm_qop_sarg=24
    btm_ctm_qop_pr=44
    btm_ctm_qop_civ=0

    btm_ctmap_qop_of=7
    btm_ctmap_qop_sarg=30
    btm_ctmap_qop_pr=46
    btm_ctmap_qop_civ=0

    btm_geral_soma_qop_of=btm_cmd_sec_cmd_qop_of + btm_ccs_qop_of + btm_ctm_qop_of + btm_ctmap_qop_of
    btm_geral_soma_qop_sarg=btm_cmd_sec_cmd_qop_sarg + btm_ccs_qop_sarg + btm_ctm_qop_sarg + btm_ctmap_qop_sarg
    btm_geral_soma_qop_pr=btm_cmd_sec_cmd_qop_pr + btm_ccs_qop_pr + btm_ctm_qop_pr + btm_ctmap_qop_pr
    btm_geral_soma_qop_civ=btm_cmd_sec_cmd_qop_civ + btm_ccs_qop_civ + btm_ctm_qop_civ + btm_ctmap_qop_civ

    btm_geral_soma_qop=btm_geral_soma_qop_of + btm_geral_soma_qop_sarg + btm_geral_soma_qop_pr + btm_geral_soma_qop_civ

    # Quantitativos QO nº 09.02.08 - CompGE

    compge_cmd_sec_cmd_qop_of=2
    compge_cmd_sec_cmd_qop_sarg=6
    compge_cmd_sec_cmd_qop_pr=4
    compge_cmd_sec_cmd_qop_civ=0

    compge_pelap_qop_of=0
    compge_pelap_qop_sarg=6
    compge_pelap_qop_pr=12
    compge_pelap_qop_civ=0

    compge_pelge_med_qop_of=1
    compge_pelge_med_qop_sarg=15
    compge_pelge_med_qop_pr=29
    compge_pelge_med_qop_civ=0

    compge_pelge_lig_qop_of=1
    compge_pelge_lig_qop_sarg=9
    compge_pelge_lig_qop_pr=19
    compge_pelge_lig_qop_civ=0

    compge_geral_soma_qop_of=compge_cmd_sec_cmd_qop_of + compge_pelap_qop_of + compge_pelge_med_qop_of + compge_pelge_lig_qop_of
    compge_geral_soma_qop_sarg=compge_cmd_sec_cmd_qop_sarg + compge_pelap_qop_sarg + compge_pelge_med_qop_sarg + compge_pelge_lig_qop_sarg
    compge_geral_soma_qop_pr=compge_cmd_sec_cmd_qop_pr + compge_pelap_qop_pr + compge_pelge_med_qop_pr + compge_pelge_lig_qop_pr
    compge_geral_soma_qop_civ=compge_cmd_sec_cmd_qop_civ + compge_pelap_qop_civ + compge_pelge_med_qop_civ + compge_pelge_lig_qop_civ

    compge_geral_soma_qop=compge_geral_soma_qop_of + compge_geral_soma_qop_sarg + compge_geral_soma_qop_pr + compge_geral_soma_qop_civ

    # Quantitativos QO nº 07.02.22 - RTm

    cmd_sec_cmd_qop_of=10
    cmd_sec_cmd_qop_sarg=8
    cmd_sec_cmd_qop_pr=1
    cmd_sec_cmd_qop_civ=8

    cenge_qop_of=1
    cenge_qop_sarg=1
    cenge_qop_pr=0
    cenge_qop_civ=0

    ccs_qop_of=2
    ccs_qop_sarg=10
    ccs_qop_pr=37
    ccs_qop_civ=9

    ccs_geral_soma_qop_of=cmd_sec_cmd_qop_of + cenge_qop_of + ccs_qop_of
    ccs_geral_soma_qop_sarg=cmd_sec_cmd_qop_sarg + cenge_qop_sarg + ccs_qop_sarg
    ccs_geral_soma_qop_pr=cmd_sec_cmd_qop_pr + cenge_qop_pr + ccs_qop_pr
    ccs_geral_soma_qop_civ=cmd_sec_cmd_qop_civ + cenge_qop_civ + ccs_qop_civ

    ccs_geral_soma_qop=ccs_geral_soma_qop_of + ccs_geral_soma_qop_sarg + ccs_geral_soma_qop_pr + ccs_geral_soma_qop_civ

    # RTm - TOTAL

    rtm_geral_soma_qop_of=btm_geral_soma_qop_of + compge_geral_soma_qop_of + ccs_geral_soma_qop_of
    rtm_geral_soma_qop_sarg=btm_geral_soma_qop_sarg + compge_geral_soma_qop_sarg + ccs_geral_soma_qop_sarg
    rtm_geral_soma_qop_pr=btm_geral_soma_qop_pr + compge_geral_soma_qop_pr + ccs_geral_soma_qop_pr
    rtm_geral_soma_qop_civ=btm_geral_soma_qop_civ + compge_geral_soma_qop_civ + ccs_geral_soma_qop_civ

    rtm_geral_soma_qop=rtm_geral_soma_qop_of + rtm_geral_soma_qop_sarg + rtm_geral_soma_qop_pr + rtm_geral_soma_qop_civ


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

    # RTm - TOTAL

    rtm_geral_soma_efetivo_organico_oficiais_masculinos=compge_geral_soma_efetivo_organico_oficiais_masculinos
    rtm_geral_soma_efetivo_organico_oficiais_femininos= compge_geral_soma_efetivo_organico_oficiais_femininos
    rtm_geral_soma_efetivo_organico_sargentos_masculinos= compge_geral_soma_efetivo_organico_sargentos_masculinos
    rtm_geral_soma_efetivo_organico_sargentos_femininos=compge_geral_soma_efetivo_organico_sargentos_femininos
    rtm_geral_soma_efetivo_organico_pracas_masculinos=compge_geral_soma_efetivo_organico_pracas_masculinos
    rtm_geral_soma_efetivo_organico_pracas_femininos= compge_geral_soma_efetivo_organico_pracas_femininos
    rtm_geral_soma_efetivo_organico_civis= compge_geral_soma_efetivo_organico_civis

    rtm_geral_soma_efetivo_adido_oficiais= compge_geral_soma_efetivo_adido_oficiais
    rtm_geral_soma_efetivo_adido_sargentos= compge_geral_soma_efetivo_adido_sargentos
    rtm_geral_soma_efetivo_adido_pracas= compge_geral_soma_efetivo_adido_pracas
    rtm_geral_soma_efetivo_adido_civis=compge_geral_soma_efetivo_adido_civis

    rtm_geral_soma_sit_admin_colocado_oficiais= compge_geral_soma_sit_admin_colocado_oficiais
    rtm_geral_soma_sit_admin_colocado_sargentos= compge_geral_soma_sit_admin_colocado_sargentos
    rtm_geral_soma_sit_admin_colocado_pracas= compge_geral_soma_sit_admin_colocado_pracas

    rtm_geral_soma_sit_admin_deslocado_oficiais= compge_geral_soma_sit_admin_deslocado_oficiais
    rtm_geral_soma_sit_admin_deslocado_sargentos= compge_geral_soma_sit_admin_deslocado_sargentos
    rtm_geral_soma_sit_admin_deslocado_pracas=+ compge_geral_soma_sit_admin_deslocado_pracas

    rtm_geral_soma_indisponiveis_diligencias_oficiais= compge_geral_soma_indisponiveis_diligencias_oficiais
    rtm_geral_soma_indisponiveis_diligencias_sargentos= compge_geral_soma_indisponiveis_diligencias_sargentos
    rtm_geral_soma_indisponiveis_diligencias_pracas= compge_geral_soma_indisponiveis_diligencias_pracas
    rtm_geral_soma_indisponiveis_diligencias_civis= compge_geral_soma_indisponiveis_diligencias_civis

    rtm_geral_soma_indisponiveis_doentes_conv_oficiais= compge_geral_soma_indisponiveis_doentes_conv_oficiais
    rtm_geral_soma_indisponiveis_doentes_conv_sargentos= compge_geral_soma_indisponiveis_doentes_conv_sargentos
    rtm_geral_soma_indisponiveis_doentes_conv_pracas= compge_geral_soma_indisponiveis_doentes_conv_pracas
    rtm_geral_soma_indisponiveis_doentes_conv_civis= compge_geral_soma_indisponiveis_doentes_conv_civis

    rtm_geral_soma_indisponiveis_licenca_ferias_oficiais= compge_geral_soma_indisponiveis_licenca_ferias_oficiais
    rtm_geral_soma_indisponiveis_licenca_ferias_sargentos= compge_geral_soma_indisponiveis_licenca_ferias_sargentos
    rtm_geral_soma_indisponiveis_licenca_ferias_pracas= compge_geral_soma_indisponiveis_licenca_ferias_pracas
    rtm_geral_soma_indisponiveis_licenca_ferias_civis=compge_geral_soma_indisponiveis_licenca_ferias_civis

    rtm_geral_soma_indisponiveis_outras_situacoes_oficiais= compge_geral_soma_indisponiveis_outras_situacoes_oficiais
    rtm_geral_soma_indisponiveis_outras_situacoes_sargentos= compge_geral_soma_indisponiveis_outras_situacoes_sargentos
    rtm_geral_soma_indisponiveis_outras_situacoes_pracas=compge_geral_soma_indisponiveis_outras_situacoes_pracas
    rtm_geral_soma_indisponiveis_outras_situacoes_civis= compge_geral_soma_indisponiveis_outras_situacoes_civis

    rtm_geral_soma_existencias_oficiais= compge_geral_soma_existencias_oficiais
    rtm_geral_soma_existencias_sargentos= compge_geral_soma_existencias_sargentos
    rtm_geral_soma_existencias_pracas= compge_geral_soma_existencias_pracas
    rtm_geral_soma_existencias_civis= compge_geral_soma_existencias_civis

    rtm_geral_soma_efetivo_organico=rtm_geral_soma_efetivo_organico_oficiais_masculinos + rtm_geral_soma_efetivo_organico_oficiais_femininos + rtm_geral_soma_efetivo_organico_sargentos_masculinos + rtm_geral_soma_efetivo_organico_sargentos_femininos + rtm_geral_soma_efetivo_organico_pracas_masculinos + rtm_geral_soma_efetivo_organico_pracas_femininos + rtm_geral_soma_efetivo_organico_civis
    rtm_geral_soma_efetivo_adido=rtm_geral_soma_efetivo_adido_oficiais + rtm_geral_soma_efetivo_adido_sargentos + rtm_geral_soma_efetivo_adido_pracas + rtm_geral_soma_efetivo_adido_civis
    rtm_geral_soma_sit_admin_colocado=rtm_geral_soma_sit_admin_colocado_oficiais + rtm_geral_soma_sit_admin_colocado_sargentos + rtm_geral_soma_sit_admin_colocado_pracas
    rtm_geral_soma_sit_admin_deslocado=rtm_geral_soma_sit_admin_deslocado_oficiais + rtm_geral_soma_sit_admin_deslocado_sargentos + rtm_geral_soma_sit_admin_deslocado_pracas
    rtm_geral_soma_indisponiveis_diligencias=rtm_geral_soma_indisponiveis_diligencias_oficiais + rtm_geral_soma_indisponiveis_diligencias_sargentos + rtm_geral_soma_indisponiveis_diligencias_pracas + rtm_geral_soma_indisponiveis_diligencias_civis
    rtm_geral_soma_indisponiveis_doentes_conv=rtm_geral_soma_indisponiveis_doentes_conv_oficiais + rtm_geral_soma_indisponiveis_doentes_conv_sargentos + rtm_geral_soma_indisponiveis_doentes_conv_pracas + rtm_geral_soma_indisponiveis_doentes_conv_civis
    rtm_geral_soma_indisponiveis_licenca_ferias=rtm_geral_soma_indisponiveis_licenca_ferias_oficiais + rtm_geral_soma_indisponiveis_licenca_ferias_sargentos + rtm_geral_soma_indisponiveis_licenca_ferias_pracas + rtm_geral_soma_indisponiveis_licenca_ferias_civis
    rtm_geral_soma_indisponiveis_outras_situacoes=rtm_geral_soma_indisponiveis_outras_situacoes_oficiais + rtm_geral_soma_indisponiveis_outras_situacoes_sargentos + rtm_geral_soma_indisponiveis_outras_situacoes_pracas + rtm_geral_soma_indisponiveis_outras_situacoes_civis
    rtm_geral_soma_existencias=rtm_geral_soma_existencias_oficiais + rtm_geral_soma_existencias_sargentos + rtm_geral_soma_existencias_pracas + rtm_geral_soma_existencias_civis




    context={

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
        'feriados_anuais': feriados_anuais,

    }

    return render(request, 'gestao/comum/situacoes_diarias/mdu/mdu_compge.html', context)
