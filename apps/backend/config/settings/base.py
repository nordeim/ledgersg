"""
Django settings for LedgerSG API.

For more information on this file, see:
https://docs.djangoproject.com/en/5.2/topics/settings/

For the full list of settings and their values, see:
https://docs.djangoproject.com/en/5.2/ref/settings/
"""

from datetime import timedelta
from pathlib import Path

from decouple import Csv, config, strtobool

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# =============================================================================
# CORE SETTINGS
# =============================================================================

# P96/M-01 (audit): NO insecure default — the base profile requires
# SECRET_KEY from the environment (django-environ raises
# ImproperlyConfigured without it); the dev/testing profiles set their
# own explicit, clearly-labelled throwaway keys; production/service
# already reject weak keys at their own gates.
SECRET_KEY = config("SECRET_KEY")

# P97/A15 (audit report 2's H-02): the AP-secret envelope + the egress
# allow-list. AP_ENCRYPTION_KEY is the Fernet key sealing
# access_point_api_key at write (the dev/testing profiles set labelled
# throwaways; production takes it from the environment — never a repo
# literal); AP_URL_ALLOWLIST is the only set of hosts the transmission
# egress will ever contact (the documented Access Point endpoints).
# P132/M-06: AP_ENCRYPTION_KEY_PREVIOUS is the decrypt-only rotation
# window — tokens sealed under the OLD key keep transmitting while the
# operator rotates (seal always uses the primary). Empty/unset = no
# window (the single-key posture). The rotation runbook: DEPLOYMENT
# §12.6; the boot gate: ledgersg.E097 (config/settings/boot_gates.py — the
# production and service profiles).
AP_ENCRYPTION_KEY = config("AP_ENCRYPTION_KEY", default="")
AP_ENCRYPTION_KEY_PREVIOUS = config("AP_ENCRYPTION_KEY_PREVIOUS", default="")
# P136/H-02: the MFA-secret envelope (the P97 doctrine applied to the
# TOTP secret): MFA_ENCRYPTION_KEY seals core.totp_device.secret at
# write; MFA_ENCRYPTION_KEY_PREVIOUS is the same decrypt-only rotation
# window. The dev/testing profiles set labelled throwaways; the boot
# gate is ledgersg.E098 (config/settings/boot_gates.py — the production
# and service profiles) + the runbook DEPLOYMENT §12.9.
MFA_ENCRYPTION_KEY = config("MFA_ENCRYPTION_KEY", default="")
MFA_ENCRYPTION_KEY_PREVIOUS = config("MFA_ENCRYPTION_KEY_PREVIOUS", default="")
# P254 (report _4's LSG18-L06b hardening half): the recovery-digest
# server pepper — with it set, the recovery-code mint writes
# HMAC-SHA-256 digests under the pepper (a leaked code_hash column
# alone cannot be brute-forced offline; the pepper is not in the
# database), and the consume probes BOTH forms (the dual-read
# migration window — pre-pepper rows keep consuming; the E097/E098
# rotation precedent). The production boot gate is ledgersg.E100
# (config/settings/boot_gates.py — the production and service profiles) +
# the runbook DEPLOYMENT §12.9c: recovery rows with no pepper refuse the
# production boot.
MFA_RECOVERY_PEPPER = config("MFA_RECOVERY_PEPPER", default="")
# P350 (the register's MFAA-01): the mint-seam posture marker — the
# serving profiles (production + service) set True; the runtime mint
# refuses an un-peppered recovery-code set there (the E100 boot gate's
# own window — rows-present-only — closed at the source). A settings
# LITERAL, never env-driven: turning the protection off is a profile
# decision, not an operator choice. Dev/testing keep False (the
# documented throwaway posture; the z-sandbox mirror's empty default).
MFA_RECOVERY_PEPPER_REQUIRED = False
# P237/M07 (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09 — the
# filing-governance secure default): when True, the filing seam
# refuses a factor-less PRIVILEGED filer even inside the 14-day
# enrolment grace (statutory filing waits for the factor). The
# P334: a boolean knob's BLANK/whitespace value means UNSET (the
# P106/F-0 idiom carried to `cast=bool`). python-decouple resolves a
# present-but-empty key to "" and `bool("")` is False, while a
# whitespace-padded value RAISES at import ("Invalid truth value") — so
# the documented `.env.example` shape (`REQUIRE_FILING_MFA=`) silently
# disabled the production default, and a stray space killed the boot.
# Only the blank normalizes; an explicit false/0/no/off is the
# operator's choice and still casts.
# P335/A6: the PADDING normalizes too. decouple strips `.env` file values
# but never `os.environ` — a compose `environment:` block or a k8s secret
# carries `" true"` / `"true\n"`, which reached `cast=bool` and crashed
# the boot at import ("Invalid truth value"). The stripped token goes
# through decouple's own parser, so the accepted token set and its error
# on genuine garbage ("maybe") are unchanged.
def _config_bool(key: str, *, default: bool) -> bool:
    raw = config(key, default=None)
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return default
    if isinstance(raw, str):
        return bool(strtobool(raw.strip()))
    return bool(raw)


