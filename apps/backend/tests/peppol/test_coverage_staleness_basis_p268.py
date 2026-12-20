"""P268 — the coverage staleness read's basis + its missing twin
(the N-08 read-side alignment, and the two-way extras).

**Wave A — the basis mismatch (validated at source this session):**
the P265 Wave B fix moved ``build_coverage_ledger``'s document filter
to the computation's OWN basis (the ``period_basis`` Q idiom —
``tax_point_date`` in the period, OR tax-point-NULL +
``issue_date`` in the period; the N-08 doctrine: the ledger must
mirror the return it reconciles against). The READ twin
``count_unmaterialised_source_documents`` (the GET's
``missing_source_rows`` + the ``ledger_stale`` activation) still
filters ``issue_date`` alone:

- the MOVED-OUT arm: a document whose tax point sits OUTSIDE the
  period while its issue date sits inside (the P265 overcounting
  fix's own case) is deliberately NOT materialised by the build —
  but the read counts it as MISSING: a freshly-built, perfectly
  reconciled ledger answers ``missing_source_rows=1`` and fires a
  FALSE ``ledger_stale``;
- the MOVED-IN arm: a document whose tax point moved INTO the
  period (issue date outside it) with its row missing is NOT
  counted — a FALSE-CLEAN read.

The fix: the read audits the same set the build materialises (the
period_basis Q idiom verbatim).

**Wave B — the one-sided completeness (audit report 12's LSG23-M03:
"a stale or over-complete ledger can read missing_source_rows=0"):
the read counts ONLY the missing side. The over-complete side —
rows whose source document no longer belongs to the build's set —
is invisible: the build ``update_or_create``s the current basis's
rows and NEVER deletes the stale ones (verified at source), so a
DELETED source (the ON DELETE SET NULL FK), a VOIDED source (out
of ``_COVERED_STATUSES``), or a basis-moved source leaves a row
no reader ever sees. The audits' fix ask: "Reconcile an expected
stable-ID set both ways; detect extras". The slice: the READ-side
``extra_source_rows`` (additive; the build's own basis-set query;
``is_manual`` rows excluded BY DESIGN — the declarations the build
preserves); NO build change, NO deletion policy (the full
reconciliation model stays REGISTERED).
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
    tax_point: date | None = None,
    status: str = "SENT",
) -> InvoiceDocument:
    return InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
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
        name="P268 Contact",
        uen="202612345X",
    )


@pytest.fixture
def q1(test_organisation: Any) -> GSTReturn:
    return _make_return(test_organisation, date(2026, 1, 1), date(2026, 3, 31))


class TestStalenessReadBasisP268:
    """Wave A — the read audits the SAME set the build
    materialises (the period_basis Q idiom verbatim)."""

    def test_a1_the_moved_out_arm_is_not_missing_after_a_fresh_build(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """A document whose tax point sits AFTER the period while
        its issue date sits INSIDE: the build deliberately excludes
        it (the P265 overcounting fix) — after a fresh build the
        read must answer 0 (a reconciled ledger is NOT stale; the
        pre-fix read answered 1 and fired the false flag)."""
        from apps.peppol.services.coverage_service import (
            count_unmaterialised_source_documents,
        )

        _make_document(
            test_organisation,
            contact,
            number="INV-A1",
            issue=date(2026, 2, 10),  # inside the period
            tax_point=date(2026, 5, 1),  # AFTER the period — moved out
        )
        build_coverage_ledger(test_organisation, q1)
        assert count_unmaterialised_source_documents(test_organisation, q1) == 0, (
            "P268 a1: the moved-out document is deliberately NOT in the ledger "
            "(the build's period_basis excludes it) — the read must not count "
            "it as missing on a freshly-built, reconciled ledger"
        )

    def test_a2_the_moved_in_arm_is_counted_when_its_row_is_missing(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """A document whose tax point moved INTO the period (issue
        date BEFORE it) with NO ledger row: the read must count it —
        the build would materialise it (the pre-fix read answered 0,
        the false-clean shape)."""
        from apps.peppol.services.coverage_service import (
            count_unmaterialised_source_documents,
        )

        _make_document(
            test_organisation,
            contact,
            number="INV-A2",
            issue=date(2025, 12, 15),  # BEFORE the period
            tax_point=date(2026, 2, 20),  # INSIDE — moved in (the P179 scenario)
        )
        # NO build ran — the row is missing
        assert count_unmaterialised_source_documents(test_organisation, q1) == 1, (
            "P268 a2: a tax-point-moved-in document with no row IS missing — "
            "the read must see the period_basis membership the build would "
            "materialise"
        )

    def test_a3_the_tax_point_null_control_rides_issue_date(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The tax-point-NULL control: issue_date drives the
        membership, unchanged (the no-tax-point family is the
        ordinary arm)."""
        from apps.peppol.services.coverage_service import (
            count_unmaterialised_source_documents,
        )

        _make_document(
            test_organisation,
            contact,
            number="INV-A3",
            issue=date(2026, 2, 10),  # inside; no tax point
        )
        assert count_unmaterialised_source_documents(test_organisation, q1) == 1
        build_coverage_ledger(test_organisation, q1)
        assert count_unmaterialised_source_documents(test_organisation, q1) == 0, (
            "P268 a3: the built row satisfies the read (the control arm)"
        )

    def test_a4_the_aligned_control_reads_zero(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The aligned control: a built row in both bases reads 0
        missing (the ordinary happy path, unchanged)."""
        from apps.peppol.services.coverage_service import (
            count_unmaterialised_source_documents,
        )

        _make_document(
            test_organisation,
            contact,
            number="INV-A4",
            issue=date(2026, 2, 10),
            tax_point=date(2026, 2, 10),  # both bases agree
        )
        build_coverage_ledger(test_organisation, q1)
        assert count_unmaterialised_source_documents(test_organisation, q1) == 0


class TestTwoWayStalenessReadP268:
    """Wave B — the over-complete side (M03's extras): rows whose
    source document no longer belongs to the build's set are
    reported, never silently green."""

    def _extra(
        self, org: Any, ret: GSTReturn
    ) -> int:
        from apps.peppol.services.coverage_service import (
            count_extra_source_documents,
        )

        return count_extra_source_documents(org, ret)

    def test_b1_the_deleted_source_is_an_extra(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """A source-linked row whose document was DELETED (the ON
        DELETE SET NULL FK fires): the row is an extra — the read
        answers 1 and the stale flag rides it."""
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-B1",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        doc.delete()
        assert self._extra(test_organisation, q1) == 1, (
            "P268 b1: a row whose source document is gone is an extra — "
            "the over-complete side must be visible"
        )

    def test_b2_the_voided_source_is_an_extra(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The source document's status left _COVERED_STATUSES
        (VOIDED): the build would not materialise the row — the
        row is an extra."""
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-B2",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        doc.status = "VOID"  # the enum value (not "VOIDED")
        doc.save(update_fields=["status"])
        assert self._extra(test_organisation, q1) == 1, (
            "P268 b2: a row whose source document voided is an extra"
        )

    def test_b3_the_basis_moved_source_is_an_extra(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The source document's tax point moved OUT of the period
        after the build: the build would not re-materialise the
        row — the row is an extra (the moved-out twin, the row
        side)."""
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-B3",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        doc.tax_point_date = date(2026, 5, 1)  # moved out
        doc.save(update_fields=["tax_point_date"])
        assert self._extra(test_organisation, q1) == 1, (
            "P268 b3: a row whose source document left the build's basis "
            "is an extra"
        )

    def test_b4_the_manual_declaration_is_never_an_extra(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The manual-declaration control: is_manual rows are the
        declarations the build preserves BY DESIGN — never extras
        (a manual row with NO source document reads 0)."""
        InvoiceNowCoverageDocument.objects.create(
            org=test_organisation,
            gst_return=q1,
            direction="INWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="SUPP-B4",
            document_date=date(2026, 2, 10),
            counterparty_name="A supplier",
            supply_type="STANDARD_RATED",
            net_amount=Decimal("50.0000"),
            gst_amount=Decimal("4.5000"),
            deadline=date(2026, 4, 30),
            is_manual=True,
            # no source_document — a declaration, never a source row
        )
        assert self._extra(test_organisation, q1) == 0, (
            "P268 b4: the manual declaration is preserved BY DESIGN — "
            "never an extra"
        )

    def test_b5_the_aligned_control_reads_zero(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The aligned control: the row's source document still in
        the build's set reads 0 extras (the ordinary happy path)."""
        _make_document(
            test_organisation,
            contact,
            number="INV-B5",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        assert self._extra(test_organisation, q1) == 0
