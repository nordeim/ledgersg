"""P141 (the P140 plan's §4 register row 1) — the breach-alert
FORCED-RESET ESCALATION.

The audit context (report 2, H-02, High): "one phished password yields
full filing/payment/export control." The P138 breach-corpus screening
landed the observability half — the security-alert email + the
``BREACH_ALERT`` audit row + the ``breach_alerted_at`` once-stamp. The
ESCALATION half this sprint closes: a corpus-hit user's password is
presumed compromised (NIST 800-63B §5.1.1.2 — evidence of compromise
demands the credential's retirement, not just a notification email),
so the alert trio now ALSO stamps
``core.app_user.password_reset_required_at`` and every login for a
flagged user is refused with the typed ``password_reset_required``
(AFTER the password verdict — never an oracle; BEFORE the
second-factor gates — the password itself is the suspect credential)
until a password change clears it: ``confirm_password_reset`` (the
mailbox-proven path) or ``change_password`` (the old-password-proven
settings path). The flag deliberately survives ``unlock_member_account``
(the operator lockout unlock is a different posture — an operator must
never silently dismiss a breach-alert escalation).

This file pins the whole contract RED-first:
- **The rung**: schema v1.2.34 carries the column (the P137
  column-only precedent — the domain census UNCHANGED at 39/129/34).
- **The escalation**: the alert trio (screen_login AND sweep_corpus)
  writes BOTH stamps.
- **The login gate**: the flagged + correct-password login → the typed
  refusal, the lockout counter untouched (the password was right); the
  WRONG password on the same flagged row → ``invalid_credentials``
  (the gate is never a password oracle); the unflagged login
  unaffected.
- **The ordering**: the gate PRECEDES the second-factor gates (a
  flagged user with a confirmed TOTP device and no code sees
  ``password_reset_required``, not ``mfa_required``).
- **The clears**: the reset token path and the settings change path
  both clear the flag (and the login passes after).
- **The orthogonality**: the operator unlock clears the lockout only.
"""

from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import timedelta
from pathlib import Path

import pytest
from rest_framework import status
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

REPO_ROOT = Path(__file__).resolve().parents[4]
BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = BACKEND_ROOT / "database_schema.sql"

LOGIN = "/api/v1/auth/login/"
_OLD_PW = "testpassword123"
_NEW_PW = "correct-horse-battery-99"


def _user(email: str, password: str = _OLD_PW):
    # P197 in-step (the verified-email gates): VERIFIED by default —
    # the P150 grandfather posture (the unverified rows are the P197
    # suite's own doctrine).
    from django.utils import timezone as dj_tz

    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P141 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),
    )
    user.set_password(password)
    user.save()
    return user


def _write_corpus(tmp_path, name: str, lines: list[str]) -> str:
    f = tmp_path / name
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(f)


def _sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _flag(user) -> None:
    """The escalation state under test: the flag set, the lockout clean."""
    from django.utils import timezone

    from apps.core.models import AppUser

    AppUser.objects.filter(pk=user.pk).update(
        password_reset_required_at=timezone.now(),
        failed_login_attempts=0,
        locked_until=None,
    )
    user.refresh_from_db()


# ---------------------------------------------------------------------------
# 1. the rung + the model mirror
# ---------------------------------------------------------------------------


