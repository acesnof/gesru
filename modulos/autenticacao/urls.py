from modulos.autenticacao.views import views
from django.urls import path

urlpatterns = [

    path('', views.autenticacao_index, name='autenticacao_index'),
    path('acesso_negado/', views.autenticacao_acesso_negado, name='autenticacao_acesso_negado'),
    path('login/', views.autenticacao_login, name='autenticacao_login'),
    path('inicio/', views.autenticacao_inicio, name='autenticacao_inicio'),

    path('inicio/gestao_ausencias/lista/', views.autenticacao_inicio_gestao_ausencias_lista, name='autenticacao_inicio_gestao_ausencias_lista'),
    path('inicio/gestao_ausencias/lista_global/', views.autenticacao_inicio_gestao_ausencias_lista_global, name='autenticacao_inicio_gestao_ausencias_lista_global'),
    path('inicio/gestao_ausencias/adicionar/', views.autenticacao_inicio_gestao_ausencias_adicionar, name='autenticacao_inicio_gestao_ausencias_adicionar'),
    path('inicio/gestao_ausencias/<int:pk>/editar/', views.autenticacao_inicio_gestao_ausencias_editar, name='autenticacao_inicio_gestao_ausencias_editar'),
    path('inicio/gestao_ausencias/<int:pk>/apagar/', views.autenticacao_inicio_gestao_ausencias_apagar, name='autenticacao_inicio_gestao_ausencias_apagar'),

    path('inicio/cadeia_comando/<int:pk>/editar/', views.autenticacao_inicio_cadeia_comando_editar, name='autenticacao_inicio_cadeia_comando_editar'),

    path('inicio/estado_alerta/<int:pk>/editar/', views.autenticacao_inicio_estado_alerta_editar, name='autenticacao_inicio_estado_alerta_editar'),
    path('inicio/pameex/<int:pk>/editar/', views.autenticacao_inicio_pameex_editar, name='autenticacao_inicio_pameex_editar'),
    path('lista_telefonica/', views.lista_telefonica, name='lista_telefonica'),
    path('logout/', views.autenticacao_logout, name='autenticacao_logout'),

]
