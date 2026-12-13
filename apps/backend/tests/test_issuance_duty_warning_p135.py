"""P135 — the tax-invoice issuance-duty disclosure (audit 1's I-03).

The 2026-12-08 independent audit (report 1, I-03): "Not verified: the
IRAS requirement to issue a tax invoice **within 30 days** of the time
of supply, and the display of any cash discount offered. I did not
find an enforcement point…" — re-verified at this tree: grep over
``apps/invoicing`` returns zero issuance-window surfaces.

The P135 contract (the executable half — the disclosure; the
cash-discount display half needs a product decision + a schema rung
and is registered forward):

- ``InvoiceDocumentDetailSerializer`` gains the statutory ``warnings``
  surface (mirroring the GST serializer's P108/E shape — an
  always-present list of plain strings, empty in the normal case);
- when the document is ISSUED (``approved_at`` set — the approval IS
  the issuing act, P100/A18: the legal number lands there) and the
  issuance lagged the tax point by more than 30 days —
  ``(approved_at.date() - tax_point).days > 30``, the tax point
  carrying the P108 fallback (``tax_point_date or issue_date``) — the
  entry discloses the breach: the count of days, the IRAS rule, and
  that the duty is already breached at issuance (disclosure NEVER
  blocks — the P130/P124 house doctrine);
- both approve surfaces (``InvoiceApproveView`` and the status view's
  APPROVED branch) return this serializer's payload — the warning
  rides the issuing act's own envelope.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import InvoiceDocument
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db

TAX_POINT = date(2024, 1, 15)


@pytest.fixture
def _period_draft_with_lines(
    test_organisation, test_accounts, test_tax_codes, test_fiscal_period
):
    """A DRAFT sales invoice with one line dated inside the open fiscal
    period (the period_invoice_with_lines shape — local so this suite
    stands alone; the approval posts the journal into the open period)."""
    from uuid import uuid4

    from apps.core.models import InvoiceLine

    contact = create_test_contact(test_organisation, is_customer=True)
    invoice = InvoiceDocument.objects.create(
        org=test_organisation,
        document_type="SALES_INVOICE",
        contact=contact,
        document_number=f"DRAFT-{uuid4().hex[:12]}",
        issue_date=date(2024, 1, 15),
        due_date=date(2024, 2, 15),
        status="DRAFT",
        currency="SGD",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
    )
    InvoiceLine.objects.create(
        org=test_organisation,
        document=invoice,
        line_number=1,
        description="Consulting services",
        account=test_accounts["4000"],
        quantity=Decimal("1"),
        unit_price=Decimal("100.00"),
        tax_code=test_tax_codes["SR"],
        tax_rate=Decimal("0.09"),
        line_amount=Decimal("100.00"),
        gst_amount=Decimal("9.00"),
        total_amount=Decimal("109.00"),
    )
    return invoice


def _payload(document) -> dict:
    from apps.invoicing.serializers import InvoiceDocumentDetailSerializer

    return InvoiceDocumentDetailSerializer(document).data


def _issued(org, contact, *, tax_point_date=None, issue_date=TAX_POINT,
            approved_at=None, status="APPROVED"):
    """A directly-created issued document — the ORM shape the
    serializer reads (the service path is pinned separately below).
    P100/A18 + the DB CHECK: a DRAFT carries a DRAFT- reference, an
    issued row carries the legal-shaped INV- number. approved_at=None
    leaves the column NULL (the never-issued shape)."""
    import uuid

    if status in ("DRAFT", "SENT"):
        number = f"DRAFT-{uuid.uuid4().hex[:12]}"
    else:
        number = f"INV-{uuid.uuid4().int % 10**5:05d}"
    kwargs = {
        "document_type": "SALES_INVOICE",
        "issue_date": issue_date,
        "due_date": issue_date + timedelta(days=30),
        "status": status,
        "document_number": number,
        "currency": "SGD",
        "tax_point_date": tax_point_date,
    }
    if approved_at is not None:
        kwargs["approved_at"] = approved_at
    return create_test_invoice(org, contact, **kwargs)


class TestTheIssuanceDutyWarning:
    def test_an_issuance_31_days_after_the_tax_point_warns(
        self, test_organisation: Organisation
    ) -> None:
        """RED: issued 31 days after the tax point → the warnings list
        carries the duty-breach entry (IRAS: within 30 days)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        doc = _issued(
            org, contact,
            tax_point_date=TAX_POINT,
            approved_at=datetime(2024, 2, 16, 12, 0, 0),  # 32 days — breach
        )
        warnings = list(_payload(doc)["warnings"])
        assert any("30 days" in w for w in warnings), (
            "I-03: an issuance lagging the tax point by more than 30 "
            "days must carry the IRAS duty-breach disclosure"
        )
        entry = next(w for w in warnings if "30 days" in w)
        assert "time of supply" in entry.lower(), (
            "the entry names the IRAS duty's own anchor"
        )

    def test_an_issuance_within_30_days_stays_quiet(
        self, test_organisation: Organisation
    ) -> None:
        """The normal case: approved 17 days after the tax point — the
        warnings list carries no issuance-duty entry (quiet at
        compliance; the P124 quiet design pin)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        doc = _issued(
            org, contact,
            tax_point_date=TAX_POINT,
            approved_at=datetime(2024, 2, 1, 12, 0, 0),  # 17 days
        )
        warnings = list(_payload(doc)["warnings"])
        assert not any("30 days" in w for w in warnings), (
            "a compliant issuance window never grows the duty entry"
        )

    def test_an_unapproved_draft_stays_quiet(self, test_organisation) -> None:
        """The duty attaches to the ISSUING act (P100/A18): a DRAFT
        (approved_at NULL) has not been issued — no entry."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        doc = _issued(org, contact, status="DRAFT", approved_at=None)
        payload = _payload(doc)
        assert not any("30 days" in w for w in payload["warnings"]), (
            "the duty is an issuance duty — it cannot fire before the "
            "issuing act"
        )

    def test_the_tax_point_fallback_reads_the_issue_date(
        self, test_organisation: Organisation
    ) -> None:
        """The P108 semantics: a NULL tax point reads the issue date —
        the duty's lag measures against the document basis."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        doc = _issued(
            org, contact,
            tax_point_date=None,          # NULL — the P108 fallback
            issue_date=date(2024, 1, 1),  # the fallback basis
            approved_at=datetime(2024, 2, 16, 12, 0, 0),  # 46 days later
        )
        warnings = list(_payload(doc)["warnings"])
        assert any("30 days" in w for w in warnings), (
            "the lag measured against the issue-date fallback must "
            "fire the same disclosure"
        )

    def test_the_issuing_act_envelope_carries_it(
        self, test_user, test_organisation, test_accounts, test_tax_codes,
        test_fiscal_period, _period_draft_with_lines,
    ):
        """The issuing act itself: approve_document on a period-dated
        draft (issue 2024-01-15, approved NOW — months after the tax
        point) → the APPROVED instance the two approve views serialize
        carries the entry in its envelope payload."""
        from apps.invoicing.services import DocumentService

        document = DocumentService.approve_document(
            test_organisation.id, _period_draft_with_lines.id, test_user
        )
        assert document.status == "APPROVED"
        assert document.approved_at is not None
        warnings = list(_payload(document)["warnings"])
        assert any("30 days" in w for w in warnings), (
            "both approve surfaces serialize this payload — the issuing "
            "act's own envelope must carry the duty disclosure"
        )
