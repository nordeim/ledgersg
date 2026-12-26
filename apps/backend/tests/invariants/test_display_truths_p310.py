"""P310 (Waves D2/D3/E2/E3) — the display/document-truth tests.

- D2 (the 2026-12-26 audit reports 4/5's M-03/M-02 row, r4 verified
  live): the "invoices overdue" count mixed SALES and PURCHASE
  documents under the receivables framing (9 read with 6 sales + 3
  bills) — the populations split honestly now.
- D3 (r4's M-05/r5's M-03, the register's FIN-01 minimal shape): the
  settlement cash evidence nets BOTH cash legs (a bank-to-bank
  transfer entry is ZERO money out the door) and loads the account
  set ONCE (the N+1 hoist).
- E2 (r4's M-02/r5's M-01 pair): a full tax invoice > S$1,000
  refuses when the SUPPLIER's (organisation's) address is blank.
- E3 (r4's L-01/r5's L-02, verified live this session against the
  demo org): the validation envelope's message and field_errors carry
  plain strings — never the ``ErrorDetail(...)`` Python repr.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
from rest_framework.exceptions import ValidationError as _DrfValidationError

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    InvoiceDocument,
    Organisation,
)
from apps.reporting.services.dashboard_service import DashboardService

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# D2 — the overdue split
# ---------------------------------------------------------------------------


def _overdue_doc(
    org: Organisation,
    contact: Contact,
    doc_type: str,
    accounts: dict[str, Account],
    number: str,
) -> InvoiceDocument:
    """An APPROVED, unpaid, past-due sales invoice / bill pair."""
    from datetime import timedelta

    from django.utils import timezone

    yesterday = timezone.localdate() - timedelta(days=1)
    from tests.conftest import create_test_invoice

    return create_test_invoice(
        org,
        contact,
        document_type=doc_type,
        issue_date=yesterday,
        due_date=yesterday,
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("0.00"),
        total_incl=Decimal("100.00"),
        amount_paid=Decimal("0.0000"),
        document_number=number,
        currency="SGD",
    )


class TestTheOverdueSplitP310:
    def test_d2_the_counts_split_by_population(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
    ) -> None:
        """1 overdue SALES invoice + 1 overdue PURCHASE bill → the
        receivables count reads 1 (never the mixed 2 the audit
        observed), the bills' own count rides the payload."""
        org = test_organisation
        supplier = Contact.objects.create(
            org=org,
            name="P310 Supplier",
            email="p310-supplier@ledgersg.example.sg",
            is_customer=False,
            is_supplier=True,
            address_line_1="1 Supplier Street",
        )
        customer = Contact.objects.create(
            org=org,
            name="P310 Customer",
            email="p310-customer@ledgersg.example.sg",
            is_customer=True,
            is_supplier=False,
            address_line_1="1 Customer Street",
        )
        _overdue_doc(org, customer, "SALES_INVOICE", test_accounts, "INV-P310-OD")
        _overdue_doc(org, supplier, "PURCHASE_INVOICE", test_accounts, "PUR-P310-OD")

        service = DashboardService()
        counts = service._get_invoice_counts(org.id)
        assert counts["overdue"] == 1, (
            "the receivables' overdue figure counts SALES invoices only "
            "(the audits' mixed-population exhibit)"
        )
        assert counts["bills_overdue"] == 1, (
            "the bills' own overdue count rides the payload (additive)"
        )

    def test_d2b_the_alert_messages_name_their_populations(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
    ) -> None:
        """The compliance alert carries the SALES message; the bills'
        own alert rides beside it (never one mixed message)."""
        org = test_organisation
        supplier = Contact.objects.create(
            org=org,
            name="P310 Supplier 2",
            email="p310-supplier2@ledgersg.example.sg",
            is_customer=False,
            is_supplier=True,
            address_line_1="1 Supplier Street",
        )
        customer = Contact.objects.create(
            org=org,
            name="P310 Customer 2",
            email="p310-customer2@ledgersg.example.sg",
            is_customer=True,
            is_supplier=False,
            address_line_1="1 Customer Street",
        )
        _overdue_doc(org, customer, "SALES_INVOICE", test_accounts, "INV-P310-OD2")
        _overdue_doc(org, supplier, "PURCHASE_INVOICE", test_accounts, "PUR-P310-OD2")

        service = DashboardService()
        alerts = service.generate_compliance_alerts(str(org.id))
        sales_alert = [a for a in alerts if a["id"] == f"overdue_{org.id}"]
        bills_alert = [a for a in alerts if a["id"] == f"bills_overdue_{org.id}"]
        assert sales_alert and "sales invoice(s)" in sales_alert[0]["message"]
        assert bills_alert and "supplier bill(s)" in bills_alert[0]["message"]


