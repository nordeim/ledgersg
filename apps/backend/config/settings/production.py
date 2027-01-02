"""
Production settings for LedgerSG API.

- Debug mode disabled
- HTTPS enforcement
- HSTS headers
- CSP headers
- Sentry error tracking
- Restricted CORS
"""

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
    REST_FRAMEWORK,  # noqa: F401 — the star-import shadow this rebind copies
    _config_bool,
)

# P336/D4 (the audit reports' POSTURE-01 / 12-31_1 DEP-04 / 12-30_4 H-02):
# the eight boot gates this file used to define moved VERBATIM to
# config/settings/boot_gates.py — each still registered there through
# ``@checks.register("database")`` (ledgersg.E096 among them) when that
# module is imported. The star-import IS the production profile's
# registration (the same eight functions on the same channel as before)
# and binds every gate name here; the explicit import below re-binds the
# private helpers a star-import does not carry, so the standing gate
# tests keep reading them off THIS module. service.py imports the same
# module: the Docker/script API boot now runs the same gates (the
# finding this item closes).
from .boot_gates import *  # noqa: F401,F403 — the shared boot gates (P336/D4)
from .boot_gates import (  # noqa: F401 — re-exported for the standing gate tests
    _KNOWN_PLACEHOLDER_PASSWORD,
    _PUBLISHED_DEV_FERNET_KEY_BYTES,
    _PUBLISHED_DEV_FERNET_KEYS,
    _fernet_key_bytes,
    _is_published_fernet_key,
)

# P170: the production CSP is the base's report-only shape PROMOTED
# to enforcement — the deliberate same-name rebind over the imported
# CONTENT_SECURITY_POLICY_REPORT_ONLY (the mypy no-redef is the
# rebinding's own signature; the name IS the product's setting key).
CONTENT_SECURITY_POLICY: dict[str, dict[str, list[str]]] = (  # type: ignore[no-redef]
    CONTENT_SECURITY_POLICY_REPORT_ONLY
)

# P264/F-1 (the PR-2/PR-3 validated row): the production API is
# JSON-ONLY. The base profile's BrowsableAPIRenderer adds an
# HTML/template-rendering branch no JSON test exercises, selected by
# ``Accept: text/html`` — unnecessary attack surface for an API-only
# backend. The rebind is the copy-on-write idiom (the CSP precedent
# above): development keeps the browsable renderer, production
# ships the single JSON renderer.
# (the same-name rebind IS the product's setting key — the CSP
# precedent above; the explicit base import feeds the copy-on-write)
REST_FRAMEWORK: dict[str, object] = {  # type: ignore[no-redef]
    **REST_FRAMEWORK,
    "DEFAULT_RENDERER_CLASSES": [
        "common.renderers.DecimalSafeJSONRenderer",
    ],
}

# =============================================================================
# SECURITY SETTINGS
# =============================================================================

# H-06: SECRET_KEY signs HS256 JWTs — a published/default key is a full
# authentication bypass. Fail fast rather than start with a known key.
# P310 (the 2026-12-26 audit reports' C-01 repo-side row, report 4's
# live HMAC match): the denylist is COMPLETED to every key literal the
# public repo publishes — the z-sandbox runner's fallback (63 chars,
# no django-insecure prefix — the pre-P310 gate's three arms all
# missed it) and the development profile's throwaway (explicitly
# listed alongside its prefix-arm coverage). A key a public reader
# can read can never boot the production profile.
# (The runner's own fallback stays — the z_sandbox test machinery per
# the owner's standing env instruction; this gate is the defense line
# that makes the published literal production-unbootable.)
# P333/D: the testing profile's labelled throwaway joins the inventory
# (config/settings/testing.py — a published literal is a published
# literal), and every arm below measures the STRIPPED value: base.py
# reads the environment unstripped, so a leading space used to slip a
# published literal past BOTH the exact-membership arm and the
# ``django-insecure`` prefix arm (proven live pre-P333: it BOOTED).
_KNOWN_DEFAULT_KEYS = {
    "django-insecure-change-in-production",
    "your-secret-key-here-change-in-production",
    "django-insecure-development-only-throwaway-key-0000000001",
    "ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef",
    "django-insecure-testing-only-throwaway-key-00000000000001",
}


