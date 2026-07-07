from modulos.gestao.v_views import views_em_secpes, views_em_secpes_gestao_ferias, views_em_secpes_dashboard, \
    views_em_secpes_gestao_dias_merito_dispensa, views_em_secpes_gestao_paf, views_em_secpes_gestao_contratual, \
    views_em_secpes_alimentacao, \
    views_em_secpes_pesquisas, views_em_secpes_previsao_semanal, views_em_secpes_mdu, views_em_secpes_sitrep, views_em_secpes_mapa_diario, \
    views_em_secpes_gestao_efetivos, views_em_secpes_controlo_faltas_civis, views_em_secpes_controlo, views_em_secpes_matricula, views_em_secpes_alteracoes_individuais
from django.urls import path

urlpatterns = [

    # Início
    path('em/secpes/', views_em_secpes.em_secpes, name='em_secpes'),

    # Secretaria - Dashboard
    path('em/secpes/pessoal/',
         views_em_secpes_dashboard.em_secpes_pessoal_dashboard, name='em_secpes_pessoal_dashboard'),

    # Pessoas Vinculadas - Mod16
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/mod16/',
         views_em_secpes.em_secpes_pessoal_pessoas_vinculadas_mod16, name='em_secpes_pessoal_pessoas_vinculadas_mod16'),

    # Secretaria - MDU
    path('em/secpes/pessoal/situacoes_diarias/mdu/',
         views_em_secpes_mdu.em_secpes_pessoal_situacoes_diarias_mdu,
         name='em_secpes_pessoal_situacoes_diarias_mdu'),

    # Secretaria - SITREP
    path('em/secpes/pessoal/situacoes_diarias/sitrep/',
         views_em_secpes_sitrep.em_secpes_pessoal_situacoes_diarias_sitrep,
         name='em_secpes_pessoal_situacoes_diarias_sitrep'),

    # AJAX TIPOS
    path("ajax/nomeacao_pessoal/tipos/criar/", views_em_secpes.ajax_nomeacao_tipo_create, name="ajax_nomeacao_tipo_create"),
    path("ajax/nomeacao_pessoal/tipos/<int:pk>/editar/", views_em_secpes.ajax_nomeacao_tipo_update, name="ajax_nomeacao_tipo_update"),
    path("ajax/nomeacao_pessoal/tipos/<int:pk>/apagar/", views_em_secpes.ajax_nomeacao_tipo_delete, name="ajax_nomeacao_tipo_delete"),

    # AJAX DESIGNAÇÕES
    path("ajax/nomeacao_pessoal/designacoes/criar/", views_em_secpes.ajax_nomeacao_designacao_create, name="ajax_nomeacao_designacao_create"),
    path("ajax/nomeacao_pessoal/designacoes/criar/<int:tipo_pk>/", views_em_secpes.ajax_nomeacao_designacao_create, name="ajax_nomeacao_designacao_create_tipo"),
    path("ajax/nomeacao_pessoal/designacoes/<int:pk>/editar/", views_em_secpes.ajax_nomeacao_designacao_update, name="ajax_nomeacao_designacao_update"),
    path("ajax/nomeacao_pessoal/designacoes/<int:pk>/apagar/", views_em_secpes.ajax_nomeacao_designacao_delete, name="ajax_nomeacao_designacao_delete"),

    # AJAX ATRIBUIÇÕES (NOMEAÇÕES)
    path("ajax/nomeacao_pessoal/atribuicoes/criar/<int:designacao_pk>/", views_em_secpes.ajax_nomeacao_atribuicao_create, name="ajax_nomeacao_atribuicao_create"),
    path("ajax/nomeacao_pessoal/atribuicoes/<int:pk>/editar/", views_em_secpes.ajax_nomeacao_atribuicao_update, name="ajax_nomeacao_atribuicao_update"),
    path("ajax/nomeacao_pessoal/atribuicoes/<int:pk>/apagar/", views_em_secpes.ajax_nomeacao_atribuicao_delete, name="ajax_nomeacao_atribuicao_delete"),

    # Secretaria - Previsão Semanal - Geral - Imprimir
    path('em/secpes/pessoal/previsao_semanal/geral/imprimir/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_geral_imprimir,
         name='em_secpes_pessoal_previsao_semanal_geral_imprimir'),

    # Secretaria - Previsão Semanal - Oficias - Imprimir
    path('em/secpes/pessoal/previsao_semanal/oficiais/imprimir/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_oficiais_imprimir,
         name='em_secpes_pessoal_previsao_semanal_oficiais_imprimir'),

    # Secretaria - Previsão Semanal - Sargentos - Imprimir
    path('em/secpes/pessoal/previsao_semanal/sargentos/imprimir/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_sargentos_imprimir,
         name='em_secpes_pessoal_previsao_semanal_sargentos_imprimir'),

    # Secretaria - Previsão Semanal - Praças - Imprimir
    path('em/secpes/pessoal/previsao_semanal/pracas/imprimir/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_pracas_imprimir,
         name='em_secpes_pessoal_previsao_semanal_pracas_imprimir'),

    # Secretaria - Previsão Semanal - Civis - Imprimir
    path('em/secpes/pessoal/previsao_semanal/civis/imprimir/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_civis_imprimir,
         name='em_secpes_pessoal_previsao_semanal_civis_imprimir'),

    # Secretaria - Previsão Semanal
    path('em/secpes/pessoal/of/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_dashboard_previsao_semanal_oficiais,
         name='em_secpes_pessoal_dashboard_previsao_semanal_oficiais'),

    # Secretaria - Previsão Semanal
    path('em/secpes/pessoal/sarg/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_dashboard_previsao_semanal_sargentos,
         name='em_secpes_pessoal_dashboard_previsao_semanal_sargentos'),

    # Secretaria - Previsão Semanal
    path('em/secpes/pessoal/pr/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_dashboard_previsao_semanal_pracas,
         name='em_secpes_pessoal_dashboard_previsao_semanal_sargentos'),

    # Secretaria - Previsão Semanal
    path('em/secpes/pessoal/civ/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_dashboard_previsao_semanal_civis,
         name='em_secpes_pessoal_dashboard_previsao_semanal_sargentos'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/seg/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_seg_1_5,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/seg/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_seg_8_12,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/ter/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_ter_m1_4,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/ter/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_ter_7_11,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/qua/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_qua_m2_3,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/qua/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_qua_6_10,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/qui/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_qui_m3_2,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/qui/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_qui_5_9,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/sex/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_sex_m4_1,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/sex/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_sex_4_8,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/sab/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_sab_3_7,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/sab/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_sab_10_14,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/dom/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_dom_2_6,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/global/chamada/dom/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_global_chamada_dom_9_13,
         name='em_secpes_pessoal_previsao_semanal_global_chamada_dom_9_13'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/seg/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_seg_1_5,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/seg/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_seg_8_12,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/ter/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_ter_m1_4,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/ter/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_ter_7_11,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/qua/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_qua_m2_3,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/qua/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_qua_6_10,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/qui/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_qui_m3_2,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/qui/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_qui_5_9,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/sex/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_sex_m4_1,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/sex/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_sex_4_8,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/sab/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_sab_3_7,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/sab/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_sab_10_14,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/dom/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_dom_2_6,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/graduados/chamada/dom/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_graduados_chamada_dom_9_13,
         name='em_secpes_pessoal_previsao_semanal_graduados_chamada_dom_9_13'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/seg/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_seg_1_5,
         name='em_secpes_pessoal_previsao_semanal_chamada_seg_1_5'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/seg/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_seg_8_12,
         name='em_secpes_pessoal_previsao_semanal_chamada_seg_8_12'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/ter/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_ter_m1_4,
         name='em_secpes_pessoal_previsao_semanal_chamada_ter_m1_4'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/ter/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_ter_7_11,
         name='em_secpes_pessoal_previsao_semanal_chamada_ter_7_11'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/qua/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_qua_m2_3,
         name='em_secpes_pessoal_previsao_semanal_chamada_qua_m2_3'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/qua/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_qua_6_10,
         name='em_secpes_pessoal_previsao_semanal_chamada_qua_6_10'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/qui/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_qui_m3_2,
         name='em_secpes_pessoal_previsao_semanal_chamada_qui_m3_2'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/qui/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_qui_5_9,
         name='em_secpes_pessoal_previsao_semanal_chamada_qui_5_9'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/sex/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_sex_m4_1,
         name='em_secpes_pessoal_previsao_semanal_chamada_sex_m4_1'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/sex/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_sex_4_8,
         name='em_secpes_pessoal_previsao_semanal_chamada_sex_4_8'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/sab/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_sab_3_7,
         name='em_secpes_pessoal_previsao_semanal_chamada_sab_3_7'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/sab/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_sab_10_14,
         name='em_secpes_pessoal_previsao_semanal_chamada_sab_10_14'),

    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/dom/semana_atual/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_dom_2_6,
         name='em_secpes_pessoal_previsao_semanal_chamada_dom_2_6'),
    # Secretaria - Previsão Semanal - Chamada
    path('em/secpes/pessoal/previsao_semanal/chamada/dom/proxima_semana/',
         views_em_secpes_previsao_semanal.em_secpes_pessoal_previsao_semanal_chamada_dom_9_13,
         name='em_secpes_pessoal_previsao_semanal_chamada_dom_9_13'),

    path('em/secpes/pessoal/administracao/utilizadores/controlo_licencas/ferias/', views_em_secpes.em_secpes_administracao_controlo_licencas_ferias,
         name='em_secpes_administracao_controlo_licencas_ferias'),

    path('em/secpes/pessoal/administracao/utilizadores/controlo_licencas/', views_em_secpes.em_secpes_administracao_controlo_licencas,
         name='em_secpes_administracao_controlo_licencas'),

    path('em/secpes/pessoal/administracao/utilizadores/lista/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_lista,
         name='em_secpes_pessoal_administracao_utilizadores_lista'),

    # Secretaria - Utilizadores - Lista - Antiguidades
    path('em/secpes/pessoal/administracao/utilizadores/lista/antiguidades/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_lista_antiguidades,
         name='em_secpes_pessoal_administracao_utilizadores_lista_antiguidades'),

    path(
        'em/secpes/pessoal/administracao/utilizadores/lista/antiguidades/validar_ajax/',
        views_em_secpes.em_secpes_pessoal_administracao_utilizadores_lista_antiguidades_validar_ajax,
        name='em_secpes_pessoal_administracao_utilizadores_lista_antiguidades_validar_ajax'
    ),

    path('em/secpes/pessoal/administracao/utilizadores/lista/guarnicao_colocacao/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_lista_guarnicao_colocacao,
         name='em_secpes_pessoal_administracao_utilizadores_lista_guarnicao_colocacao'),

    path('em/secpes/pessoal/administracao/utilizadores/lista/global/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_lista_global,
         name='em_secpes_pessoal_administracao_utilizadores_lista_global'),

    path('em/secpes/pessoal/administracao/utilizadores/adicionar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_adicionar,
         name='em_secpes_pessoal_administracao_utilizadores_adicionar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/dados_biograficos/geral/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_dados_biograficos_geral_editar,
         name='em_secpes_pessoal_administracao_utilizadores_dados_biograficos_geral_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/dados_biograficos/identificacao/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_dados_biograficos_identificacao_editar,
         name='em_secpes_pessoal_administracao_utilizadores_dados_biograficos_identificacao_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/dados_biograficos/naturalidade/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_naturalidade_editar,
         name='em_secpes_pessoal_administracao_utilizadores_naturalidade_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/colocacao/geral/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_colocacao_geral_editar,
         name='em_secpes_pessoal_administracao_utilizadores_colocacao_geral_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/colocacao/geral/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_colocacao_geral_editar,
         name='em_secpes_pessoal_administracao_utilizadores_colocacao_geral_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/dados_biograficos/residencia/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_dados_biograficos_residencia_editar,
         name='em_secpes_pessoal_administracao_utilizadores_dados_biograficos_residencia_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/dados_biograficos/contactos/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_dados_biograficos_contactos_editar,
         name='em_secpes_pessoal_administracao_utilizadores_dados_biograficos_contactos_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/dados_biograficos/formacao_academica/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_dados_biograficos_formacao_academica_editar,
         name='em_secpes_pessoal_administracao_utilizadores_dados_biograficos_formacao_academica_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/dados_biograficos/outros_dados/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_dados_biograficos_outros_dados_editar,
         name='em_secpes_pessoal_administracao_utilizadores_dados_biograficos_outros_dados_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/colocacao/gmp_agps/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_colocacao_gmp_agps_editar,
         name='em_secpes_pessoal_administracao_utilizadores_colocacao_gmp_agps_editar'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/carreira/qualificacao/editar/', views_em_secpes.em_secpes_pessoal_administracao_utilizadores_carreira_qualificacao_editar,
         name='em_secpes_pessoal_administracao_utilizadores_carreira_qualificacao_editar'),

    # Secretaria - Pessoas Vinculadas - Lista
    path('em/secpes/pessoal/pessoas_vinculadas/lista/', views_em_secpes.em_secpes_pessoas_vinculadas_ativas,
         name='em_secpes_pessoas_vinculadas_ativas'),

    # Secretaria - Pessoas Vinculadas - Adidos - Lista
    path('em/secpes/pessoal/pessoas_vinculadas/adidos/lista/', views_em_secpes.em_secpes_pessoas_vinculadas_adidos,
         name='em_secpes_pessoas_vinculadas_adidos'),

    # Secretaria - Pessoas Vinculadas - Alterar Password
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/alterar_password/',
         views_em_secpes.em_secpes_pessoas_vinculadas_alterar_password,
         name='em_secpes_pessoas_vinculadas_alterar_password'),

    # DADOS INDIVIDUAIS DAS PESSOAS DA SUBUNIDADE

    # Secretaria - Pessoas Vinculadas - Detalhe
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/detalhe/',
         views_em_secpes.em_secpes_pessoas_vinculadas_detalhe,
         name='em_secpes_pessoas_vinculadas_detalhe'),

    # Pessoas Vinculadas - Dados Biográficos - Geral
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/geral/',
         views_em_secpes.em_secpes_dados_biograficos_geral, name='em_secpes_dados_biograficos_geral'),
    # Pessoas Vinculadas - Dados Biográficos - Geral - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/geral/editar/',
         views_em_secpes.em_secpes_dados_biograficos_geral_editar, name='em_secpes_dados_biograficos_geral_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Identificação
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/',
         views_em_secpes.em_secpes_dados_biograficos_identificacao, name='em_secpes_dados_biograficos_identificacao'),
    # Pessoas Vinculadas - Dados Biográficos - Identificação - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/editar/',
         views_em_secpes.em_secpes_dados_biograficos_identificacao_editar,
         name='em_secpes_dados_biograficos_identificacao_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Foto
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/foto/',
         views_em_secpes.em_secpes_dados_biograficos_foto, name='em_secpes_dados_biograficos_foto'),
    # Pessoas Vinculadas - Dados Biográficos - Foto - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/foto/editar/',
         views_em_secpes.em_secpes_dados_biograficos_foto_editar, name='em_secpes_dados_biograficos_foto_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Filiação
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/filiacao/',
         views_em_secpes.em_secpes_dados_biograficos_filiacao, name='em_secpes_dados_biograficos_filiacao'),
    # Pessoas Vinculadas - Dados Biográficos - Filiação - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/filiacao/editar/',
         views_em_secpes.em_secpes_dados_biograficos_filiacao_editar,
         name='em_secpes_dados_biograficos_filiacao_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Naturalidade
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/naturalidade/',
         views_em_secpes.em_secpes_dados_biograficos_naturalidade, name='em_secpes_dados_biograficos_naturalidade'),
    # Pessoas Vinculadas - Dados Biográficos - Naturalidade - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/naturalidade/editar/',
         views_em_secpes.em_secpes_dados_biograficos_naturalidade_editar,
         name='em_secpes_dados_biograficos_naturalidade_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Estado Civil
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/estado_civil/',
         views_em_secpes.em_secpes_dados_biograficos_estado_civil, name='em_secpes_dados_biograficos_estado_civil'),
    # Pessoas Vinculadas - Dados Biográficos - Estado Civil - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/estado_civil/editar/',
         views_em_secpes.em_secpes_dados_biograficos_estado_civil_editar,
         name='em_secpes_dados_biograficos_estado_civil_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Descendentes
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/',
         views_em_secpes.em_secpes_dados_biograficos_descendentes, name='em_secpes_dados_biograficos_descendentes'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Adicionar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/adicionar/',
         views_em_secpes.em_secpes_dados_biograficos_descendentes_adicionar,
         name='em_secpes_dados_biograficos_descendentes_adicionar'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Editar
    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/<int:pkk>/editar/',
        views_em_secpes.em_secpes_dados_biograficos_descendentes_editar,
        name='em_secpes_dados_biograficos_descendentes_editar'),
    # Pessoas Vinculadas - Dados Biográficos - Descendentes - Apagar
    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/descendentes/<int:pkk>/apagar/',
        views_em_secpes.em_secpes_dados_biograficos_descendentes_apagar,
        name='em_secpes_dados_biograficos_descendentes_apagar'),

    # Pessoas Vinculadas - Dados Biográficos - Residência
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/residencia/',
         views_em_secpes.em_secpes_dados_biograficos_residencia, name='em_secpes_dados_biograficos_residencia'),
    # Pessoas Vinculadas - Dados Biográficos - Residência - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/residencia/editar/',
         views_em_secpes.em_secpes_dados_biograficos_residencia_editar,
         name='em_secpes_dados_biograficos_residencia_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Contactos
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/contactos/',
         views_em_secpes.em_secpes_dados_biograficos_contactos, name='em_secpes_dados_biograficos_contactos'),
    # Pessoas Vinculadas - Dados Biográficos - Contactos - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/contactos/editar/',
         views_em_secpes.em_secpes_dados_biograficos_contactos_editar,
         name='em_secpes_dados_biograficos_contactos_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Outros Dados
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/outros_dados/',
         views_em_secpes.em_secpes_dados_biograficos_outros_dados, name='em_secpes_dados_biograficos_outros_dados'),
    # Pessoas Vinculadas - Dados Biográficos - Outros Dados - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/outros_dados/editar/',
         views_em_secpes.em_secpes_dados_biograficos_outros_dados_editar,
         name='em_secpes_dados_biograficos_outros_dados_editar'),

    # Pessoas Vinculadas - Dados Biográficos - Formação Académica
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/formacao_academica/',
         views_em_secpes.em_secpes_dados_biograficos_formacao_academica, name='em_secpes_dados_biograficos_formacao_academica'),
    # Pessoas Vinculadas - Dados Biográficos - Formação Académica - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/dados_biograficos/formacao_academica/editar/',
         views_em_secpes.em_secpes_dados_biograficos_formacao_academica_editar,
         name='em_secpes_dados_biograficos_formacao_academica_editar'),

    # Pessoas Vinculadas - Colocacao - Geral
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/colocacao/geral/',
         views_em_secpes.em_secpes_colocacao_geral, name='em_secpes_colocacao_geral'),
    # Pessoas Vinculadas - Colocacao - Geral - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/colocacao/geral/editar/',
         views_em_secpes.em_secpes_colocacao_geral_editar, name='em_secpes_colocacao_geral_editar'),

    # Pessoas Vinculadas - Colocacao - GMP ou AGPS
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/colocacao/gmp_agps/',
         views_em_secpes.em_secpes_colocacao_gmp_agps, name='em_secpes_colocacao_gmp_agps'),
    # Pessoas Vinculadas - Colocacao - Geral - GMP ou AGPS - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/colocacao/gmp_agps/editar/',
         views_em_secpes.em_secpes_colocacao_gmp_agps_editar, name='em_secpes_colocacao_gmp_agps_editar'),

    # Pessoas Vinculadas - Carreira - Geral
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/geral/',
         views_em_secpes.em_secpes_carreira_geral, name='em_secpes_carreira_geral'),
    # Pessoas Vinculadas - Carreira - Geral - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/geral/editar/',
         views_em_secpes.em_secpes_carreira_geral_editar, name='em_secpes_carreira_geral_editar'),

    # Pessoas Vinculadas - Carreira - Qualificação
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/qualificacao/',
         views_em_secpes.em_secpes_carreira_qualificacao, name='em_secpes_carreira_qualificacao'),
    # Pessoas Vinculadas - Carreira - Qualificação - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/qualificacao/editar/',
         views_em_secpes.em_secpes_carreira_qualificacao_editar, name='em_secpes_carreira_qualificacao_editar'),

    # Pessoas Vinculadas - Carreira - Cursos
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/cursos/',
         views_em_secpes.em_secpes_carreira_cursos, name='em_secpes_carreira_cursos'),
    # Pessoas Vinculadas - Carreira - Cursos - Adicionar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/cursos/adicionar/',
         views_em_secpes.em_secpes_carreira_cursos_adicionar, name='em_secpes_carreira_cursos_adicionar'),
    # Pessoas Vinculadas - Carreira - Cursos - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/cursos/<int:pkk>/editar/',
         views_em_secpes.em_secpes_carreira_cursos_editar, name='em_secpes_carreira_cursos_editar'),
    # Pessoas Vinculadas - Carreira - Cursos - Apagar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/cursos/<int:pkk>/apagar/',
         views_em_secpes.em_secpes_carreira_cursos_apagar, name='em_secpes_carreira_cursos_apagar'),

    # Pessoas Vinculadas - Carreira - Certificacoes
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/certificacoes/',
         views_em_secpes.em_secpes_carreira_certificacoes, name='em_secpes_carreira_certificacoes'),
    # Pessoas Vinculadas - Carreira - Certificacoes - Adicionar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/certificacoes/adicionar/',
         views_em_secpes.em_secpes_carreira_certificacoes_adicionar, name='em_secpes_carreira_certificacoes_adicionar'),
    # Pessoas Vinculadas - Carreira - Certificacoes - Editar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/certificacoes/<int:pkk>/editar/',
         views_em_secpes.em_secpes_carreira_certificacoes_editar, name='em_secpes_carreira_certificacoes_editar'),
    # Pessoas Vinculadas - Carreira - Certificacoes - Apagar
    path('em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/certificacoes/<int:pkk>/apagar/',
         views_em_secpes.em_secpes_carreira_certificacoes_apagar, name='em_secpes_carreira_certificacoes_apagar'),

    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/',
        views_em_secpes.em_secpes_carreira_justica_disciplina,
        name='em_secpes_carreira_justica_disciplina'
    ),

    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/adicionar/',
        views_em_secpes.em_secpes_carreira_jd_louvores_adicionar,
        name='em_secpes_carreira_jd_louvores_adicionar'
    ),

    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/<int:pkk>/editar/',
        views_em_secpes.em_secpes_carreira_jd_louvores_editar,
        name='em_secpes_carreira_jd_louvores_editar'
    ),

    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/<int:pkk>/apagar/',
        views_em_secpes.em_secpes_carreira_jd_louvores_apagar,
        name='em_secpes_carreira_jd_louvores_apagar'
    ),

    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/adicionar/',
        views_em_secpes.em_secpes_carreira_jd_condecoracoes_adicionar,
        name='em_secpes_carreira_jd_condecoracoes_adicionar'
    ),

    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/<int:pkk>/editar/',
        views_em_secpes.em_secpes_carreira_jd_condecoracoes_editar,
        name='em_secpes_carreira_jd_condecoracoes_editar'
    ),

    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/condecoracoes/<int:pkk>/apagar/',
        views_em_secpes.em_secpes_carreira_jd_condecoracoes_apagar,
        name='em_secpes_carreira_jd_condecoracoes_apagar'
    ),
    path(
        'em/secpes/pessoal/pessoas_vinculadas/<int:pk>/carreira/justica_disciplina/louvores/analisar_ajax/',
        views_em_secpes.em_secpes_carreira_jd_louvores_analisar_ajax,
        name='em_secpes_carreira_jd_louvores_analisar_ajax'
    ),

    path('ajax/estatuto/disciplina/add/', views_em_secpes.ajax_add_disciplina, name='ajax_add_disciplina'),
    path('ajax/estatuto/disciplina/<int:pk>/edit/', views_em_secpes.ajax_edit_disciplina, name='ajax_edit_disciplina'),
    path('ajax/estatuto/disciplina/<int:pk>/delete/', views_em_secpes.ajax_delete_disciplina, name='ajax_delete_disciplina'),

    path('ajax/estatuto/dia/add/', views_em_secpes.ajax_add_dia, name='ajax_add_dia'),
    path('ajax/estatuto/dia/<int:pk>/edit/', views_em_secpes.ajax_edit_dia, name='ajax_edit_dia'),
    path('ajax/estatuto/dia/<int:pk>/delete/', views_em_secpes.ajax_delete_dia, name='ajax_delete_dia'),

    path('ajax/estatuto/listar_pessoas/', views_em_secpes.ajax_listar_pessoas_estatuto, name='ajax_listar_pessoas_estatuto'),
    path('ajax/estatuto/atribuir/', views_em_secpes.ajax_atribuir_estatuto, name='ajax_atribuir_estatuto'),
    path('ajax/estatuto/editar/<int:user_id>/', views_em_secpes.ajax_editar_estatuto, name='ajax_editar_estatuto'),

    # Secretaria - Situações Diárias - Lista
    path('em/secpes/pessoal/situacoes_diarias/lista/',
         views_em_secpes.em_secpes_situacoes_diarias_lista,
         name='em_secpes_situacoes_diarias_lista'),

    # Secretaria - Situações Diárias - Mapa Diário
    path('em/secpes/pessoal/situacoes_diarias/mapa_diario/',
         views_em_secpes_mapa_diario.em_secpes_situacoes_diarias_mapa_diario,
         name='em_secpes_situacoes_diarias_mapa_diario'),

    # Secretaria - Situações Diárias - Mapa Diário Manual
    path('em/secpes/pessoal/situacoes_diarias/mapa_diario/manual/',
         views_em_secpes_mapa_diario.em_secpes_situacoes_diarias_mapa_diario_manual,
         name='em_secpes_situacoes_diarias_mapa_diario_manual'),

    # Secretaria - Situações Diárias - Mapa Diário - Anexo Extra
    path('em/secpes/pessoal/situacoes_diarias/mapa_diario/folha_extra/',
         views_em_secpes_mapa_diario.em_secpes_situacoes_diarias_mapa_diario_folha_extra,
         name='em_secpes_situacoes_diarias_mapa_diario_folha_extra'),

    # Secretaria - Situações Diárias - Autorizar/Verificar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/<int:pkk>/autorizar_verificar/',
         views_em_secpes.em_secpes_situacoes_diarias_autorizar_verificar,
         name='em_secpes_situacoes_diarias_autorizar_verificar'),

    # Secretaria - Situações Diárias - Editar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/<int:pkk>/editar/',
         views_em_secpes.em_secpes_situacoes_diarias_editar,
         name='em_secpes_situacoes_diarias_editar'),

    # Secretaria - Situações Diárias - Apagar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/<int:pkk>/apagar/',
         views_em_secpes.em_secpes_situacoes_diarias_apagar,
         name='em_secpes_situacoes_diarias_apagar'),

    # SERVIÇOS

    # Secretaria - Situação Diária - Serviço - Externo - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/servico/externo/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_servico_externo,
         name='em_secpes_situacoes_diarias_individual_servico_externo'),

    # Secretaria - Situação Diária - Serviço - Interno - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/servico/interno/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_servico_interno,
         name='em_secpes_situacoes_diarias_individual_servico_interno'),

    # LICENÇAS

    # Secretaria - Situação Diária - Licença - Para Férias - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/para_ferias/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_licenca_para_ferias_adicionar,
         name='em_secpes_situacoes_diarias_individual_licenca_para_ferias_adicionar'),

    # Secretaria - Situação Diária - Licença - Para Férias - Civis - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/para_ferias/civis/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_licenca_para_ferias_civis_adicionar,
         name='em_secpes_situacoes_diarias_individual_licenca_para_ferias_civis_adicionar'),

    # Secretaria - Situação Diária - Licença - Por Mérito (Com Dispensa de Serviços) - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/por_merito_com_dispensa/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_por_merito_com_dispensa_adicionar,
         name='em_secpes_situacoes_diarias_licenca_por_merito_com_dispensa_adicionar'),

    # Secretaria - Situação Diária - Licença - Por Mérito (Sem Dispensa de Serviços) - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/por_merito_sem_dispensa/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_por_merito_sem_dispensa_adicionar,
         name='em_secpes_situacoes_diarias_licenca_por_merito_sem_dispensa_adicionar'),

    # Secretaria - Situação Diária - Licença - JHI - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/de_junta_medica/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_junta_medica_jhi,
         name='em_secpes_situacoes_diarias_licenca_junta_medica_jhi'),

    # Secretaria - Situações Diárias - Falecimento de Familiar - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/por_casamento/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_casamento,
         name='em_secpes_situacoes_diarias_licenca_casamento'),

    # Secretaria - Situações Diárias - Casamento - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/falecimento_familiar/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_falecimento_familiar,
         name='em_secpes_situacoes_diarias_licenca_falecimento_familiar'),

    # Secretaria - Situações Diárias - Registada - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/registada/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_registada,
         name='em_secpes_situacoes_diarias_licenca_registada'),

    # Secretaria - Situações Diárias - Por Proteção na Parentalidade - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/protecao_parentalidade/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_protecao_parentalidade,
         name='em_secpes_situacoes_diarias_licenca_protecao_parentalidade'),

    # Secretaria - Situações Diárias - Motivo de Transferência - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/motivo_transferencia/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_motivo_transferencia,
         name='em_secpes_situacoes_diarias_licenca_motivo_transferencia'),

    # Secretaria - Situações Diárias - Para Estudos - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/para_estudos/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_para_estudos,
         name='em_secpes_situacoes_diarias_licenca_para_estudos'),

    # Secretaria - Situações Diárias - Especial - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/especial/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_especial,
         name='em_secpes_situacoes_diarias_licenca_especial'),

    # Secretaria - Situações Diárias - Ilimitada - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/ilimitada/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_ilimitada,
         name='em_secpes_situacoes_diarias_licenca_ilimitada'),

    # Secretaria - Situações Diárias - Outras - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licenca/outras/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_outras,
         name='em_secpes_situacoes_diarias_licenca_outras'),

    # DISPENSAS

    # Secretaria - Situações Diárias - Dispensa - Com Dispensa de Serviços - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/dispensa/com_dispensa_servicos/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_dispensa_com,
         name='em_secpes_situacoes_diarias_individual_dispensa_com'),

    # Secretaria - Situações Diárias - Dispensa - Sem Dispensa de Serviços - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/dispensa/sem_dispensa_servicos/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_dispensa_sem,
         name='em_secpes_situacoes_diarias_individual_dispensa_sem'),

    # GUIA DE MARCHA

    # Secretaria - Situações Diárias - Guia de Marcha - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/guia_marcha/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_guia_marcha,
         name='em_secpes_situacoes_diarias_individual_guia_marcha'),

    # DILIGÊNCIA

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/diligencia/outras/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_diligencia_outras,
         name='em_secpes_situacoes_diarias_individual_diligencia_outras'),

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/diligencia/fnd/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_diligencia_fnd,
         name='em_secpes_situacoes_diarias_individual_diligencia_fnd'),

    # Secretaria - Situações Diárias - Diligência - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/diligencia/curso_estagio/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_diligencia_curso_estagio,
         name='em_secpes_situacoes_diarias_individual_diligencia_curso_estagio'),

    # CURSO/ESTÁGIO

    # Secretaria - Situações Diárias - Curso/Estágio Externo - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/curso_estagio/externo/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_curso_estagio_externo,
         name='em_secpes_situacoes_diarias_individual_curso_estagio_externo'),

    # Secretaria - Situações Diárias - Curso/Estágio Interno - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/curso_estagio/interno/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_curso_estagio_interno,
         name='em_secpes_situacoes_diarias_individual_curso_estagio_interno'),

    # CONSULTA EXTERNA

    # Secretaria - Situações Diárias - Consulta - Externa - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/consulta_externa/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_consulta_externa,
         name='em_secpes_situacoes_diarias_individual_consulta_externa'),

    # CONVALESCENÇA

    # Secretaria - Situações Diárias - Convalescença Externo - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/convalescenca/domicilio/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_convalescenca_domicilio,
         name='em_secpes_situacoes_diarias_individual_convalescenca_domicilio'),

    # Secretaria - Situações Diárias - Convalescença Unidade - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/convalescenca/unidade/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_convalescenca_unidade,
         name='em_secpes_situacoes_diarias_individual_convalescenca_unidade'),

    # CIT

    # Secretaria - Situações Diárias - CIT - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/cit/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_cit,
         name='em_secpes_situacoes_diarias_individual_cit'),

    # BAIXA HOSPITALAR

    # Secretaria - Situações Diárias - Baixa Hospitalar - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/baixa_hospitalar/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_baixa_hospitalar,
         name='em_secpes_situacoes_diarias_individual_baixa_hospitalar'),

    # AUSENCIA S/L

    # Secretaria - Situações Diárias - Ausência S/L - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/ausencia_sl/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_ausente_sem_licenca,
         name='em_secpes_situacoes_diarias_individual_ausente_sem_licenca'),

    # PRESO/DETIDO

    # Secretaria - Situações Diárias - Preso/Detido - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/preso_detido/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_preso_detido,
         name='em_secpes_situacoes_diarias_individual_preso_detido'),

    # FALTAS (CIVIS)

    # Secretaria - Situações Diárias - Faltas (Civis) - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/faltas_civis/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_faltas_civis,
         name='em_secpes_situacoes_diarias_individual_faltas_civis'),

    # LICENÇAS

    # Secretaria - Situações Diárias - Passaporte de Licença Manual
    path('em/secpes/pessoal/situacoes_diarias/passaporte_licenca_manual/',
         views_em_secpes.em_secpes_situacoes_diarias_passaporte_licenca_manual,
         name='em_secpes_situacoes_diarias_passaporte_licenca_manual'),

    # Secretaria - Situações Diárias - Autorizar/Verificar - Passaporte de Licença
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/<int:pkk>/autorizar_verificar/passaporte_licenca/',
         views_em_secpes.em_secpes_situacoes_diarias_licenca_passaporte,
         name='em_secpes_situacoes_diarias_licenca_passaporte'),

    # Secretaria - Situações Diárias - Individual - Autorizar/Verificar - Passaporte de Licença
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/<int:pkk>/autorizar_verificar/passaporte_licenca/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_licenca_passaporte,
         name='em_secpes_situacoes_diarias_individual_licenca_passaporte'),

    # LICENÇAS QUE COMEÇAM DENTRO DE 10 DIAS

    # Secretaria - Situações Diárias - Proximas Licenças - Lista
    path('em/secpes/pessoal/situacoes_diarias/licencas/proximas_licencas/',
         views_em_secpes.em_secpes_situacoes_diarias_proximas_licencas_lista,
         name='em_secpes_situacoes_diarias_proximas_licencas_lista'),

    # Secretaria - Situações Diárias - Proximas Licenças - Autorização/Verificação
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/licencas/<int:pkk>/proximas_licencas/autorizar_verificar/',
         views_em_secpes.em_secpes_situacoes_diarias_proximas_licencas_autorizar_verificar,
         name='em_secpes_situacoes_diarias_proximas_licencas_autorizar_verificar'),

    # LANÇAMENTO EM ORDEM DE SERVIÇO

    # INÍCIO

    # Secretaria - Situações Diárias - Lançamento em OS - Início
    path('em/secpes/pessoal/situacoes_diarias/licencas/lancamento_os/inicio/lista/',
         views_em_secpes.em_secpes_situacoes_diarias_lancamento_os_inicio_lista,
         name='em_secpes_situacoes_diarias_lancamento_os_inicio_lista'),

    # Secretaria - Situações Diárias - Lançamento em OS - Início - Autorização/Verificação
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/licencas/<int:pkk>/lancamento_os/inicio/autorizar_verificar/',
         views_em_secpes.em_secpes_situacoes_diarias_lancamento_os_inicio_autorizar_verificar,
         name='em_secpes_situacoes_diarias_lancamento_os_inicio_autorizar_verificar'),

    # APRESENTAÇÃO

    # Secretaria - Situações Diárias - Lançamento em OS - Apresentação
    path('em/secpes/pessoal/situacoes_diarias/licencas/lancamento_os/apresentacao/lista/',
         views_em_secpes.em_secpes_situacoes_diarias_lancamento_os_apresentacao_lista,
         name='em_secpes_situacoes_diarias_lancamento_os_apresentacao_lista'),

    # Secretaria - Situações Diárias - Lançamento em OS - Apresentação - Autorização/Verificação
    path(
        'em/secpes/pessoal/<int:pk>/situacoes_diarias/licencas/<int:pkk>/lancamento_os/apresentacao/autorizar_verificar/',
        views_em_secpes.em_secpes_situacoes_diarias_lancamento_os_apresentacao_autorizar_verificar,
        name='em_secpes_situacoes_diarias_lancamento_os_apresentacao_autorizar_verificar'),

    # SITUAÇÕES DIÁRIAS INDIVIDUAIS

    # Secretaria - Situações Diárias - Individual - Lista
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/lista/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_lista,
         name='em_secpes_situacoes_diarias_individual_lista'),

    # Secretaria - Situações Diárias - Individual - Lista Global
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/lista/global/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_lista_global,
         name='em_secpes_situacoes_diarias_individual_lista_global'),

    # Secretaria - Situações Diárias - Individual - Licenças Anuladas
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/licencas_anuladas/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_lista_licencas_anuladas,
         name='em_secpes_situacoes_diarias_individual_lista_licencas_anuladas'),

    # Secretaria - Situações Diárias - Individual - Autorização/Verificação
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/<int:pkk>/autorizar_verificar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_autorizar_verificar,
         name='em_secpes_situacoes_diarias_individual_autorizar_verificar'),

    # Secretaria - Situações Diárias - Individual - Editar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/<int:pkk>/editar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_editar,
         name='em_secpes_situacoes_diarias_individual_editar'),

    # Secretaria - Pessoas Vinculadas - Situação Diária - Individual - Apagar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/<int:pkk>/apagar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_apagar,
         name='em_secpes_situacoes_diarias_individual_apagar'),

    # GESTÃO

    # COLETIVO - GESTÃO - LICENÇA PARA FÉRIAS

    # Secretaria - Situação Diária - Gestão Férias - Indicações
    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/indicacoes/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_indicacoes,
         name='em_secpes_situacoes_diarias_gestao_ferias_indicacoes'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Adicionar
    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/indicacoes/adicionar/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_indicacoes_adicionar,
         name='em_secpes_situacoes_diarias_gestao_ferias_indicacoes_adicionar'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Editar
    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/indicacoes/<int:pk>/editar/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_indicacoes_editar,
         name='em_secpes_situacoes_diarias_gestao_ferias_indicacoes_editar'),

    # Secretaria - Situação Diária - Gestão Férias - Indicações - Apagar
    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/indicacoes/<int:pk>/apagar/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_indicacoes_apagar,
         name='em_secpes_situacoes_diarias_gestao_ferias_indicacoes_apagar'),

    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/atribuicao_dias/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_atribuicao_dias,
         name='em_secpes_situacoes_diarias_gestao_ferias_atribuicao_dias'),

    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/resumo/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_resumo,
         name='em_secpes_situacoes_diarias_gestao_ferias_resumo'),

    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/resumo/imprimir/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir,
         name='em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo - Global - Imprimir Férias Gozadas
    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/resumo/imprimir/gozadas/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir_gozadas,
         name='em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir_gozadas'),

    # Secretaria - Situação Diária - Gestão Férias - Resumo - Global - Imprimir Férias Não Gozadas
    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/resumo/imprimir/nao_gozadas/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir_nao_gozadas,
         name='em_secpes_situacoes_diarias_gestao_ferias_resumo_imprimir_nao_gozadas'),

    # Secretaria - Situação Diária - Gestão Férias - Planeamento de Férias - Intervalos
    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/planeamento/intervalos/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_planeamento_ferias_intervalos,
         name='em_secpes_situacoes_diarias_planeamento_ferias_intervalos'),

    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/planeamento/intervalos/adicionar/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_planeamento_ferias_intervalos_adicionar,
         name='em_secpes_situacoes_diarias_planeamento_ferias_intervalos_adicionar'),

    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/planeamento/intervalos/<int:pk>/editar/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_planeamento_ferias_intervalos_editar,
         name='em_secpes_situacoes_diarias_planeamento_ferias_intervalos_editar'),

    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/planeamento/intervalos/<int:pk>/apagar/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_planeamento_ferias_intervalos_apagar,
         name='em_secpes_situacoes_diarias_planeamento_ferias_intervalos_apagar'),

    path('em/secpes/pessoal/situacoes_diarias/gestao_ferias/planeamento/percentagens/editar/',
         views_em_secpes_gestao_ferias.em_secpes_situacoes_diarias_planeamento_ferias_percentagens_editar,
         name='em_secpes_situacoes_diarias_planeamento_ferias_percentagens_editar'),

    # INDIVIDUAL - GESTÃO - LICENÇA PARA FÉRIAS

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias,
         name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Adicionar
    path(
        'em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/adicionar/',
        views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar,
        name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Editar
    path(
        'em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/<int:pkk>/editar/',
        views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_editar,
        name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Licença Para Férias - Controlo Anual - Apagar
    path(
        'em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/controlo_anual/<int:pkk>/apagar/',
        views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_apagar,
        name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_controlo_anual_apagar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_adicionar,
         name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Civis - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/licenca_para_ferias/civis/adicionar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_civis_adicionar,
         name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_civis_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Autorizar/Verificar
    path(
        'em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/autorizar_verificar/',
        views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_autorizar_verificar,
        name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Editar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/editar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_editar,
         name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Situação - Licença Para Férias - Apagar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/<int:pkk>/gestao/licenca_para_ferias/apagar/',
         views_em_secpes.em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_apagar,
         name='em_secpes_situacoes_diarias_individual_gestao_licenca_para_ferias_apagar'),

    # ALIMENTAÇÃO DA SUBUNIDADE

    # Alimentação
    path('em/secpes/pessoal/alimentacao/',
         views_em_secpes_alimentacao.em_secpes_pessoal_alimentacao,
         name='em_secpes_pessoal_alimentacao'),

    # Alimentação a Dinheiro - Lista
    path('em/secpes/pessoal/alimentacao/a_dinheiro/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_dinheiro_lista,
         name='em_secpes_alimentacao_dinheiro_lista'),

    # Alimentação a Dinheiro - Editar
    path('em/secpes/pessoal/<int:pk>/alimentacao/a_dinheiro/editar/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_dinheiro_editar,
         name='em_secpes_alimentacao_dinheiro_editar'),

    # Alimentação - Controlo de Marcações - Semanas - Lista
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/lista/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas,
         name='em_secpes_pessoal_controlo_marcacoes_semanas'),

    # Alimentação - Controlo de Marcações - Semanas - Lista Global
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/lista/global/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas_global,
         name='em_secpes_pessoal_controlo_marcacoes_semanas_global'),

    # Alimentação - Marcações Semanais - Dia 1
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_um/lista/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas_dia_um,
         name='em_secpes_pessoal_controlo_marcacoes_semanas_dia_um'),

    # Alimentação - Marcações Semanais - Dia 2
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_dois/lista/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas_dia_dois,
         name='em_secpes_pessoal_controlo_marcacoes_semanas_dia_dois'),

    # Alimentação - Marcações Semanais - Dia 3
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_tres/lista/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas_dia_tres,
         name='em_secpes_pessoal_controlo_marcacoes_semanas_dia_tres'),

    # Alimentação - Marcações Semanais - Dia 4
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_quatro/lista/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas_dia_quatro,
         name='em_secpes_pessoal_controlo_marcacoes_semanas_dia_quatro'),

    # Alimentação - Marcações Semanais - Dia 2
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_cinco/lista/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas_dia_cinco,
         name='em_secpes_pessoal_controlo_marcacoes_semanas_dia_cinco'),

    # Alimentação - Marcações Semanais - Dia 2
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_seis/lista/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas_dia_seis,
         name='em_secpes_pessoal_controlo_marcacoes_semanas_dia_seis'),

    # Alimentação - Marcações Semanais - Dia 2
    path('em/secpes/pessoal/alimentacao/controlo_marcacoes/semanas/<int:pk>/dia_sete/lista/',
         views_em_secpes_alimentacao.em_secpes_pessoal_controlo_marcacoes_semanas_dia_sete,
         name='em_secpes_pessoal_controlo_marcacoes_semanas_dia_sete'),

    # ALIMENTAÇÃO INDIVIDUAL - SUBUNIDADE

    # Alimentação - Controlo Semanal
    path('em/secpes/pessoal/<int:pkkk>/alimentacao/controlo_semanal/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_controlo_semanal,
         name='em_secpes_alimentacao_controlo_semanal'),

    # Alimentação - Controlo Semanal - Global
    path('em/secpes/pessoal/<int:pkkk>/alimentacao/controlo_semanal/global/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_controlo_semanal_global,
         name='em_secpes_alimentacao_controlo_semanal_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('em/secpes/pessoal/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/marcacao/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_controlo_semanal_marcacao,
         name='em_secpes_alimentacao_controlo_semanal_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('em/secpes/pessoal/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/marcacao/<int:pkk>/editar/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_controlo_semanal_marcacao_editar,
         name='em_secpes_alimentacao_controlo_semanal_marcacao_editar'),

    # ALIMENTAÇÃO COLETIVO - SUBUNIDADE

    # Alimentação - Controlo Semanal
    path('em/secpes/pessoal/<int:pkkk>/alimentacao/controlo_semanal/coletivo/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_controlo_semanal_coletivo,
         name='em_secpes_alimentacao_controlo_semanal_coletivo'),

    # Alimentação - Controlo Semanal - Global
    path('em/secpes/pessoal/<int:pkkk>/alimentacao/controlo_semanal/coletivo/global/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_controlo_semanal_coletivo_global,
         name='em_secpes_alimentacao_controlo_semanal_coletivo_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('em/secpes/pessoal/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/coletivo/marcacao/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_controlo_semanal_coletivo_marcacao,
         name='em_secpes_alimentacao_controlo_semanal_coletivo_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('em/secpes/pessoal/<int:pkkk>/alimentacao/controlo_semanal/<int:pk>/coletivo/marcacao/<int:pkk>/editar/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_controlo_semanal_coletivo_marcacao_editar,
         name='em_secpes_alimentacao_controlo_semanal_coletivo_marcacao_editar'),

    # GESTÃO DE DIAS DE MÉRITO/DISPENSA

    # COLETIVO

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Lista
    path('em/secpes/pessoal/situacoes_diarias/gestao/merito_dispensa/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Lista Global
    path('em/secpes/pessoal/situacoes_diarias/gestao/merito_dispensa/global/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista_global,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_lista_global'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Editar
    path('em/secpes/pessoal/situacoes_diarias/gestao/<int:pk>/merito_dispensa/editar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_editar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_editar'),

    # Secretaria - Situação Diária - Coletivo - Gestão - Mérito/Dispensa - Apagar
    path('em/secpes/pessoal/situacoes_diarias/gestao/<int:pk>/merito_dispensa/apagar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_apagar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_apagar'),

    # INDIVIDUAL

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Lista
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Lista Global
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/global/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_global,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_global'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/merito_dispensa/adicionar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_adicionar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Editar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_dispensa/editar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_editar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito/Dispensa - Apagar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_dispensa/apagar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_apagar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_dispensa_individual_apagar'),

    # MÉRITO

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao,
         name='em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/adicionar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_adicionar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Autorizar/Verificar
    path(
        'em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/autorizar_verificar/',
        views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_verificar,
        name='em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Editar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/editar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_editar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito - Verificação - Apagar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito/<int:pkkk>/apagar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_apagar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_individual_verificacao_autorizar_apagar'),

    # MÉRITO - FND

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao,
         name='em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/adicionar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_adicionar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Autorizar/Verificar
    path(
        'em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/autorizar_verificar/',
        views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_verificar,
        name='em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Editar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/editar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_editar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Mérito FND - Verificação - Apagar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/merito_fnd/<int:pkkk>/apagar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_apagar,
         name='em_secpes_pessoas_vinculadas_gestao_merito_fnd_individual_verificacao_autorizar_apagar'),

    # DISPENSA

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao,
         name='em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Adicionar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/adicionar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_adicionar,
         name='em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_adicionar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Autorizar/Verificar
    path(
        'em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/autorizar_verificar/',
        views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_verificar,
        name='em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_verificar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Editar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/editar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_editar,
         name='em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_editar'),

    # Secretaria - Situação Diária - Individual - Gestão - Dispensa - Verificação - Apagar
    path('em/secpes/pessoal/<int:pk>/situacoes_diarias/individual/gestao/<int:pkk>/dispensa/<int:pkkk>/apagar/',
         views_em_secpes_gestao_dias_merito_dispensa.em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_apagar,
         name='em_secpes_pessoas_vinculadas_gestao_dispensa_individual_verificacao_autorizar_apagar'),

    # ALIMENTAÇÃO - PEDIDO

    path('em/secpes/pessoal/alimentacao/pedido/',
         views_em_secpes_alimentacao.em_secpes_alimentacao_pedido,
         name='em_secpes_alimentacao_pedido'),

    # PESQUISAS

    path('em/secpes/pessoal/pesquisas/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas,
         name='em_secpes_pessoal_pesquisas'),

    path('em/secpes/pessoal/pesquisas/moradas/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_moradas,
         name='em_secpes_pessoal_pesquisas_moradas'),

    path('em/secpes/pessoal/pesquisas/contactos/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_contactos,
         name='em_secpes_pessoal_pesquisas_contactos'),

    # LISTAGENS

    path('em/secpes/pessoal/pesquisas/moradas/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_moradas_imprimir,
         name='em_secpes_pessoal_pesquisas_moradas_imprimir'),

    path('em/secpes/pessoal/pesquisas/contactos/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_contactos_imprimir,
         name='em_secpes_pessoal_pesquisas_contactos_imprimir'),

    path('em/secpes/pessoal/pesquisas/pessoas_vinculadas/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_pessoas_vinculadas_imprimir,
         name='em_secpes_pessoal_pesquisas_pessoas_vinculadas_imprimir'),

    path('em/secpes/pessoal/pesquisas/gmp_agps/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_gmp_agps_imprimir,
         name='em_secpes_pessoal_pesquisas_gmp_agps_imprimir'),

    path('em/secpes/pessoal/pesquisas/impedimentos/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_impedimentos_imprimir,
         name='em_secpes_pessoal_pesquisas_impedimentos_imprimir'),

    path('em/secpes/pessoal/pesquisas/aniversarios/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_aniversarios_imprimir,
         name='em_secpes_pessoal_pesquisas_aniversarios_imprimir'),

    path('em/secpes/pessoal/pesquisas/cartas_conducao/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_cartas_conducao_imprimir,
         name='em_secpes_pessoal_pesquisas_cartas_conducao_imprimir'),

    path('em/secpes/pessoal/pesquisas/documentos_validades/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_documentos_validades,
         name='em_secpes_pessoal_pesquisas_documentos_validades'),

    path('em/secpes/pessoal/pesquisas/cartao_cidadao_validade/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_documentos_cartao_cidadao_validade,
         name='em_secpes_pessoal_pesquisas_documentos_cartao_cidadao_validade'),

    path('em/secpes/pessoal/pesquisas/bim_cim_validade/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_documentos_bim_cim_validade,
         name='em_secpes_pessoal_pesquisas_documentos_bim_cim_validade'),

    path('em/secpes/pessoal/pesquisas/cartao_adm_validade/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_documentos_adm_validade,
         name='em_secpes_pessoal_pesquisas_documentos_adm_validade'),

    path('em/secpes/pessoal/pesquisas/carta_militar_validade/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_documentos_carta_conducao_militar_validade,
         name='em_secpes_pessoal_pesquisas_documentos_carta_conducao_militar_validade'),

    path('em/secpes/pessoal/pesquisas/carta_civil_validade/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_documentos_carta_conducao_civil_validade,
         name='em_secpes_pessoal_em_secpes_pessoal_pesquisas_documentos_carta_conducao_civil_validade'),

    path('em/secpes/pessoal/pesquisas/cursos/imprimir/',
         views_em_secpes_pesquisas.em_secpes_pessoal_pesquisas_cursos_imprimir,
         name='em_secpes_pessoal_pesquisas_cursos_imprimir'),

    # controlo Faltas Civis

    path('em/secpes/pessoal/situacoes_diarias/faltas_civis/', views_em_secpes_controlo_faltas_civis.em_secpes_controlo_faltas_civis, name='em_secpes_controlo_faltas_civis'),

    # Controlo

    path('em/secpes/pessoal/controlo/', views_em_secpes_controlo.em_secpes_pessoal_controlo, name='em_secpes_pessoal_controlo'),

    path('em/secpes/pessoal/controlo/medalhas/', views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas, name='em_secpes_pessoal_controlo_medalhas'),

    # Medalhas - Medalha de Comportamento Exemplar

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce,
        name='em_secpes_pessoal_controlo_medalhas_mce'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/ajax/<int:pk>/form/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_form_ajax,
        name='em_secpes_pessoal_controlo_medalhas_mce_form_ajax'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/ajax/<int:pk>/form/<int:pkk>/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_form_ajax,
        name='em_secpes_pessoal_controlo_medalhas_mce_form_editar_ajax'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/ajax/<int:pk>/descontos/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_descontos_modal_ajax,
        name='em_secpes_pessoal_controlo_medalhas_mce_descontos_modal_ajax'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/ajax/<int:pk>/descontos/form/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_desconto_form_ajax,
        name='em_secpes_pessoal_controlo_medalhas_mce_desconto_form_ajax'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/ajax/<int:pk>/descontos/form/<int:pkk>/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_desconto_form_ajax,
        name='em_secpes_pessoal_controlo_medalhas_mce_desconto_form_editar_ajax'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/ajax/<int:pk>/descontos/<int:pkk>/apagar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_desconto_apagar_ajax,
        name='em_secpes_pessoal_controlo_medalhas_mce_desconto_apagar_ajax'
    ),

    # Rotas antigas mantidas só para compatibilidade.
    # O template novo já não usa estas páginas.

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/<int:pk>/adicionar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_adicionar,
        name='em_secpes_pessoal_controlo_medalhas_mce_adicionar'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/<int:pk>/<int:pkk>/editar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_editar,
        name='em_secpes_pessoal_controlo_medalhas_mce_editar'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/<int:pk>/descontos_tempo/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo,
        name='em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/<int:pk>/descontos_tempo/adicionar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_adicionar,
        name='em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_adicionar'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/<int:pk>/descontos_tempo/<int:pkk>/editar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_editar,
        name='em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_editar'
    ),

    path(
        'em/secpes/pessoal/controlo/medalhas/mce/<int:pk>/descontos_tempo/<int:pkk>/apagar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_apagar,
        name='em_secpes_pessoal_controlo_medalhas_mce_descontos_tempo_apagar'
    ),

    path(
        "em/secpes/pessoal/controlo/medalhas/",
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas,
        name="em_secpes_pessoal_controlo_medalhas"
    ),

    path(
        "em/secpes/pessoal/controlo/medalhas/global/",
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_global,
        name="em_secpes_pessoal_controlo_medalhas_global"
    ),

    path(
        "em/secpes/pessoal/controlo/medalhas/ajax/<int:pk>/detalhes/",
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_detalhes_ajax,
        name="em_secpes_pessoal_controlo_medalhas_detalhes_ajax"
    ),

    path(
        "em/secpes/pessoal/controlo/medalhas/ajax/<int:pk>/form/",
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_form_ajax,
        name="em_secpes_pessoal_controlo_medalhas_form_ajax"
    ),

    path(
        "em/secpes/pessoal/controlo/medalhas/ajax/<int:pk>/form/<int:pkk>/",
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_form_ajax,
        name="em_secpes_pessoal_controlo_medalhas_form_editar_ajax"
    ),

    path(
        "em/secpes/pessoal/controlo/medalhas/ajax/<int:pk>/apagar/<int:pkk>/",
        views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_apagar_ajax,
        name="em_secpes_pessoal_controlo_medalhas_apagar_ajax"
    ),

    path('em/secpes/pessoal/controlo/medalhas/pesquisa/geral/', views_em_secpes_controlo.em_secpes_pessoal_controlo_medalhas_pesquisa_geral, name='em_secpes_pessoal_controlo_medalhas_pesquisa_geral'),

    path('em/secpes/pessoal/controlo/justica_disciplina/', views_em_secpes_controlo.em_secpes_pessoal_controlo_justica_disciplina_condecoracoes_louvores, name='em_secpes_pessoal_controlo_justica_disciplina_condecoracoes_louvores'),

    path(
        'em/secpes/pessoal/controlo/justica_disciplina/lista_louvores/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_justica_disciplina_condecoracoes_louvores_lista,
        name='em_secpes_pessoal_controlo_justica_disciplina_condecoracoes_louvores_lista'
    ),

    path(
        'em/secpes/pessoal/controlo/justica_disciplina/resumo_louvores/',
        views_em_secpes.em_secpes_pessoal_resumo_louvores,
        name='em_secpes_pessoal_resumo_louvores'
    ),

    path('em/secpes/pessoal/controlo/outros/aniversarios_mensais/', views_em_secpes_controlo.em_secpes_pessoal_controlo_aniversarios_mensais, name='em_secpes_pessoal_controlo_aniversarios_mensais'),

    path('em/secpes/pessoal/administracao/utilizadores/controlo_licencas/para_ferias/sig/', views_em_secpes.em_secpes_administracao_controlo_licencas_para_ferias_sig, name='em_secpes_administracao_controlo_licencas_para_ferias_sig'),
    path('em/secpes/pessoal/administracao/utilizadores/controlo_licencas/para_ferias/por_lancar/sig/', views_em_secpes.em_secpes_administracao_controlo_licencas_para_ferias_por_lancar_sig, name='em_secpes_administracao_controlo_licencas_para_ferias_por_lancar_sig'),

    path('em/secpes/pessoal/administracao/utilizadores/<int:pk>/controlo_licencas/para_ferias/<int:pkk>/sig_verificar/', views_em_secpes.em_secpes_administracao_controlo_licencas_para_ferias_sig_verificar, name='em_secpes_administracao_controlo_licencas_para_ferias_sig_verificar'),

    # Matricula

    path('em/secpes/matricula/', views_em_secpes_matricula.em_secpes_matricula, name='em_secpes_matricula'),
    path('em/secpes/matricula/louvores_condecoracoes/verificacao_louvor/', views_em_secpes_matricula.em_secpes_matricula_verificacao_louvor, name='em_secpes_matricula_verificacao_louvor'),

    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao,
        name="em_secpes_pessoal_controlo_atavio_apresentacao",
    ),

    # AJAX
    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/<int:pessoa_id>/modal_add/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao_modal_add,
        name="em_secpes_pessoal_controlo_atavio_apresentacao_modal_add",
    ),
    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/<int:pessoa_id>/add/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao_add,
        name="em_secpes_pessoal_controlo_atavio_apresentacao_add",
    ),
    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/<int:pessoa_id>/modal_listar_pessoa/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao_modal_listar_pessoa,
        name="em_secpes_pessoal_controlo_atavio_apresentacao_modal_listar_pessoa",
    ),
    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/modal_listar_todas/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao_modal_listar_todas,
        name="em_secpes_pessoal_controlo_atavio_apresentacao_modal_listar_todas",
    ),

    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/modal_edit/<int:infracao_id>/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao_modal_edit,
        name="em_secpes_pessoal_controlo_atavio_apresentacao_modal_edit",
    ),
    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/edit/<int:infracao_id>/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao_edit,
        name="em_secpes_pessoal_controlo_atavio_apresentacao_edit",
    ),
    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/delete/<int:infracao_id>/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao_delete,
        name="em_secpes_pessoal_controlo_atavio_apresentacao_delete",
    ),

    path(
        "em/secpes/pessoal/controlo/atavio_apresentacao/refresh/",
        views_em_secpes.em_secpes_pessoal_controlo_atavio_apresentacao_refresh,
        name="em_secpes_pessoal_controlo_atavio_apresentacao_refresh",
    ),

    path(
        'gestao/em/secpes/pessoal/dashboard/alteracao-massa/modal/',
        views_em_secpes_dashboard.ajax_dashboard_alteracao_massa_modal,
        name='ajax_dashboard_alteracao_massa_modal'
    ),
    path(
        'gestao/em/secpes/pessoal/dashboard/alteracao-massa/gravar/',
        views_em_secpes_dashboard.ajax_dashboard_alteracao_massa_gravar,
        name='ajax_dashboard_alteracao_massa_gravar'
    ),

    path(
        'em/secpes/pessoal/administracao/utilizadores/editar-situacao-atual/modal/',
        views_em_secpes.em_secpes_pessoal_administracao_utilizadores_editar_situacao_atual_modal,
        name='em_secpes_pessoal_administracao_utilizadores_editar_situacao_atual_modal'
    ),

    path(
        'em/secpes/pessoal/administracao/utilizadores/editar-situacao-atual/guardar/',
        views_em_secpes.em_secpes_pessoal_administracao_utilizadores_editar_situacao_atual_guardar,
        name='em_secpes_pessoal_administracao_utilizadores_editar_situacao_atual_guardar'
    ),

    path(
        'em/secpes/pessoal/administracao/utilizadores/editar-colocacao/modal/',
        views_em_secpes.em_secpes_pessoal_administracao_utilizadores_editar_colocacao_modal,
        name='em_secpes_pessoal_administracao_utilizadores_editar_colocacao_modal'
    ),

    path(
        'em/secpes/pessoal/administracao/utilizadores/editar-colocacao/guardar/',
        views_em_secpes.em_secpes_pessoal_administracao_utilizadores_editar_colocacao_guardar,
        name='em_secpes_pessoal_administracao_utilizadores_editar_colocacao_guardar'
    ),

    path(
        'em/secpes/pessoal/administracao/utilizadores/apagar-em-massa/',
        views_em_secpes.em_secpes_pessoal_administracao_utilizadores_apagar_em_massa,
        name='em_secpes_pessoal_administracao_utilizadores_apagar_em_massa'
    ),

    # GESTÃO EFETIVOS

    path('em/secpes/pessoal/gestao_efetivos/',
         views_em_secpes_gestao_efetivos.em_secpes_pessoal_gestao_efetivos,
         name='em_secpes_pessoal_gestao_efetivos'),

    path('em/secpes/pessoal/gestao_efetivos/previsao_efetivo/',
         views_em_secpes_gestao_efetivos.em_secpes_pessoal_gestao_efetivos_previsao_efetivo,
         name='views_em_secpes_gestao_efetivos'),

    path(
        'em/secpes/pessoal/gestao_efetivos/previsao_efetivo/',
        views_em_secpes_gestao_efetivos.em_secpes_pessoal_gestao_efetivos_previsao_efetivo,
        name='em_secpes_pessoal_gestao_efetivos_previsao_efetivo'
    ),

    path(
        'em/secpes/pessoal/gestao_efetivos/previsao_efetivo/lista/',
        views_em_secpes_gestao_efetivos.em_secpes_pessoal_gestao_efetivos_previsao_efetivo_lista,
        name='em_secpes_pessoal_gestao_efetivos_previsao_efetivo_lista'
    ),

    # Secretaria - Gestão - Condutores
    path('em/secpes/pessoal/gestao_efetivos/condutores/',
         views_em_secpes.em_secpes_pessoal_gestao_efetivos_condutores, name='em_secpes_pessoal_gestao_efetivos_condutores'),

    # Secretaria - Gestão - Impedimentos
    path('em/secpes/pessoal/gestao_efetivos/impedimentos/',
         views_em_secpes.em_secpes_pessoal_gestao_impedimentos, name='em_secpes_pessoal_gestao_impedimentos'),

    # Secretaria - Gestão - Impedimentos - Adicionar
    path('em/secpes/pessoal/gestao_efetivos/impedimentos/<int:pk>/impedimento/adicionar/',
         views_em_secpes.em_secpes_pessoal_gestao_impedimentos_adicionar,
         name='em_secpes_pessoal_gestao_impedimentos_adicionar'),

    # Secretaria - Gestão - Impedimentos - Editar
    path('em/secpes/pessoal/gestao_efetivos/impedimentos/<int:pk>/impedimento/<int:pkk>/editar/',
         views_em_secpes.em_secpes_pessoal_gestao_impedimentos_editar,
         name='em_secpes_pessoal_gestao_impedimentos_editar'),

    # Secretaria - Gestão - Impedimentos - Apagar
    path('em/secpes/pessoal/gestao_efetivos/impedimentos/<int:pk>/impedimento/<int:pkk>/apagar/',
         views_em_secpes.em_secpes_pessoal_gestao_impedimentos_apagar,
         name='em_secpes_pessoal_gestao_impedimentos_apagar'),

    path('em/secpes/pessoal/gestao_efetivos/requerimentos/',
         views_em_secpes.em_secpes_pessoal_gestao_efetivos_requerimentos, name='em_secpes_pessoal_gestao_efetivos_requerimentos'),

    path('em/secpes/pessoal/gestao_efetivos/<int:pk>/requerimentos/adicionar/',
         views_em_secpes.em_secpes_pessoal_gestao_efetivos_requerimentos_adicionar, name='em_secpes_pessoal_gestao_efetivos_requerimentos_adicionar'),

    path('em/secpes/pessoal/gestao_efetivos/<int:pk>/requerimentos/<int:pkk>/editar/',
         views_em_secpes.em_secpes_pessoal_gestao_efetivos_requerimentos_editar, name='em_secpes_pessoal_gestao_efetivos_requerimentos_editar'),

    path('em/secpes/pessoal/gestao_efetivos/<int:pk>/requerimentos/<int:pkk>/apagar/',
         views_em_secpes.em_secpes_pessoal_gestao_efetivos_requerimentos_apagar, name='em_secpes_pessoal_gestao_efetivos_requerimentos_apagar'),

    path('em/secpes/pessoal/gestao_efetivos/<int:pk>/requerimentos/<int:pkk>/mod16_geral/',
         views_em_secpes.em_secpes_pessoal_gestao_efetivos_requerimentos_mod16_geral, name='em_secpes_pessoal_gestao_efetivos_requerimentos_mod16_geral'),

    path('em/secpes/pessoal/gestao_efetivos/cursos_formacoes/',
         views_em_secpes.em_secpes_pessoal_controlo_cursos_formacoes, name='em_secpes_pessoal_controlo_cursos_formacoes'),

    path('em/secpes/pessoal/gestao_efetivos/cursos_formacoes/global/',
         views_em_secpes.em_secpes_pessoal_controlo_cursos_formacoes_global, name='em_secpes_pessoal_controlo_cursos_formacoes_global'),

    path('em/secpes/pessoal/gestao_efetivos/cursos_formacoes/adicionar/',
         views_em_secpes.em_secpes_pessoal_controlo_cursos_formacoes_adicionar, name='em_secpes_pessoal_controlo_cursos_formacoes_adicionar'),

    path('em/secpes/pessoal/gestao_efetivos/cursos_formacoes/<int:pk>/editar/',
         views_em_secpes.em_secpes_pessoal_controlo_cursos_formacoes_editar, name='em_secpes_pessoal_controlo_cursos_formacoes_editar'),

    path('em/secpes/pessoal/gestao_efetivos/cursos_formacoes/<int:pk>/apagar/',
         views_em_secpes.em_secpes_pessoal_controlo_cursos_formacoes_apagar, name='em_secpes_pessoal_controlo_cursos_formacoes_apagar'),

    path('em/secpes/pessoal/gestao_efetivos/cursos_formacoes/<int:pk>/pre_requisitos/',
         views_em_secpes.em_secpes_pessoal_controlo_cursos_formacoes_pre_requisitos, name='em_secpes_pessoal_controlo_cursos_formacoes_pre_requisitos'),

    path('em/secpes/pessoal/gestao_efetivos/cursos_formacoes/oferecimentos/lista/',
         views_em_secpes.em_secpes_pessoal_controlo_cursos_formacoes_oferecimentos_lista, name='em_secpes_pessoal_controlo_cursos_formacoes_oferecimentos_lista'),

    path(
        "em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/",
        views_em_secpes.em_secpes_gestao_efetivos_nomeacao_pessoal,
        name="em_secpes_gestao_efetivos_nomeacao_pessoal",
    ),
    path(
        "em/secpes/pessoal/gestao_efetivos/nomeacao_pessoal/administracao/",
        views_em_secpes.em_secpes_gestao_efetivos_nomeacao_pessoal_administracao,
        name="em_secpes_gestao_efetivos_nomeacao_pessoal_administracao",
    ),

    # Formação Académica
    path('em/secpes/pessoal/gestao_efetivos/formacao_academica/', views_em_secpes.em_secpes_pessoal_gestao_efetivos_formacao_academica,
         name='em_secpes_pessoal_gestao_efetivos_formacao_academica'),

    path('em/secpes/pessoal/gestao_efetivos/estatuto/', views_em_secpes.em_secpes_pessoal_gestao_efetivos_formacao_academica_estatuto, name='em_secpes_pessoal_gestao_efetivos_formacao_academica_estatuto'),

    # PROVAS DE APTIDÃO FISICA

    # EFM - PAFs - Lista - Ano Atual
    path('em/secpes/pessoal/gestao_efetivos/paf/', views_em_secpes_gestao_paf.em_secpes_pessoal_gestao_paf,
         name='em_secpes_pessoal_gestao_paf'),

    # EFM - PAFs - Individual - Adicionar
    path('em/secpes/pessoal/gestao_efetivos/paf/<int:pk>/adicionar/',
         views_em_secpes_gestao_paf.em_secpes_pessoal_gestao_paf_individual_adicionar,
         name='em_secpes_pessoal_gestao_paf_individual_adicionar'),

    # EFM - PAFs - Individual - Editar
    path('em/secpes/pessoal/gestao_efetivos/paf/<int:pkk>/individual/<int:pk>/editar/',
         views_em_secpes_gestao_paf.em_secpes_pessoal_gestao_paf_individual_editar,
         name='em_secpes_pessoal_gestao_paf_individual_editar'),

    # GESTÃO CONTRATUAL

    path('em/secpes/pessoal/gestao_efetivos/gestao_contratual/lista/',
         views_em_secpes_gestao_contratual.em_secpes_gestao_contratual_lista,
         name='em_secpes_gestao_contratual_lista'),

    path('em/secpes/pessoal/gestao_efetivos/gestao_contratual/ultimo_contrato/',
         views_em_secpes_gestao_contratual.em_secpes_gestao_contratual_ultimo_contrato,
         name='em_secpes_gestao_contratual_ultimo_contrato'),

    path('em/secpes/pessoal/gestao_efetivos/gestao_contratual/imprimir/',
         views_em_secpes_gestao_contratual.em_secpes_gestao_contratual_imprimir,
         name='em_secpes_gestao_contratual_imprimir'),

    path('em/secpes/pessoal/gestao_efetivos/gestao_contratual/<int:pk>/editar/',
         views_em_secpes_gestao_contratual.em_secpes_gestao_contratual_individual_editar,
         name='em_secpes_gestao_contratual_individual_editar'),

    path('em/secpes/pessoal/gestao_efetivos/gestao_contratual/<int:pk>/modelo_16/',
         views_em_secpes_gestao_contratual.em_secpes_gestao_contratual_individual_modelo_16,
         name='em_secpes_gestao_contratual_individual_modelo_16'),

    # GESTÃO CONTRATUAL (NOVO)

    path(
        'em/secpes/pessoal/gestao_efetivos/gestao_contratual/',
        views_em_secpes_gestao_contratual.em_secpes_gestao_contratual,
        name='em_secpes_gestao_contratual'
    ),
    path(
        'em/secpes/pessoal/gestao_efetivos/gestao_contratual/individual/',
        views_em_secpes_gestao_contratual.em_secpes_gestao_contratual_individual,
        name='em_secpes_gestao_contratual_individual'
    ),

    path(
        "gestao_contratual/<int:pk>/declaracao_renovacao/",
        views_em_secpes_gestao_contratual.gestao_contratual_declaracao_renovacao,
        name="gestao_contratual_declaracao_renovacao"
    ),

    path(
        "gestao_contratual/<int:pk>/declaracao_renovacao/",
        views_em_secpes_gestao_contratual.gestao_contratual_declaracao_renovacao,
        name="gestao_contratual_declaracao_renovacao"
    ),

    # ALTERAÇÕES INDIVIDUAIS

    # Página principal
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/",
        views_em_secpes_alteracoes_individuais.views_em_secpes_pessoal_gestao_efetivos_alteracoes_individuais,
        name="views_em_secpes_pessoal_gestao_efetivos_alteracoes_individuais",
    ),

    # Tabela alterações (AJAX)
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/tabela/",
        views_em_secpes_alteracoes_individuais.alteracoes_individuais_tabela,
        name="alteracoes_individuais_tabela",
    ),

    # CRUD Alterações (modais)
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/criar_modal/",
        views_em_secpes_alteracoes_individuais.alteracoes_individuais_criar_modal,
        name="alteracoes_individuais_criar_modal",
    ),
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/<int:pk>/editar_modal/",
        views_em_secpes_alteracoes_individuais.alteracoes_individuais_editar_modal,
        name="alteracoes_individuais_editar_modal",
    ),
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/<int:pk>/apagar_modal/",
        views_em_secpes_alteracoes_individuais.alteracoes_individuais_apagar_modal,
        name="alteracoes_individuais_apagar_modal",
    ),

    # Gestão Tipos (página)
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/gestao_tipos/",
        views_em_secpes_alteracoes_individuais.views_em_secpes_pessoal_gestao_efetivos_alteracoes_individuais_gestao_tipos,
        name="alteracoes_individuais_gestao_tipos_index",
    ),

    # Tabela tipos (AJAX)
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/gestao_tipos/tabela/",
        views_em_secpes_alteracoes_individuais.alteracoes_individuais_tipos_tabela,
        name="alteracoes_individuais_tipos_tabela",
    ),

    # CRUD Tipos (modais)
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/gestao_tipos/criar_modal/",
        views_em_secpes_alteracoes_individuais.alteracoes_individuais_tipo_criar_modal,
        name="alteracoes_individuais_tipo_criar_modal",
    ),
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/gestao_tipos/<int:pk>/editar_modal/",
        views_em_secpes_alteracoes_individuais.alteracoes_individuais_tipo_editar_modal,
        name="alteracoes_individuais_tipo_editar_modal",
    ),
    path(
        "em/secpes/pessoal/gestao_efetivos/alteracoes_individuais/gestao_tipos/<int:pk>/apagar_modal/",
        views_em_secpes_alteracoes_individuais.alteracoes_individuais_tipo_apagar_modal,
        name="alteracoes_individuais_tipo_apagar_modal",
    ),

    path(
        'em/secpes/pessoal/controlo/horario_civis/lista/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_horario_civis_lista,
        name='em_secpes_pessoal_controlo_horario_civis_lista'
    ),

    path(
        'em/secpes/pessoal/controlo/horario_civis/<int:user_id>/adicionar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_horario_civis_adicionar,
        name='em_secpes_pessoal_controlo_horario_civis_adicionar'
    ),

    path(
        'em/secpes/pessoal/controlo/horario_civis/<int:user_id>/<int:horario_id>/editar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_horario_civis_editar,
        name='em_secpes_pessoal_controlo_horario_civis_editar'
    ),

    path(
        'em/secpes/pessoal/controlo/horario_civis/<int:user_id>/<int:horario_id>/apagar/',
        views_em_secpes_controlo.em_secpes_pessoal_controlo_horario_civis_apagar,
        name='em_secpes_pessoal_controlo_horario_civis_apagar'
    ),
]