# dev/testing default is False — the P150 grandfather doctrine the
# e2e-pinned bootstrap journey rides; the production AND service
# profiles (the two HTTP-serving profiles — P336/D4) override the
# default to True (the secure public-filing posture the reports
# demanded). The sole-filer break-glass record stays REGISTERED.
REQUIRE_FILING_MFA = _config_bool("REQUIRE_FILING_MFA", default=False)
# P240/M06-deeper (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08 — the
# claim-then-verify UEN lifecycle): the PENDING (unverified) UEN
# reservation's window, in days. A claim that is not verified inside
# the window EXPIRES — the lazy sweeper releases the org row's uen
# back to the pool so the legitimate entity can claim it WITHOUT
# database edits (the audit's own acceptance line). The default is 14
# — the P150 enrolment-grace convention, the repo's own grace
# vocabulary. A VERIFIED claim never expires (the standing reservation).
UEN_CLAIM_WINDOW_DAYS = config("UEN_CLAIM_WINDOW_DAYS", default=14, cast=int)
# P241/M07-deeper (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09 — the
# filing-governance finding): the sole-filer break-glass record's
# emergency window, in days. A record created under strict four-eyes
# (the P208 require_four_eyes_filing knob, the sole-filer shape) grants
# the sole filer's filing for EXACTLY this window — then the lazy
# sweep flips it to EXPIRED. The default is 7 — deliberately shorter
# than every 14-day grace in the repo (the P150 enrolment window, the
# P231 F7 request window): an emergency grant, never a standing
# policy. The independent review (the operator shell) never mutates
# the grant — it stamps reviewed_by/reviewed_at beside its own note.
FILING_BREAK_GLASS_WINDOW_DAYS = config(
    "FILING_BREAK_GLASS_WINDOW_DAYS", default=7, cast=int
)
# P137/H-02 (the second leg): the breach-corpus screening knobs — the
# HIBP-style corpus files (sha1-hex per line for passwords,
# sha256-hex for emails). UNSET (the default "") or a missing file
# means screening is OFF — the availability doctrine: never a boot
# gate, never a login blocker (the DEPLOYMENT §12.10 runbook documents
# the operator's corpus posture; the dev profile may point at the
# repo's data/ sample pair as the demonstrated posture).
BREACH_PASSWORD_CORPUS_FILE = config("BREACH_PASSWORD_CORPUS_FILE", default="")
BREACH_EMAIL_CORPUS_FILE = config("BREACH_EMAIL_CORPUS_FILE", default="")
# P193 (report 1's L-2): the health-endpoint detail gate. UNSET (the
# default "") keeps the full detail body — the dev-parity + Docker
# healthcheck + readiness-gate contract every standing pin holds.
# SET on an externally reachable deployment, the detail blocks
# (audit_emit counters, breach_corpus loaded flags) render ONLY for
# requests carrying the matching X-Health-Token header (the in-network
# healthcheck's own channel) — the public body shrinks to the
# status/connectivity/version trio.
HEALTH_DETAIL_TOKEN = config("HEALTH_DETAIL_TOKEN", default="")
# P202 (docker/README.md row 20's registered closure, option 2): the
# split-host hint-cookie Domain knob. Unset/empty (the default) = the
# JS-readable ``session_hint`` marker stays HOST-ONLY — the localhost
# DX posture and the mirror untouched; set (e.g. "ledgersg.example")
# = the hint cookie carries the ``Domain`` attribute so the WEB
# hostname's JS can read the evidence marker across the split-host
# topology and the pre-flight refresh fires after a reload. Only the
# HINT moves — the HttpOnly refresh token stays host-only on the API
# host (where it is sent and needed).
SESSION_HINT_COOKIE_DOMAIN = config("SESSION_HINT_COOKIE_DOMAIN", default="")
# P201 (audits 2026-12-12_5 R5-I4 / _6 LSG-L-01): the build-provenance
# knob — the CI/image build injects the commit SHA it built from.
# When set, the health body carries it as ``build_sha`` (the
# deploy-provenance surface); unset (the local/dev default) the key
# stays absent — the additive contract.
LEDGERSG_BUILD_SHA = config("LEDGERSG_BUILD_SHA", default="")
# P188 (audit 2's M-07): the corpus resource ceiling — a corpus file over
# this many bytes reads as OFF (the availability doctrine: never a boot
# gate, never a login blocker) with a loud logger.error; 0 = unbounded
# (the operator's explicit escape hatch for a huge corpus on a huge host).
BREACH_CORPUS_MAX_BYTES = config("BREACH_CORPUS_MAX_BYTES", cast=int, default=268_435_456)
AP_URL_ALLOWLIST = config(
    "AP_URL_ALLOWLIST",
    default="api.storecove.com,api-sandbox.storecove.com",
    cast=Csv(),
)

DEBUG = config("DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = config("ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())

# =============================================================================
# APPLICATION DEFINITION
# =============================================================================

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",  # H-05: refresh-token revocation
    "corsheaders",
    "django_filters",
    "django_celery_beat",
    "django_ratelimit",
    "csp",  # SEC-003: Content Security Policy
]

