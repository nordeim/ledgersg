"""The organisation policy service — the FIRST consumer of
``core.organisation_setting`` (P157, audit 1's M-12 + the reg-34 rider).

The key-value table (schema §3j: UNIQUE(org_id, setting_key), JSONB
value, its own §11a DB audit trigger) had zero app consumers before
this sprint. The surface this service backs:

- **GET /api/v1/{org_id}/settings/policies/** — the stored rows,
  member-readable.
- **PUT /api/v1/{org_id}/settings/policies/{key}/** — the per-key
  validator registry: an unknown key is the typed ``unknown_policy_key``;
  each known key validates its own value shape (the MFA roles catalogue
  check, the classification vocabulary).

The two registered keys:

- ``require_mfa_for_roles`` — ``{"roles": [name, ...]}`` — audit 1's
  M-12: the org's own MFA policy. Enforced at login/refresh (the typed
  ``mfa_enrolment_required`` AFTER the password verdict — the P136
  no-oracle doctrine), at ``require_step_up``'s factor-less seam branch
  (the ``MfaEnrolmentRequired`` 403 family, after the P150 privileged
  gate), and at the role-grant seam (the P139 hard-gate mirror
  ``mfa_required_for_role``). The 14-day enrolment window is the P150
  grandfather shape (``app_user.mfa_enrolment_deadline``); the policy
  SAVE stamps it for every covered factor-less member whose deadline is
  NULL or past (the re-save rescue — an ACTIVE window is never moved:
  the never-weaken rule). The rescue runbook: the org manager re-saves
  the policy.
- ``gst_org_classification`` — ``{"classification": "standard" |
  "regulation_34_business"}`` — the P156 forward register's #2: the
  reg-34 org classification the apportionment disclosure consumes
  (DISCLOSURE-ONLY — the REVIEWED box-override path stays the remedy;
  the classification is an org-managed fact, never a compute input).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Any

from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from apps.core.models import Organisation, OrganisationSetting, Role, UserOrganisation
from common.exceptions import ValidationError

if TYPE_CHECKING:
    import uuid

MFA_POLICY_KEY = "require_mfa_for_roles"
CLASSIFICATION_KEY = "gst_org_classification"
# P208 (audit report 2's R9-M2): the four-eyes filing toggle — the
# org-level maker-checker knob (reviewer != filer made an enforceable
# org policy; the single-user fallback documented honestly).
FOUR_EYES_KEY = "require_four_eyes_filing"
# P243 (ADR-4, the 2026-12-18 audits' M06/M07 rows): the UEN
# statutory-use gate — VERIFIED and LEGACY orgs proceed; the knob IS
# the audits' own "time-bounded, reviewed exception" made explicit.
VERIFIED_UEN_KEY = "require_verified_uen_filing"
FORECAST_KEY = "gst_registration_forecast"
# P203 (the ADR-P202 execution contract) — the two regime-declaration
# keys: the RC prospective (the §10.1.1(b) imported-services
# expectation) and the OVR global figure (the §2.1 first condition's
# operator-declared number). Both ride the FORECAST_KEY's own dict
# shape (the amount + the REQUIRED evidence basis + the ordered
# ≤366-day window).
RC_FORECAST_KEY = "rc_imported_services_forecast"
OVR_GLOBAL_KEY = "ovr_global_turnover_declared"

ENROLMENT_WINDOW_DAYS = 14

# P179 (audit report 1's AUD-04): the enrolment remedy points at the
# LIVE route — POST /api/v1/auth/mfa/ (the URL table's own row; the
# pre-P179 constant named /api/v1/auth/mfa/enroll/, a 404 — the
# instructed action must exist, or the fail-closed gate's remedy is a
# dead end for exactly the population it targets).
ENROLMENT_ENDPOINT = "/api/v1/auth/mfa/"

CLASSIFICATION_VALUES = ("standard", "regulation_34_business")

_MAX_ROLES = 32
_MAX_ROLE_NAME = 50

_POLICY_DESCRIPTIONS: dict[str, str] = {
    MFA_POLICY_KEY: (
        "Per-org MFA policy — the roles whose members must carry a "
        "confirmed second factor (an authenticator app or a passkey). "
        "Audit 1's M-12."
    ),
    CLASSIFICATION_KEY: (
        "The GST org classification — whether the business is a "
        "regulation 34 business (IRAS 'GST: Partial Exemption and Input "
        "Tax Recovery', para 5.1: banks, insurers, pawnbrokers, debt "
        "factors and the like). Drives the apportionment disclosure only."
    ),
    VERIFIED_UEN_KEY: (
        "P243: the UEN statutory-use gate — when enabled, the filing "
        "seam and the Peppol pre-dispatch refuse an unverified "
        "(PENDING / effectively-EXPIRED) UEN claim with the typed "
        "uen_claim_unverified; VERIFIED and LEGACY orgs proceed. The "
        "filing receipt discloses the claim state either way."
    ),
    FOUR_EYES_KEY: (
        "P208 (audit 2's R9-M2): the four-eyes filing toggle — when "
        "enabled, the filing seam REFUSES reviewer==filer regardless of "
        "the member census (the strict maker-checker mode; the "
        "single-user org must bring a second filing-capable member, or "
        "the org manager turns the knob off — the documented "
        "single-user fallback)."
    ),
    FORECAST_KEY: (
        "The P182 GST-registration prospective declaration (ADR-P182, "
        "audit 2's H-02) — the operator's own evidenced next-12-month "
        "turnover expectation (the amount + the REQUIRED evidence basis "
        "+ the effective window). Drives the turnover monitor's WARNING "
        "band: IRAS requires registration within 30 days of the "
        "expectation when the forecast exceeds S$1M."
    ),
    RC_FORECAST_KEY: (
        "The P203 RC prospective declaration (ADR-P202's execution "
        "contract) — the operator's own evidenced next-12-month "
        "expectation of the imported-services + LVG value within the "
        "reverse-charge scope (IRAS e-Tax Guide *GST: Reverse Charge* "
        "10th ed. §10.1.1(b)). Drives the RC monitor's WARNING band "
        "when the declared value exceeds S$1M."
    ),
    OVR_GLOBAL_KEY: (
        "The P203 OVR global-turnover declaration (ADR-P202's execution "
        "contract) — the operator's own evidenced statement of the "
        "annual GLOBAL turnover figure (the OVR remote-services guide "
        "§2.1's first condition; the number the platform can never "
        "see — the refusal-to-invent doctrine). Completes the OVR "
        "monitor's conjunctive test alongside the computed S$100K B2C "
        "slice."
    ),
}


# ---------------------------------------------------------------------------
# the factor consult (the P150 query shape, shared by the gates)
# ---------------------------------------------------------------------------


def _has_confirmed_factor(user_id: uuid.UUID) -> bool:
    """A confirmed TOTP device or a live WebAuthn credential — the P150
    factor detection (organisation_service's bootstrap + mfa_service's
    require_step_up share the same pair)."""
    from apps.core.models import TotpDevice, WebauthnCredential

    return (
        TotpDevice.objects.filter(
            user_id=user_id, revoked_at=None, confirmed_at__isnull=False
        ).exists()
        or WebauthnCredential.objects.filter(user_id=user_id, revoked_at=None).exists()
    )


# ---------------------------------------------------------------------------
# the readers
# ---------------------------------------------------------------------------


def require_verified_uen_enabled(org_id: Any) -> bool:
    """P243 (ADR-4): the four-eyes-style consult — the knob's enabled
    flag (absent key = OFF, the default demo/sandbox posture)."""
    try:
        org = Organisation.objects.get(id=org_id)
    except Organisation.DoesNotExist:
        return False
    policy = get_policy(org, VERIFIED_UEN_KEY)
    if not policy:
        return False
    return bool(policy.get("enabled", False))


def get_policy(org: Organisation, key: str) -> dict[str, Any] | None:
    """The stored value for one key (None when the org never saved it)."""
    row = (
        OrganisationSetting.objects.filter(org=org, setting_key=key)
        .values_list("setting_value", flat=True)
        .first()
    )
    return row if row is not None else None


def four_eyes_filing_enabled(org_id: uuid.UUID) -> bool:
    """P208 (R9-M2): the four-eyes filing knob — True only when the
    org saved ``require_four_eyes_filing`` with ``enabled: true`` (a
    corrupt or absent row reads OFF — the fail-safe default; the
    P154 count-based gate keeps its own doctrine when the knob is
    off). Called from the filing seam's own org-scoped path (the org
    GUC is set there — the plain ORM read is RLS-visible by
    construction, the P207 resolver doctrine's own distinction)."""
    from apps.core.models import OrganisationSetting

    row = (
        OrganisationSetting.objects.filter(
            org_id=org_id, setting_key=FOUR_EYES_KEY
        )
        .values_list("setting_value", flat=True)
        .first()
    )
    return bool(row and row.get("enabled") is True)


