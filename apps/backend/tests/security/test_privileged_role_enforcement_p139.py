"""P139 — the mandatory-privileged-role enforcement (H-02's "for
approvers/admins" half).

The audit's finding (report 2, H-02, High) names the privileged
roles explicitly: "one phished password yields full
filing/payment/export control; **weakens the PDPA s24
reasonable-protection story for privileged roles**" — the fix list's
own wording is "WebAuthn **for approvers/admins**". The P136 TOTP
and the P138 step-up made the second factor opt-in and the window
user-scoped (zero regression, pinned); THIS leg closes the loop for
the privileged class: a member being escalated into a privileged
role (the seven control flags — manage-org / manage-users / approve
/ void / file / banking / export) must ALREADY carry a confirmed
second factor (TOTP or passkey) — the typed ``privileged_mfa_required``.

The design doctrine (the plan's §B): the gate is at the
**escalation seam** (``change_member_role``) — the invitation
bootstrap is deliberately grandfathered (a brand-new user cannot
have a second factor yet; the escalation seam is where the doctrine
bites), and existing holders are untouched at login (no forced
re-enrollment — the standing e2e contract holds, pinned by the
non-privileged zero-regression test).

The contract this file pins (RED first, then GREEN):

- **The gate**: change_member_role(org, member, privileged_role)
  for a member with NO confirmed second factor → the typed
  ``privileged_mfa_required`` refusal; the same grant with a
  TOTP-enabled member proceeds; with a passkey-enabled member
  proceeds.
- **The flag set**: Role.is_privileged — the seven control flags
  (can_manage_org / can_manage_users / can_approve_invoices /
  can_void_invoices / can_file_gst / can_manage_banking /
  can_export_data); the creation-tier flags (create-invoices /
  create-journals / view-reports / view-pii) are NOT privileged.
- **The non-privileged zero regression**: a plain role grant
  (the Accountant shape) is untouched by the gate.
- **The actor's own gate still fires first**: an MFA-enabled actor
  without a fresh window gets the P137 typed 403 before the target
  gate is even consulted (the composition, not the replacement).
- **The source pin**: the gate lives in membership_service's
  change_member_role with the typed code.
"""

from __future__ import annotations

import uuid
from pathlib import Path

import pytest
from django.utils import timezone

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"
MEMBERSHIP_FILE = Path(__file__).resolve().parents[2] / "apps/core/services/membership_service.py"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str):
    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P139 {email}",
        is_active=True,
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _role(org, name: str, **flags):
    from apps.core.models import Role

    defaults: dict[str, bool] = {
        "can_create_invoices": True,
        "can_view_reports": True,
    }
    defaults.update(flags)
    return Role.objects.create(
        org=org,
        name=name,
        description=f"P139 {name}",
        **defaults,
    )


def _accepted_member(org, user, role, owner):
    from apps.core.models import UserOrganisation

    return UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )


def _enroll_totp(user):
    """The P136 enrollment through the service seam."""
    import pyotp

    from apps.core.services import mfa_service

    secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
    mfa_service.confirm_enrollment(user, pyotp.TOTP(secret).now(), "testpassword123")
    return secret


def _enroll_passkey(user):
    """The P139 passkey enrollment through the service seam."""
    from apps.core.services import webauthn_service
    from tests.security.software_authenticator import (
        SoftwareAuthenticator,
        b64url_decode,
    )

    authenticator = SoftwareAuthenticator(
        rp_id="localhost", origin="http://localhost:3000", user_id=user.id.bytes
    )
    begin = webauthn_service.begin_registration(user, "testpassword123")
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.registration_response(challenge)
    webauthn_service.finish_registration(user, payload, "testpassword123")


# ---------------------------------------------------------------------------
# the org substrate (test_user is the accepted Owner — non-MFA)
# ---------------------------------------------------------------------------


