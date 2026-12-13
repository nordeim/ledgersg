"""P102/M-03 — the PDPA batch.

The independent audit's M-03 ("No dedicated PDPA surface evidenced",
Medium/Open-Reasoned): no consent/DNC records, no subject access-correction
export, no masking policy, no PII retention schedule — while contacts hold
names, emails, addresses, UENs. Confirmed in code this session: the word
"PDPA" appears in exactly one production file (the bank serializer's NRIC
mask); the subject-rights surface is absent at every layer.

The contract this file pins (RED first, then GREEN):

- **Consent records**: ``POST contacts/{id}/consents/`` grants a live
  MARKETING consent for a channel (one live consent per
  (contact, purpose, channel) — a fresh grant supersedes the predecessor,
  the partial unique index backstops the race); ``POST
  .../consents/{id}/withdraw/`` stamps ``withdrawn_at`` + the reason (a
  RECORD, never a row delete); the list shows the live + the history; the
  grant/withdraw emit the ``CONSENT_GRANT`` / ``CONSENT_WITHDRAW`` audit
  rows (entity = the consent record, the org derived from its own row).
- **The DNC clearance seam**: ``GET .../marketing-clearance/?channel=`` is
  cleared ONLY with a live marketing consent for that channel AND the
  contact's ``do_not_contact`` flag unset — the typed reasons
  (``consent_missing`` / ``do_not_contact``) name whichever gate blocked.
- **The subject-access export**: ``POST pdpa/subject-access/`` (POST, never
  a GET — the identifier never lands in a URL) returns the individual's
  holdings: the full PII profile of every contact matching the email, the
  consent history, the document headers, the payment headers — plus the
  ``DATA_EXPORT`` audit row per matched contact. A stranger's email is
  ALWAYS-CALM 200 with the same shape (no enumeration); the surface is
  ``can_export_data``-gated.
- **The retention-floor-aware erasure**: ``POST contacts/{id}/erase/``
  redacts the PII columns (email/phone/fax/website/address/city/state/
  postal/notes → NULL, name → ``Anonymised <id8>``, is_active → false)
  while KEEPING what the IRAS 5-year floor requires (uen, gst_reg_number,
  peppol_id, the AR/AP links, every document/payment row the contact
  anchors); the consents are withdrawn en bloc; the ``DATA_ERASE`` audit
  row carries the redacted field LIST, never the values; a second erase is
  calm; the surface is ``can_manage_org``-gated.
- **Role-based PII masking**: the Viewer-equivalent role
  (``can_view_contact_pii`` false) reads MASKED contact email/phone (the
  ``j***@…`` / ``9***…`` shapes) on the list AND the detail; the full-Pii
  role reads the true values; a masked echo through PATCH is REJECTED (the
  H-04b ``*`` guard, now enforced for contacts); ``common.masking`` carries
  the one ``mask_email`` / ``mask_phone`` / ``mask_nric`` trio (the NRIC
  mask moved from the bank serializer, byte-identical).
- **The retention purge**: the beat task deletes capability-token rows
  expired more than 30 days past; the LIVE rows survive.
- **The DB truth (schema v1.2.11)**: ``core.consent_record`` with the
  one-live-consent partial unique index; ``invoicing.contact.do_not_contact``
  + ``core.role.can_view_contact_pii`` columns; the audit action vocabulary
  admits ``CONSENT_GRANT`` / ``CONSENT_WITHDRAW`` / ``DATA_EXPORT`` /
  ``DATA_ERASE``; ``append_event``'s entity-shape whitelist admits
  ``('invoicing','contact')`` and ``('core','consent_record')`` while still
  refusing a non-vocabulary action (the 42501 pin).
"""

from __future__ import annotations

import uuid
from datetime import timedelta

import pytest
from django.db import connection
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, Contact, Organisation, Role, UserOrganisation
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

_PW = "testpassword123"

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P102 {email}",
        is_active=True,
    )
    user.set_password(_PW)
    user.save()
    return user