def get_classification(org: Organisation) -> str:
    """The reg-34 classification (the standard default when unset)."""
    value = get_policy(org, CLASSIFICATION_KEY)
    if value and value.get("classification") in CLASSIFICATION_VALUES:
        return str(value["classification"])
    return "standard"


def list_policies(org: Organisation) -> list[dict[str, Any]]:
    """The org's stored policy rows (the GET envelope's rows)."""
    rows = OrganisationSetting.objects.filter(org=org).order_by("setting_key")
    return [
        {
            "setting_key": row.setting_key,
            "setting_value": row.setting_value,
            "updated_at": row.updated_at,
        }
        for row in rows
    ]


# ---------------------------------------------------------------------------
# the enforcement consult
# ---------------------------------------------------------------------------


def enforced_mfa_bindings(user_id: uuid.UUID) -> list[dict[str, Any]]:
    """Every knob-on org + the knob-listed role the actor holds there
    (accepted memberships only). Empty list = no bindings. The refusal
    IS the disclosure: the bindings name each enforcing org + role.

    P207 (R8-H3): the consult goes through the SECURITY DEFINER
    resolver ``core.resolve_enforced_mfa_bindings`` (schema v1.2.62) —
    the pre-P207 ORM knob read (``core.organisation_setting`` under the
    generic SELECT policy ``org_id = core.current_org_id()``) was
    RLS-INVISIBLE under the ``ledgersg_app`` role on the auth routes
    (the middleware sets only ``app.current_user_id`` there — the org
    GUC is NULL), so the consult returned NO bindings and the
    login/refresh gates passed a past-window listed factor-less actor
    (the 2026-12-13 audit's fail-open). The resolver returns ONLY the
    caller's own binding rows — the exact triple this function's own
    disclosure always carried (no new tenant data surfaces; a foreign
    user's consult returns nothing)."""
    from django.db import connection

    if user_id is None:
        # the None-tolerant contract the ORM consult always had (the
        # pre-P157 first query carried no user predicate; the membership
        # query with user_id=None answered empty) — the seam's own
        # factor-less branches call the consult before the actor is
        # guaranteed (the P149 pay path's None actor, the p193 ghost
        # rows) and the honest answer is NO bindings, never a DataError
        return []
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT org_id, org_name, role_name "
            "FROM core.resolve_enforced_mfa_bindings(%s)",
            [str(user_id)],
        )
        rows = cursor.fetchall()
    return [
        {"org_id": row[0], "org_name": row[1], "role": row[2]}
        for row in rows
    ]


