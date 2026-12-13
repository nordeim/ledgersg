"""P107/B — the audit-log CSV export (the P105 forward register's
"audit-log export/digest surface").

The P105 read surface (``GET /orgs/{org}/audit-log/``) gave the org
operator the governance console; the export half gives the DPO the
investigation pack: a CSV of the org's audit trail, hash-anchored
(the P102 subject-access doctrine — the SHA-256 digest of the
canonical body rides the trailer, the tamper-evidence anchor).

The contract this file pins (RED first, then GREEN):

- **The endpoint**: ``GET /orgs/{org}/audit-log/export/`` —
  IsOrgMember + can_manage_org (the list view's own governance gate),
  the same ``action`` / ``entity_table`` filters, ``text/csv`` with
  the attachment disposition.
- **The shape**: a header row (the serializer's public fields), the
  data rows (RFC 4180 — quoted fields, CRLF-agnostic newline), and
  the trailer pair: the row count + the SHA-256 digest of the
  canonical body (the data rows, newline-joined, UTF-8).
- **The bound**: the export refuses beyond 10,000 rows with a typed
  400 (``export_too_large`` — the pager stays the surface for larger
  walks).
- **The doctrine**: the export is a read — no audit emission of its
  own (the P105 read doctrine: reading the trail is not an audited
  event).
"""

from __future__ import annotations

import hashlib
import uuid
from datetime import UTC, datetime

import pytest
from django.db import connection
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

EXPORT_URL = "/api/v1/{org}/audit-log/export/"
EXPORT_MAX_ROWS = 10_000

MANAGER = {  # can_manage_org — the governance read gate
    "can_manage_org": True,
    "can_view_reports": True,
}
VIEWER = {  # neither manage-org nor manage-users
    **dict.fromkeys(MANAGER, False),
    "can_view_reports": True,
}


