from modulos.autenticacao.views import views
from django.urls import path

urlpatterns = [

    path('', views.autenticacao_index, name='autenticacao_index'),
    path('acesso_negado/', views.autenticacao_acesso_negado, name='autenticacao_acesso_negado'),
    path('login/', views.autenticacao_login, name='autenticacao_login'),
    path('inicio/', views.autenticacao_inicio, name='autenticacao_inicio'),
    path('noticias/', views.autenticacao_noticias, name='autenticacao_noticias'),
    path('noticias/<int:pk>/', views.autenticacao_noticia_detalhe, name='autenticacao_noticia_detalhe'),

    # =========================================================
    # ROTAS ANTIGAS - mantidas para compatibilidade
    # =========================================================
    path('inicio/gestao_ausencias/lista/', views.autenticacao_inicio_gestao_ausencias_lista, name='autenticacao_inicio_gestao_ausencias_lista'),
    path('inicio/gestao_ausencias/lista_global/', views.autenticacao_inicio_gestao_ausencias_lista_global, name='autenticacao_inicio_gestao_ausencias_lista_global'),
    path('inicio/gestao_ausencias/adicionar/', views.autenticacao_inicio_gestao_ausencias_adicionar, name='autenticacao_inicio_gestao_ausencias_adicionar'),
    path('inicio/gestao_ausencias/<int:pk>/editar/', views.autenticacao_inicio_gestao_ausencias_editar, name='autenticacao_inicio_gestao_ausencias_editar'),
    path('inicio/gestao_ausencias/<int:pk>/apagar/', views.autenticacao_inicio_gestao_ausencias_apagar, name='autenticacao_inicio_gestao_ausencias_apagar'),

    path('inicio/cadeia_comando/<int:pk>/editar/', views.autenticacao_inicio_cadeia_comando_editar, name='autenticacao_inicio_cadeia_comando_editar'),

    path('inicio/estado_alerta/<int:pk>/editar/', views.autenticacao_inicio_estado_alerta_editar, name='autenticacao_inicio_estado_alerta_editar'),
    path('inicio/pameex/<int:pk>/editar/', views.autenticacao_inicio_pameex_editar, name='autenticacao_inicio_pameex_editar'),

    # =========================================================
    # NOVO - DASHBOARD INÍCIO AJAX / MODAIS
    # =========================================================

    # Estado de Alerta
    path(
        'inicio/ajax/estado_alerta/<int:pk>/modal/',
        views.autenticacao_inicio_estado_alerta_modal,
        name='autenticacao_inicio_estado_alerta_modal'
    ),
    path(
        'inicio/ajax/estado_alerta/<int:pk>/guardar/',
        views.autenticacao_inicio_estado_alerta_guardar,
        name='autenticacao_inicio_estado_alerta_guardar'
    ),

    # PAMEEX
    path(
        'inicio/ajax/pameex/<int:pk>/modal/',
        views.autenticacao_inicio_pameex_modal,
        name='autenticacao_inicio_pameex_modal'
    ),
    path(
        'inicio/ajax/pameex/<int:pk>/guardar/',
        views.autenticacao_inicio_pameex_guardar,
        name='autenticacao_inicio_pameex_guardar'
    ),

    # Cadeia de Comando
    path(
        'inicio/ajax/cadeia_comando/<int:pk>/modal/',
        views.autenticacao_inicio_cadeia_comando_modal,
        name='autenticacao_inicio_cadeia_comando_modal'
    ),
    path(
        'inicio/ajax/cadeia_comando/<int:pk>/guardar/',
        views.autenticacao_inicio_cadeia_comando_guardar,
        name='autenticacao_inicio_cadeia_comando_guardar'
    ),

    # Gestão de Ausências
    path(
        'inicio/ajax/ausencias/modal/',
        views.autenticacao_inicio_ausencia_modal,
        name='autenticacao_inicio_ausencia_modal'
    ),
    path(
        'inicio/ajax/ausencias/guardar/',
        views.autenticacao_inicio_ausencia_guardar,
        name='autenticacao_inicio_ausencia_guardar'
    ),
    path(
        'inicio/ajax/ausencias/<int:pk>/modal/',
        views.autenticacao_inicio_ausencia_modal,
        name='autenticacao_inicio_ausencia_editar_modal'
    ),
    path(
        'inicio/ajax/ausencias/<int:pk>/guardar/',
        views.autenticacao_inicio_ausencia_guardar,
        name='autenticacao_inicio_ausencia_editar_guardar'
    ),
    path(
        'inicio/ajax/ausencias/<int:pk>/apagar/',
        views.autenticacao_inicio_ausencia_apagar_ajax,
        name='autenticacao_inicio_ausencia_apagar_ajax'
    ),

    path('lista_telefonica/', views.lista_telefonica, name='lista_telefonica'),
    path('logout/', views.autenticacao_logout, name='autenticacao_logout'),


    path(
        "lista_telefonica/pdf/",
        views.autenticacao_lista_telefonica_pdf,
        name="autenticacao_lista_telefonica_pdf"
    ),
    path(
        "lista_telefonica/atualizar/",
        views.autenticacao_lista_telefonica_atualizar,
        name="autenticacao_lista_telefonica_atualizar"
    ),
]
