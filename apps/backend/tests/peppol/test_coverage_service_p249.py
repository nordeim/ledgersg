"""
P249/LSG16-H03: the GST InvoiceNow coverage ledger's service — the
audit's own remedy's first item ("a distinct GST InvoiceNow
compliance ledger for sales and purchases, non-Peppol documents,
exclusions, due dates, attempts, AP/IRAS evidence, and
never-submitted coverage").

Pre-P249 (reproduced on the base tree): nothing computes which
covered documents (both directions, Peppol AND non-Peppol) must
reach IRAS by the earlier of the relevant GST filing date and the
document's own due date, nor which were never submitted — the
transmission log covers only the Peppol B2B attempts (the audit:
"the exception queue covers overdue/stuck/rejected transmissions,
not required documents never attempted").
"""

from decimal import Decimal
from typing import Any

import pytest

pytestmark = pytest.mark.django_db


@pytest.fixture
def test_org(test_organisation: Any) -> Any:
    """The tests/conftest.py org, under the module's own name."""
    return test_organisation


@pytest.fixture
def test_contact(test_org: Any) -> Any:
    """A minimal supplier/customer counterparty (the coverage rows'
    own party)."""
    from apps.core.models import Contact

    return Contact.objects.create(
        org=test_org,
        contact_type="CUSTOMER",
        name="Coverage Test Contact",
        company_name="Coverage Co Pte Ltd",
        legal_name="Coverage Co Pte Ltd",
        uen="202612345X",
        email="coverage@example.com",
        is_customer=True,
        is_supplier=True,
        payment_terms_days=30,
    )


# ---------------------------------------------------------------------------
# the helpers — the honest fixtures (the aged-reports convention)
# ---------------------------------------------------------------------------

