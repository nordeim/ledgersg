"""
P193 (report 2's H-03) — the IGDS pair-gating in BOTH implementations:
a NON-IGDS organisation's F5 never populates the IGDS Boxes 18/20, even
under residual apportionment.

The audit's live evidence: a non-IGDS organisation with S$750 taxable
supplies and S$9 residual input tax produced Box 7 = S$9, Box 8 =
S$58.50, **Box 18 = S$58.50 and Box 20 = S$58.5000** while its own
payload said `igds_section="not_applicable"`. Root cause: the Python
`if apportioned:` block (return_service) unconditionally restores
Box 18 = Box 8 and Box 20 = 18 + 19 AFTER the earlier igds_approved
gate zeroed them — and the SQL twin `gst.compute_f5_return` has no
IGDS predicate at all (the pair derives for EVERY organisation; the
Python/SQL twins disagree in the ordinary non-apportionment case
too).

The fix carries the gate to the FINAL derivation: the `if apportioned:`
block re-derives 18/20 only for IGDS organisations, and the SQL twin
gains the same predicate (schema rung v1.2.53's FUNCTION-BODY rider).
This module pins the audit's own named missing fixture — non-IGDS +
residual apportionment — at BOTH implementations, plus the standing
IGDS behaviours re-pinned.
"""

import uuid
from datetime import date
from decimal import Decimal

import pytest
from django.db import connection

from apps.core.models import (
    GSTReturn,
    Organisation,
    TaxCode,
)
from apps.gst.services import GSTReturnService
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db


def _hex() -> str:
    return uuid.uuid4().hex[:6]


def _es(org: Organisation) -> TaxCode:
    return TaxCode.objects.create(
        org=org, code=f"ES{_hex()}", name="ES", description="Exempt supply",
        rate=Decimal("0.0000"), is_gst_charged=False, is_input=False,
        is_output=True, is_claimable=True, f5_supply_box=3, f5_tax_box=None,
        is_active=True, effective_from=date(2024, 1, 1),
    )


def _tx(org: Organisation) -> TaxCode:
    return TaxCode.objects.create(
        org=org, code=f"TX{_hex()}", name="TX", description="Taxable purchase",
        rate=Decimal("0.0900"), is_gst_charged=True, is_input=True,
        is_output=False, is_claimable=True, f5_purchase_box=5, f5_tax_box=7,
        is_active=True, effective_from=date(2024, 1, 1),
    )


def _residual(org: Organisation) -> TaxCode:
    return TaxCode.objects.create(
        org=org, code=f"TR{_hex()}", name="TX-RE", description="Residual input",
        rate=Decimal("0.0900"), is_gst_charged=True, is_input=True,
        is_output=False, is_claimable=False, is_residual_input_tax=True,
        f5_purchase_box=5, f5_tax_box=7, is_active=True,
        effective_from=date(2024, 1, 1),
    )


def _doc(org, contact, tax_code, account, net, gst, doc_type, issue):
    doc = create_test_invoice(
        org, contact,
        document_type=doc_type,
        issue_date=issue,
        due_date=date(2026, 4, 15),
        status="APPROVED",
        total_excl=net, gst_total=gst, total_incl=net + gst,
        document_number=f"{'INV' if doc_type == 'SALES_INVOICE' else 'PUR'}-P193-{_hex()}",
        currency="SGD",
    )
    from apps.core.models import InvoiceLine

    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="P193 line",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code,
        tax_rate=tax_code.rate if tax_code.rate is not None else Decimal("0"),
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=net, base_gst_amount=gst,
    )
    return doc


@pytest.fixture
def apportionable_books(test_organisation, test_accounts, test_tax_codes):
    """The audit's named missing fixture SHAPE (books only — each row
    mints its return through its OWN implementation under test): a
    period holding a standard-rated sale (Box 1/6), an exempt sale
    (Box 3 — the apportionment denominator), a claimable purchase
    (Box 5/7) and a RESIDUAL input-tax purchase (the apportioned Box 7
    growth). The org's own frequency is set monthly (the P193 binding).
    """
    org = test_organisation
    org.gst_filing_frequency = "monthly"
    org.save(update_fields=["gst_filing_frequency"])

    contact = create_test_contact(org, name="P193 Apportion Customer")
    sale_account = test_accounts["4000"]
    purchase_account = test_accounts["5000"]

    _doc(org, contact, test_tax_codes["SR"], sale_account,
         Decimal("1000.00"), Decimal("90.00"), "SALES_INVOICE", date(2026, 3, 5))
    _doc(org, contact, _es(org), sale_account,
         Decimal("500.00"), Decimal("0"), "SALES_INVOICE", date(2026, 3, 6))
    _doc(org, contact, _tx(org), purchase_account,
         Decimal("200.00"), Decimal("18.00"), "PURCHASE_INVOICE", date(2026, 3, 8))
    _doc(org, contact, _residual(org), purchase_account,
         Decimal("100.00"), Decimal("9.00"), "PURCHASE_INVOICE", date(2026, 3, 9))
    return org


