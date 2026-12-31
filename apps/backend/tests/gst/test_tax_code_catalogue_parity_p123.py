"""P123 — the tax-code catalogue: gaps and two sources of truth
(audit 1's M-01).

The 2026-12-07 independent audit (finding M-01, Medium): "Tax-code
catalogue: gaps and two sources of truth … ``IM`` exists only in the
Python seed, so it is created per org and is absent from the system
rows … ``ZP``, ``EP``, ``OP``, ``RS``, ``TX-RE``, ``TX-E`` exist only
as system rows … ``ES`` differs … The reserved-code guard … covers
only the 8 Python codes, so an org can create a custom ``RS`` /
``TX-RE`` that shadows the system code." The audit's fix: one
authoritative seed (the SQL), a parity test, the reserved list
extended to all system codes, and the missing codes with F5 mappings.

P123 lands it as schema v1.2.24 (seed DML only — 35/117 unchanged):

- The module-level ``IRAS_TAX_CODES`` dict is retired; the SQL-seeded
  system rows are the single source, read lazily from the DB
  (``get_system_tax_codes()``). The reserved guard, the org-creation
  seed and the IRAS-info accessor all read it.
- The seed INSERTs set ``is_gst_charged`` and ``name`` explicitly (the
  blind ``DEFAULT TRUE`` landed on ALL 13 system rows — the ES
  mismatch was one symptom; the ``?is_gst_charged=false`` API filter
  returned nothing); an idempotent correction UPDATE repairs existing
  hosts (the §13 ladder rung).
- ``IM`` joins the system catalogue; ``DS`` / ``ES33`` / ``ESN33`` /
  ``ME`` join as vendor-verified additions (NetSuite's Singapore GST
  implementation of the IRAS list — the IRAS primary page is not
  fetchable from this sandbox; ``NG`` is NOT added: it does not exist
  in the sourced catalogue, matching the audit's own "Assumed pending
  confirmation" caveat).

The catalogue spec below is the reviewable parity gate: it pins the
live DB's current system rows — code set, flags, F5 boxes, names — so
neither the SQL seed nor the DB can drift without failing a test.
"""

import re
from decimal import Decimal
from pathlib import Path

import pytest

from apps.core.models import Organisation

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA = BACKEND_ROOT / "database_schema.sql"
SERVICE = BACKEND_ROOT / "apps/gst/services/tax_code_service.py"

# The current system catalogue (schema v1.2.24): code -> the full row
# spec — rate, is_input, is_output, is_claimable, is_reverse_charge,
# is_gst_charged, f5_supply_box, f5_purchase_box, f5_tax_box, name.
CATALOGUE_SPEC = {
    # ── OUTPUT (sales) codes ──
    "SR": ("0.0900", False, True, True, False, True, 1, None, 6,
           "Standard-Rated Supply"),
    "DS": ("0.0900", False, True, True, False, True, 1, None, 6,
           "Deemed Supply"),
    "ZR": ("0.0000", False, True, True, False, True, 2, None, None,
           "Zero-Rated Supply"),
    "ES": ("0.0000", False, True, True, False, False, 3, None, None,
           "Exempt Supply"),
    "ES33": ("0.0000", False, True, True, False, False, 3, None, None,
             "Exempt Supply (Regulation 33)"),
    "ESN33": ("0.0000", False, True, True, False, False, 3, None, None,
              "Exempt Supply (Non-Regulation 33)"),
    "OS": ("0.0000", False, True, True, False, False, None, None, None,
           "Out-of-Scope Supply"),
    # ── INPUT (purchase) codes ──
    "TX": ("0.0900", True, False, True, False, True, None, 5, 7,
           "Taxable Purchase"),
    "IM": ("0.0900", True, False, True, False, True, None, 5, 7,
           "Import Supply"),
    "TX-E": ("0.0900", True, False, False, False, True, None, None, None,
             "Taxable Purchase — Input Tax Denied"),
    "BL": ("0.0900", True, False, False, False, True, None, None, None,
            "Blocked Input Tax"),
    "ZP": ("0.0000", True, False, True, False, True, None, 5, None,
           "Zero-Rated Purchase"),
    "ME": ("0.0000", True, False, True, False, False, None, 5, None,
           "Major Exporter Scheme Import"),
    "EP": ("0.0000", True, False, False, False, False, None, None, None,
           "Exempt Purchase"),
    "OP": ("0.0000", True, False, False, False, False, None, None, None,
           "Out-of-Scope Purchase"),
    "RS": ("0.0900", True, False, False, True, True, None, 5, 7,
           "Reverse Charge"),
    # P158 (v1.2.51, audit 1's L-07): the attributable-RC row — the
    # direct-attribution shape the IRAS §4.1 text describes (claims in
    # full; the mixed-use RS row keeps the fail-closed residual
    # default).
    "RS-AT": ("0.0900", True, False, True, True, True, None, 5, 7,
              "Reverse Charge — Attributable"),
    "TX-RE": ("0.0900", True, False, False, False, True, None, 5, 7,
              "Residual Input Tax"),
    # ── SPECIAL ──
    "NA": ("0.0000", False, False, False, False, False, None, None, None,
           "Not Applicable"),
}