def _make_return(test_org: Any, period_start: Any, period_end: Any, filing_due: Any) -> Any:
    from apps.core.models import GSTReturn

    return GSTReturn.objects.create(
        org=test_org,
        return_type="F5",
        period_start=period_start,
        period_end=period_end,
        filing_due_date=filing_due,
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


def _make_document(test_org: Any, test_contact: Any, *, doc_type: str, number: str,
                   issue: Any, due: Any, gst: Decimal = Decimal("9"), status: str = "SENT") -> Any:
    from apps.core.models import InvoiceDocument

    return InvoiceDocument.objects.create(
        org=test_org,
        document_type=doc_type,
        document_number=number,
        contact=test_contact,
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


@pytest.fixture
def gst_return(test_org: Any) -> Any:
    """The Q1-2026 quarterly return (filing due 2026-04-30)."""
    from datetime import date

    return _make_return(
        test_org, date(2026, 1, 1), date(2026, 3, 31), date(2026, 4, 30)
    )


# ---------------------------------------------------------------------------
# r1 — the build: both directions materialise, the Peppol channel
# carries the IRAS evidence, the non-Peppol row is pending
# ---------------------------------------------------------------------------

def test_r1_build_materialises_both_directions(
    test_org: Any, test_contact: Any, gst_return: Any
) -> None:
    from datetime import date

    from apps.peppol.models import InvoiceNowCoverageDocument
    from apps.peppol.services.coverage_service import build_coverage_ledger

    # the OUTWARD document (a sales invoice, Peppol-transmitted)
    _make_document(
        test_org, test_contact, doc_type="SALES_INVOICE", number="INV-001",
        issue=date(2026, 2, 10), due=date(2026, 3, 12),
    )
    # the INWARD document (a recorded purchase, no Peppol flow)
    _make_document(
        test_org, test_contact, doc_type="PURCHASE_INVOICE", number="BIL-001",
        issue=date(2026, 2, 15), due=date(2026, 3, 15),
    )

    rows = build_coverage_ledger(test_org, gst_return)
    assert len(rows) == 2

    outward = InvoiceNowCoverageDocument.objects.get(document_ref="INV-001")
    assert outward.direction == "OUTWARD"
    # P263: the pre-filing deadline is the FILING DUE date (the
    # statutory outer bound) — never the document's payment term
    assert outward.deadline == date(2026, 4, 30)  # the filing due date
    assert outward.net_amount == Decimal("100.0000")
    assert outward.gst_amount == Decimal("9")

    inward = InvoiceNowCoverageDocument.objects.get(document_ref="BIL-001")
    assert inward.direction == "INWARD"
    assert inward.channel == "NON_PEPPOL"


def test_r1b_the_peppol_channel_carries_the_iras_evidence(
    test_org: Any, test_contact: Any, gst_return: Any
) -> None:
    """A document with a transmitted log row is PEPPOL + SUBMITTED
    (the evidence rides the log's own iras_submission_id)."""
    from datetime import date, datetime

    from django.utils import timezone

    from apps.peppol.models import PeppolTransmissionLog
    from apps.peppol.services.coverage_service import (
        build_coverage_ledger,
        coverage_position,
    )

    peppol_doc = _make_document(
        test_org, test_contact, doc_type="SALES_INVOICE", number="INV-P001",
        issue=date(2026, 2, 10), due=date(2026, 6, 12),  # after the filing date
    )
    log_row = PeppolTransmissionLog.objects.create(
        org=test_org,
        document_id=peppol_doc.id,
        attempt_number=1,
        status="DELIVERED",
        iras_submission_id="IRAS-SUB-001",
    )
    # P276 Wave B in-step re-aim: transmitted_at is auto_now_add — the
    # create stamps "now" (genuinely after the 2026-04-30 deadline),
    # and the timeliness read would honestly disclose LATE_SUBMITTED.
    # This test's own doctrine is the TIMELY transmitted document; the
    # .update() backdate is the house idiom for auto_now fields.
    PeppolTransmissionLog.objects.filter(id=log_row.id).update(
        transmitted_at=timezone.make_aware(datetime(2026, 2, 11, 9, 0))
    )

    build_coverage_ledger(test_org, gst_return)
    position = coverage_position(test_org, gst_return)

    row = position["rows"][0]
    assert row["channel"] == "PEPPOL"
    # the earlier-of: the filing date (2026-04-30) beats the doc's own
    # 2026-06-12 due date
    assert row["deadline"] == date(2026, 4, 30).isoformat()
    assert row["submission_status"] == "SUBMITTED"
    assert row["evidence_ref"] == "IRAS-SUB-001"
    assert position["totals"]["submitted"] == 1
    assert position["totals"]["never_submitted"] == 0


# ---------------------------------------------------------------------------
# r2 — the earlier-of deadline boundary, both ways
# ---------------------------------------------------------------------------

def test_r2_the_earlier_of_boundary(test_org: Any, test_contact: Any, gst_return: Any) -> None:
    from datetime import date

    from apps.peppol.models import InvoiceNowCoverageDocument
    from apps.peppol.services.coverage_service import build_coverage_ledger

    # P263: pre-filing the deadline is the FILING DUE date — the
    # statutory outer bound. A document's own payment term (2026-02-05
    # or 2026-09-20) is not an arm of the IRAS rule (the earlier of
    # the actual filing date and the filing due date).
    _make_document(
        test_org, test_contact, doc_type="SALES_INVOICE", number="INV-EARLY",
        issue=date(2026, 1, 5), due=date(2026, 2, 5),
    )
    _make_document(
        test_org, test_contact, doc_type="SALES_INVOICE", number="INV-LATE",
        issue=date(2026, 3, 20), due=date(2026, 9, 20),
    )

    build_coverage_ledger(test_org, gst_return)
    early = InvoiceNowCoverageDocument.objects.get(document_ref="INV-EARLY")
    late = InvoiceNowCoverageDocument.objects.get(document_ref="INV-LATE")
    assert early.deadline == date(2026, 4, 30)  # the filing due date
    assert late.deadline == date(2026, 4, 30)  # the filing due date


# ---------------------------------------------------------------------------
# r3 — the idempotence: a second build updates, never duplicates
# ---------------------------------------------------------------------------

def test_r3_build_is_idempotent(test_org: Any, test_contact: Any, gst_return: Any) -> None:
    from datetime import date

    from apps.peppol.models import InvoiceNowCoverageDocument
    from apps.peppol.services.coverage_service import build_coverage_ledger

    _make_document(
        test_org, test_contact, doc_type="SALES_INVOICE", number="INV-IDEM",
        issue=date(2026, 2, 1), due=date(2026, 3, 1),
    )

    build_coverage_ledger(test_org, gst_return)
    build_coverage_ledger(test_org, gst_return)

    assert InvoiceNowCoverageDocument.objects.count() == 1


# ---------------------------------------------------------------------------
# r4 — the declaration: purchases + non-Peppol evidence + the
# exclusions + the typed duplicate refusal
# ---------------------------------------------------------------------------

def test_r4_declare_document_and_the_duplicate_refusal(test_org: Any, gst_return: Any) -> None:
    from apps.peppol.services.coverage_service import (
        CoverageError,
        coverage_position,
        declare_document,
    )

    # the honest INWARD declaration (a purchase received outside the app)
    declare_document(
        org=test_org,
        gst_return=gst_return,
        payload={
            "direction": "INWARD",
            "channel": "NON_PEPPOL",
            "document_type": "INVOICE",
            "document_ref": "SUP-BILL-009",
            "document_date": "2026-02-18",
            "counterparty_name": "Supply Co Pte Ltd",
            "counterparty_uen": "531234567X",
            "supply_type": "STANDARD_RATED",
            "net_amount": "540.54",
            "gst_amount": "37.84",
            "evidence_ref": "AP-RECEIPT-009",
            "submitted_at": "2026-02-20T10:00:00+08:00",
        },
    )
    position = coverage_position(test_org, gst_return)
    assert position["totals"]["submitted"] == 1

    # the duplicate refuses with the typed code
    with pytest.raises(CoverageError) as exc_info:
        declare_document(
            org=test_org,
            gst_return=gst_return,
            payload={
                "direction": "INWARD",
                "channel": "NON_PEPPOL",
                "document_type": "INVOICE",
                "document_ref": "SUP-BILL-009",
                "document_date": "2026-02-18",
                "counterparty_name": "Supply Co Pte Ltd",
                "supply_type": "STANDARD_RATED",
                "net_amount": "540.54",
                "gst_amount": "37.84",
                "evidence_ref": "AP-RECEIPT-009-DUP",
                "submitted_at": "2026-02-21T10:00:00+08:00",
            },
        )
    assert exc_info.value.code == "coverage_duplicate_document"

    # the exclusion carries its honest reason
    declare_document(
        org=test_org,
        gst_return=gst_return,
        payload={
            "direction": "INWARD",
            "channel": "NON_PEPPOL",
            "document_type": "INVOICE",
            "document_ref": "SUP-BILL-EXCL",
            "document_date": "2026-02-19",
            "counterparty_name": "Overseas Supply Ltd",
            "supply_type": "OUT_OF_SCOPE",
            "net_amount": "100.00",
            "gst_amount": "0",
            "exclusion_reason": (
                "Imported under an approved GST scheme (IMS); "
                "no InvoiceNow obligation."
            ),
        },
    )
    position = coverage_position(test_org, gst_return)
    assert position["totals"]["excluded"] == 1


# ---------------------------------------------------------------------------
# r5 — the position: the never-submitted gap + the overdue
# computation at the read (the audit's own "required documents
# never attempted")
# ---------------------------------------------------------------------------

def test_r5_the_never_submitted_gap_and_the_overdue_set(
    test_org: Any, test_contact: Any, gst_return: Any
) -> None:
    from datetime import date
    from unittest.mock import patch  # noqa: I001 (the datetime-first block)

    from apps.peppol.services.coverage_service import (
        build_coverage_ledger,
        coverage_position,
    )

    # a non-Peppol sales document, never submitted
    _make_document(
        test_org, test_contact, doc_type="SALES_INVOICE", number="INV-GAP",
        issue=date(2026, 2, 1), due=date(2026, 3, 1),
    )

    build_coverage_ledger(test_org, gst_return)

    # BEFORE the deadline: PENDING, part of the never-submitted set
    with patch(
        "apps.peppol.services.coverage_service._tz.localdate"
    ) as fake_date:
        fake_date.return_value = date(2026, 2, 15)
        position = coverage_position(test_org, gst_return)
    assert position["totals"]["never_submitted"] == 1
    assert position["totals"]["overdue"] == 0
    assert position["rows"][0]["submission_status"] == "PENDING"

    # AFTER the deadline: OVERDUE_NEVER_SUBMITTED (the audit's gap)
    with patch(
        "apps.peppol.services.coverage_service._tz.localdate"
    ) as fake_date:
        fake_date.return_value = date(2026, 5, 1)
        position = coverage_position(test_org, gst_return)
    assert position["totals"]["overdue"] == 1
    assert position["rows"][0]["submission_status"] == "OVERDUE_NEVER_SUBMITTED"


# ---------------------------------------------------------------------------
# r6 — the activation honesty: is_configured is the AP presence,
# NOT the C5/IRAS activation (the audit's own naming ask)
# ---------------------------------------------------------------------------

def test_r6_the_activation_honesty(test_org: Any, gst_return: Any) -> None:
    from apps.peppol.services.coverage_service import coverage_position

    position = coverage_position(test_org, gst_return)
    # the honest naming — the audit's ask: the current functionality
    # is "Peppol B2B transmission" until an accredited sandbox proves
    # the full requirement
    assert position["activation"] == {
        "ap_configured": False,
        "c5_activation_verified": False,
        "note": (
            "is_configured reports the access-point presence only; C5/IRAS "
            "activation and SG Peppol Directory onboarding are the "
            "organisation's own setup and are not verified here."
        ),
    }
