"""P121 — the period-lock DB trigger (audit 2's H-04, the registered
P15 hardening item).

The 2026-12-07 independent audit (finding H-04, High): "The GST
period lock is application code, not a database trigger — any writer
that skips the guard can back-post into a filed period." The guard
(`assert_not_gst_locked`) is enforced at exactly three service sites;
a direct-ORM writer (a shell, a migration, a future service that
forgets the guard) back-posts into a filed period with no DB-level
refusal — the filed F5's statutory figures no longer match the ledger
basis. The audit's fix: "Fix with a BEFORE INSERT/UPDATE trigger (+
privileged override) and a RED-first direct-ORM back-post test.
Compliance: IRAS record integrity."

P121 lands the storage-layer enforcement (schema v1.2.22):

- ``core.enforce_gst_period_lock()`` — the trigger function: the
  ``ledgersg.period_lock_override`` GUC (the §11e privileged-bypass
  pattern, a session setting the service layer never sets) allows a
  documented operator path; otherwise a FILED/AMENDED ``gst.return``
  covering the posting date refuses the write
  (``check_violation``-grade).
- BEFORE INSERT OR UPDATE on ``journal.line`` (every posting fact)
  + BEFORE UPDATE OF ``entry_date, org_id`` on ``journal.entry``
  (re-dating/re-orging re-bases the whole posting).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.db import connection, transaction
from django.db.utils import DatabaseError
from django.utils import timezone

from apps.core.models import (
    FiscalPeriod,
    FiscalYear,
    GSTReturn,
    JournalEntry,
    JournalLine,
)
from apps.journal.services import JournalService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, Organisation

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _schema_sql() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


def _filed_return(org, start=date(2024, 1, 1), end=date(2024, 1, 31)):
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(2024, 2, 29),
        status="FILED",
    )


def _fy(org, start=date(2024, 1, 1), end=date(2024, 12, 31)):
    fy = FiscalYear.objects.create(
        org=org, label="FY2024", start_date=start, end_date=end, is_closed=False,
    )
    FiscalPeriod.objects.create(
        org=org, fiscal_year=fy, label="Jan 2024", period_number=1,
        start_date=date(2024, 1, 1), end_date=date(2024, 1, 31), is_open=True,
    )
    FiscalPeriod.objects.create(
        org=org, fiscal_year=fy, label="Mar 2024", period_number=3,
        start_date=date(2024, 3, 1), end_date=date(2024, 3, 31), is_open=True,
    )
    FiscalPeriod.objects.create(
        org=org, fiscal_year=fy, label="May 2024", period_number=5,
        start_date=date(2024, 5, 1), end_date=date(2024, 5, 31), is_open=True,
    )
    return fy


def _direct_entry(org, the_date, account, poster, entry_number=1):
    """A SHELL-GRADE writer: direct ORM, bypassing every service
    guard — the audit's exact threat model."""
    fy = FiscalYear.objects.filter(
        org=org, start_date__lte=the_date, end_date__gte=the_date
    ).first()
    if fy is None:
        fy = _fy(org)
    period = FiscalPeriod.objects.filter(
        org=org, fiscal_year=fy, start_date__lte=the_date, end_date__gte=the_date
    ).first()
    entry = JournalEntry.objects.create(
        org=org,
        fiscal_year=fy,
        fiscal_period=period,
        entry_number=entry_number,
        entry_date=the_date,
        source_type="MANUAL",
        narration="P121 direct-ORM back-post",
        posted_by=poster,
        posted_at=timezone.now(),
    )
    # P236: the fixture posts a BALANCED pair with consistent base
    # columns — the v1.2.77 validate_balance arms pin base =
    # round(transaction x rate, 4) per line AND the exact base/entry
    # balance (the pre-P236 one-sided zero-base shape slid through the
    # base-only check; a legal posting is the honest substrate for the
    # lock-trigger probes).
    JournalLine.objects.create(
        org=org,
        entry=entry,
        line_number=1,
        account=account,
        description="P121 direct line (DR)",
        debit=Decimal("100.00"),
        credit=Decimal("0.00"),
        base_debit=Decimal("100.00"),
        base_credit=Decimal("0.00"),
    )
    JournalLine.objects.create(
        org=org,
        entry=entry,
        line_number=2,
        account=account,
        description="P121 direct line (CR)",
        debit=Decimal("0.00"),
        credit=Decimal("100.00"),
        base_debit=Decimal("0.00"),
        base_credit=Decimal("100.00"),
    )
    return entry


