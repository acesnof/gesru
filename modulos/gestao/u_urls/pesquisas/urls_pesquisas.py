from django.urls import path
from modulos.gestao.v_views.pesquisas import views_geral
from modulos.gestao.v_views.pesquisas import views_previsao_efetivo_geral, views_previsao_efetivo_ferias
from modulos.gestao.v_views.pesquisas import views_contactos
from modulos.gestao.v_views.pesquisas import views_pesquisas_documentacao

urlpatterns = [

    path('pesquisas/contactos/', views_contactos.pesquisas_contactos, name='pesquisas_contactos'),
    path('pesquisas/contactos/exportar_excel/', views_contactos.pesquisas_contactos_exportar_excel, name='pesquisas_contactos_exportar_excel'),
    path('pesquisas/contactos/imprimir/', views_contactos.pesquisas_contactos_imprimir, name='pesquisas_contactos_imprimir'),
    path('pesquisas/documentacao/artigos/', views_pesquisas_documentacao.pesquisas_documentacao_artigos, name='pesquisas_documentacao_artigos'),
    path('pesquisas/documentacao/artigos/<int:pk>/apagar/', views_pesquisas_documentacao.pesquisas_documentacao_artigos_apagar, name='pesquisas_documentacao_artigos_apagar'),
    path('pesquisas/documentacao/artigos/<int:pk>/editar/', views_pesquisas_documentacao.pesquisas_documentacao_artigos_editar, name='pesquisas_documentacao_artigos_editar'),
    path('pesquisas/documentacao/artigos/adicionar/', views_pesquisas_documentacao.pesquisas_documentacao_artigos_adicionar, name='pesquisas_documentacao_artigos_adicionar'),
    path('pesquisas/documentacao/artigos/global/', views_pesquisas_documentacao.pesquisas_documentacao_artigos_global, name='pesquisas_documentacao_artigos_global'),
    path('pesquisas/geral/btm/ccs/imprimir/', views_geral.pesquisas_geral_btm_ccs_imprimir, name='pesquisas_geral_btm_ccs_imprimir'),
    path('pesquisas/geral/btm/ctm/imprimir/', views_geral.pesquisas_geral_btm_ctm_imprimir, name='pesquisas_geral_btm_ctm_imprimir'),
    path('pesquisas/geral/btm/ctmap/imprimir/', views_geral.pesquisas_geral_btm_ctmap_imprimir, name='pesquisas_geral_btm_ctmap_imprimir'),
    path('pesquisas/geral/btm/imprimir/', views_geral.pesquisas_geral_btm_imprimir, name='pesquisas_geral_btm_imprimir'),
    path('pesquisas/geral/ccs/imprimir/', views_geral.pesquisas_geral_ccs_imprimir, name='pesquisas_geral_ccs_imprimir'),
    path('pesquisas/geral/compge/imprimir/', views_geral.pesquisas_geral_compge_imprimir, name='pesquisas_geral_compge_imprimir'),
    path('pesquisas/geral/imprimir/', views_geral.pesquisas_geral_imprimir, name='pesquisas_geral_imprimir'),
    path('pesquisas/previsao_efetivo/ferias/geral/nominal/', views_previsao_efetivo_ferias.planeamento_ferias_anual_impedimentos_imprimir, name='planeamento_ferias_anual_impedimentos_imprimir'),
    path('pesquisas/previsao_efetivo/ferias/servico_externo/nominal/', views_previsao_efetivo_ferias.planeamento_ferias_anual_servico_externo_imprimir, name='planeamento_ferias_anual_servico_externo_imprimir'),
    path('pesquisas/previsao_efetivo/ferias/servico_interno/nominal/', views_previsao_efetivo_ferias.planeamento_ferias_anual_servico_interno_imprimir, name='planeamento_ferias_anual_servico_interno_imprimir'),
    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/geral/imprimir/', views_previsao_efetivo_ferias.planeamento_ferias_anual_geral_imprimir, name='planeamento_ferias_anual_geral_imprimir'),
    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/impedimentos/imprimir/', views_previsao_efetivo_ferias.planeamento_ferias_anual_impedimentos_imprimir, name='planeamento_ferias_anual_impedimentos_imprimir'),
    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/servico_externo/imprimir/', views_previsao_efetivo_ferias.planeamento_ferias_anual_servico_externo_imprimir, name='planeamento_ferias_anual_servico_externo_imprimir'),
    path('pesquisas/previsao_efetivo/planeamento_ferias_anual/servico_interno/imprimir/', views_previsao_efetivo_ferias.planeamento_ferias_anual_servico_interno_imprimir, name='planeamento_ferias_anual_servico_interno_imprimir'),
    path('pesquisas/previsao_efetivo_geral/geral/imprimir/', views_previsao_efetivo_geral.previsao_efetivo_geral_imprimir, name='previsao_efetivo_geral_imprimir'),
    path('pesquisas/previsao_efetivo_geral/impedimentos/imprimir/', views_previsao_efetivo_geral.previsao_efetivo_geral_impedimentos_imprimir, name='previsao_efetivo_geral_impedimentos_imprimir'),
    path('pesquisas/previsao_efetivo_geral/servico_externo/imprimir/', views_previsao_efetivo_geral.previsao_efetivo_geral_servico_externo_imprimir, name='previsao_efetivo_geral_servico_externo_imprimir'),
    path('pesquisas/previsao_efetivo_geral/servico_interno/imprimir/', views_previsao_efetivo_geral.previsao_efetivo_geral_servico_interno_imprimir, name='previsao_efetivo_geral_servico_interno_imprimir'),

]
