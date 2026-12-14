import os
from pathlib import Path
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent


def _env_bool(name, default):
    value = os.environ.get(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ImproperlyConfigured(f"{name} must be a boolean value.")


def _env_list(name):
    return [value.strip() for value in os.environ.get(name, "").split(",") if value.strip()]


DEPLOYMENT_MODE = os.environ.get("DJANGO_DEPLOYMENT_MODE", "development").strip().lower()
if DEPLOYMENT_MODE not in {"development", "cloudflare_quick_tunnel", "production"}:
    raise ImproperlyConfigured(
        "DJANGO_DEPLOYMENT_MODE must be development, cloudflare_quick_tunnel, or production."
    )

DEBUG = _env_bool("DJANGO_DEBUG", DEPLOYMENT_MODE == "development")
if DEPLOYMENT_MODE != "development" and DEBUG:
    raise ImproperlyConfigured("DJANGO_DEBUG cannot be enabled outside development mode.")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if DEPLOYMENT_MODE == "development":
        SECRET_KEY = "django-insecure-local-development-only"
    else:
        raise ImproperlyConfigured("DJANGO_SECRET_KEY is required outside development mode.")
elif DEPLOYMENT_MODE != "development" and (
    len(SECRET_KEY) < 50
    or len(set(SECRET_KEY)) < 5
    or SECRET_KEY.startswith("django-insecure-")
):
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be at least 50 characters and sufficiently random."
    )

ALLOWED_HOSTS = _env_list("DJANGO_ALLOWED_HOSTS")
if DEPLOYMENT_MODE == "development":
    ALLOWED_HOSTS = ALLOWED_HOSTS or ["localhost", "127.0.0.1", "[::1]"]
elif DEPLOYMENT_MODE == "cloudflare_quick_tunnel":
    ALLOWED_HOSTS = [*ALLOWED_HOSTS, ".trycloudflare.com"]
elif not ALLOWED_HOSTS:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS is required in production mode.")

if "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS must not contain '*'.")

for host in ALLOWED_HOSTS:
    hostname = host[1:] if host.startswith(".") else host
    try:
        parsed_host = urlsplit(f"//{hostname}")
        valid_host = (
            bool(parsed_host.hostname)
            and parsed_host.port is None
            and parsed_host.username is None
            and parsed_host.password is None
            and not parsed_host.path
            and not parsed_host.query
            and not parsed_host.fragment
        )
    except ValueError:
        valid_host = False
    if not valid_host or any(character.isspace() for character in host):
        raise ImproperlyConfigured(
            f"Invalid hostname in DJANGO_ALLOWED_HOSTS: {host!r}."
        )

CSRF_TRUSTED_ORIGINS = _env_list("DJANGO_CSRF_TRUSTED_ORIGINS")
if DEPLOYMENT_MODE == "cloudflare_quick_tunnel":
    CSRF_TRUSTED_ORIGINS = [
        *CSRF_TRUSTED_ORIGINS,
        "https://*.trycloudflare.com",
    ]

for origin in CSRF_TRUSTED_ORIGINS:
    try:
        parsed_origin = urlsplit(origin)
        valid_origin = (
            parsed_origin.scheme in {"http", "https"}
            and bool(parsed_origin.hostname)
            and not parsed_origin.path
            and not parsed_origin.query
            and not parsed_origin.fragment
            and parsed_origin.username is None
            and parsed_origin.password is None
        )
    except ValueError:
        valid_origin = False
    if not valid_origin:
        raise ImproperlyConfigured(
            "DJANGO_CSRF_TRUSTED_ORIGINS entries must be scheme-qualified origins "
            "without paths, queries, or credentials."
        )
    if DEPLOYMENT_MODE != "development" and parsed_origin.scheme != "https":
        raise ImproperlyConfigured("Non-development CSRF trusted origins must use HTTPS.")

TRUST_X_FORWARDED_PROTO = _env_bool(
    "DJANGO_TRUST_X_FORWARDED_PROTO",
    DEPLOYMENT_MODE == "cloudflare_quick_tunnel",
)
if TRUST_X_FORWARDED_PROTO and DEPLOYMENT_MODE == "development":
    raise ImproperlyConfigured(
        "Do not trust forwarded protocol headers in development mode."
    )
if DEPLOYMENT_MODE == "cloudflare_quick_tunnel" and not TRUST_X_FORWARDED_PROTO:
    raise ImproperlyConfigured(
        "Quick Tunnel mode requires trusted X-Forwarded-Proto for HTTPS detection."
    )

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Local apps (grouped under apps/)
    "apps.accounts",
    "apps.core",
    "apps.catalog",
    "apps.orders",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.i18n",
                "apps.orders.context_processors.cart_count",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


SECURE_PROXY_SSL_HEADER = (
    ("HTTP_X_FORWARDED_PROTO", "https") if TRUST_X_FORWARDED_PROTO else None
)
SECURE_SSL_REDIRECT = DEPLOYMENT_MODE != "development"
SESSION_COOKIE_SECURE = DEPLOYMENT_MODE != "development"
CSRF_COOKIE_SECURE = DEPLOYMENT_MODE != "development"
LANGUAGE_COOKIE_SECURE = DEPLOYMENT_MODE != "development"
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
LANGUAGE_COOKIE_SAMESITE = "Lax"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 31536000 if DEPLOYMENT_MODE != "development" else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
USE_X_FORWARDED_HOST = False

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
CSRF_TRUSTED_ORIGINS = [
    "https://*.trycloudflare.com",
]

# Custom user: pharmacies and suppliers are the same account type,
# distinguished by the `is_pharmacy` flag (see apps/accounts/models.py).
# Format is "<app_label>.<Model>" — the label stays "accounts" even though
# the package now lives at apps.accounts.
AUTH_USER_MODEL = "accounts.User"
LOGIN_URL = "accounts:login"
# Real post-login routing happens in accounts.views (it checks is_pharmacy);
# this is only a fallback.
LOGIN_REDIRECT_URL = "core:landing"
LOGOUT_REDIRECT_URL = "core:landing"

LANGUAGE_CODE = "en-us"
LANGUAGES = [
    ("en", "English"),
    ("ar", "العربية"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
