import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-client')
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'social_django',
    'corsheaders',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'client.middleware.TokenRefreshMiddleware',
]

ROOT_URLCONF = 'client.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'social_django.context_processors.backends',
                'social_django.context_processors.login_redirect',
            ],
        },
    },
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'client_db',
        'USER': 'user',
        'PASSWORD': 'password',
        'HOST': 'db-client',
        'PORT': '5432',
    }
}

AUTHENTICATION_BACKENDS = (
    'client.auth_backends.CustomOIDCBackend',
    'django.contrib.auth.backends.ModelBackend',
)

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

SOCIAL_AUTH_CUSTOM_OIDC_KEY = 'client-id'
SOCIAL_AUTH_CUSTOM_OIDC_SECRET = 'client-secret'
# Internal OIDC endpoint for discovery (server-to-server)
SOCIAL_AUTH_CUSTOM_OIDC_OIDC_ENDPOINT = 'http://provider:8000'
# External Authorization URL for browser redirect
SOCIAL_AUTH_CUSTOM_OIDC_AUTHORIZATION_URL = 'http://localhost:8000/o/authorize/'
# Internal URLs for server-to-server calls
SOCIAL_AUTH_CUSTOM_OIDC_ACCESS_TOKEN_URL = 'http://provider:8000/o/token/'
SOCIAL_AUTH_CUSTOM_OIDC_USERINFO_URL = 'http://provider:8000/userinfo/'
SOCIAL_AUTH_CUSTOM_OIDC_JWKS_URI = 'http://provider:8000/.well-known/jwks.json'
SOCIAL_AUTH_CUSTOM_OIDC_USE_PKCE = True
SOCIAL_AUTH_CUSTOM_OIDC_PKCE_CODE_CHALLENGE_METHOD = 'S256'

SESSION_COOKIE_NAME = 'client_sessionid'

LOGIN_REDIRECT_URL = 'http://localhost:5173/'
SOCIAL_AUTH_SANITIZE_REDIRECTS = False

# Buffer in seconds before token expires to trigger a refresh
TOKEN_REFRESH_BUFFER_SECONDS = 275

CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'token_refresh_cache',
    }
}

# Store tokens in extra_data
SOCIAL_AUTH_ID_TOKEN_MAX_AGE = 3600

SOCIAL_AUTH_PIPELINE = (
    'social_core.pipeline.social_auth.social_details',
    'social_core.pipeline.social_auth.social_uid',
    'social_core.pipeline.social_auth.auth_allowed',
    'social_core.pipeline.social_auth.social_user',
    'social_core.pipeline.user.get_username',
    'social_core.pipeline.user.create_user',
    'social_core.pipeline.social_auth.associate_user',
    'social_core.pipeline.social_auth.load_extra_data',
    'social_core.pipeline.user.user_details',
)

# Session settings for React UI
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_HTTPONLY = True
# If we want to use the session from the UI, we might need to handle CSRF
CSRF_TRUSTED_ORIGINS = ['http://localhost:5173']