@pytest.fixture
def org(test_user):
    from apps.core.models import Organisation, Role, UserOrganisation

    organisation = Organisation.objects.create(
        id=uuid.uuid4(),
        name="P139 Enforcement Org",
        legal_name="P139 Enforcement Org Pte Ltd",
        uen="P139ENFORCE",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    owner_role = Role.objects.create(
        org=organisation,
        name="Owner",
        description="Full access",
        can_manage_org=True,
        can_manage_users=True,
        is_system=True,
    )
    UserOrganisation.objects.create(
        user=test_user,
        org=organisation,
        role=owner_role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return organisation


# ---------------------------------------------------------------------------
# 1. the is_privileged flag set
# ---------------------------------------------------------------------------


class TestTheFlagSet:
    @pytest.mark.parametrize(
        "flag",
        [
            "can_manage_org",
            "can_manage_users",
            "can_approve_invoices",
            "can_void_invoices",
            "can_file_gst",
            "can_manage_banking",
            "can_export_data",
        ],
    )
    def test_each_control_flag_is_privileged(self, org, flag):
        assert _role(org, f"P139 {flag}", **{flag: True}).is_privileged, (
            f"{flag} is a control flag — the privileged class"
        )

    def test_the_creation_tier_is_not_privileged(self, org):
        role = _role(org, "P139 Accountant")
        assert not role.is_privileged, (
            "the creation tier (create/view only) is not the privileged class"
        )

    def test_a_journals_creator_is_not_privileged(self, org):
        role = _role(org, "P139 Bookkeeper", can_create_journals=True)
        assert not role.is_privileged


# ---------------------------------------------------------------------------
# 2. the gate (the escalation seam)
# ---------------------------------------------------------------------------


class TestTheGate:
    def test_the_privileged_grant_refuses_an_mfa_less_target(self, org, test_user):
        from apps.core.services import membership_service
        from common.exceptions import ValidationError

        member_user = _user("p139-target@example.com")
        member = _accepted_member(org, member_user, _role(org, "P139 Staff"), test_user)
        approver = _role(org, "P139 Approver", can_approve_invoices=True)
        with pytest.raises(ValidationError) as exc:
            membership_service.change_member_role(
                org=org, membership=member, new_role_id=approver.id,
            actor=None,
            )
        assert exc.value.code == "privileged_mfa_required", (
            "the typed refusal for the MFA-less privileged target"
        )
        assert "two-factor" in exc.value.message

    def test_a_totp_enabled_target_proceeds(self, org, test_user):
        from apps.core.services import membership_service

        member_user = _user("p139-totp@example.com")
        _enroll_totp(member_user)
        member = _accepted_member(org, member_user, _role(org, "P139 Staff T"), test_user)
        approver = _role(org, "P139 Approver T", can_approve_invoices=True)
        updated = membership_service.change_member_role(
            org=org, membership=member, new_role_id=approver.id,
        actor=None,
        )
        assert updated.role_id == approver.id

    def test_a_passkey_enabled_target_proceeds(self, org, test_user):
        from apps.core.services import membership_service

        member_user = _user("p139-passkey@example.com")
        _enroll_passkey(member_user)
        member = _accepted_member(org, member_user, _role(org, "P139 Staff W"), test_user)
        admin = _role(org, "P139 Admin W", can_manage_users=True)
        updated = membership_service.change_member_role(
            org=org, membership=member, new_role_id=admin.id,
        actor=None,
        )
        assert updated.role_id == admin.id

    def test_a_non_privileged_grant_is_untouched(self, org, test_user):
        """The zero-regression pin: the Accountant-tier grant needs no
        second factor (the standing e2e invitation contract)."""
        from apps.core.services import membership_service

        member_user = _user("p139-plain@example.com")
        member = _accepted_member(org, member_user, _role(org, "P139 Staff P"), test_user)
        accountant = _role(org, "P139 Accountant P")
        updated = membership_service.change_member_role(
            org=org, membership=member, new_role_id=accountant.id,
        actor=None,
        )
        assert updated.role_id == accountant.id

    def test_the_actors_own_step_up_gate_still_fires_first(self, org, test_user):
        """The composition (not the replacement): an MFA-enabled actor
        without a fresh window meets the P137 typed 403 BEFORE the
        target gate is consulted."""
        from apps.core.services import membership_service
        from common.exceptions import MfaStepUpRequired

        _enroll_totp(test_user)
        member_user = _user("p139-target2@example.com")
        member = _accepted_member(org, member_user, _role(org, "P139 Staff 2"), test_user)
        approver = _role(org, "P139 Approver 2", can_approve_invoices=True)
        from apps.core.models import UserOrganisation

        actor = UserOrganisation.objects.filter(org=org, user=test_user).first()
        with pytest.raises(MfaStepUpRequired):
            membership_service.change_member_role(
                org=org, membership=member, new_role_id=approver.id, actor=actor
            )


# ---------------------------------------------------------------------------
# 3. the source pin (the gate's own text)
# ---------------------------------------------------------------------------


class TestTheSourcePin:
    def test_the_gate_lives_in_change_member_role(self) -> None:
        text = MEMBERSHIP_FILE.read_text(encoding="utf-8")
        assert "privileged_mfa_required" in text, (
            "the typed code must live in the membership service"
        )
        assert "is_privileged" in text, "the gate rides the Role.is_privileged property"
