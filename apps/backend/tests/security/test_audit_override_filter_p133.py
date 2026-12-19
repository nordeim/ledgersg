"""P133/B — the M-03 surface rider's backend seam (RED-first).

Audit 2's M-03: "surface in GST UI." The P131 leg shipped the ticket
gate + the PERIOD_LOCK_OVERRIDE evidence row; the P133 web card rides
the EXISTING AuditLogListView ``?action=`` filter — this file pins that
filter path against the dedicated action: an org's override rows (and
ONLY those) return under ``?action=PERIOD_LOCK_OVERRIDE``, the payload
carrying the ticket the card renders. No new endpoint ships (the
deliberate design call: the read surface already exists — the card is
presentation, the filter is the seam).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest
from django.db import connection
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

LIST_URL = "/api/v1/{org}/audit-log/"

MANAGER = {  # can_manage_org — the governance read gate
    "can_manage_org": True,
    "can_view_reports": True,
}


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P133f {email}",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _org() -> Organisation:
    return Organisation.objects.create(
        name=f"Filter Org {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T18LL{uuid.uuid4().hex[:8].upper()}",
    )


def _member(org: Organisation, role_flags: dict) -> AppUser:
    user = _user(f"p133f_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(
        org=org, name=f"Role {uuid.uuid4().hex[:6]}", **role_flags
    )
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


def _seed_rows(org, user) -> None:
    """One PERIOD_LOCK_OVERRIDE evidence row (the P131 trigger's own
    payload shape — the ticket + the write facts) + one ordinary row
    from the same org: the filter must return the override row and
    ONLY that row."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO audit.event_log
                (org_id, user_id, action, entity_schema, entity_table,
                 entity_id, new_data, created_at)
            VALUES (%s, %s, 'PERIOD_LOCK_OVERRIDE', 'journal', 'entry',
                    %s, %s, %s)
            """,
            [str(org.id), str(user.id), str(uuid.uuid4()),
             __import__("json").dumps({
                 "ticket": "CORR-2026-1208-001",
                 "entry_date": "2026-12-15",
                 "moved_from": "2026-11-30",
             }),
             datetime(2026, 12, 8, 9, 30, 0, tzinfo=UTC)],
        )
        cursor.execute(
            """
            INSERT INTO audit.event_log
                (org_id, user_id, action, entity_schema, entity_table,
                 entity_id, created_at)
            VALUES (%s, %s, 'UPDATE', 'invoicing', 'document', %s, %s)
            """,
            [str(org.id), str(user.id), str(uuid.uuid4()),
             datetime(2026, 12, 8, 10, 0, 0, tzinfo=UTC)],
        )


class TestTheOverrideActionFilter:
    def test_the_filter_returns_the_override_rows_only(self) -> None:
        """THE seam the card rides: ``?action=PERIOD_LOCK_OVERRIDE``
        returns the org's override evidence rows — and ONLY those (the
        ordinary row from the same org stays out)."""
        org = _org()
        manager = _member(org, MANAGER)
        _seed_rows(org, manager)

        response = _client(manager).get(
            LIST_URL.format(org=org.id) + "?action=PERIOD_LOCK_OVERRIDE"
        )
        assert response.status_code == 200, response.content
        results = response.json()["results"]
        assert len(results) == 1, "exactly the override row"
        row = results[0]
        assert row["action"] == "PERIOD_LOCK_OVERRIDE"
        # the payload the card renders: the ticket + the moved-from pair
        assert row["new_data"]["ticket"] == "CORR-2026-1208-001"
        assert row["new_data"]["moved_from"] == "2026-11-30"

    def test_the_ungated_member_gets_403(self) -> None:
        """The governance gate holds on the filter path (the card's
        own gate mirrors it)."""
        org = _org()
        manager = _member(org, MANAGER)
        viewer = _member(org, {"can_manage_org": False})
        _seed_rows(org, manager)

        response = _client(viewer).get(
            LIST_URL.format(org=org.id) + "?action=PERIOD_LOCK_OVERRIDE"
        )
        assert response.status_code == 403
