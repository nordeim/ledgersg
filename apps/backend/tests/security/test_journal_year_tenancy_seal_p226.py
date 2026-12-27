"""P226 (LSG9-M01/LSG9-M02 + LSG10-M02/LSG10-M03, the 2026-12-16
reports 1+2) — the P224 doctrine completion: the fiscal-year tenancy
pair + the same-transaction lineage seal, pinned as the standing gate.

The findings (report 2 reproduced both LIVE on the public stack; this
session validated them at source against the v1.2.69 tree):

* **N1** — ``journal.entry.fiscal_year_id`` is a SINGLE-column FK
  (``database_schema.sql`` ``REFERENCES core.fiscal_year(id)``): an
  org-A entry carrying org B's fiscal year COMMITS (P224's composite
  family covers ``fiscal_period_id`` only).
* **N2** — the period/year pairing is unchecked: a same-org FY2025
  year with a Jan-2026 period COMMITS (both rows legitimately belong
  to the org; they simply do not belong TOGETHER).
* **N4** — the P224 timestamp seal compares ``posted_at`` against
  ``pg_stat_activity.xact_start``: transaction A starts at t0 and
  STAYS OPEN; transaction B creates+commits a posted entry at t1 > t0;
  A appends a balanced pair at t2 — the parent's ``posted_at`` (t1) is
  AFTER A's ``xact_start`` (t0), so the clock admits the append though
  B, not A, posted the parent.
* **N5** — a client-supplied FUTURE ``posted_at`` (``now() + 1 day``)
  keeps the entry appendable in any later transaction (the clock never
  catches up).

The fix (schema rung v1.2.69 — additive, data-inert; the census HOLDS
42/141 — constraints, columns, triggers and privileges are not
policies):

1. ``core.fiscal_year``  UNIQUE ``(id, org_id)``;
2. ``journal.entry`` composite FK ``(fiscal_year_id, org_id)`` ->
   ``core.fiscal_year (id, org_id)`` (NOT VALID -> VALIDATE) — N1;
3. ``core.fiscal_period`` UNIQUE ``(id, fiscal_year_id)``;
4. ``journal.entry`` composite FK ``(fiscal_period_id, fiscal_year_id)``
   -> ``core.fiscal_period (id, fiscal_year_id)`` (NOT VALID ->
   VALIDATE) — N2;
5. ``journal.entry.posting_txid BIGINT NOT NULL DEFAULT txid_current()``
   + the REWRITTEN ``journal.seal_line_insert()``: a line may only
   join an entry whose ``posting_txid`` EQUALS the current
   ``txid_current()`` — the posting IDENTITY, not a clock (N4 + N5).
   The backfill sentinel (0) is never appendable — the correct posture
   for legacy already-posted entries.

The gate rows: the four probes (RED on the unfixed tree) + the
controls (the service-layer posting path, the reversal service, the
P224 posting-path contract, the legacy-sentinel rule).
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any, cast
from uuid import UUID

import pytest
from django.db import connection, transaction
from django.db.utils import IntegrityError, InternalError, ProgrammingError

from apps.journal.services import JournalService
from tests.invariants.test_journal_insert_seal_p224 import (  # noqa: F401 — the pytest fixture registers on import
    other_organisation,
)

if TYPE_CHECKING:
    import psycopg

    from apps.core.models import Account, AppUser, FiscalPeriod, Organisation

# the committed-substrate DSN (the P224 T11 shape — genuinely-later
# transactions need real COMMITs the pytest test transaction cannot
# express; this session's fresh-DB find: the substrate must carry its
# OWN app_user row, never residue from earlier runs)
#
# PR-4/FIX-2 (P307/Wave A): the DSN host segment rides the
# TEST_PG_HOST seam (P215/CR-3) — unset answers this file's own
# historical "localhost" default byte-identically (the p215 parity
# doctrine); a socket-host export flows through verbatim.
import tests._pg_seams as _pg_seams

_PG_TEST_PORT = _pg_seams.pg_test_port()

_DSN = (
    "host=" + _pg_seams.pg_test_host("localhost")

    + " port=" + _PG_TEST_PORT

    + " dbname=test_ledgersg_dev "
    "user=ledgersg password=ledgersg_secret_to_change"
)


def _committed_substrate(marker: str) -> dict[str, str]:
    """Connection 1: a committed org + FY pair + periods + accounts +
    an app_user — everything the probes need, torn down by the caller.

    The org carries TWO fiscal years (FY2024 Jan-Dec + FY2025) and TWO
    periods (Jan-2024 in FY2024 + Jan-2026 in FY2025 — the N2 pairing
    probe's own rows), the N4/N5 entry targets and a self-sufficient
    app_user (the P226 fresh-DB fix: never ``SELECT … LIMIT 1`` on
    residue).
    """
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
        fy_2024 = _returning_id(
            conn,
            """INSERT INTO core.fiscal_year
               (org_id, label, start_date, end_date, is_closed)
               VALUES (%s, 'FY2024', '2024-01-01', '2024-12-31',
                       false) RETURNING id""",
            [str(org_id)],
        )
        fy_2025 = _returning_id(
            conn,
            """INSERT INTO core.fiscal_year
               (org_id, label, start_date, end_date, is_closed)
               VALUES (%s, 'FY26', '2025-07-01', '2026-06-30',
                       false) RETURNING id""",
            [str(org_id)],
        )
        period_2024 = _returning_id(
            conn,
            """INSERT INTO core.fiscal_period
               (org_id, fiscal_year_id, label, period_number,
                start_date, end_date, is_open)
               VALUES (%s, %s, 'Jan 2024', 1, '2024-01-01', '2024-01-31',
                       true) RETURNING id""",
            [str(org_id), str(fy_2024)],
        )
        period_2026 = _returning_id(
            conn,
            """INSERT INTO core.fiscal_period
               (org_id, fiscal_year_id, label, period_number,
                start_date, end_date, is_open)
               VALUES (%s, %s, 'Jan 2026', 7, '2026-01-01', '2026-01-31',
                       true) RETURNING id""",
            [str(org_id), str(fy_2025)],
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
        "fy_2024": str(fy_2024),
        "fy_2025": str(fy_2025),
        "period_2024": str(period_2024),
        "period_2026": str(period_2026),
        "acct_dr": str(acct_dr),
        "acct_cr": str(acct_cr),
    }


def _returning_id(
    conn: psycopg.Connection[Any], sql: str, params: list[Any]
) -> UUID:
    """INSERT ... RETURNING id on a SECOND connection — the
    fetchone() tuple asserted before indexing (the P235 mypy slice)."""
    row = conn.execute(sql, params).fetchone()
    assert row is not None, f"the INSERT must RETURN a row: {sql[:60]}"
    return cast("UUID", row[0])


def _teardown_substrate(org_id: str) -> None:
    import psycopg

    with psycopg.connect(_DSN) as conn:
        conn.execute("SET session_replication_role = replica")
        conn.execute(
            "DELETE FROM core.app_user WHERE email LIKE 'p226%'",
        )
        conn.execute(
            "DELETE FROM core.organisation WHERE id = %s",
            [org_id],
        )
        conn.execute("RESET session_replication_role")


def _raw(sql: str, params: list[Any] | None = None) -> None:
    """Raw DML in its own atomic block on the suite's connection."""
    with (
        transaction.atomic(),
        connection.cursor() as cursor,
    ):
        cursor.execute(sql, params or [])


class TestTheYearTenancyProbesP226:
    """N1 + N2: the entry header's fiscal-year linkage must be
    tenant-safe AND internally consistent."""

    @pytest.mark.django_db
    def test_n1_cross_tenant_fiscal_year_is_refused(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
        other_organisation: Organisation,  # noqa: F811 — the pytest fixture param (module-level import registers it)
    ) -> None:
        """N1: an org-A entry carrying org B's fiscal_year_id must be
        refused by the composite year FK. (RED on the unfixed tree —
        report 2's probe N1 COMMITted live.)"""
        from apps.core.models import FiscalYear

        fy_b = FiscalYear.objects.filter(
            org_id=other_organisation.id
        ).first()
        assert fy_b is not None, "the other org must carry a fiscal year"
        with pytest.raises((ProgrammingError, InternalError, IntegrityError)):
            _raw(
                "INSERT INTO journal.entry "
                "(org_id, entry_number, entry_date, fiscal_year_id, "
                "fiscal_period_id, posted_by, source_type, narration) "
                "VALUES (%s, 99921, '2024-01-15', %s, %s, %s, "
                "'MANUAL', 'p226 n1 probe')",
                [str(test_organisation.id), str(fy_b.id),
                 str(test_fiscal_period.id), str(test_user.id)],
            )

    @pytest.mark.django_db
    def test_n2_wrong_year_period_pairing_is_refused(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """N2: a same-org entry whose fiscal_year_id and
        fiscal_period_id belong to DIFFERENT years must be refused by
        the pairing FK. (RED on the unfixed tree — report 2's probe N2
        COMMITted live: FY2025 + Jan-2026-of-FY2025 is legitimate, the
        probe's own shape is a period that does NOT belong to the
        entry's declared year.)"""
        from apps.core.models import FiscalPeriod, FiscalYear

        # a SECOND fiscal year on the same org (the entry's declared
        # year) — the fixture's period belongs to FY2024, not FY2025
        fy_other = FiscalYear.objects.create(
            org=test_organisation,
            label="FY2025",
            start_date=date(2025, 1, 1),
            end_date=date(2025, 12, 31),
            is_closed=False,
        )
        assert (
            FiscalPeriod.objects.get(id=test_fiscal_period.id).fiscal_year_id
            != fy_other.id
        ), "the probe needs a period whose year differs from the entry's"
        with pytest.raises((ProgrammingError, InternalError, IntegrityError)):
            _raw(
                "INSERT INTO journal.entry "
                "(org_id, entry_number, entry_date, fiscal_year_id, "
                "fiscal_period_id, posted_by, source_type, narration) "
                "VALUES (%s, 99922, '2024-01-15', %s, %s, %s, "
                "'MANUAL', 'p226 n2 probe')",
                [str(test_organisation.id), str(fy_other.id),
                 str(test_fiscal_period.id), str(test_user.id)],
            )


class TestTheLineageSealProbesP226:
    """N4 + N5: the seal must prove the line's transaction IDENTITY,
    not a clock comparison."""

    @pytest.mark.django_db
    def test_n4_interleaved_append_is_refused(self) -> None:
        """N4: transaction A opens at t0; transaction B creates+commits
        a posted entry at t1; A appends a balanced pair at t2. The
        timestamp seal admits it (the parent's posted_at t1 is AFTER
        A's xact_start t0) — the txid seal must refuse it. (RED on the
        unfixed tree — report 2's probe N4 COMMITted live.)"""
        import psycopg

        marker = f"P226N4-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            # connection A opens a transaction and STAYS open…
            conn_a = psycopg.connect(_DSN)
            conn_a.execute(
                "SELECT set_config('app.current_org_id', %s, false)",
                [sub["org"]],
            )
            # …connection B posts + commits the entry (t1)…
            with psycopg.connect(_DSN) as conn_b:
                conn_b.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _returning_id(
                    conn_b,
                    """INSERT INTO journal.entry
                       (org_id, entry_number, entry_date, fiscal_year_id,
                        fiscal_period_id, posted_by, source_type, narration)
                       VALUES (%s, 99931, '2024-01-15', %s, %s, %s,
                               'MANUAL', %s) RETURNING id""",
                    [sub["org"], sub["fy_2024"], sub["period_2024"],
                     sub["user"], marker],
                )
                conn_b.execute(
                    """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        base_debit, base_credit)
                       VALUES (%s, %s, 1, %s, 'n4 DR', 7, 0, 'SGD', 7, 0),
                              (%s, %s, 2, %s, 'n4 CR', 0, 7, 'SGD', 0, 7)""",
                    [str(entry_id), sub["org"], sub["acct_dr"],
                     str(entry_id), sub["org"], sub["acct_cr"]],
                )
            # …A (still open, xact_start t0 < t1) appends — REFUSED
            with pytest.raises(psycopg.errors.DatabaseError):
                conn_a.execute(
                    """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        base_debit, base_credit)
                       VALUES (%s, %s, 9011, %s, 'late DR', 7, 0, 'SGD',
                               7, 0),
                              (%s, %s, 9012, %s, 'late CR', 0, 7, 'SGD',
                               0, 7)""",
                    [str(entry_id), sub["org"], sub["acct_dr"],
                     str(entry_id), sub["org"], sub["acct_cr"]],
                )
            conn_a.rollback()
            conn_a.close()
        finally:
            _teardown_substrate(sub["org"])

    @pytest.mark.django_db
    def test_n5_future_posted_at_append_is_refused(self) -> None:
        """N5: an entry committed with a FUTURE posted_at (now() + 1
        day) stays appendable under the timestamp seal (the clock never
        catches up); the txid seal refuses the later append. (RED on
        the unfixed tree — report 2's probe N5 COMMITted live.)"""
        import psycopg

        marker = f"P226N5-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _returning_id(
                    conn,
                    """INSERT INTO journal.entry
                       (org_id, entry_number, entry_date, fiscal_year_id,
                        fiscal_period_id, posted_by, source_type,
                        narration, posted_at)
                       VALUES (%s, 99941, '2024-01-15', %s, %s, %s,
                               'MANUAL', %s, now() + interval '1 day')
                       RETURNING id""",
                    [sub["org"], sub["fy_2024"], sub["period_2024"],
                     sub["user"], marker],
                )
                # P243 companion: the v1.2.82 min-lines trigger — the
                # committed fixture carries its balanced pair (the arm
                # under test is the LATER append's seal refusal)
                conn.execute(
                    """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        base_debit, base_credit)
                       VALUES (%s, %s, 1, %s, 'n5 DR', 7, 0,
                               'SGD', 7, 0),
                              (%s, %s, 2, %s, 'n5 CR', 0, 7,
                               'SGD', 0, 7)""",
                    [str(entry_id), sub["org"], sub["acct_dr"],
                     str(entry_id), sub["org"], sub["acct_cr"]],
                )
            # the LATER append — refused by IDENTITY, clock irrelevant
            with pytest.raises(psycopg.errors.DatabaseError), psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                conn.execute(
                    """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        base_debit, base_credit)
                       VALUES (%s, %s, 9011, %s, 'future DR', 7, 0,
                               'SGD', 7, 0),
                              (%s, %s, 9012, %s, 'future CR', 0, 7,
                               'SGD', 0, 7)""",
                    [str(entry_id), sub["org"], sub["acct_dr"],
                     str(entry_id), sub["org"], sub["acct_cr"]],
                )
        finally:
            _teardown_substrate(sub["org"])


class TestTheControlsP226:
    """The paths that must stay green."""

    @pytest.mark.django_db
    def test_control_the_service_posting_path_passes(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The service layer INSERTs the entry and ALL its lines in
        ONE transaction — the txid seal must never refuse the
        legitimate posting path. (GREEN on the unfixed tree — the
        regression guard; also the P224 contract re-pinned.)"""
        entry = JournalService.create_entry(
            org_id=test_organisation.id,
            entry_date=date(2024, 1, 15),
            source_type="MANUAL",
            narration="P226 lineage-seal posting control",
            user_id=test_user.id,
            fiscal_period_id=test_fiscal_period.id,
            lines=[
                {
                    "account_id": test_accounts["1410"].id,
                    "debit": Decimal("100.00"),
                    "credit": 0,
                },
                {
                    "account_id": test_accounts["4000"].id,
                    "debit": 0,
                    "credit": Decimal("100.00"),
                },
            ],
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM journal.line WHERE entry_id = %s",
                [str(entry.id)],
            )
            assert cursor.fetchone()[0] == 2

    @pytest.mark.django_db
    def test_control_the_reversal_service_still_works(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_user: AppUser,
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The reversal flow INSERTs its OWN entry + lines in its own
        single transaction — the txid seal must not interfere."""
        entry = JournalService.create_entry(
            org_id=test_organisation.id,
            entry_date=date(2024, 1, 15),
            source_type="MANUAL",
            narration="P226 lineage-seal reversal control",
            user_id=test_user.id,
            fiscal_period_id=test_fiscal_period.id,
            lines=[
                {
                    "account_id": test_accounts["1410"].id,
                    "debit": Decimal("100.00"),
                    "credit": 0,
                },
                {
                    "account_id": test_accounts["4000"].id,
                    "debit": 0,
                    "credit": Decimal("100.00"),
                },
            ],
        )
        reversal = JournalService.create_reversal(
            org_id=test_organisation.id,
            original_entry_id=entry.id,
            reversal_date=date(2024, 1, 16),
            reason="P226 lineage-seal reversal control",
            user_id=test_user.id,
        )
        assert reversal.reversal_of_entry_id == entry.id

    @pytest.mark.django_db
    def test_control_the_legacy_sentinel_is_never_appendable(self) -> None:
        """The backfill sentinel (posting_txid = 0 — the legacy
        already-posted rows on an upgraded live DB) refuses appends in
        ANY later transaction. (GREEN only on the FIXED tree — the
        sentinel rule pins the backfill posture.)

        P236 note: the v1.2.77 force_posting_txid INSERT trigger
        COERCES the INSERT-carried 0 to the actual posting txid (the
        sentinel is now a BACKFILL-ONLY artifact), so this row's
        refusal rides the coerced-txid identity mismatch — the same
        seal arm. The TRUE sentinel-0 proof (forged via
        session_replication_role = replica, the upgraded-DB posture)
        lives in test_journal_db_invariants_p236.py's b3d row."""
        import psycopg

        marker = f"P226LEG-{uuid.uuid4().hex[:8]}"
        sub = _committed_substrate(marker)
        try:
            with psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                entry_id = _returning_id(
                    conn,
                    """INSERT INTO journal.entry
                       (org_id, entry_number, entry_date, fiscal_year_id,
                        fiscal_period_id, posted_by, source_type,
                        narration, posting_txid)
                       VALUES (%s, 99951, '2024-01-15', %s, %s, %s,
                               'MANUAL', %s, 0) RETURNING id""",
                    [sub["org"], sub["fy_2024"], sub["period_2024"],
                     sub["user"], marker],
                )
                # P243 companion: the balanced pair rides the same
                # transaction (the arm under test is the LATER append's
                # sentinel refusal, never the line count)
                conn.execute(
                    """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        base_debit, base_credit)
                       VALUES (%s, %s, 1, %s, 'leg DR', 7, 0,
                               'SGD', 7, 0),
                              (%s, %s, 2, %s, 'leg CR', 0, 7,
                               'SGD', 0, 7)""",
                    [str(entry_id), sub["org"], sub["acct_dr"],
                     str(entry_id), sub["org"], sub["acct_cr"]],
                )
            with pytest.raises(psycopg.errors.DatabaseError), psycopg.connect(_DSN) as conn:
                conn.execute(
                    "SELECT set_config('app.current_org_id', %s, false)",
                    [sub["org"]],
                )
                conn.execute(
                    """INSERT INTO journal.line
                       (entry_id, org_id, line_number, account_id,
                        description, debit, credit, currency,
                        base_debit, base_credit)
                       VALUES (%s, %s, 9011, %s, 'legacy DR', 7, 0,
                               'SGD', 7, 0),
                              (%s, %s, 9012, %s, 'legacy CR', 0, 7,
                               'SGD', 0, 7)""",
                    [str(entry_id), sub["org"], sub["acct_dr"],
                     str(entry_id), sub["org"], sub["acct_cr"]],
                )
        finally:
            _teardown_substrate(sub["org"])
