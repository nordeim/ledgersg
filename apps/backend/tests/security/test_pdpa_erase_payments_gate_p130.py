"""P130 / audit-1 F-04: the PDPA hard-erase PAYMENTS pre-check (RED-first).

The audit's finding: the fail-closed gate evaluates (a) allocations on
the contact's documents and (b) the 5-year floor of the contact's
documents — ``banking.payment`` rows still referencing the contact (an
unallocated deposit, or a payment on a contact with no documents) are
NOT checked. ``contact.delete()`` then raises Django's
``RestrictedError`` (the DDL: ``banking.payment.contact_id UUID NOT
NULL REFERENCES invoicing.contact(id)`` — NO ACTION) and the erase
view's only typed catch is ``RetentionFloorBlockedError`` — the
operator gets an opaque 500 instead of the designed 409.

The contract this file pins (the audit's own remedy):
- **payments referencing the contact → the typed 409** with
  ``blocked_reason == "payments"`` + the payment count + the payment
  dates + the SAME retention derivation (payments are financial
  records — "5 years after the year of transaction");
- **every row survives the blocked erase** (fail-closed inertness);
- **the no-payment past-floor contact still deletes** (the inertness
  pin — the P114 behavior unchanged).
"""

import uuid
from datetime import date, timedelta

import pytest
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
from tests.conftest import create_test_contact, create_test_invoice, mint_refresh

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


def _org(name: str = "P130 Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        uen=f"P130{uuid.uuid4().hex[:8]}",  # unique — the UEN column is UNIQUE
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )


def _member(org: Organisation, role_flags: dict) -> AppUser:

    user = AppUser.objects.create(
        email=f"p130_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P130 Member",
        is_active=True,
    )
    role = Role.objects.create(org=org, name=f"P130 {uuid.uuid4().hex[:6]}", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return user


def _client(user: AppUser):
    from rest_framework.test import APIClient

    client = APIClient()
    refresh = mint_refresh(user)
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


def _bank(org) -> "object":
    """The minimal RESTRICT shape — a bank account row for the payment
    (the account code: numeric-only per chk_code_format)."""
    from apps.core.models import Account, BankAccount

    bank_gl = Account.objects.create(
        org=org, code=f"{1300 + uuid.uuid4().int % 900:04d}{uuid.uuid4().int % 100:02d}",
        name="P130 Bank GL",
        account_type="ASSET",
    )
    return BankAccount.objects.create(
        org=org,
        gl_account=bank_gl,
        account_name="P130 bank",
        bank_name="P130 Bank",
        account_number=f"001-{uuid.uuid4().int % 100000:05d}",
        currency="SGD",
        paynow_type=None,
        is_active=True,
    )


def _unallocated_deposit(org, contact, *, payment_date, seq=1) -> "object":
    """F-04's own instrument: a payment referencing the contact with NO
    document, NO allocation — the unallocated deposit class the audit
    names (or any payment on a contact with no documents)."""
    from apps.core.models import Payment

    return Payment.objects.create(
        org=org,
        contact=contact,
        bank_account=_bank(org),
        payment_type="RECEIVED",
        payment_number=f"PAY-P130-{uuid.uuid4().hex[:10]}-{seq}",
        payment_date=payment_date,
        amount="100.00",
        base_amount="100.00",
        currency="SGD",
    )


# ---------------------------------------------------------------------------
# 1. the RED rows — the payment FK hazard (currently the opaque 500)
# ---------------------------------------------------------------------------


class TestPaymentsHazard:
    def test_unallocated_deposit_without_documents_is_409_payments(self) -> None:
        """THE audit row: a contact whose ONLY referencing row is the
        unallocated payment — no documents, no allocations. The docs
        checks pass vacuously; contact.delete() raises RestrictedError
        (the current tree: the opaque 500). The gate must fail CLEAN:
        the typed 409 with the payment reason + count + date + the
        payment-derived retention-until (2018 + 5 = 2023-12-31)."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _unallocated_deposit(org, contact, payment_date=date(2018, 6, 10))

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT, r.content[:400]
        body = r.json()
        assert body.get("blocked_reason") == "payments", body
        assert body["payment_count"] == 1, body
        assert body["payment_dates"] == ["2018-06-10"], body
        assert body["retention_until"] == "2023-12-31", body
        # P336/D1: the ONE typed envelope — the 409's error dict carries
        # the contract's details key (the blocking facts stay top-level)
        assert body["error"] == {
            "code": "retention_floor_blocked",
            "message": body["error"]["message"],
            "details": {},
        }, body

    def test_payment_on_contact_with_past_floor_documents_is_409_payments(self) -> None:
        """The mixed row: the docs floor passes (2018 < today-5y), the
        allocation check passes (zero allocations) — the payment FK is
        the blocker the audit says the current tree 500s on."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2018, 5, 1), status_="SENT")
        _unallocated_deposit(org, contact, payment_date=date(2018, 6, 10))

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT, r.content[:400]
        body = r.json()
        assert body.get("blocked_reason") == "payments", body
        assert body["payment_count"] == 1, body

    def test_recent_payment_derives_the_later_floor(self) -> None:
        """The same retention derivation as the documents: 5 years after
        the year of the EARLIEST payment (2024 + 5 = 2029-12-31)."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _unallocated_deposit(org, contact, payment_date=date(2024, 3, 1))
        _unallocated_deposit(org, contact, payment_date=date(2025, 7, 15))

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT, r.content[:400]
        body = r.json()
        assert body.get("blocked_reason") == "payments", body
        assert body["payment_count"] == 2, body
        assert body["payment_dates"] == ["2024-03-01", "2025-07-15"], body
        assert body["retention_until"] == "2029-12-31", body


# ---------------------------------------------------------------------------
# 2. the inertness pins — the pre-P130 behavior unchanged
# ---------------------------------------------------------------------------


class TestPaymentsGateInertness:
    def test_no_payment_past_floor_contact_still_deletes(self) -> None:
        """The inertness pin: a contact with NO payments (the P114
        shape) deletes unchanged — the new pre-check is inert on the
        no-payment world."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        _doc(org, contact, issue=date(2019, 2, 10), status_="SENT")

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content[:400]
        assert not Contact.objects.filter(id=contact.id).exists()

    def test_blocked_erase_keeps_every_row(self) -> None:
        """Fail-closed inertness: the 409 leaves the contact AND the
        payment row untouched (never a silent partial delete)."""
        org = _org()
        actor = _member(org, OWNER)
        contact = _contact(org)
        payment = _unallocated_deposit(org, contact, payment_date=date(2018, 6, 10))

        r = _client(actor).post(
            ERASE_URL.format(org=org.id, contact=contact.id),
            {"mode": "delete"},
            format="json",
        )
        assert r.status_code == status.HTTP_409_CONFLICT, r.content[:400]
        from apps.core.models import Payment

        assert Contact.objects.filter(id=contact.id).exists()
        assert Payment.objects.filter(id=payment.id).exists()
