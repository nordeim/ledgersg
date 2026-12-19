"""P105/B — the audit-log read surface (the FIRST reader of audit.event_log).

The P104 report's forward register item ("the user-session/audit read
surface"): ``audit.event_log`` is written everywhere (the SECURITY
DEFINER append_event writer, the table triggers, the service emission
sites) and read NOWHERE — the schema's own §17 SELECT-policy comment
states "no API endpoint reads audit.event_log — verified". The
platform's IRAS-grade audit trail is a write-only vault; an org
operator who wants to see the trail (who approved what, when the void
landed, who unlocked the member) has no surface.

The contract this file pins (RED first, then GREEN):

- **The service seam**: ``apps/core/services/audit_read_service.py``
  ``list_events(org_id, action, entity_table, limit, offset)`` — the
  org-scoped newest-first read (the ``-id`` deterministic total order —
  the pagination doctrine's unique tiebreaker) returning the page
  queryset + the TOTAL matching count, with the action + entity_table
  filters and an explicit org filter (defense-in-depth alongside the
  RLS SELECT policy that already scopes org reads).
- **The API surface**: ``GET /api/v1/{org}/audit-log/`` —
  IsOrgMember + can_manage_org (the governance gate: the trail carries
  user emails, IP addresses, request paths — the manager-scoped read
  is the honest cut, the breach-log write's own posture), the P24
  pagination convention on the view (``?limit=N&offset=M`` →
  ``results``/``count``/``next``/``previous``; limit absent = the
  unpaginated {results, count} envelope).
- **The row shape**: the action, the entity triple (schema/table/id),
  the actor's email, changed_fields, ip/user_agent/request_path,
  created_at + old_data/new_data (the trail's substance — the read
  is the org-governance surface over the org's own rows).
- **The scoping truth**: another org's rows are NOT in the list
  (service-level org filter), and NULL-org pre-auth rows are NOT in
  the list (the org filter excludes them by construction — the NULL
  branch of the SELECT policy only serves the no-context path).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from pathlib import Path

import pytest
from django.db import connection
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"
AUDIT_URL = "/api/v1/{org}/audit-log/"

MANAGER = {  # can_manage_org — the governance read gate
    "can_manage_org": True,
    "can_view_reports": True,
}
VIEWER = {  # neither manage-org nor manage-users
    **dict.fromkeys(MANAGER, False),
    "can_view_reports": True,
}


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P105 {email}",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _org(name: str = "Audit Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T04LL{uuid.uuid4().hex[:8].upper()}",
    )


def _member(org: Organisation, role_flags: dict, email: str | None = None) -> AppUser:
    user = _user(email or f"aud_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(org=org, name=f"Role {uuid.uuid4().hex[:6]}", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return user


def _client(user: AppUser) -> APIClient:
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _event(org_id, user_id, action: str, entity_table: str, *, stamp: int = 0) -> int:
    """Insert one audit row directly (the WRITE path is separately pinned;
    this file pins the READ surface)."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO audit.event_log
                (org_id, user_id, action, entity_schema, entity_table, entity_id,
                 changed_fields, ip_address, user_agent, request_path, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            [
                str(org_id) if org_id else None,
                str(user_id) if user_id else None,
                action,
                "invoicing" if entity_table == "document" else "core",
                entity_table,
                str(uuid.uuid4()),
                ["status", "total"],
                "192.0.2.10",
                "p105-probe/1.0",
                f"/api/v1/{org_id}/invoicing/documents/",
                datetime(2026, 12, 1, 9, 30, 0, tzinfo=UTC).replace(hour=9 + stamp),
            ],
        )
        return cursor.fetchone()[0]


# ---------------------------------------------------------------------------
# the service seam
# ---------------------------------------------------------------------------