LOCAL_APPS = [
    "common",
    "apps.core",
    "apps.coa",
    "apps.gst",
    "apps.journal",
    "apps.invoicing",
    "apps.banking",
    "apps.peppol",
    "apps.reporting",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# =============================================================================
# MIDDLEWARE
# =============================================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",  # CORS must be early to handle preflight
    "csp.middleware.CSPMiddleware",  # SEC-003: Content Security Policy
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "common.middleware.tenant_context.TenantContextMiddleware",
    "common.middleware.audit_context.AuditContextMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# =============================================================================
# URL CONFIGURATION
# =============================================================================

ROOT_URLCONF = "config.urls"

# =============================================================================
# TEMPLATES
# =============================================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# =============================================================================
# WSGI / ASGI
# =============================================================================

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# =============================================================================
# DATABASE
# =============================================================================

# PostgreSQL with custom backend for schema search_path
DATABASES = {
    "default": {
        "ENGINE": "common.db.backend",
        "NAME": config("DB_NAME", default="ledgersg"),
        "USER": config("DB_USER", default="ledgersg"),
        "PASSWORD": config("DB_PASSWORD", default="ledgersg"),
        "HOST": config("DB_HOST", default="localhost"),
        "PORT": config("DB_PORT", default="5432"),
        "ATOMIC_REQUESTS": True,  # Required for RLS SET LOCAL
        "CONN_MAX_AGE": 600,
        "OPTIONS": {
            "options": "-c search_path=core,coa,gst,journal,invoicing,banking,audit,public",
        },
    }
}

# Custom database router for future read-replica support
DATABASE_ROUTERS = ["common.db.routers.DatabaseRouter"]

# =============================================================================
# PASSWORD VALIDATION
# =============================================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
    # P137/H-02 (audit 2's second leg): the NIST-800-63B breached-password
    # rejection — the corpus-hit password is refused at BOTH consumption
    # sites (register + change-password) with ONE validator. The corpus
    # unset/missing skips silently (the availability doctrine).
    {
        "NAME": "apps.core.validators.BreachCorpusPasswordValidator",
    },
]

# =============================================================================
# INTERNATIONALIZATION
# =============================================================================

LANGUAGE_CODE = "en-sg"

TIME_ZONE = "Asia/Singapore"

USE_I18N = True

USE_TZ = True

# =============================================================================
# STATIC FILES
# =============================================================================

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# P17/BE-L4: Django 6 reads only the STORAGES dict — the legacy
# STATICFILES_STORAGE setting was a silent no-op (verified against the
# installed django package: zero reads), so the WhiteNoise manifest
# contract never actually engaged. Base uses plain staticfiles storage
# (development); production overrides the backend below.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

# =============================================================================
# DEFAULT PRIMARY KEY FIELD TYPE
# =============================================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# =============================================================================
# AUTHENTICATION
# =============================================================================

# Custom user model
AUTH_USER_MODEL = "core.AppUser"

# =============================================================================
# EMAIL + THE P89 EMAIL-TOKEN INVITATIONS
# =============================================================================

# The transactional sender (the console backend in dev/test — the sandbox
# has no SMTP; production wires the real backend per docs/DEPLOYMENT.md).
DEFAULT_FROM_EMAIL = config("DEFAULT_FROM_EMAIL", default="noreply@ledgersg.sg")

# P89: the web origin the email-token invitation claim links point at
# (/register?email=…&token=… — the single-use capability delivered by
# email; consumed by apps/core/services/email_invitation_service.py).
INVITATION_WEB_URL = config("INVITATION_WEB_URL", default="http://localhost:3000")

# =============================================================================
# DJANGO REST FRAMEWORK
# =============================================================================

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.core.authentication.CORSJWTAuthentication",  # CORS-aware JWT auth
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": "common.pagination.StandardPagination",
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "common.renderers.DecimalSafeJSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
    # P7/F-19: the key is "EXCEPTION_HANDLER" — DRF does not namespace it
    # under "DEFAULT_*". The pre-P7 "DEFAULT_EXCEPTION_HANDLER" key was
    # silently ignored, so api_settings fell back to DRF's default handler
    # and every LedgerSGException that wrap_response re-raises (auth-denied,
    # GST calculation, Peppol transmission, ...) surfaced as an unhandled
    # 500 instead of its mapped status code.
    "EXCEPTION_HANDLER": "common.exceptions.custom_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "20/minute",
        "user": "100/minute",
    },
    "PAGE_SIZE": 50,
}

# P347 (12-31_2 C-01b's code-level half): the DEBUG technical-500 settings
# frame masks the Redis/Celery/DSN credential URLs — the default filter's
# key classes let CELERY_BROKER_URL, CELERY_RESULT_BACKEND and the CACHES
# LOCATION render verbatim (embedded Redis password included). Every
# settings tier inherits this default. See config/settings/reporter_filter.py.
DEFAULT_EXCEPTION_REPORTER_FILTER = (
    "config.settings.reporter_filter.MaskingReporterFilter"
)

# =============================================================================
# JWT CONFIGURATION
# =============================================================================

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,
    "VERIFYING_KEY": None,
    "AUTH_HEADER_TYPES": ("Bearer",),
    "AUTH_HEADER_NAME": "HTTP_AUTHORIZATION",
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
    "TOKEN_TYPE_CLAIM": "token_type",
}

