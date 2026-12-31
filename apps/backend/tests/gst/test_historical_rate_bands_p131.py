"""P131 — the historical rate bands for every positive-rate system code
(audit 1's F-06).

The 2026-12-08 independent audit (report 1, finding F-06, Low):
"Historical GST rate bands exist only for ``SR`` and ``TX`` … Only
``SR`` and ``TX`` have 8 %/7 % rows. Other positive-rate codes
(``BL``, ``IM``, ``DS``, ``RC``, ``TX-E``, ``TX-RE``, …) are seeded
at 9 % from 2024-01-01 only. ``add_line`` calls
``TaxCodeService.is_effective`` and rejects the document ('not
effective on the document date') … back-dated entry or migration of
2023-or-earlier transactions using those codes is impossible." The
audit's fix: "Seed the historical bands for every positive-rate
system code, with a parity test extending the existing 18-code
catalogue gate."

P131 lands it as schema v1.2.27 (seed DML only — 35/117 unchanged):

- The HISTORICAL section gains the six missing codes in BOTH bands —
  every row mirrors its code's current-row flag set (the IO/claim/RC
  flags, the F5 boxes, the residual flag for RS/TX-RE).
- The §13-ladder rung: one guarded ``INSERT … SELECT`` (the P109
  WHERE NOT EXISTS idempotence pattern) re-plants the same rows on a
  v1.2.26 host.

The band spec below extends the P123 catalogue gate: it pins the
live DB's historical rows — every positive-rate code carries the full
3-band history, the zero-rate codes carry none — so neither the SQL
seed nor the DB can drift without failing a test.
"""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA = BACKEND_ROOT / "database_schema.sql"

# The positive-rate system catalogue (8 codes) -> the band-row spec the
# historical rows must mirror: is_input, is_output, is_claimable,
# is_reverse_charge, f5_supply_box, f5_purchase_box, f5_tax_box,
# is_residual_input_tax (the values are the current row's — a band
# differs from its code's current row ONLY in rate + window).
POSITIVE_CODES = {
    "SR": (False, True, True, False, 1, None, 6, False),
    "DS": (False, True, True, False, 1, None, 6, False),
    "TX": (True, False, True, False, None, 5, 7, False),
    "IM": (True, False, True, False, None, 5, 7, False),
    "TX-E": (True, False, False, False, None, None, None, False),
    "BL": (True, False, False, False, None, None, None, False),
    "RS": (True, False, False, True, None, 5, 7, True),
    "TX-RE": (True, False, False, False, None, 5, 7, True),
}

# The two historical bands every positive-rate code must carry.
BANDS = {
    "8%": (Decimal("0.0800"), date(2023, 1, 1), date(2023, 12, 31)),
    "7%": (Decimal("0.0700"), date(2007, 7, 1), date(2022, 12, 31)),
}

# The zero-rate codes — a 0 % rate has no history: exactly one row each.
ZERO_RATE_CODES = (
    "ZR", "ES", "ES33", "ESN33", "OS",  # output side
    "ZP", "ME", "EP", "OP", "NA",        # input + special
)


def _system_bands(code: str):
    from apps.core.models import TaxCode

    return list(
        TaxCode.objects.filter(
            org_id__isnull=True,
            code=code,
            effective_to__isnull=False,
        ).order_by("effective_from")
    )


def _current_row(code: str):
    from apps.core.models import TaxCode

    return TaxCode.objects.get(
        org_id__isnull=True, code=code, effective_to__isnull=True
    )


# ---------------------------------------------------------------------------
# 1. the band census — every positive-rate code carries BOTH bands
# ---------------------------------------------------------------------------


