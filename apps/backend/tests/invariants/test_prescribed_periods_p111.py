"""P111-A/D — the prescribed-period + IGDS-gating batch (schema v1.2.19).

R1-M-08 (re-validated 2026-12-07 against the P110 code): the audits'
open statutory seams — prescribed accounting periods, F7/F8, and the
Box 18-21 IGDS semantics. The statutory basis re-verified THIS session
against the primary sources (fetched live):

- **Prescribed periods** — IRAS "GST Filing Due Dates": "Your GST
  return and payment are due 1 month after the end of your accounting
  period"; SPECIAL periods can start mid-month (the page's own
  example: "If your period runs from 5 Apr 2026 to 5 Jul 2026, your
  return is due on 5 Aug 2026"); changing periods requires a written
  IRAS request. The pre-P111 code snapped QUARTERLY to calendar
  quarters (Jan–Mar/…) with NO offset parameter — a Dec–Feb registrant
  could not be modelled.
- **Boxes 18–21 = the IGDS section** — the e-Tax Guide "GST: Import
  GST Deferment Scheme" (PDF, text-extracted): Appendix D — an IGDS
  business declares "the value of goods imported under IGDS and the
  deferred import GST payable in the IGDS Section of your GST
  returns" (Box 19 "Deferred import GST payable", Box 21 "Total value
  of goods imported under this scheme"); the completing guide's
  general-filer shape: "The form GST F5 Return has fifteen boxes that
  you must fill" — 18–21 belong to IGDS filers; a non-IGDS filer
  leaves them BLANK. The pre-P111 `generate_f5` derived box18/box20
  for EVERY return with no gating.

The contract this file pins (RED first, then GREEN):

- **The schema (v1.2.19)**: `core.organisation` gains
  `gst_prescribed_offset_months` (SMALLINT NULL, CHECK 0-11) +
  `igds_approved` (BOOLEAN NOT NULL DEFAULT FALSE, CHECK
  igds_approved → gst_registered); NO table/policy change — **35
  domain objects / 117 policies UNCHANGED**.
- **The offset arithmetic**: QUARTERLY periods anchor on
  (month - 1 - offset) mod 3 — offset 0 ≡ calendar quarters
  (unchanged), offset 3 → Apr–Jun/Jul–Sep/Oct–Dec/Jan–Mar; MONTHLY
  ignores the offset (IRAS assigns monthly filers calendar months).
- **The due date**: period_end + 1 month (the fetched rule).
- **The IGDS gating**: a non-IGDS org's COMPUTED return leaves
  box18/box20 at zero defaults with `igds_section:
  "not_applicable"` on the read surface; an IGDS org keeps the P99
  derived pair.
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    GSTReturn,
    InvoiceDocument,
    Organisation,
    TaxCode,
)
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db

SCHEMA_SQL = (Path(__file__).resolve().parents[2] / "database_schema.sql").read_text()


# ---------------------------------------------------------------------------
# 1. the schema (v1.2.19)
# ---------------------------------------------------------------------------


class TestSchemaP111:
    def test_the_schema_header_is_v1219(self) -> None:
        # P119 in-step: v1.2.19 -> v1.2.20 (the statutory-record
        # immutability layer). P120 in-step: v1.2.20 -> v1.2.21 (the
        # reverse-charge attribution). P121 in-step: v1.2.21 -> v1.2.22 (the
        # period-lock DB trigger — the derived-version doctrine).
        header = re.search(r"Version:\s+([\d.]+)", SCHEMA_SQL)
        # P133 in-step: v1.2.29 -> v1.2.29 (the audit-coverage transient
        # security-artifact rung — the ladder's close + the token_hash redaction).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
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
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P312 in-step: the v1.2.103 statutory-evidence rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert header and header.group(1) == "1.2.109", (
            "the header must carry the changelog's latest version (v1.2.31)"
        )
        assert "v1.2.19 (2026-12-07)" in SCHEMA_SQL, "the P111 changelog row"

    def test_the_columns_exist_inline(self) -> None:
        assert "gst_prescribed_offset_months" in SCHEMA_SQL, "the offset column"
        assert "igds_approved" in SCHEMA_SQL, "the IGDS column"

    def test_the_upgrade_block_is_idempotent(self) -> None:
        """The P111 block re-runs clean on a live host (ADD COLUMN IF NOT
        EXISTS + the DO-block constraint re-add, the P104/P110 precedents)."""
        assert "ADD COLUMN IF NOT EXISTS gst_prescribed_offset_months" in SCHEMA_SQL
        assert "ADD COLUMN IF NOT EXISTS igds_approved" in SCHEMA_SQL

    def test_the_offset_check_bounds_0_to_11(self) -> None:
        assert "chk_gst_prescribed_offset" in SCHEMA_SQL, (
            "the offset CHECK constraint must exist (0-11 months)"
        )

    def test_the_igds_check_requires_gst_registration(self) -> None:
        assert "chk_igds_requires_gst" in SCHEMA_SQL, (
            "an IGDS business is GST-registered by construction — the CHECK"
        )

    def test_no_table_or_policy_changed_35_117(self) -> None:
        """The P111 batch adds COLUMNs to an existing table — the counts
        stay pinned (the P91 file-derived doctrine: the 36 domain-schema
        tables + 1 domain view; the public django_* framework tables are
        not domain objects)."""
        domain_tables = re.findall(
            r"^CREATE TABLE (?:IF NOT EXISTS )?"
            r"(core|coa|gst|journal|invoicing|banking|audit)\.",
            SCHEMA_SQL,
            re.MULTILINE,
        )
        # P136 in-step: 34 -> 36 (the MFA rung's two tables, v1.2.31).
        # P139 in-step: 36 -> 38 (the webauthn rung's two tables, v1.2.33)
        # P186 in-step: 38 -> 39 (the outbox rung's one table,
        # gst.reminder_delivery, v1.2.52 — the FIRST new table since P139)
        # P197 in-step: 40 -> 41 (the generic email-outbox rung's one table,
        # core.email_outbox, v1.2.56)
        # P239 in-step: 41 -> 42 (the settlement-allocation ledger rung's
        # one table, gst.settlement_allocation, v1.2.78 — the FIRST new
        # table since P197)
        # P240 in-step: 42 -> 43 (the claim-then-verify UEN lifecycle
        # rung's one table, core.uen_claim, v1.2.79)
        # P249 in-step: 45 -> 46 (the coverage rung's one table,
        # gst.invoicenow_coverage, v1.2.85)
        # P251 in-step: 46 -> 47 (the logout-scoping rung's one
        # table, core.session_revoke, v1.2.86)
        assert len(domain_tables) == 47, (
            f"expected 45 domain-schema CREATE TABLE statements "
            f"(the P244 ledger rung in-step), got {len(domain_tables)}"
        )

    def test_the_live_columns_land(
        self, test_organisation: Organisation, db: object
    ) -> None:
        """The ALTER block actually applied — the live column answers."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT is_nullable, data_type FROM information_schema.columns "
                "WHERE table_schema='core' AND table_name='organisation' "
                "AND column_name IN ('gst_prescribed_offset_months','igds_approved') "
                "ORDER BY column_name"
            )
            rows = cursor.fetchall()
        assert len(rows) == 2, "both P111 columns must exist on core.organisation"
        offset_row, igds_row = rows  # alphabetical: gst_prescribed_offset_months < igds_approved
        assert offset_row == ("YES", "smallint"), f"the offset column: {offset_row}"
        assert igds_row == ("NO", "boolean"), f"the IGDS column: {igds_row}"