# =============================================================================
# CELERY CONFIGURATION
# =============================================================================

CELERY_BROKER_URL = config("REDIS_URL", default="redis://localhost:6379/0")
CELERY_RESULT_BACKEND = config("REDIS_URL", default="redis://localhost:6379/0")

CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE
CELERY_ENABLE_UTC = True

CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

# =============================================================================
# RATE LIMITING CONFIGURATION
# =============================================================================

RATELIMIT_ENABLE = config("RATELIMIT_ENABLE", default=True, cast=bool)

RATELIMIT_CACHE_PREFIX = "ratelimit"

RATELIMIT_VIEW = "common.exceptions.rate_limit_exceeded_view"

RATELIMIT_USE_CACHE = "default"

RATELIMIT_HEADERS_ENABLE = True

# Login rate limits (SEC-002) as settings knobs — the auth views resolve them
# through config.ratelimits (django-ratelimit dotted-path rates are evaluated
# per request). Production defaults; development.py raises the IP budget for
# `npm run test:e2e:full` (~11 login attempts/run). P4.
LOGIN_RATELIMIT_IP = "10/minute"

LOGIN_RATELIMIT_USER = "30/minute"

# P137/H-02: the step-up endpoint's own budget (the one NEW surface of
# the sprint, gated at birth). Production keeps the tight 5/minute
# default; the development profile raises it for the local e2e budget
# (the same knob pattern as the login pair above).
MFA_STEPUP_RATELIMIT_USER = "5/minute"

# P140 — the P136 MFA-trio ratelimit retrofit (the register's row 2:
# posture parity for the enrollment/confirm/deactivate POSTs — the
# last three budgetless POSTs in the auth namespace). The confirm's
# code brute-force is already covered by the device-scoped 5×/15-min
# lockout (defense in depth); the begin's pending-row churn is bounded
# to one live row (the flood guard); the deactivate is the REAL gap —
# its password re-auth calls authenticate() directly, bypassing the
# P101 account lockout entirely, so the per-user knob is that surface's
# own gate. The enroll pair is method-scoped to POST (the shared
# GET+POST view's status read stays unlimited — every authenticated
# GET in the tree is unlimited, the P139 webauthn-list precedent).
# Development raises all four for the local e2e budget (the mfa spec
# drives the trio per run).
MFA_ENROLL_RATELIMIT_IP = "10/minute"

MFA_ENROLL_RATELIMIT_USER = "5/minute"

MFA_CONFIRM_RATELIMIT_USER = "10/minute"

MFA_DEACTIVATE_RATELIMIT_USER = "5/minute"

# P145 (audit 1's M-03): the two last budgetless credential-bearing
# views — the change-password old-password verdict and the passkey
# removal's password re-auth. Both now also ride the shared
# lockout-aware verifier (verify_password_with_lockout — the P101
# accounting at every password-verified seam); these knobs are the
# view-level flood guards.
CHANGE_PASSWORD_RATELIMIT_USER = "5/minute"  # noqa: S105 — a rate expression, not a secret

WEBAUTHN_REMOVE_RATELIMIT_USER = "5/minute"
# P146/F-10: the registration pair — the two register surfaces join the
# budgeted set (every begin was budgeted; the registers were the gap)
WEBAUTHN_REGISTER_RATELIMIT_IP = "10/minute"
WEBAUTHN_REGISTER_RATELIMIT_USER = "30/minute"

# P139/H-02: the WebAuthn posture pair — the RP id (the passkey's
# scope; the browser only offers credentials bound to it) + the origin
# (the ceremony's clientData origin the verifier pins). Dev/testing
# default to localhost; production sets its own (the DEPLOYMENT §12.11
# runbook). A mismatched pair simply refuses the ceremony — never a
# boot gate (no secret involved).
WEBAUTHN_RP_ID = config("WEBAUTHN_RP_ID", default="localhost")
WEBAUTHN_ORIGIN = config("WEBAUTHN_ORIGIN", default="http://localhost:3000")

# P139/H-02: the webauthn login/begin budget (the login pair's own
# posture — the endpoint takes email+password). The register/assertion
# begins ride the authenticated budget already; the step-up sibling's
# brute-force surface is the challenge TTL itself (120s, single-use).
# P234/Y12: the pair honours the env seam (the P215/CR default-parity
# shape) — env unset: byte-identical to the pre-P234 literals.
WEBAUTHN_RATELIMIT_IP = str(config(
    "WEBAUTHN_RATELIMIT_IP", default="10/minute"
))
WEBAUTHN_RATELIMIT_USER = str(config(
    "WEBAUTHN_RATELIMIT_USER", default="5/minute"
))

# Refresh endpoint throttle (P6/E-1) — same knob pattern. The full e2e
# suite legitimately issues ~37 refreshes against the local dev server
# (session-persistence specs + token rotation); development.py raises the
# budget. Production keeps 20/minute.
REFRESH_RATELIMIT_IP = "20/minute"

# Register endpoint throttle (P11 live gate) — same knob pattern. The e2e
# self-serve spec registers one user per `test:e2e:full` run; re-running
# the suite against the local dev server exhausted the hardcoded 5/hour
# literal with no settings-driven way to raise the development budget.
# Production keeps 5/hour.
REGISTER_RATELIMIT_IP = "5/hour"

