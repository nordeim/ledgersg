"""
Production settings for LedgerSG API.

- Debug mode disabled
- HTTPS enforcement
- HSTS headers
- CSP headers
- Sentry error tracking
- Restricted CORS
"""

from django.core import checks
from django.core.exceptions import ImproperlyConfigured

from .base import *

# Explicit re-binding of the star-imported structure overridden below
# (copy-on-write, P13/B-7).
# P97/A20: the CSP ENFORCES in production (the report-only era is
# over — the audit's A20 flip). The same directive set the base
# profile ships in report-only mode, now enforced on every served
# HTML surface (the API's JSON responses carry the headers too,
# harmlessly).
from .base import (
    CONTENT_SECURITY_POLICY_REPORT_ONLY,  # noqa: F401
    DATABASES,
)

CONTENT_SECURITY_POLICY: dict[str, dict[str, list[str]]] = CONTENT_SECURITY_POLICY_REPORT_ONLY

# =============================================================================
# SECURITY SETTINGS
# =============================================================================

# H-06: SECRET_KEY signs HS256 JWTs — a published/default key is a full
# authentication bypass. Fail fast rather than start with a known key.
_KNOWN_DEFAULT_KEYS = {
    "django-insecure-change-in-production",
    "your-secret-key-here-change-in-production",
}
if (
    SECRET_KEY in _KNOWN_DEFAULT_KEYS
    or len(SECRET_KEY) < 50
    or SECRET_KEY.startswith("django-insecure")
):
    raise ImproperlyConfigured(
        "SECRET_KEY must be set to a strong random value (>= 50 chars) in "
        "production. It signs the platform's JWTs; shipping a default key "
        "would allow anyone to mint valid tokens."
    )

DEBUG = False

# Force HTTPS
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# HSTS (HTTP Strict Transport Security)
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Secure cookies
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True

# =============================================================================
# CORS SETTINGS (Production)
# =============================================================================

CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS",
    cast=Csv(),
    default="https://app.ledgersg.sg",
)

# =============================================================================
# DATABASE (Production)
# =============================================================================

# P13/B-7 copy-on-write: rebind a fresh DATABASES structure instead of
# mutating base's dicts in place (the P10 crash class).
DATABASES = {
    **DATABASES,
    "default": {
        **DATABASES["default"],
        "CONN_MAX_AGE": 60,  # Persistent connections
    },
}

# =============================================================================
# CACHING (Production)
# =============================================================================
# P11/C-2: no override — inherit base's builtin Redis backend. The old
# django_redis.cache.RedisCache override pointed at a dependency that is
# in neither pyproject nor uv.lock, so every org-scoped request (tenant
# membership cache + django-ratelimit) crashed with ModuleNotFoundError.
# The builtin django.core.cache.backends.redis.RedisCache is the repo's
# own convention (base + testing use the same stack) and needs no extra
# dependency; production points it at REDIS_URL via base.

# =============================================================================
# CELERY (Production)
# =============================================================================

CELERY_TASK_ALWAYS_EAGER = False

# =============================================================================
# LOGGING (Production)
# =============================================================================

# P11/C-2: LOG_DIR is the deployer's knob (default /var/log/ledgersg —
# DEPLOYMENT.md ships the mkdir step). The file handler path derives
# from it instead of a hardcoded path that crashes django.setup() when
# the directory does not exist on a fresh host.
LOG_DIR = config("LOG_DIR", default="/var/log/ledgersg")

# P11/C-2: copy-on-write — the dict is SHARED with base via
# `from .base import *`; assigning into LOGGING["handlers"] mutated
# base's (and every other settings module's) LOGGING in place.
LOGGING = {
    **LOGGING,
    "handlers": {
        **LOGGING["handlers"],
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": f"{LOG_DIR}/django.log",
            "maxBytes": 10485760,  # 10 MB
            "backupCount": 10,
            "formatter": "verbose",
        },
    },
    "loggers": {
        **LOGGING["loggers"],
        "django": {
            **LOGGING["loggers"]["django"],
            "handlers": ["console", "file"],
        },
        "ledgersg": {
            **LOGGING["loggers"]["ledgersg"],
            "handlers": ["console", "file"],
        },
    },
}

# =============================================================================
# STATIC FILES (Production)
# =============================================================================

# P17/BE-L4: the Django 6 STORAGES contract — compressed + hashed
# manifest storage (the STATICFILES_STORAGE line it replaces was never
# read by Django 6, so this posture silently did not engage).
STORAGES = {
    **{k: v for k, v in STORAGES.items() if k != "staticfiles"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# =============================================================================
# ADMINS AND MANAGERS
# =============================================================================

ADMINS = [
    ("LedgerSG DevOps", config("ADMIN_EMAIL", default="ops@ledgersg.sg")),
]

MANAGERS = ADMINS

# =============================================================================
# ERROR REPORTING
# =============================================================================

# Only report errors via Sentry (configured in base.py)
# Disable email error reporting to avoid spam
SEND_BROKEN_LINK_EMAILS = False

# P17/BE-L3: the /admin/ route mounts only when ENABLE_ADMIN is true
# (gated in config/urls.py — development convenience, production OFF).
ENABLE_ADMIN = config("ENABLE_ADMIN", default=False, cast=bool)

# =============================================================================
# SYSTEM CHECKS
# =============================================================================

# P95/A05: the superuser runtime-role boot guard. The 2026-12-05
# independent audit (finding A05, High) verified that no production
# guard rejects a superuser runtime DB role: FORCE ROW LEVEL SECURITY
# is INERT for superusers (and BYPASSRLS roles), so a superuser-serving
# deployment carries every tenant boundary in application code alone —
# the RLS layer the platform's security model is built on does not
# exist. The check connects, reads rolsuper/rolbypassrls for the
# CURRENT role, and reports an error when either is set —
# `manage.py check` (the compose container's own pre-runserver gate,
# and any deployer's boot step) fails the boot. The SECRET_KEY gate
# above is the precedent: fail fast on a deployment shape the
# platform's security model cannot honor.


@checks.register("database")  # type: ignore[misc]
def check_runtime_db_role(app_configs, **kwargs):  # noqa: ARG001 — the checks contract
    """Refuse to boot when the runtime DB role bypasses RLS."""
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute("SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname = current_user")
        row = cursor.fetchone()
    if row and row[0]:
        return [
            checks.Error(
                "The runtime database role must not be a superuser or "
                "carry BYPASSRLS — FORCE ROW LEVEL SECURITY is inert for "
                "it, so every tenant boundary would rest on application "
                "code alone. Serve as the least-privilege application "
                "role (ledgersg_app, schema §15) instead.",
                id="ledgersg.E095",
            )
        ]
    return []