class TestTheRung:
    def test_the_schema_carries_the_column_and_the_version(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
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
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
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
# the census HOLDS at 45/150: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 45/150).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 45/150 -> 46/151).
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
        assert "Version:    1.2.109" in text, (
            "the header must carry the latest rung (v1.2.36 — the P147 rung)"
        )
        assert "ADD COLUMN IF NOT EXISTS password_reset_required_at TIMESTAMPTZ" in text, (
            "the rung must add core.app_user.password_reset_required_at"
        )
        # the rung block's own comment names the escalation
        assert "breach-alert escalation" in text, (
            "the column's comment must name the breach-alert escalation"
        )

    def test_the_changelog_tail_carries_the_p141_row(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        head = text.split("-- v1.2.34")[1][:200] if "-- v1.2.34" in text else ""
        assert "v1.2.34" in text and head, "the changelog must carry the v1.2.34 row"

    def test_the_model_mirror_carries_the_field(self) -> None:
        from apps.core.models import AppUser

        field = AppUser._meta.get_field("password_reset_required_at")
        assert field.null is True, "the stamp is NULL = no forced reset demanded"
        assert field.db_column == "password_reset_required_at"


# ---------------------------------------------------------------------------
# 2. the escalation (the alert trio writes BOTH stamps)
# ---------------------------------------------------------------------------


class TestTheEscalation:
    def test_screen_login_escalates_the_flagged_stamp(self, tmp_path, settings) -> None:
        from apps.core.services import breach_screening_service as bss

        user = _user("p141-escalate@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _write_corpus(
            tmp_path, "email.txt", [_sha256(user.email)]
        )
        settings.BREACH_PASSWORD_CORPUS_FILE = ""
        bss.screen_login(user)
        user.refresh_from_db()
        assert user.breach_alerted_at is not None, "the once-stamp must land"
        assert user.password_reset_required_at is not None, (
            "the alert trio must ALSO stamp the forced-reset demand (the escalation)"
        )

    def test_the_sweep_escalates_too(self, tmp_path, settings) -> None:
        from apps.core.services import breach_screening_service as bss

        user = _user("p141-sweep@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _write_corpus(
            tmp_path, "email.txt", [_sha256(user.email)]
        )
        bss.sweep_corpus()
        user.refresh_from_db()
        assert user.breach_alerted_at is not None
        assert user.password_reset_required_at is not None, (
            "the daily sweep's trio escalates exactly like the login screen"
        )

    def test_the_once_stamp_dedup_still_holds(self, tmp_path, settings) -> None:
        from django.core import mail

        from apps.core.services import breach_screening_service as bss

        user = _user("p141-dedup@t.sg")
        settings.BREACH_EMAIL_CORPUS_FILE = _write_corpus(
            tmp_path, "email.txt", [_sha256(user.email)]
        )
        bss.screen_login(user)
        first = user.breach_alerted_at
        mail.outbox.clear()
        bss.screen_login(user)
        assert len(mail.outbox) == 0, "the dedup holds (no second email)"
        user.refresh_from_db()
        assert user.breach_alerted_at == first, "the once-stamp is not re-written"


# ---------------------------------------------------------------------------
# 3. the login gate (the typed refusal + the no-oracle + the ordering)
# ---------------------------------------------------------------------------


class TestTheLoginGate:
    def test_the_flagged_user_is_refused_typed(self) -> None:
        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user = _user("p141-refuse@t.sg")
        _flag(user)
        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, _OLD_PW)
        assert err.value.code == "password_reset_required"
        assert "reset" in err.value.message.lower(), (
            "the refusal copy must route to the reset flow"
        )
        user.refresh_from_db()
        assert user.failed_login_attempts == 0, (
            "the password was CORRECT — the lockout counter is the wrong-password "
            "meter and must stay untouched"
        )

    def test_the_api_surface_carries_the_typed_401(self) -> None:
        client = APIClient()
        user = _user("p141-api@t.sg")
        _flag(user)
        resp = client.post(
            LOGIN,
            {"email": user.email, "password": _OLD_PW},
            format="json",
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED, resp.content
        assert resp.json()["error"]["code"] == "password_reset_required"

    def test_the_gate_is_never_a_password_oracle(self) -> None:
        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user = _user("p141-oracle@t.sg")
        _flag(user)
        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, "definitely-wrong")
        assert err.value.code == "invalid_credentials", (
            "the gate sits AFTER the password verdict — a wrong password must "
            "answer invalid_credentials, never the typed escalation"
        )

    def test_the_unflagged_login_is_unaffected(self) -> None:
        from apps.core.services import auth_service

        user = _user("p141-clean@t.sg")
        _, tokens = auth_service.login_user(user.email, _OLD_PW)
        assert "access" in tokens

    def test_the_gate_precedes_the_second_factor(self) -> None:
        from apps.core.services import auth_service, mfa_service
        from common.exceptions import ValidationError

        user = _user("p141-order@t.sg")
        secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
        import pyotp

        mfa_service.confirm_enrollment(user, pyotp.TOTP(secret).now(), "testpassword123")
        _flag(user)
        with pytest.raises(ValidationError) as err:
            auth_service.login_user(user.email, _OLD_PW)
        assert err.value.code == "password_reset_required", (
            "the forced-reset gate must precede the mfa_required refusal — the "
            "password itself is the suspect credential"
        )


# ---------------------------------------------------------------------------
# 4. the clears (both password-change paths)
# ---------------------------------------------------------------------------


class TestTheClears:
    def _mint_reset_token(self, user):
        from datetime import timedelta

        from django.utils import timezone

        from apps.core.models import PasswordResetToken

        raw = secrets.token_urlsafe(32)
        PasswordResetToken.objects.create(
            user=user,
            token_hash=hashlib.sha256(raw.encode("ascii")).hexdigest(),
            expires_at=timezone.now() + timedelta(minutes=30),
        )
        return raw

    def test_the_reset_path_clears_the_flag(self) -> None:
        from apps.core.services import auth_service

        user = _user("p141-reset@t.sg")
        _flag(user)
        raw = self._mint_reset_token(user)
        auth_service.confirm_password_reset(raw, _NEW_PW)
        user.refresh_from_db()
        assert user.password_reset_required_at is None, (
            "the mailbox-proven reset must retire the forced-reset demand"
        )
        # the login passes after the reset (the flag is gone)
        _, tokens = auth_service.login_user(user.email, _NEW_PW)
        assert "access" in tokens

    def test_the_change_path_clears_the_flag(self) -> None:
        from apps.core.services import auth_service

        user = _user("p141-change@t.sg")
        _flag(user)
        auth_service.change_password(user, _OLD_PW, _NEW_PW)
        user.refresh_from_db()
        assert user.password_reset_required_at is None, (
            "the old-password-proven settings change must retire the demand"
        )
        _, tokens = auth_service.login_user(user.email, _NEW_PW)
        assert "access" in tokens

    def test_the_operator_unlock_does_not_clear_the_flag(self) -> None:
        from django.utils import timezone

        from apps.core.models import (
            AppUser,
            Organisation,
            Role,
            UserOrganisation,
        )
        from apps.core.services import auth_service

        org = Organisation.objects.create(
            name=f"P141 unlock {uuid.uuid4().hex[:6]}",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
            uen=f"T04LL{uuid.uuid4().hex[:8].upper()}",
        )
        manager = _user(f"p141-manager-{uuid.uuid4().hex[:6]}@t.sg")
        role = Role.objects.create(
            org=org, name=f"Role {uuid.uuid4().hex[:6]}", can_manage_users=True
        )
        target = _user("p141-unlock@t.sg")
        membership = UserOrganisation.objects.create(
            user=target,
            org=org,
            role=role,
            is_default=True,
            invited_at=timezone.now(),
            accepted_at=timezone.now(),
        )
        _flag(target)
        AppUser.objects.filter(pk=target.pk).update(
            failed_login_attempts=5,
            locked_until=timezone.now() + timedelta(minutes=10),
        )
        auth_service.unlock_member_account(org.id, membership.id, manager)
        target.refresh_from_db()
        assert target.locked_until is None, "the lockout clears (the operator's job)"
        assert target.password_reset_required_at is not None, (
            "the breach-alert escalation SURVIVES the operator unlock — an "
            "operator must never silently dismiss it"
        )


# ---------------------------------------------------------------------------
# 5. the service wiring (the source pins — the P140 retrofit style)
# ---------------------------------------------------------------------------


class TestTheWiring:
    def test_the_login_gate_sits_before_the_second_factor_in_source(self) -> None:
        text = (BACKEND_ROOT / "apps/core/services/auth_service.py").read_text(
            encoding="utf-8"
        )
        gate = text.find('code="password_reset_required"')
        mfa = text.find('code="mfa_required"')
        screen = text.find("screen_login")
        assert gate != -1, "the gate must exist in login_user"
        assert gate < mfa, "the gate must precede the mfa_required refusal"
        assert gate < screen, "the gate must precede the calm breach screen"

    def test_the_clear_sites_carry_the_field(self) -> None:
        text = (BACKEND_ROOT / "apps/core/services/auth_service.py").read_text(
            encoding="utf-8"
        )
        # the atomic reset save's update_fields carries the clear
        reset_span = text.split("def confirm_password_reset")[1].split("def ")[0]
        assert "password_reset_required_at" in reset_span, (
            "confirm_password_reset must clear the flag in its atomic save"
        )
        change_span = text.split("def change_password")[1].split("def ")[0]
        assert "password_reset_required_at" in change_span, (
            "change_password must clear the flag"
        )

    def test_the_escalation_service_carries_both_stamps(self) -> None:
        text = (
            BACKEND_ROOT / "apps/core/services/breach_screening_service.py"
        ).read_text(encoding="utf-8")
        trio = text.split("def _alert_user")[1].split("def ")[0]
        assert "password_reset_required_at" in trio, (
            "the alert trio must write the escalation stamp"
        )
