from django.urls import path
from modulos.gestao.v_views import (
    views_em)

urlpatterns = [

    path('em/', views_em.em, name='em'),

]