_SECRET_KEY = SECRET_KEY.strip()
if (
    _SECRET_KEY in _KNOWN_DEFAULT_KEYS
    or len(_SECRET_KEY) < 50
    or _SECRET_KEY.startswith("django-insecure")
    or "change-me" in _SECRET_KEY.lower()
    or "change_me" in _SECRET_KEY.lower()
):
    raise ImproperlyConfigured(
        "SECRET_KEY must be set to a strong random value (>= 50 chars) in "
        "production. It signs the platform's JWTs; shipping a default or "
        "repo-published key would allow anyone to mint valid tokens."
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

# P237/M07 (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09 — the
# filing-governance secure default): the production profile OVERRIDES
# the base default to True — privileged MFA is mandatory before
# public statutory filing: a factor-less privileged filer is refused
# with the typed ``filing_mfa_required`` (the enrolment remedy in the
# details) even inside the 14-day enrolment grace. The dev/testing
# profiles keep the base default False (the P150 grandfather doctrine
# the e2e bootstrap journey rides). Set REQUIRE_FILING_MFA=false to
# restore the grace-window posture on a deployment that accepts the
# documented risk (the sole-filer break-glass record stays REGISTERED).
# P334: BLANK means UNSET (the P106/F-0 idiom). python-decouple resolves
# a present-but-empty value to "" and bool("") is False — and the
# documented deploy step (sed .env.example > .env) ships the key blank,
# so every deployment that followed the guide silently turned filing
# MFA OFF. An explicit false/0/no/off stays the documented opt-out.
REQUIRE_FILING_MFA = _config_bool("REQUIRE_FILING_MFA", default=True)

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
# EMAIL (SMTP) — the P211/F-09 wiring
# =============================================================================

# P211 (audit report 1's F-09): the out-of-band security notifications
# (device lock / MFA disable / recovery-code use) ride the P197 outbox,
# whose transport is this EMAIL_BACKEND. The development/service
# profiles stay console (the z_sandbox dev doctrine — UNTOUCHED); the
# production host wires a real relay through the six knobs below.
# Every default is Django's own — a host that sets nothing keeps the
# pre-P211 posture byte-identically (the smtp backend against
# localhost:25, no credentials, no SSL). The worked example shape (an
# agent-grade SMTP provider): EMAIL_HOST=smtp.<provider-host>,
# EMAIL_PORT=465, EMAIL_USE_SSL=true, EMAIL_HOST_USER=<the inbox
# address>, EMAIL_HOST_PASSWORD=<the provider's API key>. No live
# credential ships in this file or .env.example (the P95 doctrine).
EMAIL_BACKEND = config(
    "EMAIL_BACKEND", default="django.core.mail.backends.smtp.EmailBackend"
)
EMAIL_HOST = config("EMAIL_HOST", default="localhost")
EMAIL_PORT = config("EMAIL_PORT", default=25, cast=int)
EMAIL_USE_SSL = config("EMAIL_USE_SSL", default=False, cast=bool)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")  # noqa: S105 — the env-sourced relay credential, never a literal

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

# P350 (MFAA-01): the serving-posture mint gate — the recovery-code
# mint refuses an un-peppered set at RUNTIME (the E100 boot gate's
# rows-present-only window closed at the source). The profile literal;
# never env-driven.
MFA_RECOVERY_PEPPER_REQUIRED = True

# P336/D4: the eight production boot gates — E095 the runtime DB role, E096
# the known-password refusal, W097 the breach-corpus knobs, E097 the AP
# encryption key, E098 the MFA encryption key, E099 the WebAuthn RP pair,
# E100 the MFA recovery pepper, E101 the schema presence — live in
# config/settings/boot_gates.py and are imported at the top of this file
# (the P336/D4 note beside the import). The production profile's behaviour
# is unchanged: the same eight functions, registered on the same
# ``@checks.register("database")`` channel, run by ``manage.py check`` and
# before ``runserver``; every gate name stays importable from
# config.settings.production.

