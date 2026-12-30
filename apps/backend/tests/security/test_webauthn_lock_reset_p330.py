"""P330 / Wave D3 — the passkey lock clears with the account lock (the
2026-12-29 audit report 4's M-01, validated at source).

The defect: five correct-password logins that skip the passkey ceremony
lock the WHOLE live credential set (15 min → 1 h → 24 h, repeating —
the P198 probe ladder). The password reset, the password change and the
admin unlock each cleared the AppUser's account lock
(``failed_login_attempts``/``locked_until``) but never the credential
set's ladder — a passkey-only account (which carries no recovery codes)
could be denied sign-in indefinitely by anyone holding the password,
with no operator recourse.

The fix: the three seams call ``_reset_live_set_ladder`` (the successful
assertion's own reset) — the operator unlock and the proven password
change are the legitimate exits.
"""

from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta
from uuid import uuid4

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import (
    AppUser,
    Organisation,
    PasswordResetToken,
    Role,
    UserOrganisation,
    WebauthnCredential,
)
from apps.core.services import auth_service, webauthn_service

pytestmark = pytest.mark.django_db


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P330 {email}", is_active=True,
    )
    user.set_password("P330-pass-before")
    user.save()
    return user


def _locked_passkey(user: AppUser, tag: str) -> WebauthnCredential:
    """A live credential inside a lock window (the probe ladder's rung)."""
    return WebauthnCredential.objects.create(
        user=user,
        credential_id=f"p330-{tag}",
        public_key="k",
        sign_count=0,
        lock_count=1,
        failed_attempts=int(webauthn_service._PROBE_LOCKOUT_THRESHOLD),  # type: ignore[attr-defined]  # noqa: SLF001 — the P202 precedent row reads the same ladder constant
        locked_until=dj_tz.now() + timedelta(minutes=30),
    )


def _assert_ladder_cleared(user: AppUser, tag: str) -> None:
    fresh = WebauthnCredential.objects.get(user=user, credential_id=f"p330-{tag}")
    assert fresh.locked_until is None, "the passkey lock clears with the account lock"
    assert fresh.failed_attempts == 0 and fresh.lock_count == 0


def _member_org(admin: AppUser, member: AppUser) -> Organisation:
    org = Organisation.objects.create(
        name=f"P330 Org {uuid4().hex[:6]}", entity_type="PRIVATE_LIMITED", base_currency="SGD",
    )
    role = Role.objects.create(
        org=org, name="P330 Admin", description="p330", can_manage_users=True,
    )
    UserOrganisation.objects.create(
        user=admin, org=org, role=role, is_default=True,
        invited_at=dj_tz.now(), accepted_at=dj_tz.now(),
    )
    member_role = Role.objects.create(org=org, name="P330 Member", description="p330")
    UserOrganisation.objects.create(
        user=member, org=org, role=member_role, is_default=False,
        invited_at=dj_tz.now(), accepted_at=dj_tz.now(),
    )
    return org


class TestThePasskeyLockClearsWithTheAccountLockP330:
    def test_d3a_the_admin_unlock_clears_the_passkey_ladder(self) -> None:
        admin = _user("p330-admin@ledgersg.example.sg")
        member = _user("p330-member@ledgersg.example.sg")
        org = _member_org(admin, member)
        member.failed_login_attempts = 3
        member.locked_until = dj_tz.now() + timedelta(minutes=10)
        member.save(update_fields=["failed_login_attempts", "locked_until"])
        _locked_passkey(member, "unlock")

        auth_service.unlock_member_account(
            str(org.id), str(UserOrganisation.objects.get(user=member).id), admin
        )
        _assert_ladder_cleared(member, "unlock")

    def test_d3b_the_password_change_clears_the_passkey_ladder(self) -> None:
        user = _user("p330-change@ledgersg.example.sg")
        _locked_passkey(user, "change")

        auth_service.change_password(user, "P330-pass-before", "P330-pass-after!")
        _assert_ladder_cleared(user, "change")

    def test_d3c_the_password_reset_confirmation_clears_the_passkey_ladder(self) -> None:
        user = _user("p330-reset@ledgersg.example.sg")
        _locked_passkey(user, "reset")
        raw = secrets.token_urlsafe(32)
        PasswordResetToken.objects.create(
            user=user,
            token_hash=hashlib.sha256(raw.encode("ascii")).hexdigest(),
            expires_at=dj_tz.now() + timedelta(minutes=30),
        )

        auth_service.confirm_password_reset(raw, "P330-pass-after!")
        _assert_ladder_cleared(user, "reset")

    def test_d3d_the_revoked_credential_is_untouched(self) -> None:
        """The control: a revoked credential is outside the live set —
        the reset never re-animates it."""
        user = _user("p330-revoked@ledgersg.example.sg")
        _locked_passkey(user, "revoked")
        WebauthnCredential.objects.filter(user=user, credential_id="p330-revoked").update(
            revoked_at=dj_tz.now()
        )
        auth_service.change_password(user, "P330-pass-before", "P330-pass-after!")
        fresh = WebauthnCredential.objects.get(user=user, credential_id="p330-revoked")
        assert fresh.locked_until is not None and fresh.revoked_at is not None