def _org(name: str = "PDPA Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )


def _member(org: Organisation, role_flags: dict, email: str | None = None) -> AppUser:
    user = _user(email or f"member_{uuid.uuid4().hex[:8]}@example.com")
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


def _client(user: AppUser) -> APIClient:
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


OWNER = {  # can_manage_org + can_export_data (the full-trust probe role)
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

VIEWER = {  # the read-only role: neither manage nor export nor PII
    **{k: False for k in OWNER if k != "can_view_reports"},
    "can_view_reports": True,
}

CONTACT_PII_FIELDS = (
    "email",
    "phone",
    "fax",
    "website",
    "address_line_1",
    "address_line_2",
    "city",
    "state_province",
    "postal_code",
    "notes",
)


def _contact(org: Organisation, **kwargs) -> Contact:
    defaults = {
        "contact_type": "CUSTOMER",
        "name": "Tan Ah Kow",
        "company_name": "Ah Kow Trading",
        "email": "ahkow@example.com",
        "phone": "91234567",
        "address_line_1": "12 Jalan Bukit",
        "city": "Singapore",
        "postal_code": "659512",
        "uen": "T08LL1234A",
        "peppol_id": "0195:T08LL1234A",
        "notes": "prefers delivery before noon",
        "payment_terms_days": 30,
    }
    defaults.update(kwargs)
    return create_test_contact(org, **defaults)


def _audit_count(action: str, entity_table: str, entity_id) -> int:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT count(*) FROM audit.event_log "
            "WHERE action = %s AND entity_table = %s AND entity_id = %s",
            [action, entity_table, str(entity_id)],
        )
        return cursor.fetchone()[0]


# ---------------------------------------------------------------------------
# 1. the consent contract
# ---------------------------------------------------------------------------


class TestConsentContract:
    def test_grant_creates_the_live_consent(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        r = _client(actor).post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "EMAIL", "source": "web-form"},
            format="json",
        )
        assert r.status_code == status.HTTP_201_CREATED, r.content[:200]
        body = r.json()
        assert body["purpose"] == "MARKETING"
        assert body["channel"] == "EMAIL"
        assert body["withdrawn_at"] is None
        assert body["superseded_at"] is None

    def test_second_grant_supersedes_the_predecessor(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        client = _client(actor)
        first = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "EMAIL"},
            format="json",
        ).json()
        second = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "EMAIL"},
            format="json",
        )
        assert second.status_code == status.HTTP_201_CREATED
        # the predecessor row is superseded (the one-live-consent doctrine)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT superseded_at IS NOT NULL FROM core.consent_record WHERE id = %s",
                [str(first["id"])],
            )
            assert cursor.fetchone()[0] is True

    def test_withdraw_stamps_and_audits(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        client = _client(actor)
        row = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "SMS"},
            format="json",
        ).json()
        r = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/{row['id']}/withdraw/",
            {"reason": "customer called to opt out"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content[:200]
        assert _audit_count("CONSENT_WITHDRAW", "consent_record", row["id"]) == 1

    def test_list_shows_live_and_history(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        client = _client(actor)
        first = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "EMAIL"},
            format="json",
        ).json()
        client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/{first['id']}/withdraw/",
            {"reason": "opt-out"},
            format="json",
        )
        client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "PHONE"},
            format="json",
        )
        r = client.get(f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/")
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        rows = body["results"] if isinstance(body, dict) else body
        assert len(rows) == 2  # the withdrawn EMAIL row + the live PHONE row

    def test_grant_audits_on_the_consent_entity(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        row = (
            _client(actor)
            .post(
                f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
                {"purpose": "MARKETING", "channel": "EMAIL"},
                format="json",
            )
            .json()
        )
        assert _audit_count("CONSENT_GRANT", "consent_record", row["id"]) == 1

    def test_viewer_reads_but_cannot_grant(self) -> None:
        org = _org()
        viewer = _member(org, VIEWER)
        contact = _contact(org)
        client = _client(viewer)
        r = client.get(f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/")
        assert r.status_code == status.HTTP_200_OK
        r = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "EMAIL"},
            format="json",
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# 2. the DNC clearance seam
# ---------------------------------------------------------------------------


class TestMarketingClearance:
    def test_email_cleared_with_live_consent(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        client = _client(actor)
        client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "EMAIL"},
            format="json",
        )
        r = client.get(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/marketing-clearance/",
            {"channel": "EMAIL"},
        )
        assert r.status_code == status.HTTP_200_OK
        assert r.json()["cleared"] is True

    def test_sms_without_consent_is_blocked(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        r = _client(actor).get(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/marketing-clearance/",
            {"channel": "SMS"},
        )
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        assert body["cleared"] is False
        assert "consent_missing" in body["reasons"]

    def test_do_not_contact_blocks_every_channel(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org, do_not_contact=True)
        client = _client(actor)
        client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "PHONE"},
            format="json",
        )
        r = client.get(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/marketing-clearance/",
            {"channel": "PHONE"},
        )
        body = r.json()
        assert body["cleared"] is False
        assert "do_not_contact" in body["reasons"]


