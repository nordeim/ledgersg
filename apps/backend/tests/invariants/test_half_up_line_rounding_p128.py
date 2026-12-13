"""P128 — the HALF_UP line-rounding alignment (audit 1's F-02/F-07).

The 2026-12-08 independent audit (finding F-02, Medium): "Server line
rounding is banker's rounding (HALF_EVEN), the client and GST engine
use HALF_UP ... A 1-cent difference between the preview the user
approves and the persisted tax invoice, plus a statutory base
(`line_amount`, hence GST and F5 Box 1/6) that depends on a rounding
mode the rest of the system doesn't use." The bundled F-07 (Low):
"the client GST preview disagrees with the server contract —
gst-engine.ts carries 4-dp line subtotal and GST, while the server
stores 2-dp."

The remedy (this suite's contract): the three bare `.quantize()` sites
in DocumentService.add_line become explicitly ROUND_HALF_UP (the
house primitive money()/rate()/display_money()/calculate_line_gst
already are), and the web engine mirrors the same 2-dp arithmetic —
ONE shared boundary table executed by BOTH suites (the audit's own
prescription: "a table-driven test over the boundary values shared by
the backend and vitest suites").

The rows (executed evidence at both boundaries):

- The audit's own row — 3 x 33.335 = 100.005: the exact-half with an
  EVEN kept digit — HALF_UP persists 100.01 (the ambient default
  HALF_EVEN persisted 100.00). This row is the RED proof.
- 1 x 100.005 — the same discriminator on a single unit.
- 1 x 33.335 — the exact-half with an ODD kept digit: BOTH modes
  round up to 33.34 (the row pins that the fix changes nothing here).
- 3 x 33.335 at 10% discount — the P5-era pin (discount 10.0005
  exact at 4dp; line 90.00; GST 8.10; total 98.10): unchanged under
  the explicit mode.
- 1 x 100.0005 at 10% discount — the 4-dp discount boundary:
  10.00005 -> 10.0001 under HALF_UP (HALF_EVEN truncated 10.0000);
  the line is 90.00 either way, but discount_amount itself diverges —
  the discount-side RED proof.
"""

from datetime import date
from decimal import Decimal

import pytest
from django.db import connection

from apps.core.models import Contact, FiscalPeriod, FiscalYear, TaxCode
from apps.invoicing.services import DocumentService

pytestmark = pytest.mark.django_db


def _seed_coa(org_id, gst_registered=True):
    """Seed the REAL chart via the SQL function (the live path)."""
    from apps.core.models import DocumentSequence

    DocumentSequence.objects.filter(org_id=org_id).delete()
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT core.seed_default_chart_of_accounts(%s, %s)",
            [str(org_id), gst_registered],
        )


def _fy_and_period(org):
    fy = FiscalYear.objects.create(
        org=org,
        label="FY2024",
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        is_closed=False,
    )
    FiscalPeriod.objects.create(
        org=org,
        fiscal_year=fy,
        label="Jan 2024",
        period_number=1,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 1, 31),
        is_open=True,
    )


def _sr_tax_code(org):
    return TaxCode.objects.create(
        org=org,
        code="SR",
        description="Standard Rate",
        rate=Decimal("0.0900"),
        is_input=False,
        is_output=True,
        is_claimable=True,
        f5_supply_box=1,
        f5_tax_box=6,
        is_active=True,
        effective_from=date(2024, 1, 1),
    )


def _draft_invoice(org):
    contact = Contact.objects.create(
        org=org, contact_type="CUSTOMER", name="Half-Up Cust", email="hu@x.sg"
    )
    return DocumentService.create_document(
        org_id=org.id,
        document_type="SALES_INVOICE",
        contact_id=contact.id,
        issue_date=date(2024, 1, 15),
    )


def _add_sr_line(org, quantity, unit_price, discount_pct=None):
    """The shared-table row executor: one SR line through the seam."""
    _seed_coa(org.id, gst_registered=True)
    _fy_and_period(org)
    document = _draft_invoice(org)
    tax_code = _sr_tax_code(org)
    from apps.core.models import Account

    revenue = Account.objects.get(org=org, code="4000")
    return DocumentService.add_line(
        org_id=org.id,
        document_id=document.id,
        account_id=revenue.id,
        description="Boundary row",
        quantity=Decimal(quantity),
        unit_price=Decimal(unit_price),
        tax_code_id=tax_code.id,
        discount_pct=Decimal(discount_pct) if discount_pct is not None else None,
    )