class TestTheBandCensusP131:
    @pytest.mark.django_db
    @pytest.mark.parametrize("code", sorted(POSITIVE_CODES))
    def test_every_positive_code_carries_both_bands(self, code: str) -> None:
        bands = _system_bands(code)
        by_from = {b.effective_from: b for b in bands}
        for rate, start, end in BANDS.values():
            row = by_from.get(start)
            assert row is not None, (
                f"{code}: the {rate} band (from {start}) is missing — the "
                "positive-rate system codes must carry the FULL 3-band "
                "history (audit 1's F-06: back-dated entry on these codes "
                "is otherwise impossible)"
            )
            assert row.effective_to == end, f"{code}: the {start} band's end"
            assert row.rate == rate, f"{code}: the {start} band's rate"

    @pytest.mark.django_db
    def test_exactly_two_bands_per_positive_code(self) -> None:
        """The census shape: 8 positive codes × 2 historical bands = 16
        system band rows — no extras, no duplicates."""
        from apps.core.models import TaxCode

        count = TaxCode.objects.filter(
            org_id__isnull=True,
            code__in=sorted(POSITIVE_CODES),
            effective_to__isnull=False,
        ).count()
        assert count == 16, (
            f"16 band rows expected (8 codes × 2 bands) — got {count}"
        )

    @pytest.mark.django_db
    @pytest.mark.parametrize("code", ZERO_RATE_CODES)
    def test_the_zero_rate_codes_carry_no_bands(self, code: str) -> None:
        """A 0 % rate has no rate history — the zero-rate codes carry
        exactly one current row and zero band rows."""
        assert _system_bands(code) == [], (
            f"{code}: a zero-rate code must carry no historical band"
        )

    @pytest.mark.django_db
    def test_the_band_windows_abut_the_current_row(self) -> None:
        """The 3 windows are contiguous and non-overlapping: the 7 %
        band ends 2022-12-31, the 8 % band runs 2023-01-01 →
        2023-12-31, the current row starts 2024-01-01 — a document on
        any date resolves exactly one in-force row."""
        for code in sorted(POSITIVE_CODES):
            current = _current_row(code)
            assert current.effective_from == date(2024, 1, 1), (
                f"{code}: the current row starts 2024-01-01"
            )
            by_from = {b.effective_from: b for b in _system_bands(code)}
            eight = by_from[date(2023, 1, 1)]
            seven = by_from[date(2007, 7, 1)]
            assert eight.effective_to == date(2023, 12, 31)
            assert seven.effective_to == date(2022, 12, 31)
            # the abutment: no gap, no overlap
            assert (seven.effective_to, eight.effective_from) == (
                date(2022, 12, 31), date(2023, 1, 1),
            ), f"{code}: the 7%→8% abutment"
            assert (eight.effective_to, current.effective_from) == (
                date(2023, 12, 31), date(2024, 1, 1),
            ), f"{code}: the 8%→current abutment"


# ---------------------------------------------------------------------------
# 2. the band rows mirror their code's semantics
# ---------------------------------------------------------------------------


class TestTheBandSemanticsP131:
    @pytest.mark.django_db
    @pytest.mark.parametrize("code", sorted(POSITIVE_CODES))
    def test_the_band_flags_mirror_the_current_row(self, code: str) -> None:
        """A band row differs from its code's current row ONLY in the
        rate + the window — the IO/claim/RC flags, the F5 boxes and
        the residual flag carry over (a back-dated DS line still nets
        Box 1/Box 6; a back-dated TX-RE line still rides the residual
        pool)."""
        (is_input, is_output, is_claimable, is_rc,
         s_box, p_box, t_box, residual) = POSITIVE_CODES[code]
        for band in _system_bands(code):
            assert band.is_input is is_input, f"{code}@{band.effective_from}: is_input"
            assert band.is_output is is_output, f"{code}@{band.effective_from}: is_output"
            assert band.is_claimable is is_claimable, (
                f"{code}@{band.effective_from}: is_claimable"
            )
            assert band.is_reverse_charge is is_rc, (
                f"{code}@{band.effective_from}: is_reverse_charge"
            )
            assert band.f5_supply_box == s_box, (
                f"{code}@{band.effective_from}: f5_supply_box"
            )
            assert band.f5_purchase_box == p_box, (
                f"{code}@{band.effective_from}: f5_purchase_box"
            )
            assert band.f5_tax_box == t_box, (
                f"{code}@{band.effective_from}: f5_tax_box"
            )
            assert band.is_residual_input_tax is residual, (
                f"{code}@{band.effective_from}: is_residual_input_tax "
                "(the RS/TX-RE bands ride the residual pool — the P120 "
                "semantics carry into the history)"
            )
            assert band.is_active is True
            assert band.description and "(" in band.description and code == band.code


# ---------------------------------------------------------------------------
# 3. the back-dated resolution — the audit's own consequence
# ---------------------------------------------------------------------------


