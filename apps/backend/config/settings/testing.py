"""
Testing settings for LedgerSG API.

- In-memory SQLite (optional) or test PostgreSQL
- Fast password hashing
- Disabled throttling
- Synchronous Celery
"""

import os
import tempfile
from pathlib import Path

from decouple import config

from .base import *

# Explicit re-binding of the star-imported structure overridden below
# (copy-on-write, P13/B-7).
from .base import DATABASES

# =============================================================================
# DEBUG SETTINGS
# =============================================================================

DEBUG = False

# P96/M-01: base no longer carries a SECRET_KEY default — the testing
# profile sets its own explicit, clearly-labelled throwaway key.
SECRET_KEY = "django-insecure-testing-only-throwaway-key-00000000000001"  # noqa: S105 — the intentional test-only throwaway, documented

# P97/A15: the AP-secret envelope key (a labelled throwaway for the test
# profile).
AP_ENCRYPTION_KEY = "dGVzdC1vbmx5LXRocm93YXdheS1hcC1rZXktMDAwMDA="  # noqa: S105 — the intentional test-only throwaway, documented
# P136/H-02: the MFA-secret envelope key (a labelled throwaway for the
# test profile).
MFA_ENCRYPTION_KEY = "dGVzdC1vbmx5LXRocm93YXdheS1tZmEta2V5LTAwMDA="  # noqa: S105 — the intentional test-only throwaway, documented

# P139/H-02: the WebAuthn posture — the dev/test pair (the software
# authenticator in the suites + the CDP virtual authenticator in the
# e2e spec both sign against these).
WEBAUTHN_RP_ID = "localhost"
WEBAUTHN_ORIGIN = "http://localhost:3000"

# Allow testserver for Django test client
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver"]

# P295/H-1 — the tree's own writability. base.py points STATIC_ROOT
# at BASE_DIR/"staticfiles" (inside the checkout): honest for dev and
# production (the host owns its tree), but the z-mirror runs the
# suite from a READ-ONLY checkout (/repo:ro, the compose mount) —
# the P294 whitenoise-closure session fixture's mkdir would raise
# PermissionError at setup and error EVERY test on that volume. The
# testing profile rebinds STATIC_ROOT OUTSIDE the tree, to the
# host's tempdir — the same layer-ownership contract collectstatic
# gives production: STATIC_ROOT is where the HOST says it is, never
# where the tree happens to be. The conftest session fixture stays
# as the existence guarantee (it now ensures THIS path); pinned by
# tests/core/test_static_root_noise_p294.py w3.
STATIC_ROOT = Path(tempfile.gettempdir()) / "ledgersg_test_staticfiles"

# =============================================================================
# DATABASE (Testing)
# =============================================================================

# Use the manually initialized test database. Credentials honor the same
# DB_* environment variables as base.py (P5/C-3: no hardcoded password —
# CI generates a per-run value; local dev uses the documented defaults).
# P13/B-7 copy-on-write: rebind a fresh DATABASES structure instead of
# mutating base's dicts in place (the P10 crash class).
#
# P62/BE-C1: DB_NAME reads the ENVIRONMENT ONLY (os.environ.get), never
# decouple — decouple's AutoConfig walks up from config/settings/ and stops
# at the FIRST .env, and the documented dev apps/backend/.env carries
# DB_NAME=ledgersg_dev, which silently retargeted the suite (and pytest's
# no-flag default test-DB creation) at the DEV database: a bare `pytest`
# dropped ledgersg_dev and migrated an empty shell in its place (proven by
# execution twice, session 144). CI sets DB_NAME in the environment
# (ci.yml: test_ledgersg_dev) — honored identically by the env-only read;
# locally the default test_ledgersg_dev applies regardless of any .env.
# The other DB_* credentials keep the decouple read (env vars win first,
# and the .env values match the documented defaults).
DATABASES = {
    **DATABASES,
    "default": {
        **DATABASES["default"],
        "NAME": os.environ.get("DB_NAME", "test_ledgersg_dev"),
        "USER": config("DB_USER", default="ledgersg"),
        "PASSWORD": config("DB_PASSWORD", default="ledgersg_secret_to_change"),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default="5432"),
        # pytest uses exactly the database named above (SQL-First: pytest-django
        # cannot create tables for managed=False models — the schema is loaded
        # via psql in CI/docs, so the test DB must be the schema-loaded one).
        "TEST": {
            "NAME": os.environ.get("DB_NAME", "test_ledgersg_dev"),
        },
    },
}

# =============================================================================
# PASSWORD HASHING (Fast for tests)
# =============================================================================

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

