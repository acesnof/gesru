import sys
import os
from pathlib import Path  # ✅ faltava isto
from django.conf.global_settings import DATETIME_INPUT_FORMATS

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, BASE_DIR)

SECRET_KEY = 'a*l!g83ofz@(g*i%8_x@wo3_i0^&2uv5n)bf=$%pbgis46r(+@'
DEBUG = True
ALLOWED_HOSTS = ['*']

LOGOUT_REDIRECT_URL = '/login/'
CRISPY_TEMPLATE_PACK = 'bootstrap4'

# Sessão
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_AGE = 14400  # 4 horas
SESSION_SAVE_EVERY_REQUEST = True

INSTALLED_APPS = [
    # Core Django
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Apps internos (ajustados)
    'modulos.autenticacao.apps.AutenticacaoConfig',
    'modulos.administracao',
    'modulos.alimentacao',
    'modulos.gestao',
    'modulos.infoboard',
    'modulos.pessoas.vinculadas',
    'modulos.pessoas.naovinculadas',
    'modulos.qop',
    'modulos.unidade',

    # Terceiros
    'smart_selects',
    'crispy_forms',
    'crispy_bootstrap4',
    'django_tables2',
    'mptt',
    'django_cleanup',
    'bootstrap4',
    'auditlog',
    'django_filters',
    'widget_tweaks',
    'barcode',
    'openpyxl',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'auditlog.middleware.AuditlogMiddleware',
]

SITE_ID = 1

ROOT_URLCONF = 'gesru.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'gesru.identidade_aplicacao.identidade_aplicacao',
                'modulos.gestao.context_processors.pessoas_nao_vinculadas',
                'modulos.gestao.context_processors.notificacoes',
                'modulos.gestao.context_processors.notificacoes_context_processor',
                'modulos.gestao.context_processors.alertas_gac',
                'modulos.gestao.context_processors.tema_aplicacao',
            ],
        },
    },
]

WSGI_APPLICATION = 'gesru.wsgi.application'

# Django 5+: o Django usará o SQLite se DATABASES não estiver definido
# Portanto, mantemos local_settings como override separado:
try:
    from .local_settings import *
except ImportError:
    pass

# Autenticação
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
USE_DJANGO_JQUERY = True  # Esse pacote pode precisar ser revisto com Django 5+

LANGUAGE_CODE = 'pt-PT'
TIME_ZONE = 'Europe/Lisbon'
USE_I18N = True
USE_TZ = True

# Removido: USE_L10N (obsoleto desde Django 4)
# Adicionado: FORMAT_MODULE_PATH para formatos personalizados se necessário
# FORMAT_MODULE_PATH = ['modulos.formats']  # se tiver

DATE_INPUT_FORMATS = ('%d/%m/%Y', '%Y/%m/%d')
DATETIME_INPUT_FORMATS = (
    '%d/%m/%Y %H:%M',
    '%d.%m.%Y %H:%M:%S',
    '%d.%m.%Y %H:%M:%S.%f',
    '%d.%m.%Y %H:%M',
    '%d.%m.%Y',
)

# Arquivos estáticos e media
STATIC_URL = '/staticfiles/'
STATIC_ROOT = os.path.join(BASE_DIR, "staticfiles")
STATICFILES_DIRS = [os.path.join(BASE_DIR, "static")]

MEDIA_URL = '/mediafiles/'
MEDIA_ROOT = BASE_DIR / 'mediafiles'

CRISPY_TEMPLATE_PACK = 'bootstrap4'
CRISPY_ALLOWED_TEMPLATE_PACKS = ("bootstrap", "bootstrap4", "bootstrap5")

DATA_UPLOAD_MAX_NUMBER_FIELDS = 5000
