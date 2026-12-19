"""P127 — the changed_fields window disclosure (audit 2's H-05).

The 2026-12-07 independent audit (report 2, H-05): "246 historical
audit rows permanently lack field-level deltas. … Forward posture
correct; UI crash fixed defensively. Fix by disclosing the window in
docs + UI banner and gating new rows. Compliance: PDPA
access/correction, IRAS 5-year records."

The pre-P105 rows' NULLs were backfilled to '{}' at P106 (correct
forward posture — the NULLs themselves are unrecoverable), but a
reader of the historical window cannot distinguish "no fields
changed" from "the column did not exist". The P127 remedy is
DISCLOSURE at three seams:

- **The host-level cutoff** — the ``AUDIT_CHANGED_FIELDS_FROM``
  setting (an ISO-8601 instant, blank = unset = full coverage): the
  P105/P106 deployment boundary each host pins for itself;
- **The read surface** — ``GET /api/v1/{org}/audit-log/`` carries
  ``field_level_deltas_from`` in BOTH envelope shapes (the P24
  back-compat no-limit shape AND the paginated one via
  ``page_envelope``'s P26/BE-M4 ``extra`` hook — additive; no other
  endpoint changes; the CSV export stays byte-identical — a leading
  comment line would break strict CSV consumers, so the disclosure
  lives in the list envelope, the UI banner, and the docs);
- **The gating pin** — every NEW event row carries a NON-NULL
  ``changed_fields`` (the P106 ``SET NOT NULL DEFAULT '{}'`` + the
  writers' diff): "gating new rows", sealed by test.
"""

from __future__ import annotations

import uuid

import pytest
from django.db import connection
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import Account, AppUser, AuditEventLog, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

AUDIT_URL = "/api/v1/{org}/audit-log/"

MANAGER = {  # can_manage_org — the governance read gate
    "can_manage_org": True,
    "can_view_reports": True,
}


# ---------------------------------------------------------------------------
# helpers (the P105 read-view pattern)
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(), email=email, full_name=f"P127 {email}", is_active=True
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _org(name: str = "P127 Disclosure Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T04LL{uuid.uuid4().hex[:8].upper()}",
    )


def _manager(org: Organisation) -> AppUser:
    user = _user(f"p127_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(org=org, name=f"Manager {uuid.uuid4().hex[:6]}", **MANAGER)
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True,
        invited_at=timezone.now(), accepted_at=timezone.now(),
    )
    return user


def _client(user: AppUser) -> APIClient:
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _seed_event(org_id) -> None:
    """One audit row so the envelope has something to list."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO audit.event_log
                (org_id, user_id, action, entity_schema, entity_table, entity_id,
                 changed_fields, ip_address, user_agent, request_path, created_at)
            VALUES (%s, NULL, 'UPDATE', 'invoicing', 'document', %s,
                    %s, '192.0.2.10', 'p127-probe/1.0', '/api/v1/test/', NOW())
            """,
            [str(org_id), str(uuid.uuid4()), ["status"]],
        )


# ---------------------------------------------------------------------------
# A. the envelope's disclosure key
# ---------------------------------------------------------------------------


