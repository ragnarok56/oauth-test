import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SECRET_KEY = os.environ.get('SECRET_KEY', 'django-insecure-secret')
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'oauth2_provider',
    'corsheaders',
    'setup_app',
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
]

ROOT_URLCONF = 'provider.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR.parent / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'provider_db',
        'USER': 'user',
        'PASSWORD': 'password',
        'HOST': 'db-provider',
        'PORT': '5432',
    }
}

AUTH_PASSWORD_VALIDATORS = []

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'

SESSION_COOKIE_NAME = 'provider_sessionid'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CORS_ALLOW_ALL_ORIGINS = True

# Persist OIDC key in a file so it doesn't change on every restart
KEY_FILE = BASE_DIR / "oidc_key.pem"

def get_or_generate_rsa_key():
    if KEY_FILE.exists():
        return KEY_FILE.read_text()
    
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    
    key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    key_pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode('utf-8')
    
    KEY_FILE.write_text(key_pem)
    return key_pem

OIDC_RSA_PRIVATE_KEY = get_or_generate_rsa_key()

OAUTH2_PROVIDER = {
    'OIDC_ENABLED': True,
    'OIDC_RP_CALLBACK_URLS': ['http://localhost:8001/auth/complete/custom-oidc/'],
    'ACCESS_TOKEN_EXPIRE_SECONDS': 300, # 5 minutes
    'OIDC_ISS_ENDPOINT': 'http://localhost:8000',
    'PKCE_REQUIRED': True,
    'OIDC_RSA_PRIVATE_KEY': OIDC_RSA_PRIVATE_KEY,
    'OAUTH2_VALIDATOR_CLASS': 'provider.validators.CustomOAuth2Validator',
    'REFRESH_TOKEN_EXPIRE_SECONDS': 86400, # 24 hours
    'ROTATE_REFRESH_TOKEN': True,
    'SCOPES': {
        'openid': 'OpenID Connect scope',
        'profile': 'Profile scope',
        'email': 'Email scope',
    }
}
