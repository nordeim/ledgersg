"""P114 — the PDPA erasure fail-closed gate (audit 2's M-04).

R2-M-04 (re-validated 2026-12-07 against the P113 tree): the
erasure machinery anonymises in place (sound under PDPA s25) but
**no fail-closed rule evidences the IRAS floor** — nothing proves
`erase_contact` refuses a hard delete for a contact whose anchored
documents are still inside "5 years after the year of transaction"
(docs/PDPA_RETENTION_MATRIX.md rows 4/10/11). The DPO had no
answer to "when can I lawfully delete this customer entirely?".

The contract this file pins (the audit's own remedy — "409 +
retention-until date on blocked erase; anonymise-in-place
alternative; RED-first tests"):

- **Two modes** on the erase endpoint: `mode=anonymise` (the
  default — the P102 behavior, byte-identical, every existing test
  untouched) and `mode=delete` (the hard-erase request).
- **The floor rule** (the matrix's own words): a document is
  in-window until 5 years after the year of its transaction —
  ``retention_until = make_date(year(tax_point|issue) + 5, 12, 31)``;
  the contact's is the MAX across its documents.
- **In-window → 409** naming the blocking documents, each with its
  own retention-until, plus the anonymise alternative.
- **Past-floor → the hard delete executes**: documents + contact
  gone; the journal entry SURVIVES (SET_NULL semantics — the books
  keep their lines); the transmission log row SURVIVES (matrix row
  11: the delivery evidence IS the record); the DATA_DELETE audit
  row lands AFTER the delete (the trail outlives the rows).
- **The RESTRICT hazard mapped**: a past-floor document that still
  has payment allocations cannot be deleted — the same 409 with the
  allocation count (deleting would corrupt the payment trail).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.db import connection
from django.utils import timezone
from rest_framework import status

from apps.core.models import (
    AppUser,
    Contact,
    InvoiceDocument,
    Organisation,
    Role,
    UserOrganisation,
)
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

ERASE_URL = "/api/v1/{org}/invoicing/contacts/{contact}/erase/"

OWNER = {  # can_manage_org — the erase gate (the P102 OWNER shape)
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

VIEWER = {
    **dict.fromkeys(OWNER, False),
    "can_view_reports": True,
}


def _org(name: str = "P114 Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        uen=f"P114{uuid.uuid4().hex[:8]}",  # unique — the UEN column is UNIQUE
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )


def _member(org: Organisation, role_flags: dict) -> AppUser:
    import datetime as _dt

    user = AppUser.objects.create(
        email=f"p114_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P114 Member",
        is_active=True,
    )
    role = Role.objects.create(org=org, name=f"P114 {uuid.uuid4().hex[:6]}", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=_dt.datetime.now(),
        accepted_at=_dt.datetime.now(),
    )
    return user


def _client(user: AppUser):
    from rest_framework.test import APIClient
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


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
        "payment_terms_days": 30,
    }
    defaults.update(kwargs)
    return create_test_contact(org, **defaults)


def _doc(org, contact, *, issue, status_="SENT", number=None) -> InvoiceDocument:
    return create_test_invoice(
        org,
        contact,
        status=status_,
        issue_date=issue,
        due_date=issue + timedelta(days=30),
        document_number=number or f"INV-{uuid.uuid4().hex[:8].upper()}",
    )


# ---------------------------------------------------------------------------
# 1. the fail-closed gate: mode=delete inside the IRAS floor
# ---------------------------------------------------------------------------


class TestBlockedHardErase:
    def test_delete_mode_with_in_window_document_is_409_with_retention_until(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2026, 6, 1), status_="SENT")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT, r.content[:400]
        body = r.json()
        # the floor derivation: 2026 transaction → 2031-12-31
        assert body["retention_until"] == "2031-12-31"
        blocked = body["blocked_by"]
        assert isinstance(blocked, list) and len(blocked) == 1
        assert blocked[0]["document_date"] == "2026-06-01"
        assert blocked[0]["retention_until"] == "2031-12-31"
        assert body["alternative"] == "anonymise"
        # nothing was deleted — the contact + document survive the refusal
        contact.refresh_from_db()
        assert contact.email == "ahkow@example.com"

    def test_delete_mode_blocked_keeps_every_row(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        doc = _doc(org, contact, issue=date(2025, 12, 31), status_="APPROVED")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT
        assert InvoiceDocument.objects.filter(id=doc.id).exists()
        assert Contact.objects.filter(id=contact.id).exists()

    def test_blocked_by_lists_every_in_window_document(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2024, 3, 1), status_="SENT")
        _doc(org, contact, issue=date(2026, 8, 1), status_="SENT")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT
        body = r.json()
        # the contact's retention_until is the MAX (2026 → 2031-12-31)
        assert body["retention_until"] == "2031-12-31"
        assert len(body["blocked_by"]) == 2
        dates = sorted(d["document_date"] for d in body["blocked_by"])
        assert dates == ["2024-03-01", "2026-08-01"]


# ---------------------------------------------------------------------------
# 2. the past-floor hard delete
# ---------------------------------------------------------------------------


class TestPastFloorHardDelete:
    def test_delete_mode_past_floor_deletes_documents_and_contact(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        doc = _doc(org, contact, issue=date(2019, 2, 10), status_="SENT")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content[:400]
        body = r.json()
        assert body["mode"] == "delete"
        assert body["deleted"] is True
        assert not InvoiceDocument.objects.filter(id=doc.id).exists()
        assert not Contact.objects.filter(id=contact.id).exists()

    def test_hard_delete_keeps_the_journal_entry(self) -> None:
        """The books survive: document.journal_entry is SET_NULL — the
        journal lines (the GL truth) must outlive the document row."""
        from apps.core.models import FiscalPeriod, FiscalYear, JournalEntry

        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        doc = _doc(org, contact, issue=date(2018, 5, 1), status_="APPROVED")
        fy = FiscalYear.objects.create(
            org=org, label="FY2018", start_date=date(2018, 1, 1),
            end_date=date(2018, 12, 31), is_closed=False,
        )
        period = FiscalPeriod.objects.create(
            org=org, fiscal_year=fy, label="May 2018", period_number=5,
            start_date=date(2018, 5, 1), end_date=date(2018, 5, 31), is_open=True,
        )
        entry = JournalEntry.objects.create(
            org=org,
            fiscal_year=fy,
            fiscal_period=period,
            entry_number=1,
            entry_date=date(2018, 5, 1),
            source_type="MANUAL",
            narration="P114 past-floor journal",
            posted_by=actor,
            posted_at=timezone.now(),
        )
        # P243 companion: the v1.2.82 min-lines deferred trigger — the
        # committed fixture carries its balanced pair (the arm under
        # test is the SET_NULL survival, never the line count)
        from apps.core.models import Account, JournalLine
        acct_dr = Account.objects.create(
            org=org, code="1200", name="AR", account_type="ASSET",
            is_active=True,
        )
        acct_cr = Account.objects.create(
            org=org, code="4000", name="Revenue", account_type="REVENUE",
            is_active=True,
        )
        JournalLine.objects.create(
            entry=entry, org=org, line_number=1, account=acct_dr,
            description="p114 DR", debit=Decimal("10.00"),
            credit=Decimal("0"), base_debit=Decimal("10.00"),
            base_credit=Decimal("0"),
        )
        JournalLine.objects.create(
            entry=entry, org=org, line_number=2, account=acct_cr,
            description="p114 CR", debit=Decimal("0"),
            credit=Decimal("10.00"), base_debit=Decimal("0"),
            base_credit=Decimal("10.00"),
        )
        doc.journal_entry = entry
        doc.save()

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK
        entry.refresh_from_db()  # still there — SET_NULL only cleared doc side
        assert JournalEntry.objects.filter(id=entry.id).exists()
        assert not InvoiceDocument.objects.filter(id=doc.id).exists()

    def test_hard_delete_cascades_the_transmission_log_row(self) -> None:
        """The DB-level truth (validated this sprint): the transmission
        log's document FK is ON DELETE CASCADE in the raw SQL schema
        (the Django field is a plain UUIDField that hides it). The hard
        delete therefore takes the delivery-evidence rows with the
        document — the P114 plan's "survives" premise was WRONG at the
        DB level and this pin records the honest behavior. The DELETE
        audit row's old_data carries the deleted document numbers —
        THAT is the surviving evidence trail (append-only, outlives
        the rows)."""
        from apps.peppol.models import PeppolTransmissionLog

        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        doc = _doc(org, contact, issue=date(2019, 1, 15), status_="SENT")
        log = PeppolTransmissionLog.objects.create(
            org=org,
            document_id=doc.id,
            attempt_number=1,
            status="DELIVERED",
        )

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK
        # the CASCADE takes the log row with the document — the DB's
        # own semantics, pinned honestly
        assert not PeppolTransmissionLog.objects.filter(id=log.id).exists()
        # the surviving evidence: the append-only DELETE audit row
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT old_data FROM audit.event_log "
                "WHERE action = 'DELETE' AND entity_table = 'contact' "
                "AND entity_id = %s",
                [str(contact.id)],
            )
            row = cursor.fetchone()
        assert row is not None
        assert doc.document_number in row[0]

    def test_hard_delete_writes_the_data_delete_audit_row(self) -> None:
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2017, 7, 1), status_="SENT")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT action FROM audit.event_log "
                "WHERE entity_table = 'contact' AND entity_id = %s "
                "AND action = 'DELETE' LIMIT 1",
                [str(contact.id)],
            )
            row = cursor.fetchone()
        assert row is not None, "the DELETE audit row is missing"
        assert row[0] == "DELETE"

    def test_second_delete_on_deleted_contact_is_404(self) -> None:
        """The honest answer once the row is gone (unlike the anonymise
        path's calm no-op — the row no longer exists to be calm about)."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2016, 4, 1), status_="SENT")

        url = ERASE_URL.format(org=org.id, contact=contact.id)
        first = _client(actor).post(url, {"mode": "delete"}, format="json")
        assert first.status_code == status.HTTP_200_OK
        second = _client(actor).post(url, {"mode": "delete"}, format="json")
        assert second.status_code == status.HTTP_404_NOT_FOUND


# ---------------------------------------------------------------------------
# 3. the RESTRICT hazard + the derivation matrix + the compat pins
# ---------------------------------------------------------------------------


class TestAllocationHazardAndDerivation:
    def test_past_floor_document_with_allocations_is_409(self) -> None:
        """payment_allocation RESTRICTs the document delete — a paid
        document's trail can never be hard-deleted; mapped to the same
        409 with the allocation count."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2018, 6, 1), status_="APPROVED")
        # the allocation needs a payment; the minimal RESTRICT shape:
        # a row in banking.payment_allocation referencing the document
        from apps.core.models import Account, BankAccount, Payment, PaymentAllocation

        bank_gl = Account.objects.create(
            org=org, code="1000", name="P114 Bank GL",
            account_type="ASSET",
        )
        bank = BankAccount.objects.create(
            org=org,
            gl_account=bank_gl,
            account_name="P114 bank",
            bank_name="P114 Bank",
            account_number="001-114-114",
            currency="SGD",
            paynow_type=None,
            is_active=True,
        )
        payment = Payment.objects.create(
            org=org,
            contact=contact,
            bank_account=bank,
            payment_type="RECEIVED",
            payment_date=date(2018, 6, 10),
            amount="100.00",
            base_amount="100.00",
            currency="SGD",
        )
        doc = InvoiceDocument.objects.filter(org=org, contact=contact).first()
        PaymentAllocation.objects.create(
            org=org,
            payment=payment,
            document=doc,
            allocated_amount="100.00",
            base_allocated_amount="100.00",
        )

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT, r.content[:400]
        body = r.json()
        assert body.get("blocked_reason") == "payment_allocations"
        assert body["allocation_count"] == 1
        # the rows survive
        assert InvoiceDocument.objects.filter(id=doc.id).exists()

    def test_tax_point_date_overrides_issue_date_for_the_floor(self) -> None:
        """P108's earlier-of rule: the transaction year is the
        tax_point_date's when present."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        doc = _doc(org, contact, issue=date(2026, 3, 1), status_="SENT")
        InvoiceDocument.objects.filter(id=doc.id).update(tax_point_date=date(2019, 11, 5))

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        # the 2019 tax point puts the document past-floor (2024-12-31)
        assert r.status_code == status.HTTP_200_OK, r.content[:400]

    def test_anonymise_mode_reports_retention_until_too(self) -> None:
        """The transparency surface: even a granted anonymise answers
        'when does full deletion become lawful?'."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2026, 1, 1), status_="SENT")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "anonymise"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK
        body = r.json()
        assert body["retention_until"] == "2031-12-31"
        contact.refresh_from_db()
        assert contact.name.startswith("Anonymised")

    def test_default_mode_is_anonymise_backward_compatible(self) -> None:
        """No mode kwarg → the P102 behavior, byte-identical."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        doc = _doc(org, contact, issue=date(2026, 2, 1), status_="SENT")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK
        contact.refresh_from_db()
        doc.refresh_from_db()
        assert contact.name.startswith("Anonymised")
        assert contact.is_active is False
        assert InvoiceDocument.objects.filter(id=doc.id).exists()

    def test_viewer_cannot_delete(self) -> None:
        org = _org()
        actor = _member(org, VIEWER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2016, 1, 1), status_="SENT")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN
        assert Contact.objects.filter(id=contact.id).exists()
