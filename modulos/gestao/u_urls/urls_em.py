from modulos.gestao.v_views import views_em
from django.urls import path

urlpatterns = [

    # Estado Maior

    path('em/', views_em.em, name='em'),

]