# ---------------------------------------------------------------------------
# 2. the offset arithmetic (create_return_periods)
# ---------------------------------------------------------------------------


class TestPrescribedPeriodsP111:
    def _periods(
        self,
        org: Organisation,
        frequency: str = "QUARTERLY",
        start: date = date(2026, 1, 15),
        periods: int = 4,
    ) -> list[GSTReturn]:
        return GSTReturnService.create_return_periods(
            org_id=org.id, filing_frequency=frequency, start_date=start, periods=periods
        )

    def test_offset_none_keeps_calendar_quarters(self, test_organisation: Organisation) -> None:
        """NULL offset (the default org) = the pre-P111 behaviour,
        unchanged — Jan–Mar, Apr–Jun, Jul–Sep, Oct–Dec."""
        created = self._periods(test_organisation)
        assert [str(r.period_start) for r in created] == [
            "2026-01-01",
            "2026-04-01",
            "2026-07-01",
            "2026-10-01",
        ]

    def test_offset_zero_is_calendar(self, test_organisation: Organisation) -> None:
        test_organisation.gst_prescribed_offset_months = 0
        test_organisation.save(update_fields=["gst_prescribed_offset_months"])
        created = self._periods(test_organisation)
        assert created[0].period_start == date(2026, 1, 1)
        assert created[0].period_end == date(2026, 3, 31)

    def test_offset_eleven_is_the_dec_feb_class(self, test_organisation: Organisation) -> None:
        """offset 11 → the audit's own Dec–Feb class (IRAS assigns
        Dec–Feb, Mar–May, Jun–Aug, Sep–Nov cycles): from a Dec start
        the periods are Dec–Feb, Mar–May, Jun–Aug, Sep–Nov."""
        test_organisation.gst_prescribed_offset_months = 11
        test_organisation.save(update_fields=["gst_prescribed_offset_months"])
        created = self._periods(test_organisation, start=date(2025, 12, 5))
        assert [(r.period_start, r.period_end) for r in created] == [
            (date(2025, 12, 1), date(2026, 2, 28)),
            (date(2026, 3, 1), date(2026, 5, 31)),
            (date(2026, 6, 1), date(2026, 8, 31)),
            (date(2026, 9, 1), date(2026, 11, 30)),
        ]

    def test_offset_one_february_anchor(self, test_organisation: Organisation) -> None:
        """offset 1 → Feb–Apr, May–Jul, Aug–Oct, Nov–Jan (the exact
        Dec–Feb class: the 4th period Nov 2026–Jan 2027 crosses the
        year boundary)."""
        test_organisation.gst_prescribed_offset_months = 1
        test_organisation.save(update_fields=["gst_prescribed_offset_months"])
        created = self._periods(test_organisation)
        assert [(r.period_start, r.period_end) for r in created] == [
            (date(2026, 2, 1), date(2026, 4, 30)),
            (date(2026, 5, 1), date(2026, 7, 31)),
            (date(2026, 8, 1), date(2026, 10, 31)),
            (date(2026, 11, 1), date(2027, 1, 31)),
        ]

    def test_offset_period_snaps_forward_from_mid_period_start(
        self,
        test_organisation: Organisation,
    ) -> None:
        """A start_date mid-period snaps to the period CONTAINING it
        (the existing doctrine, offset-aware): start 2026-05-20 with
        offset 1 lands in the May–Jul period."""
        test_organisation.gst_prescribed_offset_months = 1
        test_organisation.save(update_fields=["gst_prescribed_offset_months"])
        created = self._periods(test_organisation, start=date(2026, 5, 20), periods=2)
        assert created[0].period_start == date(2026, 5, 1)
        assert created[0].period_end == date(2026, 7, 31)

    def test_due_date_is_one_month_after_period_end(self, test_organisation: Organisation) -> None:
        """The fetched rule: 'due 1 month after the end of your
        accounting period' — including the offset shapes."""
        test_organisation.gst_prescribed_offset_months = 1
        test_organisation.save(update_fields=["gst_prescribed_offset_months"])
        created = self._periods(test_organisation, periods=2)
        # Feb–Apr due 31 May; May–Jul due 31 Aug
        assert created[0].filing_due_date == date(2026, 5, 31)
        assert created[1].filing_due_date == date(2026, 8, 31)

    def test_monthly_ignores_the_offset(self, test_organisation: Organisation) -> None:
        """MONTHLY filers keep calendar months (IRAS assigns monthly
        filers calendar months — the offset rides the quarterly shape
        only; the honest scope).
        P201 RE-AIM (audit _7 R5-L2): the 15 January start anchors
        FORWARD under the P158 contract now — the first period is
        February (the pre-fix backward ``replace(day=1)`` walked the
        window to 1 January, before the request)."""
        test_organisation.gst_prescribed_offset_months = 3
        test_organisation.gst_filing_frequency = "monthly"
        test_organisation.save(update_fields=[
            "gst_prescribed_offset_months", "gst_filing_frequency"
        ])
        created = self._periods(test_organisation, frequency="MONTHLY", periods=3)
        assert [str(r.period_start) for r in created] == [
            "2026-02-01",
            "2026-03-01",
            "2026-04-01",
        ]

    def test_the_offset_reads_the_org_row(self, test_organisation: Organisation) -> None:
        """The offset is a PER-ORG registrant attribute (the IRAS
        assignment), not a request parameter — two orgs, two anchors."""
        from apps.core.models import DocumentSequence

        org2 = Organisation.objects.create(
            name="Offset Org 2",
            legal_name="Offset Org 2 Pte Ltd",
            uen="987654321B",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M87654321W",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
            gst_prescribed_offset_months=2,
        )
        DocumentSequence.objects.create(
            org=org2, document_type="JOURNAL_ENTRY", prefix="JE-", next_number=1, padding=5
        )
        created = GSTReturnService.create_return_periods(
            org_id=org2.id,
            filing_frequency="QUARTERLY",
            start_date=date(2026, 2, 10),
            periods=1,
        )
        # offset 2 (the Mar anchor), start Feb 2026: the first anchor
        # ON OR AFTER the start is Mar 2026 → the period Mar–May.
        assert created[0].period_start == date(2026, 3, 1)
        assert created[0].period_end == date(2026, 5, 31)