# ---------------------------------------------------------------------------
# 1. the schema (v1.2.22) — the function + both triggers
# ---------------------------------------------------------------------------


class TestPeriodLockTriggerSchemaP121:
    def test_the_schema_header_is_v1222(self) -> None:
        import re

        header = re.search(r"Version:\s+([\d.]+)", _schema_sql())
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
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P312 in-step: the v1.2.103 statutory-evidence rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert header and header.group(1) == "1.2.109", (
            "the header must carry the changelog's latest version (v1.2.30 — "
            "the P132 audit-coverage core/gst rung)"
        )
        assert "v1.2.27 (2026-12-08)" in _schema_sql(), "the changelog's newest row"

    def test_the_trigger_function_and_both_triggers_ship(self) -> None:
        sql = _schema_sql()
        assert "enforce_gst_period_lock" in sql, (
            "the P121 trigger function must exist in the schema file"
        )
        assert "period_lock_override" in sql, (
            "the privileged override GUC (the §11e bypass pattern) must be "
            "the documented seam"
        )
        assert sql.count("tg_enforce_gst_period_lock") >= 2, (
            "BOTH trigger attachments must ship: journal.line (BEFORE "
            "INSERT OR UPDATE — every posting fact) and journal.entry "
            "(BEFORE UPDATE OF entry_date, org_id — the re-basing path)"
        )

    def test_no_table_or_policy_changed_35_117(self) -> None:
        """The P121 batch is a function + two triggers: no table, view,
        or policy changes (the P108 counting doctrine)."""
        import re

        sql = _schema_sql()
        schema_alt = "core|coa|gst|journal|invoicing|banking|audit"
        tables = len(
            re.findall(rf"^CREATE TABLE (?:IF NOT EXISTS )?({schema_alt})\.", sql, re.M)
        )
        views = len(re.findall(rf"CREATE (?:OR REPLACE )?VIEW ({schema_alt})\.", sql))
# P186 in-step: 39/129/34 -> 40/133/35 (the P186 outbox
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
        assert tables + views == 48, f"39 domain objects — got {tables + views}"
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
        assert policies == 158, f"129 policies — got {policies}"


# ---------------------------------------------------------------------------
# 2. the storage-layer enforcement — the audit's RED-first back-post
# ---------------------------------------------------------------------------


