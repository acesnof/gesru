from django.urls import path

from modulos.gestao.v_views import views_ccs, views_ccs_gestao_ferias, views_ccs_dashboard, \
    views_ccs_gestao_dias_merito_dispensa, views_ccs_gestao_paf, views_ccs_gestao_contratual, \
    views_ccs_alimentacao, \
    views_ccs_pesquisas, views_ccs_previsao_semanal, views_ccs_mdu, views_ccs_mapa_diario, \
    views_ccs_previsao_efetivo, views_ccs_prs, views_ccs_prs_seccao_alimentacao, views_ccs_controlo_faltas_civis, views_ccs_abono_diaria, views_ccs_guias_marcha, views_ccs_controlo

urlpatterns = [

    # Início
    path('ccs/', views_ccs.ccs, name='ccs'),

    # Pessoas Vinculadas - Mod16
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/mod16/',
         views_ccs.ccs_pessoas_vinculadas_mod16, name='ccs_pessoas_vinculadas_mod16'),

    # Secretaria - Dashboard
    path('ccs/secretaria/',
         views_ccs_dashboard.ccs_secretaria_dashboard, name='ccs_secretaria_dashboard'),

    # Secretaria - MDU
    path('ccs/secretaria/situacoes_diarias/mdu/',
         views_ccs_mdu.ccs_secretaria_situacoes_diarias_mdu,
         name='ccs_secretaria_situacoes_diarias_mdu'),

    # Secretaria - Gestão - Impedimentos
    path('ccs/secretaria/gestao_efetivos/impedimentos/',
         views_ccs.ccs_secretaria_gestao_impedimentos, name='ccs_secretaria_gestao_impedimentos'),

    # Secretaria - Gestão - Impedimentos - Adicionar
    path('ccs/secretaria/gestao_efetivos/impedimentos/<int:pk>/impedimento/adicionar/',
         views_ccs.ccs_secretaria_gestao_impedimentos_adicionar,
         name='ccs_secretaria_gestao_impedimentos_adicionar'),

    # Secretaria - Gestão - Impedimentos - Editar
    path('ccs/secretaria/gestao_efetivos/impedimentos/<int:pk>/impedimento/<int:pkk>/editar/',
         views_ccs.ccs_secretaria_gestao_impedimentos_editar,
         name='ccs_secretaria_gestao_impedimentos_editar'),

    # Secretaria - Gestão - Impedimentos - Editar
    path('ccs/secretaria/gestao_efetivos/impedimentos/<int:pk>/impedimento/<int:pkk>/apagar/',
         views_ccs.ccs_secretaria_gestao_impedimentos_apagar,
         name='ccs_secretaria_gestao_impedimentos_apagar'),

    # Secretaria - Previsão Semanal - Geral - Imprimir
    path('ccs/secretaria/previsao_semanal/imprimir/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_imprimir,
         name='ccs_secretaria_previsao_semanal_imprimir'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/seg/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_seg_1_5,
         name='ccs_secretaria_previsao_semanal_global_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/seg/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_seg_8_12,
         name='ccs_secretaria_previsao_semanal_global_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/ter/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_ter_m1_4,
         name='ccs_secretaria_previsao_semanal_global_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/ter/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_ter_7_11,
         name='ccs_secretaria_previsao_semanal_global_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/qua/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_qua_m2_3,
         name='ccs_secretaria_previsao_semanal_global_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/qua/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_qua_6_10,
         name='ccs_secretaria_previsao_semanal_global_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/qui/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_qui_m3_2,
         name='ccs_secretaria_previsao_semanal_global_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/qui/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_qui_5_9,
         name='ccs_secretaria_previsao_semanal_global_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/sex/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_sex_m4_1,
         name='ccs_secretaria_previsao_semanal_global_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/sex/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_sex_4_8,
         name='ccs_secretaria_previsao_semanal_global_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/sab/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_sab_3_7,
         name='ccs_secretaria_previsao_semanal_global_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/sab/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_sab_10_14,
         name='ccs_secretaria_previsao_semanal_global_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/dom/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_dom_2_6,
         name='ccs_secretaria_previsao_semanal_global_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/global/chamada/dom/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_global_chamada_dom_9_13,
         name='ccs_secretaria_previsao_semanal_global_chamada_dom_9_13'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/seg/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_seg_1_5,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/seg/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_seg_8_12,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/ter/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_ter_m1_4,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/ter/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_ter_7_11,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/qua/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_qua_m2_3,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/qua/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_qua_6_10,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/qui/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_qui_m3_2,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/qui/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_qui_5_9,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/sex/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_sex_m4_1,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/sex/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_sex_4_8,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/sab/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_sab_3_7,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/sab/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_sab_10_14,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/dom/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_dom_2_6,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/graduados/chamada/dom/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_graduados_chamada_dom_9_13,
         name='ccs_secretaria_previsao_semanal_graduados_chamada_dom_9_13'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/seg/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_seg_1_5,
         name='ccs_secretaria_previsao_semanal_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/seg/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_seg_8_12,
         name='ccs_secretaria_previsao_semanal_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/ter/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_ter_m1_4,
         name='ccs_secretaria_previsao_semanal_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/ter/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_ter_7_11,
         name='ccs_secretaria_previsao_semanal_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/qua/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_qua_m2_3,
         name='ccs_secretaria_previsao_semanal_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/qua/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_qua_6_10,
         name='ccs_secretaria_previsao_semanal_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/qui/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_qui_m3_2,
         name='ccs_secretaria_previsao_semanal_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/qui/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_qui_5_9,
         name='ccs_secretaria_previsao_semanal_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/sex/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_sex_m4_1,
         name='ccs_secretaria_previsao_semanal_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/sex/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_sex_4_8,
         name='ccs_secretaria_previsao_semanal_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/sab/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_sab_3_7,
         name='ccs_secretaria_previsao_semanal_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/sab/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_sab_10_14,
         name='ccs_secretaria_previsao_semanal_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/dom/semana_atual/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_dom_2_6,
         name='ccs_secretaria_previsao_semanal_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('ccs/secretaria/previsao_semanal/chamada/dom/proxima_semana/',
         views_ccs_previsao_semanal.ccs_secretaria_previsao_semanal_chamada_dom_9_13,
         name='ccs_secretaria_previsao_semanal_chamada_dom_9_13'),

    # Secretaria - Pessoas Vinculadas - Lista
    path('ccs/secretaria/pessoas_vinculadas/lista/', views_ccs.ccs_pessoas_vinculadas_ativas,
         name='ccs_pessoas_vinculadas_ativas'),

    # Secretaria - Pessoas Vinculadas - Adidos - Lista
    path('ccs/secretaria/pessoas_vinculadas/adidos/lista/', views_ccs.ccs_pessoas_vinculadas_adidos,
         name='ccs_pessoas_vinculadas_adidos'),

    # Secretaria - Pessoas Vinculadas - Alterar Password
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/alterar_password/',
         views_ccs.ccs_pessoas_vinculadas_alterar_password,
         name='ccs_pessoas_vinculadas_alterar_password'),

    # DADOS INDIVIDUAIS DAS PESSOAS DA SUBUNIDADE

    # Secretaria - Pessoas Vinculadas - Detalhe
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/detalhe/',
         views_ccs.ccs_pessoas_vinculadas_detalhe,
         name='ccs_pessoas_vinculadas_detalhe'),

    # Pessoas Vinculadas - Dados Biográficos - Geral
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/geral/',
         views_ccs.ccs_dados_biograficos_geral, name='ccs_dados_biograficos_geral'),
    # Pessoas Vinculadas - Dados Biográficos - Geral - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/geral/editar/',
         views_ccs.ccs_dados_biograficos_geral_editar, name='ccs_dados_biograficos_geral_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Identificação
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/',
         views_ccs.ccs_dados_biograficos_identificacao, name='ccs_dados_biograficos_identificacao'),
    # Pessoas Vinculadas - Dados Biográficos - Identificação - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/editar/',
         views_ccs.ccs_dados_biograficos_identificacao_editar,
         name='ccs_dados_biograficos_identificacao_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Foto
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/foto/',
         views_ccs.ccs_dados_biograficos_foto, name='ccs_dados_biograficos_foto'),
    # Pessoas Vinculadas - Dados Biográficos - Foto - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/foto/editar/',
         views_ccs.ccs_dados_biograficos_foto_editar, name='ccs_dados_biograficos_foto_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Filiação
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/filiacao/',
         views_ccs.ccs_dados_biograficos_filiacao, name='ccs_dados_biograficos_filiacao'),
    # Pessoas Vinculadas - Dados Biográficos - Filiação - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/filiacao/editar/',
         views_ccs.ccs_dados_biograficos_filiacao_editar,
         name='ccs_dados_biograficos_filiacao_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Naturalidade
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/naturalidade/',
         views_ccs.ccs_dados_biograficos_naturalidade, name='ccs_dados_biograficos_naturalidade'),
    # Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/naturalidade/editar/',
         views_ccs.ccs_dados_biograficos_naturalidade_editar,
         name='ccs_dados_biograficos_naturalidade_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Estado Civil
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/estado_civil/',
         views_ccs.ccs_dados_biograficos_estado_civil, name='ccs_dados_biograficos_estado_civil'),
    # Pessoas Vinculadas - Dados Biográficos - Estado Civil - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/estado_civil/editar/',
         views_ccs.ccs_dados_biograficos_estado_civil_editar,
         name='ccs_dados_biograficos_estado_civil_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Descendentes
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/',
         views_ccs.ccs_dados_biograficos_descendentes, name='ccs_dados_biograficos_descendentes'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Adicionar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/adicionar/',
         views_ccs.ccs_dados_biograficos_descendentes_adicionar,
         name='ccs_dados_biograficos_descendentes_adicionar'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Editar
    path(
        'ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/<int:pkk>/editar/',
        views_ccs.ccs_dados_biograficos_descendentes_editar,
        name='ccs_dados_biograficos_descendentes_editar'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Apagar
    path(
        'ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/<int:pkk>/apagar/',
        views_ccs.ccs_dados_biograficos_descendentes_apagar,
        name='ccs_dados_biograficos_descendentes_apagar'),

    # Pessoas Vinculadas - Dados Biográficos - Residência
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/residencia/',
         views_ccs.ccs_dados_biograficos_residencia, name='ccs_dados_biograficos_residencia'),
    # Pessoas Vinculadas - Dados Biográficos - Residência - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/residencia/editar/',
         views_ccs.ccs_dados_biograficos_residencia_editar,
         name='ccs_dados_biograficos_residencia_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Contactos
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/contactos/',
         views_ccs.ccs_dados_biograficos_contactos, name='ccs_dados_biograficos_contactos'),
    # Pessoas Vinculadas - Dados Biográficos - Contactos - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/contactos/editar/',
         views_ccs.ccs_dados_biograficos_contactos_editar,
         name='ccs_dados_biograficos_contactos_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Outros Dados
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/outros_dados/',
         views_ccs.ccs_dados_biograficos_outros_dados, name='ccs_dados_biograficos_outros_dados'),
    # Pessoas Vinculadas - Dados Biográficos - Outros Dados - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/outros_dados/editar/',
         views_ccs.ccs_dados_biograficos_outros_dados_editar,
         name='ccs_dados_biograficos_outros_dados_editar'),

    # Pessoas Vinculadas - Colocacao - Geral
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/colocacao/geral/',
         views_ccs.ccs_colocacao_geral, name='ccs_colocacao_geral'),
    # Pessoas Vinculadas - Colocacao - Geral - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/colocacao/geral/editar/',
         views_ccs.ccs_colocacao_geral_editar, name='ccs_colocacao_geral_editar'),

    # Pessoas Vinculadas - Colocacao - GMP ou AGPS
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/colocacao/gmp_agps/',
         views_ccs.ccs_colocacao_gmp_agps, name='ccs_colocacao_gmp_agps'),
    # Pessoas Vinculadas - Colocacao - Geral - GMP ou AGPS - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/colocacao/gmp_agps/editar/',
         views_ccs.ccs_colocacao_gmp_agps_editar, name='ccs_colocacao_gmp_agps_editar'),

    # Pessoas Vinculadas - Carreira - Geral
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/geral/',
         views_ccs.ccs_carreira_geral, name='ccs_carreira_geral'),
    # Pessoas Vinculadas - Carreira - Geral - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/geral/editar/',
         views_ccs.ccs_carreira_geral_editar, name='ccs_carreira_geral_editar'),

    # Pessoas Vinculadas - Carreira - Qualificação
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/qualificacao/',
         views_ccs.ccs_carreira_qualificacao, name='ccs_carreira_qualificacao'),
    # Pessoas Vinculadas - Carreira - Qualificação - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/qualificacao/editar/',
         views_ccs.ccs_carreira_qualificacao_editar, name='ccs_carreira_qualificacao_editar'),

    # Pessoas Vinculadas - Carreira - Cursos
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/',
         views_ccs.ccs_carreira_cursos, name='ccs_carreira_cursos'),
    # Pessoas Vinculadas - Carreira - Cursos - Adicionar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/adicionar/',
         views_ccs.ccs_carreira_cursos_adicionar, name='ccs_carreira_cursos_adicionar'),
    # Pessoas Vinculadas - Carreira - Cursos - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/<int:pkk>/editar/',
         views_ccs.ccs_carreira_cursos_editar, name='ccs_carreira_cursos_editar'),
    # Pessoas Vinculadas - Carreira - Cursos - Apagar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/<int:pkk>/apagar/',
         views_ccs.ccs_carreira_cursos_apagar, name='ccs_carreira_cursos_apagar'),

    # Pessoas Vinculadas - Carreira - Certificações
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/certificacoes/',
         views_ccs.ccs_carreira_certificacoes, name='ccs_carreira_certificacoes'),
    # Pessoas Vinculadas - Carreira - Certificações - Adicionar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/certificacoes/adicionar/',
         views_ccs.ccs_carreira_certificacoes_adicionar, name='ccs_carreira_certificacoes_adicionar'),
    # Pessoas Vinculadas - Carreira - Certificações - Editar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/certificacoes/<int:pkk>/editar/',
         views_ccs.ccs_carreira_certificacoes_editar, name='ccs_carreira_certificacoes_editar'),
    # Pessoas Vinculadas - Carreira - Certificações - Apagar
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/certificacoes/<int:pkk>/apagar/',
         views_ccs.ccs_carreira_certificacoes_apagar, name='ccs_carreira_certificacoes_apagar'),

    # Pessoas Vinculadas - Carreira - Justiça e Disciplina
    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/',
         views_ccs.ccs_carreira_justica_disciplina, name='ccs_carreira_justica_disciplina'),

    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/adicionar/',
         views_ccs.ccs_carreira_jd_louvores_adicionar, name='ccs_carreira_jd_louvores_adicionar'),

    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/<int:pkk>/editar/',
         views_ccs.ccs_carreira_jd_louvores_editar, name='ccs_carreira_jd_louvores_editar'),

    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/<int:pkk>/apagar/',
         views_ccs.ccs_carreira_jd_louvores_apagar, name='ccs_carreira_jd_louvores_apagar'),

    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/adicionar/',
         views_ccs.ccs_carreira_jd_condecoracoes_adicionar, name='ccs_carreira_jd_condecoracoes_adicionar'),

    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/<int:pkk>/editar/',
         views_ccs.ccs_carreira_jd_condecoracoes_editar, name='ccs_carreira_jd_condecoracoes_editar'),

    path('ccs/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/<int:pkk>/apagar/',
         views_ccs.ccs_carreira_jd_condecoracoes_apagar, name='ccs_carreira_jd_condecoracoes_apagar'),

    path('ccs/secretaria/controlo/justica_disciplina/', views_ccs.ccs_secretaria_controlo_justica_disciplina_condecoracoes_louvores, name='ccs_secretaria_controlo_justica_disciplina_condecoracoes_louvores'),

    # Secretaria - Gestão de Efetivos
    path('ccs/secretaria/gestao_efetivos/', views_ccs.ccs_secretaria_gestao_efetivos,
         name='ccs_secretaria_gestao_efetivos'),

    # PREVISÃO DO EFETIVO

    # PRESENTES

    # Secretaria - Gestão de Efetivos - Presentes
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes,
         name='ccs_secretaria_previsao_efetivo_presentes'),

    # Secretaria - Gestão de Efetivos - Presentes - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/oficiais/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_oficiais,
         name='ccs_secretaria_previsao_efetivo_presentes_oficiais'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/oficiais/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_oficiais_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_oficiais_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/oficiais/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_oficiais_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_oficiais_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/sargentos/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_sargentos,
         name='ccs_secretaria_previsao_efetivo_presentes_sargentos'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/sargentos/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_sargentos_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_sargentos_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/sargentos/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_sargentos_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_sargentos_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/pracas/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_pracas,
         name='ccs_secretaria_previsao_efetivo_presentes_pracas'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/pracas/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_pracas_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_pracas_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/pracas/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_pracas_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_pracas_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/civis/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_civis,
         name='ccs_secretaria_previsao_efetivo_presentes_civis'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/civis/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_civis_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_civis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/civis/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_civis_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_civis_nao_organico'),

    # AUSENTES

    # Secretaria - Gestão de Efetivos - Ausentes
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes,
         name='ccs_secretaria_previsao_efetivo_ausentes'),

    # Secretaria - Gestão de Efetivos - Ausentes - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_nao_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_nao_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Oficiais
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/oficiais/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_oficiais,
         name='ccs_secretaria_previsao_efetivo_ausentes_oficiais'),

    # Secretaria - Gestão de Efetivos - Ausentes - Oficiais - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/oficiais/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_oficiais_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_oficiais_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Oficiais - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/oficiais/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_oficiais_nao_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_oficiais_nao_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Sargentos
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/sargentos/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_sargentos,
         name='ccs_secretaria_previsao_efetivo_ausentes_sargentos'),

    # Secretaria - Gestão de Efetivos - Ausentes - Sargentos - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/sargentos/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_sargentos_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_sargentos_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Sargentos - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/sargentos/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_sargentos_nao_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_sargentos_nao_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Praças
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/pracas/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_pracas,
         name='ccs_secretaria_previsao_efetivo_ausentes_pracas'),

    # Secretaria - Gestão de Efetivos - Ausentes - Praças - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/pracas/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_pracas_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_pracas_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Praças - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/pracas/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_pracas_nao_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_pracas_nao_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Civis
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/civis/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_civis,
         name='ccs_secretaria_previsao_efetivo_ausentes_civis'),

    # Secretaria - Gestão de Efetivos - Ausentes - Civis - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/civis/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_civis_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_civis_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Civis - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/civis/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_ausentes_civis_nao_organico,
         name='ccs_secretaria_previsao_efetivo_ausentes_civis_nao_organico'),

    # PRESENTES INDISPONÍVEIS

    # Secretaria - Gestão de Efetivos - Presentes
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis'),

    # Secretaria - Gestão de Efetivos - Presentes - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/oficiais/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/oficiais/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/oficiais/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/sargentos/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/sargentos/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Não Orgânico
    path(
        'ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/sargentos/nao_organico/',
        views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_nao_organico,
        name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/pracas/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_pracas,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_pracas'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/pracas/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/pracas/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/civis/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_civis,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_civis'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/civis/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_civis_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_civis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/civis/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_indisponiveis_civis_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_indisponiveis_civis_nao_organico'),

    # PRESENTES DISPONÍVEIS

    # Secretaria - Gestão de Efetivos - Presentes - Disponíveis
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis'),

    # Secretaria - Gestão de Efetivos - Presentes - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/oficiais/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_oficiais,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_oficiais'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/oficiais/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/oficiais/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/sargentos/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_sargentos,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_sargentos'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/sargentos/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Não Orgânico
    path(
        'ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/sargentos/nao_organico/',
        views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_nao_organico,
        name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/pracas/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_pracas,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_pracas'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/pracas/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_pracas_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_pracas_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/pracas/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_pracas_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_pracas_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/civis/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_civis,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_civis'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/civis/organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_civis_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_civis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Não Orgânico
    path('ccs/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/civis/nao_organico/',
         views_ccs_previsao_efetivo.ccs_secretaria_previsao_efetivo_presentes_disponiveis_civis_nao_organico,
         name='ccs_secretaria_previsao_efetivo_presentes_disponiveis_civis_nao_organico'),

    # Secretaria - Situações Diárias - Lista
    path('ccs/secretaria/situacoes_diarias/lista/',
         views_ccs.ccs_situacoes_diarias_lista,
         name='ccs_situacoes_diarias_lista'),

    # Secretaria - Situações Diárias - Mapa Diário
    path('ccs/secretaria/situacoes_diarias/mapa_diario/',
         views_ccs_mapa_diario.ccs_situacoes_diarias_mapa_diario,
         name='ccs_situacoes_diarias_mapa_diario'),

    # Secretaria - Situações Diárias - Mapa Diário Manual
    path('ccs/secretaria/situacoes_diarias/mapa_diario/manual/',
         views_ccs_mapa_diario.ccs_situacoes_diarias_mapa_diario_manual,
         name='ccs_situacoes_diarias_mapa_diario_manual'),

    # Secretaria - Situações Diárias - Mapa Diário - Anexo Extra
    path('ccs/secretaria/situacoes_diarias/mapa_diario/folha_extra/',
         views_ccs_mapa_diario.ccs_situacoes_diarias_mapa_diario_folha_extra,
         name='ccs_situacoes_diarias_mapa_diario_folha_extra'),

    # Secretaria - Situações Diárias - Autorizar/Verificar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/<int:pkk>/autorizar_verificar/',
         views_ccs.ccs_situacoes_diarias_autorizar_verificar,
         name='ccs_situacoes_diarias_autorizar_verificar'),

    # Secretaria - Situações Diárias - Editar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/<int:pkk>/editar/',
         views_ccs.ccs_situacoes_diarias_editar,
         name='ccs_situacoes_diarias_editar'),

    # Secretaria - Situações Diárias - Apagar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/<int:pkk>/apagar/',
         views_ccs.ccs_situacoes_diarias_apagar,
         name='ccs_situacoes_diarias_apagar'),

    # SERVIÇOS

    # Secretaria - Situação Diária - Serviço - Externo - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/servico/externo/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_servico_externo,
         name='ccs_situacoes_diarias_individual_servico_externo'),

    # Secretaria - Situação Diária - Serviço - Interno - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/servico/interno/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_servico_interno,
         name='ccs_situacoes_diarias_individual_servico_interno'),

    # LICENÇAS

    # Secretaria - Situação Diária - Licença - Para Férias - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/para_ferias/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_licenca_para_ferias_adicionar,
         name='ccs_situacoes_diarias_individual_licenca_para_ferias_adicionar'),

    # Secretaria - Situação Diária - Licença - Para Férias - Civis - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/para_ferias/civis/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_licenca_para_ferias_civis_adicionar,
         name='ccs_situacoes_diarias_individual_licenca_para_ferias_civis_adicionar'),

    # Secretaria - Situação Diária - Licença - Por Mérito (Com Dispensa de Serviços) - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/por_merito_com_dispensa/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_por_merito_com_dispensa_adicionar,
         name='ccs_situacoes_diarias_licenca_por_merito_com_dispensa_adicionar'),

    # Secretaria - Situação Diária - Licença - Por Mérito (Sem Dispensa de Serviços) - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/por_merito_sem_dispensa/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_por_merito_sem_dispensa_adicionar,
         name='ccs_situacoes_diarias_licenca_por_merito_sem_dispensa_adicionar'),

    # Secretaria - Situação Diária - Licença - JHI - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/de_junta_medica/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_junta_medica_jhi,
         name='ccs_situacoes_diarias_licenca_junta_medica_jhi'),

    # Secretaria - Situações Diárias - Falecimento de Familiar - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/por_casamento/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_casamento,
         name='ccs_situacoes_diarias_licenca_casamento'),

    # Secretaria - Situações Diárias - Casamento - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/falecimento_familiar/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_falecimento_familiar,
         name='ccs_situacoes_diarias_licenca_falecimento_familiar'),

    # Secretaria - Situações Diárias - Registada - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/registada/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_registada,
         name='ccs_situacoes_diarias_licenca_registada'),

    # Secretaria - Situações Diárias - Por Proteção na Parentalidade - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/protecao_parentalidade/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_protecao_parentalidade,
         name='ccs_situacoes_diarias_licenca_protecao_parentalidade'),

    # Secretaria - Situações Diárias - Motivo de Transferência - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/motivo_transferencia/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_motivo_transferencia,
         name='ccs_situacoes_diarias_licenca_motivo_transferencia'),

    # Secretaria - Situações Diárias - Para Estudos - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/para_estudos/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_para_estudos,
         name='ccs_situacoes_diarias_licenca_para_estudos'),

    # Secretaria - Situações Diárias - Especial - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/especial/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_especial,
         name='ccs_situacoes_diarias_licenca_especial'),

    # Secretaria - Situações Diárias - Ilimitada - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/ilimitada/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_ilimitada,
         name='ccs_situacoes_diarias_licenca_ilimitada'),

    # Secretaria - Situações Diárias - Outras - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licenca/outras/adicionar/',
         views_ccs.ccs_situacoes_diarias_licenca_outras,
         name='ccs_situacoes_diarias_licenca_outras'),

    # DISPENSAS

    # Secretaria - Situações Diárias - Dispensa - Com Dispensa de Serviços - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/dispensa/com_dispensa_servicos/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_dispensa_com,
         name='ccs_situacoes_diarias_individual_dispensa_com'),

    # Secretaria - Situações Diárias - Dispensa - Sem Dispensa de Serviços - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/dispensa/sem_dispensa_servicos/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_dispensa_sem,
         name='ccs_situacoes_diarias_individual_dispensa_sem'),

    # GUIA DE MARCHA

    # Secretaria - Situações Diárias - Guia de Marcha - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/guia_marcha/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_guia_marcha,
         name='ccs_situacoes_diarias_individual_guia_marcha'),

    # DILIGÊNCIA

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/diligencia/outras/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_diligencia_outras,
         name='ccs_situacoes_diarias_individual_diligencia_outras'),

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/diligencia/fnd/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_diligencia_fnd,
         name='ccs_situacoes_diarias_individual_diligencia_fnd'),

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/diligencia/curso_estagio/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_diligencia_curso_estagio,
         name='ccs_situacoes_diarias_individual_diligencia_curso_estagio'),

    # CURSO/ESTÁGIO

    # Secretaria - Situações Diárias - Curso/Estágio Externo - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/curso_estagio/externo/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_curso_estagio_externo,
         name='ccs_situacoes_diarias_individual_curso_estagio_externo'),

    # Secretaria - Situações Diárias - Curso/Estágio Interno - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/curso_estagio/interno/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_curso_estagio_interno,
         name='ccs_situacoes_diarias_individual_curso_estagio_interno'),

    # CONSULTA EXTERNA

    # Secretaria - Situações Diárias - Consulta - Externa - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/consulta_externa/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_consulta_externa,
         name='ccs_situacoes_diarias_individual_consulta_externa'),

    # CONVALESCENÇA

    # Secretaria - Situações Diárias - Convalescença Externo - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/convalescenca/domicilio/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_convalescenca_domicilio,
         name='ccs_situacoes_diarias_individual_convalescenca_domicilio'),

    # Secretaria - Situações Diárias - Convalescença Unidade - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/convalescenca/unidade/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_convalescenca_unidade,
         name='ccs_situacoes_diarias_individual_convalescenca_unidade'),

    # CIT

    # Secretaria - Situações Diárias - CIT - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/cit/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_cit,
         name='ccs_situacoes_diarias_individual_cit'),

    # CIT - Civis

    # Secretaria - Situações Diárias - CIT - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/cit/civis/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_cit_civis,
         name='ccs_situacoes_diarias_individual_cit_civis'),

    # BAIXA HOSPITALAR

    # Secretaria - Situações Diárias - Baixa Hospitalar - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/baixa_hospitalar/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_baixa_hospitalar,
         name='ccs_situacoes_diarias_individual_baixa_hospitalar'),

    # AUSENCIA S/L

    # Secretaria - Situações Diárias - Ausência S/L - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/ausencia_sl/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_ausente_sem_licenca,
         name='ccs_situacoes_diarias_individual_ausente_sem_licenca'),

    # PRESO/DETIDO

    # Secretaria - Situações Diárias - Preso/Detido - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/preso_detido/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_preso_detido,
         name='ccs_situacoes_diarias_individual_preso_detido'),

    # FALTAS (CIVIS)

    # Secretaria - Situações Diárias - Faltas (Civis) - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/faltas_civis/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_faltas_civis,
         name='ccs_situacoes_diarias_individual_faltas_civis'),

    # LICENÇAS

    # Secretaria - Situações Diárias - Passaporte de Licença Manual
    path('ccs/secretaria/situacoes_diarias/passaporte_licenca_manual/',
         views_ccs.ccs_situacoes_diarias_passaporte_licenca_manual,
         name='ccs_situacoes_diarias_passaporte_licenca_manual'),

    # Secretaria - Situações Diárias - Autorizar/Verificar - Passaporte de Licença
    path('ccs/secretaria/<int:pk>/situacoes_diarias/<int:pkk>/autorizar_verificar/passaporte_licenca/',
         views_ccs.ccs_situacoes_diarias_licenca_passaporte,
         name='ccs_situacoes_diarias_licenca_passaporte'),

    # Secretaria - Situações Diárias - Individual - Autorizar/Verificar - Passaporte de Licença
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/autorizar_verificar/passaporte_licenca/',
         views_ccs.ccs_situacoes_diarias_individual_licenca_passaporte,
         name='ccs_situacoes_diarias_individual_licenca_passaporte'),

    # LICENÇAS QUE COMEÇAM DENTRO DE 10 DIAS

    # Secretaria - Situações Diárias - Proximas Licenças - Lista
    path('ccs/secretaria/situacoes_diarias/licencas/proximas_licencas/',
         views_ccs.ccs_situacoes_diarias_proximas_licencas_lista,
         name='ccs_situacoes_diarias_proximas_licencas_lista'),

    # Secretaria - Situações Diárias - Proximas Licenças - Autorização/Verificação
    path('ccs/secretaria/<int:pk>/situacoes_diarias/licencas/<int:pkk>/proximas_licencas/autorizar_verificar/',
         views_ccs.ccs_situacoes_diarias_proximas_licencas_autorizar_verificar,
         name='ccs_situacoes_diarias_proximas_licencas_autorizar_verificar'),

    # LANÇAMENTO EM ORDEM DE SERVIÇO

    # INÍCIO

    # Secretaria - Situações Diárias - Lançamento em OS - Início
    path('ccs/secretaria/situacoes_diarias/licencas/lancamento_os/inicio/lista/',
         views_ccs.ccs_situacoes_diarias_lancamento_os_inicio_lista,
         name='ccs_situacoes_diarias_lancamento_os_inicio_lista'),

    # Secretaria - Situações Diárias - Lançamento em OS - Início - Autorização/Verificação
    path('ccs/secretaria/<int:pk>/situacoes_diarias/licencas/<int:pkk>/lancamento_os/inicio/autorizar_verificar/',
         views_ccs.ccs_situacoes_diarias_lancamento_os_inicio_autorizar_verificar,
         name='ccs_situacoes_diarias_lancamento_os_inicio_autorizar_verificar'),

    # APRESENTAÇÃO

    # Secretaria - Situações Diárias - Lançamento em OS - Apresentação
    path('ccs/secretaria/situacoes_diarias/licencas/lancamento_os/apresentacao/lista/',
         views_ccs.ccs_situacoes_diarias_lancamento_os_apresentacao_lista,
         name='ccs_situacoes_diarias_lancamento_os_apresentacao_lista'),

    # Secretaria - Situações Diárias - Lançamento em OS - Apresentação - Autorização/Verificação
    path(
        'ccs/secretaria/<int:pk>/situacoes_diarias/licencas/<int:pkk>/lancamento_os/apresentacao/autorizar_verificar/',
        views_ccs.ccs_situacoes_diarias_lancamento_os_apresentacao_autorizar_verificar,
        name='ccs_situacoes_diarias_lancamento_os_apresentacao_autorizar_verificar'),

    # SITUAÇÕES DIÁRIAS INDIVIDUAIS

    # Secretaria - Situações Diárias - Individual - Lista
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/lista/',
         views_ccs.ccs_situacoes_diarias_individual_lista,
         name='ccs_situacoes_diarias_individual_lista'),

    # Secretaria - Situações Diárias - Individual - Lista Global
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/lista/global/',
         views_ccs.ccs_situacoes_diarias_individual_lista_global,
         name='ccs_situacoes_diarias_individual_lista_global'),

    # Secretaria - Situações Diárias - Individual - Licenças Anuladas
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/licencas_anuladas/',
         views_ccs.ccs_situacoes_diarias_individual_lista_licencas_anuladas,
         name='ccs_situacoes_diarias_individual_lista_licencas_anuladas'),

    # Secretaria - Situações Diárias - Individual - Autorização/Verificação
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/autorizar_verificar/',
         views_ccs.ccs_situacoes_diarias_individual_autorizar_verificar,
         name='ccs_situacoes_diarias_individual_autorizar_verificar'),

    # Secretaria - Situações Diárias - Individual - Editar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/editar/',
         views_ccs.ccs_situacoes_diarias_individual_editar,
         name='ccs_situacoes_diarias_individual_editar'),

    # Secretaria - Pessoas Vinculadas - Situação Diária - Individual - Apagar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/apagar/',
         views_ccs.ccs_situacoes_diarias_individual_apagar,
         name='ccs_situacoes_diarias_individual_apagar'),

    # GESTÃO

    # COLETIVO - GESTÃO - LICENÇA PARA FÉRIAS

    # Secretaria - Situação Diária - Gestão Férias - Indicações
    path('ccs/secretaria/situacoes_diarias/gestao_ferias/indicacoes/',
         views_ccs_gestao_ferias.ccs_situacoes_diarias_gestao_ferias_indicacoes,
         name='ccs_situacoes_diarias_gestao_ferias_indicacoes'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Adicionar
    path('ccs/secretaria/situacoes_diarias/gestao_ferias/indicacoes/adicionar/',
         views_ccs_gestao_ferias.ccs_situacoes_diarias_gestao_ferias_indicacoes_adicionar,
         name='ccs_situacoes_diarias_gestao_ferias_indicacoes_adicionar'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Editar
    path('ccs/secretaria/situacoes_diarias/gestao_ferias/indicacoes/<int:pk>/editar/',
         views_ccs_gestao_ferias.ccs_situacoes_diarias_gestao_ferias_indicacoes_editar,
         name='ccs_situacoes_diarias_gestao_ferias_indicacoes_editar'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Apagar
    path('ccs/secretaria/situacoes_diarias/gestao_ferias/indicacoes/<int:pk>/apagar/',
         views_ccs_gestao_ferias.ccs_situacoes_diarias_gestao_ferias_indicacoes_apagar,
         name='ccs_situacoes_diarias_gestao_ferias_indicacoes_apagar'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo
    path('ccs/secretaria/situacoes_diarias/gestao_ferias/resumo/',
         views_ccs_gestao_ferias.ccs_situacoes_diarias_gestao_ferias_resumo,
         name='ccs_situacoes_diarias_gestao_ferias_resumo'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo - Global - Imprimir
    path('ccs/secretaria/situacoes_diarias/gestao_ferias/resumo/imprimir/',
         views_ccs_gestao_ferias.ccs_situacoes_diarias_gestao_ferias_resumo_imprimir,
         name='ccs_situacoes_diarias_gestao_ferias_resumo_imprimir'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo - Global - Imprimir Férias Gozadas
    path('ccs/secretaria/situacoes_diarias/gestao_ferias/resumo/imprimir/gozadas/',
         views_ccs_gestao_ferias.ccs_situacoes_diarias_gestao_ferias_resumo_imprimir_gozadas,
         name='ccs_situacoes_diarias_gestao_ferias_resumo_imprimir_gozadas'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo - Global - Imprimir Férias Não Gozadas
    path('ccs/secretaria/situacoes_diarias/gestao_ferias/resumo/imprimir/nao_gozadas/',
         views_ccs_gestao_ferias.ccs_situacoes_diarias_gestao_ferias_resumo_imprimir_nao_gozadas,
         name='ccs_situacoes_diarias_gestao_ferias_resumo_imprimir_nao_gozadas'),

    # INDIVIDUAL - GESTÃO - LICENÇA PARA FÉRIAS

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/',
         views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias,
         name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Adicionar
    path(
        'ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/adicionar/',
        views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar,
        name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Editar
    path(
        'ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/<int:pkk>/editar/',
        views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_editar,
        name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Apagar
    path(
        'ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/<int:pkk>/apagar/',
        views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_apagar,
        name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_apagar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_adicionar,
         name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Civis - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/civis/adicionar/',
         views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_civis_adicionar,
         name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_civis_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Autorizar/Verificar
    path(
        'ccs/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/autorizar_verificar/',
        views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_autorizar_verificar,
        name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Editar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/editar/',
         views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_editar,
         name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Apagar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/apagar/',
         views_ccs.ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_apagar,
         name='ccs_situacoes_diarias_individual_gestao_licenca_para_ferias_apagar'),

    # ALIMENTAÇÃO  DA SUBUNIDADE

    # Alimentação
    path('ccs/secretaria/alimentacao/',
         views_ccs_alimentacao.ccs_secretaria_alimentacao,
         name='ccs_secretaria_alimentacao'),

    # Alimentação a Dinheiro - Lista
    path('ccs/secretaria/alimentacao/a_dinheiro/',
         views_ccs_alimentacao.ccs_alimentacao_dinheiro_lista,
         name='ccs_alimentacao_dinheiro_lista'),

    # Alimentação a Dinheiro - Editar
    path('ccs/secretaria/<int:pk>/alimentacao/a_dinheiro/editar/',
         views_ccs_alimentacao.ccs_alimentacao_dinheiro_editar,
         name='ccs_alimentacao_dinheiro_editar'),

    # Alimentação - Controlo de Marcações - Semanas - Lista
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/lista/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas,
         name='ccs_secretaria_controlo_marcacoes_semanas'),

    # Alimentação - Controlo de Marcações - Semanas - Lista Global
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/lista/global/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas_global,
         name='ccs_secretaria_controlo_marcacoes_semanas_global'),

    # Alimentação - Marcações Semanais - Dia 1
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_um/lista/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas_dia_um,
         name='ccs_secretaria_controlo_marcacoes_semanas_dia_um'),

    # Alimentação - Marcações Semanais - Dia 2
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_dois/lista/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas_dia_dois,
         name='ccs_secretaria_controlo_marcacoes_semanas_dia_dois'),

    # Alimentação - Marcações Semanais - Dia 3
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_tres/lista/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas_dia_tres,
         name='ccs_secretaria_controlo_marcacoes_semanas_dia_tres'),

    # Alimentação - Marcações Semanais - Dia 4
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_quatro/lista/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas_dia_quatro,
         name='ccs_secretaria_controlo_marcacoes_semanas_dia_quatro'),

    # Alimentação - Marcações Semanais - Dia 2
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_cinco/lista/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas_dia_cinco,
         name='ccs_secretaria_controlo_marcacoes_semanas_dia_cinco'),

    # Alimentação - Marcações Semanais - Dia 2
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_seis/lista/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas_dia_seis,
         name='ccs_secretaria_controlo_marcacoes_semanas_dia_seis'),

    # Alimentação - Marcações Semanais - Dia 2
    path('ccs/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_sete/lista/',
         views_ccs_alimentacao.ccs_secretaria_controlo_marcacoes_semanas_dia_sete,
         name='ccs_secretaria_controlo_marcacoes_semanas_dia_sete'),

    # ALIMENTAÇÃO INDIVIDUAL - SUBUNIDADE

    # Alimentação - Controlo Semanal
    path('ccs/secretaria/<int:pkkk>/alimentacao/controlo_semanal/',
         views_ccs_alimentacao.ccs_alimentacao_controlo_semanal,
         name='ccs_alimentacao_controlo_semanal'),

    # Alimentação - Controlo Semanal - Global
    path('ccs/secretaria/<int:pkkk>/alimentacao/controlo_semanal/global/',
         views_ccs_alimentacao.ccs_alimentacao_controlo_semanal_global,
         name='ccs_alimentacao_controlo_semanal_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('ccs/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/marcacao/',
         views_ccs_alimentacao.ccs_alimentacao_controlo_semanal_marcacao,
         name='ccs_alimentacao_controlo_semanal_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('ccs/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/marcacao/<int:pkk>/editar/',
         views_ccs_alimentacao.ccs_alimentacao_controlo_semanal_marcacao_editar,
         name='ccs_alimentacao_controlo_semanal_marcacao_editar'),

    path('ccs/secretaria/alimentacao/cartoes/imprimir/',
         views_ccs_alimentacao.ccs_alimentacao_cartoes,
         name='ccs_alimentacao_cartoes'),

    # ALIMENTAÇÃO COLETIVO - SUBUNIDADE

    # Alimentação - Controlo Semanal
    path('ccs/secretaria/<int:pkkk>/alimentacao/controlo_semanal/coletivo/',
         views_ccs_alimentacao.ccs_alimentacao_controlo_semanal_coletivo,
         name='ccs_alimentacao_controlo_semanal_coletivo'),

    # Alimentação - Controlo Semanal - Global
    path('ccs/secretaria/<int:pkkk>/alimentacao/controlo_semanal/coletivo/global/',
         views_ccs_alimentacao.ccs_alimentacao_controlo_semanal_coletivo_global,
         name='ccs_alimentacao_controlo_semanal_coletivo_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('ccs/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/coletivo/marcacao/',
         views_ccs_alimentacao.ccs_alimentacao_controlo_semanal_coletivo_marcacao,
         name='ccs_alimentacao_controlo_semanal_coletivo_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('ccs/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/coletivo/marcacao/<int:pkk>/editar/',
         views_ccs_alimentacao.ccs_alimentacao_controlo_semanal_coletivo_marcacao_editar,
         name='ccs_alimentacao_controlo_semanal_coletivo_marcacao_editar'),

    # GESTÃO DE DIAS DE MÉRITO/DISPENSA

    # COLETIVO

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Lista
    path('ccs/secretaria/situacoes_diarias/gestao/merito_dispensa/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_lista,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_lista'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Lista Global
    path('ccs/secretaria/situacoes_diarias/gestao/merito_dispensa/global/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_lista_global,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_lista_global'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Editar
    path('ccs/secretaria/situacoes_diarias/gestao/<int:pk>/merito_dispensa/editar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_editar,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_editar'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Apagar
    path('ccs/secretaria/situacoes_diarias/gestao/<int:pk>/merito_dispensa/apagar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_apagar,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_apagar'),

    # INDIVIDUAL

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Lista
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_individual,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_individual'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Lista Global
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/global/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_individual_global,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_individual_global'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/adicionar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_individual_adicionar,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_individual_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Editar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_dispensa/editar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_individual_editar,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_individual_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Apagar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_dispensa/apagar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_dispensa_individual_apagar,
         name='ccs_pessoas_vinculadas_gestao_merito_dispensa_individual_apagar'),

    # MÉRITO

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_individual_verificacao,
         name='ccs_pessoas_vinculadas_gestao_merito_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/adicionar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_individual_verificacao_adicionar,
         name='ccs_pessoas_vinculadas_gestao_merito_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Autorizar/Verificar
    path(
        'ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/autorizar_verificar/',
        views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_verificar,
        name='ccs_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Editar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/editar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_individual_verificacao_editar,
         name='ccs_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Apagar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/apagar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_individual_verificacao_apagar,
         name='ccs_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_apagar'),

    # MÉRITO - FND

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao,
         name='ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/adicionar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_adicionar,
         name='ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Autorizar/Verificar
    path(
        'ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/autorizar_verificar/',
        views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_verificar,
        name='ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Editar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/editar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_editar,
         name='ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Apagar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/apagar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_apagar,
         name='ccs_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_apagar'),

    # DISPENSA

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao,
         name='ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Adicionar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/adicionar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao_adicionar,
         name='ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Autorizar/Verificar
    path(
        'ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/autorizar_verificar/',
        views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_verificar,
        name='ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Editar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/editar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao_editar,
         name='ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Apagar
    path('ccs/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/apagar/',
         views_ccs_gestao_dias_merito_dispensa.ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao_apagar,
         name='ccs_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_apagar'),

    # PROVAS DE APTIDÃO FISICA

    # EFM - PAFs - Lista - Ano Atual
    path('ccs/secretaria/gestao_efetivos/paf/', views_ccs_gestao_paf.ccs_secretaria_gestao_paf,
         name='ccs_secretaria_gestao_paf'),

    # EFM - PAFs - Individual - Adicionar
    path('ccs/secretaria/gestao_efetivos/paf/<int:pk>/adicionar/',
         views_ccs_gestao_paf.ccs_secretaria_gestao_paf_individual_adicionar,
         name='ccs_secretaria_gestao_paf_individual_adicionar'),

    # EFM - PAFs - Individual - Editar
    path('ccs/secretaria/gestao_efetivos/paf/<int:pkk>/individual/<int:pk>/editar/',
         views_ccs_gestao_paf.ccs_secretaria_gestao_paf_individual_editar,
         name='ccs_secretaria_gestao_paf_individual_editar'),

    # GESTÃO CONTRATUAL

    path('ccs/secretaria/gestao_efetivos/gestao_contratual/lista/',
         views_ccs_gestao_contratual.ccs_gestao_contratual_lista,
         name='ccs_gestao_contratual_lista'),

    path('ccs/secretaria/gestao_efetivos/gestao_contratual/imprimir/',
         views_ccs_gestao_contratual.ccs_gestao_contratual_imprimir,
         name='ccs_gestao_contratual_imprimir'),

    path('ccs/secretaria/gestao_efetivos/gestao_contratual/<int:pk>/editar/',
         views_ccs_gestao_contratual.ccs_gestao_contratual_individual_editar,
         name='ccs_gestao_contratual_individual_editar'),

    path('ccs/secretaria/gestao_efetivos/gestao_contratual/<int:pk>/modelo_16/',
         views_ccs_gestao_contratual.ccs_gestao_contratual_individual_modelo_16,
         name='ccs_gestao_contratual_individual_modelo_16'),

    path('ccs/secretaria/gestao_efetivos/gestao_contratual/<int:pk>/req/',
         views_ccs_gestao_contratual.ccs_gestao_contratual_individual_requerimento,
         name='ccs_gestao_contratual_individual_requerimento'),

    # GESTÃO CONTRATUAL (NOVO)

    path(
        'ccs/secretaria/gestao_efetivos/gestao_contratual/',
        views_ccs_gestao_contratual.ccs_gestao_contratual,
        name='ccs_gestao_contratual'
    ),

    path(
        'ccs/secretaria/gestao_efetivos/gestao_contratual/individual/',
        views_ccs_gestao_contratual.ccs_gestao_contratual_individual,
        name='ccs_gestao_contratual_individual'
    ),

    # ALIMENTAÇÃO - PEDIDO

    path('ccs/secretaria/alimentacao/pedido/',
         views_ccs_alimentacao.ccs_alimentacao_pedido,
         name='ccs_alimentacao_pedido'),

    # PESQUISAS

    path('ccs/secretaria/pesquisas/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas,
         name='ccs_secretaria_pesquisas'),

    path('ccs/secretaria/pesquisas/moradas/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_moradas,
         name='ccs_secretaria_pesquisas_moradas'),

    path('ccs/secretaria/pesquisas/contactos/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_contactos,
         name='ccs_secretaria_pesquisas_contactos'),

    # LISTAGENS

    path('ccs/secretaria/pesquisas/moradas/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_moradas_imprimir,
         name='ccs_secretaria_pesquisas_moradas_imprimir'),

    path('ccs/secretaria/pesquisas/contactos/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_contactos_imprimir,
         name='ccs_secretaria_pesquisas_contactos_imprimir'),

    path('ccs/secretaria/pesquisas/pessoas_vinculadas/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_pessoas_vinculadas_imprimir,
         name='ccs_secretaria_pesquisas_pessoas_vinculadas_imprimir'),

    path('ccs/secretaria/pesquisas/gmp_agps/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_gmp_agps_imprimir,
         name='ccs_secretaria_pesquisas_gmp_agps_imprimir'),

    path('ccs/secretaria/pesquisas/impedimentos/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_impedimentos_imprimir,
         name='ccs_secretaria_pesquisas_impedimentos_imprimir'),

    path('ccs/secretaria/pesquisas/aniversarios/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_aniversarios_imprimir,
         name='ccs_secretaria_pesquisas_aniversarios_imprimir'),

    path('ccs/secretaria/pesquisas/documentos_validades/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_documentos_validades,
         name='ccs_secretaria_pesquisas_documentos_validades'),

    path('ccs/secretaria/pesquisas/cartao_cidadao_validade/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_documentos_cartao_cidadao_validade,
         name='ccs_secretaria_pesquisas_documentos_cartao_cidadao_validade'),

    path('ccs/secretaria/pesquisas/bim_cim_validade/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_documentos_bim_cim_validade,
         name='ccs_secretaria_pesquisas_documentos_bim_cim_validade'),

    path('ccs/secretaria/pesquisas/cartao_adm_validade/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_documentos_adm_validade,
         name='ccs_secretaria_pesquisas_documentos_adm_validade'),

    path('ccs/secretaria/pesquisas/carta_militar_validade/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_documentos_carta_conducao_militar_validade,
         name='ccs_secretaria_pesquisas_documentos_carta_conducao_militar_validade'),

    path('ccs/secretaria/pesquisas/carta_civil_validade/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_documentos_carta_conducao_civil_validade,
         name='ccs_secretaria_pesquisas_documentos_carta_conducao_civil_validade'),

    # DIVISÃO DA SUBUNIDADE

    # Pelotão de Reabastecimento e Serviços
    path('ccs/prs/', views_ccs_prs.ccs_prs, name='ccs_prs'),

    # Secção de Alimentação
    path('ccs/prs/seccao_alimentacao/', views_ccs_prs_seccao_alimentacao.ccs_prs_secalim, name='ccs_prs_secalim'),

    # Secção de Alimentação - Alimentação
    path('ccs/prs/seccao_alimentacao/alimentacao/', views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alimentacao,
         name='ccs_prs_secalim_alimentacao'),

    # Secção de Alimentação - Alimentação
    path('ccs/prs/seccao_alimentacao/alimentacao/pedido_alimentacao/rtm/imprimir/',
         views_ccs_prs_seccao_alimentacao.rtm_alimentacao_pedido,
         name='rtm_alimentacao_pedido'),

    # Secção de Alimentação - Alimentação - Controlo Semanal
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_semanal/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_semanal,
         name='ccs_prs_secalim_alim_controlo_semanal'),

    # Secção de Alimentação - Alimentação - Controlo Semanal - Global
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_semanal/global/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_semanal_global,
         name='ccs_prs_secalim_alim_controlo_semanal_global'),

    # Secção de Alimentação - Alimentação - Controlo Semanal - Adicionar
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_semanal/adicionar/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_semanal_adicionar,
         name='ccs_prs_secalim_alim_controlo_semanal_adicionar'),

    # Secção de Alimentação - Alimentação - Controlo Semanal - Editar
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_semanal/<int:pk>/editar/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_semanal_editar,
         name='ccs_prs_secalim_alim_controlo_semanal_editar'),

    # Secção de Alimentação - Alimentação - Controlo Semanal - Apagar
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_semanal/<int:pk>/apagar/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_semanal_apagar,
         name='ccs_prs_secalim_alim_controlo_semanal_apagar'),

    # Secção de Alimentação - Alimentação - Controlo de Marcações - Semanas - Lista
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/lista/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas'),

    # Secção de Alimentação - Alimentação - Controlo de Marcações - Semanas - Lista Global
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/lista/global/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas_global,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas_global'),

    # Secção de Alimentação - Marcações Semanais - Dia 1
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_um/lista/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_um,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_um'),

    # Secção de Alimentação - Marcações Semanais - Dia 2
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_dois/lista/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_dois,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_dois'),

    # Secção de Alimentação - Marcações Semanais - Dia 3
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_tres/lista/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_tres,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_tres'),

    # Secção de Alimentação - Marcações Semanais - Dia 4
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_quatro/lista/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_quatro,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_quatro'),

    # Secção de Alimentação - Marcações Semanais - Dia 2
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_cinco/lista/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_cinco,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_cinco'),

    # Secção de Alimentação - Marcações Semanais - Dia 2
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_seis/lista/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_seis,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_seis'),

    # Secção de Alimentação - Marcações Semanais - Dia 2
    path('ccs/prs/seccao_alimentacao/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_sete/lista/',
         views_ccs_prs_seccao_alimentacao.ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_sete,
         name='ccs_prs_secalim_alim_controlo_marcacoes_semanas_dia_sete'),

    path('ccs/secretaria/pesquisas/cartas_conducao/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_cartas_conducao_imprimir,
         name='ccs_secretaria_pesquisas_cartas_conducao_imprimir'),

    path('ccs/secretaria/pesquisas/cartas_conducao/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_cartas_conducao_imprimir,
         name='ccs_secretaria_pesquisas_cartas_conducao_imprimir'),

    path('ccs/secretaria/pesquisas/cursos/imprimir/',
         views_ccs_pesquisas.ccs_secretaria_pesquisas_cursos_imprimir,
         name='ccs_secretaria_pesquisas_cursos_imprimir'),

    # Controlo Faltas Civis

    path('ccs/secretaria/situacoes_diarias/faltas_civis/',
         views_ccs_controlo_faltas_civis.ccs_controlo_faltas_civis,
         name='ccs_controlo_faltas_civis'),

    # Abono Diária

    path('ccs/secretaria/situacoes_diarias/abono_diaria/',
         views_ccs_abono_diaria.ccs_abono_diaria,
         name='ccs_abono_diaria'),

    # Material Atribuído

    path('ccs/secretaria/gestao_efetivos/material_atribuido/',
         views_ccs.ccs_secretaria_material_atribuido,
         name='ccs_secretaria_material_atribuido'),

    path('ccs/secretaria/gestao_efetivos/<int:pk>/material_atribuido/adicionar/',
         views_ccs.ccs_secretaria_material_atribuido_adicionar,
         name='ccs_secretaria_material_atribuido_adicionar'),

    path('ccs/secretaria/gestao_efetivos/<int:pk>/material_atribuido/<int:pkk>/editar/',
         views_ccs.ccs_secretaria_material_atribuido_editar,
         name='ccs_secretaria_material_atribuido_editar'),

    path('ccs/secretaria/gestao_efetivos/<int:pk>/material_atribuido/<int:pkk>/apagar/',
         views_ccs.ccs_secretaria_material_atribuido_apagar,
         name='ccs_secretaria_material_atribuido_apagar'),

    path('ccs/secretaria/gestao_efetivos/cursos_formacoes/',
         views_ccs.ccs_secretaria_controlo_cursos_formacoes, name='ccs_secretaria_controlo_cursos_formacoes'),

    path('ccs/secretaria/gestao_efetivos/cursos_formacoes/oferecimentos/',
         views_ccs.ccs_secretaria_controlo_cursos_formacoes_oferecimentos_lista, name='ccs_secretaria_controlo_cursos_formacoes_oferecimentos_lista'),

    path('ccs/secretaria/gestao_efetivos/cursos_formacoes/oferecimento/individual/<int:pk>/editar/',
         views_ccs.ccs_secretaria_controlo_cursos_formacoes_oferecimento_individual_editar, name='ccs_secretaria_controlo_cursos_formacoes_oferecimento_individual_editar'),

    path('ccs/secretaria/gestao_efetivos/cursos_formacoes/oferecimento/individual/<int:pk>/apagar/',
         views_ccs.ccs_secretaria_controlo_cursos_formacoes_oferecimento_individual_apagar, name='ccs_secretaria_controlo_cursos_formacoes_oferecimento_individual_apagar'),

    path('ccs/secretaria/gestao_efetivos/cursos_formacoes/<int:pk>/pre_requisitos/',
         views_ccs.ccs_secretaria_controlo_cursos_formacoes_pre_requisitos, name='ccs_secretaria_controlo_cursos_formacoes_pre_requisitos'),

    path('ccs/secretaria/gestao_efetivos/cursos_formacoes/<int:pk>/oferecimento/',
         views_ccs.ccs_secretaria_controlo_cursos_formacoes_oferecimento, name='ccs_secretaria_controlo_cursos_formacoes_oferecimento'),

    path('ccs/secretaria/gestao_efetivos/cursos_formacoes/oferecimento/<int:pk>/individual/',
         views_ccs.ccs_secretaria_controlo_cursos_formacoes_oferecimento_individual, name='ccs_secretaria_controlo_cursos_formacoes_oferecimento_individual'),

    path('ccs/secretaria/gestao_efetivos/cursos_formacoes/oferecimento/<int:pk>/individual/mod16/',
         views_ccs.ccs_secretaria_controlo_cursos_formacoes_oferecimento_individual_mod16, name='ccs_secretaria_controlo_cursos_formacoes_oferecimento_individual_mod16'),

    path('ccs/secretaria/gestao/guia_marcha/', views_ccs_guias_marcha.ccs_secretaria_gestao_guia_marcha, name='ccs_secretaria_gestao_guia_marcha'),
    path('ccs/secretaria/gestao/guia_marcha/<int:pk>/imprimir/', views_ccs_guias_marcha.ccs_secretaria_gestao_guia_marcha_imprimir, name='ccs_secretaria_gestao_guia_marcha_imprimir'),
    path('ccs/secretaria/gestao/guia_marcha/<int:pk>/vap/adicionar/', views_ccs_guias_marcha.ccs_secretaria_gestao_guia_marcha_vap_adicionar, name='ccs_secretaria_gestao_guia_marcha_vap_adicionar'),
    path('ccs/secretaria/gestao/guia_marcha/<int:pk>/vap/editar/', views_ccs_guias_marcha.ccs_secretaria_gestao_guia_marcha_vap_editar, name='ccs_secretaria_gestao_guia_marcha_vap_editar'),
    path('ccs/secretaria/gestao/guia_marcha/<int:pk>/vap/apagar/', views_ccs_guias_marcha.ccs_secretaria_gestao_guia_marcha_vap_apagar, name='ccs_secretaria_gestao_guia_marcha_vap_apagar'),
    path('ccs/secretaria/gestao/guia_marcha/<int:pk>/vap/imprimir/', views_ccs_guias_marcha.ccs_secretaria_gestao_guia_marcha_vap_imprimir, name='ccs_secretaria_gestao_guia_marcha_vap_imprimir'),
    path('ccs/secretaria/gestao/guia_marcha/<int:pk>/vap/autorizacao_proprietario/', views_ccs_guias_marcha.ccs_secretaria_gestao_guia_marcha_vap_autorizacao_proprietario, name='ccs_secretaria_gestao_guia_marcha_vap_autorizacao_proprietario'),

    path(
        'ccs/secretaria/controlo/horario_civis/lista/',
        views_ccs_controlo.ccs_controlo_horario_civis_lista,
        name='ccs_controlo_horario_civis_lista'
    ),

    path(
        'ccs/secretaria/controlo/horario_civis/<int:user_id>/adicionar/',
        views_ccs_controlo.ccs_controlo_horario_civis_adicionar,
        name='ccs_controlo_horario_civis_adicionar'
    ),

    path(
        'ccs/secretaria/controlo/horario_civis/<int:user_id>/<int:horario_id>/editar/',
        views_ccs_controlo.ccs_controlo_horario_civis_editar,
        name='ccs_controlo_horario_civis_editar'
    ),

    path(
        'ccs/secretaria/controlo/horario_civis/<int:user_id>/<int:horario_id>/apagar/',
        views_ccs_controlo.ccs_controlo_horario_civis_apagar,
        name='ccs_controlo_horario_civis_apagar'
    ),
]