class TestTheDisclosureKey:
    def test_the_unlimited_envelope_carries_null_when_unset(self) -> None:
        org = _org()
        _seed_event(org.id)
        client = _client(_manager(org))

        # pin the ambient explicitly (the dev .env's value would
        # otherwise leak through decouple): the VIEW's null behavior
        with override_settings(AUDIT_CHANGED_FIELDS_FROM=None):
            data = client.get(AUDIT_URL.format(org=org.id)).json()

        assert data["count"] >= 1
        assert "field_level_deltas_from" in data, (
            "the no-limit envelope must carry the disclosure key "
            "(audit 2's H-05: 'disclosing the window in docs + UI banner')"
        )
        assert data["field_level_deltas_from"] is None, (
            "unset = full coverage = no disclosure (the blank-is-unset idiom)"
        )

    def test_the_unlimited_envelope_carries_the_host_cutoff_when_set(self) -> None:
        org = _org()
        _seed_event(org.id)
        client = _client(_manager(org))

        with override_settings(AUDIT_CHANGED_FIELDS_FROM="2026-12-06T00:00:00+00:00"):
            data = client.get(AUDIT_URL.format(org=org.id)).json()

        assert data["field_level_deltas_from"] == "2026-12-06T00:00:00+00:00"

    def test_the_paginated_envelope_carries_the_key_too(self) -> None:
        org = _org()
        _seed_event(org.id)
        client = _client(_manager(org))

        with override_settings(AUDIT_CHANGED_FIELDS_FROM="2026-12-06T00:00:00+00:00"):
            data = client.get(
                AUDIT_URL.format(org=org.id), {"limit": 5, "offset": 0}
            ).json()

        assert "field_level_deltas_from" in data, (
            "the paginated shape (page_envelope's extra hook, P26/BE-M4) "
            "must carry the same disclosure"
        )
        assert data["field_level_deltas_from"] == "2026-12-06T00:00:00+00:00"

    def test_the_csv_export_stays_byte_identical(self) -> None:
        """The disclosure lives in the LIST envelope + the UI + the docs —
        never in the CSV (a leading comment line would break strict CSV
        consumers; a PDPA export's cells must stay exactly as they were)."""
        org = _org()
        _seed_event(org.id)
        client = _client(_manager(org))

        plain = client.get(f"{AUDIT_URL.format(org=org.id)}export/").content
        with override_settings(AUDIT_CHANGED_FIELDS_FROM="2026-12-06T00:00:00+00:00"):
            disclosed = client.get(f"{AUDIT_URL.format(org=org.id)}export/").content

        assert plain == disclosed


# ---------------------------------------------------------------------------
# B. the gating pin ("gating new rows" — the P106 posture, sealed)
# ---------------------------------------------------------------------------


class TestTheGatingPin:
    def test_every_new_row_carries_a_non_null_changed_fields(self) -> None:
        """The writers' diff: an UPDATE emission computes the changed
        fields; a CREATE carries the empty array — NULL is impossible
        (the P106 SET NOT NULL DEFAULT '{}')."""
        org = _org()
        account = Account.objects.filter(org=org).first() or _account(org)

        account.name = "P127 rename"
        account.save(update_fields=["name"])

        rows = list(
            AuditEventLog.objects.filter(entity_table="account", entity_id=account.id)
        )
        assert rows, "the P126 trigger landed no row"
        for row in rows:
            assert row.changed_fields is not None, (
                "a NEW row must never carry NULL changed_fields (H-05's "
                "'gating new rows')"
            )
        update_rows = [r for r in rows if r.action == "UPDATE"]
        assert update_rows and "name" in (update_rows[-1].changed_fields or [])

    def test_a_raw_null_insert_is_refused_by_the_constraint(self) -> None:
        """The P106 NOT NULL: even a direct write cannot reintroduce the
        NULL window."""
        org = _org()
        with (
            pytest.raises(Exception, match="null value|not-null|changed_fields"),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                """
                INSERT INTO audit.event_log
                    (org_id, user_id, action, entity_schema, entity_table,
                     entity_id, changed_fields, ip_address, user_agent,
                     request_path, created_at)
                VALUES (%s, NULL, 'UPDATE', 'invoicing', 'document', %s,
                        NULL, '192.0.2.10', 'p127-probe/1.0',
                        '/api/v1/test/', NOW())
                """,
                [str(org.id), str(uuid.uuid4())],
            )

    def test_the_append_event_writer_computes_the_diff(self) -> None:
        """The app-level writer (P106/H-05's own backfill author) computes
        the changed-field diff for old/new payloads — the forward
        posture the audit called 'correct'."""
        org = _org()
        user = _manager(org)

        row_id = AuditEventLog.emit(
            user_id=user.id,
            action="UPDATE",
            entity_schema="core",
            entity_table="user_organisation",
            entity_id=UserOrganisation.objects.get(user=user, org=org).id,
            old_data={"role": "Member"},
            new_data={"role": "Admin"},
        )
        row = AuditEventLog.objects.get(id=row_id)
        assert row.changed_fields == ["role"]


def _account(org: Organisation) -> Account:
    """An account for orgs without the CoA seed (the direct-write path)."""
    return Account.objects.create(
        org=org,
        code="4999",
        name="P127 Fixture Account",
        account_type="INCOME",
    )
