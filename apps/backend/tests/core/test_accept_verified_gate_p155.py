"""P155 — the P87-accept verification gate (the register's item 8).

The register's reasoning (the P154 claim gate's template, validated at
source at ``ac594185``): ``accept_membership`` gates only the actor's
IDENTITY (``membership.user_id != user.id`` → PermissionDenied);
``email_verified_at`` was never consulted on this seam. The hole: the
invitation was addressed to an EMAIL — the P89 claim path at least
demands the emailed token; the accept path demanded nothing but the
account. A registrant who controls neither the mailbox nor a verified
stamp could accept a membership meant for the email's real owner.

The P154 gate closed the claim seam and the GST-filing role grant;
this rider closes the loop at the LAST unverified-identity binding
seam — the accept write. The fix (the claim gate's exact copy class):

- after the identity check, before the accept write, an UNVERIFIED
  accepter is refused with the typed ``email_not_verified`` whose
  message carries the verify remedy (the POST /auth/verify-email/
  resend + the emailed link);
- the membership is NOT consumed (stays pending — the same
  non-destructive refusal the claim gate lands);
- the already-accepted idempotence path is UNAFFECTED (the early
  return precedes the gate — a member accepted under the old rules
  keeps their idempotent re-accept);
- a VERIFIED accepter passes (zero regression).
"""

from __future__ import annotations

import uuid

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import Organisation, Role, UserOrganisation
from apps.core.services import membership_service
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _user(email: str, *, verified: bool = False):
    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P155 {email}",
        is_active=True,
        email_verified_at=timezone.now() if verified else None,
    )
    user.set_password("testpassword123")
    user.save()
    return user


@pytest.fixture
def org(test_user):
    """The org under test — test_user is its accepted Owner."""
    organisation = Organisation.objects.create(
        id=uuid.uuid4(),
        name="P155 Accept Gate Org",
        legal_name="P155 Accept Gate Org Pte Ltd",
        uen="P155ACCEPT",
        entity_type="PRIVATE_LIMITED",
        gst_registered=False,
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    real_owner_role = Role.objects.create(
        org=organisation,
        name="Owner",
        description="Full access",
        can_manage_users=True,
        is_system=True,
    )
    UserOrganisation.objects.create(
        user=test_user,
        org=organisation,
        role=real_owner_role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return organisation


@pytest.fixture
def member_role(org):
    return Role.objects.create(
        org=org,
        name="Member",
        description="P155 test role",
        can_manage_users=False,
        can_create_invoices=True,
    )


def _pending(org, user, role, invited_by):
    return UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        invited_at=timezone.now(),
        accepted_at=None,
        invited_by=invited_by.id,
    )


class TestTheAcceptGate:
    def test_an_unverified_accepter_is_refused_and_the_membership_stays_pending(
        self, org, test_user, member_role
    ):
        invitee = _user("p155-unverified@example.com", verified=False)
        pending = _pending(org, invitee, member_role, test_user)

        with pytest.raises(ValidationError) as excinfo:
            membership_service.accept_membership(membership=pending, user=invitee)

        assert excinfo.value.code == "email_not_verified"
        # the message carries the verify remedy
        assert "verify" in excinfo.value.message.lower()
        assert "verify-email" in excinfo.value.message

        # the membership is NOT consumed — the non-destructive refusal
        pending.refresh_from_db()
        assert pending.accepted_at is None

    def test_verify_then_accept_passes_the_idempotent_journey(
        self, org, test_user, member_role
    ):
        """The refusal is the remedy's signpost: once the stamp lands,
        the SAME pending membership accepts cleanly (the journey the
        register's reasoning names)."""
        invitee = _user("p155-verify-then-accept@example.com", verified=False)
        pending = _pending(org, invitee, member_role, test_user)

        with pytest.raises(ValidationError):
            membership_service.accept_membership(membership=pending, user=invitee)

        # the emailed link lands the stamp...
        invitee.email_verified_at = timezone.now()
        invitee.save(update_fields=["email_verified_at", "updated_at"])

        accepted = membership_service.accept_membership(membership=pending, user=invitee)
        assert accepted.accepted_at is not None

        # ...and the re-accept stays idempotent (the early return)
        again = membership_service.accept_membership(membership=pending, user=invitee)
        assert again.accepted_at == accepted.accepted_at

    def test_a_verified_accepter_passes_zero_regression(
        self, org, test_user, member_role
    ):
        invitee = _user("p155-verified@example.com", verified=True)
        pending = _pending(org, invitee, member_role, test_user)

        accepted = membership_service.accept_membership(membership=pending, user=invitee)
        assert accepted.accepted_at is not None

    def test_the_already_accepted_idempotence_precedes_the_gate(
        self, org, test_user, member_role
    ):
        """An UNVERIFIED user re-accepting an ALREADY-ACCEPTED membership
        is idempotent (the early return precedes the gate — members
        accepted under the old rules keep their idempotence)."""
        invitee = _user("p155-already@example.com", verified=False)
        already = _pending(org, invitee, member_role, test_user)
        already.accepted_at = timezone.now()
        already.save(update_fields=["accepted_at", "updated_at"])

        result = membership_service.accept_membership(membership=already, user=invitee)
        assert result.accepted_at == already.accepted_at  # unchanged

    def test_the_identity_check_still_fires_first(
        self, org, test_user, member_role
    ):
        """The P87 identity guard is UNCHANGED (the order pin: identity
        before verification — a stranger never reaches the gate)."""
        from common.exceptions import PermissionDenied

        invitee = _user("p155-real-invitee@example.com", verified=True)
        pending = _pending(org, invitee, member_role, test_user)
        stranger = _user("p155-stranger@example.com", verified=True)

        with pytest.raises(PermissionDenied):
            membership_service.accept_membership(membership=pending, user=stranger)


class TestTheEndpointShape:
    def _client(self, user) -> APIClient:
        client = APIClient()
        refresh = RefreshToken.for_user(user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
        return client

    def test_the_refusal_body_carries_the_typed_code(
        self, org, test_user, member_role
    ):
        invitee = _user("p155-endpoint@example.com", verified=False)
        pending = _pending(org, invitee, member_role, test_user)

        response = self._client(invitee).post(
            f"/api/v1/auth/invitations/{pending.id}/accept/", format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.content
        assert response.data["error"]["code"] == "email_not_verified"
        assert "verify-email" in response.data["error"]["message"]

        # the membership stays pending through the API too
        pending.refresh_from_db()
        assert pending.accepted_at is None
