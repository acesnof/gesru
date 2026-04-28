from modulos.alimentacao.views import views
from django.urls import path

urlpatterns = [

    path('login/', views.alimentacao_login, name='alimentacao_login'),
    path('inicio/', views.alimentacao_inicio, name='alimentacao_inicio'),
    path('logout/', views.alimentacao_logout, name='alimentacao_logout'),

]