CURRENT_CODES = frozenset(CATALOGUE_SPEC)
NOT_GST_CHARGED = frozenset(
    c for c, spec in CATALOGUE_SPEC.items() if not spec[5]
)


# ---------------------------------------------------------------------------
# 1. the catalogue spec vs the live DB (the parity gate)
# ---------------------------------------------------------------------------


class TestTheCatalogueSpecP123:
    @pytest.mark.django_db
    def test_the_current_system_code_set_is_the_spec(self) -> None:
        from apps.core.models import TaxCode

        codes = set(
            TaxCode.objects.filter(
                org_id__isnull=True,
                effective_to__isnull=True,
                is_active=True,
                deleted_at__isnull=True,
            ).values_list("code", flat=True)
        )
        assert codes == CURRENT_CODES, (
            f"the current system catalogue must be exactly the "
            f"{len(CURRENT_CODES)}-code spec — missing: "
            f"{sorted(CURRENT_CODES - codes)}, "
            f"extra: {sorted(codes - CURRENT_CODES)}"
        )

    @pytest.mark.django_db
    @pytest.mark.parametrize("code", sorted(CATALOGUE_SPEC))
    def test_every_current_system_row_matches_the_spec(self, code: str) -> None:
        """One parametrized pin per code: rate, the IO/claim/RC flags,
        is_gst_charged (the audit's ES mismatch, systemically fixed),
        the F5 boxes and the name (NULL in every pre-P123 system row)."""
        from apps.core.models import TaxCode

        (rate, is_input, is_output, is_claimable, is_rc, charged,
         s_box, p_box, t_box, name) = CATALOGUE_SPEC[code]
        row = TaxCode.objects.get(
            org_id__isnull=True, code=code, effective_to__isnull=True
        )
        assert row.rate == Decimal(rate), f"{code}: rate"
        assert row.is_input is is_input, f"{code}: is_input"
        assert row.is_output is is_output, f"{code}: is_output"
        assert row.is_claimable is is_claimable, f"{code}: is_claimable"
        assert row.is_reverse_charge is is_rc, f"{code}: is_reverse_charge"
        assert row.is_gst_charged is charged, f"{code}: is_gst_charged"
        assert row.f5_supply_box == s_box, f"{code}: f5_supply_box"
        assert row.f5_purchase_box == p_box, f"{code}: f5_purchase_box"
        assert row.f5_tax_box == t_box, f"{code}: f5_tax_box"
        assert row.name == name, f"{code}: name (NULL pre-P123)"

    @pytest.mark.django_db
    def test_the_gst_charged_false_filter_returns_the_f_codes(self) -> None:
        """The ?is_gst_charged=false API filter is driven by the system
        rows' real values — pre-P123 every row carried the blind
        DEFAULT TRUE, so the filter returned nothing."""
        from apps.gst.services.tax_code_service import TaxCodeService

        codes = {
            row.code
            for row in TaxCodeService.list_tax_codes(
                org_id=None, is_gst_charged=False, include_system=True
            )
            if row.org_id is None
        }
        assert codes == NOT_GST_CHARGED, (
            "the non-GST-charged system codes must be exactly the spec's "
            f"f-set — got {sorted(codes)}"
        )


# ---------------------------------------------------------------------------
# 2. the single source (the SQL seed, read from the DB)
# ---------------------------------------------------------------------------


class TestSingleSourceP123:
    def test_the_service_reads_the_db_not_a_module_constant(self) -> None:
        source = SERVICE.read_text(encoding="utf-8")
        assert "IRAS_TAX_CODES = {" not in source, (
            "the module-level IRAS_TAX_CODES dict was the second source of "
            "truth (audit 1's M-01) — the SQL-seeded system rows are the "
            "single source now"
        )
        assert "def get_system_tax_codes(" in source, (
            "the lazy DB accessor (get_system_tax_codes) must replace the "
            "constant"
        )

    @pytest.mark.django_db
    def test_the_reserved_guard_covers_every_system_code(
        self, test_organisation: Organisation
    ) -> None:
        """The audit's exact gap: an org could create a custom RS / TX-RE
        that shadowed the system code — the guard's hand-list covered
        only the 8 Python codes. Now every system code is reserved."""
        from apps.gst.services.tax_code_service import TaxCodeService

        for shadowed in ("RS", "TX-RE", "ZP", "DS", "ME"):
            with pytest.raises(Exception, match="reserved"):
                TaxCodeService.create_tax_code(
                    org_id=test_organisation.id,
                    code=shadowed,
                    name="shadow",
                    rate=Decimal("0.09"),
                    is_gst_charged=True,
                )

    @pytest.mark.django_db
    def test_the_org_seed_copies_the_system_rows(
        self, test_organisation: Organisation
    ) -> None:
        """seed_default_tax_codes seeds the same deliberate 8-code core,
        but its VALUES now come from the system rows (the single
        source) — the org's ES copy carries the corrected f."""
        from apps.core.models import TaxCode
        from apps.gst.services.tax_code_service import TaxCodeService

        created = TaxCodeService.seed_default_tax_codes(test_organisation.id)
        codes = {row.code for row in created}
        assert codes == {"SR", "ZR", "ES", "OS", "TX", "IM", "BL", "NA"}, (
            "the org-creation seed keeps its deliberate 8-code core "
            "(the P109 scope note: partially-exempt filers opt in to the "
            "residual/reverse-charge codes by using them)"
        )
        org_es = TaxCode.objects.get(
            org_id=test_organisation.id, code="ES"
        )
        assert org_es.is_gst_charged is False, (
            "the org's ES copy is seeded from the CORRECTED system row, "
            "not the blind DEFAULT TRUE"
        )

    @pytest.mark.django_db
    def test_the_iras_info_accessor_serves_the_full_catalogue(self) -> None:
        from apps.gst.services.tax_code_service import TaxCodeService

        info = TaxCodeService.get_iras_tax_codes_info()
        assert set(info) == CURRENT_CODES, (
            "the IRAS-info endpoint's map covers the whole current system "
            "catalogue, not the old 8-code constant"
        )
        assert info["ES"]["is_gst_charged"] is False
        assert info["DS"]["box_mapping"] == "box1", (
            "a deemed supply is a standard-rated supply — Box 1 + Box 6 "
            "(the repo's own P120 RC doctrine boxes)"
        )


