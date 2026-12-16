"""P226 (LSG10-L03, the 2026-12-16 report 2) — the Box-13 out-of-scope
known-reconciling-item gate: a period whose only divergence is
out-of-scope revenue must NOT be forced through REVIEWED.

The finding (report 2 reproduced it LIVE on the public mirror): an
approved out-of-scope (OS) S$10 supply is legitimately revenue — the
GL journal read (Box 13's own basis, ADR-P183) includes it — but OS
carries NO F5 supply box (out of scope of the GST system), so the
document-sum basis (``box13_document_basis``) excludes it. The
variance (``box13_gl_variance = gl − basis``) therefore reads the OS
amount as a divergence, and the P208 gate
(``box13_variance_review_required``) forces the REVIEWED transition
EVERY period — a false positive the audit's own remedy names: "exclude
OS from the document-sum basis or label it a known reconciling item."

The fix (the known-reconciling-item shape): ``calculation_service``
accumulates ``box13_out_of_scope`` (the SALES-side rows whose tax code
carries NO supply box — the OS family, sign-netted like the basis),
the variance reads ``gl − basis − out_of_scope`` (the UNEXPLAINED
divergence — exactly what the P208 gate consumes), and the OOS figure
rides the compute payload as a disclosed key (the
``residual_input_tax`` disclosure pattern). The schema twin
``gst.compute_f5_return`` carries the same basis (one implementation
basis, one truth — the rung's SQL arm).

The rows: the posted pure-OS period computes variance 0 + the OOS
disclosure (RED: the unfixed compute reads the OS amount as the
variance) · the mixed SR+OS period keeps the SR basis verbatim and
explains the OOS arm · an unexplained divergence still reads nonzero
(the P208 gate keeps its teeth).
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

import pytest

from apps.core.models import InvoiceLine
from apps.gst.services.calculation_service import GSTCalculationService
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import (
        Account,
        AppUser,
        Contact,
        FiscalPeriod,
        InvoiceDocument,
        Organisation,
        TaxCode,
    )

pytestmark = pytest.mark.django_db

PERIOD = ("2024-01-01", "2024-01-31")
ON = date(2024, 1, 15)


def _hex() -> str:
    return uuid.uuid4().hex[:6]


# P235: the typed shape (the tests-tree mypy slice — the helper was
# untyped, tripping no-untyped-def here and no-untyped-call at its
# three call sites)
def _posted_sale(
    org: Organisation,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    gst: Decimal,
    *,
    user_id: UUID | None = None,
    on: date = ON,
) -> InvoiceDocument:
    """A sales document posted through the production path (the p183
    convention — the posting is the P&L truth)."""
    doc = create_test_invoice(
        org, contact, document_type="SALES_INVOICE",
        issue_date=on, due_date=on,
        status="APPROVED", total_excl=net, gst_total=gst,
        total_incl=net + gst,
        document_number=f"INV-P226-{_hex()}",
        currency="SGD",
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p226 oos",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code,
        tax_rate=tax_code.rate if tax_code.rate is not None else Decimal("0"),
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=net, base_gst_amount=gst,
    )
    JournalService.post_invoice(org.id, doc, user_id=user_id)
    return doc


class TestBox13OutOfScopeP226:
    def test_pure_os_period_computes_zero_variance(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The audit's own shape: a posted OS S$10 supply (revenue,
        no F5 box). The GL basis reads 10.00; the document basis
        cannot; the OOS figure explains the divergence — the
        UNEXPLAINED variance reads 0.00 and the P208 gate does not
        fire. (RED on the unfixed tree: variance reads 10.00.)"""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _posted_sale(
            org, contact, test_tax_codes["OS"],
            test_accounts["4000"], Decimal("10.00"), Decimal("0.00"),
            user_id=test_user.id,
        )
        payload = GSTCalculationService.get_f5_box_amounts(
            org.id, PERIOD[0], PERIOD[1]
        )
        assert payload["box13"] == "10.00", (
            "the GL read includes the OS revenue (the P&L truth)"
        )
        assert payload["box13_document_basis"] == "0.00", (
            "OS carries no supply box — the document basis excludes it"
        )
        assert payload["box13_out_of_scope"] == "10.00", (
            "the OOS figure rides the payload as the disclosed "
            "reconciling item"
        )
        assert payload["box13_gl_variance"] == "0.00", (
            "10 − 0 − 10: the OOS revenue is EXPLAINED divergence — "
            "the variance must read 0.00, not 10.00 (the P208 gate "
            "must not force REVIEWED on an out-of-scope-only period)"
        )

    def test_mixed_sr_os_period_keeps_the_sr_basis_verbatim(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The characterization contract: the SR document-sum basis is
        untouched (the pre-P183 behaviour the suites pin); the OS arm
        joins only as the disclosed reconciling key and the variance
        still ties."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _posted_sale(
            org, contact, test_tax_codes["SR"],
            test_accounts["4000"], Decimal("100.00"), Decimal("9.00"),
            user_id=test_user.id,
        )
        _posted_sale(
            org, contact, test_tax_codes["OS"],
            test_accounts["4000"], Decimal("10.00"), Decimal("0.00"),
            user_id=test_user.id,
        )
        payload = GSTCalculationService.get_f5_box_amounts(
            org.id, PERIOD[0], PERIOD[1]
        )
        assert payload["box1"] == "100.00"
        assert payload["box6"] == "9.00"
        assert payload["box13_document_basis"] == "100.00", (
            "the SR basis keeps its pre-P183 shape verbatim"
        )
        assert payload["box13"] == "110.00"
        assert payload["box13_out_of_scope"] == "10.00"
        assert payload["box13_gl_variance"] == "0.00"

    def test_unexplained_divergence_still_reads_nonzero(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The P208 gate keeps its teeth: a journal-only revenue
        posting (the document-sum can never see it) still reads as the
        UNEXPLAINED divergence — the OOS subtraction must not mask
        real reconciliation gaps."""
        org = test_organisation
        JournalService.create_entry(
            org.id,
            entry_date=ON,
            source_type="MANUAL",
            narration=f"p226 unexplained {_hex()}",
            user_id=test_user.id,
            fiscal_period_id=test_fiscal_period.id,
            lines=[
                {
                    "account_id": test_accounts["1410"].id,
                    "debit": Decimal("50.00"),
                    "credit": Decimal("0"),
                    "description": "p226 debit leg",
                },
                {
                    "account_id": test_accounts["4000"].id,
                    "debit": Decimal("0"),
                    "credit": Decimal("50.00"),
                    "description": "p226 revenue leg",
                },
            ],
        )
        payload = GSTCalculationService.get_f5_box_amounts(
            org.id, PERIOD[0], PERIOD[1]
        )
        assert payload["box13"] == "50.00"
        assert payload["box13_out_of_scope"] == "0.00"
        assert payload["box13_gl_variance"] == "50.00", (
            "the journal-only revenue is UNEXPLAINED divergence — the "
            "variance keeps reading it (the P208 gate's own basis)"
        )
