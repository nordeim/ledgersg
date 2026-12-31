"""P336 / A6 — the factor-ADDED security notices (the 2026-12-31_1 report's
MFA-05, MED; re-validated at source in the P336 plan §0).

The defect: ``security_notification_service`` carried four out-of-band
notices — the TOTP lock, the passkey lock, the DISARM, the recovery-code
consume — and NOTHING for a factor being ADDED. ``MFA_ENABLED`` /
``MFA_PASSKEY_ADDED`` wrote their audit rows and told the user nothing, so
a user whose stolen session enrolled a new passkey or authenticator (the
P147 password re-auth seam) was never told a second factor now guards
their account.

The contract pinned here (the P211 seam's own shape, unchanged):

- two new kinds — ``EmailOutbox.KIND_MFA_ENABLED`` / ``KIND_MFA_PASSKEY_ADDED``
  — in the model registry AND in the live ``core.email_outbox`` kind CHECK
  (the v1.2.109 rung widened the constraint; this wave lands the Python
  half — no further schema change);
- ``notify_mfa_enabled(user)`` rides ``mfa_service.confirm_enrollment``
  AFTER the P184 atomic tail (the ``notify_mfa_disabled`` placement: the
  audit row is the fail-closed evidence inside the transaction; the
  e-mail is the courtesy that never rolls a completed arming back);
- ``notify_passkey_added(user)`` rides ``webauthn_service.finish_registration``
  AFTER its atomic block (never inside the critical re-raise path);
- the calm doctrine end-to-end: a failed render or a failed transport
  NEVER fails the arming/planting, and a rolled-back operation sends no
  notice at all (no phantom "your factor was enabled" for an arming that
  did not happen).
"""

from __future__ import annotations

import ast
import inspect
from typing import TYPE_CHECKING
from unittest import mock

import pytest
from django.core import mail
from django.db import connection
from django.test import override_settings

from apps.core.models import AppUser, AuditEventLog, EmailOutbox, TotpDevice
from apps.core.services import mfa_service, webauthn_service
from apps.core.services import (
    security_notification_service as security_notification,
)
from tests.security.software_authenticator import SoftwareAuthenticator
from tests.security.software_authenticator import (
    _b64url_decode as b64url_decode,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from types import ModuleType

pytestmark = pytest.mark.django_db

_PW = "testpassword123"


# ---------------------------------------------------------------------------
# the helpers
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        email=email, full_name="P336 A6 Fixture", is_active=True
    )
    user.set_password(_PW)
    user.save()
    return user


def _enabled_device(user: AppUser) -> list[str]:
    """Arm + confirm a TOTP device through the service seam — returns the
    8 raw recovery codes (the confirm response's own shape)."""
    import pyotp

    secret = mfa_service.begin_enrollment(user, _PW)["secret"]
    response = mfa_service.confirm_enrollment(user, pyotp.TOTP(secret).now(), _PW)
    return list(response["recovery_codes"])


def _register_passkey(user: AppUser) -> None:
    """Plant one passkey through the real registration ceremony (the
    software authenticator's ``none``-format attestation)."""
    authenticator = SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )
    options = webauthn_service.begin_registration(user, _PW)["public_key"]
    assert isinstance(options, dict)
    challenge = b64url_decode(str(options["challenge"]))
    webauthn_service.finish_registration(
        user, authenticator.registration_response(challenge), _PW
    )


def _rows(user: AppUser, kind: str) -> list[EmailOutbox]:
    return list(EmailOutbox.objects.filter(user=user, kind=kind))


def _fault_for(target_action: str) -> Callable[..., object]:
    """The surgical fault-injection (the P184 shape): the writer dies ONLY
    for the target action — every other emission passes untouched."""

    def _emit(*_args: object, **kwargs: object) -> None:
        if kwargs.get("action") == target_action:
            raise RuntimeError(f"append_event down for {target_action} (P336 test)")
        return None

    return _emit


