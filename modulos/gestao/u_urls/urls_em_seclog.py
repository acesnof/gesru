from modulos.gestao.v_views import views_em_seclog, views_em_seclog_logistica, views_em_seclog_financeira, views_em_seclog_reabastecimento
from django.urls import path

urlpatterns = [
    path('em/seclog/', views_em_seclog.em_seclog, name='em_seclog'),

    path('em/seclog/logistica/', views_em_seclog_logistica.em_seclog_logistica_dashboard, name='em_seclog_logistica_dashboard'),

    path('em/seclog/financeira/', views_em_seclog_financeira.em_seclog_financeira_dashboard, name='em_seclog_financeira_dashboard'),
    path('em/seclog/financeira/vap/distancias/', views_em_seclog_financeira.em_seclog_financeira_vap_distancias, name='em_seclog_financeira_vap_distancias'),
    path('em/seclog/financeira/vap/distancias/adicionar/', views_em_seclog_financeira.em_seclog_financeira_vap_distancias_adicionar, name='em_seclog_financeira_vap_distancias_adicionar'),
    path('em/seclog/financeira/vap/distancias/<int:pk>/editar/', views_em_seclog_financeira.em_seclog_financeira_vap_distancias_editar, name='em_seclog_financeira_vap_distancias_editar'),

    path('em/seclog/financeira/vap/valor_km/', views_em_seclog_financeira.em_seclog_financeira_vap_valor_km, name='em_seclog_financeira_vap_valor_km'),
    path('em/seclog/financeira/vap/valor_km/<int:pk>/editar/', views_em_seclog_financeira.em_seclog_financeira_vap_valor_km_editar, name='em_seclog_financeira_vap_valor_km_editar'),

    path('em/seclog/financeira/vap/', views_em_seclog_financeira.em_seclog_financeira_vap, name='em_seclog_financeira_vap'),
    path('em/seclog/financeira/vap/guia_marcha/<int:pk>/imprimir/', views_em_seclog_financeira.em_seclog_financeira_vap_guia_marcha_imprimir, name='em_seclog_financeira_vap_guia_marcha_imprimir'),
    path('em/seclog/financeira/vap/<int:pk>/estado/', views_em_seclog_financeira.em_seclog_financeira_vap_estado, name='em_seclog_financeira_vap_estado'),
    path('em/seclog/financeira/vap/<int:pk>/conta_corrente/', views_em_seclog_financeira.em_seclog_financeira_vap_conta_corrente, name='em_seclog_financeira_vap_conta_corrente'),

    path('em/seclog/reabastecimento/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_dashboard, name='em_seclog_reabastecimento_dashboard'),
    path('em/seclog/reabastecimento/deposito/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_deposito, name='em_seclog_reabastecimento_deposito'),
    path('em/seclog/reabastecimento/deposito/entradas/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_deposito_entradas, name='em_seclog_reabastecimento_deposito_entradas'),
    path('em/seclog/reabastecimento/deposito/entradas/adicionar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_deposito_entradas_adicionar, name='em_seclog_reabastecimento_deposito_entradas_adicionar'),
    path('em/seclog/reabastecimento/deposito/entradas/<int:pk>/editar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_deposito_entradas_editar, name='em_seclog_reabastecimento_deposito_entradas_editar'),
    path('em/seclog/reabastecimento/deposito/entradas/<int:pk>/apagar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_deposito_entradas_apagar, name='em_seclog_reabastecimento_deposito_entradas_apagar'),

    path('em/seclog/reabastecimento/requisicoes/administracao/entidades_e_acessos/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos, name='em_seclog_reabastecimento_requisicoes_administracao_entidades_e_acessos'),
    path('em/seclog/reabastecimento/requisicoes/administracao/entidades/adicionar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_entidades_adicionar, name='em_seclog_reabastecimento_requisicoes_administracao_entidades_adicionar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/entidades/<int:pk>/editar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_entidades_editar, name='em_seclog_reabastecimento_requisicoes_administracao_entidades_editar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/entidades/<int:pk>/apagar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_entidades_apagar, name='em_seclog_reabastecimento_requisicoes_administracao_entidades_apagar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/acessos/adicionar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_acessos_adicionar, name='em_seclog_reabastecimento_requisicoes_administracao_acessos_adicionar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/acessos/<int:pk>/editar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_acessos_editar, name='em_seclog_reabastecimento_requisicoes_administracao_acessos_editar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/acessos/<int:pk>/apagar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_acessos_apagar, name='em_seclog_reabastecimento_requisicoes_administracao_acessos_apagar'),


    path('em/seclog/reabastecimento/requisicoes/administracao/material_requisicao/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_requisicao, name='em_seclog_reabastecimento_requisicoes_administracao_material_requisicao'),
    path('em/seclog/reabastecimento/requisicoes/administracao/material_requisicao/adicionar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_adicionar, name='em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_adicionar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/material_requisicao/<int:pk>/editar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_editar, name='em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_editar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/material_requisicao/<int:pk>/apagar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_apagar, name='em_seclog_reabastecimento_requisicoes_administracao_material_requisicao_apagar'),


    path('em/seclog/reabastecimento/requisicoes/administracao/material_deposito/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_deposito, name='em_seclog_reabastecimento_requisicoes_administracao_material_deposito'),
    path('em/seclog/reabastecimento/requisicoes/administracao/material_deposito/adicionar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_deposito_adicionar, name='em_seclog_reabastecimento_requisicoes_administracao_material_deposito_adicionar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/material_deposito/<int:pk>/editar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_deposito_editar, name='em_seclog_reabastecimento_requisicoes_administracao_material_deposito_editar'),
    path('em/seclog/reabastecimento/requisicoes/administracao/material_deposito/<int:pk>/apagar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_deposito_apagar, name='em_seclog_reabastecimento_requisicoes_administracao_material_deposito_apagar'),

    path('em/seclog/reabastecimento/requisicoes/administracao/material_deposito/global/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_administracao_material_deposito_global, name='em_seclog_reabastecimento_requisicoes_administracao_material_deposito_global'),





    path('get_niveis_aprovacao/', views_em_seclog_reabastecimento.get_niveis_aprovacao, name='get_niveis_aprovacao'),


    path('em/seclog/reabastecimento/requisicoes/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes, name='em_seclog_reabastecimento_requisicoes'),
    path('em/seclog/reabastecimento/requisicoes/<int:pk>/validacao/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_validacao, name='em_seclog_reabastecimento_requisicoes_validacao'),
    path('em/seclog/reabastecimento/requisicoes/<int:pk>/guia_fornecimento/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_guia_fornecimento, name='em_seclog_reabastecimento_requisicoes_guia_fornecimento'),
    path('em/seclog/reabastecimento/requisicoes/<int:pk>/material_requisicao/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_material_requisicao, name='em_seclog_reabastecimento_requisicoes_material_requisicao'),
    path('em/seclog/reabastecimento/requisicoes/<int:pk>/material_requisicao/<int:pkk>/adicionar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_material_requisicao_adicionar, name='em_seclog_reabastecimento_requisicoes_material_requisicao_adicionar'),
    path('em/seclog/reabastecimento/requisicoes/<int:pk>/material_requisicao/<int:pkk>/item/<int:pkkk>/editar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_material_requisicao_editar, name='em_seclog_reabastecimento_requisicoes_material_requisicao_editar'),
    path('em/seclog/reabastecimento/requisicoes/<int:pk>/material_requisicao/<int:pkk>/item/<int:pkkk>/apagar/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_requisicoes_material_requisicao_apagar, name='em_seclog_reabastecimento_requisicoes_material_requisicao_apagar'),





    path('em/seclog/reabastecimento/deposito/subdepositos/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_deposito_subdepositos, name='em_seclog_reabastecimento_deposito_subdepositos'),
    path('em/seclog/reabastecimento/deposito/subdepositos/entradas/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_deposito_subdepositos_entradas, name='em_seclog_reabastecimento_deposito_subdepositos_entradas'),
    path('em/seclog/reabastecimento/deposito/subdepositos/saidas/', views_em_seclog_reabastecimento.em_seclog_reabastecimento_deposito_subdepositos_saidas, name='em_seclog_reabastecimento_deposito_subdepositos_saidas'),





]
