from django.urls import path
from modulos.infoboard.v_views import administracao_views

urlpatterns = [

    path('', administracao_views.infoboard, name='infoboard'),
    path('administracao/', administracao_views.infoboard_administracao, name='infoboard_administracao'),
    path('administracao/ementa/', administracao_views.administracao_ementa, name='administracao_ementa'),
    path('administracao/ementa/<int:pk>/apagar/', administracao_views.administracao_ementa_apagar, name='administracao_ementa_apagar'),
    path('administracao/ementa/<int:pk>/editar/', administracao_views.administracao_ementa_editar, name='administracao_ementa_editar'),
    path('administracao/ementa/adicionar/', administracao_views.administracao_ementa_adicionar, name='administracao_ementa_adicionar'),
    path('administracao/ementa/importar/', administracao_views.administracao_ementa_importar, name='administracao_ementa_importar'),
    path('administracao/fotos/', administracao_views.administracao_fotos, name='administracao_fotos'),
    path('administracao/fotos/adicionar/', administracao_views.administracao_fotos_adicionar_ajax, name='administracao_fotos_adicionar_ajax'),
    path('administracao/fotos/apagar/', administracao_views.administracao_fotos_apagar_ajax, name='administracao_fotos_apagar_ajax'),
    path('administracao/fotos/controlo_visualizacao/guardar/', administracao_views.administracao_controlo_visualizacao_fotos_guardar_ajax, name='administracao_controlo_visualizacao_fotos_guardar_ajax'),
    path('administracao/fotos/controlo_visualizacao/modal/', administracao_views.administracao_controlo_visualizacao_fotos_modal, name='administracao_controlo_visualizacao_fotos_modal'),
    path('administracao/fotos/modal-adicionar/', administracao_views.administracao_fotos_modal_adicionar, name='administracao_fotos_modal_adicionar'),
    path('administracao/fotos/modal-apagar/', administracao_views.administracao_fotos_modal_apagar, name='administracao_fotos_modal_apagar'),
    path('administracao/noticias/', administracao_views.administracao_noticias, name='administracao_noticias'),
    path('administracao/noticias/apagar/', administracao_views.administracao_noticias_apagar_ajax, name='administracao_noticias_apagar_ajax'),
    path('administracao/noticias/guardar/', administracao_views.administracao_noticias_guardar, name='administracao_noticias_guardar'),
    path('administracao/noticias/modal-apagar/', administracao_views.administracao_noticias_modal_apagar, name='administracao_noticias_modal_apagar'),
    path('administracao/noticias/modal-form/', administracao_views.administracao_noticias_modal_form, name='administracao_noticias_modal_form'),
    path('administracao/servicos/', administracao_views.administracao_servicos, name='administracao_servicos'),
    path('administracao/servicos/<int:pk>/alterar/', administracao_views.administracao_servicos_editar, name='administracao_servicos_editar'),

]
