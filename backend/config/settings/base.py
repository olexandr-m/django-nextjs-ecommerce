from datetime import timedelta
from os import getenv, path
from pathlib import Path

from core_apps.common.logging.setup import setup_logging
from documentation.spectacular_settings import SPECTACULAR_SETTINGS
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent

APPS_DIR = BASE_DIR / "core_apps"

local_env_file = path.join(BASE_DIR, "envs", ".env.dev")

if path.isfile(local_env_file):
    load_dotenv(local_env_file)


DJANGO_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework_simplejwt",
    "django_countries",
    "phonenumber_field",
    "drf_spectacular",
    "django_celery_beat",
]

LOCAL_APPS = [
    "core_apps.common",
    "core_apps.iam",
    "core_apps.users",
    "core_apps.profiles",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS


MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    # "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "core_apps.common.logging.middleware.LogRequestMiddleware",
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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": getenv("POSTGRES_DB"),
        "USER": getenv("POSTGRES_USER"),
        "PASSWORD": getenv("POSTGRES_PASSWORD"),
        "HOST": getenv("POSTGRES_HOST"),
        "PORT": getenv("POSTGRES_PORT"),
    }
}


PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
    "django.contrib.auth.hashers.BCryptSHA256PasswordHasher",
    "django.contrib.auth.hashers.ScryptPasswordHasher",
]


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


LANGUAGE_CODE = "en-us"
USE_I18N = True
LANGUAGES = [
    ("en", "English"),
    ("uk", "Ukrainian"),
]
LOCALE_PATHS = [
    BASE_DIR / "core_apps/common/locale",
    BASE_DIR / "core_apps/iam/locale",
    BASE_DIR / "core_apps/users/locale",
    BASE_DIR / "core_apps/profiles/locale",
    BASE_DIR / "templates/locale",
]

TIME_ZONE = "Europe/Kyiv"
USE_TZ = True

SITE_ID = 1

AUTH_USER_MODEL = "users.User"

STATIC_URL = "/staticfiles/"
STATIC_ROOT = str(BASE_DIR / "staticfiles")

MEDIA_URL = "/mediafiles/"
MEDIA_ROOT = str(BASE_DIR / "mediafiles")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SPECTACULAR_SETTINGS = SPECTACULAR_SETTINGS  # noqa: PLW0127


REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_RENDERER_CLASSES": ["core_apps.common.renderers.GenericJSONRenderer"],
    "DEFAULT_PAGINATION_CLASS": "core_apps.common.pagination.GenericPagination",
    "PAGE_SIZE": 10,
    "DEFAULT_PARSER_CLASSES": [
        "rest_framework.parsers.JSONParser",
        "rest_framework.parsers.FormParser",
        "rest_framework.parsers.MultiPartParser",
    ],
    "DEFAULT_FILTER_BACKENDS": [],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "2000/day",
        "user": "4000/day",
        "auth_attempts_min_email": "5/min",
        "auth_attempts_min_ip": "10/min",
        "auth_attempts_hour": "15/hour",
        "auth_attempts_day": "40/day",
    },
    "EXCEPTION_HANDLER": "core_apps.common.exceptions.handlers.generic_exception_handler",
}


if USE_TZ:
    CELERY_TIMEZONE = TIME_ZONE

CELERY_BROKER_URL = getenv("CELERY_BROKER_URL")
CELERY_RESULT_BACKEND = getenv("CELERY_RESULT_BACKEND")
CELERY_ACCEPT_CONTENT = ["application/json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_RESULT_BACKEND_MAX_RETRIES = 10
CELERY_TASK_SEND_SENT_EVENT = True
CELERY_RESULT_EXTENDED = True
CELERY_RESULT_BACKEND_ALWAYS_RETRY = True
CELERY_TASK_TIME_LIMIT = 5 * 60
CELERY_TASK_SOFT_TIME_LIMIT = 60
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"
CELERY_WORKER_SEND_TASK_EVENTS = True

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://redis:6379/1",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    }
}


LOGGING_CONFIG = None
logger = setup_logging(BASE_DIR)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"loguru": {"class": "interceptor.InterceptHandler"}},
    "root": {"handlers": ["loguru"], "level": "DEBUG"},
}


SIMPLE_JWT = {
    "SIGNING_KEY": getenv("SIGNING_KEY", "SECRET_KEY"),
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=int(getenv("ACCESS_TOKEN_LIFETIME_MINUTES", "15"))),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=int(getenv("REFRESH_TOKEN_LIFETIME_DAYS", "7"))),
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": False,
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
}

ACTIVATION_TOKEN_EXPIRY_HOURS = getenv("ACTIVATION_TOKEN_EXPIRY_HOURS", "24")
MAX_FAILED_LOGIN_ATTEMPTS = getenv("MAX_FAILED_LOGIN_ATTEMPTS", "5")
ACCOUNT_LOCKED_UNTIL_HOURS = getenv("ACCOUNT_LOCKED_UNTIL_HOURS", "24")
OTP_LIFETIME_IN_MINUTES = getenv("OTP_LIFETIME_IN_MINUTES", "5")

ACCESS_COOKIE_NAME = getenv("ACCESS_TOKEN_COOKIE_NAME", "access_token")
REFRESH_COOKIE_NAME = getenv("REFRESH_TOKEN_COOKIE_NAME", "refresh_token")
CSRF_COOKIE_NAME = getenv("CSRF_COOKIE_NAME", "csrf_token")
LOGGED_IN_COOKIE_NAME = getenv("LOGGED_IN_COOKIE_NAME", "logged_in")

COOKIE_SAMESITE = "Strict"
COOKIE_PATH = "/"
COOKIE_HTTPONLY = True
COOKIE_SECURE = getenv("COOKIE_SECURE", "True") == "True"
