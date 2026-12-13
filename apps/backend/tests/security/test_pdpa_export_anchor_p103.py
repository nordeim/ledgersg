"""P103/M-07 — the hash-anchored subject-access export (tamper evidence).

The independent audit's M-07 remainder: "tamper-evidence beyond RLS
(hash-anchored exports)". P102's subject-access export returns the
individual's holdings with no integrity anchor — nothing binds the
exported payload to the immutable audit trail, so a later dispute
("this is not what you sent me") has no evidence surface.

The contract this file pins (RED first, then GREEN):

- **The integrity block**: ``POST pdpa/subject-access/`` returns
  ``integrity: {algorithm: "sha256", digest: <64 hex>, payload:
  "subjects"}`` — the digest of the canonical JSON of the ``subjects``
  list (sort_keys, compact separators).
- **The anchor lands in the append-only trail**: the DATA_EXPORT audit
  row's ``new_data`` carries the digest — the 5-year immutable record
  IS the tamper evidence (a forged export cannot forge the trail's
  digest; a forged trail digest cannot match a re-derived payload).
- **The public verifier**: ``SubjectAccessService.verify_subject_access_
  export(subjects, digest)`` re-derives the digest — the
  later-dispute check.
- **The always-calm shape holds**: the stranger's export digests its
  empty list (200, same shape, count 0 — a digest of "[]" is still a
  digest; no enumeration).
- **The retention matrix rows (M-07a)**: the platform-wide schedule
  names the financial classes (journal/banking/GST/document/transmission
  log) — pinned in the pdpa-doc truth gate's extension (same sprint,
  another file).
"""

from __future__ import annotations

import hashlib
import json
import uuid

import pytest
from django.db import connection
from rest_framework.test import APIClient

from apps.core.models import AppUser, Contact, Organisation, Role, UserOrganisation
from apps.core.services.pdpa_service import SubjectAccessService
from tests.conftest import create_test_contact

pytestmark = pytest.mark.django_db

_PW = "testpassword123"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(), email=email, full_name=f"P103 {email}", is_active=True
    )
    user.set_password(_PW)
    user.save()
    return user


def _org(name: str = "Anchor Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )


def _member(org: Organisation, role_flags: dict, email: str | None = None) -> AppUser:
    user = _user(email or f"anchor_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(org=org, name=f"Role {uuid.uuid4().hex[:6]}", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=__import__("datetime").datetime.now(),
        accepted_at=__import__("datetime").datetime.now(),
    )
    return user


EXPORTER = {  # can_export_data + can_manage_org (the P102 export role)
    "can_manage_org": True,
    "can_manage_users": True,
    "can_manage_coa": True,
    "can_create_invoices": True,
    "can_approve_invoices": True,
    "can_void_invoices": True,
    "can_create_journals": True,
    "can_manage_banking": True,
    "can_file_gst": True,
    "can_view_reports": True,
    "can_export_data": True,
    "can_view_contact_pii": True,
}


def _client(user: AppUser) -> APIClient:
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _canonical_digest(payload) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
            "utf-8"
        )
    ).hexdigest()


def _contact(org: Organisation, **kwargs) -> Contact:
    defaults = {
        "contact_type": "CUSTOMER",
        "name": "Anchor Tan",
        "company_name": "Anchor Trading",
        "email": "anchor@example.com",
        "phone": "91234567",
        "address_line_1": "12 Anchor Road",
        "city": "Singapore",
        "postal_code": "659512",
        "uen": "T08LL1234A",
        "peppol_id": "0195:T08LL1234A",
        "payment_terms_days": 30,
    }
    defaults.update(kwargs)
    return create_test_contact(org, **defaults)


# ---------------------------------------------------------------------------
# the integrity block
# ---------------------------------------------------------------------------