# ---------------------------------------------------------------------------
# 3. the subject-access export
# ---------------------------------------------------------------------------


class TestSubjectAccessExport:
    def test_report_carries_pii_consents_documents_payments(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        create_test_invoice(org, contact, status="SENT", document_number="INV-00001")
        client = _client(actor)
        client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "EMAIL"},
            format="json",
        )
        r = client.post(
            f"/api/v1/{org.id}/pdpa/subject-access/",
            {"email": "ahkow@example.com"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content[:300]
        body = r.json()
        subjects = body.get("subjects", body.get("results", []))
        assert len(subjects) == 1
        subject = subjects[0]
        assert subject["contact"]["email"] == "ahkow@example.com"
        assert subject["contact"]["phone"] == "91234567"
        assert len(subject["consents"]) == 1
        assert subject["consents"][0]["channel"] == "EMAIL"
        assert len(subject["documents"]) == 1
        assert subject["documents"][0]["document_number"] == "INV-00001"
        assert isinstance(subject["payments"], list)
        assert _audit_count("DATA_EXPORT", "contact", contact.id) == 1

    def test_stranger_email_is_always_calm(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        _contact(org)  # exists, different address
        r = _client(actor).post(
            f"/api/v1/{org.id}/pdpa/subject-access/",
            {"email": "stranger@example.com"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        subjects = body.get("subjects", body.get("results", []))
        assert subjects == []
        with connection.cursor() as cursor:
            cursor.execute("SELECT count(*) FROM audit.event_log WHERE action = 'DATA_EXPORT'")
            assert cursor.fetchone()[0] == 0

    def test_viewer_without_export_flag_is_forbidden(self) -> None:
        org = _org()
        viewer = _member(org, VIEWER)
        r = _client(viewer).post(
            f"/api/v1/{org.id}/pdpa/subject-access/",
            {"email": "ahkow@example.com"},
            format="json",
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# 4. the retention-floor-aware erasure
# ---------------------------------------------------------------------------


class TestErasure:
    def test_erase_redacts_pii_and_keeps_the_floor(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        invoice = create_test_invoice(org, contact, status="SENT", document_number="INV-00002")
        client = _client(actor)
        client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/consents/",
            {"purpose": "MARKETING", "channel": "EMAIL"},
            format="json",
        )
        r = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/erase/",
            {},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content[:300]
        contact.refresh_from_db()
        assert contact.email in (None, "")
        assert contact.phone in (None, "")
        assert contact.address_line_1 in (None, "")
        assert contact.notes in (None, "")
        assert contact.name.startswith("Anonymised")
        assert contact.is_active is False
        # the IRAS floor: the business identifiers + the financial rows survive
        assert contact.uen == "T08LL1234A"
        assert contact.peppol_id == "0195:T08LL1234A"
        invoice.refresh_from_db()
        assert invoice.contact_id == contact.id
        # the consents are withdrawn en bloc
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM core.consent_record "
                "WHERE contact_id = %s AND withdrawn_at IS NULL AND superseded_at IS NULL",
                [str(contact.id)],
            )
            assert cursor.fetchone()[0] == 0

    def test_erase_audit_row_carries_the_field_list_not_the_values(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _client(actor).post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/erase/", {}, format="json"
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT old_data, new_data FROM audit.event_log "
                "WHERE action = 'DATA_ERASE' AND entity_table = 'contact' AND entity_id = %s",
                [str(contact.id)],
            )
            row = cursor.fetchone()
            assert row is not None, "the DATA_ERASE audit row is missing"
            old_data, new_data = row
            blob = f"{old_data} {new_data}"
            assert "ahkow@example.com" not in blob  # the values never ride the audit trail
            assert "91234567" not in blob

    def test_erase_is_calm_and_idempotent(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        client = _client(actor)
        r1 = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/erase/", {}, format="json"
        )
        r2 = client.post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/erase/", {}, format="json"
        )
        assert r1.status_code == status.HTTP_200_OK
        assert r2.status_code == status.HTTP_200_OK
        assert _audit_count("DATA_ERASE", "contact", contact.id) == 1  # one row, not two

    def test_erase_is_manager_gated(self) -> None:
        org = _org()
        viewer = _member(org, VIEWER)
        contact = _contact(org)
        r = _client(viewer).post(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/erase/", {}, format="json"
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# 5. the role-based PII masking
# ---------------------------------------------------------------------------


class TestPiiMasking:
    def test_viewer_reads_masked_contact_list_and_detail(self) -> None:
        org = _org()
        viewer = _member(org, VIEWER)
        contact = _contact(org)
        client = _client(viewer)
        listing = client.get(f"/api/v1/{org.id}/invoicing/contacts/")
        assert listing.status_code == status.HTTP_200_OK
        rows = listing.json()["results"]
        assert rows[0]["email"].startswith("a") and "*" in rows[0]["email"]
        assert "*" in rows[0]["phone"]
        detail = client.get(f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/")
        assert detail.status_code == status.HTTP_200_OK
        body = detail.json()
        assert "*" in body["email"]
        assert "*" in body["phone"]

    def test_pii_role_reads_the_true_values(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        r = _client(actor).get(f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/")
        body = r.json()
        assert body["email"] == "ahkow@example.com"
        assert body["phone"] == "91234567"

    def test_masked_echo_through_patch_is_rejected(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        r = _client(actor).patch(
            f"/api/v1/{org.id}/invoicing/contacts/{contact.id}/",
            {"email": "a***@example.com"},
            format="json",
        )
        assert r.status_code == status.HTTP_400_BAD_REQUEST
        contact.refresh_from_db()
        assert contact.email == "ahkow@example.com"

    def test_mask_email_shape(self) -> None:
        from common.masking import mask_email

        assert mask_email("ahkow@example.com") == "a***@example.com"
        assert mask_email("ab@example.com") == "a***@example.com"
        assert mask_email("") == ""
        assert mask_email(None) is None

    def test_mask_phone_shape(self) -> None:
        from common.masking import mask_phone

        # the NRIC style: first char + (len-4) stars + last 3
        assert mask_phone("91234567") == "9****567"
        assert mask_phone("") == ""
        assert mask_phone(None) is None

    def test_mask_nric_unchanged_from_the_bank_seam(self) -> None:
        from common.masking import mask_nric

        # the H-04b shape verbatim (first char + (len-4) stars + last 3)
        assert mask_nric("S1234567A") == "S*****67A"
        assert mask_nric("123") == "***"
        assert mask_nric(None) is None


# ---------------------------------------------------------------------------
# 6. the retention purge (the first enforced matrix row)
# ---------------------------------------------------------------------------


class TestTokenPurge:
    def _expired_token_row(self, user, table: str, days_expired: int) -> None:
        from django.utils import timezone

        expired_at = timezone.now() - timedelta(days=days_expired)
        with connection.cursor() as cursor:
            cursor.execute(
                f"INSERT INTO {table} (user_id, token_hash, expires_at, used_at) "  # noqa: S608
                "VALUES (%s, %s, %s, NOW())",
                [str(user.id), uuid.uuid4().hex, expired_at],
            )

    def test_purge_deletes_stale_token_rows(self) -> None:
        from apps.core.tasks import purge_expired_pdpa_tokens

        user = _user("purge-probe@example.com")
        self._expired_token_row(user, "core.password_reset_token", 45)
        self._expired_token_row(user, "core.email_verification_token", 45)
        deleted = purge_expired_pdpa_tokens()
        assert deleted >= 2
        with connection.cursor() as cursor:
            for table in ("core.password_reset_token", "core.email_verification_token"):
                cursor.execute(f"SELECT count(*) FROM {table} WHERE user_id = %s", [str(user.id)])  # noqa: S608
                assert cursor.fetchone()[0] == 0

    def test_purge_keeps_live_tokens(self) -> None:
        from apps.core.tasks import purge_expired_pdpa_tokens

        user = _user("purge-live@example.com")
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO core.password_reset_token (user_id, token_hash, expires_at) "
                "VALUES (%s, %s, NOW() + INTERVAL '10 minutes')",
                [str(user.id), uuid.uuid4().hex],
            )
        purge_expired_pdpa_tokens()
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM core.password_reset_token WHERE user_id = %s",
                [str(user.id)],
            )
            assert cursor.fetchone()[0] == 1


# ---------------------------------------------------------------------------
# 7. the schema shape (v1.2.11) + the audit vocabulary
# ---------------------------------------------------------------------------


class TestSchemaShape:
    def test_consent_table_and_live_index_present(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema = 'core' AND table_name = 'consent_record'"
            )
            assert cursor.fetchone()[0] == 1
            cursor.execute(
                "SELECT count(*) FROM pg_indexes WHERE indexname = 'uq_consent_record_live'"
            )
            assert cursor.fetchone()[0] == 1

    def test_contact_do_not_contact_column_present(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema = 'invoicing' AND table_name = 'contact' "
                "AND column_name = 'do_not_contact'"
            )
            assert cursor.fetchone()[0] == 1

    def test_role_can_view_contact_pii_column_present(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM information_schema.columns "
                "WHERE table_schema = 'core' AND table_name = 'role' "
                "AND column_name = 'can_view_contact_pii'"
            )
            assert cursor.fetchone()[0] == 1

    def test_append_event_accepts_the_new_entities(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        with connection.cursor() as cursor:
            # the consent-entity emission: the org derives from the row itself
            cursor.execute(
                "INSERT INTO core.consent_record "
                "(org_id, contact_id, purpose, channel, granted_at) "
                "VALUES (%s, %s, 'MARKETING', 'EMAIL', NOW()) RETURNING id",
                [str(org.id), str(contact.id)],
            )
            consent_id = cursor.fetchone()[0]
            cursor.execute(
                "SELECT audit.append_event(%s, 'CONSENT_GRANT', 'core', 'consent_record', %s)",
                [str(actor.id), str(consent_id)],
            )
            assert cursor.fetchone()[0] > 0
            # the contact-entity emission (the DATA_EXPORT shape)
            cursor.execute(
                "SELECT audit.append_event(%s, 'DATA_EXPORT', 'invoicing', 'contact', %s)",
                [str(actor.id), str(contact.id)],
            )
            assert cursor.fetchone()[0] > 0

    def test_append_event_still_refuses_a_non_vocabulary_action(self) -> None:
        from django.db.utils import ProgrammingError

        user = _user("vocab-refuse-p102@example.com")
        with (
            connection.cursor() as cursor,
            pytest.raises(ProgrammingError, match="auth-shape vocabulary"),
        ):
            cursor.execute(
                "SELECT audit.append_event(%s, 'SPAM', 'core', 'app_user', %s)",
                [str(user.id), str(user.id)],
            )
