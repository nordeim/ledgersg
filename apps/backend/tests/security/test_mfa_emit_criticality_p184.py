"""P184 / audit 2's M-01 — the MFA lifecycle audit criticality.

The 2026-12-11 independent audit (report 2, M-01): "MFA lifecycle
events can commit without their curated audit event … Both helpers
catch every exception and continue. Arming/disarming can succeed
without MFA_ENABLED, MFA_DISABLED or passkey lifecycle evidence."

The finding validated at source: ``mfa_service._emit_mfa_audit`` and
``webauthn_service._emit_audit`` blanket-swallow every exception, and
the four state-mutating emissions ride that swallow. The P126
fail-closed mechanism already exists — ``AuditEventLog.emit(...,
critical=True)`` re-raises after logging at ERROR (the caller's
transaction rolls back; the membership service is the model) — the
MFA family never adopted it.

The P184 contract (the classification minute, docs/REMEDIATION_PLAN_
2026-12-11_P184.md §1):

- the four STATE-MUTATING words — MFA_ENABLED, MFA_DISABLED,
  MFA_PASSKEY_ADDED, MFA_PASSKEY_REMOVED — become ``critical=True``
  and each lifecycle method wraps mutation + emission in ONE
  ``transaction.atomic()`` block (the P126 membership shape): a
  lifecycle change that cannot be audited does not happen;
- the two OBSERVABILITY words — LOGIN, MFA_STEP_UP — stay fail-open
  (the audit's own residual-availability arm, minuted: a degraded
  audit writer must never refuse a legitimate login).

The 12 rows: 4 classification (the critical kwarg per action) ·
4 rollback (surgical fault-injection, the state asserted unchanged)
· 2 fail-open pins (the observability posture) · 2 happy paths
(critical is not fragile).
"""

from __future__ import annotations

from unittest import mock
from uuid import uuid4

import pytest

from apps.core.models import AppUser, AuditEventLog, TotpRecoveryCode, WebauthnCredential
from apps.core.services import mfa_service, webauthn_service

PW = "p184-criticality-fixture-pass"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(),
        email=email,
        full_name=f"P184 {email}",
        is_active=True,
    )
    user.set_password(PW)
    user.save()
    return user


def _fault_for(target_action: str):
    """The surgical fault-injection: the writer dies ONLY for the
    target action — every other emission passes through untouched
    (the P126 test's own side_effect shape, action-scoped)."""

    def _emit(*_args, **kwargs):
        if kwargs.get("action") == target_action:
            raise RuntimeError(f"append_event down for {target_action} (P184 test)")
        return None

    return _emit


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _enabled(user: AppUser) -> str:
    """Arm TOTP through the healthy writer (the lifecycle's own
    production path — the P146 helper's shape)."""
    secret = mfa_service.begin_enrollment(user, PW)["secret"]
    mfa_service.confirm_enrollment(user, _totp_for(secret).now(), PW)
    return secret