class TestAuditReadService:
    def test_list_events_is_org_scoped_and_newest_first(self) -> None:
        from apps.core.services import audit_read_service

        org = _org()
        other = _org("Other")
        actor = _member(org, MANAGER)
        _event(org.id, actor.id, "CREATE", "document", stamp=0)
        _event(org.id, actor.id, "APPROVE", "document", stamp=1)
        _event(other.id, actor.id, "VOID", "document", stamp=2)  # foreign org

        # NB: the org's own creation emits the trigger row (entity_table
        # "organisation") — the entity filter isolates the probe rows.
        rows, total = audit_read_service.list_events(org.id, entity_table="document")

        actions = [row.action for row in rows]
        assert actions == ["APPROVE", "CREATE"]  # newest first, foreign row absent
        assert total == 2

    def test_null_org_rows_are_not_in_the_org_list(self) -> None:
        from apps.core.services import audit_read_service

        org = _org()
        _event(None, None, "LOGIN", "app_user")  # the pre-org auth row
        _event(org.id, None, "CREATE", "organisation")

        # The pre-org LOGIN row (org_id NULL) never reaches the org-scoped
        # read — by construction of the org filter.
        login_page, login_total = audit_read_service.list_events(
            org.id, action="LOGIN", entity_table="app_user"
        )
        assert login_total == 0
        assert list(login_page) == []

        rows, total = audit_read_service.list_events(org.id, action="CREATE")
        assert total >= 1  # the probe row + the org-creation trigger row
        assert all(row.action == "CREATE" for row in rows)

    def test_the_action_and_entity_filters_ride_the_query(self) -> None:
        from apps.core.services import audit_read_service

        org = _org()
        actor = _member(org, MANAGER)
        _event(org.id, actor.id, "APPROVE", "document", stamp=0)
        _event(org.id, actor.id, "VOID", "document", stamp=1)
        _event(org.id, actor.id, "UPDATE", "contact", stamp=2)

        only_voids, void_total = audit_read_service.list_events(org.id, action="VOID")
        assert void_total == 1
        assert list(only_voids)[0].action == "VOID"

        only_contacts, contact_total = audit_read_service.list_events(
            org.id, entity_table="contact"
        )
        assert contact_total == 1
        assert list(only_contacts)[0].entity_table == "contact"

    def test_limit_offset_slices_while_count_reads_the_total(self) -> None:
        from apps.core.services import audit_read_service

        org = _org()
        for stamp in range(5):
            _event(org.id, None, "UPDATE", "contact", stamp=stamp)

        page, total = audit_read_service.list_events(
            org.id, entity_table="contact", limit=2, offset=0
        )
        assert [row.action for row in page] == ["UPDATE", "UPDATE"]
        assert total == 5  # the TOTAL, not the page size

        tail, _ = audit_read_service.list_events(org.id, entity_table="contact", limit=2, offset=4)
        assert len(list(tail)) == 1


# ---------------------------------------------------------------------------
# the API surface
# ---------------------------------------------------------------------------


class TestAuditLogEndpoint:
    def test_get_returns_the_paginated_envelope_to_a_manager(self) -> None:
        org = _org()
        manager = _member(org, MANAGER)
        _event(org.id, manager.id, "CREATE", "document")

        response = _client(manager).get(
            AUDIT_URL.format(org=org.id) + "?limit=10&entity_table=document"
        )

        assert response.status_code == status.HTTP_200_OK
        body = response.json()
        assert body["count"] == 1
        assert body["results"][0]["action"] == "CREATE"
        assert body["results"][0]["actor_email"] == manager.email
        assert body["next"] is None
        assert body["previous"] is None

    def test_the_row_shape_carries_the_trail_substance(self) -> None:
        org = _org()
        actor = _member(org, MANAGER, email="actor@example.com")
        row_id = _event(org.id, actor.id, "APPROVE", "document")

        response = _client(actor).get(AUDIT_URL.format(org=org.id) + "?entity_table=document")

        row = response.json()["results"][0]
        assert row["id"] == row_id
        assert row["action"] == "APPROVE"
        assert row["entity_schema"] == "invoicing"
        assert row["entity_table"] == "document"
        assert row["actor_email"] == "actor@example.com"
        assert row["changed_fields"] == ["status", "total"]
        assert row["ip_address"] == "192.0.2.10"
        assert row["request_path"] == f"/api/v1/{org.id}/invoicing/documents/"
        assert row["user_agent"] == "p105-probe/1.0"
        assert row["created_at"] is not None

    def test_a_viewer_without_the_flag_gets_403(self) -> None:
        org = _org()
        viewer = _member(org, VIEWER)

        response = _client(viewer).get(AUDIT_URL.format(org=org.id))

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_limit_and_offset_ride_the_endpoint(self) -> None:
        org = _org()
        manager = _member(org, MANAGER)
        for stamp in range(3):
            _event(org.id, None, "UPDATE", "contact", stamp=stamp)

        response = _client(manager).get(
            AUDIT_URL.format(org=org.id) + "?limit=2&offset=1&entity_table=contact"
        )

        body = response.json()
        assert len(body["results"]) == 2
        assert body["count"] == 3

    def test_the_foreign_orgs_rows_never_reach_the_response(self) -> None:
        org = _org()
        other = _org("Foreign")
        manager = _member(org, MANAGER)
        _event(other.id, None, "VOID", "document")

        response = _client(manager).get(AUDIT_URL.format(org=org.id) + "?entity_table=document")

        assert response.json()["count"] == 0

    def test_a_non_member_cannot_read(self) -> None:
        org = _org()
        stranger = _user("stranger@example.com")

        response = _client(stranger).get(AUDIT_URL.format(org=org.id))

        assert response.status_code in (
            status.HTTP_403_FORBIDDEN,
            status.HTTP_404_NOT_FOUND,
        )
