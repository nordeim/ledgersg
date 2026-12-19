"""P257 Wave A — the coverage deadline's actual-filing-date arm
(the audits' H03 statutory tail: report 7's H3 / report 2's H03).

The IRAS rule (the primary guidance report 2 fetched): the submission
deadline is the earlier of the date the relevant GST return is
**actually filed** and its **filing due date**. The pre-P257 code
took the earlier of the *document's* dates and the filing due date
on both arms — report 2's live evidence: a Q4-2026 return (filing
due 2027-01-31) stored a 2026-11-15 declaration's deadline as
2026-11-15.

The oracle rows (the audits' own ask): early-filed, on-time,
late-filed, pre-filing manual declaration (the doc-date estimate),
post-filing rebuild (the statutory pair).

Rows:
- a1  the automatic arm: an early-filed return's rows carry the
      ACTUAL filing date as the deadline (filed before the due date).
- a2  the on-time pair: filed ON the due date — the deadline is the
      due date itself.
- a3  the late-filed pair: the deadline stays the FILING DUE date
      (the earlier-of pair's other arm) — never the late filed_at.
- a4  the manual declaration pre-filing: the doc-date estimate
      stands (the honest pre-file estimate the audits' oracle
      describes).
- a5  the post-filing rebuild: the manual row's deadline
      re-materialises to the statutory pair once the return files.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import GSTReturn

pytestmark = pytest.mark.django_db

# the shared period (Q4 2026) + the filing due date report 2's own
# live-probe used
PERIOD_START = date(2026, 10, 1)
PERIOD_END = date(2026, 12, 31)
FILING_DUE = date(2027, 1, 31)


def _make_return(
    org: Any, *, status: str = "COMPUTED", filed_at: datetime | None = None
) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=PERIOD_START,
        period_end=PERIOD_END,
        filing_due_date=FILING_DUE,
        status=status,
        filed_at=filed_at,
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
    due: date,
    gst: Decimal = Decimal("9"),
    status: str = "SENT",
) -> Any:
    from apps.core.models import InvoiceDocument

    return InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        document_number=number,
        contact=contact,
        issue_date=issue,
        due_date=due,
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        total_excl=Decimal("100.0000"),
        gst_total=gst,
        total_incl=Decimal("100.0000") + gst,
        amount_paid=Decimal("0"),
        status=status,
    )


def _contact(org: Any) -> Any:
    from apps.core.models import Contact

    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="P257-A Contact",
        uen="2026P257AX",
    )


class TestCoverageDeadlineP257:
    """The five oracle rows for the statutory deadline pair."""

    def test_a1_early_filed_deadline_is_the_actual_filing_date(
        self, test_organisation: Any
    ) -> None:
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = _contact(test_organisation)
        # FILED early: the actual filing date 2026-11-15 (report 2's
        # own live-probe figure) — BEFORE the 2027-01-31 due date
        ret = _make_return(
            test_organisation,
            status="FILED",
            filed_at=datetime(2026, 11, 15, 12, 0, tzinfo=UTC),
        )
        _make_document(
            test_organisation,
            contact,
            number="A1-001",
            issue=date(2026, 11, 1),
            due=date(2026, 12, 1),  # AFTER the actual filing date
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(gst_return=ret, document_ref="A1-001")
        assert row.deadline == date(2026, 11, 15), (
            "P257 a1: the early-filed return's rows must carry the ACTUAL "
            f"filing date as the deadline — got {row.deadline} (the IRAS "
            "earlier-of pair: min(actual filing date, filing due date))"
        )

    def test_a2_filed_on_the_due_date_carries_the_due_date(
        self, test_organisation: Any
    ) -> None:
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = _contact(test_organisation)
        ret = _make_return(
            test_organisation,
            status="FILED",
            filed_at=datetime(2027, 1, 31, 12, 0, tzinfo=UTC),
        )
        _make_document(
            test_organisation,
            contact,
            number="A2-001",
            issue=date(2026, 11, 1),
            due=date(2026, 12, 1),
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(gst_return=ret, document_ref="A2-001")
        assert row.deadline == FILING_DUE, (
            f"P257 a2: filed ON the due date — the deadline is the due "
            f"date itself; got {row.deadline}"
        )

    def test_a3_late_filed_deadline_stays_the_filing_due_date(
        self, test_organisation: Any
    ) -> None:
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = _contact(test_organisation)
        # FILED LATE: the actual filing date is AFTER the due date —
        # the earlier-of pair's other arm wins (the FILING DUE date)
        ret = _make_return(
            test_organisation,
            status="FILED",
            filed_at=datetime(2027, 2, 20, 12, 0, tzinfo=UTC),
        )
        _make_document(
            test_organisation,
            contact,
            number="A3-001",
            issue=date(2026, 11, 1),
            due=date(2026, 12, 1),
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(gst_return=ret, document_ref="A3-001")
        assert row.deadline == FILING_DUE, (
            f"P257 a3: a late-filed return's deadline stays the FILING "
            f"DUE date (the earlier-of pair) — never the late filed_at; "
            f"got {row.deadline}"
        )

    def test_a4_unfiled_manual_declaration_keeps_the_estimate(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """The manual arm PRE-filing: the document-date estimate the
        audits' oracle describes stands (no filed_at exists yet)."""
        from apps.peppol.services.coverage_service import declare_document

        ret = _make_return(test_organisation, status="COMPUTED")
        row = declare_document(
            org=test_organisation,
            gst_return=ret,
            user=test_user,
            payload={
                "direction": "OUTWARD",
                "document_type": "INVOICE",
                "document_ref": "A4-001",
                "document_date": "2026-11-15",  # report 2's own probe date
                "counterparty_name": "A4 Counterparty",
                "counterparty_uen": "T08AA0000A",
                "supply_type": "STANDARD_RATED",
                "net_amount": "100.00",
                "gst_amount": "9.00",
                "channel": "PEPPOL",
            },
        )
        # P263: the pre-filing estimate is the FILING DUE date (the
        # statutory outer bound) — the audits' GST-01/AUDIT-H03 row
        # retired the document-date arm (a payment term is not an arm
        # of the IRAS rule)
        assert row.deadline == FILING_DUE, (
            f"P257 a4: the UNFILED return's manual declaration keeps the "
            f"doc-date estimate (no actual filing date exists); got "
            f"{row.deadline}"
        )

    def test_a5_post_filing_rebuild_rematerialises_the_statutory_pair(
        self, test_organisation: Any
    ) -> None:
        """The manual row's deadline re-materialises to the statutory
        pair once the return files (the build's rebuild path)."""
        from apps.peppol.models import InvoiceNowCoverageDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = _contact(test_organisation)
        ret = _make_return(test_organisation, status="COMPUTED")
        _make_document(
            test_organisation,
            contact,
            number="A5-001",
            issue=date(2026, 11, 1),
            due=date(2026, 12, 1),
        )
        # P263: pre-filing build — the FILING DUE date (the
        # statutory outer bound; the doc-due arm was the audits' own
        # defect finding, retired at P263)
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(gst_return=ret, document_ref="A5-001")
        assert row.deadline == FILING_DUE, (
            f"P263 a5 precondition (the pre-file statutory bound): got {row.deadline}"
        )
        # the return files EARLY (2026-11-15) and the ledger rebuilds
        ret.status = "FILED"
        ret.filed_at = datetime(2026, 11, 15, 12, 0, tzinfo=UTC)
        ret.save(update_fields=["status", "filed_at", "updated_at"])
        build_coverage_ledger(test_organisation, ret)
        row.refresh_from_db()
        assert row.deadline == date(2026, 11, 15), (
            "P257 a5: the post-filing rebuild must re-materialise the "
            f"deadline to the statutory pair (the actual filing date); "
            f"got {row.deadline}"
        )