class TestTheBackDatedResolutionP131:
    @pytest.mark.django_db
    @pytest.mark.parametrize(
        ("code", "on_date", "expected_rate"),
        [
            ("DS", date(2023, 6, 30), Decimal("0.08")),
            ("IM", date(2023, 1, 1), Decimal("0.08")),
            ("TX-E", date(2023, 12, 31), Decimal("0.08")),
            ("BL", date(2020, 8, 15), Decimal("0.07")),
            ("RS", date(2022, 3, 1), Decimal("0.07")),
            ("TX-RE", date(2023, 4, 1), Decimal("0.08")),
            ("SR", date(2023, 7, 1), Decimal("0.08")),   # the pre-existing pair
            ("TX", date(2019, 1, 1), Decimal("0.07")),   # the pre-existing pair
        ],
    )
    def test_the_system_band_resolves_the_back_dated_date(
        self, code: str, on_date: date, expected_rate: Decimal
    ) -> None:
        """The audit's exact consequence: `get_tax_code_by_code` — the
        sibling-band resolution rule (org rows win, else system, the
        latest in-force effective_from) — now resolves a back-dated
        date on EVERY positive-rate code, at the historical rate. Pre
        -P131 the six non-SR/TX codes returned None here (the
        back-dated entry was impossible)."""
        from apps.gst.services.tax_code_service import TaxCodeService

        row = TaxCodeService.get_tax_code_by_code(None, code, as_of=on_date)
        assert row is not None, (
            f"{code}@{on_date}: no in-force row — the back-dated entry the "
            "audit named is still impossible for this code"
        )
        assert row.rate == expected_rate

    @pytest.mark.django_db
    def test_the_org_scoped_resolution_still_wins_the_current_window(
        self, test_organisation
    ) -> None:
        """The org-scoped row still wins inside its window (the
        B-3/H-04 resolution rule is unchanged — the bands only extend
        the SYSTEM history)."""
        from apps.core.models import TaxCode
        from apps.gst.services.tax_code_service import TaxCodeService

        current = _current_row("SR")
        org_row = TaxCode.objects.create(
            org_id=test_organisation.id,
            code="SR",
            description="Standard-Rated (org copy)",
            rate=Decimal("0.0900"),
            is_input=current.is_input,
            is_output=current.is_output,
            is_claimable=current.is_claimable,
            is_active=True,
            effective_from=date(2024, 1, 1),
        )
        row = TaxCodeService.get_tax_code_by_code(
            test_organisation.id, "SR", as_of=date(2026, 1, 1)
        )
        assert row is not None and row.id == org_row.id, (
            "the org-scoped row must win inside its window — the bands only "
            "extend the SYSTEM history"
        )


# ---------------------------------------------------------------------------
# 4. the schema file — the seed + the idempotent rung + the version
# ---------------------------------------------------------------------------


class TestTheSchemaShipsTheBandsP131:
    def test_the_schema_header_is_v1228(self) -> None:
        import re

        # P133 in-step: v1.2.28 -> v1.2.29 (the audit-coverage transient
        # security-artifact rung — the ladder's close + the token_hash
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # redaction).
        header = re.search(r"Version:\s+([\d.]+)", SCHEMA.read_text(encoding="utf-8"))
        # P136 in-step: v1.2.30 -> v1.2.31 (the MFA/TOTP core rung).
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
            "the header must carry the changelog's latest version (v1.2.30 — "
            "the P133 audit-coverage transient security-artifact rung)"
        )
        assert "v1.2.30 (2026-12-08)" in SCHEMA.read_text(encoding="utf-8"), (
            "the changelog's newest row"
        )

    def test_the_fresh_seed_and_the_guarded_rung_both_ship(self) -> None:
        """The §13-ladder discipline: the fresh-install seed (the two
        P131 INSERT blocks) AND the existing-host rung (the guarded
        INSERT … SELECT with WHERE NOT EXISTS — the P109 idempotence
        pattern: the UNIQUE(org_id, code, effective_from) constraint
        does NOT catch duplicate system rows, NULL org_id rows are
        distinct) must both be in the file."""
        text = SCHEMA.read_text(encoding="utf-8")
        assert text.count("Deemed Supply (8%)") >= 1, (
            "the fresh seed's 8% band rows (the DS example)"
        )
        assert text.count("Blocked Input Tax (7%)") >= 1, (
            "the fresh seed's 7% band rows (the BL example)"
        )
        # the rung: the guarded INSERT carries the same descriptions
        # through a VALUES list + the anti-join
        assert "WHERE NOT EXISTS" in text, "the guarded rung's anti-join"
        rung_present = (
            "Deemed Supply (8%)" in text
            and "WHERE NOT EXISTS" in text
            and "effective_from" in text
        )
        assert rung_present

    @pytest.mark.django_db
    def test_no_table_or_policy_changed_35_117(self) -> None:
        """The P131 batch is seed DML: no table, view, or policy changes
        (the P108 counting doctrine — the rung is DML-only; the CHECK
        re-ADD / function CREATE / whitelist additions are the M-03 leg's
        non-table objects).

        P136 in-step pin update: the domain census moved 35 -> 37
        objects / 117 -> 123 policies (core.totp_device +
        core.totp_recovery_code, the MFA rung v1.2.31) — the pin now
        asserts the CURRENT tree (the P131-era 35/117 held through
        v1.2.30; the MFA tables are the first new tables since
        v1.2.10)."""
        import re

        from django.db import connection

        sql = SCHEMA.read_text(encoding="utf-8")
        schema_alt = "core|coa|gst|journal|invoicing|banking|audit"
        tables = len(
            re.findall(rf"^CREATE TABLE (?:IF NOT EXISTS )?({schema_alt})\.", sql, re.M)
        )
        views = len(re.findall(rf"CREATE (?:OR REPLACE )?VIEW ({schema_alt})\.", sql))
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
        assert tables + views == 48, f"the census is 45 tables + 1 view — got {tables + views}"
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