# ---------------------------------------------------------------------------
# The shared boundary table (mirrored row-for-row by the vitest suite —
# src/lib/__tests__/gst-engine.test.ts, describe("server-aligned
# HALF_UP boundary table (P128)"). The persisted figures must equal the
# documented client preview figures at EVERY row: that equality is the
# audit's own definition of the fix.
# ---------------------------------------------------------------------------

BOUNDARY_TABLE = [
    # (qty, unit_price, discount_pct, line_amount, gst_amount, total, why)
    # the audit's own row — the RED proof (HALF_EVEN persisted 100.00)
    ("3", "33.335", None, "100.01", "9.00", "109.01",
     "exact-half, even kept digit: HALF_UP persists 100.01"),
    ("1", "100.005", None, "100.01", "9.00", "109.01",
     "the same discriminator, single unit"),
    # both-modes row — the fix changes nothing at an odd kept digit
    ("1", "33.335", None, "33.34", "3.00", "36.34",
     "exact-half, odd kept digit: both modes round up"),
    # the P5-era discount pin — unchanged under the explicit mode
    ("3", "33.335", "10", "90.00", "8.10", "98.10",
     "discount 10.0005 exact at 4dp; 89.9995 -> 90.00 (both modes)"),
    # the 4dp discount boundary — the discount-side RED proof
    ("1", "100.0005", "10", "90.00", "8.10", "98.10",
     "discount 10.00005 -> 10.0001 (HALF_UP; HALF_EVEN gave 10.0000)"),
]


class TestHalfUpLineRoundingP128:
    """F-02/F-07: the statutory base and the preview agree, at HALF_UP."""

    @pytest.mark.parametrize(
        "quantity,unit_price,discount_pct,line_amount,gst_amount,total,why",
        BOUNDARY_TABLE,
    )
    def test_the_shared_boundary_table(
        self,
        test_organisation,
        quantity,
        unit_price,
        discount_pct,
        line_amount,
        gst_amount,
        total,
        why,
    ):
        line = _add_sr_line(test_organisation, quantity, unit_price, discount_pct)
        assert line.line_amount == Decimal(line_amount), (
            f"line_amount (the statutory base): expected {line_amount} — {why}; "
            f"got {line.line_amount}"
        )
        assert line.gst_amount == Decimal(gst_amount), (
            f"gst_amount: expected {gst_amount}; got {line.gst_amount}"
        )
        assert line.total_amount == Decimal(total), (
            f"total_amount: expected {total}; got {line.total_amount}"
        )

    def test_the_discount_boundary_is_half_up_at_4dp(self, test_organisation) -> None:
        """F-02's discount leg: the 4dp discount quantize is explicit.

        100.0005 x 10% = 10.00005 -> 10.0001 under HALF_UP; the
        ambient-context default persisted 10.0000 (banker's). The line
        amount lands 90.00 either way — the divergence lives in the
        PERSISTED discount_amount column, and the audit's fix pins the
        mode on every quantize site, not only the 2dp ones.
        """
        line = _add_sr_line(test_organisation, "1", "100.0005", "10")
        assert line.discount_amount == Decimal("10.0001"), (
            "discount_amount must quantize 10.00005 to 10.0001 (HALF_UP); "
            f"got {line.discount_amount}"
        )

    def test_the_preview_contract_is_the_persisted_contract(self, test_organisation) -> None:
        """F-07's half: the values the web engine's shared table asserts
        (the same BOUNDARY_TABLE rows in the vitest suite) are exactly
        what add_line persists — one cent, one mode, one contract.

        This is the row-level statement of the audit's definition:
        'the preview the user approves' == 'the persisted tax invoice'.
        Executed with the audit's own row (3 x 33.335).
        """
        line = _add_sr_line(test_organisation, "3", "33.335", None)
        # the vitest suite asserts line_subtotal "100.0100",
        # gst_amount "9.0000", line_total "109.0100" for the same row —
        # the toFixed(4) renderings of these exact figures.
        assert line.line_amount == Decimal("100.01")
        assert line.gst_amount == Decimal("9.00")
        assert line.total_amount == Decimal("109.01")
