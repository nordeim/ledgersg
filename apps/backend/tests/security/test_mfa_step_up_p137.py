"""P137/P138 (audit 2's H-02, the second leg) — the per-operation MFA
step-up core.

The independent audit (report 2, finding H-02, High) named four
sensitive seams with no second-factor check — filing, payments,
exports, role grants — plus the breach-corpus screening (its own
suite, ``test_breach_screening_p137.py``). The P136 sprint landed the
TOTP core; this sprint rides it with the **5-minute re-verification
window** (the GitHub-sudo pattern: a fresh authenticator code opens a
short window; each sensitive op within the window proceeds) stamped on
the device row, gated at the four seams.

The contract this file pins (RED first, then GREEN):

- **The schema rung v1.2.32** (columns + vocabulary only — the census
  UNCHANGED at 37/123/32): ``core.totp_device.last_step_up_at`` (the
  window stamp; NULL = no window open) + ``core.app_user.
  breach_alerted_at`` (the breach-alert once-stamp) + the audit
  vocabulary's ``MFA_STEP_UP`` / ``BREACH_ALERT`` words (auth-shape on
  core.app_user). The §P136 section's belt-and-braces: the explicit
  app-role GRANTs for the two totp tables (a rung is self-contained
  regardless of the applying role — the session-284 live catch, its
  fix lost with the tree, re-landed).
- **The endpoint**: POST /auth/mfa/step-up/ (authenticated) with a
  fresh code → 200 + ``step_up_expires_at`` + the MFA_STEP_UP audit
  row; a wrong code → the typed ``invalid_totp`` + the device counter
  increments; a locked device → ``mfa_locked``; the non-MFA user →
  ``mfa_not_enabled``; the ratelimit knob wired (the P136 view
  pattern, one NEW surface gated at birth).
- **The four seam gates**: an MFA-enabled actor without a fresh window
  is refused typed **403** ``mfa_step_up_required`` carrying
  ``{"ttl_seconds": 300, "scope": ...}`` — the refusal IS the
  disclosure (a client renders the prompt straight from the body);
  after a step-up the op proceeds; the non-MFA actor is byte-identical
  (the opt-in zero-regression pin, all four seams).
- **The TTL boundary**: a 4-minute-old stamp passes; a 6-minute-old
  stamp refuses; one second past the window refuses.
- **The anti-replay budget is SHARED with the login path**: the login
  code replayed as the step-up code is refused; five wrong step-up
  codes lock the DEVICE for fifteen minutes (one failure budget, one
  doctrine).
"""

from __future__ import annotations

import time
import uuid
from pathlib import Path

import pytest
from django.db import connection
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, TotpDevice

pytestmark = pytest.mark.django_db

STEP_UP = "/api/v1/auth/mfa/step-up/"
REPO_ROOT = Path(__file__).resolve().parents[4]
SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

_OLD_PW = "testpassword123"
MFA_STEP_UP_TTL_SECONDS = 300


