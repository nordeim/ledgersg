"""P263 TDD module (Wave B1/B2/B3/B5) — the InvoiceNow coverage
semantics (the 2026-12-19 audit cohort's GST-02/GST-01/GST-03/API-01
family: reports 11/12/14/15).

The validated bugs (this sandbox, source-confirmed):

1. ``_supply_type`` (B1): a Zero-Rated line (``is_gst_charged=True``,
   ``rate=0``) never sets ``gst_charged_any`` and never clears
   ``exempt_all`` → every pure ZR document reads ``EXEMPT`` (the
   reports' live exhibit: INV-00002, a genuine export). OS/OP lines
   (``is_gst_charged=False``) also collapse into ``EXEMPT`` — the
   DB/IRAS vocabulary distinguishes ZERO_RATED / EXEMPT /
   OUT_OF_SCOPE.
2. ``_coverage_deadline`` (B2): pre-filing the deadline is the
   earlier of the DOCUMENT's own due date and the filing due date —
   IRAS's rule is the earlier of the actual filing date and the
   FILING DUE date; a customer payment term is not an arm of the
   rule. And ``file_return`` never re-materialises the ledger, so an
   early filing leaves stale document-date deadlines in place.
3. ``_row_status`` (B3): a ``submitted_at`` timestamp without an
   evidence reference reads ``SUBMITTED`` — a self-declared intent
   is not a statutory submission.
4. ``declare_document`` (B5): the service accepts channel ``OTHER``
   while the DB CHECK permits only PEPPOL/NON_PEPPOL — an OTHER
   declaration dies at INSERT (the 500 class).

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P263.md`` §2 Wave B.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db


def _make_return(
    org: Organisation, *, filed: bool = False
) -> GSTReturn:
    period_end = date(2026, 12, 31)
    ret = GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 10, 1),
        period_end=period_end,
        filing_due_date=date(2027, 1, 31),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
        status="FILED" if filed else "COMPUTED",
        filed_at=timezone.now() if filed else None,
    )
    return ret


def _document(
    org: Organisation,
    contact: Any,
    *,
    number: str,
    code: str,
    rate: Decimal,
    charged: bool,
    gst: Decimal = Decimal("0"),
    due_date: date | None = date(2026, 12, 1),
) -> Any:
    from apps.core.models import Account, InvoiceDocument, InvoiceLine, TaxCode

    doc = InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        document_number=number,
        contact=contact,
        issue_date=date(2026, 11, 1),
        due_date=due_date or date(2026, 12, 1),
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        supply_class="STANDARD",
        total_excl=Decimal("100.0000"),
        gst_total=gst,
        total_incl=Decimal("100.0000") + gst,
        amount_paid=Decimal("0"),
        status="SENT",
    )
    tax_code = TaxCode.objects.create(
        org=org,
        code=code,
        name=f"P263 {code}",
        rate=rate,
        is_gst_charged=charged,
        is_input=False,
        is_output=True,
        effective_from=date(2026, 1, 1),
    )
    account = Account.objects.filter(org=org, account_type="INCOME").first()
    if account is None:
        account = Account.objects.create(
            org=org,
            code="4998",
            name="P263 Fixture Revenue",
            account_type="INCOME",
        )
    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description=f"P263 {code} line",
        account=account,
        quantity=Decimal("1"),
        unit_price=Decimal("100.0000"),
        tax_code=tax_code,
        tax_rate=rate,
        line_amount=Decimal("100.0000"),
        gst_amount=gst,
        total_amount=Decimal("100.0000") + gst,
    )
    return doc


def _contact(org: Organisation) -> Any:
    from apps.core.models import Contact

    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name=f"Buyer {org.id}",
    )


def _build(org: Organisation, gst_return: GSTReturn) -> Any:
    from apps.peppol.services.coverage_service import build_coverage_ledger

    return build_coverage_ledger(org, gst_return)


def _row(org: Organisation, gst_return: GSTReturn, ref: str) -> Any:
    from apps.peppol.models import InvoiceNowCoverageDocument

    return InvoiceNowCoverageDocument.objects.get(
        org=org, gst_return=gst_return, document_ref=ref
    )


class TestSupplyTypeP263:
    """B1 — the tax-code-identity dispatch (never amount inference)."""

    def test_b1_the_zr_document_reads_zero_rated(
        self, test_organisation: Organisation
    ) -> None:
        """The reports' live exhibit: a pure ZR (export) document was
        materialised as EXEMPT — the zero-rated population must never
        collapse into the exempt label."""
        doc = _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-ZR",
            code="ZR",
            rate=Decimal("0.0000"),
            charged=True,  # ZR charges GST at a zero rate
        )
        from apps.peppol.services.coverage_service import _supply_type

        assert _supply_type(doc) == "ZERO_RATED", (
            "P263 b1 RED: a pure zero-rated document must read "
            f"ZERO_RATED (got {_supply_type(doc)} — the P257 shape "
            "left exempt_all true for the charged-but-zero-rate code)"
        )

    def test_b1b_the_zr_document_in_the_ledger(
        self, test_organisation: Organisation
    ) -> None:
        ret = _make_return(test_organisation)
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-ZR2",
            code="ZR",
            rate=Decimal("0.0000"),
            charged=True,
        )
        _build(test_organisation, ret)
        row = _row(test_organisation, ret, "INV-P263-ZR2")
        assert row.supply_type == "ZERO_RATED"

    def test_b1c_the_os_document_reads_out_of_scope(
        self, test_organisation: Organisation
    ) -> None:
        doc = _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-OS",
            code="OS",
            rate=Decimal("0.0000"),
            charged=False,
        )
        from apps.peppol.services.coverage_service import _supply_type

        assert _supply_type(doc) == "OUT_OF_SCOPE", (
            "an out-of-scope code (not GST charged, rate 0) must "
            f"read OUT_OF_SCOPE (got {_supply_type(doc)} — the DB "
            "coverage vocabulary carries the label for exactly this)"
        )

    def test_b1d_the_es_document_stays_exempt(
        self, test_organisation: Organisation
    ) -> None:
        doc = _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-ES",
            code="ES",
            rate=Decimal("0.0000"),
            charged=False,
        )
        from apps.peppol.services.coverage_service import _supply_type

        assert _supply_type(doc) == "EXEMPT"

    def test_b1e_the_sr_document_stays_standard_rated(
        self, test_organisation: Organisation
    ) -> None:
        doc = _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-SR",
            code="SR",
            rate=Decimal("0.0900"),
            charged=True,
            gst=Decimal("9.0000"),
        )
        from apps.peppol.services.coverage_service import _supply_type

        assert _supply_type(doc) == "STANDARD_RATED"


class TestCoverageDeadlineP263:
    """B2 — the statutory pair (filing due date pre-filing; the
    earlier-of pair at filing)."""

    def test_b2a_prefiling_deadline_is_the_filing_due_date(
        self, test_organisation: Organisation
    ) -> None:
        """A document due 2026-12-01 against a return with filing due
        2027-01-31: the pre-filing deadline must be the FILING due
        date (the provisional statutory outer bound) — never the
        customer payment term (the reports' live exhibit stored
        2026-10-01 for a 2027-01-31 return)."""
        ret = _make_return(test_organisation)
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-DL",
            code="SR",
            rate=Decimal("0.0900"),
            charged=True,
            gst=Decimal("9.0000"),
        )
        _build(test_organisation, ret)
        row = _row(test_organisation, ret, "INV-P263-DL")
        assert row.deadline == date(2027, 1, 31), (
            "P263 b2a RED: the pre-filing deadline is the filing due "
            f"date (got {row.deadline} — the document's own due date "
            "is a payment term, not an arm of the IRAS rule)"
        )

    def test_b2b_filing_rebuilds_the_deadline(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """file_return must re-materialise the ledger: an early
        filing (2027-01-20) collapses the deadline to
        min(filed_at, filing_due_date) — the pre-fix shape left the
        stale pre-filing deadline in the rows."""
        from apps.gst.services import GSTReturnService

        ret = _make_return(test_organisation)
        ret.box6_output_tax = Decimal("0.00")
        ret.box7_input_tax_claimable = Decimal("0.00")
        ret.box8_net_gst = Decimal("0.00")
        ret.status = "COMPUTED"
        ret.save()
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-FIL",
            code="SR",
            rate=Decimal("0.0900"),
            charged=True,
            gst=Decimal("9.0000"),
        )
        _build(test_organisation, ret)
        assert _row(test_organisation, ret, "INV-P263-FIL").deadline == date(2027, 1, 31)

        # freeze the filing moment inside the service's own stamp
        from unittest.mock import patch

        # the frozen stamp sits past the privileged filer's 14-day
        # enrolment window — extend it so the step-up gate's own
        # countdown stays open under the frozen clock
        deadline = datetime(2027, 1, 20, 12, 0, 0, tzinfo=UTC) + timedelta(days=30)
        test_user.mfa_enrolment_deadline = deadline
        test_user.save(update_fields=["mfa_enrolment_deadline"])
        filed_stamp = datetime(2027, 1, 20, 12, 0, 0, tzinfo=UTC)
        with patch(
            "apps.gst.services.return_service.timezone.now",
            return_value=filed_stamp,
        ):
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
                filing_reference="P263FIL",
            )
        row = _row(test_organisation, ret, "INV-P263-FIL")
        assert row.deadline == date(2027, 1, 20), (
            "P263 b2b RED: an early filing (2027-01-20) must collapse "
            f"the stored deadline to the filed date (got {row.deadline})"
        )

    def test_b2c_the_declared_document_derives_the_same_deadline(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """A manual declaration on an unfiled return derives its
        deadline through the SAME statutory rule (filing due date
        pre-filing) — the pre-fix shape used the document date."""
        from apps.peppol.services.coverage_service import declare_document

        ret = _make_return(test_organisation)
        row = declare_document(
            org=test_organisation,
            gst_return=ret,
            payload={
                "direction": "OUTWARD",
                "document_type": "INVOICE",
                "document_ref": "MN-P263-1",
                "document_date": "2026-11-15",
                "channel": "NON_PEPPOL",
                "supply_type": "STANDARD_RATED",
                "net_amount": "100.00",
                "gst_amount": "9.00",
            },
            user=test_user,
        )
        assert row.deadline == date(2027, 1, 31), (
            "P263 b2c RED: the manual declaration's deadline is the "
            f"filing due date pre-filing (got {row.deadline})"
        )


class TestSubmissionStatusP263:
    """B3 — the evidence states (a timestamp is a declaration)."""

    def test_b3a_timestamp_only_reads_declared(
        self, test_organisation: Organisation
    ) -> None:
        from apps.peppol.services.coverage_service import _row_status

        ret = _make_return(test_organisation)
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-DECL",
            code="SR",
            rate=Decimal("0.0900"),
            charged=True,
            gst=Decimal("9.0000"),
        )
        row = _build(test_organisation, ret)[0]
        row.submitted_at = timezone.make_aware(
            datetime(2026, 11, 20, 9, 0, 0)
        )
        row.evidence_ref = None
        status = _row_status(row, today=date(2026, 12, 1))
        assert status == "DECLARED", (
            "P263 b3a RED: a timestamp without an evidence reference "
            f"is a declaration, not a submission (got {status})"
        )

    def test_b3b_the_evidence_reference_reads_submitted(
        self, test_organisation: Organisation
    ) -> None:
        from apps.peppol.services.coverage_service import _row_status

        ret = _make_return(test_organisation)
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-EV",
            code="SR",
            rate=Decimal("0.0900"),
            charged=True,
            gst=Decimal("9.0000"),
        )
        row = _build(test_organisation, ret)[0]
        row.evidence_ref = "IRAS-REF-1"
        row.submitted_at = None
        # P276 Wave B in-step re-aim (report 7's LSG27-M04): the
        # evidence WITHOUT a timestamp reads TIMING_UNKNOWN — the
        # honest vocabulary member for exactly this shape (the
        # timeliness cannot be judged, never a fabricated "now" or a
        # blanket SUBMITTED).
        assert _row_status(row, today=date(2026, 12, 1)) == "TIMING_UNKNOWN"

    def test_b3c_both_stamps_read_submitted(
        self, test_organisation: Organisation
    ) -> None:
        from apps.peppol.services.coverage_service import _row_status

        ret = _make_return(test_organisation)
        _document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P263-BOTH",
            code="SR",
            rate=Decimal("0.0900"),
            charged=True,
            gst=Decimal("9.0000"),
        )
        row = _build(test_organisation, ret)[0]
        row.evidence_ref = "IRAS-REF-2"
        row.submitted_at = timezone.make_aware(
            datetime(2026, 11, 20, 9, 0, 0)
        )
        assert _row_status(row, today=date(2026, 12, 1)) == "SUBMITTED"


class TestChannelVocabularyP263:
    """B5 — the DB CHECK's own vocabulary at the service boundary."""

    def test_b5_the_other_channel_refuses_typed(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        from apps.peppol.services.coverage_service import (
            CoverageError,
            declare_document,
        )

        ret = _make_return(test_organisation)
        with pytest.raises(CoverageError) as exc_info:
            declare_document(
                org=test_organisation,
                gst_return=ret,
                payload={
                    "direction": "OUTWARD",
                    "document_type": "INVOICE",
                    "document_ref": "MN-P263-OTHER",
                    "document_date": "2026-11-15",
                    "channel": "OTHER",  # the DB CHECK's own refusal
                    "supply_type": "STANDARD_RATED",
                    "net_amount": "100.00",
                    "gst_amount": "9.00",
                },
                user=test_user,
            )
        assert "channel" in str(exc_info.value.code), (
            "the OTHER channel must refuse TYPED at the service "
            "boundary (the DB CHECK permits only PEPPOL/NON_PEPPOL — "
            "the pre-fix shape died at INSERT with a 500-class crash)"
        )
