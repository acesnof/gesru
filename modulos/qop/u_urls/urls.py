from modulos.qop.v_views import views, views_qop_admin
from django.urls import path

urlpatterns = [

    path('admin/', views_qop_admin.qop_admin, name='qop_admin'),
    path('admin/cpp/', views_qop_admin.qop_admin_cpp, name='qop_admin_cpp'),
    path('admin/cpp/adicionar/', views_qop_admin.qop_admin_cpp_adicionar, name='qop_admin_cpp_adicionar'),
    path('admin/cpp/<int:pk>/editar/', views_qop_admin.qop_admin_cpp_editar, name='qop_admin_cpp_editar'),
    path('admin/cpp/<int:pk>/apagar/', views_qop_admin.qop_admin_cpp_apagar, name='qop_admin_cpp_apagar'),



    path('resumo/', views.qop_resumo, name='qop_resumo'),


    path('rtm/', views.qop_rtm, name='qop_rtm'),
    path('rtm/<int:pk>/editar/', views.qop_rtm_editar, name='qop_rtm_editar'),

    path('btm/', views.qop_btm, name='qop_btm'),
    path('btm/<int:pk>/editar/', views.qop_btm_editar, name='qop_btm_editar'),

    path('compge/', views.qop_compge, name='qop_compge'),
    path('compge/<int:pk>/editar/', views.qop_compge_editar, name='qop_compge_editar'),

]