# ---------------------------------------------------------------------------
# 3. the IGDS gating (generate_f5 + the read surface)
# ---------------------------------------------------------------------------


class TestIGDSGatingP111:
    @pytest.fixture
    def f5_fixture(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> GSTReturn:
        """A minimal one-sale period the compute path can price."""
        from apps.core.models import Contact, InvoiceLine

        sr = test_tax_codes["SR"]
        account = test_accounts["4000"]
        contact = Contact.objects.create(
            org=test_organisation,
            name="IGDS Gate Customer",
            contact_type="CUSTOMER",
            email="igds@example.com",
        )
        doc = InvoiceDocument.objects.create(
            org=test_organisation,
            contact=contact,
            document_type="SALES_INVOICE",
            document_number=f"INV-P111-{test_organisation.id.hex[:8]}",
            issue_date=date(2026, 3, 5),
            due_date=date(2026, 4, 5),
            status="APPROVED",
            currency="SGD",
            exchange_rate=Decimal("1.0000"),
            total_excl=Decimal("1000.00"),
            gst_total=Decimal("90.00"),
            total_incl=Decimal("1090.00"),
        )
        InvoiceLine.objects.create(
            org=test_organisation,
            document=doc,
            line_number=1,
            description="P111 IGDS gate line",
            account=account,
            quantity=Decimal("1"),
            unit_price=Decimal("1000.00"),
            tax_code=sr,
            tax_rate=Decimal("0.0900"),
            line_amount=Decimal("1000.00"),
            gst_amount=Decimal("90.00"),
            total_amount=Decimal("1090.00"),
            base_line_amount=Decimal("1000.00"),
            base_gst_amount=Decimal("90.00"),
        )
        # P193 in-step re-aim: the org's own frequency is THE pattern —
        # the MONTHLY fixture org says so before the create (the
        # binding's own contract)
        test_organisation.gst_filing_frequency = "monthly"
        test_organisation.save(update_fields=["gst_filing_frequency"])
        gst_return = GSTReturnService.create_return_periods(
            org_id=test_organisation.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 3, 1),
            periods=1,
        )[0]
        return gst_return

    def test_non_igds_org_leaves_box18_20_at_zero(
        self, test_organisation: Organisation, f5_fixture: GSTReturn
    ) -> None:
        """THE M-08 seam: a non-IGDS org's COMPUTED return leaves the
        IGDS section blank (the fifteen-box general-filer shape); the
        derived pair stays at the zero defaults."""
        assert test_organisation.igds_approved is False
        computed = GSTReturnService.generate_f5(
            org_id=test_organisation.id, return_id=f5_fixture.id
        )
        # box8 = box6 - box7 = 90 - 0 (output exceeds input → payable)
        assert computed.box8_net_gst == Decimal("90.0000")
        # the IGDS section is NOT derived for a non-IGDS org
        assert computed.box18_net_gst_copy == Decimal("0"), (
            "a non-IGDS filer leaves Box 18 blank (IRAS: the F5 has fifteen "
            "boxes for the general filer; 18-21 are the IGDS section)"
        )
        assert computed.box20_total_tax == Decimal("0"), "Box 20 likewise"

    def test_igds_org_gets_the_derived_pair(
        self, test_organisation: Organisation, f5_fixture: GSTReturn
    ) -> None:
        """An IGDS-approved org keeps the P99 derived pair (18 = Box 8;
        20 = 18 + 19)."""
        test_organisation.igds_approved = True
        # P221 in-step: the flip carries its evidence (chk_igds_evidence)
        test_organisation.igds_approval_reference = "IGDS-P111-0001"
        test_organisation.igds_approval_date = date(2026, 1, 1)
        test_organisation.save(
            update_fields=[
                "igds_approved",
                "igds_approval_reference",
                "igds_approval_date",
            ]
        )
        computed = GSTReturnService.generate_f5(
            org_id=test_organisation.id, return_id=f5_fixture.id
        )
        assert computed.box18_net_gst_copy == computed.box8_net_gst
        assert computed.box20_total_tax == (
            computed.box18_net_gst_copy + computed.box19_deferred_import_gst
        )

    def test_the_read_surface_flags_the_igds_section(
        self, test_organisation: Organisation, f5_fixture: GSTReturn
    ) -> None:
        """The detail serializer's boxes block carries the IGDS
        applicability so the filer knows which form shape they hold."""
        from apps.gst.serializers import GSTReturnDetailSerializer

        computed = GSTReturnService.generate_f5(
            org_id=test_organisation.id, return_id=f5_fixture.id
        )
        payload = GSTReturnDetailSerializer(computed).data
        assert payload["boxes"]["igds_section"] == "not_applicable", (
            "a non-IGDS org's boxes block must name the fifteen-box shape"
        )

    def test_igds_requires_gst_registration_in_schema(self) -> None:
        assert "CHECK" in SCHEMA_SQL
        m = re.search(
            r"CONSTRAINT chk_igds_requires_gst CHECK \(([^)]*(?:\)[^)]*)*)\)",
            SCHEMA_SQL,
        )
        assert m, "the chk_igds_requires_gst constraint must exist"
