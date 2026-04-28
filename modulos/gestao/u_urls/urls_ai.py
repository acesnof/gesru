from modulos.gestao.v_views import views_ai
from django.urls import path

urlpatterns = [

    # Tema da Aplicação - Editar
    path('area_individual/<int:pk>/aplicacao/tema/editar/', views_ai.area_individual_tema_aplicacao_editar,
         name='area_individual_tema_aplicacao_editar'),

    # Área Individual
    path('area_individual/', views_ai.area_individual, name='area_individual'),

    # Área Individual - Perfil
    path('area_individual/perfil/', views_ai.area_individual_perfil, name='area_individual_perfil'),

    # Área Individual - Perfil - Alterar Password
    path('area_individual/perfil/alterar_password/', views_ai.area_individual_perfil_alterar_password,
         name='area_individual_perfil_alterar_password'),

    # Alimentação - Semanas vara vizualizar ementa
    path('alimentacao/semanas/', views_ai.ai_alimentacao_semanas,
         name='ai_alimentacao_semanas'),

    # Alimentação - Ementa
    path('alimentacao/semanas/<int:pk>/ementa/', views_ai.ai_alimentacao_ementa,
         name='ai_alimentacao_ementa'),

    # Alimentação - Controlo Diário
    path('area_individual/alimentacao/controlo_semanal/', views_ai.ai_alimentacao_controlo_semanal,
         name='ai_alimentacao_controlo_semanal'),

    # Alimentação - Controlo Diário - Global
    path('area_individual/alimentacao/controlo_semanal/global/', views_ai.ai_alimentacao_controlo_semanal_global,
         name='ai_alimentacao_controlo_semanal_global'),

    # Alimentação - Controlo Semanal - Marcação
    path('area_individual/alimentacao/controlo_semanal/<int:pk>/marcacao/',
         views_ai.ai_alimentacao_controlo_semanal_marcacao,
         name='ai_alimentacao_controlo_semanal_marcacao'),

    # Alimentação - Controlo Semanal - Marcação - Editar
    path('area_individual/alimentacao/controlo_semanal/<int:pk>/marcacao/<int:pkk>/editar/',
         views_ai.ai_alimentacao_controlo_semanal_marcacao_editar,
         name='ai_alimentacao_controlo_semanal_marcacao_editar'),

    # Área Individual - Gestão
    path('area_individual/gestao/', views_ai.area_individual_gestao, name='area_individual_gestao'),

    # Área Individual - Gestão - Férias
    path('area_individual/gestao/ferias/', views_ai.area_individual_gestao_ferias,
         name='area_individual_gestao_ferias'),

    # Área Individual - Gestão - Férias - Adicionar
    path('area_individual/gestao/ferias/ano_anterior/adicionar/',
         views_ai.area_individual_gestao_ferias_ano_anterior_adicionar,
         name='area_individual_gestao_ferias_ano_anterior_adicionar'),

    # Área Individual - Gestão - Férias - Editar
    path('area_individual/gestao/ferias/ano_anterior/<int:pk>/editar/',
         views_ai.area_individual_gestao_ferias_ano_anterior_editar,
         name='area_individual_gestao_ferias_ano_anterior_editar'),

    # Área Individual - Gestão - Férias - Apagar
    path('area_individual/gestao/ferias/ano_anterior/<int:pk>/apagar/',
         views_ai.area_individual_gestao_ferias_ano_anterior_apagar,
         name='area_individual_gestao_ferias_ano_anterior_apagar'),

    # Área Individual - Gestão - Férias - Adicionar
    path('area_individual/gestao/ferias/ano_corrente/adicionar/',
         views_ai.area_individual_gestao_ferias_ano_corrente_adicionar,
         name='area_individual_gestao_ferias_ano_corrente_adicionar'),

    # Área Individual - Gestão - Férias - Editar
    path('area_individual/gestao/ferias/ano_corrente/<int:pk>/editar/',
         views_ai.area_individual_gestao_ferias_ano_corrente_editar,
         name='area_individual_gestao_ferias_ano_corrente_editar'),

    # Área Individual - Gestão - Férias - Apagar
    path('area_individual/gestao/ferias/ano_corrente/<int:pk>/apagar/',
         views_ai.area_individual_gestao_ferias_ano_corrente_apagar,
         name='area_individual_gestao_ferias_ano_corrente_apagar'),

    # Área Individual - Gestão - Férias - Adicionar
    path('area_individual/gestao/ferias/tempo_servico/adicionar/',
         views_ai.area_individual_gestao_ferias_tempo_servico_adicionar,
         name='area_individual_gestao_ferias_tempo_servico_adicionar'),

    # Área Individual - Gestão - Férias - Editar
    path('area_individual/gestao/ferias/tempo_servico/<int:pk>/editar/',
         views_ai.area_individual_gestao_ferias_tempo_servico_editar,
         name='area_individual_gestao_ferias_ano_corrente_editar'),

    # Área Individual - Gestão - Férias - Apagar
    path('area_individual/gestao/ferias/tempo_servico/<int:pk>/apagar/',
         views_ai.area_individual_gestao_ferias_tempo_servico_apagar,
         name='area_individual_gestao_ferias_tempo_servico_apagar'),

    # Área Individual - Gestão - Férias - Adicionar
    path('area_individual/gestao/ferias/outros/adicionar/',
         views_ai.area_individual_gestao_ferias_outros_adicionar,
         name='area_individual_gestao_ferias_outros_adicionar'),

    # Área Individual - Gestão - Férias - Editar
    path('area_individual/gestao/ferias/outros/<int:pk>/editar/',
         views_ai.area_individual_gestao_ferias_outros_editar,
         name='area_individual_gestao_ferias_ano_corrente_editar'),

    # Área Individual - Gestão - Férias - Apagar
    path('area_individual/gestao/ferias/outros/<int:pk>/apagar/',
         views_ai.area_individual_gestao_ferias_outros_apagar,
         name='area_individual_gestao_ferias_outros_apagar'),

    # Área Individual - Gestão - Férias - Civis - Adicionar
    path('area_individual/gestao/ferias/ano_anterior/civis/adicionar/',
         views_ai.area_individual_gestao_ferias_ano_anterior_civis_adicionar,
         name='area_individual_gestao_ferias_ano_anterior_civis_adicionar'),

    # Área Individual - Gestão - Férias - Civis - Editar
    path('area_individual/gestao/ferias/ano_anterior/civis/<int:pk>/editar/',
         views_ai.area_individual_gestao_ferias_ano_anterior_civis_editar,
         name='area_individual_gestao_ferias_ano_anterior_civis_editar'),

    # Área Individual - Gestão - Férias - Civis - Apagar
    path('area_individual/gestao/ferias/ano_anterior/civis/<int:pk>/apagar/',
         views_ai.area_individual_gestao_ferias_ano_anterior_civis_apagar,
         name='area_individual_gestao_ferias_ano_anterior_civis_apagar'),

    # Área Individual - Gestão - Férias - Civis - Adicionar
    path('area_individual/gestao/ferias/ano_corrente/civis/adicionar/',
         views_ai.area_individual_gestao_ferias_ano_corrente_civis_adicionar,
         name='area_individual_gestao_ferias_ano_corrente_civis_adicionar'),

    # Área Individual - Gestão - Férias - Civis - Editar
    path('area_individual/gestao/ferias/ano_corrente/civis/<int:pk>/editar/',
         views_ai.area_individual_gestao_ferias_ano_corrente_civis_editar,
         name='area_individual_gestao_ferias_ano_corrente_civis_editar'),

    # Área Individual - Gestão - Férias - Civis - Apagar
    path('area_individual/gestao/ferias/ano_corrente/civis/<int:pk>/apagar/',
         views_ai.area_individual_gestao_ferias_ano_corrente_civis_apagar,
         name='area_individual_gestao_ferias_ano_corrente_civis_apagar'),

    # Área Individual - Gestão - Férias - Civis - Adicionar
    path('area_individual/gestao/ferias/tempo_servico/civis/adicionar/',
         views_ai.area_individual_gestao_ferias_tempo_servico_civis_adicionar,
         name='area_individual_gestao_ferias_tempo_servico_civis_adicionar'),

    # Área Individual - Gestão - Férias - Civis - Editar
    path('area_individual/gestao/ferias/tempo_servico/civis/<int:pk>/editar/',
         views_ai.area_individual_gestao_ferias_tempo_servico_civis_editar,
         name='area_individual_gestao_ferias_ano_corrente_civis_editar'),

    # Área Individual - Gestão - Férias - Civis - Apagar
    path('area_individual/gestao/ferias/tempo_servico/civis/<int:pk>/apagar/',
         views_ai.area_individual_gestao_ferias_tempo_servico_civis_apagar,
         name='area_individual_gestao_ferias_tempo_servico_civis_apagar'),

    # Área Individual - Gestão - Férias - Passaporte - Imprimir
    path('area_individual/gestao/ferias/passaporte/<int:pkk>/imprimir/',
         views_ai.area_individual_licenca_ferias_passaporte,
         name='area_individual_licenca_ferias_passaporte'),

    # GESTÃO DE DIAS DE MÉRITO/DISPENSA

    # Área Individual - Gestão - Mérito/Dispensa - Lista
    path('area_individual/gestao/merito_dispensa/',
         views_ai.area_individual_gestao_merito_dispensa_individual,
         name='area_individual_gestao_merito_dispensa_individual'),

    # Área Individual - Gestão - Mérito/Dispensa - Lista Global
    path('area_individual/gestao/merito_dispensa/global/',
         views_ai.area_individual_gestao_merito_dispensa_individual_global,
         name='area_individual_gestao_merito_dispensa_individual_global'),

    # Área Individual - Gestão - Mérito - Verificação
    path('area_individual/gestao/<int:pkk>/merito/',
         views_ai.area_individual_gestao_merito_individual_verificacao,
         name='area_individual_gestao_merito_individual_verificacao'),

    # Área Individual - Gestão - Mérito FND - Verificação
    path('area_individual/gestao/<int:pkk>/merito_fnd/',
         views_ai.area_individual_gestao_merito_fnd_individual_verificacao,
         name='area_individual_gestao_merito_fnd_individual_verificacao'),

    # Área Individual - Gestão - Dispensa - Verificação
    path('area_individual/gestao/<int:pkk>/dispensa/',
         views_ai.area_individual_gestao_dispensa_individual_verificacao,
         name='area_individual_gestao_dispensa_individual_verificacao'),

    # Área Individual - Gestão - Guias de Marcha
    path('area_individual/gestao/guias_marcha/lista/',
         views_ai.area_individual_gestao_guias_marcha,
         name='area_individual_gestao_guias_marcha'),

    # Área Individual - Gestão - Guias de Marcha
    path('area_individual/gestao/guias_marcha/<int:pkk>/imprimir/',
         views_ai.area_individual_gestao_guias_marcha_imprimir,
         name='area_individual_gestao_guias_marcha_imprimir'),

    # Área Individual - Gestão - Guias de Marcha - Pedido de VAP
    path('area_individual/gestao/guias_marcha/<int:pkk>/vap/adicionar/',
         views_ai.area_individual_gestao_guias_marcha_vap_adicionar,
         name='area_individual_gestao_guias_marcha_vap_adicionar'),

    # Área Individual - Gestão - Guias de Marcha - Pedido de VAP - Adicionar
    path('area_individual/gestao/guias_marcha/vap/<int:pkk>/editar/',
         views_ai.area_individual_gestao_guias_marcha_vap_editar,
         name='area_individual_gestao_guias_marcha_vap_editar'),

    # Área Individual - Gestão - Guias de Marcha - Pedido de VAP - Apagar
    path('area_individual/gestao/guias_marcha/vap/<int:pkk>/apagar/',
         views_ai.area_individual_gestao_guias_marcha_vap_apagar,
         name='area_individual_gestao_guias_marcha_vap_apagar'),

    # Área Individual - Gestão - Guias de Marcha - Pedido de VAP - Imprimir
    path('area_individual/gestao/guias_marcha/vap/<int:pkk>/imprimir/',
         views_ai.area_individual_gestao_guias_marcha_vap_imprimir,
         name='area_individual_gestao_guias_marcha_vap_imprimir'),

    # Área Individual - Gestão - Guias de Marcha - Pedido de VAP - Autorização proprietário
    path('area_individual/gestao/guias_marcha/<int:pkk>/vap/autorizacao_proprietario/',
         views_ai.area_individual_gestao_guias_marcha_vap_autorizacao_proprietario,
         name='area_individual_gestao_guias_marcha_vap_autorizacao_proprietario'),

]