class TestPeriodLockTriggerP121:
    def test_the_direct_orm_back_post_is_refused(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """H-04's exact threat: a shell-grade writer (direct ORM,
        bypassing every service guard) back-posts into a FILED period.
        The DB must refuse it."""
        org = test_organisation
        _filed_return(org)
        # the nested atomic absorbs the aborted sub-transaction (the
        # DB-level refusal poisons it — the standard Django pattern)
        with pytest.raises(DatabaseError, match="GST-locked"), transaction.atomic():
            _direct_entry(org, date(2024, 1, 15), test_accounts["1200"], test_user)
        assert not JournalEntry.objects.filter(
            org=org, entry_date__range=("2024-01-01", "2024-01-31")
        ).exists(), "the refused entry must not partially land"

    def test_the_direct_orm_line_update_is_refused(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """An entry legitimately posted BEFORE the filing, then a line
        mutated after it: changing the ledger basis inside a locked
        period is refused at the storage layer."""
        org = test_organisation
        entry = _direct_entry(org, date(2024, 1, 10), test_accounts["1200"], test_user)
        _filed_return(org)  # the filing locks the period afterwards
        line = entry.lines.first()
        line.debit = Decimal("999.00")
        with pytest.raises(DatabaseError, match="GST-locked"):
            line.save()

    def test_the_entry_re_dating_into_a_locked_period_is_refused(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """Re-dating an existing entry (UPDATE journal.entry) re-bases
        its whole posting — moving it INTO a locked period is refused."""
        org = test_organisation
        entry = _direct_entry(org, date(2024, 3, 10), test_accounts["1200"], test_user)
        _filed_return(org)
        entry.entry_date = date(2024, 1, 20)
        with pytest.raises(DatabaseError, match="GST-locked"):
            entry.save()

    def test_the_privileged_override_allows_the_write(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """The §11e privileged-bypass pattern: the documented operator
        GUC pair (session settings the service layer never sets) allows
        a maintenance/voluntary-disclosure write. P131 in-step: the
        override contract is the GUC PAIR — the ticket reference is
        required (audit 2's M-03: the override without a ticket is the
        unattributable shape, refused; with the pair the write lands
        AND the PERIOD_LOCK_OVERRIDE evidence rows land — the dedicated
        seam pinned in test_period_lock_override_seam_p131.py)."""
        org = test_organisation
        _filed_return(org)
        with connection.cursor() as cursor:
            cursor.execute("SET ledgersg.period_lock_override = 'on'")
            cursor.execute(
                "SET ledgersg.period_lock_override_ticket = 'P121-TICKET'"
            )
            try:
                _direct_entry(
                    org, date(2024, 1, 25), test_accounts["1200"], test_user, entry_number=2
                )
            finally:
                cursor.execute("SET ledgersg.period_lock_override = 'off'")
                cursor.execute("RESET ledgersg.period_lock_override_ticket")

    def test_unlocked_periods_flow_freely(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """The negative case: no FILED/AMENDED return covers the date —
        direct-ORM posting flows freely (the trigger is not a general
        write barrier)."""
        org = test_organisation
        entry = _direct_entry(org, date(2024, 5, 15), test_accounts["1200"], test_user)
        assert JournalLine.objects.filter(entry=entry).exists()

    def test_the_service_guard_contract_is_unchanged(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """The typed 409 contract: the service-layer guard still fires
        BEFORE the DB write (the three guarded paths are unchanged —
        the trigger is the backstop, not the replacement)."""
        org = test_organisation
        _fy(org)
        _filed_return(org)
        with pytest.raises(ValidationError, match="GST-locked"):
            JournalService.create_entry(
                org_id=org.id,
                entry_date=date(2024, 1, 15),
                source_type="MANUAL",
                narration="P121 service path",
                lines=[
                    {
                        "account_id": str(test_accounts["1410"].id),
                        "debit": Decimal("100.00"),
                        "credit": Decimal("0.00"),
                        "description": "P121 service line",
                    },
                    {
                        "account_id": str(test_accounts["4000"].id),
                        "debit": Decimal("0.00"),
                        "credit": Decimal("100.00"),
                        "description": "P121 service line",
                    },
                ],
            )

    def test_the_guard_helper_still_queries_the_same_predicate(self) -> None:
        """The service helper keeps its predicate (FILED/AMENDED covers
        the date) — the trigger mirrors it, not replaces it."""
        sql = _schema_sql()
        assert "status IN ('FILED', 'AMENDED')" in sql, (
            "the trigger's predicate must mirror the service guard's"
        )
        doc = Path(
            __file__).resolve().parents[2] / "apps/gst/services/period_lock.py"
        text = doc.read_text(encoding="utf-8")
        assert "P121" in text, (
            "the period_lock docstring must record the landed P121 layer "
            "(the DB backstop) and its GUC seam"
        )