# P101/A14 — the account-security surfaces' rate knobs (the same pattern).
# The reset REQUEST is the email-flood vector (production 5/hour); the
# CONFIRM is the brute-force surface on a 256-bit token (production
# 10/hour, defense in depth); the email-verification pair shares 5/hour.
# Development raises all three for the local e2e budget (development.py).
PASSWORD_RESET_RATELIMIT_IP = "5/hour"  # noqa: S105 — a rate expression, not a secret

PASSWORD_RESET_CONFIRM_RATELIMIT_IP = "10/hour"  # noqa: S105 — a rate expression, not a secret

VERIFY_EMAIL_RATELIMIT_IP = "5/hour"

# P102/M-03 — the PDPA surfaces' rate knobs (the same pattern): the
# subject-access export (can_export_data-gated, production 20/hour) and
# the erasure (can_manage_org-gated, production 10/hour). Development
# raises both for the local e2e budget (development.py).
PDPA_EXPORT_RATELIMIT_IP = "20/hour"  # noqa: S105 — a rate expression, not a secret

PDPA_ERASE_RATELIMIT_IP = "10/hour"  # noqa: S105 — a rate expression, not a secret

# P101/A14 — the rate-limit IP keying: the audit's finding was the
# key="ip" → REMOTE_ADDR coupling with no trusted-proxy story. django-
# ratelimit 4.1.0 consults RATELIMIT_IP_META_KEY natively (unset =
# REMOTE_ADDR — the spoof-resistant DEFAULT: a client-supplied
# X-Forwarded-For is IGNORED). Set it ONLY behind exactly one trusted
# reverse proxy, to the dotted path of the rightmost-XFF resolver:
# RATELIMIT_IP_META_KEY=common.ratelimit.client_ip_from_trusted_proxy —
# the entry YOUR proxy observed, never the client-supplied first element.
# See docs/DEPLOYMENT.md §"Reverse-proxy rate limiting".
# P106/F-0: `or None` normalizes the BLANK value to unset —
# apps/backend/.env.example ships `RATELIMIT_IP_META_KEY=` as its
# documented "UNSET (the default — blank)" form, but python-decouple
# resolves that line to "" (not the default above), so a fresh .env
# built from the example turned the keying knob on with an empty
# dotted path and tripped the P101 default-keying gate. Blank now
# means unset, exactly as the template documents.
RATELIMIT_IP_META_KEY = config("RATELIMIT_IP_META_KEY", default=None) or None

# P130/audit-2 M-04 — the trusted-proxy list: the per-request trust
# gate for the rightmost-XFF resolver above. The resolver honours the
# X-Forwarded-For chain ONLY when the request's REMOTE_ADDR is in this
# list (a request from anywhere else keys on its own REMOTE_ADDR — a
# spoofed chain is ignored); an EMPTY list never trusts the chain.
# Production refuses to boot with the meta key set and this list empty
# (config/settings/production.py — the spoofable shape).
# Comma-separated IPs in the env: TRUSTED_PROXIES=10.0.0.1,10.0.0.2
TRUSTED_PROXIES = [
    ip.strip() for ip in config("TRUSTED_PROXIES", default="").split(",") if ip.strip()
]

# P127/H-05 (audit report 2): the host-level changed_fields disclosure
# window. The changed_fields column shipped at P105; rows created
# before this instant may carry an EMPTY changed_fields (backfilled at
# P106 — the pre-P105 NULLs are unrecoverable), so a reader of the
# historical window cannot distinguish "no fields changed" from "the
# column did not exist". Each host pins its own P105/P106 deployment
# boundary here (ISO-8601); blank/absent = full coverage (no
# disclosure). The audit-log read surface (AuditLogListView) surfaces
# it as `field_level_deltas_from` in both envelope shapes; the CSV
# export stays byte-identical (the disclosure lives in the list
# envelope, the UI banner, and the docs).
AUDIT_CHANGED_FIELDS_FROM = config("AUDIT_CHANGED_FIELDS_FROM", default=None) or None

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": config("REDIS_URL", default="redis://localhost:6379/1"),
    }
}

# =============================================================================
# CORS CONFIGURATION
# =============================================================================

CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS",
    default="http://localhost:3000,http://127.0.0.1:3000",
    cast=Csv(),
)

CORS_ALLOW_CREDENTIALS = True

# Preflight configuration for browser CORS support
CORS_ALLOW_METHODS = [
    "DELETE",
    "GET",
    "OPTIONS",
    "PATCH",
    "POST",
    "PUT",
]

CORS_ALLOW_HEADERS = [
    "accept",
    "accept-encoding",
    "authorization",
    "content-type",
    "dnt",
    "origin",
    "user-agent",
    "x-csrftoken",
    "x-requested-with",
]

CORS_PREFLIGHT_MAX_AGE = 86400  # 24 hours

# =============================================================================
# SECURITY HEADERS
# =============================================================================

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# HTTPS settings (enabled in production)
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

# =============================================================================
# SEC-003: CONTENT SECURITY POLICY (CSP)
# =============================================================================

