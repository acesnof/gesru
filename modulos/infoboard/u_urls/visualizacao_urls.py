from django.urls import path
from modulos.infoboard.v_views.visualizacao_views import *

urlpatterns = [

    path('visualizacao/', infoboard_visualizacao, name='infoboard_visualizacao'),

]