# ---------------------------------------------------------------------------
# helpers (the P105 conventions)
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P107x {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _org(name: str = "Export Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T18LL{uuid.uuid4().hex[:8].upper()}",
    )


def _member(org: Organisation, role_flags: dict, email: str | None = None) -> AppUser:
    user = _user(email or f"exp_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(org=org, name=f"Role {uuid.uuid4().hex[:6]}", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=datetime.now(),
        accepted_at=datetime.now(),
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
    this file pins the EXPORT surface)."""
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
                "p107-probe/1.0",
                f"/api/v1/{org_id}/invoicing/documents/",
                datetime(2026, 12, 1, 9, 30, 0, tzinfo=UTC).replace(hour=9 + stamp),
            ],
        )
        return cursor.fetchone()[0]


def _seed(org, user, n: int, action: str = "APPROVE") -> None:
    for stamp in range(n):
        _event(org.id, user.id, action, "document", stamp=stamp)


def _parse_export(payload: str) -> tuple[list[str], list[list[str]]]:
    """Split the CSV into (header, data rows) — the trailer is the last
    line starting with '# '."""
    lines = payload.splitlines()
    data_lines = [ln for ln in lines if not ln.startswith("# ")]
    header = data_lines[0].split(",")
    rows = [ln.split(",") for ln in data_lines[1:]]
    return header, rows


def _digest_of(payload: str) -> str | None:
    """Recover the trailer's digest line."""
    for line in payload.splitlines():
        if line.startswith("# digest:"):
            return line.split(":", 1)[1].strip()
    return None


# ---------------------------------------------------------------------------
# the endpoint
# ---------------------------------------------------------------------------


class TestAuditLogExport:
    def test_a_manager_gets_the_csv_attachment(self) -> None:
        org = _org()
        manager = _member(org, MANAGER)
        _seed(org, manager, 3)
        client = _client(manager)
        response = client.get(EXPORT_URL.format(org=org.id))
        assert response.status_code == status.HTTP_200_OK
        assert response.headers["Content-Type"].startswith("text/csv")
        assert "attachment" in response.headers.get("Content-Disposition", "")

    def test_the_shape_header_rows_and_trailer(self) -> None:
        org = _org()
        manager = _member(org, MANAGER)
        _seed(org, manager, 3)
        client = _client(manager)
        # the action filter: the org's own CREATE row (the entity-table
        # trigger) stays out — the export pins the seeded APPROVE rows
        payload = client.get(EXPORT_URL.format(org=org.id) + "?action=APPROVE").content.decode(
            "utf-8"
        )
        header, rows = _parse_export(payload)
        assert header[0] == "id"
        assert header[1] == "action"
        assert len(rows) == 3
        assert all(row[1] == "APPROVE" for row in rows)
        # the trailer pair
        assert "# rows: 3" in payload
        digest = _digest_of(payload)
        assert digest and len(digest) == 64, "the SHA-256 hex digest rides the trailer"

    def test_the_digest_is_deterministic_and_matches_the_body(self) -> None:
        org = _org()
        manager = _member(org, MANAGER)
        _seed(org, manager, 3)
        client = _client(manager)
        first = client.get(EXPORT_URL.format(org=org.id)).content.decode("utf-8")
        second = client.get(EXPORT_URL.format(org=org.id)).content.decode("utf-8")
        assert _digest_of(first) == _digest_of(second), "same filter -> same digest"
        # the recomputation: the digest covers the data rows
        data_lines = [ln for ln in first.splitlines() if not ln.startswith("# ")]
        body = "\n".join(data_lines)
        recomputed = hashlib.sha256(body.encode("utf-8")).hexdigest()
        assert _digest_of(first) == recomputed, "the digest is the SHA-256 of the body"

    def test_the_action_filter_rides_the_export(self) -> None:
        org = _org()
        manager = _member(org, MANAGER)
        _event(org.id, manager.id, "APPROVE", "document", stamp=0)
        _event(org.id, manager.id, "VOID", "document", stamp=1)
        client = _client(manager)
        payload = client.get(EXPORT_URL.format(org=org.id) + "?action=VOID").content.decode("utf-8")
        _, rows = _parse_export(payload)
        assert len(rows) == 1
        assert rows[0][1] == "VOID"

    def test_the_org_scoping_holds(self) -> None:
        org_a = _org("A")
        org_b = _org("B")
        manager_a = _member(org_a, MANAGER)
        _seed(org_a, manager_a, 2)
        _seed(org_b, _member(org_b, MANAGER), 5)
        client = _client(manager_a)
        payload = client.get(EXPORT_URL.format(org=org_a.id) + "?action=APPROVE").content.decode(
            "utf-8"
        )
        _, rows = _parse_export(payload)
        assert len(rows) == 2, "the foreign org's rows never reach the export"

    def test_a_viewer_without_the_flag_gets_403(self) -> None:
        org = _org()
        viewer = _member(org, VIEWER)
        client = _client(viewer)
        response = client.get(EXPORT_URL.format(org=org.id))
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_the_export_emits_no_audit_row_of_its_own(self) -> None:
        org = _org()
        manager = _member(org, MANAGER)
        _seed(org, manager, 2)
        pattern = "%export%"
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM audit.event_log WHERE org_id = %s AND request_path LIKE %s",
                [str(org.id), pattern],
            )
            before = cursor.fetchone()[0]
        client = _client(manager)
        client.get(EXPORT_URL.format(org=org.id))
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM audit.event_log WHERE org_id = %s AND request_path LIKE %s",
                [str(org.id), pattern],
            )
            after = cursor.fetchone()[0]
        assert before == after == 0, "the export is a read — no audit emission"

    def test_the_bound_refuses_beyond_the_cap_with_a_typed_400(self, monkeypatch) -> None:
        from apps.core.views import audit_log as audit_log_view

        monkeypatch.setattr(audit_log_view, "AUDIT_EXPORT_MAX_ROWS", 2, raising=True) if hasattr(
            audit_log_view, "AUDIT_EXPORT_MAX_ROWS"
        ) else monkeypatch.setattr("apps.core.views.audit_log.AUDIT_EXPORT_MAX_ROWS", 2)
        org = _org()
        manager = _member(org, MANAGER)
        _seed(org, manager, 3)
        client = _client(manager)
        response = client.get(EXPORT_URL.format(org=org.id))
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "export_too_large" in str(response.json())
