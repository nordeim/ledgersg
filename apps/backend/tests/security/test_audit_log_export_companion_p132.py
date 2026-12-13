"""P132 / audit-2 M-07: the CSV export's companion disclosure
(RED-first).

The audit's finding: "changed_fields gap absent from CSV export
(disclosed) … 246 NULL-delta rows disclosed on API/UI but not in CSV
(strict-consumer compat rationale explicit) … Impact: CSV-based
auditors inherit the silent gap. Fix: companion disclosure (bundle
README or documented envelope-query convention); keep CSV bytes
stable."

The P127 disclosure lives in the API envelope
(``field_level_deltas_from``) and the settings-card banner; the CSV
export deliberately stayed byte-identical (a leading comment line
would break strict CSV consumers). The companion this file pins is
the **response header** — ``X-LedgerSG-Changed-Fields-From``: a
machine-readable signal a CSV consumer reads with ``curl -D``
without a single CSV byte moving. The byte-stability is pinned as an
executable gate: the digest of the canonical body is IDENTICAL with
the cutoff set and unset.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest
from django.db import connection
from django.test import override_settings
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

EXPORT_URL = "/api/v1/{org}/audit-log/export/"

MANAGER = {  # can_manage_org — the governance read gate
    "can_manage_org": True,
    "can_view_reports": True,
}


def _user(email: str) -> AppUser:
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P132x {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _org(name: str = "Companion Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T18LL{uuid.uuid4().hex[:8].upper()}",
    )


def _member(org: Organisation, role_flags: dict) -> AppUser:
    user = _user(f"cpx_{uuid.uuid4().hex[:8]}@example.com")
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


def _seed_rows(org, user, n: int = 2) -> None:
    for _stamp in range(n):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO audit.event_log
                    (org_id, user_id, action, entity_schema, entity_table,
                     entity_id, changed_fields, created_at)
                VALUES (%s, %s, 'UPDATE', 'invoicing', 'document', %s,
                        %s, %s)
                """,
                [str(org.id), str(user.id), str(uuid.uuid4()),
                 ["status"], datetime(2026, 12, 1, 9, 30, 0, tzinfo=UTC)],
            )


def _digest_of(payload: str) -> str | None:
    for line in payload.splitlines():
        if line.startswith("# digest:"):
            return line.split(":", 1)[1].strip()
    return None


class TestTheCompanionHeader:
    def test_the_export_carries_the_cutoff_header_when_set(
        self, settings,
    ):
        """THE audit row: a CSV consumer downloads the bundle from a
        host whose AUDIT_CHANGED_FIELDS_FROM is set — the response
        carries ``X-LedgerSG-Changed-Fields-From`` (the machine-
        readable companion: rows before the cutoff carry NULL deltas)."""
        org = _org()
        manager = _member(org, MANAGER)
        _seed_rows(org, manager)

        settings.AUDIT_CHANGED_FIELDS_FROM = "2027-01-01T00:00:00+00:00"
        response = _client(manager).get(EXPORT_URL.format(org=org.id))
        assert response.status_code == 200
        assert response.headers.get("X-LedgerSG-Changed-Fields-From") == (
            "2027-01-01T00:00:00+00:00"
        ), "the companion header must carry the host cutoff"

    def test_the_header_is_absent_on_full_coverage(self) -> None:
        """Full coverage = no disclosure: unset cutoff → NO header (the
        same None-means-full-coverage contract the API envelope rides)."""
        org = _org()
        manager = _member(org, MANAGER)
        _seed_rows(org, manager)

        with override_settings(AUDIT_CHANGED_FIELDS_FROM=None):
            response = _client(manager).get(EXPORT_URL.format(org=org.id))
        assert response.status_code == 200
        assert "X-LedgerSG-Changed-Fields-From" not in response.headers, (
            "no cutoff, no header — the honest full-coverage shape"
        )

    def test_the_csv_bytes_stay_stable_across_the_cutoff(self) -> None:
        """THE byte-stability gate (the audit's own "keep CSV bytes
        stable"): the canonical body's digest is IDENTICAL with the
        cutoff set and unset — the companion is the header, never the
        body. The strict CSV consumer's parse never changes."""
        org = _org()
        manager = _member(org, MANAGER)
        _seed_rows(org, manager, n=3)
        client = _client(manager)

        with override_settings(AUDIT_CHANGED_FIELDS_FROM=None):
            plain = client.get(EXPORT_URL.format(org=org.id))
            digest_plain = _digest_of(plain.content.decode())
        with override_settings(
            AUDIT_CHANGED_FIELDS_FROM="2027-06-01T00:00:00+00:00"
        ):
            cutoff = client.get(EXPORT_URL.format(org=org.id))
            digest_cutoff = _digest_of(cutoff.content.decode())

        assert digest_plain and digest_cutoff
        assert digest_plain == digest_cutoff, (
            "the CSV body must be byte-identical across the cutoff — "
            "the disclosure is the response header, never the body"
        )
        assert plain.content == cutoff.content, "the byte-stability pin"


class TestTheDocSurface:
    def test_the_api_guide_documents_the_companion(self) -> None:
        from pathlib import Path

        guide = (
            Path(__file__).resolve().parents[4] / "API_CLI_Usage_Guide.md"
        ).read_text(encoding="utf-8")
        assert "X-LedgerSG-Changed-Fields-From" in guide, (
            "the API guide must document the export's companion header "
            "(the envelope-query convention the audit asked for)"
        )