class TestNonIgesApportionmentP193:
    def test_python_non_igds_residual_apportionment_leaves_18_20_zero(
        self, test_organisation, apportionable_books
    ):
        """RED for H-03: the audit's own numbers — a non-IGDS org whose
        Box 7 grows by the apportioned residual must NOT see Boxes 18/20
        restored (the pre-fix `if apportioned:` block unconditionally
        wrote 18 = Box 8)."""
        assert test_organisation.igds_approved is False
        gst_return = GSTReturnService.create_return_periods(
            org_id=test_organisation.id, filing_frequency="MONTHLY",
            start_date=date(2026, 3, 1), periods=1,
        )[0]
        computed = GSTReturnService.generate_f5(
            org_id=test_organisation.id, return_id=gst_return.id
        )
        # the apportionment DID run (Box 7 grew beyond the claimable
        # purchase's 18.00): the residual 9.00 apportioned by the
        # standard-method rate
        assert computed.box7_input_tax_claimable >= Decimal("18.0000")
        assert computed.residual_input_tax > 0
        # the IGDS pair stays blank for the general filer
        assert computed.box18_net_gst_copy == Decimal("0"), (
            "a non-IGDS org's Box 18 must stay 0 even under residual "
            "apportionment — the IGDS section is not the general "
            "filer's form (report 2's H-03: the live org showed "
            "Box 18 = S$58.50 while its payload said "
            "igds_section=not_applicable)"
        )
        assert computed.box20_total_tax == Decimal("0")

    def test_python_igds_residual_apportionment_keeps_the_derived_pair(
        self, test_organisation, apportionable_books
    ):
        """The standing IGDS behaviour re-pinned under the same
        apportionment fixture: an IGDS org's 18 = the FINAL Box 8
        (post-apportionment) and 20 = 18 + 19."""
        test_organisation.igds_approved = True
        # P221 in-step: the flip carries its evidence (chk_igds_evidence)
        test_organisation.igds_approval_reference = "IGDS-P193-0001"
        test_organisation.igds_approval_date = date(2026, 1, 1)
        test_organisation.save(
            update_fields=[
                "igds_approved",
                "igds_approval_reference",
                "igds_approval_date",
            ]
        )
        gst_return = GSTReturnService.create_return_periods(
            org_id=test_organisation.id, filing_frequency="MONTHLY",
            start_date=date(2026, 3, 1), periods=1,
        )[0]
        computed = GSTReturnService.generate_f5(
            org_id=test_organisation.id, return_id=gst_return.id
        )
        assert computed.residual_input_tax > 0
        assert computed.box18_net_gst_copy == computed.box8_net_gst
        assert computed.box20_total_tax == (
            computed.box18_net_gst_copy + computed.box19_deferred_import_gst
        )

    def test_sql_twin_non_igds_leaves_18_20_zero(
        self, test_organisation, apportionable_books
    ):
        """RED for H-03's SQL half: `gst.compute_f5_return` (the twin)
        must carry the SAME IGDS predicate — the pre-fix function
        derived 18/20 for EVERY organisation (report 2's Reasoned
        half: 'the SQL twin has no IGDS predicate at all'). The twin
        creates its own return row (the p148 invocation shape)."""
        assert test_organisation.igds_approved is False
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(test_organisation.id), "2026-03-01", "2026-03-31"],
            )
            twin_id = cursor.fetchone()[0]
        twin_row = GSTReturn.objects.get(id=twin_id)
        # the twin's apportionment ran (its own residual derivation)
        assert twin_row.residual_input_tax > 0
        assert twin_row.box18_net_gst_copy == Decimal("0"), (
            "the SQL twin's Box 18 derivation must gate on "
            "core.organisation.igds_approved — the pre-fix function "
            "wrote 18 = Box 8 for every organisation"
        )
        assert twin_row.box20_total_tax == Decimal("0")

    def test_sql_twin_igds_keeps_the_derived_pair(
        self, test_organisation, apportionable_books
    ):
        """The twin's IGDS arm re-pinned: an IGDS org's twin row keeps
        18 = Box 8 and 20 = 18 + 19 (the P99/A11 contract)."""
        test_organisation.igds_approved = True
        # P221 in-step: the flip carries its evidence (chk_igds_evidence)
        test_organisation.igds_approval_reference = "IGDS-P193-0001"
        test_organisation.igds_approval_date = date(2026, 1, 1)
        test_organisation.save(
            update_fields=[
                "igds_approved",
                "igds_approval_reference",
                "igds_approval_date",
            ]
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(test_organisation.id), "2026-03-01", "2026-03-31"],
            )
            twin_id = cursor.fetchone()[0]
        twin_row = GSTReturn.objects.get(id=twin_id)
        assert twin_row.box18_net_gst_copy == twin_row.box8_net_gst
        assert twin_row.box20_total_tax == (
            twin_row.box18_net_gst_copy + twin_row.box19_deferred_import_gst
        )
