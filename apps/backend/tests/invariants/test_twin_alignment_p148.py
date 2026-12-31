"""P148 / Leg A — the SQL-twin alignment rung v1.2.37 (audit report
_3's F-06, the deferred audit 1's L-07 extended by N-4).

The finding (confirmed at source at ``18c51c76``): the twin
``gst.compute_f5_return`` (``database_schema.sql:2073-2433``) diverges
from the Python truth (``calculation_service.py:228-321`` +
``return_service.py:347-357``) on SIX seams — Box 1 (the RC
deemed-supply), Box 13 (the out-of-scope overcount), Box 9 (the ZP
fill Python never does), the apportionment/De Minimis basis (the P145
RC exclusion), the legacy fallback (the zero-base rows), and the
INSERT idempotence (the UNIQUE trip on recompute). No production
caller — but the codebase carries two statutory computations that
disagree; the "two truths, one basis" doctrine is broken for any
operator or migration that invokes the SQL function.

This suite pins the ALIGNED behavior (RED against the current twin):
each test builds the minimal fixture, invokes the twin, and asserts
the Python truth's shape.
"""

import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    GSTReturn,
    InvoiceDocument,
    InvoiceLine,
    Organisation,
    TaxCode,
)
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

SCHEMA = Path("database_schema.sql")


def _hex() -> str:
    return uuid4().hex[:8]


def _std_code(org: Organisation) -> TaxCode:
    """A standard-rated output code (Box 1 + Box 6)."""
    return TaxCode.objects.create(
        org=org, code=f"TX{_hex()}", name="TX", description="std",
        rate=Decimal("0.0900"), is_gst_charged=True, is_input=False,
        is_output=True, is_claimable=True, is_active=True,
        effective_from=date(2024, 1, 1), f5_supply_box=1, f5_tax_box=6,
    )


def _es_code(org: Organisation) -> TaxCode:
    """An exempt-supply output code (Box 3 — never in Box 13's basis? No:
    Box 13 counts supply-box 1/2/3 lines — the EXEMPT line IS revenue)."""
    return TaxCode.objects.create(
        org=org, code=f"ES{_hex()}", name="ES", description="exempt",
        rate=Decimal("0.0000"), is_gst_charged=False, is_input=False,
        is_output=True, is_claimable=True, is_active=True,
        effective_from=date(2024, 1, 1), f5_supply_box=3,
    )


def _os_code(org: Organisation) -> TaxCode:
    """An out-of-scope output code (NO supply box — never revenue)."""
    return TaxCode.objects.create(
        org=org, code=f"OS{_hex()}", name="OS", description="out of scope",
        rate=Decimal("0.0000"), is_gst_charged=False, is_input=False,
        is_output=True, is_claimable=True, is_active=True,
        effective_from=date(2024, 1, 1), f5_supply_box=None,
    )


def _rc_code(org: Organisation) -> TaxCode:
    """A reverse-charge input code (the P95 shape: Box 14 + the deemed
    supplies in Box 1, the output tax in Box 6)."""
    return TaxCode.objects.create(
        org=org, code=f"RS{_hex()}", name="RS", description="reverse charge",
        rate=Decimal("0.0900"), is_gst_charged=True, is_input=True,
        is_output=False, is_claimable=True, is_reverse_charge=True,
        is_active=True, effective_from=date(2024, 1, 1),
        f5_purchase_box=5, f5_tax_box=7,
    )


def _zp_code(org: Organisation) -> TaxCode:
    """The literal ZP seed code (Box 9 is MANUAL — Python never fills it
    from ZP purchases; the twin's query filters tc.code = 'ZP')."""
    zp, _ = TaxCode.objects.get_or_create(
        org=org, code="ZP",
        defaults={
            "name": "Zero-rated purchase",
            "description": "zero-rated purchase",
            "rate": Decimal("0.0000"), "is_gst_charged": False,
            "is_input": True, "is_output": False, "is_claimable": True,
            "is_active": True, "effective_from": date(2024, 1, 1),
            "f5_purchase_box": 5,
        },
    )
    return zp


def _line(
    org: Organisation,
    doc: InvoiceDocument,
    tax_code: TaxCode,
    account: Account,
    amount: Decimal,
    gst: Decimal,
    base_amount: Decimal | None = None,
    base_gst: Decimal | None = None,
) -> InvoiceLine:
    return InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="P148 line",
        account=account, quantity=Decimal("1"), unit_price=amount,
        tax_code=tax_code,
        tax_rate=tax_code.rate if tax_code.rate is not None else Decimal("0"),
        line_amount=amount, gst_amount=gst, total_amount=amount + gst,
        base_line_amount=amount if base_amount is None else base_amount,
        base_gst_amount=gst if base_gst is None else base_gst,
    )


