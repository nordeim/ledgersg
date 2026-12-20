"""
P47/BE-P47-M1: the credit-note netting in the aged AR/AP and the
dashboard's outstanding figures.

An approved credit note posts Cr AR on the ledger basis (P11/C-1), but
the aged report and the dashboard's outstanding queries count the
invoice's outstanding only — the control account (TB/BS) and the
per-invoice subledger permanently disagree by every approved CN's
unapplied amount (the live demo books: aged AR 15,870.40 vs ledger AR
15,390.80; 272.50 of the gap is CN-00001 against INV-00001 — registered
first in the P8 report as "netting needs an allocation model decision").

The decision this sprint (on the record in the P47 plan): PER-DOCUMENT
netting — each non-DRAFT/non-VOID CN's unapplied amount nets against ITS
original invoice (the related_document pairing every CN carries since
P14/H-4), in the ORIGINAL's own bucket, floored at 0 per invoice. Both
sides ship symmetric: SALES_CREDIT_NOTE nets receivables,
PURCHASE_CREDIT_NOTE nets payables; the dashboard's outstanding queries
net identically (the aged docstring's own mirrored-surfaces contract).
"""

import uuid
from datetime import date
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.models import (
    AppUser,
    Contact,
    InvoiceDocument,
    Organisation,
    Role,
    UserOrganisation,
)
from apps.reporting.services.aged_service import get_aged_report
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


def _make_user_org():
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"netting_{uuid.uuid4().hex[:8]}@example.com",
        full_name="Netting User",
        is_active=True,
    )
    org = Organisation.objects.create(
        name="P47 Netting Org",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        gst_registered=False,
    )
    role = Role.objects.create(
        org=org,
        name="Owner",
        description="owner",
        can_view_reports=True,
        can_manage_org=True,
        can_create_invoices=True,
        can_approve_invoices=True,
        can_void_invoices=True,
        can_create_journals=True,
        can_manage_banking=True,
        can_file_gst=True,
        can_manage_users=True,
        can_manage_coa=True,
        can_export_data=True,
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=timezone.now(),
        accepted_at=timezone.now(),
    )
    return user, org


def _client(user):
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _doc(
    org,
    contact,
    number,
    issue,
    due,
    doc_type="SALES_INVOICE",
    status="APPROVED",
    total="109.0000",
    paid="0.0000",
    related=None,
):
    return InvoiceDocument.objects.create(
        org=org,
        document_type=doc_type,
        document_number=number,
        contact=contact,
        issue_date=issue,
        due_date=due,
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        total_excl=Decimal("100.0000"),
        base_total_amount=Decimal("100.0000"),
        base_total_gst=Decimal("0"),
        total_incl=Decimal(total),
        amount_paid=Decimal(paid),
        status=status,
        related_document=related,
    )