# =============================================================================
# CACHING (Testing)
# =============================================================================

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        # P215/CR-2: the test cache location honours TEST_REDIS_URL —
        # the test-invocation-only seam for hosts whose test Redis
        # lives off-loopback (the CageFS class the Hostinger VPS
        # documents: authenticated TCP on :16379). Read from the
        # INVOCATION ENVIRONMENT only, in the P62/BE-C1 DB_NAME doctrine
        # (the same file's own idiom for test-scoped knobs): a stray
        # .env row — including an EMPTY one, which decouple resolves to
        # '' rather than the default — must never retarget the suite's
        # cache. Env unset: the canonical /1-db loopback string,
        # byte-identical. Point it ONLY at a disposable test cache,
        # never a shared production Redis.
        "LOCATION": os.environ.get(
            "TEST_REDIS_URL", "redis://localhost:6379/1"
        ),
    }
}

# Tests hit auth endpoints repeatedly with the same IP; the documented
# SEC-002 default (base.py: RATELIMIT_ENABLE = True) must not rate-limit
# the test suite itself.
RATELIMIT_ENABLE = False

RATELIMIT_USE_CACHE = "default"

# =============================================================================
# CELERY (Testing - Synchronous)
# =============================================================================

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# =============================================================================
# THROTTLING (Testing - Disabled)
# =============================================================================

# Copy-on-write (P6/E-1): never mutate the shared base dict — the in-place
# assignment corrupted config.settings.base.REST_FRAMEWORK for every other
# module in the process (the settings-gate posture test caught it).
REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    "DEFAULT_THROTTLE_CLASSES": [],
    "DEFAULT_THROTTLE_RATES": {},
}

# =============================================================================
# LOGGING (Testing - Minimal)
# =============================================================================

# P334/F9: disable_existing_loggers is False ON PURPOSE. `django.setup()`
# is idempotent for the app registry, NEVER for logging — every re-run
# (an in-process script load such as tests/peppol/test_transmission_lifecycle_p81
# loading scripts/seed_beat_tasks.py, which calls setup() at import) re-runs
# dictConfig(LOGGING). With True, CPython marks every logger created before
# the call `disabled` — a disabled logger emits NOTHING regardless of handlers
# or levels, so every later caplog-based "not logged" assertion was vacuous
# and every "logged" assertion a surprise full-run-only failure (P161's
# "third reproduction"; traced to the exact test in P334 — the fourth).
# Pinned by tests/security/test_logging_orphan_hazard_p334.py.

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "null": {
            "class": "logging.NullHandler",
        },
    },
    "root": {
        "handlers": ["null"],
        "level": "WARNING",
    },
}

# =============================================================================
# CORS (Testing)
# =============================================================================

# P96/L-02 (audit): the testing profile never allows ALL origins — an
# explicit loopback list serves the e2e origin instead (a mis-booted
# host inherits the closed posture, not the open one).
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# =============================================================================
# SECURITY (Testing - Disabled)
# =============================================================================

SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

# =============================================================================
# SENTRY (Testing - Disabled)
# =============================================================================

SENTRY_DSN = None

# P79/SEC — the TEST RUNNER surface is CLOSED (the dead-runner deletion).
# Pre-P79 this module set TEST_RUNNER = "common.test_runner.SchemaTestRunner"
# — a runner with ZERO live consumers (pytest — the repo's only documented
# runner, DEPLOYMENT §7 — never instantiates it: conftest's session-scoped
# django_db_setup is `pass`, so pytest-django reuses the §4-pre-initialised
# test DB) that was BROKEN BY CONSTRUCTION: its setup_databases loaded the
# schema, then super() tried to re-create the same database — the
# DuplicateDatabase prompt (EOFError under CI) on any real DB test, and a
# "yes" at the prompt DROPPED the pre-initialised DB empty AFTER the load.
# AGENTS.md documented it as a working "Alternative" — the path a fresh
# agent would land on. Deleted with its module; the standing gate
# tests/security/test_no_dead_test_runner_p79.py pins the closure (no
# runner subclass, no TEST_RUNNER assignment). Django's default
# DiscoverRunner applies if anyone drives `manage.py test` — which
# DEPLOYMENT §7 already says is not this repo's runner.

# Synchronous Celery
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Speed up tests
DEBUG_PROPAGATE_EXCEPTIONS = True

# P17/BE-L3: the /admin/ route mounts only when ENABLE_ADMIN is true
# (gated in config/urls.py — development convenience, production OFF).
ENABLE_ADMIN = config("ENABLE_ADMIN", default=False, cast=bool)

# P226 (LSG10-L05, the 2026-12-16 report 2): the tolerant urlconf
# profile — the router's module-include seam logs every ImportError at
# ERROR and FAILS THE BOOT outside tests (a broken module import
# serving a partial API behind a green /health/ is the silent-partial-
# outage the audit found). The test suite keeps the tolerant shape (its
# own module-swapping patterns rely on it) — but the ERROR log still
# fires, so a broken test-environment import is never silent.
URLCONF_TOLERANT_IMPORTS = True
