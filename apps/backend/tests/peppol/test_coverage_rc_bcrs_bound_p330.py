"""P330 / Wave B — the InvoiceNow coverage family (the five 2026-12-29
independent audit reports, validated at source this session).

- **B1 — the reverse-charge exclusion** (report 1's H-04, reports
  2/4/5's H-03 member): a reverse-charge bill (the ``RS`` code —
  ``is_reverse_charge = TRUE``) has rate > 0, so ``_component_amounts``
  mapped it to the ``SR`` family and the row read ``STANDARD_RATED`` /
  ``OVERDUE_NEVER_SUBMITTED`` — a false overdue. IRAS's own InvoiceNow
  page: "Invoice data for the following transactions need not be
  submitted to IRAS: … Reverse charge transactions". The fix: an RC
  line contributes no component family; a pure-RC document reads
  ``OUT_OF_SCOPE`` with the reverse-charge basis on the row.
- **B2 — the BCRS amount basis** (reports 2/4/5): the P285 fix removed
  the deposit line from the CLASSIFICATION scan only — the persisted
  ``net_amount`` (and the checksum basis) kept ``doc.total_excl``, so an
  SR 1,500 invoice with a 10.00 refundable deposit read 1,510. The fix:
  the eligible net (total − the deposit lines) is the amount basis.
- **B3 — the bounded default read** (reports 1/2/4/5's M-02): an
  omitted ``limit`` materialised every ACTIVE row before the view's
  optional slice. The fix: a service-level default window.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import (
    Contact,
    GSTReturn,
    InvoiceDocument,
    InvoiceLine,
    TaxCode,
)
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import (
    _automatic_exclusion_reason,
    _component_amounts,
    _eligible_net_amount,
    _supply_type,
    build_coverage_ledger,
    count_stale_source_documents,
    coverage_position,
)
from tests.peppol.test_coverage_stale_read_p270 import (
    _make_document,
    _make_return,
)

pytestmark = pytest.mark.django_db


def _contact(org: Any) -> Contact:
    return Contact.objects.create(
        org=org, contact_type="SUPPLIER", name="P330 Supplier", uen="202633000K"
    )


def _account(org: Any) -> Any:
    from apps.core.models import Account

    existing = Account.objects.filter(org=org).first()
    if existing is not None:
        return existing
    return Account.objects.create(
        org=org, code="5300", name="P330 Fixture Expense", account_type="EXPENSE"
    )


def _tax_code(org: Any, code: str, **flags: Any) -> TaxCode:
    defaults: dict[str, Any] = {
        "org": org,
        "code": f"{code}-P330-{len(TaxCode.objects.filter(org=org))}",
        "name": f"P330 code {code}",
        "rate": Decimal("0.09") if code in {"RS", "SR"} else Decimal("0"),
        "is_gst_charged": True,
        "is_input": True,
        "is_output": False,
        "is_claimable": False,
        "effective_from": date(2026, 1, 1),
    }
    defaults.update(flags)
    return TaxCode.objects.create(**defaults)


def _line(org: Any, doc: Any, tax_code: Any, *, net: str, gst: str, number: int,
          deposit: bool = False) -> InvoiceLine:
    return InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=number,
        description=f"P330 line {number}",
        account=_account(org),
        quantity=Decimal("1"),
        unit_price=Decimal(net),
        tax_code=tax_code,
        tax_rate=tax_code.rate or Decimal("0"),
        line_amount=Decimal(net),
        gst_amount=Decimal(gst),
        total_amount=Decimal(net) + Decimal(gst),
        is_bcrs_deposit=deposit,
    )


def _rs_bill(org: Any, contact: Any, number: str = "BILL-RS-001") -> InvoiceDocument:
    """The auditors' exhibit: an IMPORTED_SERVICE purchase bill under
    the reverse-charge code."""
    doc = _make_document(
        org, contact, number=number, issue=date(2026, 2, 1),
        doc_type="PURCHASE_INVOICE", status="APPROVED",
    )
    doc.supply_class = "IMPORTED_SERVICE"
    doc.total_excl = Decimal("1000.0000")
    doc.gst_total = Decimal("90.0000")
    doc.total_incl = Decimal("1090.0000")
    doc.save()
    _line(
        org, doc,
        _tax_code(org, "RS", is_reverse_charge=True, is_residual_input_tax=True),
        net="1000.0000", gst="90.0000", number=1,
    )
    return doc


class TestTheReverseChargeExclusionP330:
    def test_b1a_a_pure_reverse_charge_bill_reads_out_of_scope(
        self, test_organisation: Any
    ) -> None:
        """THE exhibit: the RS bill classified STANDARD_RATED (and went
        overdue) — the statutory exclusion is OUT_OF_SCOPE."""
        doc = _rs_bill(test_organisation, _contact(test_organisation))
        assert _supply_type(doc) == "OUT_OF_SCOPE", (
            "a reverse-charge transaction is excluded from the InvoiceNow "
            "Requirement (IRAS) — never a STANDARD_RATED component"
        )
        assert _component_amounts(doc) == {}, "the RC line carries no family"
        reason = _automatic_exclusion_reason(doc)
        assert reason and "reverse charge" in reason.lower()

    def test_b1b_the_built_row_is_excluded_never_overdue(
        self, test_organisation: Any
    ) -> None:
        """The build + the position: the row is OUT_OF_SCOPE with the RC
        basis; the position counts it EXCLUDED — never in the pending
        or overdue denominators (the false-overdue closure)."""
        org = test_organisation
        q1 = _make_return(org, date(2026, 1, 1), date(2026, 3, 31))
        _rs_bill(org, _contact(org))
        rows = build_coverage_ledger(org, q1)
        row = next(r for r in rows if r.document_ref == "BILL-RS-001")
        assert row.supply_type == "OUT_OF_SCOPE"
        assert row.exclusion_reason and "reverse charge" in row.exclusion_reason.lower()
        position = coverage_position(org, q1)
        assert position["totals"]["excluded"] == 1
        assert position["totals"]["pending"] == 0
        assert position["totals"]["overdue"] == 0
        assert position["totals"]["never_submitted"] == 0
        assert position["rows"][0]["submission_status"] == "EXCLUDED"

    def test_b1c_a_mixed_sr_rs_document_keeps_the_review_verdict(
        self, test_organisation: Any
    ) -> None:
        """An SR line beside the RC line: the operator resolves the
        mixed document (the P280 doctrine) — never a confident
        exclusion of the standard-rated part."""
        org = test_organisation
        contact = _contact(org)
        doc = _make_document(
            org, contact, number="BILL-MIX-001", issue=date(2026, 2, 1),
            doc_type="PURCHASE_INVOICE", status="APPROVED",
        )
        _line(org, doc, _tax_code(org, "SR", is_claimable=True),
              net="100.0000", gst="9.0000", number=1)
        _line(org, doc, _tax_code(org, "RS", is_reverse_charge=True),
              net="1000.0000", gst="90.0000", number=2)
        assert _supply_type(doc) == "MIXED_REVIEW_REQUIRED"

    def test_b1d_a_plain_sr_bill_is_unchanged(self, test_organisation: Any) -> None:
        """The no-regression control: a claimable SR purchase bill keeps
        STANDARD_RATED with no exclusion reason."""
        org = test_organisation
        contact = _contact(org)
        doc = _make_document(
            org, contact, number="BILL-SR-001", issue=date(2026, 2, 1),
            doc_type="PURCHASE_INVOICE", status="APPROVED",
        )
        _line(org, doc, _tax_code(org, "SR", is_claimable=True),
              net="100.0000", gst="9.0000", number=1)
        assert _supply_type(doc) == "STANDARD_RATED"
        assert _automatic_exclusion_reason(doc) is None or "reverse charge" not in (
            _automatic_exclusion_reason(doc) or ""
        ).lower()


class TestTheBcrsAmountBasisP330:
    def test_b2a_the_eligible_net_excludes_the_deposit_lines(
        self, test_organisation: Any
    ) -> None:
        """The auditors' exhibit: SR 1,500 + a 10.00 BCRS deposit — the
        coverage net is 1,500.00 (the refundable pass-through never
        inflates the supply value); a deposit-free document keeps its
        total (checksum-stable)."""
        org = test_organisation
        contact = _contact(org)
        doc = _make_document(org, contact, number="INV-BCRS-001", issue=date(2026, 2, 1))
        doc.total_excl = Decimal("1510.0000")
        doc.gst_total = Decimal("135.0000")
        doc.total_incl = Decimal("1645.0000")
        doc.save()
        _line(org, doc, _tax_code(org, "SR", is_claimable=True, is_input=False, is_output=True),
              net="1500.0000", gst="135.0000", number=1)
        _line(org, doc, _tax_code(org, "OS", is_gst_charged=False),
              net="10.0000", gst="0", number=2, deposit=True)
        assert _eligible_net_amount(doc) == Decimal("1500.0000")
        plain = _make_document(org, contact, number="INV-PLAIN-001", issue=date(2026, 2, 2))
        assert _eligible_net_amount(plain) == Decimal("100.0000")

    def test_b2b_the_built_row_carries_the_eligible_net_and_is_not_stale(
        self, test_organisation: Any
    ) -> None:
        """The persisted row's net_amount is the eligible net, the
        checksum agrees (the fresh build reads NOT stale), and the
        position reports 1,500.00."""
        org = test_organisation
        contact = _contact(org)
        q1 = _make_return(org, date(2026, 1, 1), date(2026, 3, 31))
        doc = _make_document(org, contact, number="INV-BCRS-002", issue=date(2026, 2, 1))
        doc.total_excl = Decimal("1510.0000")
        doc.gst_total = Decimal("135.0000")
        doc.total_incl = Decimal("1645.0000")
        doc.save()
        _line(org, doc, _tax_code(org, "SR", is_claimable=True, is_input=False, is_output=True),
              net="1500.0000", gst="135.0000", number=1)
        _line(org, doc, _tax_code(org, "OS", is_gst_charged=False),
              net="10.0000", gst="0", number=2, deposit=True)
        rows = build_coverage_ledger(org, q1)
        row = next(r for r in rows if r.document_ref == "INV-BCRS-002")
        assert row.net_amount == Decimal("1500.0000"), (
            "the coverage net is the eligible net — the BCRS deposit is a "
            "refundable pass-through, never supply value"
        )
        assert count_stale_source_documents(org, q1) == 0
        assert coverage_position(org, q1)["rows"][0]["net_amount"] == "1500.0000"


def _seed_rows(org: Any, q1: GSTReturn, count: int) -> None:
    InvoiceNowCoverageDocument.objects.bulk_create(
        [
            InvoiceNowCoverageDocument(
                org=org,
                gst_return=q1,
                direction="OUTWARD",
                channel="NON_PEPPOL",
                document_type="INVOICE",
                document_ref=f"INV-BULK-{i:04d}",
                document_date=date(2026, 2, 1),
                counterparty_name="P330 bulk buyer",
                supply_type="STANDARD_RATED",
                net_amount=Decimal("10.0000"),
                gst_amount=Decimal("0.9000"),
                deadline=date(2099, 4, 30),
                is_manual=True,
            )
            for i in range(count)
        ]
    )


class TestTheBoundedDefaultReadP330:
    def test_b3a_an_omitted_limit_windows_at_the_default_and_discloses(
        self, test_organisation: Any
    ) -> None:
        """205 rows, no ``limit``: the service returns the default page
        (200), the whole-period totals (205 pending — never 200), and
        the window disclosure the view's envelope rides."""
        org = test_organisation
        q1 = _make_return(org, date(2026, 1, 1), date(2026, 3, 31))
        _seed_rows(org, q1, 205)
        position = coverage_position(org, q1)
        assert len(position["rows"]) == 200, "the default window bounds the rows"
        assert position["row_count"] == 205
        # the manual rows project to the return's filing due date (the
        # P274 earlier-of rule — past here), so the whole period reads
        # OVERDUE; the whole-period property is what the bound must keep
        assert position["totals"]["overdue"] == 205, "the totals are whole-period"
        assert position["totals"]["never_submitted"] == 205
        assert position["windowed"] is True

    def test_b3b_an_omitted_limit_within_the_default_is_byte_identical(
        self, test_organisation: Any
    ) -> None:
        """The P312/D10 contract holds: a period inside the default
        carries no window disclosure (the unpaginated shape is
        unchanged)."""
        org = test_organisation
        q1 = _make_return(org, date(2026, 1, 1), date(2026, 3, 31))
        _seed_rows(org, q1, 5)
        position = coverage_position(org, q1)
        assert len(position["rows"]) == 5
        assert "windowed" not in position

    def test_b3c_an_explicit_limit_windows_at_the_requested_size(
        self, test_organisation: Any
    ) -> None:
        org = test_organisation
        q1 = _make_return(org, date(2026, 1, 1), date(2026, 3, 31))
        _seed_rows(org, q1, 205)
        position = coverage_position(org, q1, limit=50, offset=200)
        assert [r["document_ref"] for r in position["rows"]] == ["INV-BULK-0200", "INV-BULK-0201",
                                                                 "INV-BULK-0202", "INV-BULK-0203",
                                                                 "INV-BULK-0204"]
        assert position["row_count"] == 205

    def test_b3d_the_view_emits_the_envelope_when_windowed(
        self, auth_client: Any, test_organisation: Any, test_user: Any
    ) -> None:
        """The API surface: an omitted ``limit`` over a 205-row period
        answers 200 rows WITH the pagination envelope (count 205, a
        next link) — never a silent truncation; the in-default period
        answers without the envelope (byte-identical)."""
        org = test_organisation
        small = _make_return(org, date(2026, 1, 1), date(2026, 3, 31))
        url_small = f"/api/v1/{org.id}/peppol/invoice-now-coverage/?return_id={small.id}"
        _seed_rows(org, small, 5)
        body = auth_client.get(url_small, format="json").json()
        assert "pagination" not in body and len(body["rows"]) == 5

        # manual evidence is append-only (the P264 guard refuses DELETE)
        # — the large period rides its OWN return
        q1 = _make_return(org, date(2025, 1, 1), date(2025, 3, 31))
        url = f"/api/v1/{org.id}/peppol/invoice-now-coverage/?return_id={q1.id}"
        _seed_rows(org, q1, 205)
        resp = auth_client.get(url, format="json")
        assert resp.status_code == 200
        body = resp.json()
        assert len(body["rows"]) == 200
        assert body["pagination"]["count"] == 205
        assert body["pagination"]["limit"] == 200
        assert body["pagination"]["next"] is not None
        assert body["totals"]["never_submitted"] == 205
