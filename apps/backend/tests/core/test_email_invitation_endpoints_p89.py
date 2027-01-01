"""P89/CORE — the email-token invitation endpoints.

The P87/P88 membership surface extended (the P89 register item):

- ``POST /api/v1/{org_id}/members/`` — the dispatch: an EXISTING user
  takes the P87 membership path byte-identical; an UNREGISTERED email
  takes the email-token path (201 with the discriminated payload — the
  raw token is delivered by email only, never in any response);
- ``GET /api/v1/{org_id}/members/`` — the roster envelope gains
  ``pending_invitations`` (the org's outstanding email invitations);
- ``DELETE /api/v1/{org_id}/members/invitations/{id}/`` — withdraw (the
  management gate, the typed guards);
- ``POST /api/v1/auth/email-invitations/claim/`` — the claimer's surface
  on the auth namespace (the P87 accept-surface constraint): the token +
  the email binding, creating the ACCEPTED membership through the P85
  invalidation seam.
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timedelta

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, EmailInvitation, Organisation, Role, UserOrganisation
from tests.conftest import mint_refresh

pytestmark = pytest.mark.django_db


OWNER = dict.fromkeys(
    (
        "can_manage_org",
        "can_manage_users",
        "can_manage_coa",
        "can_create_invoices",
        "can_approve_invoices",
        "can_void_invoices",
        "can_create_journals",
        "can_manage_banking",
        "can_file_gst",
        "can_view_reports",
        "can_export_data",
    ),
    True,
)

VIEWER_NO_MANAGE = {**dict.fromkeys(OWNER, False), "can_view_reports": True}


def _org(user, role_flags=OWNER, role_name="Owner"):
    org = Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P89 API Org {uuid.uuid4().hex[:6]}",
        legal_name="P89 API Org Pte Ltd",
        uen=f"P89API{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        is_active=True,
    )
    role = Role.objects.create(org=org, name=role_name, description="P89 API probe", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return org, role


def _client(user):
    client = APIClient()
    refresh = mint_refresh(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _user(email: str) -> AppUser:
    # P154 (audit 2's M-03): the claim gate requires the verified
    # stamp — these suites exercise the claim doctrine, the dedicated
    # P154 suite owns the verification doctrine (the P150 churn precedent).
    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name="P89 API User",
        is_active=True,
        # P340: the invite seam joined the step-up family — the actor carries
        # the suite's grandfather stamp (the conftest test_user posture).
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
        email_verified_at=timezone.now(),
    )


def _token_from_outbox(email: str) -> str:
    """The raw claim token from the DELIVERED email (the locmem outbox)."""
    from django.core.mail import outbox

    match = None
    for message in outbox:
        if email in message.to:
            match = re.search(r"token=([A-Za-z0-9_\-]{20,})", message.body)
            break
    assert match, f"no delivered invitation email for {email}"
    return match.group(1)


# ---------------------------------------------------------------------------
# the invite dispatch
# ---------------------------------------------------------------------------


class TestInviteDispatch:
    def test_existing_user_takes_the_p87_membership_path(self) -> None:
        admin = _user(f"p89-admin-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        invitee = _user("p89-existing@example.com")

        r = _client(admin).post(
            f"/api/v1/{org.id}/members/",
            {"email": invitee.email, "role_id": str(role.id)},
            format="json",
        )
        assert r.status_code == status.HTTP_201_CREATED, r.content
        body = r.json()
        # the P87 response shape, byte-identical (no kind discriminator)
        assert body["user_email"] == invitee.email
        assert body["accepted_at"] is None
        assert body["is_active"] is False
        assert UserOrganisation.objects.filter(user=invitee, org=org, role=role).exists()
        assert not EmailInvitation.objects.filter(org=org).exists()

    def test_unregistered_email_takes_the_email_token_path(self) -> None:
        admin = _user(f"p89-inviter-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)

        r = _client(admin).post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-newcomer@example.com", "role_id": str(role.id)},
            format="json",
        )
        assert r.status_code == status.HTTP_201_CREATED, r.content
        body = r.json()

        # the discriminated payload — the raw token NEVER appears
        assert body["kind"] == "email_invitation"
        assert body["email"] == "p89-newcomer@example.com"
        assert body["role"]["id"] == str(role.id)
        assert body["expires_at"] is not None
        assert "token" not in str(body).lower()

        invitation = EmailInvitation.objects.get(org=org)
        assert invitation.accepted_at is None
        # zero membership rows — the email-token path writes no memberships
        assert not UserOrganisation.objects.exclude(user=admin).filter(org=org).exists()

    def test_duplicate_outstanding_invitation_is_typed_409(self) -> None:
        admin = _user(f"p89-dupe-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        client = _client(admin)

        first = client.post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-dupe@example.com", "role_id": str(role.id)},
            format="json",
        )
        assert first.status_code == status.HTTP_201_CREATED

        second = client.post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-dupe@example.com", "role_id": str(role.id)},
            format="json",
        )
        assert second.status_code == status.HTTP_409_CONFLICT
        assert second.json()["error"]["code"] == "invitation_already_sent"

    def test_a_member_without_can_manage_users_is_403(self) -> None:
        admin = _user(f"p89-gate-{uuid.uuid4().hex[:8]}@example.com")
        org, _ = _org(admin)
        viewer_role = Role.objects.create(
            org=org, name="Viewer", description="P89", **VIEWER_NO_MANAGE
        )
        viewer = _user("p89-viewer@example.com")
        UserOrganisation.objects.create(
            user=viewer,
            org=org,
            role=viewer_role,
            is_default=False,
            invited_at=timezone.now(),
            accepted_at=timezone.now(),
        )

        r = _client(viewer).post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-anyone@example.com", "role_id": str(viewer_role.id)},
            format="json",
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# the roster envelope + the withdraw surface
# ---------------------------------------------------------------------------


class TestRosterEnvelopeAndWithdraw:
    def test_roster_envelope_lists_pending_invitations(self) -> None:
        admin = _user(f"p89-envelope-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        client = _client(admin)

        client.post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-envelope@example.com", "role_id": str(role.id)},
            format="json",
        )

        r = client.get(f"/api/v1/{org.id}/members/")
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        assert body["count"] == 1  # the owner membership only
        assert len(body["results"]) == 1
        pending = body["pending_invitations"]
        assert len(pending) == 1
        assert pending[0]["email"] == "p89-envelope@example.com"
        assert pending[0]["role"]["name"] == role.name
        assert pending[0]["expires_at"] is not None
        assert pending[0]["id"] is not None

    def test_withdraw_returns_204_and_revokes(self) -> None:
        admin = _user(f"p89-withdraw-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        client = _client(admin)

        client.post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-withdraw@example.com", "role_id": str(role.id)},
            format="json",
        )
        invitation = EmailInvitation.objects.get(org=org)

        r = client.delete(f"/api/v1/{org.id}/members/invitations/{invitation.id}/")
        assert r.status_code == status.HTTP_204_NO_CONTENT, r.content
        invitation.refresh_from_db()
        assert invitation.revoked_at is not None

        # the withdrawn invitation frees the pair for a fresh invite
        again = client.post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-withdraw@example.com", "role_id": str(role.id)},
            format="json",
        )
        assert again.status_code == status.HTTP_201_CREATED

    def test_withdraw_a_claimed_invitation_is_typed_404(self) -> None:
        admin = _user(f"p89-w404-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        client = _client(admin)

        client.post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-claimed@example.com", "role_id": str(role.id)},
            format="json",
        )
        invitation = EmailInvitation.objects.get(org=org)
        invitation.accepted_at = timezone.now()
        invitation.save(update_fields=["accepted_at", "updated_at"])

        r = client.delete(f"/api/v1/{org.id}/members/invitations/{invitation.id}/")
        assert r.status_code == status.HTTP_404_NOT_FOUND

    def test_withdraw_without_can_manage_users_is_403(self) -> None:
        admin = _user(f"p89-wgate-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        client = _client(admin)
        client.post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-wgate@example.com", "role_id": str(role.id)},
            format="json",
        )
        invitation = EmailInvitation.objects.get(org=org)

        viewer_role = Role.objects.create(
            org=org, name="Viewer", description="P89", **VIEWER_NO_MANAGE
        )
        viewer = _user("p89-wviewer@example.com")
        UserOrganisation.objects.create(
            user=viewer,
            org=org,
            role=viewer_role,
            is_default=False,
            invited_at=timezone.now(),
            accepted_at=timezone.now(),
        )

        r = _client(viewer).delete(f"/api/v1/{org.id}/members/invitations/{invitation.id}/")
        assert r.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# the claim surface (the auth namespace)
# ---------------------------------------------------------------------------


class TestClaimEndpoint:
    def test_the_full_round_trip_invite_email_register_claim_gate(self) -> None:
        from common.membership_cache import verify_membership

        admin = _user(f"p89-claim-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        client = _client(admin)

        invite = client.post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-claimer@example.com", "role_id": str(role.id)},
            format="json",
        )
        assert invite.status_code == status.HTTP_201_CREATED
        token = _token_from_outbox("p89-claimer@example.com")

        # the recipient registers (the pre-link journey) and claims
        claimer = _user("p89-claimer@example.com")
        r = _client(claimer).post(
            "/api/v1/auth/email-invitations/claim/",
            {"token": token},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content
        body = r.json()
        assert body["membership"]["org"]["name"] == org.name
        assert body["membership"]["role"]["name"] == role.name
        assert body["membership"]["accepted_at"] is not None

        # the org gate now admits the fresh member (the P85 seam at the
        # grant site: verify_membership True, no cache staleness)
        assert verify_membership(claimer.id, org.id) is True
        roster = client.get(f"/api/v1/{org.id}/members/")
        assert roster.status_code == status.HTTP_200_OK

    def test_claim_is_unauthenticated_401(self) -> None:
        r = APIClient().post(
            "/api/v1/auth/email-invitations/claim/",
            {"token": "anything"},
            format="json",
        )
        assert r.status_code == status.HTTP_401_UNAUTHORIZED

    def test_claim_email_mismatch_is_typed_403(self) -> None:
        admin = _user(f"p89-mm-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        _client(admin).post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-real@example.com", "role_id": str(role.id)},
            format="json",
        )
        token = _token_from_outbox("p89-real@example.com")

        squatter = _user("p89-squatter@example.com")
        r = _client(squatter).post(
            "/api/v1/auth/email-invitations/claim/",
            {"token": token},
            format="json",
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN
        assert r.json()["error"]["code"] == "email_mismatch"

    def test_claim_expired_is_typed_400(self) -> None:
        admin = _user(f"p89-exp-{uuid.uuid4().hex[:8]}@example.com")
        org, role = _org(admin)
        _client(admin).post(
            f"/api/v1/{org.id}/members/",
            {"email": "p89-exp@example.com", "role_id": str(role.id)},
            format="json",
        )
        token = _token_from_outbox("p89-exp@example.com")
        invitation = EmailInvitation.objects.get(org=org)
        EmailInvitation.objects.filter(id=invitation.id).update(
            expires_at=datetime.now(tz=invitation.expires_at.tzinfo) - timedelta(days=1)
        )

        recipient = _user("p89-exp@example.com")
        r = _client(recipient).post(
            "/api/v1/auth/email-invitations/claim/",
            {"token": token},
            format="json",
        )
        assert r.status_code == status.HTTP_400_BAD_REQUEST
        assert r.json()["error"]["code"] == "invitation_expired"

    def test_claim_unknown_token_is_typed_404(self) -> None:
        user = _user(f"p89-ghost-{uuid.uuid4().hex[:8]}@example.com")
        r = _client(user).post(
            "/api/v1/auth/email-invitations/claim/",
            {"token": "not-a-real-token-at-all"},
            format="json",
        )
        assert r.status_code == status.HTTP_404_NOT_FOUND
        assert r.json()["error"]["code"] == "invitation_not_found"