def _window_active(deadline: Any) -> bool:
    return deadline is not None and deadline > timezone.now()


# ---------------------------------------------------------------------------
# the gates (login/refresh + the seam)
# ---------------------------------------------------------------------------


def gate_login_enrolment(user: Any) -> None:
    """The login/refresh gate (audit 1's M-12 "enforced at login/refresh"):
    a factor-less actor holding a knob-listed role in ANY knob-on org is
    refused with the typed ``mfa_enrolment_required`` — AFTER the password
    verdict at the login seam (the P136 no-oracle doctrine: the caller
    renders 401 through the existing ValidationError envelope) — unless
    the 14-day enrolment window is ACTIVE (the P150 grandfather shape).
    Returns None on pass (an enrolled actor or no bindings at all)."""
    if _has_confirmed_factor(user.id):
        return
    bindings = enforced_mfa_bindings(user.id)
    if not bindings:
        return
    if _window_active(getattr(user, "mfa_enrolment_deadline", None)):
        # the countdown continues — the login passes, the seams carry
        # the window in their own refusals
        return
    named = ", ".join(f"{b['role']} at {b['org_name']}" for b in bindings)
    raise ValidationError(
        "Your organisation requires two-factor authentication for your "
        f"role ({named}). Enable it via POST "
        f"{ENROLMENT_ENDPOINT} within your enrolment window; past it, ask "
        "your organisation manager to re-save the MFA policy to re-issue "
        "the window.",
        code="mfa_enrolment_required",
    )