# CSP Configuration (django-csp 4.0+)
# Run in report-only mode first to identify violations before enforcement
CONTENT_SECURITY_POLICY = None  # Disable enforcing mode initially

# Report-Only mode configuration
CONTENT_SECURITY_POLICY_REPORT_ONLY = {
    "DIRECTIVES": {
        # Strict defaults - force explicit allowances for every resource type
        "default-src": ["'none'"],
        # Script sources - prohibit inline scripts for XSS mitigation
        "script-src": ["'self'"],
        # Style sources - unsafe-inline needed for Django admin forms
        "style-src": ["'self'", "'unsafe-inline'"],
        # Image sources
        "img-src": ["'self'", "data:", "blob:"],
        # Font sources
        "font-src": ["'self'", "data:"],
        # Connect sources (API calls)
        "connect-src": ["'self'"],
        # Block plugins (Flash, Java, etc.)
        "object-src": ["'none'"],
        # Base tag restriction
        "base-uri": ["'self'"],
        # Prevent clickjacking
        "frame-ancestors": ["'none'"],
        # Frame sources
        "frame-src": ["'none'"],
        # Form submission restriction
        "form-action": ["'self'"],
        # Force HTTPS
        "upgrade-insecure-requests": [],
        # CSP violation reporting endpoint
        "report-uri": ["/api/v1/security/csp-report/"],
    },
}

# Legacy CSP_* settings removed - django-csp 4.0+ uses dict-based config
# See CONTENT_SECURITY_POLICY_REPORT_ONLY above

# =============================================================================
# LOGGING
# =============================================================================

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {message}",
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
        "ledgersg": {
            "handlers": ["console"],
            "level": "DEBUG",
            "propagate": False,
        },
    },
}

# =============================================================================
# SENTRY CONFIGURATION (Production only)
# =============================================================================

SENTRY_DSN = config("SENTRY_DSN", default=None)

if SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.celery import CeleryIntegration
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[
            DjangoIntegration(),
            CeleryIntegration(),
        ],
        traces_sample_rate=0.1,
        profiles_sample_rate=0.1,
    )


# ─────────────────────────────────────────────────────────────────────────────
# P243 (ADR-12, the 2026-12-18 audits' L03 rows): the lifecycle-window
# boot bounds — each window knob must land in [1, 365] or manage.py
# check fails loudly naming the setting (a config typo must never
# silently weaken the time limits the governance rungs introduced).
# Registered at the base profile: every settings profile inherits it.
from typing import Any  # noqa: E402

from django.core import checks as _p243_checks  # noqa: E402


@_p243_checks.register("compatibility")
def check_lifecycle_window_bounds(  # noqa: ARG001 — the checks contract
    app_configs: object, **kwargs: object
) -> list[Any]:
    from django.conf import settings as _settings

    errors: list[Any] = []
    for name in ("UEN_CLAIM_WINDOW_DAYS", "FILING_BREAK_GLASS_WINDOW_DAYS"):
        value = getattr(_settings, name, None)
        if value is None:
            continue
        try:
            as_int = int(value)
        except (TypeError, ValueError):
            as_int = -1  # the non-numeric shape falls to the range refusal
        if not (1 <= as_int <= 365):
            errors.append(
                _p243_checks.Error(
                    f"{name} = {value!r} is outside the accepted range "
                    "[1, 365] — a lifecycle window must be a positive, "
                    "upper-bounded number of days (a typo here silently "
                    "weakens the exact time limits the governance rungs "
                    "introduced).",
                    id="ledgersg.E110",
                    hint="Set a value between 1 and 365 (the defaults: "
                    "UEN_CLAIM_WINDOW_DAYS=14, FILING_BREAK_GLASS_WINDOW_DAYS=7).",
                )
            )
    return errors

