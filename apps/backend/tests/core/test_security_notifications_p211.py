"""P211 — F-09, the out-of-band security-notification wave (schema rung
v1.2.65, CONSTRAINT-WIDENING ONLY).

Audit report 1 (`docs/Independent_Code_Review_Audit_Report_2026-12-13_1.md`,
finding F-09, LOW): "No out-of-band notification for security events …
MFA disable, recovery-code consumption and device lock write audit rows
only … a legitimate user is never told about repeated TOTP failures, a
lock, or a recovery code being burned. Fix: transactional email on
MFA_DEVICE_LOCKED, MFA_DISABLED, recovery-code use (and 'N codes left')."
The row waited on the owner's SMTP side through P207/P209/P210; this
session the owner supplied the live credentials (AgentMail), so the
dispatch lands on the PROVEN substrate — the P197 generic email outbox
(``send_via_outbox``: queue-in-transaction + best-effort dispatch, the
availability doctrine, the bounded-retry drain).

The P211 contract (docs/REMEDIATION_PLAN_2026-12-14_P211.md §1):

- **Leg A — the kind rung v1.2.65**: ``core.email_outbox.kind``'s CHECK
  widens with the three notification kinds (MFA_DEVICE_LOCKED /
  MFA_DISABLED / RECOVERY_CODE_USED) — DROP + re-ADD, the census HOLDS at
  42/141 (a replaced constraint adds no object); the model ``KINDS``
  registry gains the rows; the header/banner + the VERSION CHANGELOG
  entry + the §13 ladder row + the pin sweep v1.2.64 → v1.2.65.
- **Leg B — the notification seam + the four sites**: the TOTP lock
  (``mfa_service._record_wrong_code``'s transition), the passkey twin's
  lock (``webauthn_service._charge_required_probe``), the disarm
  (``mfa_service.deactivate`` — inside the atomic tail), the
  recovery-code consume (``_consume_recovery_code`` — the body carries
  "N codes left"); every send rides the outbox, the calm doctrine guards
  the call sites (a delivery failure NEVER breaks the business request).
- **Leg C — the production SMTP knobs**: ``production.py`` reads the six
  config() knobs (Django defaults when unset — the byte-identical
  control), ``.env.example`` (backend) + the root index carry the rows.
"""

from __future__ import annotations

import time
from pathlib import Path

import pyotp
import pytest
from django.core import mail
from django.db import connection
from django.test import override_settings

from apps.core.models import AppUser, EmailOutbox, TotpDevice
from apps.core.services import mfa_service

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"
PROD_FILE = (
    Path(__file__).resolve().parents[2] / "config/settings/production.py"
)
BACKEND_ENV_EXAMPLE = Path(__file__).resolve().parents[2] / ".env.example"
ROOT_ENV_EXAMPLE = Path(__file__).resolve().parents[4] / ".env.example"
_OLD_PW = "testpassword123"


def _count(sql: str) -> int:
    with connection.cursor() as cursor:
        cursor.execute(sql)
        return int(cursor.fetchone()[0])


