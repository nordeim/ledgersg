"""
Development settings for LedgerSG API.

- Debug mode enabled
- Console email backend
- CORS allow-all for local development
- Debug toolbar enabled
- Expanded logging
"""

from decouple import Csv
from decouple import config as _cors_config

from .base import *

# Explicit re-bindings of the star-imported structures this module overrides
# below (copy-on-write): explicit imports keep the override lines F405-clean
# (import-star-usage) instead of deepening that debt class.
from .base import DATABASES, INSTALLED_APPS, LOGGING, MIDDLEWARE, SIMPLE_JWT

# =============================================================================
# DEBUG SETTINGS
# =============================================================================

DEBUG = True

# P96/M-01: base no longer carries a SECRET_KEY default — the dev profile
# sets its own explicit, clearly-labelled throwaway key (the production
# gate would reject it; it never leaves this profile).
SECRET_KEY = "django-insecure-development-only-throwaway-key-0000000001"  # noqa: S105 — the intentional dev-only throwaway, documented

# P97/A15: the AP-secret envelope key (a labelled throwaway for the dev
# profile — production takes it from the environment).
AP_ENCRYPTION_KEY = "ZGV2LW9ubHktdGhyb3dhd2F5LWFwLWtleS0wMDAwMDA="  # noqa: S105 — the intentional dev-only throwaway, documented
# P136/H-02: the MFA-secret envelope key (a labelled throwaway for the
# dev profile — production takes it from the environment).
MFA_ENCRYPTION_KEY = "ZGV2LW9ubHktdGhyb3dhd2F5LW1mYS1rZXktMDAwMDA="  # noqa: S105 — the intentional dev-only throwaway, documented

# =============================================================================
# ALLOWED HOSTS
# =============================================================================

# P96/L-05 (audit): the wildcard is gone — the explicit loopback pair is
# the DEFAULT (dev binds to loopback; a mis-booted host no longer
# inherits "*"). P215/CR-1: the value honours the ALLOWED_HOSTS env seam
# in the base profile's own Csv() idiom (base.py:97's exact cast) — the
# literal list silently ignored the env value the base profile itself
# reads, 400-ing every request on a bind-0.0.0.0 host (the CageFS class
# the Hostinger VPS documents). Env unset: byte-identical pair + type.
ALLOWED_HOSTS = _cors_config(
    "ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv()
)

# =============================================================================
# EMAIL BACKEND
# =============================================================================

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# =============================================================================
# CORS SETTINGS (Development - Allow All unless the operator pins it)
# =============================================================================

# P200 (the mirror's live-verified residual, the z-sandbox start log 3):
# the explicit CORS_ALLOWED_ORIGINS knob BINDS under development too —
# the unconditional allow-all overrode it (django-cors-headers gives
# allow-all precedence over the explicit list), so a tunnelled dev
# server reflected ATTACKER origins with credentials. Knob set (env
# var or the .env line the .env.example itself documents) → allow-all
# OFF, the explicit list binds; unset → the DX allow-all default stands.
CORS_ALLOW_ALL_ORIGINS = not _cors_config("CORS_ALLOWED_ORIGINS", default="")
CORS_ALLOW_CREDENTIALS = True

# =============================================================================
# DATABASE (Development)
# =============================================================================

# Use local PostgreSQL or Docker
# P13/B-7 copy-on-write: rebind a fresh DATABASES structure instead of
# mutating base's dicts in place (the P10 crash class).
DATABASES = {
    **DATABASES,
    "default": {
        **DATABASES["default"],
        "NAME": config("DB_NAME", default="ledgersg_dev"),
        "USER": config("DB_USER", default="ledgersg"),
        "PASSWORD": config("DB_PASSWORD", default="ledgersg"),
        "HOST": config("DB_HOST", default="localhost"),
    },
}

# =============================================================================
# LOGGING (Development - Debug Level)
# =============================================================================

# Copy-on-write (the same rule the REST_FRAMEWORK override below documents):
# never mutate the shared base structures in place. Any process that imports
# this module while running under other settings — e.g. a test suite
# importing development.py to assert its knobs — would otherwise inject
# debug_toolbar into the live INSTALLED_APPS/MIDDLEWARE mid-run and crash
# middleware loading with "HistoryEntry isn't in an application in
# INSTALLED_APPS" (P10).
LOGGING = {
    **LOGGING,
    "loggers": {
        **LOGGING["loggers"],
        "django": {**LOGGING["loggers"]["django"], "level": "DEBUG"},
        "ledgersg": {**LOGGING["loggers"]["ledgersg"], "level": "DEBUG"},
    },
}

# =============================================================================
# DEBUG TOOLBAR (Optional)
# =============================================================================

if config("DEBUG_TOOLBAR", default=True, cast=bool):
    # Copy-on-write — see the LOGGING note above: += / .insert() would
    # mutate the shared base lists and poison any process importing this
    # module under other settings.
    INSTALLED_APPS = [*INSTALLED_APPS, "debug_toolbar"]
    MIDDLEWARE = ["debug_toolbar.middleware.DebugToolbarMiddleware", *MIDDLEWARE]
    INTERNAL_IPS = ["127.0.0.1"]

# =============================================================================
# CELERY (Development - Synchronous)
# =============================================================================

# Run tasks synchronously in development
CELERY_TASK_ALWAYS_EAGER = config("CELERY_ALWAYS_EAGER", default=True, cast=bool)

# =============================================================================
# JWT (Development - Longer Lifetimes)
# =============================================================================

# P13/B-7 copy-on-write: rebind a fresh SIMPLE_JWT dict instead of
# mutating base's (the P10 crash class).
SIMPLE_JWT = {
    **SIMPLE_JWT,
    "ACCESS_TOKEN_LIFETIME": timedelta(hours=1),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
}