@_p243_checks.register("compatibility")
def check_schema_rung_ledger(
    app_configs: object = None, **kwargs: object
) -> list[Any]:
    """P244 (v1.2.83): E111 — the rung-drift gate. The durable
    migration ledger's newest version must match the schema file's
    header version; a trailed ledger (the held-volume posture: the
    file moved, the volume did not) answers a WARNING naming the
    apply script. Fail-open at the check layer: a missing table (the
    pre-v1.2.83 volume, the scratch-DB first boot) answers a HINT,
    never a crash.

    P300/A1: the newest-version computation is the NUMERIC-TUPLE
    doctrine (the stamper's own ``_version_tuple`` shape —
    ``scripts/_stamp_schema_rung.py:86``), never the lexical
    ``SELECT max(version)`` text max the check was born with: a
    fully-runged volume holding BOTH '1.2.99' and '1.2.101' rows
    answers '1.2.99' lexically ('9' > '1' at the patch position) and
    the check false-fired "the ledger trails the file" on every
    volume that had received all rungs since v1.2.100 landed (P294)
    — the exact class the P294 a2-probe fix documented for the
    probe side ("the stamper's own _version_tuple doctrine exists
    for exactly this"); this check was the family's missed member.
    Malformed ledger rows are skipped boot-safely (the never-crash
    clause); an empty/unparseable ledger keeps the warning posture
    — a file at the current rung over an empty ledger IS drift.

    P304/A: the FILE-side header read joins the same canonical
    doctrine (the clause-for-clause symmetry on the family's last
    unaligned surface) — a header that is not a canonical triplet
    (a leading-zero or Unicode-digit shape, parsed from a hand-edit
    past the stamper's gate) answers the malformed-header WARNING
    below instead of parsing numeric-equal and equating the ledger
    (the false-silent class this family closed on the row side at
    P301/P302; both shapes reproduced live before this clause
    landed). A canonical header over a canonical ledger still
    answers silent.

    P305/A: the CAPTURE-side completion (the P304 changeset
    self-audit's fresh-eyes F1 row) — the regex now captures the
    FULL dotted-digit run, so a 4-part hand-edited header
    ``'1.2.101.1'`` reaches the guard whole (the old
    ``(\\d+\\.\\d+\\.\\d+)`` capture took only the ``'1.2.101'``
    PREFIX, passed the guard clause-for-clause, and equated the
    ledger — the truncation false-silent, reproduced live on this
    check by the P305 session's own probe). The guard's
    ``len(parts) == 3`` clause carries the verdict for the first
    time on this surface (it was tautological under the 3-group
    capture); a 2-part header answers the warning too (the old
    None-silent). The canonical capture is byte-identical —
    ``'1.2.101'`` over a canonical ledger still answers ``[]``."""
    import re as _re
    from pathlib import Path as _Path

    schema = _Path(__file__).resolve().parents[2] / "database_schema.sql"
    if not schema.exists():
        return []
    header = _re.search(
        r"Version:\s+(\d+(?:\.\d+)*\.?)", schema.read_text(encoding="utf-8")
    )
    if header is None:
        return []
    file_version = header.group(1)
    file_parts = file_version.split(".")
    # P304/A: the file-side read joins the family's canonical
    # doctrine (the clause-for-clause symmetry on its last unaligned
    # surface — the P301/P302 ledger-side clauses, the P303/A name
    # correction, and now the FILE-side guard). The threat model
    # differs from the ledger side (the file is repo-controlled and
    # the stamper gates the header through ``_is_canonical_triplet``
    # at stamp time — a malformed header means a hand-edit past the
    # gate), but the family's own never-false-silent doctrine
    # governs BOTH sides: a leading-zero header ``'1.2.0101'``
    # parsed ``int('0101')`` → 101 → the tuple EQUATED a canonical
    # ledger → the check answered ``[]`` (the exact masking class
    # the ledger-side guard rejects); an Arabic-Indic (Nd) header
    # ``'1.2.١٠١'`` parsed numeric-equal the same way (Python's
    # ``re`` ``\d`` matches the Nd category). Both reproduced live
    # before this clause landed. A malformed header now answers the
    # warning arm below — the hand-edit surfaced, never equated.
    # P305/A: the capture-side completion — the widened capture
    # ``\d+(?:\.\d+)*\.?`` hands the guard the FULL dotted run:
    # the ``len(file_parts) == 3`` clause is now the load-bearing
    # discriminator (the 4-part truncation escape and the 2-part
    # None-silent both land in the warning arm instead of the
    # equated silent).
    if not (
        len(file_parts) == 3
        and all(
            part.isascii()
            and part.isdigit()
            and not (len(part) > 1 and part.startswith("0"))
            for part in file_parts
        )
    ):
        return [
            _p243_checks.Warning(
                f"The schema file's own header version "
                f"{file_version!r} is not the canonical triplet "
                f"shape (the stamper's doctrine: three ASCII-digit "
                f"parts, no leading zeros) — the rung-drift gate "
                f"refuses to equate a non-canonical header (a "
                f"hand-edit past the stamper's gate) and answers "
                f"this warning instead of the false-silent "
                f"comparison.",
                id="ledgersg.E111",
                hint="Restore the canonical header (re-stamp the "
                "rung via scripts/_stamp_schema_rung.py or reload "
                "the file from a clean tree).",
            )
        ]
    file_vt = tuple(int(part) for part in file_parts)
    try:
        from django.db import connection as _connection

        with _connection.cursor() as _cur:
            _cur.execute(
                "SELECT version FROM core.schema_rung_history"
            )
            rows = _cur.fetchall()
    except Exception:  # noqa: BLE001 — the boot gate must never crash the check registry: a missing table (the pre-rung volume) is a HINT, any introspection failure the same
        return [
            _p243_checks.Info(
                "The core.schema_rung_history ledger is not present on "
                "this database (the pre-v1.2.83 volume posture) — the "
                "rung-drift gate is inert until the ledger rung is "
                "applied.",
                id="ledgersg.E111",
                hint="Apply the v1.2.83 rung "
                "(python3 scripts/apply_p244_rung.py) or reload from "
                "the schema file.",
            )
        ]
    parseable: list[tuple[tuple[int, ...], str]] = []
    for row in rows:
        version = row[0] if row else None
        if not isinstance(version, str):
            continue
        parts = version.split(".")
        # P301/A2 + P302/A + P303/A: the guard follows the family's
        # own canonical doctrine (the stamper's
        # ``_is_canonical_triplet`` in ``scripts/_stamp_schema_rung.py``
        # — the name corrected at P303; the P301/P302 prose had called
        # it ``_is_canonical_tuple``) CLAUSE-FOR-CLAUSE:
        # ASCII digits (a superscript row '1.2.²' passes bare
        # ``isdigit()`` then raises at ``int('²')`` OUTSIDE the SQL
        # try/except — crashing the check registry against the
        # never-crash clause; an Arabic-Indic row '1.2.١٠١' parses
        # numeric-equal — a false-silent drift mask) AND no leading
        # zero unless the part is exactly '0' (a row '1.2.0101'
        # parses int('0101') → 101 → the tuple EQUATES the file
        # header — the same masking class the Nd shape closed at
        # P301); every rejected shape is a malformed row here —
        # skipped boot-safely, like every other malformed shape
        # above.
        if (
            len(parts) == 3
            and all(
                part.isascii()
                and part.isdigit()
                and not (len(part) > 1 and part.startswith("0"))
                for part in parts
            )
        ):
            parseable.append((tuple(int(p) for p in parts), version))
    if parseable:
        ledger_vt, ledger_version = max(
            parseable, key=lambda pair: pair[0]
        )
        if ledger_vt == file_vt:
            return []
        newest = repr(ledger_version)
    else:
        newest = "none (no readable rung rows)"
    return [
        _p243_checks.Warning(
            f"The schema rung ledger trails the schema file: the "
            f"database's newest recorded rung is {newest} "
            f"while the tree's schema file is v{file_version} (the "
            f"held-volume posture — the volume has not received the "
            f"newer rung).",
            id="ledgersg.E111",
            hint="Run python3 scripts/apply_p244_rung.py (the "
            "env-parameterized apply path) or reload from the schema "
            "file.",
        )
    ]


