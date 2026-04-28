from django.urls import path
from modulos.infoboard.v_views import views_covid19

urlpatterns = [

    path('cr-covid19/portal_apoio/', views_covid19.cv19_visualizacao_portal_externo, name='cv19_visualizacao_portal_externo'),

    path('cv19/visualizacao/', views_covid19.cv19_visualizacao, name='cv19_visualizacao'),

    path('cv19/administracao/', views_covid19.cv19_admin, name='cv19_admin'),

    path('cv19/administracao/ocupacoes/', views_covid19.cv19_admin_ocupacoes, name='cv19_admin_ocupacoes'),
    path('cv19/administracao/ocupacoes/imprimir/', views_covid19.cv19_admin_ocupacoes_imprimir, name='cv19_admin_ocupacoes_imprimir'),


    path('cv19/administracao/ocupacoes/exercito/adicionar/', views_covid19.cv19_admin_ocupacoes_exercito_adicionar, name='cv19_admin_ocupacoes_exercito_adicionar'),
    path('cv19/administracao/ocupacoes/exercito/<int:pk>/editar/', views_covid19.cv19_admin_ocupacoes_exercito_editar, name='cv19_admin_ocupacoes_exercito_editar'),
    path('cv19/administracao/ocupacoes/exercito/<int:pk>/apagar/', views_covid19.cv19_admin_ocupacoes_exercito_apagar, name='cv19_admin_ocupacoes_exercito_apagar'),

    path('cv19/administracao/ocupacoes/faerea/adicionar/', views_covid19.cv19_admin_ocupacoes_faerea_adicionar, name='cv19_admin_ocupacoes_faerea_adicionar'),
    path('cv19/administracao/ocupacoes/faerea/<int:pk>/editar/', views_covid19.cv19_admin_ocupacoes_faerea_editar, name='cv19_admin_ocupacoes_faerea_editar'),
    path('cv19/administracao/ocupacoes/faerea/<int:pk>/apagar/', views_covid19.cv19_admin_ocupacoes_faerea_apagar, name='cv19_admin_ocupacoes_faerea_apagar'),

    path('cv19/administracao/ocupacoes/marinha/adicionar/', views_covid19.cv19_admin_ocupacoes_marinha_adicionar, name='cv19_admin_ocupacoes_marinha_adicionar'),
    path('cv19/administracao/ocupacoes/marinha/<int:pk>/editar/', views_covid19.cv19_admin_ocupacoes_marinha_editar, name='cv19_admin_ocupacoes_marinha_editar'),
    path('cv19/administracao/ocupacoes/marinha/<int:pk>/apagar/', views_covid19.cv19_admin_ocupacoes_marinha_apagar, name='cv19_admin_ocupacoes_marinha_apagar'),

    path('cv19/administracao/ocupacoes/gnr/adicionar/', views_covid19.cv19_admin_ocupacoes_gnr_adicionar, name='cv19_admin_ocupacoes_gnr_adicionar'),
    path('cv19/administracao/ocupacoes/gnr/<int:pk>/editar/', views_covid19.cv19_admin_ocupacoes_gnr_editar, name='cv19_admin_ocupacoes_gnr_editar'),
    path('cv19/administracao/ocupacoes/gnr/<int:pk>/apagar/', views_covid19.cv19_admin_ocupacoes_gnr_apagar, name='cv19_admin_ocupacoes_gnr_apagar'),

    path('cv19/administracao/ocupacoes/psp/adicionar/', views_covid19.cv19_admin_ocupacoes_psp_adicionar, name='cv19_admin_ocupacoes_psp_adicionar'),
    path('cv19/administracao/ocupacoes/psp/<int:pk>/editar/', views_covid19.cv19_admin_ocupacoes_psp_editar, name='cv19_admin_ocupacoes_psp_editar'),
    path('cv19/administracao/ocupacoes/psp/<int:pk>/apagar/', views_covid19.cv19_admin_ocupacoes_psp_apagar, name='cv19_admin_ocupacoes_psp_apagar'),

    path('cv19/administracao/ocupacoes/gp/adicionar/', views_covid19.cv19_admin_ocupacoes_gp_adicionar, name='cv19_admin_ocupacoes_gp_adicionar'),
    path('cv19/administracao/ocupacoes/gp/<int:pk>/editar/', views_covid19.cv19_admin_ocupacoes_gp_editar, name='cv19_admin_ocupacoes_gp_editar'),
    path('cv19/administracao/ocupacoes/gp/<int:pk>/apagar/', views_covid19.cv19_admin_ocupacoes_gp_apagar, name='cv19_admin_ocupacoes_gp_apagar'),

    path('cv19/administracao/ocupacoes/civil/adicionar/', views_covid19.cv19_admin_ocupacoes_civil_adicionar, name='cv19_admin_ocupacoes_civil_adicionar'),
    path('cv19/administracao/ocupacoes/civil/<int:pk>/editar/', views_covid19.cv19_admin_ocupacoes_civil_editar, name='cv19_admin_ocupacoes_civil_editar'),
    path('cv19/administracao/ocupacoes/civil/<int:pk>/apagar/', views_covid19.cv19_admin_ocupacoes_civil_apagar, name='cv19_admin_ocupacoes_civil_apagar'),

    path('cv19/administracao/fotos/', views_covid19.cv19_admin_fotos, name='cv19_admin_fotos'),
    path('cv19/administracao/fotos/<int:pk>/apagar/', views_covid19.cv19_admin_fotos_apagar, name='cv19_admin_fotos_apagar'),

    path('cv19/administracao/situacao_efetivos/', views_covid19.cv19_admin_situacao_efetivos, name='cv19_admin_situacao_efetivos'),
    path('cv19/administracao/situacao_efetivos/imprimir/', views_covid19.cv19_admin_situacao_efetivos_imprimir, name='cv19_admin_situacao_efetivos_imprimir'),
    path('cv19/administracao/situacao_efetivos/adicionar/', views_covid19.cv19_admin_situacao_efetivos_adicionar, name='cv19_admin_situacao_efetivos_adicionar'),
    path('cv19/administracao/situacao_efetivos/<int:pk>/editar/', views_covid19.cv19_admin_situacao_efetivos_editar, name='cv19_admin_situacao_efetivos_editar'),
    path('cv19/administracao/situacao_efetivos/<int:pk>/apagar/', views_covid19.cv19_admin_situacao_efetivos_apagar, name='cv19_admin_situacao_efetivos_apagar'),

    path('cv19/administracao/reforcos/', views_covid19.cv19_admin_reforcos, name='cv19_admin_reforcos'),
    path('cv19/administracao/reforcos/imprimir/', views_covid19.cv19_admin_reforcos_imprimir, name='cv19_admin_reforcos_imprimir'),
    path('cv19/administracao/reforcos/adicionar/', views_covid19.cv19_admin_reforcos_adicionar, name='cv19_admin_reforcos_adicionar'),
    path('cv19/administracao/reforcos/<int:pk>/editar/', views_covid19.cv19_admin_reforcos_editar, name='cv19_admin_reforcos_editar'),
    path('cv19/administracao/reforcos/<int:pk>/apagar/', views_covid19.cv19_admin_reforcos_apagar, name='cv19_admin_reforcos_apagar'),

    path('cv19/administracao/cedencias/', views_covid19.cv19_admin_cedencias, name='cv19_admin_cedencias'),
    path('cv19/administracao/cedencias/imprimir/', views_covid19.cv19_admin_cedencias_imprimir, name='cv19_admin_cedencias_imprimir'),
    path('cv19/administracao/cedencias/adicionar/', views_covid19.cv19_admin_cedencias_adicionar, name='cv19_admin_cedencias_adicionar'),
    path('cv19/administracao/cedencias/<int:pk>/editar/', views_covid19.cv19_admin_cedencias_editar, name='cv19_admin_cedencias_editar'),
    path('cv19/administracao/cedencias/<int:pk>/apagar/', views_covid19.cv19_admin_cedencias_apagar, name='cv19_admin_cedencias_apagar'),

    path('cv19/administracao/situacao_condutores/', views_covid19.cv19_admin_situacao_condutores, name='cv19_admin_situacao_condutores'),
    path('cv19/administracao/situacao_condutores/imprimir/', views_covid19.cv19_admin_situacao_condutores_imprimir, name='cv19_admin_situacao_condutores_imprimir'),
    path('cv19/administracao/situacao_condutores/adicionar/', views_covid19.cv19_admin_situacao_condutores_adicionar, name='cv19_admin_situacao_condutores_adicionar'),
    path('cv19/administracao/situacao_condutores/<int:pk>/editar/', views_covid19.cv19_admin_situacao_condutores_editar, name='cv19_admin_situacao_condutores_editar'),
    path('cv19/administracao/situacao_condutores/<int:pk>/apagar/', views_covid19.cv19_admin_situacao_condutores_apagar, name='cv19_admin_situacao_condutores_apagar'),

    path('cv19/administracao/existencias/', views_covid19.cv19_admin_existencias, name='cv19_admin_existencias'),
    path('cv19/administracao/existencias/imprimir/', views_covid19.cv19_admin_existencias_imprimir, name='cv19_admin_existencias_imprimir'),
    path('cv19/administracao/existencias/adicionar/', views_covid19.cv19_admin_existencias_adicionar, name='cv19_admin_existencias_adicionar'),
    path('cv19/administracao/existencias/<int:pk>/editar/', views_covid19.cv19_admin_existencias_editar, name='cv19_admin_existencias_editar'),
    path('cv19/administracao/existencias/<int:pk>/apagar/', views_covid19.cv19_admin_existencias_apagar, name='cv19_admin_existencias_apagar'),

    path('cv19/administracao/recursos_empenhados/', views_covid19.cv19_admin_recursos_empenhados, name='cv19_admin_recursos_empenhados'),
    path('cv19/administracao/recursos_empenhados/imprimir/', views_covid19.cv19_admin_recursos_empenhados_imprimir, name='cv19_admin_recursos_empenhados_imprimir'),
    path('cv19/administracao/recursos_empenhados/adicionar/', views_covid19.cv19_admin_recursos_empenhados_adicionar, name='cv19_admin_recursos_empenhados_adicionar'),
    path('cv19/administracao/recursos_empenhados/<int:pk>/editar/', views_covid19.cv19_admin_recursos_empenhados_editar, name='cv19_admin_recursos_empenhados_editar'),
    path('cv19/administracao/recursos_empenhados/<int:pk>/apagar/', views_covid19.cv19_admin_recursos_empenhados_apagar, name='cv19_admin_recursos_empenhados_apagar'),

    path('cv19/administracao/servico_casernas/', views_covid19.cv19_admin_servico_casernas, name='cv19_admin_servico_casernas'),
    path('cv19/administracao/servico_casernas/imprimir/', views_covid19.cv19_admin_servico_casernas_imprimir, name='cv19_admin_servico_casernas_imprimir'),
    path('cv19/administracao/servico_casernas/adicionar/', views_covid19.cv19_admin_servico_casernas_adicionar, name='cv19_admin_servico_casernas_adicionar'),
    path('cv19/administracao/servico_casernas/<int:pk>/editar/', views_covid19.cv19_admin_servico_casernas_editar, name='cv19_admin_servico_casernas_editar'),
    path('cv19/administracao/servico_casernas/<int:pk>/apagar/', views_covid19.cv19_admin_servico_casernas_apagar, name='cv19_admin_servico_casernas_apagar'),

    path('cv19/administracao/material_classe_viii/', views_covid19.cv19_admin_material_classe_viii, name='cv19_admin_material_classe_viii'),
    path('cv19/administracao/material_classe_viii/imprimir/', views_covid19.cv19_admin_material_classe_viii_imprimir, name='cv19_admin_material_classe_viii_imprimir'),
    path('cv19/administracao/material_classe_viii/adicionar/', views_covid19.cv19_admin_material_classe_viii_adicionar, name='cv19_admin_material_classe_viii_adicionar'),
    path('cv19/administracao/material_classe_viii/<int:pk>/editar/', views_covid19.cv19_admin_material_classe_viii_editar, name='cv19_admin_material_classe_viii_editar'),
    path('cv19/administracao/material_classe_viii/<int:pk>/apagar/', views_covid19.cv19_admin_material_classe_viii_apagar, name='cv19_admin_material_classe_viii_apagar'),

    path('cv19/administracao/empenhamentos/', views_covid19.cv19_admin_empenhamentos, name='cv19_admin_empenhamentos'),
    path('cv19/administracao/empenhamentos/imprimir/', views_covid19.cv19_admin_empenhamentos_imprimir, name='cv19_admin_empenhamentos_imprimir'),
    path('cv19/administracao/empenhamentos/adicionar/', views_covid19.cv19_admin_empenhamentos_adicionar, name='cv19_admin_empenhamentos_adicionar'),
    path('cv19/administracao/empenhamentos/<int:pk>/editar/', views_covid19.cv19_admin_empenhamentos_editar, name='cv19_admin_empenhamentos_editar'),
    path('cv19/administracao/empenhamentos/<int:pk>/apagar/', views_covid19.cv19_admin_empenhamentos_apagar, name='cv19_admin_empenhamentos_apagar'),
    
    path('cv19/administracao/poc/', views_covid19.cv19_admin_poc, name='cv19_admin_poc'),
    path('cv19/administracao/poc/imprimir/', views_covid19.cv19_admin_poc_imprimir, name='cv19_admin_poc_imprimir'),
    path('cv19/administracao/poc/adicionar/', views_covid19.cv19_admin_poc_adicionar, name='cv19_admin_poc_adicionar'),
    path('cv19/administracao/poc/<int:pk>/editar/', views_covid19.cv19_admin_poc_editar, name='cv19_admin_poc_editar'),
    path('cv19/administracao/poc/<int:pk>/apagar/', views_covid19.cv19_admin_poc_apagar, name='cv19_admin_poc_apagar'),
    
    path('cv19/administracao/servico_cam/', views_covid19.cv19_admin_servico_cam, name='cv19_admin_servico_cam'),
    path('cv19/administracao/servico_cam/imprimir/', views_covid19.cv19_admin_servico_cam_imprimir, name='cv19_admin_servico_cam_imprimir'),
    path('cv19/administracao/servico_cam/adicionar/', views_covid19.cv19_admin_servico_cam_adicionar, name='cv19_admin_servico_cam_adicionar'),
    path('cv19/administracao/servico_cam/<int:pk>/editar/', views_covid19.cv19_admin_servico_cam_editar, name='cv19_admin_servico_cam_editar'),
    path('cv19/administracao/servico_cam/<int:pk>/apagar/', views_covid19.cv19_admin_servico_cam_apagar, name='cv19_admin_servico_cam_apagar'),

    # CASOS

    path('cv19/resumo/', views_covid19.cv19_resumo, name='cv19_resumo'),
    path('cv19/casos/', views_covid19.cv19_casos, name='cv19_casos'),
    path('cv19/casos/imprimir/', views_covid19.cv19_casos_imprimir, name='cv19_casos_imprimir'),
    path('cv19/casos/global/', views_covid19.cv19_casos_global, name='cv19_casos_global'),
    path('cv19/casos/global/imprimir/', views_covid19.cv19_casos_global_imprimir, name='cv19_casos_global_imprimir'),
    path('cv19/casos/<int:pk>/adicionar/', views_covid19.cv19_casos_adicionar, name='cv19_casos_adicionar'),
    path('cv19/casos/<int:pk>/individual/', views_covid19.cv19_casos_individual, name='cv19_casos_individual'),
    path('cv19/casos/<int:pk>/individual/adicionar/', views_covid19.cv19_casos_individual_adicionar, name='cv19_casos_individual_adicionar'),
    path('cv19/casos/<int:pk>/individual/<int:pkk>/relatorio/', views_covid19.cv19_casos_individual_relatorio, name='cv19_casos_individual_relatorio'),
    path('cv19/casos/<int:pk>/individual/<int:pkk>/editar/', views_covid19.cv19_casos_individual_editar, name='cv19_casos_individual_editar'),
    path('cv19/casos/<int:pk>/individual/<int:pkk>/apagar/', views_covid19.cv19_casos_individual_apagar, name='cv19_casos_individual_apagar'),

    path('cv19/casos/ccs/', views_covid19.cv19_casos_ccs, name='cv19_casos_ccs'),
    path('cv19/casos/ccs/imprimir/', views_covid19.cv19_casos_ccs_imprimir, name='cv19_casos_ccs_imprimir'),
    path('cv19/casos/ccs/global/', views_covid19.cv19_casos_ccs_global, name='cv19_casos_ccs_global'),
    path('cv19/casos/ccs/global/imprimir/', views_covid19.cv19_casos_ccs_global_imprimir, name='cv19_casos_ccs_global_imprimir'),
    path('cv19/casos/ccs/<int:pk>/adicionar/', views_covid19.cv19_casos_ccs_adicionar, name='cv19_casos_ccs_adicionar'),
    path('cv19/casos/ccs/<int:pk>/individual/', views_covid19.cv19_casos_ccs_individual, name='cv19_casos_ccs_individual'),
    path('cv19/casos/ccs/<int:pk>/individual/adicionar/', views_covid19.cv19_casos_ccs_individual_adicionar, name='cv19_casos_ccs_individual_adicionar'),
    path('cv19/casos/ccs/<int:pk>/individual/<int:pkk>/relatorio/', views_covid19.cv19_casos_ccs_individual_relatorio, name='cv19_casos_ccs_individual_relatorio'),
    path('cv19/casos/ccs/<int:pk>/individual/<int:pkk>/editar/', views_covid19.cv19_casos_ccs_individual_editar, name='cv19_casos_ccs_individual_editar'),
    path('cv19/casos/ccs/<int:pk>/individual/<int:pkk>/apagar/', views_covid19.cv19_casos_ccs_individual_apagar, name='cv19_casos_ccs_individual_apagar'),

    path('cv19/casos/compge/', views_covid19.cv19_casos_compge, name='cv19_casos_compge'),
    path('cv19/casos/compge/imprimir/', views_covid19.cv19_casos_compge_imprimir, name='cv19_casos_compge_imprimir'),
    path('cv19/casos/compge/global/', views_covid19.cv19_casos_compge_global, name='cv19_casos_compge_global'),
    path('cv19/casos/compge/global/imprimir/', views_covid19.cv19_casos_compge_global_imprimir, name='cv19_casos_compge_global_imprimir'),
    path('cv19/casos/compge/<int:pk>/adicionar/', views_covid19.cv19_casos_compge_adicionar, name='cv19_casos_compge_adicionar'),
    path('cv19/casos/compge/<int:pk>/individual/', views_covid19.cv19_casos_compge_individual, name='cv19_casos_compge_individual'),
    path('cv19/casos/compge/<int:pk>/individual/adicionar/', views_covid19.cv19_casos_compge_individual_adicionar, name='cv19_casos_compge_individual_adicionar'),
    path('cv19/casos/compge/<int:pk>/individual/<int:pkk>/relatorio/', views_covid19.cv19_casos_compge_individual_relatorio, name='cv19_casos_compge_individual_relatorio'),
    path('cv19/casos/compge/<int:pk>/individual/<int:pkk>/editar/', views_covid19.cv19_casos_compge_individual_editar, name='cv19_casos_compge_individual_editar'),
    path('cv19/casos/compge/<int:pk>/individual/<int:pkk>/apagar/', views_covid19.cv19_casos_compge_individual_apagar, name='cv19_casos_compge_individual_apagar'),

    path('cv19/casos/btm/', views_covid19.cv19_casos_btm, name='cv19_casos_btm'),
    path('cv19/casos/btm/imprimir/', views_covid19.cv19_casos_btm_imprimir, name='cv19_casos_btm_imprimir'),
    path('cv19/casos/btm/global/', views_covid19.cv19_casos_btm_global, name='cv19_casos_btm_global'),
    path('cv19/casos/btm/global/imprimir/', views_covid19.cv19_casos_btm_global_imprimir, name='cv19_casos_btm_global_imprimir'),
    path('cv19/casos/btm/<int:pk>/adicionar/', views_covid19.cv19_casos_btm_adicionar, name='cv19_casos_btm_adicionar'),
    path('cv19/casos/btm/<int:pk>/individual/', views_covid19.cv19_casos_btm_individual, name='cv19_casos_btm_individual'),
    path('cv19/casos/btm/<int:pk>/individual/adicionar/', views_covid19.cv19_casos_btm_individual_adicionar, name='cv19_casos_btm_individual_adicionar'),
    path('cv19/casos/btm/<int:pk>/individual/<int:pkk>/relatorio/', views_covid19.cv19_casos_btm_individual_relatorio, name='cv19_casos_btm_individual_relatorio'),
    path('cv19/casos/btm/<int:pk>/individual/<int:pkk>/editar/', views_covid19.cv19_casos_btm_individual_editar, name='cv19_casos_btm_individual_editar'),
    path('cv19/casos/btm/<int:pk>/individual/<int:pkk>/apagar/', views_covid19.cv19_casos_btm_individual_apagar, name='cv19_casos_btm_individual_apagar'),

    path('cv19/casos/btm/ccs/', views_covid19.cv19_casos_btm_ccs, name='cv19_casos_btm_ccs'),
    path('cv19/casos/btm/ccs/imprimir/', views_covid19.cv19_casos_btm_ccs_imprimir, name='cv19_casos_btm_ccs_imprimir'),
    path('cv19/casos/btm/ccs/global/', views_covid19.cv19_casos_btm_ccs_global, name='cv19_casos_btm_ccs_global'),
    path('cv19/casos/btm/ccs/global/imprimir/', views_covid19.cv19_casos_btm_ccs_global_imprimir, name='cv19_casos_btm_ccs_global_imprimir'),
    path('cv19/casos/btm/ccs/<int:pk>/adicionar/', views_covid19.cv19_casos_btm_ccs_adicionar, name='cv19_casos_btm_ccs_adicionar'),
    path('cv19/casos/btm/ccs/<int:pk>/individual/', views_covid19.cv19_casos_btm_ccs_individual, name='cv19_casos_btm_ccs_individual'),
    path('cv19/casos/btm/ccs/<int:pk>/individual/adicionar/', views_covid19.cv19_casos_btm_ccs_individual_adicionar, name='cv19_casos_btm_ccs_individual_adicionar'),
    path('cv19/casos/btm/ccs/<int:pk>/individual/<int:pkk>/relatorio/', views_covid19.cv19_casos_btm_ccs_individual_relatorio, name='cv19_casos_btm_ccs_individual_relatorio'),
    path('cv19/casos/btm/ccs/<int:pk>/individual/<int:pkk>/editar/', views_covid19.cv19_casos_btm_ccs_individual_editar, name='cv19_casos_btm_ccs_individual_editar'),
    path('cv19/casos/btm/ccs/<int:pk>/individual/<int:pkk>/apagar/', views_covid19.cv19_casos_btm_ccs_individual_apagar, name='cv19_casos_btm_ccs_individual_apagar'),

    path('cv19/casos/btm/ctm/', views_covid19.cv19_casos_btm_ctm, name='cv19_casos_btm_ctm'),
    path('cv19/casos/btm/ctm/imprimir/', views_covid19.cv19_casos_btm_ctm_imprimir, name='cv19_casos_btm_ctm_imprimir'),
    path('cv19/casos/btm/ctm/global/', views_covid19.cv19_casos_btm_ctm_global, name='cv19_casos_btm_ctm_global'),
    path('cv19/casos/btm/ctm/global/imprimir/', views_covid19.cv19_casos_btm_ctm_global_imprimir, name='cv19_casos_btm_ctm_global_imprimir'),
    path('cv19/casos/btm/ctm/<int:pk>/adicionar/', views_covid19.cv19_casos_btm_ctm_adicionar, name='cv19_casos_btm_ctm_adicionar'),
    path('cv19/casos/btm/ctm/<int:pk>/individual/', views_covid19.cv19_casos_btm_ctm_individual, name='cv19_casos_btm_ctm_individual'),
    path('cv19/casos/btm/ctm/<int:pk>/individual/adicionar/', views_covid19.cv19_casos_btm_ctm_individual_adicionar, name='cv19_casos_btm_ctm_individual_adicionar'),
    path('cv19/casos/btm/ctm/<int:pk>/individual/<int:pkk>/relatorio/', views_covid19.cv19_casos_btm_ctm_individual_relatorio, name='cv19_casos_btm_ctm_individual_relatorio'),
    path('cv19/casos/btm/ctm/<int:pk>/individual/<int:pkk>/editar/', views_covid19.cv19_casos_btm_ctm_individual_editar, name='cv19_casos_btm_ctm_individual_editar'),
    path('cv19/casos/btm/ctm/<int:pk>/individual/<int:pkk>/apagar/', views_covid19.cv19_casos_btm_ctm_individual_apagar, name='cv19_casos_btm_ctm_individual_apagar'),

    path('cv19/casos/btm/ctmap/', views_covid19.cv19_casos_btm_ctmap, name='cv19_casos_btm_ctmap'),
    path('cv19/casos/btm/ctmap/imprimir/', views_covid19.cv19_casos_btm_ctmap_imprimir, name='cv19_casos_btm_ctmap_imprimir'),
    path('cv19/casos/btm/ctmap/global/', views_covid19.cv19_casos_btm_ctmap_global, name='cv19_casos_btm_ctmap_global'),
    path('cv19/casos/btm/ctmap/global/imprimir/', views_covid19.cv19_casos_btm_ctmap_global_imprimir, name='cv19_casos_btm_ctmap_global_imprimir'),
    path('cv19/casos/btm/ctmap/<int:pk>/adicionar/', views_covid19.cv19_casos_btm_ctmap_adicionar, name='cv19_casos_btm_ctmap_adicionar'),
    path('cv19/casos/btm/ctmap/<int:pk>/individual/', views_covid19.cv19_casos_btm_ctmap_individual, name='cv19_casos_btm_ctmap_individual'),
    path('cv19/casos/btm/ctmap/<int:pk>/individual/adicionar/', views_covid19.cv19_casos_btm_ctmap_individual_adicionar, name='cv19_casos_btm_ctmap_individual_adicionar'),
    path('cv19/casos/btm/ctmap/<int:pk>/individual/<int:pkk>/relatorio/', views_covid19.cv19_casos_btm_ctmap_individual_relatorio, name='cv19_casos_btm_ctmap_individual_relatorio'),
    path('cv19/casos/btm/ctmap/<int:pk>/individual/<int:pkk>/editar/', views_covid19.cv19_casos_btm_ctmap_individual_editar, name='cv19_casos_btm_ctmap_individual_editar'),
    path('cv19/casos/btm/ctmap/<int:pk>/individual/<int:pkk>/apagar/', views_covid19.cv19_casos_btm_ctmap_individual_apagar, name='cv19_casos_btm_ctmap_individual_apagar'),
]
