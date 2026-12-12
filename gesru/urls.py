from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.views import *

from gesru.views_versoes import versoes_exportar

urlpatterns = [

    path('versoes/exportar/', versoes_exportar, name='versoes_exportar'),
    path('admin/', admin.site.urls),
    path('administracao/', include('modulos.administracao.urls')),
    path('chaining/', include('smart_selects.urls')),
    path('gestao/', include('modulos.gestao.u_urls.urls_ai')),
    path('gestao/', include('modulos.gestao.u_urls.urls_comando')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em_secpes')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em_sois')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em_seclog')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em_secform')),
    path('gestao/', include('modulos.gestao.u_urls.urls_ccs')),
    path('gestao/', include('modulos.gestao.u_urls.urls_compge')),
    path('gestao/', include('modulos.gestao.u_urls.urls_btm')),
    path('gestao/', include('modulos.gestao.u_urls.urls_btm_ccs')),
    path('gestao/', include('modulos.gestao.u_urls.urls_btm_ctm')),
    path('gestao/', include('modulos.gestao.u_urls.urls_btm_ctmap')),
    path('gestao/', include('modulos.gestao.u_urls.pesquisas.urls_pesquisas')),
    path('infoboard/', include('modulos.infoboard.u_urls.administracao_urls')),
    path('infoboard/', include('modulos.infoboard.u_urls.visualizacao_urls')),
    path('logout/', LogoutView.as_view(template_name='autenticacao/login.html'), name='logout'),
    path('pessoas/nao_vinculadas/', include('modulos.pessoas.naovinculadas.urls')),
    path('pessoas/vinculadas/', include('modulos.pessoas.vinculadas.urls')),
    path('qop/', include('modulos.qop.u_urls.urls')),
    path('unidade/', include('modulos.unidade.u_urls.u_urls')),
    path('', include('modulos.autenticacao.urls')),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