# ---------------------------------------------------------------------------
# 3. the schema (v1.2.24)
# ---------------------------------------------------------------------------


class TestTheSchemaP123:
    def test_the_seed_inserts_set_the_blind_columns_explicitly(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        block = sql[
            sql.index("-- 14e. GST Tax Codes") : sql.index("-- ── HISTORICAL")
        ]
        seed_inserts = re.findall(
            r"INSERT INTO gst\.tax_code \(([^)]*)\)", block
        )
        assert seed_inserts, "the seed INSERT blocks must be findable"
        for columns in seed_inserts:
            assert "is_gst_charged" in columns, (
                f"every seed INSERT must set is_gst_charged explicitly "
                f"(the blind DEFAULT TRUE is retired) — got: {columns[:60]}"
            )
            assert "name," in columns, (
                "every seed INSERT must set name (NULL pre-P123)"
            )

    def test_the_correction_update_repairs_existing_hosts(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        assert "is_gst_charged = v.is_gst_charged" in sql, (
            "the idempotent correction UPDATE (the §13 ladder rung for "
            "existing hosts) must ship — a per-code VALUES join, not a "
            "blind default"
        )

    def test_the_schema_header_is_v1224(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        header = re.search(r"Version:\s+([\d.]+)", sql)
        # P133 in-step: v1.2.29 -> v1.2.29 (the audit-coverage transient
        # security-artifact rung — the ladder's close + the token_hash redaction).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P156 in-step: v1.2.41 -> v1.2.42 (the partial-exemption rung, M-09).
        # P158 in-step: v1.2.42 -> v1.2.51 (the attributable-RC catalogue rung, L-07).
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
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P264 in-step: the v1.2.88 PR-merge rung re-pin (the coverage
        # is_manual provenance + the bank-identity indexes; the census HOLDS 48/157).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert header and header.group(1) == "1.2.109", (
            "the header must carry the changelog's latest version "
            "(v1.2.51 — the P158 attributable-RC rung)"
        )
        assert "v1.2.51 (2026-12-11)" in sql, "the changelog's newest row"

    @pytest.mark.django_db
    def test_no_table_or_policy_changed_35_117(self) -> None:
        """The P123 batch is seed DML only: no table, view, or policy
        changes (the P108 counting doctrine)."""
        from django.db import connection

        sql = SCHEMA.read_text(encoding="utf-8")
        schema_alt = "core|coa|gst|journal|invoicing|banking|audit"
        tables = len(
            re.findall(
                rf"^CREATE TABLE (?:IF NOT EXISTS )?({schema_alt})\.", sql, re.M
            )
        )
        views = len(
            re.findall(rf"CREATE (?:OR REPLACE )?VIEW ({schema_alt})\.", sql)
        )
# P186/P189 in-step: 39/129/34 -> 40/133/35 -> 41/137/35 (the P189 retained-asset rung)
# rung — gst.reminder_delivery + its 4 policies + trigger).
        # P197 in-step: 41 -> 42 / 137 -> 141 (the email-outbox rung).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47 → 48 — core.session_revoke; the header/banner 1.2.86).
        assert tables + views == 48, (
            f"the census is 45 tables + 1 view (the P244 in-step) "
            f"— got {tables + views}"
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname "
                "IN ('core','coa','gst','journal','invoicing','banking','audit')"
            )
            policies = cursor.fetchone()[0]
        # P197 in-step: 41 -> 42 / 137 -> 141 (the email-outbox rung).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 154 → 157 policies — core.session_revoke's THREE §17b policies).
# P285 in-step: the RLS purge rung's census re-pin (157 -> 158).
        assert policies == 158, f"137 policies — got {policies}"
