"""P104/A — the admin unlock console.

The P103 forward register's item (the P101-era gap the register
named): the lockout stamps ``failed_login_attempts`` +
``locked_until`` and the login gate consults them, but the ONLY
unlock path is the fifteen-minute expiry — no admin surface, no
audit word, and the roster cannot even SHOW a locked member.

The contract this file pins (RED first, then GREEN):

- **The service seam**: ``auth_service.unlock_member_account(org_id,
  membership_id, actor_user)`` clears the target's ``locked_until``
  and resets ``failed_login_attempts`` to 0 (a LIVE or EXPIRED lock
  clears either way — idempotent-calm), emits the
  ``ACCOUNT_UNLOCKED`` audit row on the ``core.app_user`` shape (the
  P101 emission precedent), and returns the before/after state. The
  actor must be able to reach the membership through the org's own
  RLS-scoped roster; the actor may NOT unlock THEMSELVES through
  this surface (the typed ``self_unlock_refused`` — the lockout is
  the credential-stuffing defense; a self-unlock through an
  authenticated session is a lower bar than the login gate).
- **The API surface**: ``POST /orgs/{org_id}/members/{membership_id}/
  unlock/`` (IsOrgMember + can_manage_users — the roster's own
  gating precedent); the typed ``membership_not_found`` 404 for a
  foreign id.
- **The roster state**: ``MembershipSerializer`` gains the read-only
  ``user_locked`` + ``user_locked_until`` fields (the unlock
  affordance must be state-derived, never decorative).
- **The DB truth (schema v1.2.13)**: the audit action vocabulary
  admits ``ACCOUNT_UNLOCKED`` in BOTH the §9 fresh-load CHECK and the
  accumulated re-add block, and ``append_event``'s auth shape accepts
  it on ``core.app_user`` while still refusing a non-vocabulary
  action.
"""

from __future__ import annotations

import uuid
from datetime import timedelta
from pathlib import Path

import pytest
from django.db import connection
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

_PW = "testpassword123"
UNLOCK_PATH = "/api/v1/{org}/members/{membership}/unlock/"

SCHEMA_FILE = Path("database_schema.sql")


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P104 {email}",
        is_active=True,
    )
    user.set_password(_PW)
    user.save()
    return user


def _org(name: str = "Unlock Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T04LL{uuid.uuid4().hex[:8].upper()}",
    )


def _membership(
    org: Organisation,
    role_flags: dict,
    email: str | None = None,
) -> UserOrganisation:
    user = _user(email or f"locked_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(org=org, name=f"Role {uuid.uuid4().hex[:6]}", **role_flags)
    return UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )


MANAGER = {  # can_manage_users — the unlock gate
    "can_manage_org": True,
    "can_manage_users": True,
    "can_view_reports": True,
}
VIEWER = {  # neither manage-users nor manage-org
    **dict.fromkeys(MANAGER, False),
    "can_view_reports": True,
}


def _client(user: AppUser) -> APIClient:
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _lock(user: AppUser, *, minutes: int = 15) -> None:
    user.failed_login_attempts = 5
    user.locked_until = timezone.now() + timedelta(minutes=minutes)
    user.save(update_fields=["failed_login_attempts", "locked_until"])


def _audit_rows(action: str) -> list[tuple]:
    with connection.cursor() as cur:
        cur.execute(
            "SELECT user_id, entity_schema, entity_table, entity_id "
            "FROM audit.event_log WHERE action = %s",
            [action],
        )
        return cur.fetchall()


# ---------------------------------------------------------------------------
# the service seam
# ---------------------------------------------------------------------------


class TestUnlockService:
    def test_unlock_clears_the_lockout_state(self) -> None:
        from apps.core.services import auth_service

        org = _org()
        manager = _membership(org, MANAGER)
        target = _membership(org, MANAGER, email="target@example.com")
        _lock(target.user)

        result = auth_service.unlock_member_account(org.id, target.id, manager.user)

        target.user.refresh_from_db()
        assert target.user.locked_until is None
        assert target.user.failed_login_attempts == 0
        assert result["user_email"] == target.user.email
        assert result["was_locked"] is True

    def test_unlock_is_idempotent_calm(self) -> None:
        from apps.core.services import auth_service

        org = _org()
        manager = _membership(org, MANAGER)
        target = _membership(org, MANAGER, email="calm@example.com")
        assert target.user.locked_until is None  # never locked

        result = auth_service.unlock_member_account(org.id, target.id, manager.user)
        assert result["was_locked"] is False

    def test_unlock_emits_the_account_unlocked_audit_row(self) -> None:
        from apps.core.services import auth_service

        org = _org()
        manager = _membership(org, MANAGER)
        target = _membership(org, MANAGER, email="audited@example.com")
        _lock(target.user)

        auth_service.unlock_member_account(org.id, target.id, manager.user)

        rows = _audit_rows("ACCOUNT_UNLOCKED")
        assert len(rows) == 1
        _, entity_schema, entity_table, entity_id = rows[0]
        assert (entity_schema, entity_table) == ("core", "app_user")
        assert entity_id == target.user.id

    def test_self_unlock_is_refused(self) -> None:
        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        org = _org()
        manager = _membership(org, MANAGER)
        _lock(manager.user)

        with pytest.raises(ValidationError) as exc:
            auth_service.unlock_member_account(org.id, manager.id, manager.user)
        assert exc.value.code == "self_unlock_refused"

    def test_foreign_membership_is_not_found(self) -> None:
        from apps.core.services import auth_service
        from common.exceptions import ResourceNotFound

        org = _org()
        other_org = _org("Other")
        manager = _membership(org, MANAGER)
        foreign = _membership(other_org, MANAGER, email="foreign@example.com")

        with pytest.raises(ResourceNotFound):
            auth_service.unlock_member_account(org.id, foreign.id, manager.user)


