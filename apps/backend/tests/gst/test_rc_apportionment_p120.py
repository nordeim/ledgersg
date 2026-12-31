"""P120 — the reverse-charge input-tax attribution (audit 1, H-01).

The 2026-12-07 independent audit (finding H-01, High, Verified):
the ``RS`` code claims 100 % of reverse-charge input tax in F5 Box 7.
But reverse charge applies **only to businesses that are not entitled
to full input-tax recovery** — a partially-exempt filer. The full
code-claim overstates Box 7 and understates Box 8 (net GST
under-declared). The audit's fix: "Default RC input tax to not
claimable until attributed, and feed the residual part into the
existing standard-method apportionment."

This suite pins the attribution end to end (schema v1.2.21):

- the SEED: ``RS`` carries ``is_claimable = FALSE`` (fail-closed) +
  ``is_residual_input_tax = TRUE`` (the RC GST flows to the P109
  residual pool), re-seeded by the idempotent P120 UPDATE block
  (the system row AND every org-scoped RS copy);
- the audit's own example, exactly constructible: SR sales 5,500 +
  ES sales 4,500 + an RS purchase 5,000 → Box 1 = 10,500 (incl. the
  5,000 deemed supply), Box 3 = 4,500, taxable basis = 10,500 −
  5,000 = 5,500 (P145: the RC value EXCLUDED per the IRAS Partial
  Exemption guide N1), total = 10,000 → **rate = 55 %**; RC GST
  450 → Box 6 = 450, residual pool = 450 → **Box 7 = 247.50** (the
  audit's own fixture, the P145-corrected basis);
- the self-charge mechanics unchanged (Boxes 14/1/6);
- the fully-taxable case: rate 100 % → the full 450 recovered
  THROUGH the apportionment, never by code.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from apps.core.models import GSTReturn, InvoiceLine, TaxCode
from apps.gst.services import GSTCalculationService, GSTReturnService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, Organisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _schema_sql() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


def _hex() -> str:
    import uuid

    return uuid.uuid4().hex[:6]


def _rs_code(org, **kwargs) -> TaxCode:
    """The org-scoped RS mirror — created THE CATALOGUE'S OWN SHAPE
    (the live system row copied at adoption, so the suite exercises the
    seeded flags, not hand-set ones)."""
    system = TaxCode.objects.filter(org=None, code="RS").order_by("-effective_from").first()
    assert system is not None, (
        "the system catalogue must carry the RS template row "
        "(database_schema.sql's seed — orgs adopt it from there)"
    )
    return TaxCode.objects.create(
        org=org,
        code="RS",
        name=system.name,
        description=system.description,
        rate=system.rate,
        is_gst_charged=True,
        is_input=system.is_input,
        is_output=system.is_output,
        is_claimable=system.is_claimable,
        is_reverse_charge=system.is_reverse_charge,
        is_residual_input_tax=system.is_residual_input_tax,
        f5_supply_box=system.f5_supply_box,
        f5_purchase_box=system.f5_purchase_box,
        f5_tax_box=system.f5_tax_box,
        is_active=True,
        effective_from=date(2024, 1, 1),
        **kwargs,
    )


def _line(org, doc, tax_code, account, amount, gst) -> InvoiceLine:
    return InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=doc.lines.count() + 1,
        description="P120 line",
        account=account,
        quantity=Decimal("1"),
        unit_price=amount,
        tax_code=tax_code,
        tax_rate=tax_code.rate,
        line_amount=amount,
        gst_amount=gst,
        total_amount=amount + gst,
        base_line_amount=amount,
        base_gst_amount=gst,
    )


def _sale(org, contact, tax_code, account, net, gst, issue=date(2024, 1, 15)):
    doc = create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        issue_date=issue,
        due_date=date(2024, 2, 15),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"INV-P120-{_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _purchase(org, contact, tax_code, account, net, gst, issue=date(2024, 1, 10)):
    doc = create_test_invoice(
        org,
        contact,
        document_type="PURCHASE_INVOICE",
        issue_date=issue,
        due_date=date(2024, 2, 10),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"PUR-P120-{_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _draft_return(org, start=date(2024, 1, 1), end=date(2024, 1, 31)) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(2024, 2, 29),
        status="DRAFT",
    )


# ---------------------------------------------------------------------------
# 1. the schema (v1.2.21) — the seed + the idempotent P120 block
# ---------------------------------------------------------------------------


class TestRCSchemaP120:
    def test_the_schema_header_is_v1221(self) -> None:
        import re

        # P121 in-step: v1.2.21 -> v1.2.22 (the period-lock DB trigger).
        # P122 in-step: v1.2.22 -> v1.2.23 (the known-role-password
        # hardening — §15 NOLOGIN + the psql bootstrap seam).
        header = re.search(r"Version:\s+([\d.]+)", _schema_sql())
        # P133 in-step: v1.2.29 -> v1.2.29 (the audit-coverage transient
        # security-artifact rung — the ladder's close + the token_hash redaction).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P158/P189 in-step: the header pin follows the newest rung (v1.2.52).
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
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P264 in-step: the v1.2.88 PR-merge rung re-pin (the coverage
        # is_manual provenance + the bank-identity indexes; the census HOLDS 48/157).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P312 in-step: the v1.2.103 statutory-evidence rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert header and header.group(1) == "1.2.109", (
            "the header must carry the changelog's latest version (v1.2.30 — "
            "the P132 audit-coverage core/gst rung)"
        )
        assert "v1.2.30 (2026-12-08)" in _schema_sql(), "the changelog's newest row"

    def test_the_rs_seed_is_non_claimable(self) -> None:
        """The seed row itself: is_claimable FALSE (the audit's
        fail-closed default)."""
        assert "('RS',   'Reverse Charge'," in _schema_sql(), (
            "the RS seed row must stay findable in the catalogue seed "
            "(P123: the catalogue column order gained name + is_gst_charged)"
        )
        import re

        m = re.search(
            r"\('RS',\s+'Reverse Charge',\s+'Reverse Charge \(9%\)',"
            r"\s*0\.0900,\s*"
            r"(TRUE|FALSE),\s*(TRUE|FALSE),\s*(TRUE|FALSE),\s*(TRUE|FALSE),"
            r"\s*(TRUE|FALSE),",
            _schema_sql(),
        )
        assert m, "the RS seed row must carry the five boolean flags in order"
        (_charged, is_input, is_output,
         is_claimable, is_reverse_charge) = m.groups()
        assert is_claimable == "FALSE", (
            "the RS seed must be non-claimable (audit 1 H-01: reverse charge "
            "applies only to businesses not entitled to full input-tax "
            "recovery — the claim is the standard method's, never the code's)"
        )
        assert is_reverse_charge == "TRUE", "the self-charge mechanics stay"

    def test_the_idempotent_p120_update_block_ships(self) -> None:
        """The upgrade path: the P120 UPDATE re-seeds the system row AND
        every org-scoped RS copy (a v1.2.20 host re-runs it via the §13
        ladder; the WHERE makes the second pass a no-op)."""
        sql = _schema_sql()
        assert "P120" in sql, "the P120 block must exist in the schema file"
        assert (
            "SET is_claimable = FALSE," in sql
            and "is_residual_input_tax = TRUE" in sql
        ), "the P120 UPDATE block flips both flags"
        assert "WHERE code = 'RS'" in sql, (
            "the UPDATE covers the system row and every org-scoped RS copy"
        )


# ---------------------------------------------------------------------------
# 2. the attribution — the audit's own example, through the live catalogue
# ---------------------------------------------------------------------------


class TestRCApportionmentP120:
    def test_the_audits_example_box7_is_247_50_at_55_percent(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """H-01's own numbers, P145-corrected basis: SR 5,500 + ES 4,500
        + an RS service 5,000 → rate 55%, RC GST 450 → Box 6 = 450,
        Box 7 = 247.50 (the apportioned claim — never the raw 450).

        P145 (audit 1's 2026-12-09 H-01): the ORIGINAL P120
        expectations (rate 70%, Box 7 = 315.00) pinned the
        RC-INCLUSIVE basis the 2026-12-07 audit's fix text implied —
        Box 1 (RC value included) fed straight into the ratio. IRAS
        excludes the RC value from the apportionment formula's
        numerator and denominator (Partial Exemption e-Tax Guide
        (6th ed.), N1), so the honest basis is 5,500/10,000 = 55%.
        The rewrite is deliberate: see
        tests/gst/test_rc_excluded_ratio_p145.py for the IRAS-rule
        pin (Box 1 itself stays 10,500 — the deemed supply keeps its
        Box 1 slot)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        rs = _rs_code(org)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("5500.00"), Decimal("495.00"))
        _sale(org, contact, test_tax_codes["ES"], test_accounts["4000"],
              Decimal("4500.00"), Decimal("0.00"))
        _purchase(org, contact, rs, test_accounts["5000"],
                  Decimal("5000.00"), Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(
            org_id=org.id, return_id=ret.id
        )
        assert computed.box1_std_rated_supplies == Decimal("10500.00"), (
            "Box 1 carries the SR sales + the 5,000 deemed supply "
            f"(got {computed.box1_std_rated_supplies})"
        )
        assert computed.box3_exempt_supplies == Decimal("4500.00")
        assert computed.box14_reverse_charge_supplies == Decimal("5000.00")
        assert computed.box6_output_tax == Decimal("450.00") + Decimal("495.00"), (
            "Box 6 carries the SR output tax + the RC self-charge output tax"
        )
        assert computed.apportionment_rate == 55, (
            "the standard-method rate (5,500/10,000 — the RC value EXCLUDED "
            "per the IRAS Partial Exemption guide N1) — got "
            f"{computed.apportionment_rate}"
        )
        assert computed.residual_input_tax == Decimal("450.00"), (
            "the RC GST rides the residual pool"
        )
        assert computed.box7_input_tax_claimable == Decimal("247.50"), (
            "H-01: Box 7 carries the APPORTIONED RC input tax (55% of 450), "
            "never the full code-claim (the audit's under-declared Box 8 "
            "hazard) — got "
            f"{computed.box7_input_tax_claimable}"
        )
        assert computed.box8_net_gst == (Decimal("495.00") + Decimal("450.00")) - Decimal("247.50")

    def test_the_fail_closed_default_excludes_rc_input_tax(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The audit's fix wording: 'default RC input tax to not
        claimable until attributed'. The raw compute (no apportionment
        context) never claims the RC GST by code — a fully-taxable
        fixture shows the pool, not a raw Box 7 claim."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        rs = _rs_code(org)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("10000.00"), Decimal("900.00"))
        _purchase(org, contact, rs, test_accounts["5000"],
                  Decimal("5000.00"), Decimal("450.00"))
        boxes = GSTCalculationService.get_f5_box_amounts(
            org_id=org.id, period_start="2024-01-01", period_end="2024-01-31"
        )
        assert boxes["residual_input_tax"] == "450.00", (
            "the RC GST rides the P109 residual pool"
        )
        assert boxes["box14"] == "5000.00", "Box 14 unchanged"
        assert boxes["box6"] == "1350.00", "the self-charge output tax stays"

    def test_a_fully_taxable_filer_recovers_through_the_apportionment(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The 100 % recovery case: rate 100 % → the full 450 recovered
        THROUGH the standard method, never by code (the engine's raw
        Box 7 stays empty)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=False)
        rs = _rs_code(org)
        _sale(org, contact, test_tax_codes["SR"], test_accounts["4000"],
              Decimal("10000.00"), Decimal("900.00"))
        _purchase(org, contact, rs, test_accounts["5000"],
                  Decimal("5000.00"), Decimal("450.00"))
        ret = _draft_return(org)
        computed = GSTReturnService.generate_f5(
            org_id=org.id, return_id=ret.id
        )
        assert computed.apportionment_rate == 100
        assert computed.box7_input_tax_claimable == Decimal("450.00"), (
            "the fully-taxable case: the apportionment recovers the full "
            "RC input tax (rate 100%) — the code never claims it"
        )

    def test_the_system_catalogue_rs_row_is_the_attribution_shape(self) -> None:
        """The live catalogue itself (the row orgs adopt): the P120
        block re-seeds it — the engine test above exercises a COPY of
        this row, this pin names the source."""
        system = TaxCode.objects.filter(org=None, code="RS").first()
        assert system is not None
        assert system.is_claimable is False, (
            "the system RS row must be non-claimable (v1.2.21)"
        )
        assert system.is_residual_input_tax is True, (
            "the system RS row must feed the residual pool"
        )
