"""
Dotted-path rate callables for django-ratelimit (P4).

django-ratelimit resolves `rate="module.callable"` lazily at request time
(`django_ratelimit.core.get_usage` imports the path and calls it with
`(group, request)`), which is what lets the login limits be SETTINGS-driven
knobs instead of decorator literals:

- base settings (production defaults): LOGIN_RATELIMIT_IP = "10/minute",
  LOGIN_RATELIMIT_USER = "30/minute" — the documented SEC-002 posture,
  unchanged
- development settings raise the IP budget because `npm run
  test:e2e:full` legitimately issues ~11 login attempts per run against the
  local dev server (7 pre-P3 specs + 3 session-persistence specs + 1
  bad-password assertion) and the old 10/min-per-IP limit 429'd the tail of
  the suite
- testing settings: RATELIMIT_ENABLE = False (the suite self-limits)

The guardrail is never weakened in production — only the development
budget moves.
"""

from django.conf import settings
from django.http import HttpRequest


def login_ip(group: str, request: HttpRequest) -> str:
    """Per-IP login rate (settings knob; default 10/minute)."""
    return settings.LOGIN_RATELIMIT_IP


def login_user(group: str, request: HttpRequest) -> str:
    """Per-user (or IP fallback) login rate (settings knob; default 30/minute)."""
    return settings.LOGIN_RATELIMIT_USER


def refresh_ip(group: str, request: HttpRequest) -> str:
    """Per-IP refresh rate (P6/E-1 settings knob; default 20/minute).

    The refresh decorator referenced a hardcoded literal, so the full
    e2e suite (which legitimately issues ~37 refreshes via the P4
    session-persistence flow) 429'd mid-run against the local dev server
    with no way to raise the budget without editing code.
    """
    return settings.REFRESH_RATELIMIT_IP


def register_ip(group: str, request: HttpRequest) -> str:
    """Per-IP register rate (P11 live-gate settings knob; default 5/hour).

    Same class as the refresh knob: the register decorator carried a
    hardcoded "5/hour" literal, so re-running the e2e suite against the
    local dev server (one self-serve registration per run) 429'd the
    register step with no settings-driven way to raise the development
    budget. Production posture (5/hour) is unchanged.
    """
    return settings.REGISTER_RATELIMIT_IP


def password_reset_ip(group: str, request: HttpRequest) -> str:
    """Per-IP password-reset request rate (P101 settings knob; default
    5/hour).

    The reset REQUEST is the email-flood vector (a stranger's request
    mints nothing — the always-calm contract — but a registered user's
    request DOES deliver an email). Production keeps the tight 5/hour
    budget; development raises it for the local e2e suite (the new
    password-reset spec requests a reset per run).
    """
    return settings.PASSWORD_RESET_RATELIMIT_IP


def password_reset_confirm_ip(group: str, request: HttpRequest) -> str:
    """Per-IP password-reset confirm rate (P101 settings knob; default
    10/hour).

    The confirm surface is a 256-bit single-use token — brute force is
    computationally infeasible; the limit is defense in depth (and the
    typed-error surface's own flood guard). Development raises it for
    the e2e suite (the replay/revocation assertions confirm repeatedly).
    """
    return settings.PASSWORD_RESET_CONFIRM_RATELIMIT_IP


def verify_email_ip(group: str, request: HttpRequest) -> str:
    """Per-IP email-verification rate (P101 settings knob; default 5/hour —
    shared by the request and confirm surfaces; the confirm is the rarer
    leg of the pair)."""
    return settings.VERIFY_EMAIL_RATELIMIT_IP


def pdpa_export_ip(group: str, request: HttpRequest) -> str:
    """Per-IP PDPA subject-access export rate (P102 settings knob;
    default 20/hour).

    The export is can_export_data-gated (already a privileged member),
    so the limit is defense in depth against a scripted walk of the
    org's contact corpus; development raises it for the local e2e
    budget (the pdpa spec exports per run).
    """
    return settings.PDPA_EXPORT_RATELIMIT_IP


def pdpa_erase_ip(group: str, request: HttpRequest) -> str:
    """Per-IP PDPA erasure rate (P102 settings knob; default 10/hour).

    The erase is can_manage_org-gated and idempotent-calm; the limit is
    the same defense-in-depth posture (a redaction flood is a noisy
    audit event at worst, but a bounded one)."""
    return settings.PDPA_ERASE_RATELIMIT_IP