def _notice_sits_after_the_atomic_block(
    module: ModuleType, function: str, notice: str
) -> bool:
    """True when ``<notice>(...)`` is called at the function's top level
    AFTER its ``with transaction.atomic():`` block — the
    ``notify_mfa_disabled`` placement (the courtesy never rides the
    critical re-raise path)."""
    tree = ast.parse(inspect.getsource(module))
    fn = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == function
    )
    block_end = max(
        (node.end_lineno or 0)
        for node in fn.body
        if isinstance(node, ast.With)
        and any("atomic" in ast.unparse(item.context_expr) for item in node.items)
    )
    call_lines = [
        node.lineno
        for node in ast.walk(fn)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == notice
    ]
    return bool(call_lines) and min(call_lines) > block_end


# ---------------------------------------------------------------------------
# 1. the kind vocabulary (the registry mirrors the live CHECK)
# ---------------------------------------------------------------------------


class TestTheKindVocabulary:
    def test_the_model_registry_carries_the_two_factor_added_kinds(self) -> None:
        """The managed mirror (the SQL-First contract): the two ADDED kinds
        ride ``EmailOutbox.KINDS`` beside the P211 trio."""
        assert EmailOutbox.KIND_MFA_ENABLED == "MFA_ENABLED"
        assert EmailOutbox.KIND_MFA_PASSKEY_ADDED == "MFA_PASSKEY_ADDED"
        for kind in (EmailOutbox.KIND_MFA_ENABLED, EmailOutbox.KIND_MFA_PASSKEY_ADDED):
            assert kind in dict(EmailOutbox.KINDS), f"the registry carries {kind}"

    def test_the_live_check_admits_the_two_kinds(self) -> None:
        """The v1.2.109 rung's footprint, read live: the outbox kind CHECK
        admits both words (the queue write would otherwise be refused)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE "
                "conrelid = 'core.email_outbox'::regclass AND "
                "conname = 'email_outbox_kind_check'"
            )
            definition = cursor.fetchone()
        assert definition is not None, "the kind CHECK constraint exists"
        for kind in ("MFA_ENABLED", "MFA_PASSKEY_ADDED"):
            assert kind in definition[0], f"the live CHECK admits {kind}"

    def test_the_seam_exposes_the_two_notice_functions(self) -> None:
        """The seam's surface: one callable per ADDED factor."""
        assert callable(security_notification.notify_mfa_enabled)
        assert callable(security_notification.notify_passkey_added)


# ---------------------------------------------------------------------------
# 2. the MFA_ENABLED notice (the TOTP arming)
# ---------------------------------------------------------------------------