def gate_seam_enrolment(user_id: uuid.UUID, scope: str) -> None:
    """The seam gate (``require_step_up``'s factor-less branch, after the
    P150 privileged gate): a past-window listed actor is refused with the
    ``MfaEnrolmentRequired`` 403 whose ``details`` name the enforcing
    orgs + roles + the enrolment remedy. Within-window the seam passes
    silently (the P150 countdown semantics exactly)."""
    from apps.core.models import AppUser
    from common.exceptions import MfaEnrolmentRequired

    bindings = enforced_mfa_bindings(user_id)
    if not bindings:
        return
    deadline = (
        AppUser.objects.filter(pk=user_id)
        .values_list("mfa_enrolment_deadline", flat=True)
        .first()
    )
    if _window_active(deadline):
        return
    details: dict[str, Any] = {
        "scope": scope,
        "orgs": [
            {"name": b["org_name"], "role": b["role"]} for b in bindings
        ],
        "enrolment": ENROLMENT_ENDPOINT,
    }
    if deadline is not None:
        details["deadline"] = deadline.isoformat()
    raise MfaEnrolmentRequired(details=details)


# ---------------------------------------------------------------------------
# the grant-seam consult (the P139 hard-gate mirror)
# ---------------------------------------------------------------------------


def grant_refusal_if_listed_and_factorless(
    org: Organisation, role: Role, target_user_id: uuid.UUID
) -> None:
    """The role-grant seam (``change_member_role``): granting a
    knob-listed role in a knob-on org to a factor-less member refuses
    with the P139 ``privileged_mfa_required`` copy class — the member
    enrolls FIRST (they can still log in: they hold no listed role
    yet), THEN receives the grant. No deadlock."""
    knob = get_policy(org, MFA_POLICY_KEY)
    listed = (knob or {}).get("roles") or []
    if role.name not in listed:
        return
    if _has_confirmed_factor(target_user_id):
        return
    raise ValidationError(
        "The member must enable two-factor authentication (an authenticator "
        "app or a passkey) before being granted the "
        f"'{role.name}' role — this organisation's MFA policy requires "
        "it for the role.",
        code="mfa_required_for_role",
    )


# ---------------------------------------------------------------------------
# the save-time grandfather (the stamping)
# ---------------------------------------------------------------------------