def webauthn_login_ip(group: str, request: HttpRequest) -> str:
    """Per-IP webauthn login/begin rate (P139 settings knob; default
    10/minute — the login pair's own posture: the endpoint takes
    email+password)."""
    return settings.WEBAUTHN_RATELIMIT_IP


def webauthn_login_user(group: str, request: HttpRequest) -> str:
    """Per-user webauthn login/begin rate (P139 settings knob; default
    5/minute — the challenge mint's own budget; the ceremony TTL is
    120s single-use, so the brute-force surface is the begin itself)."""
    return settings.WEBAUTHN_RATELIMIT_USER


def mfa_stepup_user(group: str, request: HttpRequest) -> str:
    """Per-user MFA step-up rate (P137 settings knob; default 5/minute).

    The one NEW surface of the step-up sprint gets the gate at birth
    (posture parity with the P136 trio is a registered-forward row —
    their brute-force surface is already covered by the device-scoped
    5x/15-min lockout, so this knob is the new endpoint's own budget).
    Production keeps the tight 5/minute default; development raises it
    for the local e2e budget.
    """
    return settings.MFA_STEPUP_RATELIMIT_USER


def mfa_enroll_ip(group: str, request: HttpRequest) -> str:
    """Per-IP MFA enrollment-begin rate (P140 settings knob; default
    10/minute — the login pair's own posture).

    The P140 retrofit closes the register's row 2: the P136 trio's
    posture parity. The begin's abuse surface is pending-device-row
    churn (bounded to one live row per user — the flood guard is the
    belt). Method-scoped to POST: the shared GET+POST view's status
    read stays unlimited.
    """
    return settings.MFA_ENROLL_RATELIMIT_IP


def mfa_enroll_user(group: str, request: HttpRequest) -> str:
    """Per-user MFA enrollment-begin rate (P140 settings knob; default
    5/minute — a human enrolls once)."""
    return settings.MFA_ENROLL_RATELIMIT_USER


def mfa_confirm_user(group: str, request: HttpRequest) -> str:
    """Per-user MFA confirm rate (P140 settings knob; default 10/minute).

    The confirm's code brute-force is already covered by the
    device-scoped 5x/15-min lockout (the primary gate); this knob is
    defense in depth at the view boundary.
    """
    return settings.MFA_CONFIRM_RATELIMIT_USER


def mfa_deactivate_user(group: str, request: HttpRequest) -> str:
    """Per-user MFA deactivate rate (P140 settings knob; default
    5/minute — the retrofit's REAL gap).

    The deactivate's password re-auth calls authenticate() directly,
    which bypasses the P101 account-lockout gate entirely
    (login_user alone writes the failed_login_attempts/locked_until
    state): a stolen access token could drive unlimited password
    attempts through this surface. The knob is that surface's own
    gate.
    """
    return settings.MFA_DEACTIVATE_RATELIMIT_USER


def change_password_user(group: str, request: HttpRequest) -> str:
    """Per-user change-password rate (P145 settings knob; default
    5/minute — audit 1's M-03: the last credential-bearing view
    without a budget).

    The old-password verdict is a password-guessing surface for a
    holder of the (15-minute) access token; the P145 shared
    lockout-aware verifier now trips the P101 lockout on wrong
    guesses, and this knob is the view-level flood guard.
    """
    return settings.CHANGE_PASSWORD_RATELIMIT_USER


def webauthn_register_ip(group: str, request: HttpRequest) -> str:
    """Per-IP webauthn registration rate (P146's F-10 — the two
    registration surfaces join the budgeted set; default
    WEBAUTHN_REGISTER_RATELIMIT_IP)."""
    from django.conf import settings

    return settings.WEBAUTHN_REGISTER_RATELIMIT_IP


def webauthn_register_user(group: str, request: HttpRequest) -> str:
    """Per-user webauthn registration rate (P146's F-10; default
    WEBAUTHN_REGISTER_RATELIMIT_USER)."""
    from django.conf import settings

    return settings.WEBAUTHN_REGISTER_RATELIMIT_USER


def webauthn_remove_user(group: str, request: HttpRequest) -> str:
    """Per-user passkey-removal rate (P145 settings knob; default
    5/minute — the audit's unnamed gap: the remove verifies a
    password and, like the pre-P145 change-password, carried no
    budget of its own).

    Same posture as the deactivate knob: the shared lockout-aware
    verifier rides the re-auth; this is the surface's own flood
    guard.
    """
    return settings.WEBAUTHN_REMOVE_RATELIMIT_USER
