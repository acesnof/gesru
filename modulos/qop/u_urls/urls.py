from modulos.qop.v_views import views
from django.urls import path

urlpatterns = [

    path("administracao/", views.qop_administracao, name="qop_administracao"),

    path("administracao/ajax/qop/form/", views.ajax_qop_form, name="ajax_qop_form"),
    path("administracao/ajax/qop/<int:pk>/edit/", views.ajax_qop_form, name="ajax_qop_edit"),
    path("administracao/ajax/qop/<int:pk>/delete/", views.ajax_qop_delete, name="ajax_qop_delete"),

    path("administracao/ajax/qop/<int:qop_id>/nota/form/", views.ajax_qop_nota_form, name="ajax_qop_nota_form"),
    path("administracao/ajax/qop/<int:qop_id>/nota/<int:pk>/edit/", views.ajax_qop_nota_form, name="ajax_qop_nota_edit"),
    path("administracao/ajax/qop/<int:qop_id>/nota/<int:pk>/delete/", views.ajax_qop_nota_delete, name="ajax_qop_nota_delete"),

    path("administracao/ajax/qop/<int:qop_id>/referencia/form/", views.ajax_qop_referencia_form, name="ajax_qop_referencia_form"),
    path("administracao/ajax/qop/<int:qop_id>/referencia/<int:pk>/edit/", views.ajax_qop_referencia_form, name="ajax_qop_referencia_edit"),
    path("administracao/ajax/qop/<int:qop_id>/referencia/<int:pk>/delete/", views.ajax_qop_referencia_delete, name="ajax_qop_referencia_delete"),

    path("administracao/ajax/qop/<int:qop_id>/referencia/<int:referencia_id>/cargo/form/", views.ajax_qop_cargo_form, name="ajax_qop_cargo_form"),
    path("administracao/ajax/qop/<int:qop_id>/referencia/<int:referencia_id>/cargo/<int:pk>/edit/", views.ajax_qop_cargo_form, name="ajax_qop_cargo_edit"),
    path("administracao/ajax/qop/<int:qop_id>/cargo/<int:pk>/delete/", views.ajax_qop_cargo_delete, name="ajax_qop_cargo_delete"),

    path('resumo/', views.qop_resumo, name='qop_resumo'),

    path(
        'resumo/ajax/qop/<int:qop_id>/',
        views.ajax_qop_resumo,
        name='ajax_qop_resumo'
    ),

    path(
        "resumo/ajax/thresholds/",
        views.ajax_qop_resumo_thresholds,
        name="ajax_qop_resumo_thresholds"
    ),

    path('atribuicao/', views.qop_atribuicao, name='qop_atribuicao'),

    path('atribuicao/detalhe/', views.qop_atribuicao_detalhe, name='qop_atribuicao_detalhe'),

    path(
        "atribuicao/ajax/qop/<int:qop_id>/limpar-posicoes/",
        views.ajax_qop_limpar_posicoes_modal,
        name="ajax_qop_limpar_posicoes_modal"
    ),

    path(
        "atribuicao/ajax/qop/<int:qop_id>/limpar-posicoes/confirmar/",
        views.ajax_qop_limpar_posicoes_confirmar,
        name="ajax_qop_limpar_posicoes_confirmar"
    ),

    path(
        "atribuicao/detalhe/ajax/qop/<int:qop_id>/",
        views.ajax_qop_atribuicao_detalhe,
        name="ajax_qop_atribuicao_detalhe"
    ),

    path(
        "atribuicao/ajax/qop/<int:qop_id>/tabela/",
        views.ajax_qop_atribuicao_tabela,
        name="ajax_qop_atribuicao_tabela"
    ),

    path(
        "atribuicao/ajax/atribuicao/<int:pk>/editar/",
        views.ajax_qop_atribuicao_editar,
        name="ajax_qop_atribuicao_editar"
    ),

    path(
        "atribuicao/ajax/atribuicao/<int:pk>/apagar/",
        views.ajax_qop_atribuicao_apagar,
        name="ajax_qop_atribuicao_apagar"
    ),

    path(
        "atribuicao/ajax/competencia/<int:pk>/editar/",
        views.ajax_qop_competencia_editar,
        name="ajax_qop_competencia_editar"
    ),

    path(
        "atribuicao/nominal/",
        views.qop_lista_nominal,
        name="qop_lista_nominal"
    ),

]