class TestTheMfaEnabledNotice:
    def test_confirm_enrollment_queues_and_dispatches_the_notice(self) -> None:
        """The confirmed enrolment lands ONE ``MFA_ENABLED`` outbox row
        (the recipient, the subject) and the locmem transport carries it."""
        user = _user("p336-a6-totp@example.com")
        mail.outbox.clear()
        codes = _enabled_device(user)
        assert len(codes) == 8, "the arming itself is unchanged (8 codes)"
        rows = _rows(user, EmailOutbox.KIND_MFA_ENABLED)
        assert len(rows) == 1, "one enabled notice per arming"
        row = rows[0]
        assert row.recipient_email == user.email
        assert row.subject == "Security alert: multi-factor authentication was enabled"
        assert row.status == EmailOutbox.STATUS_SENT
        assert len(mail.outbox) == 1
        assert mail.outbox[0].subject == row.subject

    def test_the_body_carries_the_remedy_copy(self) -> None:
        """The mfa_disabled tone: the account address, the out-of-band
        confirmation, and the NOT-YOU remedy (the password change)."""
        user = _user("p336-a6-totp-copy@example.com")
        mail.outbox.clear()
        _enabled_device(user)
        body = mail.outbox[0].body
        assert user.email in body
        assert "enabled" in body.lower()
        assert "not you" in body.lower(), "the remedy arm names the intrusion case"
        assert "password" in body.lower()
        assert "recovery code" in body.lower(), (
            "the notice names the recovery-code set minted with the arming"
        )
        # the raw codes never ride the e-mail (shown ONCE in the response)
        for code in (
            row.code_hash
            for row in TotpDevice.objects.get(user=user).recovery_codes.all()
        ):
            assert code not in body

    def test_the_session_line_names_every_session(self) -> None:
        """P337 (I2): the arming calls ``blacklist_all_user_tokens`` — the
        epoch bump and the cutoff kill EVERY session, the one that armed
        the factor included (its next request answers 401). The notice
        must not promise the arming session survives ("every OTHER
        session")."""
        user = _user("p337-i2-totp-sessions@example.com")
        mail.outbox.clear()
        _enabled_device(user)
        body = mail.outbox[0].body.lower()
        assert "every other session" not in body
        assert "every session" in body, "the honest scope: every session, this one included"

    def test_a_transport_failure_never_fails_the_arming(self) -> None:
        """The calm doctrine's control row: the transport raising never
        breaks the confirm — the device arms, the codes return, the row
        stays PENDING for the drain."""
        user = _user("p336-a6-totp-calm@example.com")
        secret = mfa_service.begin_enrollment(user, _PW)["secret"]
        import pyotp

        mail.outbox.clear()
        with override_settings(
            EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
            EMAIL_HOST="localhost",
            EMAIL_PORT=0,
            EMAIL_TIMEOUT=0.01,
        ):
            codes = list(
                mfa_service.confirm_enrollment(
                    user, pyotp.TOTP(secret).now(), _PW
                )["recovery_codes"]
            )
        assert len(codes) == 8
        device = TotpDevice.objects.get(user=user, revoked_at=None)
        assert device.confirmed_at is not None, "the arming landed despite the failure"
        rows = _rows(user, EmailOutbox.KIND_MFA_ENABLED)
        assert len(rows) == 1, "the durable row is the retry evidence"
        assert rows[0].status == EmailOutbox.STATUS_PENDING

    def test_a_render_failure_never_fails_the_arming(self) -> None:
        """The calm doctrine starts at the render: a broken template
        leaves the arming intact (no row, no crash)."""
        user = _user("p336-a6-totp-render@example.com")
        secret = mfa_service.begin_enrollment(user, _PW)["secret"]
        import pyotp

        with mock.patch.object(
            security_notification, "render_to_string", side_effect=RuntimeError("tpl")
        ):
            codes = list(
                mfa_service.confirm_enrollment(
                    user, pyotp.TOTP(secret).now(), _PW
                )["recovery_codes"]
            )
        assert len(codes) == 8
        assert TotpDevice.objects.get(user=user).confirmed_at is not None
        assert _rows(user, EmailOutbox.KIND_MFA_ENABLED) == []

    def test_a_rolled_back_arming_sends_no_notice(self) -> None:
        """The MFA_ENABLED audit row cannot land → the arming rolls back
        (P184) and NO enabled notice exists (no phantom confirmation)."""
        user = _user("p336-a6-totp-rollback@example.com")
        secret = mfa_service.begin_enrollment(user, _PW)["secret"]
        import pyotp

        with (
            mock.patch.object(
                AuditEventLog, "emit", side_effect=_fault_for("MFA_ENABLED")
            ),
            pytest.raises(RuntimeError, match="append_event down"),
        ):
            mfa_service.confirm_enrollment(user, pyotp.TOTP(secret).now(), _PW)
        assert TotpDevice.objects.get(user=user).confirmed_at is None
        assert _rows(user, EmailOutbox.KIND_MFA_ENABLED) == []

    def test_the_notice_sits_after_the_atomic_tail(self) -> None:
        """The placement pin: the notice is called AFTER confirm_enrollment's
        atomic block — the notify_mfa_disabled shape (never inside the
        critical re-raise path)."""
        assert _notice_sits_after_the_atomic_block(
            mfa_service, "confirm_enrollment", "notify_mfa_enabled"
        )


# ---------------------------------------------------------------------------
# 3. the MFA_PASSKEY_ADDED notice (the passkey planting)
# ---------------------------------------------------------------------------


