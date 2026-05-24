from modulos.gestao.v_views import views_comando, views_comando_seccmd, views_comando_seccmd_guias_marcha_internas, views_comando_seccmd_guias_marcha_externas, views_comando_seccmd_escalas_servico, views_comando_seccmd_sinopses, views_comando_cmdt_dashboard, views_comando_2cmdt_dashboard
from django.urls import path

urlpatterns = [

    # Comando

    # Início
    path('comando/', views_comando.comando, name='comando'),

    # Comandante - Início
    path('comando/cmdt/dashboard/', views_comando_cmdt_dashboard.comando_cmdt_dashboard, name='comando_cmdt_dashboard'),

    # 2º Comandante - Início
    path('comando/2cmdt/dashboard/', views_comando_2cmdt_dashboard.comando_2cmdt_dashboard, name='comando_2cmdt_dashboard'),

    # Secretaria de Comando

    # Secretaria de Comando - Gestão
    path('comando/secr_cmd/dashboard/', views_comando_seccmd.comando_secr_cmd_dashboard, name='comando_secr_cmd_dashboard'),

    path(
        'comando/secr_cmd/dashboard/guias_alertas/modal/',
        views_comando_seccmd.ajax_comando_secr_cmd_guias_alertas_modal,
        name='ajax_comando_secr_cmd_guias_alertas_modal'
    ),

    path(
        'comando/secr_cmd/dashboard/guias_alertas/gravar/',
        views_comando_seccmd.ajax_comando_secr_cmd_guias_alertas_gravar,
        name='ajax_comando_secr_cmd_guias_alertas_gravar'
    ),

    # Secretaria de Comando - Gestão
    path('comando/secr_cmd/gestao/', views_comando_seccmd.comando_secr_cmd_gestao, name='comando_secr_cmd_gestao'),

    # GUIAS DE MARCHA
    path('comando/secr_cmd/gestao/guias_marcha/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha, name='comando_secr_cmd_gestao_guias_marcha'),
    # Secretaria de Comando - Gestão - Guias de Marcha
    path('comando/secr_cmd/gestao/guias_marcha/internas/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas, name='comando_secr_cmd_gestao_guias_marcha_internas'),

    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/secpes/adicionar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_secpes, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_secpes'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/secpes/<int:pk>/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_secpes, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_secpes'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/<int:pk>/apagar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao_apagar, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao_apagar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/fin/adicionar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_financeira, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_financeira'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/fin/<int:pk>/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_financeira, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_financeira'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/viat_auto/adicionar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_viat_auto, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao_adicionar_viat_auto'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/viat_auto/<int:pk>/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_viat_auto, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao_editar_viat_auto'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/relacao/<int:pk>/imprimir/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_relacao_imprimir, name='comando_secr_cmd_gestao_guias_marcha_internas_relacao_imprimir'),

    path('comando/secr_cmd/gestao/guias_marcha/internas/adicionar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_adicionar, name='comando_secr_cmd_gestao_guias_marcha_internas_adicionar'),
    path('get-subunidade/', views_comando_seccmd_guias_marcha_internas.get_subunidade, name='get_subunidade'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/<int:pk>/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_editar, name='comando_secr_cmd_gestao_guias_marcha_internas_editar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/<int:pk>/apagar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_apagar, name='comando_secr_cmd_gestao_guias_marcha_internas_apagar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/<int:pk>/imprimir/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_imprimir, name='comando_secr_cmd_gestao_guias_marcha_internas_imprimir'),

    path('comando/secr_cmd/gestao/guias_marcha/internas/<int:pk>/vap/adicionar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_vap_adicionar, name='comando_secr_cmd_gestao_guias_marcha_internas_vap_adicionar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/<int:pk>/vap/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_vap_editar, name='comando_secr_cmd_gestao_guias_marcha_internas_vap_editar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/<int:pk>/vap/apagar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_vap_apagar, name='comando_secr_cmd_gestao_guias_marcha_internas_vap_apagar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/<int:pk>/vap/imprimir/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_vap_imprimir, name='comando_secr_cmd_gestao_guias_marcha_internas_vap_imprimir'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/<int:pk>/vap/autorizacao_proprietario/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_vap_autorizacao_proprietario, name='comando_secr_cmd_gestao_guias_marcha_internas_vap_autorizacao_proprietario'),

    # Requisição de Transporte
    path('comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte, name='comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/adicionar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_adicionar, name='comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_adicionar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/<int:pk>/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_editar, name='comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_editar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/<int:pk>/apagar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_apagar, name='comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_apagar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/requisicao_transporte/<int:pk>/imprimir/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_imprimir, name='comando_secr_cmd_gestao_guias_marcha_internas_requisicao_transporte_imprimir'),

    # Editar Nomes Cmdt e 2ºCmdt
    path('comando/secr_cmd/gestao/guias_marcha/internas/nomes/cmdt/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_nome_cmdt_editar, name='comando_secr_cmd_gestao_guias_marcha_internas_nome_cmdt_editar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/nomes/2cmdt/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_nome_2cmdt_editar, name='comando_secr_cmd_gestao_guias_marcha_internas_nome_2cmdt_editar'),

    # Destinos
    path('comando/secr_cmd/gestao/guias_marcha/internas/destinos/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_destinos, name='comando_secr_cmd_gestao_guias_marcha_internas_destinos'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/destinos/adicionar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_destinos_adicionar, name='comando_secr_cmd_gestao_guias_marcha_internas_destinos_adicionar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/destinos/<int:pk>/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_destinos_editar, name='comando_secr_cmd_gestao_guias_marcha_internas_destinos_editar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/destinos/<int:pk>/apagar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_destinos_apagar, name='comando_secr_cmd_gestao_guias_marcha_internas_destinos_apagar'),

    path('comando/secr_cmd/gestao/guias_marcha/internas/destinos/distancias/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias, name='comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/destinos/distancias/adicionar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_adicionar, name='comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_adicionar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/destinos/distancias/<int:pk>/editar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_editar, name='comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_editar'),
    path('comando/secr_cmd/gestao/guias_marcha/internas/destinos/distancias/<int:pk>/apagar/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_apagar, name='comando_secr_cmd_gestao_guias_marcha_internas_destinos_distancias_apagar'),

    # Lista de Guias de Marcha
    path('comando/secr_cmd/gestao/guias_marcha/internas/lista/imprimir/', views_comando_seccmd_guias_marcha_internas.comando_secr_cmd_gestao_guias_marcha_internas_lista_imprimir, name='comando_secr_cmd_gestao_guias_marcha_internas_lista_imprimir'),

    path('comando/secr_cmd/gestao/guias_marcha/externas/', views_comando_seccmd_guias_marcha_externas.comando_secr_cmd_gestao_guias_marcha_externas, name='comando_secr_cmd_gestao_guias_marcha_externas'),
    path('comando/secr_cmd/gestao/guias_marcha/externas/adicionar/', views_comando_seccmd_guias_marcha_externas.comando_secr_cmd_gestao_guias_marcha_externas_adicionar, name='comando_secr_cmd_gestao_guias_marcha_externas_adicionar'),
    path('comando/secr_cmd/gestao/guias_marcha/externas/<int:pk>/editar/', views_comando_seccmd_guias_marcha_externas.comando_secr_cmd_gestao_guias_marcha_externas_editar, name='comando_secr_cmd_gestao_guias_marcha_externas_editar'),
    path('comando/secr_cmd/gestao/guias_marcha/externas/<int:pk>/apagar/', views_comando_seccmd_guias_marcha_externas.comando_secr_cmd_gestao_guias_marcha_externas_apagar, name='comando_secr_cmd_gestao_guias_marcha_externas_apagar'),

    path('comando/secr_cmd/gestao/guias_marcha/externas/seccao_formacao/', views_comando_seccmd_guias_marcha_externas.comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao, name='comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao'),
    path('comando/secr_cmd/gestao/guias_marcha/externas/seccao_formacao/editar/', views_comando_seccmd_guias_marcha_externas.comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_editar, name='comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_editar'),

    path('comando/secr_cmd/gestao/guias_marcha/externas/seccao_formacao/arquivo/', views_comando_seccmd_guias_marcha_externas.comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_arquivo, name='comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_arquivo'),
    path('comando/secr_cmd/gestao/guias_marcha/externas/seccao_formacao/arquivo/editar/', views_comando_seccmd_guias_marcha_externas.comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_arquivo_editar, name='comando_secr_cmd_gestao_guias_marcha_externas_seccao_formacao_arquivo_editar'),

    # SERVIÇO INTERNO

    # Secretaria de Comando - Gestão - Serviço Interno
    path('comando/secr_cmd/gestao/servico_interno/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno,
         name='comando_secr_cmd_gestao_escalas_servico_interno'),

    # Secretaria de Comando - Gestão - Serviço Interno - Escalas
    path('comando/secr_cmd/gestao/servico_interno/escalas/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno_escalas,
         name='comando_secrcmd_gestao_escalas_servico_interno_escalas'),

    # Secretaria de Comando - Gestão - Serviço Interno - Escalas - Editar
    path('comando/secr_cmd/gestao/servico_interno/escalas/<int:pk>/editar/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno_escalas_editar,
         name='comando_secrcmd_gestao_escalas_servico_interno_escalas_editar'),

    # Secretaria de Comando - Gestão - Serviço Interno - Pessoal Escalado
    path('comando/secr_cmd/gestao/servico_interno/pessoal_escalado/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado,
         name='comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado'),

    path('comando/secr_cmd/gestao/servico_interno/pessoal_escalado/global/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_global,
         name='comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_global'),

    # Secretaria de Comando - Gestão - Serviço Interno - Pessoal Escalado - Atribuir Escalas
    path('comando/secr_cmd/gestao/servico_interno/pessoal_escalado/<int:pk>/escalas/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_atribuir,
         name='comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_atribuir'),

    # Secretaria de Comando - Gestão - Serviço Interno - Previsao Efetivo
    path('comando/secr_cmd/gestao/servico_interno/previsao_efetivo/nominal/',
         views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_interno_previsao_efetivo,
         name='comando_secrcmd_gestao_escalas_servico_interno_previsao_efetivo'),

    # SERVIÇO EXTERNO

    # Secretaria de Comando - Gestão - Serviço Externo
    path('comando/secr_cmd/gestao/servico_externo/',
         views_comando_seccmd.comandosecr_cmd_gestao_servico_externo,
         name='comandosecr_cmd_gestao_servico_externo'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx
    path('comando/secr_cmd/gestao/servico_externo/pameex/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex'),

    # Secretaria de Comando - Gestão - Serviço Externo - EOPTC
    path('comando/secr_cmd/gestao/servico_externo/eoptc/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_eoptc,
         name='comando_secrcmd_gestao_escalas_servico_externo_eoptc'),

    # Secretaria de Comando - Gestão - Serviço Externo - EOPTC - Imprimir
    path('comando/secr_cmd/gestao/servico_externo/eoptc/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_eoptc_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_eoptc_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - Escalas
    path('comando/secr_cmd/gestao/servico_externo/escalas/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_escalas,
         name='comando_secrcmd_gestao_escalas_servico_externo_escalas'),

    # Secretaria de Comando - Gestão - Serviço Externo - Escalas - Editar
    path('comando/secr_cmd/gestao/servico_externo/escalas/<int:pk>/editar/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_escalas_editar,
         name='comando_secrcmd_gestao_escalas_servico_externo_escalas_editar'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx - Imprimir
    path('comando/secr_cmd/gestao/servico_externo/pameex/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx - Lira - Imprimir
    path('comando/secr_cmd/gestao/servico_externo/pameex/lira/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx - Lira - Cmdt Pel - Imprimir
    path('comando/secr_cmd/gestao/servico_externo/pameex/lira/cmdt_pel/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_cmdt_pel_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_cmdt_pel_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx - Lira - Cmdt Sec - Imprimir
    path('comando/secr_cmd/gestao/servico_externo/pameex/lira/cmdt_sec/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_cmdt_sec_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_cmdt_sec_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx - Lira - Praças - Imprimir
    path('comando/secr_cmd/gestao/servico_externo/pameex/lira/pracas/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_pracas_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex_lira_pracas_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx - Faunos - Imprimir
    path('comando/secr_cmd/gestao/servico_externo/pameex/faunos/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx - Faunos - Ch Patrulha - Imprimir
    path('comando/secr_cmd/gestao/servico_externo/pameex/faunos/ch_patrulha/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_ch_patrulha_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_ch_patrulha_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - PAMEEx - Faunos - Condutor- Imprimir
    path('comando/secr_cmd/gestao/servico_externo/pameex/faunos/condutor/imprimir/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_condutor_imprimir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pameex_faunos_condutor_imprimir'),

    # Secretaria de Comando - Gestão - Serviço Externo - Pessoal Escalado
    path('comando/secr_cmd/gestao/servico_externo/pessoal_escalado/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pessoal_escalado,
         name='comando_secrcmd_gestao_escalas_servico_externo_pessoal_escalado'),

    # Secretaria de Comando - Gestão - Serviço Externo - Pessoal Escalado - Atribuir Escalas
    path('comando/secr_cmd/gestao/servico_externo/pessoal_escalado/<int:pk>/escalas/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_externo_pessoal_escalado_atribuir,
         name='comando_secrcmd_gestao_escalas_servico_externo_pessoal_escalado_atribuir'),

    # Secretaria de Comando - Gestão - Serviço Externo - Pessoal Escalado - Dispensas de Escala
    path('comando/secr_cmd/gestao/servico_interno/pessoal_escalado/<int:pk>/dispensas_escala/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala,
         name='comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala'),

    # Secretaria de Comando - Gestão - Serviço Externo - Pessoal Escalado - Dispensas de Escala - Editar
    path('comando/secr_cmd/gestao/servico_interno/pessoal_escalado/<int:pk>/dispensas_escala/<int:pkk>/editar/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala_editar,
         name='comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala_editar'),

    # Secretaria de Comando - Gestão - Serviço Externo - Pessoal Escalado - Dispensas de Escala - Apagar
    path('comando/secr_cmd/gestao/servico_interno/pessoal_escalado/<int:pk>/dispensas_escala/<int:pkk>/apagar/',
         views_comando_seccmd.comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala_apagar,
         name='comando_secrcmd_gestao_escalas_servico_interno_pessoal_escalado_dispensas_escala_apagar'),

    # Secretaria de Comando - Gestão

    path('comando/secr_cmd/gestao/sinopses/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses, name='comando_secr_cmd_gestao_sinopses'),

    path('comando/secr_cmd/gestao/sinopses/manuais/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_manuais, name='comando_secr_cmd_gestao_sinopses_manuais'),
    path('comando/secr_cmd/gestao/sinopses/manuais/adicionar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_manuais_adicionar, name='comando_secr_cmd_gestao_sinopses_manuais_adicionar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/manuais/editar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_manuais_editar, name='comando_secr_cmd_gestao_sinopses_manuais_editar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/manuais/apagar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_manuais_apagar, name='comando_secr_cmd_gestao_sinopses_manuais_apagar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/manuais/imprimir/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_manuais_imprimir, name='comando_secr_cmd_gestao_sinopses_manuais_imprimir'),

    path('comando/secr_cmd/gestao/sinopses/guias_marcha_internas/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_internas, name='comando_secr_cmd_gestao_sinopses_guias_marcha_internas'),
    path('comando/secr_cmd/gestao/sinopses/guias_marcha_internas/adicionar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_adicionar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_adicionar'),
    path('comando/secr_cmd/gestao/sinopses/guias_marcha_internas/adicionar_global/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_internas_global_adicionar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_internas_global_adicionar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/guias_marcha_internas/editar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_editar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_editar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/guias_marcha_internas/editar_global/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_internas_global_editar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_internas_global_editar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/guias_marcha_internas/apagar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_apagar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_internas_ano_atual_apagar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/guias_marcha_internas/imprimir/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_internas_imprimir, name='comando_secr_cmd_gestao_sinopses_guias_marcha_internas_imprimir'),

    path('filtrar_guias_marcha_internas_ano_atual/', views_comando_seccmd_sinopses.filtrar_guias_marcha_internas_ano_atual, name='filtrar_guias_marcha_internas_ano_atual'),
    path('filtrar_guias_marcha_internas_global/', views_comando_seccmd_sinopses.filtrar_guias_marcha_internas_global, name='filtrar_guias_marcha_internas_global'),

    path('comando/secr_cmd/gestao/sinopses/guias_marcha_externas/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_externas, name='comando_secr_cmd_gestao_sinopses_guias_marcha_externas'),
    path('comando/secr_cmd/gestao/sinopses/guias_marcha_externas/adicionar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_adicionar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_adicionar'),
    path('comando/secr_cmd/gestao/sinopses/guias_marcha_externas/adicionar_global/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_externas_global_adicionar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_externas_global_adicionar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/guias_marcha_externas/editar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_editar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_editar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/guias_marcha_externas/editar_global/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_externas_global_editar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_externas_global_editar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/guias_marcha_externas/apagar/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_apagar, name='comando_secr_cmd_gestao_sinopses_guias_marcha_externas_ano_atual_apagar'),
    path('comando/secr_cmd/gestao/sinopses/<int:pk>/guias_marcha_externas/imprimir/', views_comando_seccmd_sinopses.comando_secr_cmd_gestao_sinopses_guias_marcha_externas_imprimir, name='comando_secr_cmd_gestao_sinopses_guias_marcha_externas_imprimir'),

    path('filtrar_guias_marcha_externas_ano_atual/', views_comando_seccmd_sinopses.filtrar_guias_marcha_externas_ano_atual, name='filtrar_guias_marcha_externas_ano_atual'),
    path('filtrar_guias_marcha_externas_global/', views_comando_seccmd_sinopses.filtrar_guias_marcha_externas_global, name='filtrar_guias_marcha_externas_global'),

    # Gestão das Escalas de Serviço (Novo)

    path('comando/secr_cmd/gestao/escalas_servico/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico, name='comando_secrcmd_gestao_escalas_servico'),
    path('comando/secr_cmd/gestao/escalas_servico/adicionar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_adicionar, name='comando_secrcmd_gestao_escalas_servico_adicionar'),
    path('comando/secr_cmd/gestao/escalas_servico/<int:pk>/editar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_editar, name='comando_secrcmd_gestao_escalas_servico_editar'),
    path('comando/secr_cmd/gestao/escalas_servico/<int:pk>/apagar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_apagar, name='comando_secrcmd_gestao_escalas_servico_apagar'),

    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados, name='comando_secrcmd_gestao_escalas_servico_escala_escalados'),
    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/global/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados_global, name='comando_secrcmd_gestao_escalas_servico_escala_escalados_global'),
    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/adicionar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados_adicionar, name='comando_secrcmd_gestao_escalas_servico_escala_escalados_adicionar'),
    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/<int:pkk>/editar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados_editar, name='comando_secrcmd_gestao_escalas_servico_escala_escalados_editar'),
    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/<int:pkk>/apagar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados_apagar, name='comando_secrcmd_gestao_escalas_servico_escala_escalados_apagar'),

    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/<int:pkk>/dispensas/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas, name='comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas'),
    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/<int:pkk>/dispensas/adicionar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_adicionar, name='comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_adicionar'),
    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/<int:pkk>/dispensas/<int:pkkk>/editar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_editar, name='comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_editar'),
    path('comando/secr_cmd/gestao/escalas_servico/escala/<int:pk>/escalados/<int:pkk>/dispensas/<int:pkkk>/apagar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_apagar, name='comando_secrcmd_gestao_escalas_servico_escala_escalados_dispensas_apagar'),

    path('comando/secr_cmd/gestao/escalas_servico/registo_escala/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_registo_escala, name='comando_secrcmd_gestao_escalas_servico_registo_escala'),

    path('comando/secr_cmd/gestao/escalas_servico/ajax_definir_tipo_escala/', views_comando_seccmd_escalas_servico.ajax_definir_tipo_escala, name='ajax_definir_tipo_escala'),

    path('comando/secr_cmd/gestao/escalas_servico/registo_escala/controlo_efetivo_inopinado/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_registo_escala_controlo_efetivo_inopinado, name='comando_secrcmd_gestao_escalas_servico_registo_escala_controlo_efetivo_inopinado'),

    path('comando/secr_cmd/gestao/escalas_servico/registo_escala/controlo_efetivo_inopinado/editar/<int:item_id>/', views_comando_seccmd_escalas_servico.ajax_atualizar_efetivo_inopinado, name='ajax_atualizar_efetivo_inopinado'),

    path("previsao/<str:dia_str>/", views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_previsao_pdf, name="comando_secrcmd_gestao_escalas_servico_previsao_pdf"),

    path("comando/secr_cmd/gestao/escalas_servico/livros_escala/", views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_livros_escala, name="comando_secrcmd_gestao_escalas_servico_livros_escala"),

    path('comando/secr_cmd/gestao/escalas_servico/livro_escalas/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_livro_escalas, name='comando_secrcmd_gestao_escalas_servico_livro_escalas'),

    path('comando/secr_cmd/gestao/escalas_servico/<int:pk>/livros_escala/adicionar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_livro_escalas_adicionar, name='comando_secrcmd_gestao_escalas_servico_livro_escalas_adicionar'),
    path('comando/secr_cmd/gestao/escalas_servico/<int:pk>/livros_escala/<int:pkk>/editar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_livro_escalas_editar, name='comando_secrcmd_gestao_escalas_servico_livro_escalas_editar'),
    path('comando/secr_cmd/gestao/escalas_servico/<int:pk>/livros_escala/<int:pkk>/apagar/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_livro_escalas_apagar, name='comando_secrcmd_gestao_escalas_servico_livro_escalas_apagar'),

    path('comando/secr_cmd/gestao/escalas_servico/<int:pk>/livros_escala/imprimir/', views_comando_seccmd_escalas_servico.comando_secrcmd_gestao_escalas_servico_livro_escalas_imprimir, name='comando_secrcmd_gestao_escalas_servico_livro_escalas_imprimir'),

]