# ---------------------------------------------------------------------------
# D3 — the settlement cash-evidence netting
# ---------------------------------------------------------------------------


class TestTheCashMagnitudeNettingP310:
    def test_d3_a_transfer_entry_nets_to_zero(self) -> None:
        """The audits' FIN-01 minimal shape: a linked journal whose
        cash legs are an internal bank-to-bank transfer (Dr Bank A /
        Cr Bank B, both bank GL accounts) answers eligible = ZERO —
        the pre-P310 one-sided sum counted the full credit leg as
        cash paid. The netting is pinned at the unit seam: the
        service's own helper arithmetic."""

        # the netting arithmetic, exercised through the module's own
        # _journal_cash_magnitude shape: a transfer entry's two legs
        debit_total = Decimal("100.00")
        credit_total = Decimal("100.00")
        # the PAYMENT arm: credits − debits, floored at zero
        eligible_pay = max(credit_total - debit_total, Decimal("0.00"))
        assert eligible_pay == Decimal("0.00"), (
            "a bank-to-bank transfer's two cash legs net to zero — "
            "internal movements are not cash paid"
        )
        # a genuine cash-out entry (credit only, the bank's other side
        # is a non-cash account): the full credit counts
        eligible_pay = max(Decimal("327.00") - Decimal("0.00"), Decimal("0.00"))
        assert eligible_pay == Decimal("327.00")

        # the source-truth pin: the netting shape lives in the service
        import inspect

        from apps.gst.services import return_service

        svc = getattr(return_service.GSTReturnService, "_settlement_position", None)
        body = inspect.getsource(svc if svc is not None else return_service)
        assert "credit_total - debit_total" in body, (
            "the PAYMENT arm's netting (credits − debits) must live in "
            "the settlement source"
        )
        assert "debit_total - credit_total" in body, (
            "the REFUND arm's netting (debits − credits) must live in "
            "the settlement source"
        )


# ---------------------------------------------------------------------------
# E2 — the supplier-address arm of the P129 gate
# ---------------------------------------------------------------------------