class TestThePasskeyAddedNotice:
    def test_finish_registration_queues_and_dispatches_the_notice(self) -> None:
        """The planted credential lands ONE ``MFA_PASSKEY_ADDED`` outbox row
        and the transport carries it."""
        user = _user("p336-a6-passkey@example.com")
        mail.outbox.clear()
        _register_passkey(user)
        rows = _rows(user, EmailOutbox.KIND_MFA_PASSKEY_ADDED)
        assert len(rows) == 1, "one passkey-added notice per planting"
        row = rows[0]
        assert row.recipient_email == user.email
        assert "passkey" in row.subject.lower()
        assert row.status == EmailOutbox.STATUS_SENT
        assert len(mail.outbox) == 1
        body = mail.outbox[0].body
        assert user.email in body
        assert "not you" in body.lower(), "the remedy arm names the intrusion case"
        assert "settings -> security" in body.lower()

    def test_the_body_is_truthful_for_a_totp_holder(self) -> None:
        """P337 (I1): the passkey is REGISTERED to the account — whether it
        can SIGN IN depends on the account's factor posture (the P336/A1
        precedence: a confirmed authenticator routes every sign-in through
        password + authenticator code first, and a passkey sign-in answers
        ``mfa_required``). The notice never promises an unconditional
        passkey sign-in; it names the authenticator caveat. The session
        line carries the honest scope too (I2: every session)."""
        user = _user("p337-i1-passkey@example.com")
        mail.outbox.clear()
        _register_passkey(user)
        body = mail.outbox[0].body.lower()
        assert "can now sign in to your account" not in body, (
            "no unconditional sign-in promise for a TOTP holder"
        )
        assert "authenticator" in body, "the caveat names the authenticator precedence"
        assert "registered" in body
        assert "every other session" not in body
        assert "every session" in body

    def test_a_transport_failure_never_fails_the_planting(self) -> None:
        """The calm doctrine: the transport raising never breaks the
        registration finish — the credential is planted, the row stays
        PENDING for the drain."""
        from apps.core.models import WebauthnCredential

        user = _user("p336-a6-passkey-calm@example.com")
        authenticator = SoftwareAuthenticator(
            rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
        )
        options = webauthn_service.begin_registration(user, _PW)["public_key"]
        assert isinstance(options, dict)
        payload = authenticator.registration_response(b64url_decode(str(options["challenge"])))
        mail.outbox.clear()
        with override_settings(
            EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
            EMAIL_HOST="localhost",
            EMAIL_PORT=0,
            EMAIL_TIMEOUT=0.01,
        ):
            webauthn_service.finish_registration(user, payload, _PW)
        assert WebauthnCredential.objects.filter(user=user, revoked_at=None).count() == 1
        rows = _rows(user, EmailOutbox.KIND_MFA_PASSKEY_ADDED)
        assert len(rows) == 1, "the durable row is the retry evidence"
        assert rows[0].status == EmailOutbox.STATUS_PENDING

    def test_a_render_failure_never_fails_the_planting(self) -> None:
        """A broken template leaves the planted passkey intact (no row)."""
        from apps.core.models import WebauthnCredential

        user = _user("p336-a6-passkey-render@example.com")
        with mock.patch.object(
            security_notification, "render_to_string", side_effect=RuntimeError("tpl")
        ):
            _register_passkey(user)
        assert WebauthnCredential.objects.filter(user=user, revoked_at=None).count() == 1
        assert _rows(user, EmailOutbox.KIND_MFA_PASSKEY_ADDED) == []

    def test_a_rolled_back_planting_sends_no_notice(self) -> None:
        """The MFA_PASSKEY_ADDED audit row cannot land → the planting rolls
        back (P184) and NO passkey-added notice exists."""
        from apps.core.models import WebauthnCredential

        user = _user("p336-a6-passkey-rollback@example.com")
        authenticator = SoftwareAuthenticator(
            rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
        )
        options = webauthn_service.begin_registration(user, _PW)["public_key"]
        assert isinstance(options, dict)
        payload = authenticator.registration_response(b64url_decode(str(options["challenge"])))
        with (
            mock.patch.object(
                AuditEventLog, "emit", side_effect=_fault_for("MFA_PASSKEY_ADDED")
            ),
            pytest.raises(RuntimeError, match="append_event down"),
        ):
            webauthn_service.finish_registration(user, payload, _PW)
        assert not WebauthnCredential.objects.filter(user=user).exists()
        assert _rows(user, EmailOutbox.KIND_MFA_PASSKEY_ADDED) == []

    def test_the_notice_sits_after_the_atomic_block(self) -> None:
        """The placement pin: the notice is called AFTER finish_registration's
        atomic block — never inside the critical re-raise path."""
        assert _notice_sits_after_the_atomic_block(
            webauthn_service, "finish_registration", "notify_passkey_added"
        )
