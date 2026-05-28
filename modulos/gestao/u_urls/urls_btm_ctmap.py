from modulos.gestao.v_views import views_btm_ctmap, views_btm_ctmap_gestao_ferias, views_btm_ctmap_dashboard, \
    views_btm_ctmap_gestao_dias_merito_dispensa, views_btm_ctmap_gestao_paf, views_btm_ctmap_gestao_contratual, \
    views_btm_ctmap_alimentacao, \
    views_btm_ctmap_pesquisas, views_btm_ctmap_previsao_semanal, views_btm_ctmap_mdu, views_btm_ctmap_mapa_diario, \
    views_btm_ctmap_previsao_efetivo, views_btm_ctmap_abono_diaria, views_btm_ctmap_guias_marcha
from django.urls import path

urlpatterns = [

    # Início
    path('btm/ctmap/', views_btm_ctmap.btm_ctmap, name='btm_ctmap'),

    # Pessoas Vinculadas - Mod16
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/mod16/',
         views_btm_ctmap.btm_ctmap_pessoas_vinculadas_mod16, name='btm_ctmap_pessoas_vinculadas_mod16'),

    # Secretaria - Dashboard
    path('btm/ctmap/secretaria/',
         views_btm_ctmap_dashboard.btm_ctmap_secretaria_dashboard, name='btm_ctmap_secretaria_dashboard'),

    # Secretaria - MDU
    path('btm/ctmap/secretaria/situacoes_diarias/mdu/',
         views_btm_ctmap_mdu.btm_ctmap_secretaria_situacoes_diarias_mdu,
         name='btm_ctmap_secretaria_situacoes_diarias_mdu'),

    # Secretaria - Gestão - Impedimentos
    path('btm/ctmap/secretaria/gestao_efetivos/impedimentos/',
         views_btm_ctmap.btm_ctmap_secretaria_gestao_impedimentos, name='btm_ctmap_secretaria_gestao_impedimentos'),

    # Secretaria - Gestão - Impedimentos - Adicionar
    path('btm/ctmap/secretaria/gestao_efetivos/impedimentos/<int:pk>/impedimento/adicionar/',
         views_btm_ctmap.btm_ctmap_secretaria_gestao_impedimentos_adicionar,
         name='btm_ctmap_secretaria_gestao_impedimentos_adicionar'),

    # Secretaria - Gestão - Impedimentos - Editar
    path('btm/ctmap/secretaria/gestao_efetivos/impedimentos/<int:pk>/impedimento/<int:pkk>/editar/',
         views_btm_ctmap.btm_ctmap_secretaria_gestao_impedimentos_editar,
         name='btm_ctmap_secretaria_gestao_impedimentos_editar'),

    # Secretaria - Gestão - Impedimentos - Editar
    path('btm/ctmap/secretaria/gestao_efetivos/impedimentos/<int:pk>/impedimento/<int:pkk>/apagar/',
         views_btm_ctmap.btm_ctmap_secretaria_gestao_impedimentos_apagar,
         name='btm_ctmap_secretaria_gestao_impedimentos_apagar'),

    # Secretaria - Previsão Semanal - Geral - Imprimir
    path('btm/ctmap/secretaria/previsao_semanal/imprimir/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_imprimir,
         name='btm_ctmap_secretaria_previsao_semana_imprimir'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/seg/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_seg_1_5,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/seg/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_seg_8_12,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/ter/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_ter_m1_4,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/ter/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_ter_7_11,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/qua/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_qua_m2_3,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/qua/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_qua_6_10,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/qui/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_qui_m3_2,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/qui/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_qui_5_9,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/sex/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_sex_m4_1,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/sex/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_sex_4_8,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/sab/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_sab_3_7,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/sab/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_sab_10_14,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/dom/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_dom_2_6,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/global/chamada/dom/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_global_chamada_dom_9_13,
         name='btm_ctmap_secretaria_previsao_semanal_global_chamada_dom_9_13'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/seg/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_seg_1_5,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/seg/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_seg_8_12,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/ter/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_ter_m1_4,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/ter/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_ter_7_11,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/qua/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_qua_m2_3,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/qua/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_qua_6_10,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/qui/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_qui_m3_2,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/qui/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_qui_5_9,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/sex/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_sex_m4_1,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/sex/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_sex_4_8,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/sab/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_sab_3_7,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/sab/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_sab_10_14,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/dom/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_dom_2_6,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/graduados/chamada/dom/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_graduados_chamada_dom_9_13,
         name='btm_ctmap_secretaria_previsao_semanal_graduados_chamada_dom_9_13'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/seg/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_seg_1_5,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/seg/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_seg_8_12,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/ter/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_ter_m1_4,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/ter/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_ter_7_11,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/qua/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_qua_m2_3,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/qua/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_qua_6_10,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/qui/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_qui_m3_2,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/qui/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_qui_5_9,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/sex/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_sex_m4_1,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/sex/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_sex_4_8,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/sab/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_sab_3_7,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/sab/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_sab_10_14,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/dom/semana_atual/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_dom_2_6,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('btm/ctmap/secretaria/previsao_semanal/chamada/dom/proxima_semana/',
         views_btm_ctmap_previsao_semanal.btm_ctmap_secretaria_previsao_semanal_chamada_dom_9_13,
         name='btm_ctmap_secretaria_previsao_semanal_chamada_dom_9_13'),

    # Secretaria - Pessoas Vinculadas - Lista
    path('btm/ctmap/secretaria/pessoas_vinculadas/lista/', views_btm_ctmap.btm_ctmap_pessoas_vinculadas_ativas,
         name='btm_ctmap_pessoas_vinculadas_ativas'),

    # Secretaria - Pessoas Vinculadas - Adidos - Lista
    path('btm/ctmap/secretaria/pessoas_vinculadas/adidos/lista/', views_btm_ctmap.btm_ctmap_pessoas_vinculadas_adidos,
         name='btm_ctmap_pessoas_vinculadas_adidos'),

    # Secretaria - Pessoas Vinculadas - Alterar Password
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/alterar_password/',
         views_btm_ctmap.btm_ctmap_pessoas_vinculadas_alterar_password,
         name='btm_ctmap_pessoas_vinculadas_alterar_password'),

    # DADOS INDIVIDUAIS DAS PESSOAS DA SUBUNIDADE

    # Secretaria - Pessoas Vinculadas - Detalhe
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/detalhe/',
         views_btm_ctmap.btm_ctmap_pessoas_vinculadas_detalhe,
         name='btm_ctmap_pessoas_vinculadas_detalhe'),

    # Pessoas Vinculadas - Dados Biográficos - Geral
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/geral/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_geral, name='btm_ctmap_dados_biograficos_geral'),
    # Pessoas Vinculadas - Dados Biográficos - Geral - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/geral/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_geral_editar, name='btm_ctmap_dados_biograficos_geral_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Identificação
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_identificacao, name='btm_ctmap_dados_biograficos_identificacao'),
    # Pessoas Vinculadas - Dados Biográficos - Identificação - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_identificacao_editar,
         name='btm_ctmap_dados_biograficos_identificacao_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Foto
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/foto/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_foto, name='btm_ctmap_dados_biograficos_foto'),
    # Pessoas Vinculadas - Dados Biográficos - Foto - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/foto/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_foto_editar, name='btm_ctmap_dados_biograficos_foto_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Filiação
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/filiacao/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_filiacao, name='btm_ctmap_dados_biograficos_filiacao'),
    # Pessoas Vinculadas - Dados Biográficos - Filiação - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/filiacao/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_filiacao_editar,
         name='btm_ctmap_dados_biograficos_filiacao_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Naturalidade
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/naturalidade/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_naturalidade, name='btm_ctmap_dados_biograficos_naturalidade'),
    # Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/naturalidade/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_naturalidade_editar,
         name='btm_ctmap_dados_biograficos_naturalidade_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Estado Civil
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/estado_civil/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_estado_civil, name='btm_ctmap_dados_biograficos_estado_civil'),
    # Pessoas Vinculadas - Dados Biográficos - Estado Civil - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/estado_civil/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_estado_civil_editar,
         name='btm_ctmap_dados_biograficos_estado_civil_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Descendentes
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_descendentes, name='btm_ctmap_dados_biograficos_descendentes'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Adicionar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/adicionar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_descendentes_adicionar,
         name='btm_ctmap_dados_biograficos_descendentes_adicionar'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Editar
    path(
        'btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/<int:pkk>/editar/',
        views_btm_ctmap.btm_ctmap_dados_biograficos_descendentes_editar,
        name='btm_ctmap_dados_biograficos_descendentes_editar'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Apagar
    path(
        'btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/<int:pkk>/apagar/',
        views_btm_ctmap.btm_ctmap_dados_biograficos_descendentes_apagar,
        name='btm_ctmap_dados_biograficos_descendentes_apagar'),

    # Pessoas Vinculadas - Dados Biográficos - Residência
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/residencia/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_residencia, name='btm_ctmap_dados_biograficos_residencia'),
    # Pessoas Vinculadas - Dados Biográficos - Residência - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/residencia/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_residencia_editar,
         name='btm_ctmap_dados_biograficos_residencia_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Contactos
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/contactos/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_contactos, name='btm_ctmap_dados_biograficos_contactos'),
    # Pessoas Vinculadas - Dados Biográficos - Contactos - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/contactos/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_contactos_editar,
         name='btm_ctmap_dados_biograficos_contactos_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Outros Dados
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/outros_dados/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_outros_dados, name='btm_ctmap_dados_biograficos_outros_dados'),
    # Pessoas Vinculadas - Dados Biográficos - Outros Dados - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/dados_biograficos/outros_dados/editar/',
         views_btm_ctmap.btm_ctmap_dados_biograficos_outros_dados_editar,
         name='btm_ctmap_dados_biograficos_outros_dados_editar'),

    # Pessoas Vinculadas - Colocacao - Geral
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/colocacao/geral/',
         views_btm_ctmap.btm_ctmap_colocacao_geral, name='btm_ctmap_colocacao_geral'),
    # Pessoas Vinculadas - Colocacao - Geral - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/colocacao/geral/editar/',
         views_btm_ctmap.btm_ctmap_colocacao_geral_editar, name='btm_ctmap_colocacao_geral_editar'),

    # Pessoas Vinculadas - Colocacao - GMP ou AGPS
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/colocacao/gmp_agps/',
         views_btm_ctmap.btm_ctmap_colocacao_gmp_agps, name='btm_ctmap_colocacao_gmp_agps'),
    # Pessoas Vinculadas - Colocacao - Geral - GMP ou AGPS - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/colocacao/gmp_agps/editar/',
         views_btm_ctmap.btm_ctmap_colocacao_gmp_agps_editar, name='btm_ctmap_colocacao_gmp_agps_editar'),

    # Pessoas Vinculadas - Carreira - Geral
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/geral/',
         views_btm_ctmap.btm_ctmap_carreira_geral, name='btm_ctmap_carreira_geral'),
    # Pessoas Vinculadas - Carreira - Geral - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/geral/editar/',
         views_btm_ctmap.btm_ctmap_carreira_geral_editar, name='btm_ctmap_carreira_geral_editar'),

    # Pessoas Vinculadas - Carreira - Qualificação
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/qualificacao/',
         views_btm_ctmap.btm_ctmap_carreira_qualificacao, name='btm_ctmap_carreira_qualificacao'),
    # Pessoas Vinculadas - Carreira - Qualificação - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/qualificacao/editar/',
         views_btm_ctmap.btm_ctmap_carreira_qualificacao_editar, name='btm_ctmap_carreira_qualificacao_editar'),

    # Pessoas Vinculadas - Carreira - Cursos
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/',
         views_btm_ctmap.btm_ctmap_carreira_cursos, name='btm_ctmap_carreira_cursos'),
    # Pessoas Vinculadas - Carreira - Cursos - Adicionar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/adicionar/',
         views_btm_ctmap.btm_ctmap_carreira_cursos_adicionar, name='btm_ctmap_carreira_cursos_adicionar'),
    # Pessoas Vinculadas - Carreira - Cursos - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/<int:pkk>/editar/',
         views_btm_ctmap.btm_ctmap_carreira_cursos_editar, name='btm_ctmap_carreira_cursos_editar'),
    # Pessoas Vinculadas - Carreira - Cursos - Apagar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/cursos/<int:pkk>/apagar/',
         views_btm_ctmap.btm_ctmap_carreira_cursos_apagar, name='btm_ctmap_carreira_cursos_apagar'),

    # Pessoas Vinculadas - Carreira - Certificações
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/certificacoes/',
         views_btm_ctmap.btm_ctmap_carreira_certificacoes, name='btm_ctmap_carreira_certificacoes'),
    # Pessoas Vinculadas - Carreira - Certificações - Adicionar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/certificacoes/adicionar/',
         views_btm_ctmap.btm_ctmap_carreira_certificacoes_adicionar, name='btm_ctmap_carreira_certificacoes_adicionar'),
    # Pessoas Vinculadas - Carreira - Certificações - Editar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/certificacoes/<int:pkk>/editar/',
         views_btm_ctmap.btm_ctmap_carreira_certificacoes_editar, name='btm_ctmap_carreira_certificacoes_editar'),
    # Pessoas Vinculadas - Carreira - Certificações - Apagar
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/certificacoes/<int:pkk>/apagar/',
         views_btm_ctmap.btm_ctmap_carreira_certificacoes_apagar, name='btm_ctmap_carreira_certificacoes_apagar'),

    # Pessoas Vinculadas - Carreira - Justiça e Disciplina
    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/',
         views_btm_ctmap.btm_ctmap_carreira_justica_disciplina, name='btm_ctmap_carreira_justica_disciplina'),

    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/adicionar/',
         views_btm_ctmap.btm_ctmap_carreira_jd_louvores_adicionar, name='btm_ctmap_carreira_jd_louvores_adicionar'),

    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/<int:pkk>/editar/',
         views_btm_ctmap.btm_ctmap_carreira_jd_louvores_editar, name='btm_ctmap_carreira_jd_louvores_editar'),

    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/<int:pkk>/apagar/',
         views_btm_ctmap.btm_ctmap_carreira_jd_louvores_apagar, name='btm_ctmap_carreira_jd_louvores_apagar'),

    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/adicionar/',
         views_btm_ctmap.btm_ctmap_carreira_jd_condecoracoes_adicionar, name='btm_ctmap_carreira_jd_condecoracoes_adicionar'),

    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/<int:pkk>/editar/',
         views_btm_ctmap.btm_ctmap_carreira_jd_condecoracoes_editar, name='btm_ctmap_carreira_jd_condecoracoes_editar'),

    path('btm/ctmap/secretaria/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/<int:pkk>/apagar/',
         views_btm_ctmap.btm_ctmap_carreira_jd_condecoracoes_apagar, name='btm_ctmap_carreira_jd_condecoracoes_apagar'),

    path('btm/ctmap/secretaria/controlo/justica_disciplina/', views_btm_ctmap.btm_ctmap_secretaria_controlo_justica_disciplina_condecoracoes_louvores, name='btm_ctmap_secretaria_controlo_justica_disciplina_condecoracoes_louvores'),

    # Secretaria - Gestão de Efetivos
    path('btm/ctmap/secretaria/gestao_efetivos/', views_btm_ctmap.btm_ctmap_secretaria_gestao_efetivos,
         name='btm_ctmap_secretaria_gestao_efetivos'),

    # PREVISÃO DO EFETIVO

    # PRESENTES

    # Secretaria - Gestão de Efetivos - Presentes
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes'),

    # Secretaria - Gestão de Efetivos - Presentes - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/oficiais/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_oficiais,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_oficiais'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/oficiais/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_oficiais_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_oficiais_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/oficiais/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_oficiais_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_oficiais_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/sargentos/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_sargentos,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_sargentos'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/sargentos/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_sargentos_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_sargentos_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/sargentos/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_sargentos_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_sargentos_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/pracas/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_pracas,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_pracas'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/pracas/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_pracas_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_pracas_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/pracas/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_pracas_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_pracas_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/civis/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_civis,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_civis'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/civis/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_civis_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_civis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/civis/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_civis_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_civis_nao_organico'),

    # AUSENTES

    # Secretaria - Gestão de Efetivos - Ausentes
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes'),

    # Secretaria - Gestão de Efetivos - Ausentes - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_nao_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Oficiais
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/oficiais/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_oficiais,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_oficiais'),

    # Secretaria - Gestão de Efetivos - Ausentes - Oficiais - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/oficiais/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_oficiais_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_oficiais_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Oficiais - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/oficiais/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_oficiais_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_oficiais_nao_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Sargentos
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/sargentos/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_sargentos,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_sargentos'),

    # Secretaria - Gestão de Efetivos - Ausentes - Sargentos - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/sargentos/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_sargentos_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_sargentos_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Sargentos - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/sargentos/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_sargentos_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_sargentos_nao_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Praças
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/pracas/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_pracas,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_pracas'),

    # Secretaria - Gestão de Efetivos - Ausentes - Praças - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/pracas/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_pracas_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_pracas_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Praças - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/pracas/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_pracas_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_pracas_nao_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Civis
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/civis/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_civis,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_civis'),

    # Secretaria - Gestão de Efetivos - Ausentes - Civis - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/civis/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_civis_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_civis_organico'),

    # Secretaria - Gestão de Efetivos - Ausentes - Civis - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/ausentes/civis/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_ausentes_civis_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_ausentes_civis_nao_organico'),

    # PRESENTES INDISPONÍVEIS

    # Secretaria - Gestão de Efetivos - Presentes
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis'),

    # Secretaria - Gestão de Efetivos - Presentes - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/oficiais/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/oficiais/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/oficiais/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_oficiais_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/sargentos/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/sargentos/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Não Orgânico
    path(
        'btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/sargentos/nao_organico/',
        views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_nao_organico,
        name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_sargentos_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/pracas/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_pracas,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_pracas'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/pracas/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/pracas/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_pracas_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/civis/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_civis,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_civis'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/civis/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_civis_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_civis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/indisponiveis/civis/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_civis_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_indisponiveis_civis_nao_organico'),

    # PRESENTES DISPONÍVEIS

    # Secretaria - Gestão de Efetivos - Presentes - Disponíveis
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis'),

    # Secretaria - Gestão de Efetivos - Presentes - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/oficiais/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_oficiais,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_oficiais'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/oficiais/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Oficiais - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/oficiais/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_oficiais_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/sargentos/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_sargentos,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_sargentos'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/sargentos/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Sargentos - Não Orgânico
    path(
        'btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/sargentos/nao_organico/',
        views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_nao_organico,
        name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_sargentos_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/pracas/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_pracas,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_pracas'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/pracas/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_pracas_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_pracas_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Praças - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/pracas/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_pracas_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_pracas_nao_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/civis/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_civis,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_civis'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/civis/organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_civis_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_civis_organico'),

    # Secretaria - Gestão de Efetivos - Presentes - Civis - Não Orgânico
    path('btm/ctmap/secretaria/gestao_efetivos/previsao_efetivo/nominal/presentes/disponiveis/civis/nao_organico/',
         views_btm_ctmap_previsao_efetivo.btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_civis_nao_organico,
         name='btm_ctmap_secretaria_previsao_efetivo_presentes_disponiveis_civis_nao_organico'),

    # Secretaria - Situações Diárias - Lista
    path('btm/ctmap/secretaria/situacoes_diarias/lista/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_lista,
         name='btm_ctmap_situacoes_diarias_lista'),

    # Secretaria - Situações Diárias - Mapa Diário
    path('btm/ctmap/secretaria/situacoes_diarias/mapa_diario/',
         views_btm_ctmap_mapa_diario.btm_ctmap_situacoes_diarias_mapa_diario,
         name='btm_ctmap_situacoes_diarias_mapa_diario'),

    # Secretaria - Situações Diárias - Mapa Diário Manual
    path('btm/ctmap/secretaria/situacoes_diarias/mapa_diario/manual/',
         views_btm_ctmap_mapa_diario.btm_ctmap_situacoes_diarias_mapa_diario_manual,
         name='btm_ctmap_situacoes_diarias_mapa_diario_manual'),

    # Secretaria - Situações Diárias - Mapa Diário - Anexo Extra
    path('btm/ctmap/secretaria/situacoes_diarias/mapa_diario/folha_extra/',
         views_btm_ctmap_mapa_diario.btm_ctmap_situacoes_diarias_mapa_diario_folha_extra,
         name='btm_ctmap_situacoes_diarias_mapa_diario_folha_extra'),

    # Secretaria - Situações Diárias - Autorizar/Verificar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/<int:pkk>/autorizar_verificar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_autorizar_verificar,
         name='btm_ctmap_situacoes_diarias_autorizar_verificar'),

    # Secretaria - Situações Diárias - Editar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/<int:pkk>/editar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_editar,
         name='btm_ctmap_situacoes_diarias_editar'),

    # Secretaria - Situações Diárias - Apagar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/<int:pkk>/apagar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_apagar,
         name='btm_ctmap_situacoes_diarias_apagar'),

    # SERVIÇOS

    # Secretaria - Situação Diária - Serviço - Externo - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/servico/externo/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_servico_externo,
         name='btm_ctmap_situacoes_diarias_individual_servico_externo'),

    # Secretaria - Situação Diária - Serviço - Interno - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/servico/interno/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_servico_interno,
         name='btm_ctmap_situacoes_diarias_individual_servico_interno'),

    # LICENÇAS

    # Secretaria - Situação Diária - Licença - Para Férias - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/para_ferias/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_licenca_para_ferias_adicionar,
         name='btm_ctmap_situacoes_diarias_individual_licenca_para_ferias_adicionar'),

    # Secretaria - Situação Diária - Licença - Para Férias - Civis - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/para_ferias/civis/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_licenca_para_ferias_civis_adicionar,
         name='btm_ctmap_situacoes_diarias_individual_licenca_para_ferias_civis_adicionar'),

    # Secretaria - Situação Diária - Licença - Por Mérito (Com Dispensa de Serviços) - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/por_merito_com_dispensa/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_por_merito_com_dispensa_adicionar,
         name='btm_ctmap_situacoes_diarias_licenca_por_merito_com_dispensa_adicionar'),

    # Secretaria - Situação Diária - Licença - Por Mérito (Sem Dispensa de Serviços) - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/por_merito_sem_dispensa/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_por_merito_sem_dispensa_adicionar,
         name='btm_ctmap_situacoes_diarias_licenca_por_merito_sem_dispensa_adicionar'),

    # Secretaria - Situação Diária - Licença - JHI - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/de_junta_medica/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_junta_medica_jhi,
         name='btm_ctmap_situacoes_diarias_licenca_junta_medica_jhi'),

    # Secretaria - Situações Diárias - Falecimento de Familiar - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/por_casamento/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_casamento,
         name='btm_ctmap_situacoes_diarias_licenca_casamento'),

    # Secretaria - Situações Diárias - Casamento - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/falecimento_familiar/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_falecimento_familiar,
         name='btm_ctmap_situacoes_diarias_licenca_falecimento_familiar'),

    # Secretaria - Situações Diárias - Registada - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/registada/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_registada,
         name='btm_ctmap_situacoes_diarias_licenca_registada'),

    # Secretaria - Situações Diárias - Por Proteção na Parentalidade - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/protecao_parentalidade/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_protecao_parentalidade,
         name='btm_ctmap_situacoes_diarias_licenca_protecao_parentalidade'),

    # Secretaria - Situações Diárias - Motivo de Transferência - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/motivo_transferencia/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_motivo_transferencia,
         name='btm_ctmap_situacoes_diarias_licenca_motivo_transferencia'),

    # Secretaria - Situações Diárias - Para Estudos - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/para_estudos/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_para_estudos,
         name='btm_ctmap_situacoes_diarias_licenca_para_estudos'),

    # Secretaria - Situações Diárias - Especial - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/especial/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_especial,
         name='btm_ctmap_situacoes_diarias_licenca_especial'),

    # Secretaria - Situações Diárias - Ilimitada - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/ilimitada/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_ilimitada,
         name='btm_ctmap_situacoes_diarias_licenca_ilimitada'),

    # Secretaria - Situações Diárias - Outras - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licenca/outras/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_outras,
         name='btm_ctmap_situacoes_diarias_licenca_outras'),

    # DISPENSAS

    # Secretaria - Situações Diárias - Dispensa - Com Dispensa de Serviços - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/dispensa/com_dispensa_servicos/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_dispensa_com,
         name='btm_ctmap_situacoes_diarias_individual_dispensa_com'),

    # Secretaria - Situações Diárias - Dispensa - Sem Dispensa de Serviços - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/dispensa/sem_dispensa_servicos/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_dispensa_sem,
         name='btm_ctmap_situacoes_diarias_individual_dispensa_sem'),

    # GUIA DE MARCHA

    # Secretaria - Situações Diárias - Guia de Marcha - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/guia_marcha/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_guia_marcha,
         name='btm_ctmap_situacoes_diarias_individual_guia_marcha'),

    # DILIGÊNCIA

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/diligencia/outras/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_diligencia_outras,
         name='btm_ctmap_situacoes_diarias_individual_diligencia_outras'),

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/diligencia/fnd/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_diligencia_fnd,
         name='btm_ctmap_situacoes_diarias_individual_diligencia_fnd'),

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/diligencia/curso_estagio/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_diligencia_curso_estagio,
         name='btm_ctmap_situacoes_diarias_individual_diligencia_curso_estagio'),

    # CURSO/ESTÁGIO

    # Secretaria - Situações Diárias - Curso/Estágio Externo - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/curso_estagio/externo/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_curso_estagio_externo,
         name='btm_ctmap_situacoes_diarias_individual_curso_estagio_externo'),

    # Secretaria - Situações Diárias - Curso/Estágio Interno - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/curso_estagio/interno/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_curso_estagio_interno,
         name='btm_ctmap_situacoes_diarias_individual_curso_estagio_interno'),

    # CONSULTA EXTERNA

    # Secretaria - Situações Diárias - Consulta - Externa - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/consulta_externa/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_consulta_externa,
         name='btm_ctmap_situacoes_diarias_individual_consulta_externa'),

    # CONVALESCENÇA

    # Secretaria - Situações Diárias - Convalescença Externo - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/convalescenca/domicilio/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_convalescenca_domicilio,
         name='btm_ctmap_situacoes_diarias_individual_convalescenca_domicilio'),

    # Secretaria - Situações Diárias - Convalescença Unidade - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/convalescenca/unidade/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_convalescenca_unidade,
         name='btm_ctmap_situacoes_diarias_individual_convalescenca_unidade'),

    # CIT

    # Secretaria - Situações Diárias - CIT - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/cit/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_cit,
         name='btm_ctmap_situacoes_diarias_individual_cit'),

    # BAIXA HOSPITALAR

    # Secretaria - Situações Diárias - Baixa Hospitalar - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/baixa_hospitalar/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_baixa_hospitalar,
         name='btm_ctmap_situacoes_diarias_individual_baixa_hospitalar'),

    # AUSENCIA S/L

    # Secretaria - Situações Diárias - Ausência S/L - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/ausencia_sl/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_ausente_sem_licenca,
         name='btm_ctmap_situacoes_diarias_individual_ausente_sem_licenca'),

    # PRESO/DETIDO

    # Secretaria - Situações Diárias - Preso/Detido - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/preso_detido/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_preso_detido,
         name='btm_ctmap_situacoes_diarias_individual_preso_detido'),

    # FALTAS (CIVIS)

    # Secretaria - Situações Diárias - Faltas (Civis) - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/faltas_civis/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_faltas_civis,
         name='btm_ctmap_situacoes_diarias_individual_faltas_civis'),

    # LICENÇAS

    # Secretaria - Situações Diárias - Passaporte de Licença Manual
    path('btm/ctmap/secretaria/situacoes_diarias/passaporte_licenca_manual/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_passaporte_licenca_manual,
         name='btm_ctmap_situacoes_diarias_passaporte_licenca_manual'),

    # Secretaria - Situações Diárias - Autorizar/Verificar - Passaporte de Licença
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/<int:pkk>/autorizar_verificar/passaporte_licenca/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_licenca_passaporte,
         name='btm_ctmap_situacoes_diarias_licenca_passaporte'),

    # Secretaria - Situações Diárias - Individual - Autorizar/Verificar - Passaporte de Licença
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/autorizar_verificar/passaporte_licenca/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_licenca_passaporte,
         name='btm_ctmap_situacoes_diarias_individual_licenca_passaporte'),

    # LICENÇAS QUE COMEÇAM DENTRO DE 10 DIAS

    # Secretaria - Situações Diárias - Proximas Licenças - Lista
    path('btm/ctmap/secretaria/situacoes_diarias/licencas/proximas_licencas/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_proximas_licencas_lista,
         name='btm_ctmap_situacoes_diarias_proximas_licencas_lista'),

    # Secretaria - Situações Diárias - Proximas Licenças - Autorização/Verificação
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/licencas/<int:pkk>/proximas_licencas/autorizar_verificar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_proximas_licencas_autorizar_verificar,
         name='btm_ctmap_situacoes_diarias_proximas_licencas_autorizar_verificar'),

    # LANÇAMENTO EM ORDEM DE SERVIÇO

    # INÍCIO

    # Secretaria - Situações Diárias - Lançamento em OS - Início
    path('btm/ctmap/secretaria/situacoes_diarias/licencas/lancamento_os/inicio/lista/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_lancamento_os_inicio_lista,
         name='btm_ctmap_situacoes_diarias_lancamento_os_inicio_lista'),

    # Secretaria - Situações Diárias - Lançamento em OS - Início - Autorização/Verificação
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/licencas/<int:pkk>/lancamento_os/inicio/autorizar_verificar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_lancamento_os_inicio_autorizar_verificar,
         name='btm_ctmap_situacoes_diarias_lancamento_os_inicio_autorizar_verificar'),

    # APRESENTAÇÃO

    # Secretaria - Situações Diárias - Lançamento em OS - Apresentação
    path('btm/ctmap/secretaria/situacoes_diarias/licencas/lancamento_os/apresentacao/lista/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_lancamento_os_apresentacao_lista,
         name='btm_ctmap_situacoes_diarias_lancamento_os_apresentacao_lista'),

    # Secretaria - Situações Diárias - Lançamento em OS - Apresentação - Autorização/Verificação
    path(
        'btm/ctmap/secretaria/<int:pk>/situacoes_diarias/licencas/<int:pkk>/lancamento_os/apresentacao/autorizar_verificar/',
        views_btm_ctmap.btm_ctmap_situacoes_diarias_lancamento_os_apresentacao_autorizar_verificar,
        name='btm_ctmap_situacoes_diarias_lancamento_os_apresentacao_autorizar_verificar'),

    # SITUAÇÕES DIÁRIAS INDIVIDUAIS

    # Secretaria - Situações Diárias - Individual - Lista
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/lista/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_lista,
         name='btm_ctmap_situacoes_diarias_individual_lista'),

    # Secretaria - Situações Diárias - Individual - Lista Global
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/lista/global/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_lista_global,
         name='btm_ctmap_situacoes_diarias_individual_lista_global'),

    # Secretaria - Situações Diárias - Individual - Licenças Anuladas
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/licencas_anuladas/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_lista_licencas_anuladas,
         name='btm_ctmap_situacoes_diarias_individual_lista_licencas_anuladas'),

    # Secretaria - Situações Diárias - Individual - Autorização/Verificação
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/autorizar_verificar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_autorizar_verificar,
         name='btm_ctmap_situacoes_diarias_individual_autorizar_verificar'),

    # Secretaria - Situações Diárias - Individual - Editar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/editar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_editar,
         name='btm_ctmap_situacoes_diarias_individual_editar'),

    # Secretaria - Pessoas Vinculadas - Situação Diária - Individual - Apagar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/apagar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_apagar,
         name='btm_ctmap_situacoes_diarias_individual_apagar'),

    # GESTÃO

    # COLETIVO - GESTÃO - LICENÇA PARA FÉRIAS

    # Secretaria - Situação Diária - Gestão Férias - Indicações
    path('btm/ctmap/secretaria/situacoes_diarias/gestao_ferias/indicacoes/',
         views_btm_ctmap_gestao_ferias.btm_ctmap_situacoes_diarias_gestao_ferias_indicacoes,
         name='btm_ctmap_situacoes_diarias_gestao_ferias_indicacoes'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Adicionar
    path('btm/ctmap/secretaria/situacoes_diarias/gestao_ferias/indicacoes/adicionar/',
         views_btm_ctmap_gestao_ferias.btm_ctmap_situacoes_diarias_gestao_ferias_indicacoes_adicionar,
         name='btm_ctmap_situacoes_diarias_gestao_ferias_indicacoes_adicionar'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Editar
    path('btm/ctmap/secretaria/situacoes_diarias/gestao_ferias/indicacoes/<int:pk>/editar/',
         views_btm_ctmap_gestao_ferias.btm_ctmap_situacoes_diarias_gestao_ferias_indicacoes_editar,
         name='btm_ctmap_situacoes_diarias_gestao_ferias_indicacoes_editar'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Apagar
    path('btm/ctmap/secretaria/situacoes_diarias/gestao_ferias/indicacoes/<int:pk>/apagar/',
         views_btm_ctmap_gestao_ferias.btm_ctmap_situacoes_diarias_gestao_ferias_indicacoes_apagar,
         name='btm_ctmap_situacoes_diarias_gestao_ferias_indicacoes_apagar'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo
    path('btm/ctmap/secretaria/situacoes_diarias/gestao_ferias/resumo/',
         views_btm_ctmap_gestao_ferias.btm_ctmap_situacoes_diarias_gestao_ferias_resumo,
         name='btm_ctmap_situacoes_diarias_gestao_ferias_resumo'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo - Global - Imprimir
    path('btm/ctmap/secretaria/situacoes_diarias/gestao_ferias/resumo/imprimir/',
         views_btm_ctmap_gestao_ferias.btm_ctmap_situacoes_diarias_gestao_ferias_resumo_imprimir,
         name='btm_ctmap_situacoes_diarias_gestao_ferias_resumo_imprimir'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo - Global - Imprimir Férias Gozadas
    path('btm/ctmap/secretaria/situacoes_diarias/gestao_ferias/resumo/imprimir/gozadas/',
         views_btm_ctmap_gestao_ferias.btm_ctmap_situacoes_diarias_gestao_ferias_resumo_imprimir_gozadas,
         name='btm_ctmap_situacoes_diarias_gestao_ferias_resumo_imprimir_gozadas'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo - Global - Imprimir Férias Não Gozadas
    path('btm/ctmap/secretaria/situacoes_diarias/gestao_ferias/resumo/imprimir/nao_gozadas/',
         views_btm_ctmap_gestao_ferias.btm_ctmap_situacoes_diarias_gestao_ferias_resumo_imprimir_nao_gozadas,
         name='btm_ctmap_situacoes_diarias_gestao_ferias_resumo_imprimir_nao_gozadas'),

    # INDIVIDUAL - GESTÃO - LICENÇA PARA FÉRIAS

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias,
         name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Adicionar
    path(
        'btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/adicionar/',
        views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar,
        name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Editar
    path(
        'btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/<int:pkk>/editar/',
        views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_editar,
        name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Apagar
    path(
        'btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/<int:pkk>/apagar/',
        views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_apagar,
        name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_apagar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_adicionar,
         name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Civis - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/civis/adicionar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_civis_adicionar,
         name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_civis_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Autorizar/Verificar
    path(
        'btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/autorizar_verificar/',
        views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_autorizar_verificar,
        name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Editar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/editar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_editar,
         name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Apagar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/apagar/',
         views_btm_ctmap.btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_apagar,
         name='btm_ctmap_situacoes_diarias_individual_gestao_licenca_para_ferias_apagar'),

    # ALIMENTAÇÃO  DA SUBUNIDADE

    # Alimentação
    path('btm/ctmap/secretaria/alimentacao/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_alimentacao,
         name='btm_ctmap_secretaria_alimentacao'),

    # Alimentação a Dinheiro - Lista
    path('btm/ctmap/secretaria/alimentacao/a_dinheiro/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_dinheiro_lista,
         name='btm_ctmap_alimentacao_dinheiro_lista'),

    # Alimentação a Dinheiro - Editar
    path('btm/ctmap/secretaria/<int:pk>/alimentacao/a_dinheiro/editar/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_dinheiro_editar,
         name='btm_ctmap_alimentacao_dinheiro_editar'),

    # Alimentação - Controlo de Marcações - Semanas - Lista
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/lista/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas'),

    # Alimentação - Controlo de Marcações - Semanas - Lista Global
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/lista/global/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas_global,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas_global'),

    # Alimentação - Marcações Semanais - Dia 1
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_um/lista/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_um,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_um'),

    # Alimentação - Marcações Semanais - Dia 2
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_dois/lista/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_dois,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_dois'),

    # Alimentação - Marcações Semanais - Dia 3
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_tres/lista/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_tres,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_tres'),

    # Alimentação - Marcações Semanais - Dia 4
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_quatro/lista/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_quatro,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_quatro'),

    # Alimentação - Marcações Semanais - Dia 2
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_cinco/lista/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_cinco,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_cinco'),

    # Alimentação - Marcações Semanais - Dia 2
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_seis/lista/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_seis,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_seis'),

    # Alimentação - Marcações Semanais - Dia 2
    path('btm/ctmap/secretaria/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_sete/lista/',
         views_btm_ctmap_alimentacao.btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_sete,
         name='btm_ctmap_secretaria_controlo_marcacoes_semanas_dia_sete'),

    # ALIMENTAÇÃO INDIVIDUAL - SUBUNIDADE

    # Alimentação - Controlo Semanal
    path('btm/ctmap/secretaria/<int:pkkk>/alimentacao/controlo_semanal/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_controlo_semanal,
         name='btm_ctmap_alimentacao_controlo_semanal'),

    # Alimentação - Controlo Semanal - Global
    path('btm/ctmap/secretaria/<int:pkkk>/alimentacao/controlo_semanal/global/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_controlo_semanal_global,
         name='btm_ctmap_alimentacao_controlo_semanal_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('btm/ctmap/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/marcacao/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_controlo_semanal_marcacao,
         name='btm_ctmap_alimentacao_controlo_semanal_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('btm/ctmap/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/marcacao/<int:pkk>/editar/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_controlo_semanal_marcacao_editar,
         name='btm_ctmap_alimentacao_controlo_semanal_marcacao_editar'),

    path('btm/ctmap/secretaria/alimentacao/cartoes/imprimir/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_cartoes,
         name='btm_ctmap_alimentacao_cartoes'),

    # ALIMENTAÇÃO COLETIVO - SUBUNIDADE

    # Alimentação - Controlo Semanal
    path('btm/ctmap/secretaria/<int:pkkk>/alimentacao/controlo_semanal/coletivo/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_controlo_semanal_coletivo,
         name='btm_ctmap_alimentacao_controlo_semanal_coletivo'),

    # Alimentação - Controlo Semanal - Global
    path('btm/ctmap/secretaria/<int:pkkk>/alimentacao/controlo_semanal/coletivo/global/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_controlo_semanal_coletivo_global,
         name='btm_ctmap_alimentacao_controlo_semanal_coletivo_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('btm/ctmap/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/coletivo/marcacao/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_controlo_semanal_coletivo_marcacao,
         name='btm_ctmap_alimentacao_controlo_semanal_coletivo_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('btm/ctmap/secretaria/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/coletivo/marcacao/<int:pkk>/editar/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_controlo_semanal_coletivo_marcacao_editar,
         name='btm_ctmap_alimentacao_controlo_semanal_coletivo_marcacao_editar'),

    # GESTÃO DE DIAS DE MÉRITO/DISPENSA

    # COLETIVO

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Lista
    path('btm/ctmap/secretaria/situacoes_diarias/gestao/merito_dispensa/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_lista,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_lista'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Lista Global
    path('btm/ctmap/secretaria/situacoes_diarias/gestao/merito_dispensa/global/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_lista_global,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_lista_global'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Editar
    path('btm/ctmap/secretaria/situacoes_diarias/gestao/<int:pk>/merito_dispensa/editar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_editar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_editar'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Apagar
    path('btm/ctmap/secretaria/situacoes_diarias/gestao/<int:pk>/merito_dispensa/apagar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_apagar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_apagar'),

    # INDIVIDUAL

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Lista
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Lista Global
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/global/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual_global,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual_global'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/adicionar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual_adicionar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Editar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_dispensa/editar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual_editar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Apagar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_dispensa/apagar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual_apagar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_dispensa_individual_apagar'),

    # MÉRITO

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/adicionar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao_adicionar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Autorizar/Verificar
    path(
        'btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/autorizar_verificar/',
        views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_verificar,
        name='btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Editar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/editar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao_editar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Apagar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/apagar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao_apagar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_apagar'),

    # MÉRITO - FND

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/adicionar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_adicionar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Autorizar/Verificar
    path(
        'btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/autorizar_verificar/',
        views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_verificar,
        name='btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Editar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/editar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_editar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Apagar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/apagar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_apagar,
         name='btm_ctmap_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_apagar'),

    # DISPENSA

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao,
         name='btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Adicionar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/adicionar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao_adicionar,
         name='btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Autorizar/Verificar
    path(
        'btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/autorizar_verificar/',
        views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_verificar,
        name='btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Editar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/editar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao_editar,
         name='btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Apagar
    path('btm/ctmap/secretaria/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/apagar/',
         views_btm_ctmap_gestao_dias_merito_dispensa.btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao_apagar,
         name='btm_ctmap_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_apagar'),

    # PROVAS DE APTIDÃO FISICA

    # EFM - PAFs - Lista - Ano Atual
    path('btm/ctmap/secretaria/gestao_efetivos/paf/', views_btm_ctmap_gestao_paf.btm_ctmap_secretaria_gestao_paf,
         name='btm_ctmap_secretaria_gestao_paf'),

    # EFM - PAFs - Individual - Adicionar
    path('btm/ctmap/secretaria/gestao_efetivos/paf/<int:pk>/adicionar/',
         views_btm_ctmap_gestao_paf.btm_ctmap_secretaria_gestao_paf_individual_adicionar,
         name='btm_ctmap_secretaria_gestao_paf_individual_adicionar'),

    # EFM - PAFs - Individual - Editar
    path('btm/ctmap/secretaria/gestao_efetivos/paf/<int:pkk>/individual/<int:pk>/editar/',
         views_btm_ctmap_gestao_paf.btm_ctmap_secretaria_gestao_paf_individual_editar,
         name='btm_ctmap_secretaria_gestao_paf_individual_editar'),

    # GESTÃO CONTRATUAL

    path('btm/ctmap/secretaria/gestao_efetivos/gestao_contratual/lista/',
         views_btm_ctmap_gestao_contratual.btm_ctmap_gestao_contratual_lista,
         name='btm_ctmap_gestao_contratual_lista'),

    path('btm/ctmap/secretaria/gestao_efetivos/gestao_contratual/imprimir/',
         views_btm_ctmap_gestao_contratual.btm_ctmap_gestao_contratual_imprimir,
         name='btm_ctmap_gestao_contratual_imprimir'),

    path('btm/ctmap/secretaria/gestao_efetivos/gestao_contratual/<int:pk>/editar/',
         views_btm_ctmap_gestao_contratual.btm_ctmap_gestao_contratual_individual_editar,
         name='btm_ctmap_gestao_contratual_individual_editar'),

    path('btm/ctmap/secretaria/gestao_efetivos/gestao_contratual/<int:pk>/modelo_16/',
         views_btm_ctmap_gestao_contratual.btm_ctmap_gestao_contratual_individual_modelo_16,
         name='btm_ctmap_gestao_contratual_individual_modelo_16'),

    path('btm/ctmap/secretaria/gestao_efetivos/gestao_contratual/<int:pk>/req/',
         views_btm_ctmap_gestao_contratual.btm_ctmap_gestao_contratual_individual_requerimento,
         name='btm_ctmap_gestao_contratual_individual_requerimento'),

    # GESTÃO CONTRATUAL (NOVO)

    path(
        'btm/ctmap/secretaria/gestao_efetivos/gestao_contratual/',
        views_btm_ctmap_gestao_contratual.btm_ctmap_gestao_contratual,
        name='btm_css_gestao_contratual'
    ),

    path(
        'btm/ctmap/secretaria/gestao_efetivos/gestao_contratual/individual/',
        views_btm_ctmap_gestao_contratual.btm_ctmap_gestao_contratual_individual,
        name='btm_ctmap_gestao_contratual_individual'
    ),

    # ALIMENTAÇÃO - PEDIDO

    path('btm/ctmap/secretaria/alimentacao/pedido/',
         views_btm_ctmap_alimentacao.btm_ctmap_alimentacao_pedido,
         name='btm_ctmap_alimentacao_pedido'),

    # PESQUISAS

    path('btm/ctmap/secretaria/pesquisas/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas,
         name='btm_ctmap_secretaria_pesquisas'),

    path('btm/ctmap/secretaria/pesquisas/moradas/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_moradas,
         name='btm_ctmap_secretaria_pesquisas_moradas'),

    path('btm/ctmap/secretaria/pesquisas/contactos/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_contactos,
         name='btm_ctmap_secretaria_pesquisas_contactos'),

    # LISTAGENS

    path('btm/ctmap/secretaria/pesquisas/moradas/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_moradas_imprimir,
         name='btm_ctmap_secretaria_pesquisas_moradas_imprimir'),

    path('btm/ctmap/secretaria/pesquisas/contactos/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_contactos_imprimir,
         name='btm_ctmap_secretaria_pesquisas_contactos_imprimir'),

    path('btm/ctmap/secretaria/pesquisas/pessoas_vinculadas/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_pessoas_vinculadas_imprimir,
         name='btm_ctmap_secretaria_pesquisas_pessoas_vinculadas_imprimir'),

    path('btm/ctmap/secretaria/pesquisas/gmp_agps/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_gmp_agps_imprimir,
         name='btm_ctmap_secretaria_pesquisas_gmp_agps_imprimir'),

    path('btm/ctmap/secretaria/pesquisas/impedimentos/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_impedimentos_imprimir,
         name='btm_ctmap_secretaria_pesquisas_impedimentos_imprimir'),

    path('btm/ctmap/secretaria/pesquisas/aniversarios/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_aniversarios_imprimir,
         name='btm_ctmap_secretaria_pesquisas_aniversarios_imprimir'),

    path('btm/ctmap/secretaria/pesquisas/documentos_validades/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_documentos_validades,
         name='btm_ctmap_secretaria_pesquisas_documentos_validades'),

    path('btm/ctmap/secretaria/pesquisas/cartao_cidadao_validade/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_documentos_cartao_cidadao_validade,
         name='btm_ctmap_secretaria_pesquisas_documentos_cartao_cidadao_validade'),

    path('btm/ctmap/secretaria/pesquisas/bim_cim_validade/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_documentos_bim_cim_validade,
         name='btm_ctmap_secretaria_pesquisas_documentos_bim_cim_validade'),

    path('btm/ctmap/secretaria/pesquisas/cartao_adm_validade/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_documentos_adm_validade,
         name='btm_ctmap_secretaria_pesquisas_documentos_adm_validade'),

    path('btm/ctmap/secretaria/pesquisas/carta_militar_validade/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_documentos_carta_conducao_militar_validade,
         name='btm_ctmap_secretaria_pesquisas_documentos_carta_conducao_militar_validade'),

    path('btm/ctmap/secretaria/pesquisas/carta_civil_validade/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_documentos_carta_conducao_civil_validade,
         name='btm_ctmap_secretaria_pesquisas_documentos_carta_conducao_civil_validade'),

    path('btm/ctmap/secretaria/pesquisas/cartas_conducao/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_cartas_conducao_imprimir,
         name='btm_ctmap_secretaria_pesquisas_cartas_conducao_imprimir'),

    path('btm/ctmap/secretaria/pesquisas/cursos/imprimir/',
         views_btm_ctmap_pesquisas.btm_ctmap_secretaria_pesquisas_cursos_imprimir,
         name='btm_ctmap_secretaria_pesquisas_cursos_imprimir'),

    # Abono Diária

    path('btm/ctmap/secretaria/situacoes_diarias/abono_diaria/',
         views_btm_ctmap_abono_diaria.btm_ctmap_abono_diaria,
         name='btm_ctmap_abono_diaria'),

    # Material Atribuído

    path('btm/ctmap/secretaria/gestao_efetivos/material_atribuido/',
         views_btm_ctmap.btm_ctmap_secretaria_material_atribuido,
         name='btm_ctmap_secretaria_material_atribuido'),

    path('btm/ctmap/secretaria/gestao_efetivos/<int:pk>/material_atribuido/adicionar/',
         views_btm_ctmap.btm_ctmap_secretaria_material_atribuido_adicionar,
         name='btm_ctmap_secretaria_material_atribuido_adicionar'),

    path('btm/ctmap/secretaria/gestao_efetivos/<int:pk>/material_atribuido/<int:pkk>/editar/',
         views_btm_ctmap.btm_ctmap_secretaria_material_atribuido_editar,
         name='btm_ctmap_secretaria_material_atribuido_editar'),

    path('btm/ctmap/secretaria/gestao_efetivos/<int:pk>/material_atribuido/<int:pkk>/apagar/',
         views_btm_ctmap.btm_ctmap_secretaria_material_atribuido_apagar,
         name='btm_ctmap_secretaria_material_atribuido_apagar'),

    path('btm/ctmap/secretaria/gestao_efetivos/cursos_formacoes/',
         views_btm_ctmap.btm_ctmap_secretaria_controlo_cursos_formacoes, name='btm_ctmap_secretaria_controlo_cursos_formacoes'),

    path('btm/ctmap/secretaria/gestao_efetivos/cursos_formacoes/oferecimentos/',
         views_btm_ctmap.btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimentos_lista, name='btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimentos_lista'),

    path('btm/ctmap/secretaria/gestao_efetivos/cursos_formacoes/oferecimento/individual/<int:pk>/editar/',
         views_btm_ctmap.btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento_individual_editar, name='btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento_individual_editar'),

    path('btm/ctmap/secretaria/gestao_efetivos/cursos_formacoes/oferecimento/individual/<int:pk>/apagar/',
         views_btm_ctmap.btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento_individual_apagar, name='btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento_individual_apagar'),

    path('btm/ctmap/secretaria/gestao_efetivos/cursos_formacoes/<int:pk>/pre_requisitos/',
         views_btm_ctmap.btm_ctmap_secretaria_controlo_cursos_formacoes_pre_requisitos, name='btm_ctmap_secretaria_controlo_cursos_formacoes_pre_requisitos'),

    path('btm/ctmap/secretaria/gestao_efetivos/cursos_formacoes/<int:pk>/oferecimento/',
         views_btm_ctmap.btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento, name='btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento'),

    path('btm/ctmap/secretaria/gestao_efetivos/cursos_formacoes/oferecimento/<int:pk>/individual/',
         views_btm_ctmap.btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento_individual, name='btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento_individual'),

    path('btm/ctmap/secretaria/gestao_efetivos/cursos_formacoes/oferecimento/<int:pk>/individual/mod16/',
         views_btm_ctmap.btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento_individual_mod16, name='btm_ctmap_secretaria_controlo_cursos_formacoes_oferecimento_individual_mod16'),

    path('btm/ctmap/secretaria/gestao/guia_marcha/', views_btm_ctmap_guias_marcha.btm_ctmap_secretaria_gestao_guia_marcha, name='btm_ctmap_secretaria_gestao_guia_marcha'),
    path('btm/ctmap/secretaria/gestao/guia_marcha/<int:pk>/imprimir/', views_btm_ctmap_guias_marcha.btm_ctmap_secretaria_gestao_guia_marcha_imprimir, name='btm_ctmap_secretaria_gestao_guia_marcha_imprimir'),
    path('btm/ctmap/secretaria/gestao/guia_marcha/<int:pk>/vap/adicionar/', views_btm_ctmap_guias_marcha.btm_ctmap_secretaria_gestao_guia_marcha_vap_adicionar, name='btm_ctmap_secretaria_gestao_guia_marcha_vap_adicionar'),
    path('btm/ctmap/secretaria/gestao/guia_marcha/<int:pk>/vap/editar/', views_btm_ctmap_guias_marcha.btm_ctmap_secretaria_gestao_guia_marcha_vap_editar, name='btm_ctmap_secretaria_gestao_guia_marcha_vap_editar'),
    path('btm/ctmap/secretaria/gestao/guia_marcha/<int:pk>/vap/apagar/', views_btm_ctmap_guias_marcha.btm_ctmap_secretaria_gestao_guia_marcha_vap_apagar, name='btm_ctmap_secretaria_gestao_guia_marcha_vap_apagar'),
    path('btm/ctmap/secretaria/gestao/guia_marcha/<int:pk>/vap/imprimir/', views_btm_ctmap_guias_marcha.btm_ctmap_secretaria_gestao_guia_marcha_vap_imprimir, name='btm_ctmap_secretaria_gestao_guia_marcha_vap_imprimir'),
    path('btm/ctmap/secretaria/gestao/guia_marcha/<int:pk>/vap/autorizacao_proprietario/', views_btm_ctmap_guias_marcha.btm_ctmap_secretaria_gestao_guia_marcha_vap_autorizacao_proprietario, name='btm_ctmap_secretaria_gestao_guia_marcha_vap_autorizacao_proprietario'),
]
