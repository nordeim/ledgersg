"""P89/CORE — the email-token invitation service contract.

The P89 register item (the P87 invite model's documented boundary, now
closed): an unregistered email invited to an organisation gets a
``core.email_invitation`` capability row — the sha256 token hash, a 7-day
expiry, single-use claim — instead of the P87 typed ``user_not_found``
rejection.

The contract (``apps/core/services/email_invitation_service.py``):

- invite_unregistered: creates the row (email lowercased, invited_by
  recorded, expiry 7 days out) and DELIVERS the raw token by email ONLY
  (the console/locmem backend — the outbox is the test's delivery
  channel; the token never appears in any inviter-visible API payload);
  a duplicate outstanding invitation raises typed
  ``invitation_already_sent``; a registered email is the caller's
  dispatch contract (typed ``user_already_exists`` guard);
- claim: the token round-trip — the token parsed from the delivered
  email claims the invitation into an ACCEPTED membership (role,
  invited_by, invited_at carried) AND marks the invitation claimed
  (single-use); the typed guards (not found / revoked / expired /
  already claimed / the email mismatch); the claim carries the P85
  membership-cache invalidation (the grant site — verify_membership
  flips True at the claim);
- withdraw: revokes the outstanding invitation (typed 404 on a foreign
  org's id or a claimed row); a withdrawn invitation frees the
  (org, email) pair for a fresh invite;
- list_outstanding: unclaimed + unrevoked rows only.
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timedelta

import pytest
from django.utils import timezone

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str):
    from apps.core.models import AppUser

    # P154 (audit 2's M-03): the claim gate requires the verified
    # stamp — these suites exercise the claim doctrine, the dedicated
    # P154 suite owns the verification doctrine (the P150 churn precedent).
    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P89 {email}",
        is_active=True,
        email_verified_at=timezone.now(),
    )


@pytest.fixture
def org(test_user):
    """The org under test — test_user is its accepted Owner."""
    from apps.core.models import Organisation, Role, UserOrganisation

    organisation = Organisation.objects.create(
        id=uuid.uuid4(),
        name="P89 Invitation Org",
        legal_name="P89 Invitation Org Pte Ltd",
        uen="P89INVITE",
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
        description="P89 test role",
        can_manage_users=False,
        can_create_invoices=True,
    )


def _token_from_outbox(email: str) -> str:
    """The raw claim token, parsed from the DELIVERED email (the locmem
    outbox under pytest — the delivery channel the claim round-trip uses)."""
    from django.core.mail import outbox

    match = None
    for message in outbox:
        if email in message.to:
            match = re.search(r"token=([A-Za-z0-9_\-]{20,})", message.body)
            break
    assert match, f"no delivered invitation email for {email} in the outbox"
    return match.group(1)


# ---------------------------------------------------------------------------
# invite_unregistered
# ---------------------------------------------------------------------------


class TestInviteUnregistered:
    def test_creates_invitation_and_delivers_the_token_by_email(
        self, org, test_user, member_role, mailoutbox
    ):
        from apps.core.services import email_invitation_service

        invitation = email_invitation_service.invite_unregistered(
            org=org,
            invited_by=test_user,
            email="P89-Newcomer@Example.com",
            role_id=member_role.id,
        )

        assert invitation.email == "p89-newcomer@example.com"  # lowercased
        assert invitation.org_id == org.id
        assert invitation.role_id == member_role.id
        assert invitation.invited_by == test_user.id
        assert invitation.accepted_at is None
        assert invitation.revoked_at is None
        # the 7-day expiry
        assert (
            invitation.expires_at.date()
            == (datetime.now(tz=invitation.invited_at.tzinfo) + timedelta(days=7)).date()
        )
        # the token hash is the sha256 hex of a delivered-only token
        assert len(invitation.token_hash) == 64

        # DELIVERY: exactly one email to the invitee, carrying the claim
        # link with the raw token — the only place the token exists
        assert len(mailoutbox) == 1
        message = mailoutbox[0]
        assert message.to == ["P89-Newcomer@Example.com"]
        assert "P89 Invitation Org" in message.subject
        assert "create your account" in message.body.lower()
        claim_link = "/register?email=P89-Newcomer@Example.com&token="
        assert claim_link in message.body
        _token_from_outbox("P89-Newcomer@Example.com")  # the round-trip parse

    def test_duplicate_outstanding_invitation_is_typed_409(self, org, test_user, member_role):
        from apps.core.services import email_invitation_service
        from common.exceptions import DuplicateResource

        email_invitation_service.invite_unregistered(
            org=org,
            invited_by=test_user,
            email="dupe@example.com",
            role_id=member_role.id,
        )
        with pytest.raises(DuplicateResource) as exc_info:
            email_invitation_service.invite_unregistered(
                org=org,
                invited_by=test_user,
                email="dupe@example.com",
                role_id=member_role.id,
            )
        assert exc_info.value.code == "invitation_already_sent"

    def test_a_registered_email_is_the_callers_dispatch_contract(self, org, test_user, member_role):
        from apps.core.services import email_invitation_service
        from common.exceptions import ValidationError

        invitee = _user("already-registered@example.com")
        with pytest.raises(ValidationError) as exc_info:
            email_invitation_service.invite_unregistered(
                org=org,
                invited_by=test_user,
                email=invitee.email,
                role_id=member_role.id,
            )
        assert exc_info.value.code == "user_already_exists"

    def test_a_foreign_org_role_is_rejected(self, org, test_user, member_role, mailoutbox):
        from apps.core.models import Role
        from apps.core.services import email_invitation_service
        from common.exceptions import ValidationError

        other_org_role = Role.objects.create(
            org=None,  # a system role is VALID for any org
            name="P89Foreign",
            description="foreign",
        )
        # a system role (org NULL) is acceptable — the P87 guard's shape
        invitation = email_invitation_service.invite_unregistered(
            org=org,
            invited_by=test_user,
            email="sysrole@example.com",
            role_id=other_org_role.id,
        )
        assert invitation.role_id == other_org_role.id

        foreign = Role.objects.create(
            org=None,
            name="P89Foreign2",
            description="foreign",
        )
        # make it org-scoped to a DIFFERENT org
        from apps.core.models import Organisation

        other_org = Organisation.objects.create(
            id=uuid.uuid4(),
            name="Other Org",
            legal_name="Other Org Pte Ltd",
            uen="OTHER89",
            entity_type="PRIVATE_LIMITED",
            gst_registered=False,
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        foreign.org = other_org
        # Role.save auto-fills org from the tenant context; set directly
        Role.objects.filter(id=foreign.id).update(org_id=other_org.id)
        with pytest.raises(ValidationError) as exc_info:
            email_invitation_service.invite_unregistered(
                org=org,
                invited_by=test_user,
                email="foreignrole@example.com",
                role_id=foreign.id,
            )
        assert exc_info.value.code == "role_not_in_org"


# ---------------------------------------------------------------------------
# claim
# ---------------------------------------------------------------------------


class TestClaim:
    def _invite(self, org, inviter, email, role_id):
        from apps.core.services import email_invitation_service

        return email_invitation_service.invite_unregistered(
            org=org, invited_by=inviter, email=email, role_id=role_id
        )

    def test_the_full_round_trip_token_from_email_claims_accepted_membership(
        self, org, test_user, member_role
    ):
        from apps.core.services import email_invitation_service

        invitation = self._invite(org, test_user, "round-trip@example.com", member_role.id)
        token = _token_from_outbox("round-trip@example.com")

        claimer = _user("round-trip@example.com")
        membership = email_invitation_service.claim(token=token, user=claimer)

        # the ACCEPTED membership (the token IS the acceptance proof)
        assert membership.user_id == claimer.id
        assert membership.org_id == org.id
        assert membership.role_id == member_role.id
        assert membership.invited_by == test_user.id
        assert membership.accepted_at is not None

        # single-use: the invitation is marked claimed; the token dies
        invitation.refresh_from_db()
        assert invitation.accepted_at is not None
        assert invitation.accepted_by == claimer.id

        # the claim carries the P85 seam: the grant site invalidates the
        # cache key (verify_membership True for the fresh member)
        from common.membership_cache import verify_membership

        assert verify_membership(claimer.id, org.id) is True

    def test_single_use_second_claim_is_typed_409(self, org, test_user, member_role):
        from apps.core.services import email_invitation_service
        from common.exceptions import DuplicateResource

        self._invite(org, test_user, "twice@example.com", member_role.id)
        token = _token_from_outbox("twice@example.com")
        claimer = _user("twice@example.com")
        email_invitation_service.claim(token=token, user=claimer)

        with pytest.raises(DuplicateResource) as exc_info:
            email_invitation_service.claim(token=token, user=claimer)
        assert exc_info.value.code == "invitation_already_claimed"

    def test_unknown_token_is_typed_404(self, org, test_user, member_role):
        from apps.core.services import email_invitation_service
        from common.exceptions import ResourceNotFound

        claimer = _user("ghost@example.com")
        with pytest.raises(ResourceNotFound) as exc_info:
            email_invitation_service.claim(token="not-a-real-token", user=claimer)
        assert exc_info.value.code == "invitation_not_found"

    def test_expired_invitation_is_typed_400(self, org, test_user, member_role):
        from apps.core.models import EmailInvitation
        from apps.core.services import email_invitation_service
        from common.exceptions import ValidationError

        invitation = self._invite(org, test_user, "late@example.com", member_role.id)
        token = _token_from_outbox("late@example.com")
        EmailInvitation.objects.filter(id=invitation.id).update(
            expires_at=datetime.now(tz=invitation.expires_at.tzinfo) - timedelta(days=1)
        )
        claimer = _user("late@example.com")
        with pytest.raises(ValidationError) as exc_info:
            email_invitation_service.claim(token=token, user=claimer)
        assert exc_info.value.code == "invitation_expired"

    def test_revoked_invitation_is_typed_400(self, org, test_user, member_role):
        from apps.core.services import email_invitation_service
        from common.exceptions import ValidationError

        self._invite(org, test_user, "revoked@example.com", member_role.id)
        token = _token_from_outbox("revoked@example.com")
        from apps.core.models import EmailInvitation

        invitation = EmailInvitation.objects.get(email="revoked@example.com")
        email_invitation_service.withdraw(org=org, invitation_id=invitation.id)

        claimer = _user("revoked@example.com")
        with pytest.raises(ValidationError) as exc_info:
            email_invitation_service.claim(token=token, user=claimer)
        assert exc_info.value.code == "invitation_revoked"

    def test_email_mismatch_is_typed_403(self, org, test_user, member_role):
        from apps.core.services import email_invitation_service
        from common.exceptions import PermissionDenied

        self._invite(org, test_user, "real-recipient@example.com", member_role.id)
        token = _token_from_outbox("real-recipient@example.com")
        # a squatter: registered with a DIFFERENT email, holding the token
        # (e.g. a forwarded/leaked link) — the email binding rejects
        squatter = _user("squatter@example.com")
        with pytest.raises(PermissionDenied) as exc_info:
            email_invitation_service.claim(token=token, user=squatter)
        assert exc_info.value.code == "email_mismatch"

    def test_claim_idempotence_shape_an_already_accepted_membership_is_not_duplicated(
        self, org, test_user, member_role
    ):
        from apps.core.models import UserOrganisation
        from apps.core.services import email_invitation_service

        self._invite(org, test_user, "unique-pair@example.com", member_role.id)
        token = _token_from_outbox("unique-pair@example.com")
        claimer = _user("unique-pair@example.com")
        email_invitation_service.claim(token=token, user=claimer)

        assert (
            UserOrganisation.objects.filter(user=claimer, org=org).count()
            == 1  # the UNIQUE(user_id, org_id) constraint holds
        )


# ---------------------------------------------------------------------------
# withdraw + list_outstanding
# ---------------------------------------------------------------------------


class TestWithdrawAndList:
    def test_withdraw_revokes_and_frees_the_pair_for_a_fresh_invite(
        self, org, test_user, member_role
    ):
        from apps.core.models import EmailInvitation
        from apps.core.services import email_invitation_service

        email_invitation_service.invite_unregistered(
            org=org,
            invited_by=test_user,
            email="reinvite@example.com",
            role_id=member_role.id,
        )
        invitation = EmailInvitation.objects.get(email="reinvite@example.com")
        email_invitation_service.withdraw(org=org, invitation_id=invitation.id)

        invitation.refresh_from_db()
        assert invitation.revoked_at is not None

        # the partial unique index frees the pair: a fresh invite lands
        email_invitation_service.invite_unregistered(
            org=org,
            invited_by=test_user,
            email="reinvite@example.com",
            role_id=member_role.id,
        )
        assert (
            EmailInvitation.objects.filter(email="reinvite@example.com").count() == 2
        )  # the revoked row + the fresh outstanding row

    def test_withdraw_a_foreign_org_invitation_is_typed_404(self, org, test_user, member_role):
        from apps.core.models import EmailInvitation, Organisation
        from apps.core.services import email_invitation_service
        from common.exceptions import ResourceNotFound

        other_org = Organisation.objects.create(
            id=uuid.uuid4(),
            name="Foreign Org",
            legal_name="Foreign Org Pte Ltd",
            uen="FOREIGN89",
            entity_type="PRIVATE_LIMITED",
            gst_registered=False,
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        invitation = EmailInvitation.objects.create(
            org=other_org,
            email="foreign@example.com",
            role=member_role,
            token_hash="a" * 64,
            expires_at=timezone.now() + timedelta(days=7),
            invited_by=test_user.id,
        )
        with pytest.raises(ResourceNotFound):
            email_invitation_service.withdraw(org=org, invitation_id=invitation.id)

    def test_list_outstanding_returns_only_live_rows(self, org, test_user, member_role):
        from apps.core.models import EmailInvitation
        from apps.core.services import email_invitation_service

        live = email_invitation_service.invite_unregistered(
            org=org,
            invited_by=test_user,
            email="live@example.com",
            role_id=member_role.id,
        )
        email_invitation_service.invite_unregistered(
            org=org,
            invited_by=test_user,
            email="expired@example.com",
            role_id=member_role.id,
        )
        EmailInvitation.objects.filter(email="expired@example.com").update(
            expires_at=timezone.now() - timedelta(days=1)
        )
        email_invitation_service.invite_unregistered(
            org=org,
            invited_by=test_user,
            email="tobewithdrawn@example.com",
            role_id=member_role.id,
        )
        withdrawn = EmailInvitation.objects.get(email="tobewithdrawn@example.com")
        email_invitation_service.withdraw(org=org, invitation_id=withdrawn.id)

        outstanding = email_invitation_service.list_outstanding(org)
        emails = [row.email for row in outstanding]
        assert emails == ["live@example.com"]
        assert outstanding[0].id == live.id