def _sale(
    org: Organisation,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    gst: Decimal,
    user_id=None,
) -> InvoiceDocument:
    doc = create_test_invoice(
        org, contact, document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 15), due_date=date(2024, 2, 15),
        status="APPROVED", total_excl=net, gst_total=gst, total_incl=net + gst,
        document_number=f"INV-P148-{_hex()}", currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    # P183 (ADR-P183): the sales fixture posts through the production
    # path — Box 13 is the P&L basis (the GL journal read) and the
    # twin's row must carry the books behind it.
    from apps.journal.services import JournalService  # noqa: PLC0415

    JournalService.post_invoice(org.id, doc, user_id=user_id)
    return doc


def _purchase(
    org: Organisation,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    gst: Decimal,
) -> InvoiceDocument:
    doc = create_test_invoice(
        org, contact, document_type="PURCHASE_INVOICE",
        issue_date=date(2024, 1, 10), due_date=date(2024, 2, 10),
        status="APPROVED", total_excl=net, gst_total=gst, total_incl=net + gst,
        document_number=f"PUR-P148-{_hex()}", currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _twin(org: Organisation) -> GSTReturn:
    """Invoke the twin (the schema file's own function, already applied to
    the test DB) and read the landed row back through the ORM."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT gst.compute_f5_return(%s, %s, %s)",
            [str(org.id), "2024-01-01", "2024-01-31"],
        )
        return GSTReturn.objects.get(id=cursor.fetchone()[0])


class TestTwinAlignmentP148:
    """The six behavioral pins — RED against the divergent twin."""

    def test_the_rc_deemed_supply_enters_boxes_1_and_6(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
    ) -> None:
        """P95: an RC line's value ALSO enters Box 1 and its output tax
        Box 6 (not Box 14 alone)."""
        org = test_organisation
        contact = create_test_contact(org)
        account = test_accounts["5000"]
        rc = _rc_code(org)
        _purchase(org, contact, rc, account, Decimal("100.00"), Decimal("9.00"))

        row = _twin(org)
        assert row.box14_reverse_charge_supplies == Decimal("100.0000")
        assert row.box1_std_rated_supplies == Decimal("100.0000"), (
            "the P95 deemed-supply: the RC value joins Box 1"
        )
        assert row.box6_output_tax == Decimal("9.0000"), (
            "the RC output tax is accounted in Box 6"
        )

    def test_the_out_of_scope_line_never_enters_box_13(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: object,
        test_user: AppUser,
    ) -> None:
        """Box 13 counts only the supply-box 1/2/3 mapped lines — the
        out-of-scope line is not revenue."""
        org = test_organisation
        contact = create_test_contact(org)
        account = test_accounts["4000"]
        _sale(org, contact, _std_code(org), account,
              Decimal("100.00"), Decimal("9.00"), user_id=test_user.id)
        _sale(org, contact, _os_code(org), account,
              Decimal("50.00"), Decimal("0.00"), user_id=test_user.id)

        row = _twin(org)
        # P183 premise flip: under the P&L basis the out-of-scope sale
        # DOES enter Box 13 — it posts to the REVENUE account, it is
        # accounting revenue (Box 13 is NOT gated by the supply-box
        # mapping; IRAS's revenue figure includes non-GST revenue). The
        # out-of-scope EXCLUSION was the document-basis rule — it rides
        # the disclosed reconciliation key (100.00 vs the GL 150.00).
        # P227 (V3): the OOS figure is the KNOWN reconciling item — the
        # variance reads the UNEXPLAINED divergence only (150 − 100 −
        # 50 = 0), the same basis the Python compute carries (the
        # p226 gate's own pin for this shape: variance 0.00). The
        # pre-P227 twin pinned 50.0000 — the ordering bug's stale
        # value (the OOS SELECT INTO ran after the variance read its
        # := 0 initializer).
        assert row.box13_total_revenue == Decimal("150.0000"), (
            "the P&L basis carries BOTH sales — the out-of-scope sale is "
            "revenue in the books (posted to 4000)"
        )
        assert row.box13_document_basis == Decimal("100.0000"), (
            "the document-sum keeps the supply-box gating — the "
            "out-of-scope line stays out of the document basis"
        )
        assert row.box13_gl_variance == Decimal("0.0000"), (
            "the OOS sale is the KNOWN reconciling item — the variance "
            "is the UNEXPLAINED divergence only (the Python compute's "
            "own basis, one truth)"
        )

    def test_a_pure_os_period_carries_zero_variance(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: object,
        test_user: AppUser,
    ) -> None:
        """P227 (V3): the pure-OS period — the twin's own LSG10-L03
        false-positive shape. Pre-P227 the twin stored variance
        50.0000 for a period whose every dollar is out-of-scope
        revenue (the dead OOS subtraction); the Python compute
        already answers 0.00 (the p226 gate). One truth."""
        org = test_organisation
        contact = create_test_contact(org)
        account = test_accounts["4000"]
        _sale(org, contact, _os_code(org), account,
              Decimal("50.00"), Decimal("0.00"), user_id=test_user.id)

        row = _twin(org)
        assert row.box13_total_revenue == Decimal("50.0000")
        assert row.box13_document_basis == Decimal("0.0000")
        assert row.box13_gl_variance == Decimal("0.0000"), (
            "a pure out-of-scope period is EXPLAINED divergence — the "
            "twin must never force the REVIEWED detour the Python "
            "side already retired"
        )

    def test_a_miscoded_input_line_on_a_sales_document_is_oos_on_both_sides(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: object,
        test_user: AppUser,
    ) -> None:
        """P227 (V4): the is_output alignment — a SALES line coded
        with an input-side code (no supply box, is_output FALSE) is a
        reconciling item on BOTH sides. Python's arm is the
        document-side shape (side == SALES + supply_box IS NULL, no
        is_output filter); the twin's `tc.is_output = TRUE` filter
        diverged — the mis-coded line counted as OOS in Python but
        not in the twin."""
        from apps.gst.services.calculation_service import (
            GSTCalculationService,
        )

        org = test_organisation
        contact = create_test_contact(org)
        account = test_accounts["4000"]
        # an input-side code with NO supply box (the TX family's
        # shape — is_input TRUE, is_output FALSE, f5_supply_box NULL)
        miscoded = TaxCode.objects.create(
            org=org, code=f"MC{_hex()}", name="MC", description="miscoded",
            rate=Decimal("0.0900"), is_gst_charged=True, is_input=True,
            is_output=False, is_claimable=True, is_active=True,
            effective_from=date(2024, 1, 1), f5_supply_box=None,
        )
        _sale(org, contact, miscoded, account,
              Decimal("80.00"), Decimal("7.20"), user_id=test_user.id)

        row = _twin(org)
        assert row.box13_total_revenue == Decimal("80.0000"), (
            "the mis-coded line is revenue in the books"
        )
        assert row.box13_document_basis == Decimal("0.0000"), (
            "no supply box — the document-sum basis never carries it"
        )
        assert row.box13_gl_variance == Decimal("0.0000"), (
            "the mis-coded sales line is the KNOWN reconciling item "
            "(OOS) on the twin side — the same classification the "
            "Python compute carries"
        )
        # and the Python compute agrees (one truth, both sides)
        boxes = GSTCalculationService.get_f5_box_amounts(
            org.id, "2024-01-01", "2024-01-31"
        )
        assert Decimal(boxes["box13_out_of_scope"]) == Decimal("80.00"), (
            "the Python side's OOS figure carries the mis-coded line "
            "(the document-side definition)"
        )
        assert Decimal(boxes["box13_gl_variance"]) == Decimal("0.00")

    def test_box9_stays_manual(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
    ) -> None:
        """The ZP purchase never fills Box 9 by code (the Python truth:
        manual-only)."""
        org = test_organisation
        contact = create_test_contact(org)
        account = test_accounts["5000"]
        _purchase(org, contact, _zp_code(org), account, Decimal("80.00"), Decimal("0.00"))

        row = _twin(org)
        assert row.box9_imports_under_schemes == Decimal("0"), (
            "Box 9 is manual-only — the ZP fill is a divergence"
        )

    def test_the_apportionment_basis_excludes_the_rc_value(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: object,
        test_user: AppUser,
    ) -> None:
        """The P145 basis: the RC value leaves the numerator AND the
        denominator (the IRAS partial-exemption formula). taxable =
        (Box1 − RC) + Box2; total = taxable + Box3."""
        org = test_organisation
        contact = create_test_contact(org)
        account = test_accounts["4000"]
        _sale(org, contact, _std_code(org), account,
              Decimal("100.00"), Decimal("9.00"), user_id=test_user.id)
        _sale(org, contact, _es_code(org), account,
              Decimal("100.00"), Decimal("0.00"), user_id=test_user.id)
        _purchase(org, contact, _rc_code(org),
                  test_accounts["5000"], Decimal("100.00"), Decimal("9.00"))

        row = _twin(org)
        # the discriminator: Box 1 INCLUDES the RC value (200) — only
        # then does the basis exclusion become observable
        assert row.box1_std_rated_supplies == Decimal("200.0000"), (
            "Box 1 includes the RC deemed-supply (the P95 rule)"
        )
        # aligned: (200 − 100 RC) / ((200 − 100) + 100 exempt) = 50%
        assert row.apportionment_rate == 50, (
            "the RC value leaves the apportionment formula (the P145 basis)"
        )

    def test_the_legacy_fallback_counts_zero_base_rows(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
    ) -> None:
        """A legacy row with base_line_amount = 0 but line_amount = 100
        counts through the fallback (the Python COALESCE/NULLIF shape)."""
        org = test_organisation
        contact = create_test_contact(org)
        account = test_accounts["4000"]
        doc = create_test_invoice(
            org, contact, document_type="SALES_INVOICE",
            issue_date=date(2024, 1, 15), due_date=date(2024, 2, 15),
            status="APPROVED", total_excl=Decimal("100.00"),
            gst_total=Decimal("9.00"), total_incl=Decimal("109.00"),
            document_number=f"INV-P148-{_hex()}", currency="SGD",
        )
        _line(org, doc, _std_code(org), account,
              Decimal("100.00"), Decimal("9.00"),
              base_amount=Decimal("0"), base_gst=Decimal("0"))

        row = _twin(org)
        assert row.box1_std_rated_supplies == Decimal("100.0000"), (
            "the legacy zero-base row counts via line_amount"
        )
        assert row.box6_output_tax == Decimal("9.0000"), (
            "the legacy zero-base GST counts via gst_amount"
        )

    def test_the_recompute_is_idempotent(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: object,
        test_user: AppUser,
    ) -> None:
        """A second call for the same period lands a fresh row (no UNIQUE
        trip — the re-compute doctrine)."""
        org = test_organisation
        contact = create_test_contact(org)
        account = test_accounts["4000"]
        _sale(org, contact, _std_code(org), account,
              Decimal("100.00"), Decimal("9.00"), user_id=test_user.id)

        first = _twin(org)
        second = _twin(org)
        assert first.id != second.id, (
            "the recompute replaces the period's row (the UNIQUE never trips)"
        )
        assert GSTReturn.objects.filter(org=org).count() == 1, (
            "one row per period — the prior COMPUTED row is replaced"
        )


class TestTwinSourceGatesP148:
    """The static source gates — the six conjuncts in the function body
    + the rung pin."""

    def test_the_function_body_carries_the_alignment(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        body_match = re.search(
            r"CREATE OR REPLACE FUNCTION gst\.compute_f5_return.*?\$\$;",
            sql, re.DOTALL,
        )
        assert body_match is not None, "the twin function ships in the schema"
        body = body_match.group(0)
        # 1. the legacy fallback in the box sums
        assert "COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount)" in body, (
            "the twin's box sums carry the legacy fallback"
        )
        # 2. the positive status list (the Python truth's own)
        assert "'APPROVED', 'SENT', 'PARTIALLY_PAID', 'PAID', 'OVERDUE'" in body, (
            "the positive status list — the Python truth's own"
        )
        # 3. Box 13's mapped-lines join (the out-of-scope exclusion)
        assert "tc.f5_supply_box IN (1, 2, 3)" in body, (
            "Box 13 counts only the mapped supply lines"
        )
        # 4. Box 9 manual-only
        assert "v_box9 := 0" in body or "v_box9   := 0" in body, (
            "Box 9 stays manual-only"
        )
        # 5. the RC-excluded basis
        assert "v_rc_value" in body, (
            "the RC value leaves the apportionment formula"
        )
        # 6. the recompute idempotence
        assert "DELETE FROM gst.return" in body, (
            "the recompute replaces the prior row"
        )

    def test_the_header_carries_the_rung(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        # P158 in-step: v1.2.42 -> v1.2.48; P183 in-step: -> v1.2.52 (the
        # Box-13 P&L-sourcing rung). Both asserts read the LIVE header +
        # the live changelog row (this suite's locator rides in-step —
        # the P158 precedent).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P226 in-step: v1.2.68 -> v1.2.69 (the P224-doctrine-completion rung).
# P227 in-step: v1.2.69 -> v1.2.70 (the fresh-eyes-audit rung — the OOS
# ordering fix + the is_output alignment THIS suite pins).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 45/150: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 45/150).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 45/150 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P264 in-step: the v1.2.88 provenance + bank-identity rung
        # (the is_manual column + the two coverage CHECKs + the guard
        # trigger + the two partial unique bank-identity indexes).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in sql, "the header rung"
        assert "v1.2.69 (2026-12-16)" in sql, "the changelog row"