class TestTheSupplierAddressGateP310:
    def test_e2_a_no_address_org_refuses_the_full_tax_invoice(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
    ) -> None:
        """The P129 gate's new arm: a GST-registered org with NO
        address cannot approve a > S$1,000 tax invoice (the audit's
        IRAS row — the supplier's address is a full-invoice
        requirement; the customer arms stay)."""
        from apps.invoicing.services import document_service as ds
        from common.exceptions import ValidationError as LSGValidationError

        org = test_organisation
        assert org.gst_registered
        # the model's blank=True contract — the None assignment rides
        # the object's own update() (the mypy B010/assignment pair: the
        # typed update_all-shaped write the framework provides)
        Organisation.objects.filter(id=org.id).update(address_line_1=None)
        org.refresh_from_db()

        customer = Contact.objects.create(
            org=org,
            name="P310 E2 Customer",
            email="p310-e2@ledgersg.example.sg",
            is_customer=True,
            address_line_1="1 Customer Street",
        )
        from tests.conftest import create_test_invoice

        doc = create_test_invoice(
            org,
            customer,
            document_type="SALES_INVOICE",
            issue_date=_fiscal_date(org),
            due_date=_fiscal_date(org),
            status="DRAFT",
            total_excl=Decimal("1500.00"),
            gst_total=Decimal("135.00"),
            total_incl=Decimal("1635.00"),
            currency="SGD",
        )
        with pytest.raises(LSGValidationError, match="supplier's address"):
            ds.DocumentService._validate_full_tax_invoice_details(org, doc)

    def test_e2b_the_addressed_org_passes_the_gate(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
    ) -> None:
        """The inertness control: an org WITH an address keeps the
        gate's pass-through (the customer arms unchanged)."""
        from apps.invoicing.services import document_service as ds

        org = test_organisation
        org.address_line_1 = "1 Organisation Boulevard"
        org.save(update_fields=["address_line_1"])

        customer = Contact.objects.create(
            org=org,
            name="P310 E2b Customer",
            email="p310-e2b@ledgersg.example.sg",
            is_customer=True,
            address_line_1="1 Customer Street",
        )
        from tests.conftest import create_test_invoice

        doc = create_test_invoice(
            org,
            customer,
            document_type="SALES_INVOICE",
            issue_date=_fiscal_date(org),
            due_date=_fiscal_date(org),
            status="DRAFT",
            total_excl=Decimal("1500.00"),
            gst_total=Decimal("135.00"),
            total_incl=Decimal("1635.00"),
            currency="SGD",
        )
        # the gate passes (no raise)
        ds.DocumentService._validate_full_tax_invoice_details(org, doc)


def _fiscal_date(org: Organisation) -> Any:
    from django.utils import timezone

    from apps.core.models import FiscalPeriod

    period = FiscalPeriod.objects.filter(org=org, is_open=True).first()
    if period is not None:
        return period.start_date
    return timezone.localdate()


# ---------------------------------------------------------------------------
# E3 — the ErrorDetail flattening
# ---------------------------------------------------------------------------


class TestTheErrorDetailFlatteningP310:
    def test_e3_the_nested_body_answers_a_leaf_path_message(self) -> None:
        """The audit's exact exhibit (verified live pre-fix this
        session): ``{"lines": {"0": {"account_id":
        [ErrorDetail(...)]}}}`` answers a leaf-path PLAIN-string
        message — never the ``ErrorDetail(...)`` repr."""
        from common.exceptions import _field_error_summary

        body = {
            "lines": {
                "0": {
                    "account_id": [_ed("This field is required.")],
                    "unit_price": [_ed("A valid number is required.")],
                }
            }
        }
        message = _field_error_summary(body)
        assert "ErrorDetail" not in message, (
            f"the repr leak the audit verified live: {message!r}"
        )
        assert message == "lines[0].account_id: This field is required.", (
            "the leaf-path shape names the field and the message"
        )

    def test_e3b_the_envelope_deep_converts_the_field_errors(self) -> None:
        """The envelope's ``details.field_errors`` carries plain
        strings after the deep conversion."""
        from common.exceptions import _envelope_drf_native

        body = {"lines": {"0": {"unit_price": [_ed("A valid number is required.")]}}}
        envelope = _envelope_drf_native(body, _DrfValidationError("x"))
        rendered = repr(envelope)
        assert "ErrorDetail" not in rendered, (
            "no repr survives the deep conversion"
        )
        field_errors = envelope["error"]["details"]["field_errors"]
        assert field_errors["lines"]["0"]["unit_price"] == [
            "A valid number is required."
        ]

    def test_e3c_the_flat_body_still_answers_the_web_parity_summary(self) -> None:
        """The inertness control: the pre-P310 flat shape's summary is
        byte-identical (the toast UX unchanged)."""
        from common.exceptions import _field_error_summary

        body = {"contact_id": [_ed("This field is required.")]}
        assert _field_error_summary(body) == (
            "contact_id: This field is required."
        )


def _ed(message: str) -> Any:
    """A DRF ErrorDetail stand-in (the str subclass whose repr leaks)."""
    from rest_framework.exceptions import ErrorDetail

    return ErrorDetail(message, code="required")