class TestTheIntegrityBlock:
    def test_the_export_carries_the_digest(self, test_organisation) -> None:
        """The response's integrity block: sha256 over the canonical
        subjects list — re-derivable by the receiver."""
        member = _member(test_organisation, EXPORTER)
        _contact(test_organisation, email="anchor@example.com")

        response = _client(member).post(
            f"/api/v1/{test_organisation.id}/pdpa/subject-access/",
            {"email": "anchor@example.com"},
            format="json",
        )
        assert response.status_code == 200, response.content
        data = response.json()
        integrity = data.get("integrity")
        assert integrity, "the export must carry the integrity block (M-07b)"
        assert integrity["algorithm"] == "sha256"
        assert integrity["payload"] == "subjects"
        assert re_fullmatch_hex64(integrity["digest"])
        assert integrity["digest"] == _canonical_digest(data["subjects"])

    def test_the_verifier_re_derives(self, test_organisation) -> None:
        """SubjectAccessService.verify_subject_access_export: the public
        later-dispute check."""
        member = _member(test_organisation, EXPORTER)
        _contact(test_organisation, email="anchor@example.com")

        response = _client(member).post(
            f"/api/v1/{test_organisation.id}/pdpa/subject-access/",
            {"email": "anchor@example.com"},
            format="json",
        )
        data = response.json()
        digest = data["integrity"]["digest"]
        assert SubjectAccessService.verify_subject_access_export(data["subjects"], digest)
        tampered = [dict(s) for s in data["subjects"]]
        if tampered:
            tampered[0]["contact"] = {**tampered[0]["contact"], "email": "forged@x"}
        assert not SubjectAccessService.verify_subject_access_export(tampered, digest), (
            "a tampered payload must fail verification"
        )


def re_fullmatch_hex64(value) -> bool:
    import re as _re

    return bool(_re.fullmatch(r"[0-9a-f]{64}", value))


# ---------------------------------------------------------------------------
# the anchor in the trail
# ---------------------------------------------------------------------------


class TestTheAuditAnchor:
    def test_the_data_export_row_carries_the_digest(self, test_organisation) -> None:
        """The DATA_EXPORT audit row's new_data gains the digest — the
        append-only 5-year trail is the tamper evidence."""
        member = _member(test_organisation, EXPORTER)
        contact = _contact(test_organisation, email="anchor@example.com")

        response = _client(member).post(
            f"/api/v1/{test_organisation.id}/pdpa/subject-access/",
            {"email": "anchor@example.com"},
            format="json",
        )
        data = response.json()
        digest = data["integrity"]["digest"]

        with connection.cursor() as cur:
            cur.execute(
                """
                SELECT new_data FROM audit.event_log
                WHERE action = 'DATA_EXPORT' AND entity_table = 'contact'
                  AND entity_id = %s
                ORDER BY created_at DESC LIMIT 1
                """,
                [str(contact.id)],
            )
            row = cur.fetchone()
        assert row is not None, "the DATA_EXPORT audit row is missing"
        import json as _json

        new_data = row[0]
        if isinstance(new_data, str):  # the raw-JSON cursor shape
            new_data = _json.loads(new_data)
        assert new_data.get("digest") == digest, (
            f"the audit anchor must carry the export's digest (got {new_data})"
        )
        assert new_data.get("algorithm") == "sha256"


# ---------------------------------------------------------------------------
# the always-calm shape holds
# ---------------------------------------------------------------------------


class TestTheAlwaysCalmShapeHolds:
    def test_the_stranger_digests_the_empty_list(self, test_organisation) -> None:
        """The stranger's export: 200, count 0, the same integrity
        block (the digest of the empty list) — no enumeration."""
        member = _member(test_organisation, EXPORTER)

        response = _client(member).post(
            f"/api/v1/{test_organisation.id}/pdpa/subject-access/",
            {"email": "stranger-never-registered@example.com"},
            format="json",
        )
        assert response.status_code == 200, response.content
        data = response.json()
        assert data["count"] == 0
        assert data["integrity"]["digest"] == _canonical_digest([])
