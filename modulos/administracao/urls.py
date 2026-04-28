from modulos.administracao.views import views
from django.urls import path

urlpatterns = [

    path('', views.administracao, name='administracao'),
    path('pessoas_vinculadas/grupos_utilizadores/', views.auditoria_grupos_utilizadores, name='auditoria_grupos_utilizadores'),
    path('pessoas_vinculadas/lista/', views.admin_pessoas_vinculadas_lista, name='admin_pessoas_vinculadas_lista'),
    path('pessoas_vinculadas/lista/global/', views.admin_pessoas_vinculadas_lista_global, name='admin_pessoas_vinculadas_lista_global'),
    path('pessoas_vinculadas/lista/be/', views.admin_pessoas_vinculadas_lista_be, name='admin_pessoas_vinculadas_lista_be'),
    path('pessoas_vinculadas/lista/ca/', views.admin_pessoas_vinculadas_lista_ca, name='admin_pessoas_vinculadas_lista_ca'),
    path('pessoas_vinculadas/adicionar/', views.admin_pessoas_vinculadas_adicionar, name='admin_pessoas_vinculadas_adicionar'),
    path('pessoas_vinculadas/<int:pk>/editar/', views.admin_pessoas_vinculadas_editar, name='admin_pessoas_vinculadas_editar'),
    path('pessoas_vinculadas/<int:pk>/apagar/', views.admin_pessoas_vinculadas_apagar, name='admin_pessoas_vinculadas_apagar'),
    path('pessoas_vinculadas/<int:pk>/alterar_password/', views.admin_pessoas_vinculadas_alterar_password, name='admin_pessoas_vinculadas_alterar_password'),

    path('pessoas_vinculadas/<int:pk>/dados_biograficos/geral/', views.admin_dados_biograficos_geral, name='admin_dados_biograficos_geral'),
    path('pessoas_vinculadas/<int:pk>/dados_biograficos/geral/editar/', views.admin_dados_biograficos_geral_editar, name='admin_dados_biograficos_geral_editar'),

    path('pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/', views.admin_identificacao, name='admin_identificacao'),
    path('pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/editar/', views.admin_identificacao_editar, name='admin_identificacao_editar'),

    path('pessoas_vinculadas/<int:pk>/colocacao/geral/', views.admin_colocacao, name='admin_colocacao'),
    path('pessoas_vinculadas/<int:pk>/colocacao/geral/editar/', views.admin_colocacao_editar, name='admin_colocacao_editar'),

    path('auditoria/', views.auditoria, name='auditoria'),
    path('auditoria/login_utilizadores/', views.auditoria_login_utilizadores, name='auditoria_login_utilizadores'),
    path('base_dados/integridade/', views.base_dados_integridade, name='base_dados_integridade'),

    path('pessoas_nao_vinculadas/lista/', views.pessoas_nao_vinculadas_lista, name='pessoas_nao_vinculadas_lista'),
    path('pessoas_nao_vinculadas/adicionar/', views.pessoas_nao_vinculadas_adicionar, name='pessoas_nao_vinculadas_adicionar'),
    path('pessoas_nao_vinculadas/<int:pk>/editar/', views.pessoas_nao_vinculadas_editar, name='pessoas_nao_vinculadas_editar'),
    path('pessoas_nao_vinculadas/<int:pk>/apagar/', views.pessoas_nao_vinculadas_apagar, name='pessoas_nao_vinculadas_apagar'),


    # Testes

    path('teste/', views.teste, name='teste'),


]