def stamp_enrolment_windows(org: Organisation, role_names: list[str]) -> int:
    """The save-time grandfather: every accepted member holding one of the
    listed roles who lacks a confirmed factor gets a FRESH 14-day window
    when their deadline is NULL or past (the re-save rescue — the locked-
    out member's remedy is the manager re-saving the policy). An ACTIVE
    future window is NEVER moved (the never-weaken rule: an earlier
    deadline keeps its earlier date). Returns the stamped count."""
    if not role_names:
        return 0
    from apps.core.models import AppUser, TotpDevice, WebauthnCredential

    totp = TotpDevice.objects.filter(
        user_id=OuterRef("user_id"), revoked_at=None, confirmed_at__isnull=False
    )
    passkey = WebauthnCredential.objects.filter(
        user_id=OuterRef("user_id"), revoked_at=None
    )
    covered_factorless = UserOrganisation.objects.filter(
        org=org,
        accepted_at__isnull=False,
        role__name__in=role_names,
    ).exclude(Exists(totp)).exclude(Exists(passkey)).values_list(
        "user_id", flat=True
    )
    now = timezone.now()
    from datetime import timedelta

    stamped = AppUser.objects.filter(
        Q(pk__in=covered_factorless)
        & (
            Q(mfa_enrolment_deadline__isnull=True)
            | Q(mfa_enrolment_deadline__lte=now)
        )
    ).update(
        mfa_enrolment_deadline=now + timedelta(days=ENROLMENT_WINDOW_DAYS),
        updated_at=now,
    )
    return int(stamped)


# ---------------------------------------------------------------------------
# the validators + the write seam
# ---------------------------------------------------------------------------


