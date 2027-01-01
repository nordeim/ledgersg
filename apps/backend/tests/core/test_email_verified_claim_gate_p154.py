"""P154/CORE — the email-verification claim gate (audit 2's M-03).

The 2026-12-09 independent audit report 2 (finding M-03, Medium,
Reasoned): the email-token invitation claim binds the token (proof the
email was received) AND the authenticated user's email match — but
registration itself carries no email verification, so the identity
binding rests on an UNVERIFIED identifier. The verification machinery
exists (``auth_service.request_email_verification`` /
``confirm_email_verification`` stamp ``core.app_user.email_verified_at``)
— nothing consumes it as a gate.

The audit's own remedy: "gate invitation claim (and GST-filing role
grants) on ``email_verified_at``; keep the token+email dual requirement."

This suite pins both gates (the service seam, the P89/P139 test
precedents' fixture shapes):

- the claim: an UNVERIFIED claimer is refused with the typed
  ``email_not_verified`` (the message carries the verify remedy);
  a VERIFIED claimer still claims (zero regression);
- the role grant: an UNVERIFIED member granted a ``can_file_gst``
  role is refused with the same typed code; a NON-filing role to an
  unverified member still passes (the scope pin — only the statutory
  filing surface is gated); a verified member's filing-role grant
  passes;
- the endpoint shape: the claim view's refusal body carries the code.
"""

from __future__ import annotations

import re
import uuid

import pytest
from django.utils import timezone

from tests.conftest import mint_refresh

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str, *, verified: bool = False):
    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P154 {email}",
        is_active=True,
        email_verified_at=timezone.now() if verified else None,
    )
    user.set_password("testpassword123")
    user.save()
    return user