# ---------------------------------------------------------------------------
# the API surface
# ---------------------------------------------------------------------------


class TestUnlockView:
    def test_post_unlocks_the_member(self) -> None:
        org = _org()
        manager = _membership(org, MANAGER)
        target = _membership(org, MANAGER, email="api-target@example.com")
        _lock(target.user)
        client = _client(manager.user)

        resp = client.post(UNLOCK_PATH.format(org=org.id, membership=target.id))

        assert resp.status_code == status.HTTP_200_OK, resp.content
        target.user.refresh_from_db()
        assert target.user.locked_until is None
        assert resp.json()["user_email"] == target.user.email

    def test_post_is_manager_gated(self) -> None:
        org = _org()
        viewer = _membership(org, VIEWER)
        target = _membership(org, MANAGER, email="locked-target@example.com")
        _lock(target.user)
        client = _client(viewer.user)

        resp = client.post(UNLOCK_PATH.format(org=org.id, membership=target.id))

        assert resp.status_code == status.HTTP_403_FORBIDDEN

    def test_post_unknown_membership_is_the_typed_404(self) -> None:
        org = _org()
        manager = _membership(org, MANAGER)
        client = _client(manager.user)

        resp = client.post(UNLOCK_PATH.format(org=org.id, membership=uuid.uuid4()))

        assert resp.status_code == status.HTTP_404_NOT_FOUND
        assert resp.json()["error"]["code"] == "not_found"

    def test_post_unauthenticated_is_401(self) -> None:
        org = _org()
        target = _membership(org, MANAGER)

        resp = APIClient().post(UNLOCK_PATH.format(org=org.id, membership=target.id))

        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# the roster state
# ---------------------------------------------------------------------------


class TestRosterCarriesLockState:
    def test_membership_serializer_exposes_the_lock_fields(self) -> None:
        from apps.core.serializers.organisation import MembershipSerializer

        org = _org()
        target = _membership(org, MANAGER, email="serialized@example.com")
        _lock(target.user)
        target.refresh_from_db()

        data = MembershipSerializer(target).data
        assert data["user_locked"] is True
        assert data["user_locked_until"] is not None

    def test_membership_serializer_reports_the_unlocked_state(self) -> None:
        from apps.core.serializers.organisation import MembershipSerializer

        org = _org()
        target = _membership(org, MANAGER, email="free@example.com")

        data = MembershipSerializer(target).data
        assert data["user_locked"] is False
        assert data["user_locked_until"] is None


# ---------------------------------------------------------------------------
# the schema truth (v1.2.13)
# ---------------------------------------------------------------------------


class TestSchemaVocabulary:
    def test_the_file_admits_account_unlocked_in_both_lists(self) -> None:
        source = SCHEMA_FILE.read_text()
        assert source.count("'ACCOUNT_UNLOCKED'") >= 2, (
            "ACCOUNT_UNLOCKED must appear in BOTH the §9 fresh-load "
            "CHECK and the accumulated re-add block"
        )

    def test_the_auth_shape_accepts_account_unlocked_on_app_user(self) -> None:
        user = AppUser.objects.create(
            id=uuid.uuid4(), email="unlock-vocab@example.com", full_name="Probe"
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT audit.append_event(%s, %s, 'core', 'app_user', %s, "
                "NULL, NULL, NULL, NULL, NULL, NULL)",
                [str(user.id), "ACCOUNT_UNLOCKED", str(user.id)],
            )
            assert cursor.fetchone()[0] > 0

    def test_append_event_still_refuses_a_non_vocabulary_action(self) -> None:
        from django.db.utils import ProgrammingError

        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email="unlock-refuse@example.com",
            full_name="Probe",
        )
        with (
            connection.cursor() as cursor,
            pytest.raises(ProgrammingError, match="auth-shape vocabulary"),
        ):
            cursor.execute(
                "SELECT audit.append_event(%s, 'HACK', 'core', 'app_user', %s)",
                [str(user.id), str(user.id)],
            )