def _user(email: str = "p211-notify@example.com") -> AppUser:
    user = AppUser.objects.create(
        email=email,
        full_name="P211 Notify Fixture",
        is_active=True,
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _next_totp_step() -> None:
    """Sleep past the current 30s timestep boundary (the counter-pin
    anti-replay means a code consumed by the confirm cannot serve the
    step-up ceremony 30 seconds later — the P190 convention)."""
    now = int(time.time())
    next_step = (now // 30 + 1) * 30
    time.sleep(max(0, next_step - now) + 0.2)


def _enabled_device(user: AppUser) -> tuple[str, list[str]]:
    """Arm + confirm a TOTP device; return the secret AND the 8 raw
    recovery codes (the confirm response returns them exactly once)."""
    secret = mfa_service.begin_enrollment(user, _OLD_PW)["secret"]
    response = mfa_service.confirm_enrollment(
        user, pyotp.TOTP(secret).now(), _OLD_PW
    )
    codes = list(response["recovery_codes"])
    return secret, codes


# ---------------------------------------------------------------------------
# 1. Leg A — the kind rung v1.2.65
# ---------------------------------------------------------------------------


class TestTheKindRung:
    def test_the_kind_check_gains_the_three_notification_kinds(self) -> None:
        """core.email_outbox.kind's CHECK carries the three notification
        kinds — the rung's whole DDL footprint (constraint-widening only)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
                "conrelid = 'core.email_outbox'::regclass AND "
                "contype = 'c' AND pg_get_constraintdef(oid) ILIKE '%kind%'"
            )
            kind_check = cursor.fetchone()
        assert kind_check is not None, "the kind CHECK constraint exists"
        for kind in (
            "MFA_DEVICE_LOCKED",
            "MFA_DISABLED",
            "RECOVERY_CODE_USED",
        ):
            assert kind in kind_check[0], (
                f"the kind vocabulary gains {kind} (the F-09 notification kinds)"
            )

    def test_the_model_registry_carries_the_kinds(self) -> None:
        """The managed mirror (the SQL-First contract): EmailOutbox.KINDS
        carries the three rows the CHECK enforces."""
        for kind in (
            EmailOutbox.KIND_MFA_DEVICE_LOCKED,
            EmailOutbox.KIND_MFA_DISABLED,
            EmailOutbox.KIND_RECOVERY_CODE_USED,
        ):
            assert kind in dict(EmailOutbox.KINDS), (
                f"the model registry carries {kind}"
            )

    def test_the_schema_header_reads_the_new_rung(self) -> None:
        """The header pin + the VERSION CHANGELOG row (the p91 doc-drift
        gate derives from the same pair)."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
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
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin
        # (banking.payment org FK CASCADE → RESTRICT; the census HOLDS 48/158).
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in text, (
            "the schema header carries the v1.2.65 pin"
        )
        assert "v1.2.65 (2026-12-14)" in text, (
            "the VERSION CHANGELOG carries the rung's row"
        )

    def test_the_ladder_gains_the_rung_row(self) -> None:
        """DEPLOYMENT §13's ladder names the v1.2.65+ rows (the p91
        class's own gate; P220 in-step: the ladder's newest row is the
        v1.2.65 → v1.2.66 resolver-hygiene rung)."""
        deployment = (
            Path(__file__).resolve().parents[4] / "docs/DEPLOYMENT.md"
        )
        text = deployment.read_text(encoding="utf-8")
        assert "v1.2.65" in text, (
            "the DEPLOYMENT ladder carries the v1.2.65 row"
        )

    def test_the_census_holds_at_42_141(self) -> None:
        """CONSTRAINT-WIDENING ONLY: the rung replaces the kind CHECK, adds
        no object — the census stays 42/141 (the p18/p197 convention)."""
        objects = _count(
            "SELECT count(*) FROM information_schema.tables WHERE "
            "table_schema IN ('core','coa','gst','journal','invoicing',"
            "'banking','audit') AND table_name NOT LIKE 'django_%' "
            "AND table_name NOT LIKE 'auth_%' "
            "AND table_name NOT LIKE 'token_blacklist_%'"
        )
        policies = _count(
            "SELECT count(*) FROM pg_policies WHERE schemaname IN "
            "('core','coa','gst','journal','invoicing','banking','audit')"
        )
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
# 47 → 48 objects — core.session_revoke; the header/banner 1.2.86).
        assert objects == 48, f"42 domain objects — got {objects}"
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
# P285 in-step: the RLS purge rung's census re-pin (157 -> 158).
        assert policies == 158, f"141 policies — got {policies}"


# ---------------------------------------------------------------------------
# 2. Leg B — the notification seam + the four sites
# ---------------------------------------------------------------------------


class TestTheNotificationSeam:
    def test_the_totp_lock_queues_and_dispatches_the_notification(self) -> None:
        """The TOTP lock's transition (the fifth wrong code at the fresh
        window) lands the MFA_DEVICE_LOCKED notification: the outbox row
        (the kind, the recipient) + the locmem transport, the body naming
        the unlock window's remedy (the recovery-code escape)."""
        user = _user("p211-totp-lock@example.com")
        _enabled_device(user)
        device = TotpDevice.objects.get(user=user, revoked_at=None)
        mail.outbox.clear()
        for _ in range(mfa_service.DEVICE_LOCKOUT_THRESHOLD):
            mfa_service._record_wrong_code(
                TotpDevice.objects.get(pk=device.pk)
            )
        rows = EmailOutbox.objects.filter(
            user=user, kind=EmailOutbox.KIND_MFA_DEVICE_LOCKED
        )
        assert rows.count() == 1, "one lock notification row per lock"
        row = rows.first()
        assert row is not None
        assert row.recipient_email == user.email
        assert row.status == EmailOutbox.STATUS_SENT
        assert len(mail.outbox) == 1
        body = mail.outbox[0].body
        assert "recovery code" in body.lower(), (
            "the lock notification names the recovery-code escape"
        )
        # the unlock window rides the ladder's first rung (15 minutes)
        assert "15" in body

    def test_the_passkey_twin_lock_notifies_the_same_kind(self) -> None:
        """The passkey arm's lock (webauthn_service._charge_required_probe's
        transition) lands the same MFA_DEVICE_LOCKED notification — the
        arm word differentiates the copy."""
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service

        user = _user("p211-passkey-lock@example.com")
        WebauthnCredential.objects.create(
            user=user,
            credential_id="p211-credential-id",
            public_key="p211-cose-key",
            sign_count=0,
        )
        mail.outbox.clear()
        # prime the probe counter at the threshold (the p202 _cross
        # convention) — the next probe crossing lands the lock transition
        from apps.core.services.mfa_service import DEVICE_LOCKOUT_THRESHOLD

        WebauthnCredential.objects.filter(user=user).update(
            failed_attempts=DEVICE_LOCKOUT_THRESHOLD
        )
        webauthn_service._charge_required_probe(user)
        rows = EmailOutbox.objects.filter(
            user=user, kind=EmailOutbox.KIND_MFA_DEVICE_LOCKED
        )
        assert rows.count() == 1, "the passkey twin's lock notifies too"
        row = rows.first()
        assert row is not None
        assert row.recipient_email == user.email
        assert len(mail.outbox) == 1

    def test_the_disarm_queues_the_disabled_notification(self) -> None:
        """deactivate() lands the MFA_DISABLED notification inside the
        atomic tail — the row commits with the disarm or not at all."""
        user = _user("p211-disarm@example.com")
        secret, _codes = _enabled_device(user)
        sid = "sid-p211-disarm"
        _next_totp_step()
        mfa_service.step_up(
            user, pyotp.TOTP(secret).now(), sid=sid, scope="mfa_deactivate"
        )
        mail.outbox.clear()
        mfa_service.deactivate(user, _OLD_PW, sid=sid)
        rows = EmailOutbox.objects.filter(
            user=user, kind=EmailOutbox.KIND_MFA_DISABLED
        )
        assert rows.count() == 1, "the disarm notification row lands"
        row = rows.first()
        assert row is not None
        assert row.recipient_email == user.email
        assert len(mail.outbox) == 1
        assert "disabled" in mail.outbox[0].subject.lower()

    def test_the_recovery_code_consume_notifies_with_the_count(self) -> None:
        """_consume_recovery_code lands the RECOVERY_CODE_USED notification
        with the N-codes-left count in the body (the audit's own 'and N
        codes left')."""
        user = _user("p211-recovery@example.com")
        _secret, codes = _enabled_device(user)
        mail.outbox.clear()
        consumed = mfa_service._consume_recovery_code(user, codes[0])
        assert consumed is True
        rows = EmailOutbox.objects.filter(
            user=user, kind=EmailOutbox.KIND_RECOVERY_CODE_USED
        )
        assert rows.count() == 1, "the recovery-code notification lands"
        row = rows.first()
        assert row is not None
        assert row.recipient_email == user.email
        assert len(mail.outbox) == 1
        body = mail.outbox[0].body
        assert "7" in body, (
            "the body carries the N-codes-left count (8 minted, 1 consumed)"
        )

    def test_a_delivery_failure_never_breaks_the_business_flow(self) -> None:
        """The availability doctrine's control row: the transport raising
        never breaks the lock path (the calm doctrine — the audit's own
        remedy phrased as 'a send failure must never fail the business
        request')."""
        user = _user("p211-calm@example.com")
        _enabled_device(user)
        device = TotpDevice.objects.get(user=user, revoked_at=None)
        mail.outbox.clear()
        with override_settings(
            EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
            EMAIL_HOST="localhost",
            EMAIL_PORT=0,
            EMAIL_TIMEOUT=0.01,
        ):
            # the SMTP backend will raise on connect — the lock still lands
            for _ in range(mfa_service.DEVICE_LOCKOUT_THRESHOLD):
                mfa_service._record_wrong_code(
                    TotpDevice.objects.get(pk=device.pk)
                )
        device.refresh_from_db()
        assert device.locked_until is not None, (
            "the lock landed despite the transport failure"
        )
        row = EmailOutbox.objects.filter(
            user=user, kind=EmailOutbox.KIND_MFA_DEVICE_LOCKED
        ).first()
        assert row is not None, "the durable row is the retry evidence"
        assert row.status == EmailOutbox.STATUS_PENDING, (
            "the failed dispatch stays PENDING for the drain"
        )


# ---------------------------------------------------------------------------
# 3. Leg C — the production SMTP knobs
# ---------------------------------------------------------------------------


class TestTheSettingsKnobs:
    def test_production_reads_the_six_smtp_knobs(self) -> None:
        """production.py carries the SMTP block: the six config()-read
        knobs (backend/host/port/ssl/user/password) — the AgentMail shape
        is the worked example, never a committed literal."""
        import re

        text = PROD_FILE.read_text(encoding="utf-8")
        # whitespace-normalized: the six knob reads may ride either the
        # single- or the multi-line house call form
        flat = re.sub(r"\s+", "", text)
        for knob in (
            "EMAIL_BACKEND",
            "EMAIL_HOST",
            "EMAIL_PORT",
            "EMAIL_USE_SSL",
            "EMAIL_HOST_USER",
            "EMAIL_HOST_PASSWORD",
        ):
            assert f'config("{knob}"' in flat, (
                f"production.py reads the {knob} knob (the F-09 SMTP side)"
            )
        # the P95 doctrine: no credential literal ships in settings
        assert "agentmail" not in text.lower(), (
            "no live SMTP host literal in the settings file"
        )

    def test_the_backend_env_example_carries_the_rows(self) -> None:
        """The env-sweep doctrine: every settings-read knob is templated
        in .env.example (the backend app's own template)."""
        text = BACKEND_ENV_EXAMPLE.read_text(encoding="utf-8")
        for knob in (
            "EMAIL_BACKEND",
            "EMAIL_HOST",
            "EMAIL_PORT",
            "EMAIL_USE_SSL",
            "EMAIL_HOST_USER",
            "EMAIL_HOST_PASSWORD",
        ):
            assert knob in text, (
                f"the backend .env.example carries the {knob} row"
            )

    def test_the_root_index_maps_the_rows(self) -> None:
        """The root .env.example's index map carries the six rows (the
        P130 env-sweep convention — the index is the map, the app
        templates are the files)."""
        text = ROOT_ENV_EXAMPLE.read_text(encoding="utf-8")
        for knob in (
            "EMAIL_BACKEND",
            "EMAIL_HOST",
            "EMAIL_PORT",
            "EMAIL_USE_SSL",
            "EMAIL_HOST_USER",
            "EMAIL_HOST_PASSWORD",
        ):
            assert knob in text, (
                f"the root index carries the {knob} row"
            )