@pytest.fixture
def org(test_user):
    """The org under test — test_user is its accepted Owner."""
    from apps.core.models import Organisation, Role, UserOrganisation

    organisation = Organisation.objects.create(
        id=uuid.uuid4(),
        name="P154 Claim Gate Org",
        legal_name="P154 Claim Gate Org Pte Ltd",
        uen="P154CLAIMGATE",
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


@pytest.fixture
def member_role(org):
    from apps.core.models import Role

    return Role.objects.create(
        org=org,
        name="Bookkeeper",
        description="P154 test role",
        can_manage_users=False,
        can_create_invoices=True,
    )


@pytest.fixture
def filer_role(org):
    from apps.core.models import Role

    return Role.objects.create(
        org=org,
        name="GST Filer",
        description="P154 filing-capable role",
        can_file_gst=True,
    )


def _token_from_outbox(email: str) -> str:
    """The raw claim token, parsed from the DELIVERED email (the locmem
    outbox under pytest — the P89 delivery-channel pattern)."""
    from django.core.mail import outbox

    match = None
    for message in outbox:
        if email in message.to:
            match = re.search(r"token=([A-Za-z0-9_\-]{20,})", message.body)
            break
    assert match, f"no delivered invitation email for {email} in the outbox"
    return match.group(1)


def _invite(org, inviter, email, role_id):
    from apps.core.services import email_invitation_service

    return email_invitation_service.invite_unregistered(
        org=org, invited_by=inviter, email=email, role_id=role_id
    )


# ---------------------------------------------------------------------------
# 1. the claim gate
# ---------------------------------------------------------------------------


class TestTheClaimGate:
    def test_an_unverified_claimer_is_refused(self, org, test_user, member_role):
        from apps.core.services import email_invitation_service
        from common.exceptions import ValidationError

        _invite(org, test_user, "unverified-claimer@example.com", member_role.id)
        token = _token_from_outbox("unverified-claimer@example.com")
        claimer = _user("unverified-claimer@example.com")  # never verified

        with pytest.raises(ValidationError) as exc:
            email_invitation_service.claim(token=token, user=claimer)
        assert exc.value.code == "email_not_verified", (
            "the typed refusal for the unverified identifier"
        )
        assert "verify" in exc.value.message.lower(), (
            "the refusal carries the verify remedy"
        )

    def test_a_verified_claimer_claims(self, org, test_user, member_role):
        from apps.core.models import UserOrganisation
        from apps.core.services import email_invitation_service

        _invite(org, test_user, "verified-claimer@example.com", member_role.id)
        token = _token_from_outbox("verified-claimer@example.com")
        claimer = _user("verified-claimer@example.com", verified=True)

        membership = email_invitation_service.claim(token=token, user=claimer)
        assert membership.org_id == org.id
        assert UserOrganisation.objects.filter(user=claimer, org=org).exists()

    def test_the_refusal_leaves_no_membership_behind(self, org, test_user, member_role):
        """The gate fires BEFORE the membership create — no partial state."""
        from apps.core.models import UserOrganisation
        from apps.core.services import email_invitation_service
        from common.exceptions import ValidationError

        _invite(org, test_user, "leftover@example.com", member_role.id)
        token = _token_from_outbox("leftover@example.com")
        claimer = _user("leftover@example.com")

        with pytest.raises(ValidationError):
            email_invitation_service.claim(token=token, user=claimer)
        assert not UserOrganisation.objects.filter(user=claimer, org=org).exists()

    def test_the_token_and_email_dual_requirement_unchanged(
        self, org, test_user, member_role
    ):
        """The audit's 'keep' clause: the email-mismatch guard still fires
        for a VERIFIED user with a foreign token (the dual binding)."""
        from apps.core.services import email_invitation_service
        from common.exceptions import PermissionDenied

        _invite(org, test_user, "dual@example.com", member_role.id)
        token = _token_from_outbox("dual@example.com")
        other_verified = _user("other-verified@example.com", verified=True)

        with pytest.raises(PermissionDenied):
            email_invitation_service.claim(token=token, user=other_verified)


# ---------------------------------------------------------------------------
# 2. the role-grant gate
# ---------------------------------------------------------------------------


class TestTheRoleGrantGate:
    def _accepted_member(self, org, user, role, inviter):
        from apps.core.models import UserOrganisation

        return UserOrganisation.objects.create(
            user=user,
            org=org,
            role=role,
            is_default=False,
            invited_by=inviter.id,
            invited_at=timezone.now(),
            accepted_at=timezone.now(),
        )

    def _role(self, org, name, **flags):
        from apps.core.models import Role

        return Role.objects.create(
            org=org, name=name, description="P154 test role", **flags
        )

    def test_a_filing_role_grant_to_an_unverified_member_is_refused(
        self, org, test_user, filer_role
    ):
        from apps.core.services import membership_service
        from common.exceptions import ValidationError

        member_user = _user("p154-unverified-filer@example.com")
        # the P139 privileged gate (can_file_gst is one of the seven flags)
        # passes FIRST — the second factor is present; the P154 gate is
        # the refusing seam (the composition, the P139 test's own posture)
        _enroll_totp(member_user)
        staff = self._role(org, "P154 Staff")
        member = self._accepted_member(org, member_user, staff, test_user)

        with pytest.raises(ValidationError) as exc:
            membership_service.change_member_role(
                org=org, membership=member, new_role_id=filer_role.id,
            actor=None,
            )
        assert exc.value.code == "email_not_verified", (
            "the typed refusal for the unverified filing-capable grant"
        )

    def test_a_non_filing_grant_to_an_unverified_member_passes(
        self, org, test_user
    ):
        """The scope pin: only the statutory filing surface is gated —
        the Accountant-tier grant is untouched (the P139 zero-regression
        posture)."""
        from apps.core.services import membership_service

        member_user = _user("p154-plain@example.com")
        staff = self._role(org, "P154 Staff P")
        member = self._accepted_member(org, member_user, staff, test_user)
        accountant = self._role(org, "P154 Accountant P")

        updated = membership_service.change_member_role(
            org=org, membership=member, new_role_id=accountant.id,
        actor=None,
        )
        assert updated.role_id == accountant.id

    def test_a_filing_grant_to_a_verified_member_passes(self, org, test_user, filer_role):
        from apps.core.services import membership_service

        member_user = _user("p154-verified-filer@example.com", verified=True)
        _enroll_totp(member_user)  # the P139 privileged-MFA gate needs the second factor
        staff = self._role(org, "P154 Staff V")
        member = self._accepted_member(org, member_user, staff, test_user)

        updated = membership_service.change_member_role(
            org=org, membership=member, new_role_id=filer_role.id,
        actor=None,
        )
        assert updated.role_id == filer_role.id


# ---------------------------------------------------------------------------
# 3. the endpoint shape
# ---------------------------------------------------------------------------


def _enroll_totp(user):
    """The P136 enrollment through the service seam (the P139 helper's
    own shape) — the privileged-MFA gate's second factor."""
    import pyotp

    from apps.core.services import mfa_service

    secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
    mfa_service.confirm_enrollment(user, pyotp.TOTP(secret).now(), "testpassword123")
    return secret


class TestTheEndpointShape:
    def test_the_claim_view_refusal_body_carries_the_code(
        self, org, test_user, member_role
    ):
        """The claim endpoint (POST /auth/email-invitations/claim/) answers
        the typed 400 whose body carries email_not_verified — the API
        guide's documented refusal shape (the P89 endpoint test's own
        APIClient + Bearer pattern)."""
        from rest_framework import status
        from rest_framework.test import APIClient

        from apps.core.services import email_invitation_service

        email = f"p154-claim-{uuid.uuid4().hex[:8]}@example.com"
        email_invitation_service.invite_unregistered(
            org=org, invited_by=test_user, email=email, role_id=member_role.id
        )
        token = _token_from_outbox(email)
        claimer = _user(email)  # never verified

        client = APIClient()
        refresh = mint_refresh(claimer)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
        r = client.post(
            "/api/v1/auth/email-invitations/claim/",
            {"token": token},
            format="json",
        )
        assert r.status_code == status.HTTP_400_BAD_REQUEST, r.content
        assert r.json()["error"]["code"] == "email_not_verified"
