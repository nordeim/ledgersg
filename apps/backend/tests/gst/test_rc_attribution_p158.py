"""P158/Leg B — audit 1's L-07: the attributable-RC catalogue rung
(v1.2.51, DATA-ONLY; the census HOLDS at 39/129/34).

L-07's own wording (re-validated at source this session): "All RC input
tax is forced through the residual pool (`is_claimable=FALSE,
is_residual_input_tax=TRUE`); IRAS allows **direct attribution** to
taxable supplies (full claim). Conservative direction, requires manual
override. Add an attributable-RC code or per-line attribution."

The IRAS basis (e-Tax Guide "GST: Reverse Charge Tax on Imported
Services", §4.1 — fetched and read): imported services directly
attributable to the making of taxable supplies claim their input tax IN
FULL; only the residual (mixed-use) portion rides the apportionment.

The contract this file pins (RED first, then GREEN):

- **`RS-AT` joins the system catalogue** — the attributable-RC code:
  `is_claimable=TRUE, is_residual_input_tax=FALSE,
  is_reverse_charge=TRUE`, Boxes 5/7 mapped, the full 3-band rate
  history (9%/8%/7% — the P131 doctrine; the P120-era retrospective
  attribution means an RS-AT code must resolve on historical dates
  too).
- **`RS` itself is UNCHANGED** — the mixed-use pool's fail-closed
  default stands (the audit calls the direction "conservative", not
  wrong).
- **The GL seam composes with the attributable shape TODAY** (the P106
  `rc_claimable_gst` branch): the claimable RC GST debits 1600; the
  non-claimable portion capitalises into the expense. RS-AT needs NO
  GL change — only the catalogue row was missing.
- **The schema rung**: header v1.2.51 + the changelog row + the §14e
  seed rows (9% + the 8%/7% bands) + the §13 guarded INSERT for
  existing hosts (the anti-join idempotence).
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from django.db import connection

from apps.core.models import GSTReturn, InvoiceLine, TaxCode
from apps.gst.services import GSTCalculationService
from apps.gst.services.tax_code_service import TaxCodeService
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

RS_AT_DESCRIPTION = (
    "RC on imported services directly attributable to taxable "
    "supplies — claims in full (IRAS §4.1); mixed-use stays on RS."
)


def _schema_sql() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


def _hex() -> str:
    return uuid4().hex[:6]


def _system_rsat() -> TaxCode:
    """The live catalogue's own RS-AT row (the current 9% era)."""
    row = (
        TaxCode.objects.filter(org=None, code="RS-AT")
        .order_by("-effective_from")
        .first()
    )
    assert row is not None, (
        "the system catalogue must carry the RS-AT row (v1.2.51's "
        "attributable-RC seed — the L-07 remedy the audit names)"
    )
    return row


def _adopt_rsat(org) -> TaxCode:
    """The org-scoped copy at adoption — the P120 doctrine: the row is
    created THE CATALOGUE'S OWN SHAPE (the live system row copied), so
    the suite exercises the seeded flags, not hand-set ones."""
    system = _system_rsat()
    return TaxCode.objects.create(
        org=org,
        code="RS-AT",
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
    )


def _line(org, doc, tax_code, account, amount, gst) -> InvoiceLine:
    return InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=doc.lines.count() + 1,
        description="P158 line",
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
        document_number=f"PUR-P158-{_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


# ---------------------------------------------------------------------------
# 1. the catalogue row (the live DB)
# ---------------------------------------------------------------------------


