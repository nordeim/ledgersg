"""
Service settings for LedgerSG API.

Optimized for running as a background service:
- Debug mode disabled for stability
- Console logging
- No debug toolbar
- Minimal middleware for performance

P14/H-9: the module now enforces the SAME SECRET_KEY strength gate as
production (the Docker path previously generated a predictable
django-secret-key-for-hf-space-$(date +%s) key — anyone who can estimate the
container start time can forge HS256 JWTs). ALLOWED_HOSTS comes from env
(the hardcoded wildcard is gone).

P336/D4 (the audit reports' POSTURE-01 / 12-31_1 DEP-04 / 12-30_4 H-02):
this is an HTTP-SERVING deployment profile, so it now registers the same
eight boot gates production registers (config/settings/boot_gates.py — the
runtime DB role, the known-password refusal, the breach-corpus knobs, the
AP and MFA encryption keys, the WebAuthn RP pair, the MFA recovery pepper,
the schema presence) and, like production, defaults REQUIRE_FILING_MFA ON.
A non-strict deployment keeps the explicit opt-out (REQUIRE_FILING_MFA=false).
"""

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403 — the established settings pattern
from .base import SECRET_KEY, _config_bool

# P336/D4: the eight boot gates production registers, shared VERBATIM
# (config/settings/boot_gates.py). The decorators run on import, so this
# import IS the service profile's registration: ``manage.py check`` (the
# compose container's own pre-runserver gate) and ``runserver`` now run the
# runtime-role, known-password, breach-corpus, envelope-key, RP-pair,
# recovery-pepper and schema-presence checks for this profile too.
from .boot_gates import *  # noqa: F401,F403 — the shared boot gates (P336/D4)

# P350 (MFAA-01): the serving-posture mint gate — the recovery-code
# mint refuses an un-peppered set at RUNTIME (the E100 boot gate's
# rows-present-only window closed at the source). The profile literal;
# never env-driven.
MFA_RECOVERY_PEPPER_REQUIRED = True

# =============================================================================
# DEBUG SETTINGS
# =============================================================================

DEBUG = False

# =============================================================================
# ALLOWED HOSTS (P14/H-9: env-driven; the hardcoded wildcard is gone)
# =============================================================================

# P19/X-L4: decouple (`.env`-aware) — the os.environ-only read gave the
# service mode split semantics (SECRET_KEY from the same .env WAS
# honored while ALLOWED_HOSTS silently was not).
from decouple import (  # noqa: E402 — deliberate end-of-file import (Django circular-avoidance)
    Csv,  # noqa: E402 — the deliberate end-of-file import (Django circular-avoidance)
)
from decouple import (  # noqa: E402 — deliberate end-of-file import (Django circular-avoidance)
    config as _decouple_config,  # noqa: E402 — the deliberate end-of-file import (Django circular-avoidance)
)

ALLOWED_HOSTS = _decouple_config("ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())

# =============================================================================
# SECRET KEY GATE (P14/H-9 — the production H-06 posture)
# =============================================================================

_WEAK_KEY_PREFIXES = ("django-insecure", "django-secret-key-for-")
if len(SECRET_KEY) < 50 or SECRET_KEY.startswith(_WEAK_KEY_PREFIXES):
    raise ImproperlyConfigured(
        "SECRET_KEY must be a strong (>=50 char) value in service mode — "
        "it signs HS256 JWTs. Generate one with "
        'python -c "import secrets;print(secrets.token_urlsafe(64))" '
        "and pass it via the SECRET_KEY environment variable."
    )

# =============================================================================
# FILING MFA (P336/D4 — the production default, not the base default)
# =============================================================================

# P237/M07 (the filing-governance secure default, production.py's own
# posture): with the flag on, the filing seam refuses a factor-less
# PRIVILEGED filer even inside the 14-day enrolment grace — statutory
# filing waits for the factor. base.py's default is False (the P150
# grandfather doctrine the dev/testing profiles keep); this serving
# profile overrides it to True, exactly as production does. Set
# REQUIRE_FILING_MFA=false to restore the grace-window posture on a
# deployment that accepts the documented risk (the sole-filer break-glass
# record stays REGISTERED). P334/P335: the read rides base's
# blank-tolerant _config_bool — a BLANK or padded value means unset (the
# documented `.env.example` shape never silently turns filing MFA off).
REQUIRE_FILING_MFA = _config_bool("REQUIRE_FILING_MFA", default=True)

# =============================================================================
# THE CONTAINED STACK'S PASSKEY POSTURE (P336/D4 — the explicit declaration)
# =============================================================================

# The eight boot gates above include E099 (the WebAuthn RP pair), which
# refuses the dev/test localhost pair. The contained Docker stack
# (apps/backend/docker-compose.yml) is loopback-bound with no browser
# caller by design, so that pair IS its truthful posture — and the gate
# would refuse its boot. The stack DECLARES the posture instead of
# inheriting it silently: with this flag True (the compose anchor's
# default-on ``LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK``), E099's two
# dev-default refusals answer a VISIBLE warning (ledgersg.W099) on every
# ``manage.py check`` — never silence; the split-brain pair stays the
# Error. Unset or blank = the strict lane. This is the SERVICE profile's
# knob alone: production.py never binds it, so the environment variable
# is inert there. A deployment that serves a browser through this profile
# clears the flag and sets the real pair (docs/DEPLOYMENT.md §12.11).
WEBAUTHN_CONTAINED_LOOPBACK = _config_bool(
    "WEBAUTHN_CONTAINED_LOOPBACK", default=False
)

# =============================================================================
# LOGGING SETTINGS
# =============================================================================

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
        "apps": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

# =============================================================================
# MIDDLEWARE
# =============================================================================

# P16/BE-H1: DERIVE from base — never rebuild. The pre-P16 from-scratch
# list had drifted and dropped TenantContextMiddleware,
# AuditContextMiddleware, the CSP middleware and WhiteNoise: the Docker/
# script API path served every org-scoped request with no org context
# (403s for non-superusers; RLS saw NULL on every request) and no audit
# attribution. base.py has no debug_toolbar entry, so the service-mode
# list is identical to base's — copied so the module is a plain list
# (importing the NAME would alias base's list; a copy is the
# copy-on-write convention from P10/LG-4).
from .base import (  # noqa: E402 — deliberate end-of-file import (Django circular-avoidance)
    MIDDLEWARE as _BASE_MIDDLEWARE,  # noqa: E402 — the deliberate end-of-file import (Django circular-avoidance)
)

MIDDLEWARE = list(_BASE_MIDDLEWARE)

# =============================================================================
# EMAIL BACKEND
# =============================================================================

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# =============================================================================
# SECURITY (relaxed for local service)
# =============================================================================

# Don't enforce HTTPS for local development
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

ENABLE_ADMIN = False
