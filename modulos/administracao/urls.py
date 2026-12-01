from modulos.administracao.views import views
from modulos.administracao.views.views_ficha_individual import admin_pessoa_ficha_individual
from modulos.administracao.views.views_conta_modal import admin_pessoa_conta_modal
from modulos.administracao.views import views_impedimentos
from django.urls import path

urlpatterns = [

    path('', views.administracao, name='administracao'),
    path('auditoria/', views.auditoria, name='auditoria'),
    path('auditoria/login_utilizadores/', views.auditoria_login_utilizadores, name='auditoria_login_utilizadores'),
    path('base_dados/integridade/', views.base_dados_integridade, name='base_dados_integridade'),
    path('catalogos/<slug:slug>/', views.administracao_catalogo_lista, name='administracao_catalogo_lista'),
    path('catalogos/<slug:slug>/<int:pk>/editar/', views.administracao_catalogo_formulario, name='administracao_catalogo_editar'),
    path('catalogos/<slug:slug>/<int:pk>/eliminar/', views.administracao_catalogo_eliminar, name='administracao_catalogo_eliminar'),
    path('catalogos/<slug:slug>/novo/', views.administracao_catalogo_formulario, name='administracao_catalogo_criar'),
    path('impedimentos_funcoes_cargos/<int:pk>/apagar/', views_impedimentos.impedimento_funcao_cargo_apagar, name='admin_impedimento_funcao_cargo_apagar'),
    path('impedimentos_funcoes_cargos/<int:pk>/editar/', views_impedimentos.impedimento_funcao_cargo_editar, name='admin_impedimento_funcao_cargo_editar'),
    path('impedimentos_funcoes_cargos/adicionar/', views_impedimentos.impedimento_funcao_cargo_adicionar, name='admin_impedimento_funcao_cargo_adicionar'),
    path('pessoas_nao_vinculadas/<int:pk>/apagar/', views.pessoas_nao_vinculadas_apagar, name='pessoas_nao_vinculadas_apagar'),
    path('pessoas_nao_vinculadas/<int:pk>/editar/', views.pessoas_nao_vinculadas_editar, name='pessoas_nao_vinculadas_editar'),
    path('pessoas_nao_vinculadas/adicionar/', views.pessoas_nao_vinculadas_adicionar, name='pessoas_nao_vinculadas_adicionar'),
    path('pessoas_nao_vinculadas/lista/', views.pessoas_nao_vinculadas_lista, name='pessoas_nao_vinculadas_lista'),
    path('pessoas_vinculadas/<int:pk>/alterar_password/', views.admin_pessoas_vinculadas_alterar_password, name='admin_pessoas_vinculadas_alterar_password'),
    path('pessoas_vinculadas/<int:pk>/apagar/', views.admin_pessoas_vinculadas_apagar, name='admin_pessoas_vinculadas_apagar'),
    path('pessoas_vinculadas/<int:pk>/colocacao/geral/', views.admin_colocacao, name='admin_colocacao'),
    path('pessoas_vinculadas/<int:pk>/colocacao/geral/editar/', views.admin_colocacao_editar, name='admin_colocacao_editar'),
    path('pessoas_vinculadas/<int:pk>/conta/modal/<str:tipo>/', admin_pessoa_conta_modal, name='admin_pessoa_conta_modal'),
    path('pessoas_vinculadas/<int:pk>/dados_biograficos/geral/', views.admin_dados_biograficos_geral, name='admin_dados_biograficos_geral'),
    path('pessoas_vinculadas/<int:pk>/dados_biograficos/geral/editar/', views.admin_dados_biograficos_geral_editar, name='admin_dados_biograficos_geral_editar'),
    path('pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/', views.admin_identificacao, name='admin_identificacao'),
    path('pessoas_vinculadas/<int:pk>/dados_biograficos/identificacao/editar/', views.admin_identificacao_editar, name='admin_identificacao_editar'),
    path('pessoas_vinculadas/<int:pk>/editar/', views.admin_pessoas_vinculadas_editar, name='admin_pessoas_vinculadas_editar'),
    path('pessoas_vinculadas/<int:pk>/ficha_individual/', admin_pessoa_ficha_individual, name='admin_pessoa_ficha_individual'),
    path('pessoas_vinculadas/<int:pk>/modal/<str:tipo>/', views.admin_pessoas_vinculadas_editar_modal, name='admin_pessoas_vinculadas_editar_modal'),
    path('pessoas_vinculadas/antiguidade/massa/', views.admin_pessoas_vinculadas_antiguidade_massa, name='admin_pessoas_vinculadas_antiguidade_massa'),
    path('pessoas_vinculadas/data_subunidade/massa/', views.admin_pessoas_vinculadas_data_subunidade_massa, name='admin_pessoas_vinculadas_data_subunidade_massa'),
    path('pessoas_vinculadas/grupos_utilizadores/', views.auditoria_grupos_utilizadores, name='auditoria_grupos_utilizadores'),
    path('pessoas_vinculadas/adicionar/', views.admin_pessoas_vinculadas_adicionar, name='admin_pessoas_vinculadas_adicionar'),
    path('pessoas_vinculadas/lista/', views.admin_pessoas_vinculadas_lista, name='admin_pessoas_vinculadas_lista'),
    path('pessoas_vinculadas/lista/ca/', views.admin_pessoas_vinculadas_lista_ca, name='admin_pessoas_vinculadas_lista_ca'),
    path('pessoas_vinculadas/lista/global/', views.admin_pessoas_vinculadas_lista_global, name='admin_pessoas_vinculadas_lista_global'),
    path('pessoas_vinculadas/situacao/massa/', views.admin_pessoas_vinculadas_situacao_massa, name='admin_pessoas_vinculadas_situacao_massa'),
    path('pessoas_vinculadas/subunidade/massa/', views.admin_pessoas_vinculadas_subunidade_massa, name='admin_pessoas_vinculadas_subunidade_massa'),
    path('teste/', views.teste, name='teste'),

]
