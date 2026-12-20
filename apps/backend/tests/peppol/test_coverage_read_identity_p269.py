"""P269 — the missing read's identity honesty (the identity arm of
the P268 read family).

**The finding (validated at source this session):** the coverage
ledger row's identity is the unique constraint
``uq_invoicenow_coverage_document (org, gst_return, direction,
document_type, document_ref)`` — the build's own ``existing_rows``
map keys on the (direction, ledger_type, ref) triple, and the
database enforces document uniqueness only per ``(org,
document_type, document_number)`` (``uq_doc_org_type_number`` — two
documents of DIFFERENT types legitimately share a number). But the
missing read ``count_unmaterialised_source_documents`` tests
membership on the BARE ref (``ref not in existing_refs`` where
``existing_refs`` is every row's ``document_ref``). The collision
arms, live:

- the CROSS-TYPE collision: a SALES_INVOICE "DOC-1" built row +
  a SALES_CREDIT_NOTE "DOC-1" missing its row — the read answers
  0 missing (the invoice's bare ref satisfies the credit note's
  membership): a FALSE-CLEAN;
- the CROSS-DIRECTION collision: an OUTWARD manual declaration
  carrying ref "1001" + a missing INWARD purchase invoice "1001" —
  again 0, again false-clean;
- the SAME-TRIPLE arm is NOT a defect: a manual row occupying the
  auto document's EXACT identity triple legitimately covers it (the
  P256/P264 preservation doctrine — a manual declaration OWNS its
  identity; the build skips it BY DESIGN).

The fix: the read audits the SAME identity the build materialises
— the (direction, ledger_type, ref) triple, never the bare ref.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import Contact, GSTReturn, InvoiceDocument
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import build_coverage_ledger

pytestmark = pytest.mark.django_db


def _make_return(org: Any, start: date, end: date) -> GSTReturn:
    from datetime import timedelta

    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=30),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
    )


def _make_document(
    org: Any,
    contact: Any,
    *,
    number: str,
    issue: date,
    doc_type: str = "SALES_INVOICE",
    tax_point: date | None = None,
    status: str = "SENT",
) -> InvoiceDocument:
    return InvoiceDocument.objects.create(
        org=org,
        document_type=doc_type,
        document_number=number,
        contact=contact,
        issue_date=issue,
        tax_point_date=tax_point,
        due_date=issue,
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        total_excl=Decimal("100.0000"),
        gst_total=Decimal("9"),
        total_incl=Decimal("109.0000"),
        amount_paid=Decimal("0"),
        status=status,
    )


@pytest.fixture
def contact(test_organisation: Any) -> Contact:
    return Contact.objects.create(
        org=test_organisation,
        contact_type="CUSTOMER",
        name="P269 Contact",
        uen="202612345X",
    )


@pytest.fixture
def q1(test_organisation: Any) -> GSTReturn:
    return _make_return(test_organisation, date(2026, 1, 1), date(2026, 3, 31))


def _missing(org: Any, ret: GSTReturn) -> int:
    from apps.peppol.services.coverage_service import (
        count_unmaterialised_source_documents,
    )

    return count_unmaterialised_source_documents(org, ret)


class TestMissingReadIdentityP269:
    """Wave A — the read audits the SAME identity the build
    materialises (the triple, never the bare ref)."""

    def test_a1_the_cross_type_collision_is_counted(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """A SALES_INVOICE "DOC-1" whose row is built + a
        SALES_CREDIT_NOTE "DOC-1" that arrived AFTER the build (its
        row is missing — the build would materialise it on the next
        run): the read must answer 1 — the invoice's bare ref must
        NOT satisfy the credit note's membership (the pre-fix read
        answers 0, the false-clean arm)."""
        _make_document(
            test_organisation,
            contact,
            number="DOC-1",
            issue=date(2026, 2, 10),
            doc_type="SALES_INVOICE",
        )
        build_coverage_ledger(test_organisation, q1)
        # the credit note arrives AFTER the build — no rebuild ran
        _make_document(
            test_organisation,
            contact,
            number="DOC-1",
            issue=date(2026, 2, 20),
            doc_type="SALES_CREDIT_NOTE",
        )
        assert _missing(test_organisation, q1) == 1, (
            "P269 a1: a missing row is not covered by ANOTHER TYPE's row "
            "that happens to share the bare ref — the membership is the "
            "(direction, ledger_type, ref) triple, the row identity the "
            "build itself materialises"
        )

    def test_a2_the_cross_direction_collision_is_counted(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """An OUTWARD manual declaration carrying ref "1001" (a
        non-Peppol sales evidence, declared by hand) + a missing
        INWARD purchase invoice "1001": the read must answer 1 — the
        manual row's direction is OUTWARD, the purchase's identity is
        INWARD/INVOICE (the pre-fix read answers 0 — the bare ref
        again satisfies the wrong identity)."""
        InvoiceNowCoverageDocument.objects.create(
            org=test_organisation,
            gst_return=q1,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="1001",
            document_date=date(2026, 2, 10),
            counterparty_name="A supplier",
            supply_type="STANDARD_RATED",
            net_amount=Decimal("50.0000"),
            gst_amount=Decimal("4.5000"),
            deadline=date(2026, 4, 30),
            is_manual=True,
        )
        _make_document(
            test_organisation,
            contact,
            number="1001",
            issue=date(2026, 2, 15),
            doc_type="PURCHASE_INVOICE",
        )
        assert _missing(test_organisation, q1) == 1, (
            "P269 a2: a missing INWARD row is not covered by an OUTWARD "
            "row that happens to share the bare ref — the direction is "
            "part of the identity the read must audit"
        )

    def test_a3_the_same_triple_manual_row_covers_the_identity(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The preservation control: a manual row occupying the auto
        document's EXACT identity triple (INWARD/INVOICE/ref) — the
        read answers 0 missing (the manual declaration owns the
        identity; the build skips it BY DESIGN — unchanged by the
        fix, the same-triple arm is legitimate coverage)."""
        InvoiceNowCoverageDocument.objects.create(
            org=test_organisation,
            gst_return=q1,
            direction="INWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="SUPP-9",
            document_date=date(2026, 2, 10),
            counterparty_name="A supplier",
            supply_type="STANDARD_RATED",
            net_amount=Decimal("50.0000"),
            gst_amount=Decimal("4.5000"),
            deadline=date(2026, 4, 30),
            is_manual=True,
        )
        _make_document(
            test_organisation,
            contact,
            number="SUPP-9",
            issue=date(2026, 2, 15),
            doc_type="PURCHASE_INVOICE",
        )
        assert _missing(test_organisation, q1) == 0, (
            "P269 a3: a manual row occupying the document's exact "
            "identity triple IS the coverage — the preservation "
            "doctrine holds (the control arm)"
        )

    def test_a4_the_aligned_control_reads_zero(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The aligned control: a built row in the same identity the
        document maps to — 0 missing (the ordinary happy path,
        unchanged)."""
        _make_document(
            test_organisation,
            contact,
            number="INV-A4",
            issue=date(2026, 2, 10),
            doc_type="SALES_INVOICE",
        )
        _make_document(
            test_organisation,
            contact,
            number="INV-A4",
            issue=date(2026, 2, 20),
            doc_type="SALES_CREDIT_NOTE",
        )
        build_coverage_ledger(test_organisation, q1)
        assert _missing(test_organisation, q1) == 0, (
            "P269 a4: the built rows satisfy the read (the control arm)"
        )