# =============================================================================
# LOGIN RATE LIMIT (Development — e2e budget)
#
# `npm run test:e2e:full` legitimately issues ~11 login attempts per run
# against the local dev server (7 pre-P4 specs + 3 session-persistence
# specs + 1 bad-password assertion); the base 10/min-per-IP limit 429'd the
# tail of the suite. Production (base settings) keeps 10/min — the
# guardrail is not weakened, only the local budget is raised.
# =============================================================================

LOGIN_RATELIMIT_IP = "60/minute"

# P10: the login per-user_or_ip budget (anonymous logins key by IP) was the
# third knob the P4/P6 pass missed — the full e2e suite legitimately issues
# ~30 logins per run against the local dev server, so base's 30/minute
# blocked the tail of the suite with a raw 403 (Ratelimited rendered as a
# permission failure, bouncing the frontend to /login mid-spec). Raise the
# development budget only; production (base settings) keeps 30/minute.
LOGIN_RATELIMIT_USER = "120/minute"

# P139/H-02: the webauthn login/begin budgets raised for the local e2e
# suite (the passkey spec's ceremony round-trips — the same knob
# pattern as the login pair above). P234/Y12: the pair honours the
# env seam in the base profile's own idiom (the P215/CR-1 lesson:
# a dev literal silently ignoring the base profile's env knob is
# the CR-1 bug shape) — env unset: byte-identical to the pre-P234
# dev literals.
WEBAUTHN_RATELIMIT_IP = str(
    _cors_config("WEBAUTHN_RATELIMIT_IP", default="60/minute")
)
WEBAUTHN_RATELIMIT_USER = str(
    _cors_config("WEBAUTHN_RATELIMIT_USER", default="60/minute")
)

# P140: the P136 MFA-trio budgets raised for the local e2e suite — the
# mfa spec drives the full enrollment/confirm/deactivate lifecycle per
# run (plus every settings-page mount's status GET, which rides the
# shared view but is method-excluded from the budget). Production
# posture in base is unchanged.
MFA_ENROLL_RATELIMIT_IP = "60/minute"
MFA_ENROLL_RATELIMIT_USER = "60/minute"
MFA_CONFIRM_RATELIMIT_USER = "120/minute"
MFA_DEACTIVATE_RATELIMIT_USER = "60/minute"

# P145 (audit 1's M-03): the two new credential-view budgets raised
# for the local e2e suite (the same copy-on-write pattern). Production
# posture in base is unchanged.
CHANGE_PASSWORD_RATELIMIT_USER = "60/minute"  # noqa: S105 — a rate expression, not a secret
WEBAUTHN_REMOVE_RATELIMIT_USER = "60/minute"

# P6/E-1: raise the refresh + DRF throttle budgets for the local e2e
# suite (npm run test:e2e:full legitimately issues ~37 refreshes and
# ~25 logins per run; the DRF anonymous 20/min budget stacked on the
# refresh endpoint on top of the decorator limit). Copy-on-write: never
# mutate the shared base dict. Production posture in base is unchanged
# (20/min anon, 100/min user, 20/min refresh).
REFRESH_RATELIMIT_IP = "240/minute"

# P11 live gate: raise the register budget for the local e2e suite — the
# self-serve spec registers one user per run and repeated runs against the
# same dev server exhausted base's 5/hour literal (the 429 bounced the
# spec off /register). Production posture in base is unchanged (5/hour).
REGISTER_RATELIMIT_IP = "120/hour"

# P146/F-10: the webauthn registration pair — raised for the local e2e
# budget (the passwordless + settings-passkey specs register per run;
# repeated runs against the same dev server). Production posture in
# base is unchanged (10/min ip, 30/min user).
WEBAUTHN_REGISTER_RATELIMIT_IP = "120/hour"
WEBAUTHN_REGISTER_RATELIMIT_USER = "240/hour"

# P101/A14: raise the account-security budgets for the local e2e suite —
# the new password-reset spec registers a throwaway user, requests a
# reset, confirms, replays the token (refused), re-confirms on the
# superseding token, and walks the lockout journey per run. Production
# posture in base is unchanged (5/hour reset, 10/hour confirm, 5/hour
# verify).
PASSWORD_RESET_RATELIMIT_IP = "120/hour"  # noqa: S105 — a rate expression, not a secret
PASSWORD_RESET_CONFIRM_RATELIMIT_IP = "240/hour"  # noqa: S105 — a rate expression, not a secret
VERIFY_EMAIL_RATELIMIT_IP = "120/hour"
# P102/M-03: the PDPA pair — raised for the local e2e budget (the pdpa
# spec exports + erases per run). Production posture in base is
# unchanged (20/hour export, 10/hour erase).
PDPA_EXPORT_RATELIMIT_IP = "120/hour"  # noqa: S105 — a rate expression, not a secret
PDPA_ERASE_RATELIMIT_IP = "120/hour"  # noqa: S105 — a rate expression, not a secret

REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    "DEFAULT_THROTTLE_RATES": {
        **REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"],
        "anon": "240/minute",
        "user": "600/minute",
    },
}

# =============================================================================
# SHELL PLUS (Django Extensions)
# =============================================================================

SHELL_PLUS = "ipython"
SHELL_PLUS_PRINT_SQL = True

# =============================================================================
# SECURITY (Development - Relaxed)
# =============================================================================

# Disable HTTPS redirect in development
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

# P17/BE-L3: the /admin/ route mounts only when ENABLE_ADMIN is true
# (gated in config/urls.py — development convenience, production OFF).
ENABLE_ADMIN = config("ENABLE_ADMIN", default=True, cast=bool)
