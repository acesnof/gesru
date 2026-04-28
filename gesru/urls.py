from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth.views import *

urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # Smart Selects
    path('chaining/', include('smart_selects.urls')),

    # Log Out
    path('logout/', LogoutView.as_view(template_name='autenticacao/login.html'), name='logout'),

    # Autenticação
    path('', include('modulos.autenticacao.urls')),

    # Administração
    path('administracao/', include('modulos.administracao.urls')),

    # Pessoas - Vinculadas
    path('pessoas/vinculadas/', include('modulos.pessoas.vinculadas.urls')),

    # Pessoas - Não Vinculadas
    path('pessoas/nao_vinculadas/', include('modulos.pessoas.naovinculadas.urls')),

    # Gestão
    path('gestao/', include('modulos.gestao.u_urls.urls_ai')),
    path('gestao/', include('modulos.gestao.u_urls.urls_comando')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em_secpes')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em_sois')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em_seclog')),
    path('gestao/', include('modulos.gestao.u_urls.urls_em_secform')),
    path('gestao/', include('modulos.gestao.u_urls.urls_be')),
    path('gestao/', include('modulos.gestao.u_urls.urls_ccs')),
    path('gestao/', include('modulos.gestao.u_urls.urls_compge')),
    path('gestao/', include('modulos.gestao.u_urls.urls_btm')),
    path('gestao/', include('modulos.gestao.u_urls.urls_btm_ccs')),
    path('gestao/', include('modulos.gestao.u_urls.urls_btm_ctm')),
    path('gestao/', include('modulos.gestao.u_urls.urls_btm_ctmap')),
    path('gestao/', include('modulos.gestao.u_urls.pesquisas.urls_pesquisas')),

    # Alimentação
    path('alimentacao/', include('modulos.alimentacao.urls')),

    # QOP
    path('qop/', include('modulos.qop.u_urls.urls')),

    # Unidade
    path('unidade/', include('modulos.unidade.u_urls.u_urls')),

    # InfoBoard
    path('infoboard/', include('modulos.infoboard.u_urls.administracao_urls')),
    path('infoboard/', include('modulos.infoboard.u_urls.visualizacao_urls')),

    # Covid-19
    path('rtm/', include('modulos.infoboard.u_urls.urls_covid19')),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)