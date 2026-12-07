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

# P130/audit-2 M-04 — the rate-limit proxy fail-closed boot check: the
# XFF resolver active (RATELIMIT_IP_META_KEY set) with an EMPTY
# TRUSTED_PROXIES list means every client could dictate its own throttle
# key by forging X-Forwarded-For (the resolver's per-request trust gate
# would key on REMOTE_ADDR, but the deployment INTENT was proxy
# keying — the misconfiguration is a silent posture change, not an
# error). Refuse to boot into the spoofable-intent shape: either
# trust the proxy list, or leave the meta key unset (REMOTE_ADDR
# keying — the spoof-resistant default).
if RATELIMIT_IP_META_KEY and not TRUSTED_PROXIES:
    raise ImproperlyConfigured(
        "RATELIMIT_IP_META_KEY is set but TRUSTED_PROXIES is empty — the "
        "XFF resolver would never trust any proxy, so the deployment is "
        "either mis-deployed (keying silently degrades to REMOTE_ADDR) or "
        "directly exposed (clients could dictate their own throttle key "
        "via X-Forwarded-For). Set TRUSTED_PROXIES to your proxy's "
        "address, or unset RATELIMIT_IP_META_KEY (REMOTE_ADDR keying)."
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


# The known published placeholder (database_schema.sql pre-v1.2.23 /
# the compose default pre-P122) — a deployment that loaded either
# without rotating leaves the serving role reachable by anyone who
# can reach the database port.
_KNOWN_PLACEHOLDER_PASSWORD = "CHANGE_ME_IN_PRODUCTION"  # noqa: S105 — the published placeholder this guard DETECTS, not a credential


@checks.register("database")
def check_runtime_db_known_password(
    app_configs: object, **kwargs: object
) -> list[checks.Error]:  # noqa: ARG001 — the checks contract
    """Refuse to boot when the serving role still authenticates with
    the published placeholder password (audit 1's M-05, P122).

    PostgreSQL cannot verify a SCRAM verifier in SQL (`pg_authid` is
    superuser-only), so ATTEMPTING the known password IS the check: a
    successful login probe as the configured serving role means the
    deployment loaded the schema (or the compose default) without
    rotating. Conservative: only a positive placeholder-auth fails the
    boot — a probe that cannot authenticate (rotated) or cannot reach
    the server (the boot fails elsewhere) returns no finding.
    """
    import psycopg
    from django.conf import settings

    db = settings.DATABASES["default"]
    user = db.get("USER")
    if not user:
        return []
    try:
        conn = psycopg.connect(
            host=db.get("HOST") or "localhost",
            port=db.get("PORT") or 5432,
            user=user,
            password=_KNOWN_PLACEHOLDER_PASSWORD,
            dbname=db.get("NAME"),
            connect_timeout=3,
        )
    except psycopg.OperationalError:
        # the placeholder did NOT authenticate — rotated (or
        # unreachable: the app's own connection fails the boot there)
        return []
    conn.close()
    return [
        checks.Error(
            "The serving database role still authenticates with the "
            "published placeholder password (CHANGE_ME_IN_PRODUCTION) — "
            "anyone who can reach the database port can log in as the "
            "application role. Rotate it (docker-initdb/03-app-role.sh "
            "/ the schema §15 bootstrap seam) before serving.",
            id="ledgersg.E096",
            hint="Set the password from a required env var "
            "(LEDGERSG_DOCKER_APP_PASSWORD in the contained stack; "
            "psql --set=app_password=… for a bare-metal host — "
            "docs/DEPLOYMENT.md §13).",
        )
    ]