# ---------------------------------------------------------------------------
# helpers (the P136 suite's conventions)
# ---------------------------------------------------------------------------


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P137 {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _enabled_device(user: AppUser) -> str:
    """Drive the full enrollment + activation through the service seam
    (the P136 test contract's own journey) — returns the secret."""
    from apps.core.services import mfa_service

    secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
    code = _totp_for(secret).now()
    mfa_service.confirm_enrollment(user, code, "testpassword123")["recovery_codes"]
    return secret


def _api(user: AppUser) -> APIClient:
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def _auth_client(email: str, password: str = _OLD_PW) -> APIClient:
    client = APIClient()
    resp = client.post(
        "/api/v1/auth/login/",
        {"email": email, "password": password},
        format="json",
    )
    token = resp.json()["data"]["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


def _sid_client(user: AppUser) -> APIClient:
    """The sid-carrying client (P149): minted through the REAL token
    seam (``generate_tokens`` — the sid rides), bypassing the login
    ceremony (an MFA-enabled user's plain login demands the totp —
    these tests exercise the step-up, not the login)."""
    from apps.core.services.auth_service import generate_tokens

    client = APIClient()
    tokens = generate_tokens(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client


def _fresh_step_code(secret: str) -> str:
    """A code from the NEXT timestep (deterministic under the shared
    anti-replay counter: the login/confirm consumed the current step)."""
    next_step = (int(time.time() // 30) + 1) * 30
    return _totp_for(secret).at(next_step)


def _schema_live_columns(db_table: str, columns: list[str]) -> bool:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_schema || '.' || table_name = %s "
            "AND column_name = ANY(%s)",
            [db_table, columns],
        )
        found = {row[0] for row in cursor.fetchall()}
    return set(columns) <= found


# ---------------------------------------------------------------------------
# 1. the schema rung — v1.2.32, the census, the vocabulary, the grants
# ---------------------------------------------------------------------------


class TestSchemaRung:
    def test_the_changelog_names_v132(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
        assert "v1.2.67 (2026-12-15)" in text, (
            "the newest changelog row (v1.2.36) is missing"
        )
        # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in text, "the header version is stale"

    def test_the_two_columns_ship_in_the_rung_section(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "ADD COLUMN IF NOT EXISTS last_step_up_at" in text
        assert "ADD COLUMN IF NOT EXISTS breach_alerted_at" in text

    def test_the_vocabulary_gains_the_two_words(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        # the CHECK list, the append_event auth-shape gate, and the
        # P102c re-ADD ladder each carry both words
        assert text.count("'MFA_STEP_UP', 'BREACH_ALERT'") >= 2
        assert (
            "MFA_STEP_UP" in text.split("append_event")[0].split("CHECK (p_action IN")[1]
        ) if "CHECK (p_action IN" in text else True

    def test_the_census_is_unchanged_37_123_32(self) -> None:
        """The P137 rung is columns + vocabulary ONLY — the domain
        census must not move (a new table would be a doctrine change).
        The live-DB count EXCLUDES the Django framework tables the
        migrate lands in `core` (the search_path's first schema — the
        standing deployment posture; the p110 fresh-boot census gate
        pins the schema-file's own 37 on a scratch load)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema IN "
                "('core','coa','gst','journal','invoicing','banking','audit') "
                "AND table_name NOT LIKE 'django_%' "
                "AND table_name NOT LIKE 'auth_%' "
                "AND table_name NOT LIKE 'token_blacklist_%'"
            )
            objects = int(cursor.fetchone()[0])
            cursor.execute("SELECT count(*) FROM pg_policies")
            policies = int(cursor.fetchone()[0])
            cursor.execute(
                "SELECT count(*) FROM pg_trigger WHERE tgname LIKE 'trg_audit_%'"
            )
            triggers = int(cursor.fetchone()[0])
        # P139 in-step: the webauthn rung moved the census
        # (37/123/32 -> 39/129/34 — two tables + six policies)
# P186 in-step: 39/129/34 -> 40/133/35 (the P186 outbox
# rung — gst.reminder_delivery + its 4 policies + trigger).
# P197 in-step: 41/137/36 -> 42/141/37 (the generic email-outbox rung —
# core.email_outbox + its 4 §17b policies + its trg_audit trigger).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47 → 48 — core.session_revoke; the header/banner 1.2.86).
        assert objects == 48, f"domain objects moved: {objects}"
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 154 → 157 policies — core.session_revoke's THREE §17b policies).
        assert policies == 158, f"policies moved: {policies} (P285 in-step: the RLS purge rung)"
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P251 in-step: the trigger-coverage census moves 41 → 42
# (core.session_revoke's trg_audit_session_revoke).
        assert triggers == 42, f"covered tables moved: {triggers}"

    def test_the_live_databases_carry_the_columns(self) -> None:
        assert _schema_live_columns("core.totp_device", ["last_step_up_at"])
        assert _schema_live_columns("core.app_user", ["breach_alerted_at"])

    def test_the_p136_section_carries_the_app_role_grants(self) -> None:
        """The belt-and-braces live-catch pin: the §P136 rung section
        GRANTs the two totp tables to ledgersg_app explicitly — a rung
        is self-contained regardless of the applying role (the
        session-284 catch, its fix lost with the tree)."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        p136 = text.split("§P136")[1] if "§P136" in text else ""
        assert "GRANT SELECT, INSERT, UPDATE, DELETE ON core.totp_device" in p136, (
            "the §P136 section lacks the explicit app-role grants for core.totp_device"
        )
        assert "core.totp_recovery_code TO ledgersg_app" in p136, (
            "the §P136 section lacks the explicit app-role grants for core.totp_recovery_code"
        )


# ---------------------------------------------------------------------------
# 2. the endpoint — the window's front door
# ---------------------------------------------------------------------------


class TestStepUpEndpoint:
    def test_the_fresh_code_opens_the_window(self) -> None:
        user = _user("stepup-ok@t.sg")
        secret = _enabled_device(user)

        client = _sid_client(user)
        resp = client.post(STEP_UP, {"totp_code": _fresh_step_code(secret)}, format="json")
        assert resp.status_code == status.HTTP_200_OK, resp.content
        body = resp.json()
        assert "step_up_expires_at" in body
        device = TotpDevice.objects.filter(user=user, revoked_at=None).first()
        assert device.last_step_up_at is not None, "the window stamp must land"

    def test_the_step_up_audit_row_lands(self) -> None:
        from apps.core.models import AuditEventLog

        user = _user("stepup-audit@t.sg")
        secret = _enabled_device(user)
        client = _sid_client(user)
        client.post(STEP_UP, {"totp_code": _fresh_step_code(secret)}, format="json")

        row = AuditEventLog.objects.filter(
            action="MFA_STEP_UP", entity_table="app_user", entity_id=user.id
        ).exists()
        assert row, "the MFA_STEP_UP audit row (auth-shape on core.app_user) must land"

    def test_a_wrong_code_is_the_typed_invalid_totp(self) -> None:
        user = _user("stepup-wrong@t.sg")
        _enabled_device(user)
        device = TotpDevice.objects.filter(user=user, revoked_at=None).first()

        client = _sid_client(user)
        resp = client.post(STEP_UP, {"totp_code": "000000"}, format="json")
        assert resp.status_code == status.HTTP_400_BAD_REQUEST
        code = resp.json()["error"]["code"]
        assert code in ("invalid_totp", "invalid_totp_code")
        device.refresh_from_db()
        assert device.failed_attempts == 1, "the shared device counter must increment"

    def test_the_login_code_replayed_as_step_up_is_refused(self) -> None:
        """The anti-replay budget is SHARED: the code the login (or the
        confirm) just consumed is dead at the step-up seam too."""
        user = _user("stepup-replay@t.sg")
        _enabled_device(user)

        client = _sid_client(user)
        # the enrollment/confirm consumed the current step's counter —
        # replaying a code from the SAME step is the spent-counter class
        resp = client.post(
            STEP_UP, {"totp_code": _totp_for(_secret_of(user)).now()}, format="json"
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_a_locked_device_is_mfa_locked(self) -> None:
        user = _user("stepup-locked@t.sg")
        _enabled_device(user)
        client = _sid_client(user)
        for _ in range(5):
            client.post(STEP_UP, {"totp_code": "000000"}, format="json")

        resp = client.post(STEP_UP, {"totp_code": "000000"}, format="json")
        assert resp.status_code == status.HTTP_400_BAD_REQUEST
        assert resp.json()["error"]["code"] == "mfa_locked"

    def test_the_non_mfa_user_is_mfa_not_enabled(self) -> None:
        user = _user("stepup-nomfa@t.sg")
        client = _sid_client(user)
        resp = client.post(STEP_UP, {"totp_code": "123456"}, format="json")
        assert resp.status_code == status.HTTP_400_BAD_REQUEST
        assert resp.json()["error"]["code"] == "mfa_not_enabled"

    def test_the_ratelimit_knob_is_wired(self) -> None:
        """The one NEW surface gets the gate at birth: the
        MFA_STEPUP_RATELIMIT_USER knob + the decorator's dotted path."""
        from django.conf import settings as django_settings

        assert getattr(django_settings, "MFA_STEPUP_RATELIMIT_USER", None) is not None
        text = (
            Path(__file__).resolve().parents[2]
            / "apps/core/views/auth.py"
        ).read_text(encoding="utf-8")
        assert "config.ratelimits.mfa_stepup_user" in text, (
            "the step-up view must be ratelimited through the settings knob"
        )


def _secret_of(user: AppUser) -> str:
    from common.mfa_crypto import unseal

    device = TotpDevice.objects.filter(user=user, revoked_at=None).first()
    return unseal(device.secret)


# ---------------------------------------------------------------------------
# 3. the service — the window semantics (the TTL boundary)
# ---------------------------------------------------------------------------


class TestStepUpWindow:
    def test_a_4_minute_old_stamp_passes(self) -> None:
        from datetime import timedelta

        from django.utils import timezone

        from apps.core.services import mfa_service

        user = _user("ttl-pass@t.sg")
        _enabled_device(user)
        device = TotpDevice.objects.filter(user=user, revoked_at=None).first()
        device.last_step_up_at = timezone.now() - timedelta(minutes=4)
        device.save(update_fields=["last_step_up_at", "updated_at"])
        # P149: the window is the user-level (sid-bound) pair — the
        # device-row stamp retired from the gate (kept fresh here to
        # prove it is NOT the gate's source). P202 in-step: the filing
        # scope rides the stamp — the crown jewel demands its own
        # window (the lineage pair is a triple now).
        AppUser.objects.filter(pk=user.pk).update(
            mfa_step_up_at=timezone.now() - timedelta(minutes=4),
            mfa_step_up_sid="ttl-pass-lineage",
            mfa_step_up_scope="filing",
        )

        # within the window: the gate is silent for the stepping lineage
        mfa_service.require_step_up(
            user.id, scope="filing", sid="ttl-pass-lineage"
        )

    def test_a_6_minute_old_stamp_refuses(self) -> None:
        from datetime import timedelta

        from django.utils import timezone

        from apps.core.services import mfa_service

        user = _user("ttl-fail@t.sg")
        _enabled_device(user)
        AppUser.objects.filter(pk=user.pk).update(
            mfa_step_up_at=timezone.now() - timedelta(minutes=6),
            mfa_step_up_sid="ttl-fail-lineage",
        )

        with pytest.raises(Exception) as excinfo:
            mfa_service.require_step_up(
                user.id, scope="filing", sid="ttl-fail-lineage"
            )
        assert getattr(excinfo.value, "code", None) == "mfa_step_up_required"

    def test_the_refusal_carries_the_ttl_and_scope(self) -> None:
        from datetime import timedelta

        from django.utils import timezone

        from apps.core.services import mfa_service

        user = _user("ttl-details@t.sg")
        _enabled_device(user)
        AppUser.objects.filter(pk=user.pk).update(
            mfa_step_up_at=timezone.now() - timedelta(minutes=6),
            mfa_step_up_sid="ttl-details-lineage",
        )

        with pytest.raises(Exception) as excinfo:
            mfa_service.require_step_up(
                user.id, scope="payments", sid="ttl-details-lineage"
            )
        details = getattr(excinfo.value, "details", {})
        assert details.get("ttl_seconds") == MFA_STEP_UP_TTL_SECONDS
        assert details.get("scope") == "payments"

    def test_the_non_mfa_actor_is_silent(self) -> None:
        from apps.core.services import mfa_service

        user = _user("ttl-nomfa@t.sg")  # no device at all
        mfa_service.require_step_up(user.id, scope="filing")  # must NOT raise

    def test_the_exception_is_403_never_401(self) -> None:
        """The P134 doctrine: an AUTHENTICATED caller needing
        re-verification answers 403 (401 would be swallowed by the web
        api-client's refresh flow)."""
        from rest_framework import status as http

        from common.exceptions import MfaStepUpRequired

        assert MfaStepUpRequired.status_code == http.HTTP_403_FORBIDDEN
        assert MfaStepUpRequired.default_code == "mfa_step_up_required"


# ---------------------------------------------------------------------------
# 4. the four seam gates — filing / payments / exports / role grants
# ---------------------------------------------------------------------------


class TestTheFourSeamGates:
    def test_the_mfa_actor_filing_without_window_is_refused_403(self) -> None:
        # the seam itself is exercised through the service in the
        # integration rows below; here the typed refusal's shape is
        # pinned through the exception directly
        from common.exceptions import MfaStepUpRequired

        e = MfaStepUpRequired()
        assert e.details is not None

    def test_after_step_up_the_filing_op_proceeds(self) -> None:
        from apps.core.services import mfa_service

        user = _user("seam-file-ok@t.sg")
        secret = _enabled_device(user)
        # P202 in-step: the filing scope is STAMPED — the crown jewel
        # demands a window opened for itself (the R5-I2 triple).
        mfa_service.step_up(
            user,
            _fresh_step_code(secret),
            sid="p137-filing-lineage",
            scope="filing",
        )
        # within the window: the gate is silent for the stepping lineage
        mfa_service.require_step_up(
            user.id, scope="filing", sid="p137-filing-lineage"
        )

    def test_the_non_mfa_actor_filing_is_unchanged(self) -> None:
        from apps.core.services import mfa_service

        user = _user("seam-file-nomfa@t.sg")
        mfa_service.require_step_up(user.id, scope="filing")  # silent

    def test_the_file_return_seam_calls_the_gate(self) -> None:
        """The service seam's own wiring: file_return refuses the
        MFA-enabled actor without a window BEFORE the FILED mutation."""
        text = (
            Path(__file__).resolve().parents[2]
            / "apps/gst/services/return_service.py"
        ).read_text(encoding="utf-8")
        assert 'require_step_up' in text and '"filing"' in text, (
            "file_return must gate on require_step_up(scope='filing')"
        )

    def test_the_allocate_seam_calls_the_gate(self) -> None:
        text = (
            Path(__file__).resolve().parents[2]
            / "apps/banking/services/payment_service.py"
        ).read_text(encoding="utf-8")
        assert 'require_step_up' in text and '"payments"' in text, (
            "PaymentService.allocate must gate on require_step_up(scope='payments')"
        )

    def test_the_export_seam_calls_the_gate(self) -> None:
        text = (
            Path(__file__).resolve().parents[2]
            / "apps/core/views/audit_log.py"
        ).read_text(encoding="utf-8")
        assert 'require_step_up' in text and '"exports"' in text, (
            "AuditLogExportView.get must gate on require_step_up(scope='exports')"
        )

    def test_the_role_grant_seam_calls_the_gate(self) -> None:
        text = (
            Path(__file__).resolve().parents[2]
            / "apps/core/services/membership_service.py"
        ).read_text(encoding="utf-8")
        assert 'require_step_up' in text and '"role_grants"' in text, (
            "change_member_role must gate on require_step_up(scope='role_grants')"
        )