def _open_window(user: AppUser, secret: str, sid: str = "sid-p184") -> None:
    """P190 in-step: the deactivate seam is step-up-gated (AUD-08) —
    the disarm rows open the window first (a next-step code)."""
    import time as _time

    next_step = (int(_time.time() // 30) + 1) * 30
    mfa_service.step_up(
        user, _totp_for(secret).at(next_step), sid=sid,
        scope="mfa_deactivate",
    )


def _passkey_payload(user: AppUser) -> tuple[dict, object]:
    """Build the registration payload through the service's own
    begin (the P146 API helper's shape, service-level); the bound
    software authenticator rides along (the P194 removal rows re-prove
    the factor through it for the step-up window)."""
    from tests.security.software_authenticator import (
        SoftwareAuthenticator,
        b64url_decode,
    )

    options = webauthn_service.begin_registration(user, PW)
    challenge = b64url_decode(options["public_key"]["challenge"])
    authenticator = SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )
    return authenticator.registration_response(challenge), authenticator


def _open_passkey_window(user: AppUser, authenticator, sid: str = "sid-p184") -> None:
    """P194 in-step (audit 2's M-08): the passkey removal is
    step-up-gated — the factor holder re-proves the live passkey
    (the webauthn step-up ceremony, the disarm's own parity) before
    the strip; the window binds to the sid the removal will present."""
    from tests.security.software_authenticator import b64url_decode

    begin = webauthn_service.begin_step_up(user)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    assertion = authenticator.assertion_response(challenge, sign_count=1)
    webauthn_service.finish_assertion(assertion, sid=sid, scope="passkey_removal")


@pytest.mark.django_db
class TestTheClassificationRowsP184:
    """The four lifecycle emissions request the fail-closed emission
    (the critical kwarg — the P126 classification-row shape)."""

    def test_confirm_emits_critical(self) -> None:
        user = _user("p184-class-enable@t.sg")
        secret = mfa_service.begin_enrollment(user, PW)["secret"]
        with mock.patch.object(AuditEventLog, "emit") as emit_mock:
            mfa_service.confirm_enrollment(user, _totp_for(secret).now(), PW)
        calls = {c.kwargs.get("action"): c for c in emit_mock.call_args_list}
        assert calls["MFA_ENABLED"].kwargs.get("critical") is True, (
            "MFA_ENABLED (arming a second factor) must ride the fail-closed "
            "emission — audit 2's M-01: the arming and its audit row are atomic"
        )

    def test_deactivate_emits_critical(self) -> None:
        user = _user("p184-class-disable@t.sg")
        secret = _enabled(user)
        _open_window(user, secret)
        with mock.patch.object(AuditEventLog, "emit") as emit_mock:
            mfa_service.deactivate(user, PW, sid="sid-p184")
        calls = {c.kwargs.get("action"): c for c in emit_mock.call_args_list}
        assert calls["MFA_DISABLED"].kwargs.get("critical") is True, (
            "MFA_DISABLED (the disarm) must ride the fail-closed emission — "
            "a factor change is a security event in both directions (P146)"
        )

    def test_passkey_registration_emits_critical(self) -> None:
        user = _user("p184-class-add@t.sg")
        payload, _authenticator = _passkey_payload(user)
        with mock.patch.object(AuditEventLog, "emit") as emit_mock:
            webauthn_service.finish_registration(user, payload, PW)
        calls = {c.kwargs.get("action"): c for c in emit_mock.call_args_list}
        assert calls["MFA_PASSKEY_ADDED"].kwargs.get("critical") is True, (
            "MFA_PASSKEY_ADDED (planting a credential) must ride the "
            "fail-closed emission"
        )

    def test_passkey_removal_emits_critical(self) -> None:
        user = _user("p184-class-remove@t.sg")
        payload, authenticator = _passkey_payload(user)
        webauthn_service.finish_registration(user, payload, PW)
        _open_passkey_window(user, authenticator)
        credential = WebauthnCredential.objects.filter(user=user).first()
        with mock.patch.object(AuditEventLog, "emit") as emit_mock:
            webauthn_service.remove_credential(
                user, str(credential.credential_id), PW, sid="sid-p184"
            )
        calls = {c.kwargs.get("action"): c for c in emit_mock.call_args_list}
        assert calls["MFA_PASSKEY_REMOVED"].kwargs.get("critical") is True, (
            "MFA_PASSKEY_REMOVED (stripping a factor) must ride the "
            "fail-closed emission"
        )


@pytest.mark.django_db
class TestTheRollbackRowsP184:
    """The audit's own remedy — the mutation and its audit row are
    atomic: a lifecycle change that cannot be audited does not
    happen (the P126 rollback shape, fault-injected per action)."""

    def test_confirm_rolls_back_when_the_audit_row_cannot_land(self) -> None:
        user = _user("p184-rb-enable@t.sg")
        secret = mfa_service.begin_enrollment(user, PW)["secret"]
        with mock.patch.object(
            AuditEventLog, "emit", side_effect=_fault_for("MFA_ENABLED")
        ), pytest.raises(RuntimeError, match="append_event down"):
            mfa_service.confirm_enrollment(user, _totp_for(secret).now(), PW)
        device = mfa_service._live_device(user)
        assert device is not None and device.confirmed_at is None, (
            "the arming must roll back with its audit row — a second "
            "factor that cannot be audited does not arm"
        )
        assert not TotpRecoveryCode.objects.filter(user=user).exists(), (
            "the recovery-code mint rolls back with the arming"
        )

    def test_deactivate_rolls_back_when_the_audit_row_cannot_land(self) -> None:
        user = _user("p184-rb-disable@t.sg")
        secret = _enabled(user)
        _open_window(user, secret)
        with mock.patch.object(
            AuditEventLog, "emit", side_effect=_fault_for("MFA_DISABLED")
        ), pytest.raises(RuntimeError, match="append_event down"):
            mfa_service.deactivate(user, PW, sid="sid-p184")
        device = mfa_service._live_device(user)
        assert device is not None and device.revoked_at is None, (
            "the disarm must roll back with its audit row — the factor "
            "stays armed when the audit row cannot land"
        )
        assert TotpRecoveryCode.objects.filter(
            user=user, revoked_at=None
        ).exists(), "the recovery set stays live (nothing happened)"

    def test_passkey_registration_rolls_back_when_the_audit_row_cannot_land(self) -> None:
        user = _user("p184-rb-add@t.sg")
        payload, _authenticator = _passkey_payload(user)
        with mock.patch.object(
            AuditEventLog, "emit", side_effect=_fault_for("MFA_PASSKEY_ADDED")
        ), pytest.raises(RuntimeError, match="append_event down"):
            webauthn_service.finish_registration(user, payload, PW)
        assert not WebauthnCredential.objects.filter(user=user).exists(), (
            "the credential write rolls back with its audit row — a "
            "passkey that cannot be audited is not planted"
        )

    def test_passkey_removal_rolls_back_when_the_audit_row_cannot_land(self) -> None:
        user = _user("p184-rb-remove@t.sg")
        payload, authenticator = _passkey_payload(user)
        webauthn_service.finish_registration(user, payload, PW)
        _open_passkey_window(user, authenticator)
        credential = WebauthnCredential.objects.filter(user=user).first()
        with mock.patch.object(
            AuditEventLog, "emit", side_effect=_fault_for("MFA_PASSKEY_REMOVED")
        ), pytest.raises(RuntimeError, match="append_event down"):
            webauthn_service.remove_credential(
                user, str(credential.credential_id), PW, sid="sid-p184"
            )
        credential.refresh_from_db()
        assert credential.revoked_at is None, (
            "the passkey strip rolls back with its audit row — the factor "
            "stays planted when the audit row cannot land"
        )


@pytest.mark.django_db
class TestTheFailOpenPinsP184:
    """The residual-availability minute, pinned by test: the two
    OBSERVABILITY words keep the loud-swallow contract — a degraded
    audit writer must never refuse a legitimate login or step-up
    (the P126 default's own doctrine)."""

    def test_login_emission_stays_fail_open(self) -> None:
        user = _user("p184-failopen-login@t.sg")
        with mock.patch.object(
            AuditEventLog, "emit", side_effect=RuntimeError("append_event down")
        ):
            mfa_service._emit_mfa_audit(user, "LOGIN")  # must not raise
        # reached here = swallowed — the observability posture holds

    def test_step_up_emission_stays_fail_open(self) -> None:
        user = _user("p184-failopen-stepup@t.sg")
        with mock.patch.object(
            AuditEventLog, "emit", side_effect=RuntimeError("append_event down")
        ):
            webauthn_service._emit_audit(user, "MFA_STEP_UP")  # must not raise
        # reached here = swallowed — the observability posture holds


@pytest.mark.django_db
class TestTheHappyPathRowsP184:
    """Critical is not fragile: the writer up, the lifecycle lands
    and its curated audit row lands with it (the P126 happy shape)."""

    def test_confirm_lands_the_enabled_row_with_the_codes(self) -> None:
        user = _user("p184-happy-enable@t.sg")
        secret = mfa_service.begin_enrollment(user, PW)["secret"]
        payload = mfa_service.confirm_enrollment(user, _totp_for(secret).now(), PW)
        assert len(payload["recovery_codes"]) == 8
        assert AuditEventLog.objects.filter(
            user_id=user.id, action="MFA_ENABLED"
        ).exists(), "the MFA_ENABLED audit row lands with the arming"

    def test_passkey_removal_lands_the_removed_row_with_the_revoke(self) -> None:
        user = _user("p184-happy-remove@t.sg")
        payload, authenticator = _passkey_payload(user)
        webauthn_service.finish_registration(user, payload, PW)
        _open_passkey_window(user, authenticator)
        credential = WebauthnCredential.objects.filter(user=user).first()
        webauthn_service.remove_credential(
            user, str(credential.credential_id), PW, sid="sid-p184"
        )
        credential.refresh_from_db()
        assert credential.revoked_at is not None
        assert AuditEventLog.objects.filter(
            user_id=user.id, action="MFA_PASSKEY_REMOVED"
        ).exists(), "the MFA_PASSKEY_REMOVED audit row lands with the strip"
