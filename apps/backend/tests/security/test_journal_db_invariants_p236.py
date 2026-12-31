"""P236 / Leg A — the journal DB-invariant backstops gate (V2/V3/V4).

The 2026-12-17 audit reports' journal trio (report 1's LSG11-M02/M03/
L01, report 4's LSG15-M02/M03 — the two DB-executed reproductions),
validated at source + live DB this session:

- b1: ``journal.validate_balance`` checks ONLY the base columns — a
  one-sided TRANSACTION-currency pair with balanced (zero) base
  columns commits. The rung widens the function with the per-line
  base-vs-transaction consistency arm (``base = round(transaction ×
  rate, 4)``) and the per-currency transaction-balance arm (every
  NON-BASE currency group must balance in its own currency — the
  base group is exempt: the P96 FX rounding line is one-sided in the
  base group BY DESIGN).
- b2: no DB constraint ties ``journal.entry.entry_date`` to its
  fiscal period's window — the rung adds the BEFORE INSERT OR UPDATE
  ``journal.enforce_period_date_window`` trigger.
- b3: ``journal.entry.posting_txid`` is client-writable at INSERT
  (the P227 trigger guards UPDATE only) — the rung adds the BEFORE
  INSERT ``journal.force_posting_txid`` trigger (the coercion: the
  DEFAULT's honest value is byte-identical; a forged lineage value
  can no longer persist as false evidence).

The b*f rows are the file-level pins (the rung section + both version
banners + the ON_ERROR_STOP header). The P226 sentinel control is
REDESIGNED (b3d): the sentinel 0 becomes a BACKFILL-ONLY artifact —
the row is forged via ``session_replication_role = replica`` (the
exact posture an upgraded legacy DB carries), and the seal still
refuses later appends.
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import pytest

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the seam family

_PG_TEST_PORT = _pg_seams.pg_test_port()

if TYPE_CHECKING:
    import psycopg

    from apps.core.models import (
        Account,
        AppUser,
        FiscalPeriod,
        Organisation,
    )

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the DSN host segment rides the TEST_PG_HOST seam (PR-4/FIX-2) —
# unset answers this file's own historical "localhost" default
# byte-identically.
_DSN = (
    "host=" + _pg_seams.pg_test_host("localhost")

    + " port=" + _PG_TEST_PORT

    + " dbname=test_ledgersg_dev "
    "user=ledgersg password=ledgersg_secret_to_change"
)


def _returning_id(
    conn: psycopg.Connection[Any], sql: str, params: list[Any]
) -> str:
    row = conn.execute(sql, params).fetchone()
    assert row is not None, f"the INSERT must RETURN a row: {sql[:60]}"
    return str(cast("Any", row[0]))


def _committed_substrate(marker: str) -> dict[str, str]:
    """A committed org + FY + period + accounts + user (the P226 shape)."""
    import psycopg

    with psycopg.connect(_DSN) as conn:
        org_id = uuid.uuid4()
        user_id = uuid.uuid4()
        conn.execute(
            """INSERT INTO core.organisation
               (id, name, legal_name, uen, entity_type, gst_registered,
                fy_start_month, base_currency, is_active)
               VALUES (%s, %s, %s, %s, 'PRIVATE_LIMITED', false,
                       1, 'SGD', true)""",
            [org_id, marker, marker + " Pte Ltd",
             "T" + uuid.uuid4().hex[:8].upper()[:8]],
        )
        conn.execute(
            "SELECT set_config('app.current_org_id', %s, false)",
            [str(org_id)],
        )
        conn.execute(
            """INSERT INTO core.app_user (id, email, password, full_name)
               VALUES (%s, %s, 'pbkdf2-placeholder', %s)""",
            [user_id, f"{marker.lower()}@ledgersg.sg", marker],
        )
        fy = _returning_id(
            conn,
            """INSERT INTO core.fiscal_year
               (org_id, label, start_date, end_date, is_closed)
               VALUES (%s, 'FY2024', '2024-01-01', '2024-12-31',
                       false) RETURNING id""",
            [str(org_id)],
        )
        period = _returning_id(
            conn,
            """INSERT INTO core.fiscal_period
               (org_id, fiscal_year_id, label, period_number,
                start_date, end_date, is_open)
               VALUES (%s, %s, 'Jan 2024', 1, '2024-01-01',
                       '2024-01-31', true) RETURNING id""",
            [str(org_id), fy],
        )
        acct_dr = _returning_id(
            conn,
            """INSERT INTO coa.account
               (org_id, code, name, account_type, is_active)
               VALUES (%s, '1410', 'AR', 'ASSET', true)
               RETURNING id""",
            [str(org_id)],
        )
        acct_cr = _returning_id(
            conn,
            """INSERT INTO coa.account
               (org_id, code, name, account_type, is_active)
               VALUES (%s, '4000', 'REV', 'REVENUE', true)
               RETURNING id""",
            [str(org_id)],
        )
    return {
        "org": str(org_id),
        "user": str(user_id),
        "fy": fy,
        "period": period,
        "acct_dr": acct_dr,
        "acct_cr": acct_cr,
    }


def _teardown_substrate(org_id: str) -> None:
    import psycopg

    with psycopg.connect(_DSN) as conn:
        conn.execute("SET session_replication_role = replica")
        conn.execute(
            "DELETE FROM core.app_user WHERE email LIKE 'p236%'",
        )
        conn.execute(
            "DELETE FROM core.organisation WHERE id = %s",
            [org_id],
        )
        conn.execute("RESET session_replication_role")


def _seed_pair(
    conn: psycopg.Connection[Any], sub: dict[str, str], entry_id: str
) -> None:
    """A balanced SGD line pair (P243 companion): the v1.2.82
    min-lines deferred trigger refuses a header-only commit — the
    date-window/txid probes' fixtures gain the pair their own
    service contract always mandated (the arm under test is never
    the line count)."""
    conn.execute(
        """INSERT INTO journal.line
           (entry_id, org_id, line_number, account_id, description,
            debit, credit, currency, base_debit, base_credit)
           VALUES (%s, %s, 1, %s, 'p236 DR', 50, 0, 'SGD', 50, 0),
                  (%s, %s, 2, %s, 'p236 CR', 0, 50, 'SGD', 0, 50)""",
        [entry_id, sub["org"], sub["acct_dr"],
         entry_id, sub["org"], sub["acct_cr"]],
    )


def _insert_entry(
    conn: psycopg.Connection[Any],
    sub: dict[str, str],
    marker: str,
    *,
    entry_date: str = "2024-01-15",
    posting_txid: int | None = None,
) -> str:
    """INSERT a journal.entry (forged posting_txid optional) + return id."""
    if posting_txid is None:
        sql = (
            "INSERT INTO journal.entry "
            "(org_id, entry_number, entry_date, fiscal_year_id, "
            "fiscal_period_id, posted_by, source_type, narration) "
            "VALUES (%s, 99001, %s, %s, %s, %s, 'MANUAL', %s) "
            "RETURNING id"
        )
        params: list[Any] = [
            sub["org"], entry_date, sub["fy"], sub["period"],
            sub["user"], marker,
        ]
    else:
        sql = (
            "INSERT INTO journal.entry "
            "(org_id, entry_number, entry_date, fiscal_year_id, "
            "fiscal_period_id, posted_by, source_type, narration, "
            "posting_txid) "
            "VALUES (%s, 99001, %s, %s, %s, %s, 'MANUAL', %s, %s) "
            "RETURNING id"
        )
        params = [
            sub["org"], entry_date, sub["fy"], sub["period"],
            sub["user"], marker, posting_txid,
        ]
    return _returning_id(conn, sql, params)


class TestTheBalanceBackstopP236:
    """b1: the one-sided transaction-currency forgery dies at COMMIT."""

    def test_b1_one_sided_transaction_pair_refused(self) -> None:
        """The audit's own probe shape: debit=50/credit=0 with base 0/0
        (and the mirrored credit line) — the base columns balance, the
        transaction columns do not. The widened validate_balance must
        refuse the pair at COMMIT (RED on the unfixed tree: it
        commits)."""
        import psycopg

        marker = f"P236B1-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _insert_entry(conn, sub, marker)
                conn.execute(
                    """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        exchange_rate, base_debit, base_credit)
                       VALUES (%s, %s, 1, %s, 'forged DR', 50, 0,
                               'SGD', 1.000000, 40, 0),
                              (%s, %s, 2, %s, 'forged CR', 0, 50,
                               'SGD', 1.000000, 0, 40)""",
                    [entry_id, sub["org"], sub["acct_dr"],
                     entry_id, sub["org"], sub["acct_cr"]],
                )
                with pytest.raises(
                    psycopg.errors.DatabaseError,
                    match="transaction",
                ):
                    conn.commit()
        finally:
            _teardown_substrate(sub["org"])

    def test_b1c_balanced_fx_pair_commits(self) -> None:
        """The honest-FX control: a genuinely balanced USD pair at rate
        1.35 (transaction 100/100, base 135/135) still commits — the
        per-currency arm must not break legitimate FX books."""
        import psycopg

        marker = f"P236B1C-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _insert_entry(conn, sub, marker)
                conn.execute(
                    """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        exchange_rate, base_debit, base_credit)
                       VALUES (%s, %s, 1, %s, 'USD DR', 100, 0,
                               'USD', 1.350000, 135, 0),
                              (%s, %s, 2, %s, 'USD CR', 0, 100,
                               'USD', 1.350000, 0, 135)""",
                    [entry_id, sub["org"], sub["acct_dr"],
                     entry_id, sub["org"], sub["acct_cr"]],
                )
                conn.commit()
        finally:
            _teardown_substrate(sub["org"])


class TestThePeriodWindowBackstopP236:
    """b2: entry_date must lie inside its fiscal period's window."""

    def test_b2_out_of_window_date_refused(self) -> None:
        """The audit's live repro: an entry dated 2024-06-05 against a
        Jan-2024 period (window 2024-01-01..2024-01-31) must be refused
        by the BEFORE INSERT trigger (RED on the unfixed tree: the
        INSERT commits)."""
        import psycopg

        marker = f"P236B2-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                with pytest.raises(
                    psycopg.errors.DatabaseError,
                    match="fiscal period",
                ):
                    _insert_entry(
                        conn, sub, marker, entry_date="2024-06-05"
                    )
                conn.rollback()
        finally:
            _teardown_substrate(sub["org"])

    def test_b2c_in_window_date_passes(self) -> None:
        """The in-window control: an entry dated 2024-01-15 against the
        Jan-2024 period commits (the service-layer path's own shape)."""
        import psycopg

        marker = f"P236B2C-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _insert_entry(
                    conn, sub, marker, entry_date="2024-01-15"
                )
                _seed_pair(conn, sub, entry_id)
                conn.commit()
        finally:
            _teardown_substrate(sub["org"])

    @pytest.mark.django_db
    def test_b2d_service_posting_path_unaffected(
        self,
        test_user: AppUser,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The service-layer control: ``create_entry`` (auto-detected
        period) still posts cleanly — the trigger is a backstop, never
        a burden on the honest path."""
        from datetime import date
        from decimal import Decimal

        from apps.journal.services import JournalService

        entry = JournalService.create_entry(
            org_id=test_organisation.id,
            entry_date=date(2024, 1, 20),
            source_type="MANUAL",
            narration="P236 b2d control",
            lines=[
                {
                    "account_id": test_accounts["1410"].id,
                    "debit": Decimal("10.00"),
                    "credit": Decimal("0.00"),
                },
                {
                    "account_id": test_accounts["4000"].id,
                    "debit": Decimal("0.00"),
                    "credit": Decimal("10.00"),
                },
            ],
            user_id=test_user.id,
        )
        assert entry is not None


class TestThePostingTxidForceP236:
    """b3: a forged posting_txid at INSERT is coerced to the truth."""

    def test_b3_forged_txid_coerced(self) -> None:
        """The audit's L01 probe: an INSERT carrying posting_txid=42 (a
        fabricated lineage) must land with the ACTUAL current txid
        (verified by re-read — RED on the unfixed tree: the forged 42
        persists)."""
        import psycopg

        marker = f"P236B3-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _insert_entry(
                    conn, sub, marker, posting_txid=42
                )
                _seed_pair(conn, sub, entry_id)
                conn.commit()
            with psycopg.connect(_DSN) as conn:
                stored = conn.execute(
                    """SELECT posting_txid FROM journal.entry
                       WHERE id = %s""",
                    [entry_id],
                ).fetchone()
                assert stored is not None
                value = cast("Any", stored[0])
                assert value != 42, (
                    "a forged posting_txid must never persist — the "
                    "INSERT-time coercion replaces it with the actual "
                    f"posting transaction id (got the forged {value})"
                )
                assert value > 0, "the coerced value is a live txid"
        finally:
            _teardown_substrate(sub["org"])

    def test_b3c_honest_insert_unaffected(self) -> None:
        """The honest control: an INSERT without an explicit txid lands
        with txid_current() — byte-identical before/after the rung."""
        import psycopg

        marker = f"P236B3C-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _insert_entry(conn, sub, marker)
                _seed_pair(conn, sub, entry_id)
                live = conn.execute(
                    "SELECT txid_current()"
                ).fetchone()
                conn.commit()
                assert live is not None
            with psycopg.connect(_DSN) as conn:
                stored = conn.execute(
                    """SELECT posting_txid FROM journal.entry
                       WHERE id = %s""",
                    [entry_id],
                ).fetchone()
                assert stored is not None
                assert cast("Any", stored[0]) == cast("Any", live[0]), (
                    "the honest INSERT's posting_txid is the posting "
                    "transaction's own id"
                )
        finally:
            _teardown_substrate(sub["org"])

    def test_b3d_the_sentinel_is_backfill_only_and_still_sealed(self) -> None:
        """The REDESIGNED P226 sentinel control: the backfill sentinel 0
        can no longer be minted by an INSERT (the coercion replaces it)
        — the row is created honestly, then forged to 0 the way an
        upgraded legacy DB actually gets it (``session_replication_role
        = replica``, superuser, triggers re-enabled), and the seal
        still refuses the later line append."""
        import psycopg

        marker = f"P236B3D-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _insert_entry(
                    conn, sub, marker, posting_txid=0
                )
                _seed_pair(conn, sub, entry_id)
                # the INSERT-carried 0 is coerced to the live txid —
                # the sentinel is now a BACKFILL-ONLY artifact
                stored = conn.execute(
                    "SELECT posting_txid FROM journal.entry WHERE id = %s",
                    [entry_id],
                ).fetchone()
                assert stored is not None
                assert cast("Any", stored[0]) != 0, (
                    "an INSERT-carried sentinel 0 is coerced to the "
                    "actual posting txid (the P236 force trigger)"
                )
                conn.commit()

            # forge the legacy posture: triggers off, sentinel 0,
            # triggers back on — the upgraded-DB shape
            with psycopg.connect(_DSN) as conn:
                conn.execute("SET session_replication_role = replica")
                conn.execute(
                    "UPDATE journal.entry SET posting_txid = 0 "
                    "WHERE id = %s",
                    [entry_id],
                )
                conn.execute("RESET session_replication_role")
                conn.commit()

            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                with pytest.raises(psycopg.errors.DatabaseError):
                    conn.execute(
                        """INSERT INTO journal.line
                           (entry_id, org_id, line_number, account_id,
                            description, debit, credit, currency,
                            exchange_rate, base_debit, base_credit)
                           VALUES (%s, %s, 1, %s, 'sentinel DR', 7, 0,
                                   'SGD', 1.000000, 7, 0),
                                  (%s, %s, 2, %s, 'sentinel CR', 0, 7,
                                   'SGD', 1.000000, 0, 7)""",
                        [entry_id, sub["org"], sub["acct_dr"],
                         entry_id, sub["org"], sub["acct_cr"]],
                    )
                conn.rollback()
        finally:
            _teardown_substrate(sub["org"])


class TestTheFileTruthPinsP236:
    """b1f/b2f/b3f: the rung section + both version banners + the
    ON_ERROR_STOP header (V7/V8 — RED on the unfixed tree)."""

    def test_b1f_the_rung_section_exists(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "P236. The journal-invariant backstop rung (v1.2.77" in text, (
            "the v1.2.77 rung section must exist in the §13 ladder"
        )
        assert "journal.enforce_period_date_window" in text, (
            "the period-window trigger function must be defined"
        )
        assert "journal.force_posting_txid" in text, (
            "the posting_txid INSERT-force trigger must be defined"
        )

    def test_b2f_both_version_banners_agree(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        # the top banner
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 46/151/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P286 in-step: the v1.2.98 registered-rung wave re-pin (the six
        # auth-table REVOKEs + the one-default index + the RESTRICT FK;
        # the census HOLDS 48/158).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in text, (
            "the top banner must read v1.2.77"
        )
        # the END banner (the V7 finding: it read v1.2.75 at P235)
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 46/151/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
        # P251 in-step: the END banner moves with the header.
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "LedgerSG v1.2.109 — PostgreSQL 16+ Database Initialization" in (
            text
        ), (
            "the END OF SCHEMA banner must agree with the top banner "
            "(the LSG14-M08/LSG15-L01 drift)"
        )

    def test_b3f_on_error_stop_header(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "\\set ON_ERROR_STOP on" in text, (
            "the schema file must set ON_ERROR_STOP so a plain "
            "`psql -f` load dies at the first failure instead of "
            "continuing (the LSG11-L05 finding)"
        )