def _validate_mfa_roles(org: Organisation, value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or not isinstance(value.get("roles"), list):
        raise ValidationError(
            "The policy value must be an object like {\"roles\": [\"Owner\", ...]}.",
            code="invalid_policy_value",
        )
    roles = value["roles"]
    if len(roles) > _MAX_ROLES:
        raise ValidationError(
            f"The roles list may name at most {_MAX_ROLES} roles.",
            code="invalid_policy_value",
        )
    seen: set[str] = set()
    for name in roles:
        if not isinstance(name, str) or not name or len(name) > _MAX_ROLE_NAME:
            raise ValidationError(
                "Each role name must be a non-empty string of at most "
                f"{_MAX_ROLE_NAME} characters.",
                code="invalid_policy_value",
            )
        if name in seen:
            raise ValidationError(
                f"The roles list names '{name}' more than once.",
                code="duplicate_role",
            )
        seen.add(name)
        catalogue = Role.objects.filter(
            Q(org_id__isnull=True) | Q(org_id=org.id), name=name
        ).exists()
        if not catalogue:
            raise ValidationError(
                f"'{name}' is not a role of this organisation (the catalogue "
                "check mirrors GET /roles/).",
                code="unknown_role",
            )
    return {"roles": list(roles)}


def _validate_classification(org: Organisation, value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("classification") not in (
        CLASSIFICATION_VALUES
    ):
        raise ValidationError(
            "The classification must be one of: "
            + ", ".join(CLASSIFICATION_VALUES)
            + ' — e.g. {"classification": "regulation_34_business"}.',
            code="invalid_classification",
        )
    return {"classification": str(value["classification"])}


def _validate_bool_flag(org: Organisation, value: Any) -> dict[str, Any]:
    """P243: the boolean-toggle knob's validator — the body IS
    ``{"enabled": true|false}`` (the four-eyes dict shape, reused by
    the UEN statutory gate). A non-dict payload or a non-bool
    ``enabled`` is the registry's own typed ``invalid_policy_value``."""
    if not isinstance(value, dict) or not isinstance(
        value.get("enabled"), bool
    ):
        raise ValidationError(
            "The policy must be the dict "
            '{"enabled": true} or {"enabled": false} — the boolean '
            "toggle shape (P243).",
            code="invalid_policy_value",
        )
    return {"enabled": bool(value["enabled"])}


def _validate_four_eyes(org: Organisation, value: Any) -> dict[str, Any]:
    """P208 (R9-M2): the four-eyes filing knob's validator — the
    body IS ``{"enabled": true|false}`` (the registry's dict shape;
    the explicit OFF is the documented single-user fallback). A
    non-dict payload or a non-bool ``enabled`` is the registry's
    own typed ``invalid_policy_value``."""
    if not isinstance(value, dict) or not isinstance(
        value.get("enabled"), bool
    ):
        raise ValidationError(
            "The four-eyes filing policy must be the dict "
            '{"enabled": true} or {"enabled": false} — the boolean '
            "toggle for the strict reviewer!=filer segregation on the "
            "filing seam (audit 2's R9-M2).",
            code="invalid_policy_value",
        )
    return {"enabled": bool(value["enabled"])}


# P182 / audit 2's H-02 (ADR-P182): the prospective registration test
# is the operator's own EVIDENCED expectation — a 12-month forecast
# amount + a REQUIRED evidence basis + an effective window. The
# declaration is never invented by the platform (the refusal-to-invent
# doctrine); the WARNING band's driver is this declared value only.
# (FORECAST_KEY itself is declared once, with the module's registry
# constants above — P339/C3 removed a verbatim second definition here.)

_BASIS_MIN_CHARS = 8
_BASIS_MAX_CHARS = 200
_FORECAST_MAX = Decimal("999999999999")  # NUMERIC(12,4) capacity headroom
_FORECAST_WINDOW_MAX_DAYS = 366  # a 12-month expectation window


def _validate_forecast(org: Organisation, value: Any) -> dict[str, Any]:
    """The P182 forecast declaration's own gate: the amount is money,
    the evidence basis is REQUIRED (the refusal-to-invent gate), the
    window is ordered and at most a 12-month expectation."""
    from datetime import date as _date
    from decimal import InvalidOperation as _InvalidOperation

    if not isinstance(value, dict):
        raise ValidationError(
            'The forecast must be an object like {"forecast_12m_amount": '
            '"1500000.00", "basis": "signed contracts dated ...", '
            '"effective_from": "2026-01-01", "effective_to": "2026-12-31"}.',
            code="invalid_forecast_value",
        )
    amount_raw = value.get("forecast_12m_amount")
    if isinstance(amount_raw, (int, float)):
        amount_raw = str(amount_raw)
    try:
        amount = Decimal(str(amount_raw))
    except (_InvalidOperation, TypeError, ValueError):
        amount = None
    if amount is None or not amount.is_finite() or amount <= 0 or amount > _FORECAST_MAX:
        raise ValidationError(
            "forecast_12m_amount must be a positive money value (a string "
            'like "1500000.00"), at most 999,999,999,999.',
            code="invalid_forecast_amount",
        )
    basis = value.get("basis")
    if (
        not isinstance(basis, str)
        or not (_BASIS_MIN_CHARS <= len(basis.strip()) <= _BASIS_MAX_CHARS)
    ):
        raise ValidationError(
            "basis is the REQUIRED evidence description (the signed-contracts "
            f"class — a non-empty string of {_BASIS_MIN_CHARS}-{_BASIS_MAX_CHARS} "
            "characters); the platform never invents the expectation.",
            code="invalid_forecast_basis",
        )
    try:
        eff_from = _date.fromisoformat(str(value.get("effective_from")))
        eff_to = _date.fromisoformat(str(value.get("effective_to")))
    except (TypeError, ValueError) as _exc:
        raise ValidationError(
            "effective_from/effective_to must be ISO dates (YYYY-MM-DD).",
            code="invalid_forecast_window",
        ) from _exc
    if eff_to <= eff_from:
        raise ValidationError(
            "The effective window must be ordered: effective_to after "
            "effective_from (a next-12-month expectation).",
            code="invalid_forecast_window",
        )
    if (eff_to - eff_from).days > _FORECAST_WINDOW_MAX_DAYS:
        raise ValidationError(
            "The effective window may span at most a 12-month "
            "expectation (366 days).",
            code="invalid_forecast_window",
        )
    declared_at = timezone.now().isoformat()
    return {
        "forecast_12m_amount": str(amount),
        "basis": basis.strip(),
        "effective_from": eff_from.isoformat(),
        "effective_to": eff_to.isoformat(),
        "declared_at": declared_at,
    }


def _make_regime_forecast_validator(amount_field: str) -> Any:
    """P203 (the ADR-P202 execution contract): the two regime
    declarations (the RC prospective §10.1.1(b) + the OVR global
    figure §2.1) ride the SAME evidenced-forecast contract as the
    P182 key — a fresh closure per key with the class's own amount
    field name, so the cleaned dict preserves the caller's field
    (``forecast_12m_amount`` / ``global_turnover_12m``) verbatim."""

    def _validate_regime_declaration(
        org: Organisation, value: Any
    ) -> dict[str, Any]:
        # the class's own amount word (``global_turnover_12m`` for the
        # OVR key) rebinds to the P182 contract's field before the
        # shared validation — the caller's dict keeps its own word in
        # the CLEANED output below
        if isinstance(value, dict) and amount_field in value:
            value = {**value, "forecast_12m_amount": value[amount_field]}
        cleaned = _validate_forecast(org, value)
        # ... and back out to the class's own word, preserving every
        # other member (the basis, the window, the declared_at stamp)
        # verbatim
        return {
            amount_field: cleaned["forecast_12m_amount"],
            "basis": cleaned["basis"],
            "effective_from": cleaned["effective_from"],
            "effective_to": cleaned["effective_to"],
            "declared_at": cleaned["declared_at"],
        }

    return _validate_regime_declaration


POLICY_VALIDATORS: dict[str, Any] = {
    VERIFIED_UEN_KEY: _validate_bool_flag,

    MFA_POLICY_KEY: _validate_mfa_roles,
    CLASSIFICATION_KEY: _validate_classification,
    # P208 (R9-M2): the four-eyes filing toggle rides the same
    # registry (the P157 upsert surface — no stamping rider).
    FOUR_EYES_KEY: _validate_four_eyes,
    FORECAST_KEY: _validate_forecast,
    # P203 (the ADR-P202 execution contract): the two regime
    # declarations ride the SAME evidenced-forecast contract — a
    # fresh validator bound per key (the shared shape, the class's
    # own amount field name)
    RC_FORECAST_KEY: _make_regime_forecast_validator("forecast_12m_amount"),
    OVR_GLOBAL_KEY: _make_regime_forecast_validator("global_turnover_12m"),
}


def set_policy(org: Organisation, key: str, value: Any) -> tuple[OrganisationSetting, int]:
    """The write seam: the per-key validation, then the upsert on the
    UNIQUE(org_id, setting_key). The mfa key carries the stamping rider
    (the save-time grandfather); every other key stamps nothing. The
    §11a DB trigger lands the audit row on the INSERT/UPDATE."""
    if key not in POLICY_VALIDATORS:
        raise ValidationError(
            f"'{key}' is not a known organisation policy. Known keys: "
            + ", ".join(sorted(POLICY_VALIDATORS))
            + ".",
            code="unknown_policy_key",
        )
    cleaned = POLICY_VALIDATORS[key](org, value)
    OrganisationSetting.objects.update_or_create(
        org=org,
        setting_key=key,
        defaults={
            "setting_value": cleaned,
            "description": _POLICY_DESCRIPTIONS.get(key, ""),
        },
    )
    stamped = 0
    if key == MFA_POLICY_KEY:
        stamped = stamp_enrolment_windows(org, cleaned.get("roles") or [])
    row = OrganisationSetting.objects.get(org=org, setting_key=key)
    return row, stamped