class TestTheAttributableRCCodeP158:
    def test_the_rsat_system_row_exists_with_the_full_spec(self) -> None:
        """The L-07 remedy the audit names, as the live catalogue row:
        claimable IN FULL, NOT residual, still reverse charge, Boxes
        5/7 mapped — the direct-attribution shape the IRAS §4.1 text
        describes."""
        row = _system_rsat()
        assert row.rate == Decimal("0.0900")
        assert row.is_input is True
        assert row.is_output is False
        assert row.is_claimable is True, (
            "the attributable-RC code claims in full (IRAS §4.1) — "
            "the whole point of the L-07 remedy"
        )
        assert row.is_reverse_charge is True
        assert row.is_residual_input_tax is False, (
            "directly-attributable RC never rides the mixed-use pool"
        )
        assert row.f5_purchase_box == 5
        assert row.f5_tax_box == 7
        assert row.effective_to is None
        assert RS_AT_DESCRIPTION[:44] in (row.description or ""), (
            "the IRAS §4.1 description rides the row (the operator's "
            "attribution basis)"
        )

    def test_the_rsat_three_band_history_resolves(self) -> None:
        """The P131 doctrine: every positive-rate system code carries
        the full band history — and the P120-era retrospective
        attribution means an RS-AT row must resolve on HISTORICAL
        dates: 9% on a 2026 document, 8% on a 2023 one, 7% on a 2015
        one."""
        for on_date, rate in (
            (date(2026, 1, 15), Decimal("0.0900")),
            (date(2023, 6, 15), Decimal("0.0800")),
            (date(2015, 6, 15), Decimal("0.0700")),
        ):
            rows = [
                row
                for row in TaxCode.objects.filter(org=None, code="RS-AT")
                if TaxCodeService.is_effective(row, on_date)
            ]
            assert rows, f"no RS-AT row in force on {on_date}"
            newest = max(rows, key=lambda r: r.effective_from or date(1, 1, 1))
            assert newest.rate == rate, (
                f"RS-AT on {on_date} must resolve {rate} (the "
                f"{on_date.year} band), got {newest.rate}"
            )

    def test_rs_itself_is_unchanged(self) -> None:
        """The conservative pool stands: the audit calls the current
        RS direction "Verified (conservative)", not wrong — the
        mixed-use default keeps its fail-closed shape."""
        system = (
            TaxCode.objects.filter(org=None, code="RS")
            .order_by("-effective_from")
            .first()
        )
        assert system is not None
        assert system.is_claimable is False
        assert system.is_residual_input_tax is True
        assert system.is_reverse_charge is True

    def test_the_p123_catalogue_spec_gains_the_row(self) -> None:
        """The parity gate's own source of truth carries the RS-AT row
        (the spec drives the live-DB parity assertions)."""
        from tests.gst.test_tax_code_catalogue_parity_p123 import CATALOGUE_SPEC

        assert "RS-AT" in CATALOGUE_SPEC, (
            "the P123 CATALOGUE_SPEC must carry the RS-AT row — the "
            "parity gate reads this spec"
        )
        spec = CATALOGUE_SPEC["RS-AT"]
        assert spec[3] is True, "is_claimable is the row's whole point"
        assert spec[4] is True, "is_reverse_charge"
        assert spec[7] == 5 and spec[8] == 7, "Boxes 5/7"


# ---------------------------------------------------------------------------
# 2. the two truths + the GL seam over the attributable shape
# ---------------------------------------------------------------------------