# P266 (the P265 register's E111-family extension): the object-set
# boot proof. E101 proves the seven schemas EXIST; E111 proves the
# rung-ledger version; NEITHER proves the object set — a
# manually-dropped table or policy answered silent at boot. The census
# constants below re-pin IN-STEP on every census-moving rung (the
# corpus convention: P263/P264/P265 all carried 48/157; the v1.2.89
# rung was trigger-body-only, the census HOLDS).
E112_SCHEMAS = ("core", "coa", "gst", "journal", "invoicing", "banking", "audit")
E112_EXPECTED_TABLES = 48
E112_EXPECTED_POLICIES = 158


@_p243_checks.register("compatibility")
def check_schema_object_set(  # noqa: ARG001 — the checks contract
    app_configs: object = None, **kwargs: object
) -> list[Any]:
    """P266 (v1.2.89): E112 — the census drift gate (WARNING-level per
    the registered design). Counts the E101 schema set's tables and the
    RLS policies against the tree's census; a drifted count answers a
    warning naming the drift and the apply-path remedy. An unreachable
    database answers SILENT (the E096 conservative precedent — the
    connection failure is the app's own boot failure, not a finding).
    """

    def _count(cur: Any, sql: str, params: Any = None) -> int | None:
        try:
            cur.execute(sql, params)
            row = cur.fetchall()
            return int(row[0][0]) if row else None
        except Exception:  # noqa: BLE001 — the E096 silent precedent
            return None

    from django.db import connections

    try:
        with connections["default"].cursor() as cur:
            # the schema names flow through the params list (the E101
            # ANY(%s) idiom — S608-safe). The table filter is the P213
            # census convention: Django's own tables (auth_*,
            # django_*, token_blacklist_*) are not domain objects —
            # excluded so the count matches the census the corpus
            # family pins.
            tables = _count(
                cur,
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema = ANY(%s) "
                "AND table_name NOT LIKE 'django_%' "
                "AND table_name NOT LIKE 'auth_%' "
                "AND table_name NOT LIKE 'token_blacklist_%'",
                [list(E112_SCHEMAS)],
            )
            policies = _count(cur, "SELECT count(*) FROM pg_policies")
    except Exception:  # noqa: BLE001 — the connection-refused posture
        return []

    findings: list[Any] = []
    if tables is not None and tables != E112_EXPECTED_TABLES:
        findings.append(
            _p243_checks.Warning(
                f"The schema object set drifted: the database carries "
                f"{tables} tables over the E101 schemas while the tree's "
                f"census pins {E112_EXPECTED_TABLES} (a manually-dropped "
                f"or added object — the rung ledger's version stays "
                f"honest while the objects behind it drift).",
                id="ledgersg.E112",
                hint="Reload the schema from database_schema.sql (the "
                "fresh-load census) or apply the pending rung — the "
                "operator decides; a drifted object set is a remediation "
                "posture, never a boot error.",
            )
        )
    if policies is not None and policies != E112_EXPECTED_POLICIES:
        findings.append(
            _p243_checks.Warning(
                f"The RLS policy set drifted: the database carries "
                f"{policies} policies while the tree's census pins "
                f"{E112_EXPECTED_POLICIES} (a dropped policy is a "
                f"tenant-isolation posture — investigate before the next "
                f"request).",
                id="ledgersg.E112",
                hint="Reload the schema from database_schema.sql (the "
                "fresh-load census) or apply the pending rung.",
            )
        )
    return findings


