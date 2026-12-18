"""P243 — the ADR-9 family (the auth-edge hardening): reports
``_18_3#M10`` and ``_18_5#M13`` (``docs/Independent_Code_Review_Audit_Report_2026-12-18_{3,5}.md``).

The pre-fix posture (validated at source):

1. ``confirm_email_verification`` consumes the token with the
   check-then-set shape (the plain read → ``row.save()`` inside the
   atomic block) — the exact class ``confirm_password_reset``'s P145
   conditional UPDATE closed for the reset tokens: two concurrent
   verification clicks can both pass the stale ``used_at`` check.
2. ``unlock_member_account`` emits ``ACCOUNT_UNLOCKED`` with
   ``critical=False`` (best-effort) — an audit-emission failure
   silently leaves an admin unlock without its security evidence,
   against the P184 criticality doctrine (the four MFA lifecycle
   emissions ride ``critical=True`` inside their atomic blocks).

The fix (ADR-P243 §ADR-9): the conditional consume
(``used_at__isnull=True`` + the rowcount single-use proof) and the
critical emission (an unlock that cannot write its evidence rolls
back).
"""

from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, EmailVerificationToken, Role, UserOrganisation
from apps.core.models import Organisation
from apps.core.services import auth_service
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

AUTH_SERVICE = (
    Path(__file__).resolve().parents[2]
    / "apps" / "core" / "services" / "auth_service.py"
)


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P243 {email}",
        is_active=True,
    )
    user.set_password("P243-edges-pass")
    user.save()
    return user


def _mint_verification_token(user: AppUser) -> str:
    raw = secrets.token_urlsafe(32)
    EmailVerificationToken.objects.create(
        user=user,
        token_hash=hashlib.sha256(raw.encode("ascii")).hexdigest(),
        expires_at=dj_tz.now() + timedelta(hours=24),
    )
    return raw


def _member_org(admin: AppUser, member: AppUser) -> Organisation:
    org = Organisation.objects.create(
        name=f"P243 Edges Org {uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED", base_currency="SGD",
    )
    role = Role.objects.create(
        org=org, name="P243 Admin", description="p243", can_manage_users=True,
    )
    UserOrganisation.objects.create(
        user=admin, org=org, role=role, is_default=True,
        invited_at=dj_tz.now(), accepted_at=dj_tz.now(),
    )
    member_role = Role.objects.create(
        org=org, name="P243 Member", description="p243",
    )
    UserOrganisation.objects.create(
        user=member, org=org, role=member_role, is_default=False,
        invited_at=dj_tz.now(), accepted_at=dj_tz.now(),
    )
    return org


class TestTheVerificationConsumeP243:
    def test_h1_the_consume_is_a_conditional_update(self) -> None:
        """The P145 static source gate, mirrored: the consume inside
        ``confirm_email_verification``'s atomic is the CONDITIONAL
        UPDATE (rowcount-checked) — the check-then-set window closes.
        RED on the unfixed tree (the plain read/save shape)."""
        source = AUTH_SERVICE.read_text(encoding="utf-8")
        fn = source.split("def confirm_email_verification", 1)[1]
        body = fn.split("\ndef ", 1)[0]
        assert ".filter(" in body and "used_at__isnull=True" in body, (
            "the consume must be the conditional UPDATE "
            "(used_at__isnull=True + rowcount)"
        )
        assert "if consumed != 1" in body or "consumed = (" in body, (
            "the rowcount is the single-use proof (the P145 shape)"
        )

    def test_h1b_the_double_consume_answers_token_used(self) -> None:
        """The behavior row: the second consume of one token answers
        the typed ``token_used`` (the single-use contract)."""
        user = _user("p243-h1b@ledgersg.example.sg")
        raw = _mint_verification_token(user)
        auth_service.confirm_email_verification(raw)
        with pytest.raises(ValidationError) as raised:
            auth_service.confirm_email_verification(raw)
        assert raised.value.code == "token_used"

    def test_h2_the_unlock_audit_is_critical(self) -> None:
        """The criticality row: an ``ACCOUNT_UNLOCKED`` emission
        failure rolls the unlock back (``critical=True`` — an unlock
        without its security evidence never persists). RED on the
        unfixed tree (best-effort: the unlock lands, the emission
        failure is swallowed)."""
        from unittest.mock import patch

        admin = _user("p243-h2-admin@ledgersg.example.sg")
        member = _user("p243-h2-member@ledgersg.example.sg")
        _member_org(admin, member)
        member.failed_login_attempts = 3
        member.locked_until = dj_tz.now() + timedelta(minutes=10)
        member.save(update_fields=["failed_login_attempts", "locked_until"])
        with patch.object(
            auth_service, "_emit_account_audit", side_effect=RuntimeError(
                "audit emission failed"
            )
        ):
            org_id = UserOrganisation.objects.get(user=member).org_id
            with pytest.raises(RuntimeError):
                auth_service.unlock_member_account(
                    str(org_id),
                    str(UserOrganisation.objects.get(user=member).id),
                    admin,
                )
        member.refresh_from_db()
        assert member.locked_until is not None, (
            "the unlock that could not write its critical audit row "
            "must roll back — the P184 doctrine"
        )

    def test_h3_the_happy_path_control(self) -> None:
        """The control: the ordinary unlock lands + its audit row
        lands (byte-unchanged)."""
        admin = _user("p243-h3-admin@ledgersg.example.sg")
        member = _user("p243-h3-member@ledgersg.example.sg")
        org = _member_org(admin, member)
        member.failed_login_attempts = 3
        member.locked_until = dj_tz.now() + timedelta(minutes=10)
        member.save(update_fields=["failed_login_attempts", "locked_until"])
        result = auth_service.unlock_member_account(
            str(org.id),
            str(UserOrganisation.objects.get(user=member).id),
            admin,
        )
        assert result["user_locked"] is False
        member.refresh_from_db()
        assert member.locked_until is None