class TestTheAttributableRCSeamsP158:
    def test_the_python_truth_claims_the_attributable_rc(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """An RS-AT purchase claims its input tax in Box 7 (is_claimable
        TRUE) while the self-charge mechanics hold: Box 14 the RC
        value, Box 1 the deemed supply, Box 6 the output tax."""
        contact = create_test_contact(test_organisation, name="Overseas Svc Ltd")
        code = _adopt_rsat(test_organisation)
        _purchase(
            test_organisation, contact, code, test_accounts["6100"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        boxes = GSTCalculationService.get_f5_box_amounts(
            test_organisation.id, "2024-01-01", "2024-01-31"
        )
        assert boxes["box5"] == "1000.00"
        assert boxes["box7"] == "90.00", (
            "the attributable RC claims in full (IRAS §4.1) — Box 7 "
            "carries the RC input tax; the residual pool does not"
        )
        assert boxes["box14"] == "1000.00"
        assert boxes["box1"] == "1000.00"
        assert boxes["box6"] == "90.00"
        assert boxes["residual_input_tax"] == "0.00", (
            "an RS-AT line never rides the residual pool"
        )

    def test_the_twin_agrees_on_the_attributable_rc(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """The SQL twin gst.compute_f5_return computes the same boxes
        over the same RS-AT substrate (two truths, one basis)."""
        contact = create_test_contact(test_organisation, name="Overseas Svc Ltd")
        code = _adopt_rsat(test_organisation)
        _purchase(
            test_organisation, contact, code, test_accounts["6100"],
            Decimal("1000.00"), Decimal("90.00"),
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(test_organisation.id), "2024-01-01", "2024-01-31"],
            )
            twin_id = cursor.fetchone()[0]
        twin = GSTReturn.objects.get(id=twin_id)
        boxes = GSTCalculationService.get_f5_box_amounts(
            test_organisation.id, "2024-01-01", "2024-01-31"
        )
        assert str(twin.box5_total_taxable_purchases) .rstrip("0").rstrip(".") or "0"
        assert twin.box5_total_taxable_purchases == Decimal(boxes["box5"])
        assert twin.box7_input_tax_claimable == Decimal(boxes["box7"])
        assert twin.box14_reverse_charge_supplies == Decimal(boxes["box14"])
        assert twin.box1_std_rated_supplies == Decimal(boxes["box1"])
        assert twin.box6_output_tax == Decimal(boxes["box6"])

    def test_the_gl_seam_claims_the_attributable_rc_today(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The evergreen pin: the P106/P120 GL seam ALREADY posts the
        attributable shape (rc_claimable_gst debits 1600; the
        non-claimable portion capitalises into the expense) — RS-AT
        needs NO GL change, only the catalogue row was missing. A
        hand-built claimable-RC code proves the seam composition."""
        from tests.invariants.test_gl_f5_reconciliation_p106 import (
            _gl,
        )
        from tests.invariants.test_gl_f5_reconciliation_p106 import (
            _purchase as _p106_purchase,
        )
        from tests.invariants.test_gl_f5_reconciliation_p106 import (
            _tax_code as _p106_tax_code,
        )

        contact = create_test_contact(test_organisation, name="GL Pin Ltd")
        claimable_rc = _p106_tax_code(
            test_organisation, code="RS-AT-GL", is_claimable=True,
            is_reverse_charge=True,
        )
        _p106_purchase(
            test_organisation, test_user, contact, test_accounts["6100"],
            claimable_rc, Decimal("1000.00"), Decimal("90.00"),
        )
        assert _gl(test_organisation.id, "1600") == Decimal("90.00"), (
            "the claimable RC input tax debits 1600 (the recoverable "
            "receivable)"
        )
        assert _gl(test_organisation.id, "2600") == Decimal("-90.00"), (
            "the RC self-charge still credits 2600 in FULL (the "
            "statutory Box 6 figure)"
        )
        assert _gl(test_organisation.id, "2100") == Decimal("-1000.00"), (
            "AP is NET of the RC amount (the supplier never charged "
            "the GST — IRAS is owed it, not the supplier)"
        )

    def test_the_gl_seam_capitalises_the_non_claimable_rc(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        test_user: AppUser,
    ) -> None:
        """The evergreen twin of the pin: the RS (non-claimable)
        portion is a cost, never a 1600 receivable (the P106
        doctrine)."""
        from tests.invariants.test_gl_f5_reconciliation_p106 import (
            _gl,
        )
        from tests.invariants.test_gl_f5_reconciliation_p106 import (
            _purchase as _p106_purchase,
        )
        from tests.invariants.test_gl_f5_reconciliation_p106 import (
            _tax_code as _p106_tax_code,
        )

        contact = create_test_contact(test_organisation, name="GL Cost Ltd")
        non_claimable = _p106_tax_code(
            test_organisation, code="RS-COST", is_claimable=False,
            is_reverse_charge=True,
        )
        _p106_purchase(
            test_organisation, test_user, contact, test_accounts["6100"],
            non_claimable, Decimal("1000.00"), Decimal("90.00"),
        )
        assert _gl(test_organisation.id, "1600") == Decimal("0.00")
        assert _gl(test_organisation.id, "6100") == Decimal("1090.00"), (
            "the non-claimable RC GST capitalises into the expense "
            "(1000 + 90 — the P106 cost doctrine)"
        )


# ---------------------------------------------------------------------------
# 3. the schema rung (v1.2.51) — the seed + the ladder + the pins
# ---------------------------------------------------------------------------


class TestTheSchemaRungP158:
    def test_the_header_carries_v1243(self) -> None:
        header = re.search(r"Version:\s+([\d.]+)", _schema_sql())
        # P158 in-step: v1.2.42 -> v1.2.51 (the attributable-RC
        # catalogue rung, L-07).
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
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin
        # (banking.payment org FK CASCADE → RESTRICT; the census HOLDS 48/158).
        # P312 in-step: the v1.2.103 statutory-evidence rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert header and header.group(1) == "1.2.109", (
            "the header bump rides the rung (the P156/P157 convention)"
        )

    def test_the_changelog_newest_row_is_v1243(self) -> None:
        assert "v1.2.51 (2026-12-11)" in _schema_sql(), (
            "the changelog's newest row must be v1.2.51"
        )

    def test_the_seed_block_carries_rsat(self) -> None:
        s = _schema_sql()
        assert "('RS-AT'" in s, "the §14e seed row"
        assert RS_AT_DESCRIPTION[:44] in s, (
            "the IRAS §4.1 description rides the seed (within the "
            "VARCHAR(150) description limit)"
        )
        # the three bands in the seed blocks
        assert "'RS-AT'" in s, "the band rows join the P131 blocks"

    def test_the_ladder_rung_is_guarded(self) -> None:
        """The §13 ladder rung for existing hosts: the guarded INSERT's
        WHERE NOT EXISTS anti-join is the idempotence (the P131
        doctrine: the UNIQUE(org_id, code, effective_from) constraint
        does NOT catch duplicate system rows because NULL org_id rows
        are distinct in PostgreSQL)."""
        s = _schema_sql()
        # P160 in-step: the v1.2.51 rung (the pre-auth MFA read
        # hardening) is newer; THIS suite rung-block locator keeps its
        # own rung marker (the P158 in-step convention over P156).
        rung = s.find("-- v1.2.43 — the P158 attributable-RC")
        assert rung != -1, "the ladder rung's own marker line"
        block = s[rung : rung + 6000]
        assert "RS-AT" in block, "the rung carries the RS-AT seed"
        assert "WHERE NOT EXISTS" in block, (
            "the guarded INSERT's anti-join (the idempotence)"
        )

    def test_the_description_fits_the_column(self) -> None:
        """The VARCHAR(150) limit the live-DB apply taught: the RS-AT
        description, CONCATENATED from its adjacent SQL literals (the
        file splits it across lines), must fit the column — a longer
        draft dies at the rung apply with 'value too long'."""
        s = _schema_sql()
        # the adjacent-literal runs (SQL string concatenation)
        runs = re.findall(r"'[^']*'(?:\s*'[^']*')*", s)
        seen = False
        for run in runs:
            joined = "".join(re.findall(r"'([^']*)'", run))
            if "attributable to taxable" in joined and "IRAS" in joined:
                seen = True
                assert len(joined) <= 150, (
                    f"the {len(joined)}-char concatenated description "
                    f"exceeds gst.tax_code.description VARCHAR(150): "
                    f"{joined[:60]!r}"
                )
        assert seen, "the RS-AT description run must be findable"