class TestAgedReceivablesNettingP47:
    """The aged receivables report nets approved credit notes against
    their original invoices — in the original's own bucket, floored at 0."""

    def _fixture(self):
        """One customer, one invoice (1,090.00, due 2024-04-15 → current
        at as_at 2024-03-31, 61-90 past any earlier as_at we choose), and
        a CN against it."""
        user, org = _make_user_org()
        alpha = Contact.objects.create(
            org=org, contact_type="CUSTOMER", name="Alpha", is_customer=True, is_active=True
        )
        invoice = _doc(org, alpha, "INV-A1", date(2024, 3, 1), date(2024, 4, 15), total="1090.0000")
        return user, org, alpha, invoice

    def test_approved_cn_nets_against_its_original_invoice(self):
        """(i) The aged row nets the CN's unapplied against the ORIGINAL
        invoice — outstanding 1,090.00 − 272.50 = 817.50, in the
        ORIGINAL's bucket (current at as_at 2024-03-31)."""
        user, org, alpha, invoice = self._fixture()
        _doc(
            org,
            alpha,
            "CN-1",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="SALES_CREDIT_NOTE",
            total="272.5000",
            related=invoice,
        )

        report = get_aged_report(org.id, "receivables", date(2024, 3, 31))

        assert len(report["results"]) == 1
        row = report["results"][0]
        assert row["contact_name"] == "Alpha"
        assert row["outstanding_total"] == "817.5000"
        # the netting lands in the ORIGINAL invoice's bucket (current —
        # due 2024-04-15 is not yet past due at 2024-03-31), never in a
        # bucket derived from the CN's own dates
        assert row["current"] == "817.5000"
        assert report["totals"]["outstanding_total"] == "817.5000"

    def test_dashboard_outstanding_receivables_nets_the_same(self):
        """(ii) The mirrored surface: the dashboard's outstanding
        receivables nets identically (the aged docstring's own contract —
        the two surfaces reconcile on the same books)."""
        user, org, alpha, invoice = self._fixture()
        _doc(
            org,
            alpha,
            "CN-1",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="SALES_CREDIT_NOTE",
            total="272.5000",
            related=invoice,
        )

        service = DashboardService()
        result = service.query_outstanding_receivables(str(org.id))

        assert result == Decimal("817.5000")

    def test_netting_floors_at_zero_never_a_negative_row(self):
        """(iii) A CN whose unapplied exceeds the invoice's outstanding
        nets it to 0 — the row is skipped (the aged ≤ 0 convention), and
        a negative bucket never appears."""
        user, org, alpha, invoice = self._fixture()
        # the fixture's CN against INV-A1: 1,090 − 272.50 = 817.50
        _doc(
            org,
            alpha,
            "CN-1",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="SALES_CREDIT_NOTE",
            total="272.5000",
            related=invoice,
        )
        # a second partially paid invoice: outstanding 590 of 1,090
        _doc(
            org,
            alpha,
            "INV-A1-P",
            date(2024, 3, 1),
            date(2024, 4, 15),
            total="1090.0000",
            paid="500.0000",
        )
        # over-netting pair: 1,000 against an invoice whose outstanding
        # is only 100 — floored at 0, the row disappears
        beta = Contact.objects.create(
            org=org, contact_type="CUSTOMER", name="Beta", is_customer=True, is_active=True
        )
        small = _doc(org, beta, "INV-B1", date(2024, 3, 1), date(2024, 4, 15), total="100.0000")
        _doc(
            org,
            beta,
            "CN-2",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="SALES_CREDIT_NOTE",
            total="1000.0000",
            related=small,
        )

        report = get_aged_report(org.id, "receivables", date(2024, 3, 31))

        names = {row["contact_name"] for row in report["results"]}
        assert "Beta" not in names, "a floored row must not appear"
        alpha_row = next(r for r in report["results"] if r["contact_name"] == "Alpha")
        # (1,090 − 272.50) + (1,090 − 500) = 817.50 + 590 = 1,407.50
        assert alpha_row["outstanding_total"] == "1407.5000"

    def test_cn_issued_after_the_as_at_date_does_not_net(self):
        """(iv) The as-at bound applies to the CN's own issue date — a
        CN issued after the statement date did not reduce the receivable
        at that date (the historical statement stays historical)."""
        user, org, alpha, invoice = self._fixture()
        _doc(
            org,
            alpha,
            "CN-1",
            date(2024, 4, 5),
            date(2024, 4, 15),
            doc_type="SALES_CREDIT_NOTE",
            total="272.5000",
            related=invoice,
        )

        report = get_aged_report(org.id, "receivables", date(2024, 3, 31))

        assert report["results"][0]["outstanding_total"] == "1090.0000"
        # and the dashboard (no as-at — current state) DOES net it
        service = DashboardService()
        assert service.query_outstanding_receivables(str(org.id)) == Decimal("817.5000")

    def test_void_and_draft_cns_never_net(self):
        """(v) Only posted CNs net — VOID and DRAFT change nothing."""
        user, org, alpha, invoice = self._fixture()
        _doc(
            org,
            alpha,
            "CN-VOID",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="SALES_CREDIT_NOTE",
            total="272.5000",
            status="VOID",
            related=invoice,
        )
        _doc(
            org,
            alpha,
            "DRAFT-CN",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="SALES_CREDIT_NOTE",
            total="100.0000",
            status="DRAFT",
            related=invoice,
        )

        report = get_aged_report(org.id, "receivables", date(2024, 3, 31))
        assert report["results"][0]["outstanding_total"] == "1090.0000"

    def test_partially_applied_cn_nets_only_its_unapplied_part(self):
        """(vi) A CN with amount_paid (applied) nets only its unapplied
        remainder — total 272.50, applied 100 → nets 172.50."""
        user, org, alpha, invoice = self._fixture()
        _doc(
            org,
            alpha,
            "CN-1",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="SALES_CREDIT_NOTE",
            total="272.5000",
            paid="100.0000",
            related=invoice,
        )

        report = get_aged_report(org.id, "receivables", date(2024, 3, 31))
        assert report["results"][0]["outstanding_total"] == "917.5000"


class TestAgedPayablesNettingP47:
    """The symmetric twin: an approved PURCHASE_CREDIT_NOTE nets the aged
    payables and the dashboard's outstanding payables."""

    def _fixture(self):
        user, org = _make_user_org()
        supplier = Contact.objects.create(
            org=org, contact_type="SUPPLIER", name="Supplier Co", is_supplier=True, is_active=True
        )
        bill = _doc(
            org,
            supplier,
            "BILL-1",
            date(2024, 3, 1),
            date(2024, 4, 15),
            doc_type="PURCHASE_INVOICE",
            total="1090.0000",
        )
        return user, org, supplier, bill

    def test_purchase_cn_nets_the_aged_payables(self):
        """(vii-a) The aged payables row nets the purchase CN."""
        user, org, supplier, bill = self._fixture()
        _doc(
            org,
            supplier,
            "PCN-1",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="PURCHASE_CREDIT_NOTE",
            total="272.5000",
            related=bill,
        )

        report = get_aged_report(org.id, "payables", date(2024, 3, 31))

        assert len(report["results"]) == 1
        assert report["results"][0]["outstanding_total"] == "817.5000"
        assert report["totals"]["outstanding_total"] == "817.5000"

    def test_purchase_cn_nets_the_dashboard_payables(self):
        """(vii-b) The dashboard's outstanding payables nets the same."""
        user, org, supplier, bill = self._fixture()
        _doc(
            org,
            supplier,
            "PCN-1",
            date(2024, 3, 10),
            date(2024, 4, 15),
            doc_type="PURCHASE_CREDIT_NOTE",
            total="272.5000",
            related=bill,
        )

        service = DashboardService()
        assert service.query_outstanding_payables(str(org.id)) == Decimal("817.5000")
