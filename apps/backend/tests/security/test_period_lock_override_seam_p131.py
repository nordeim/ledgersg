"""P131 — the period-lock override audit/alert seam (audit 2's M-03).

The 2026-12-08 independent audit (report 2, finding M-03, Medium):
"Period-lock override GUC lacks a dedicated alerting seam … operator
override is session GUC ``ledgersg.period_lock_override='on'`` with no
described alert/approval/audit row … legitimate correction is
indistinguishable from misuse without voluntary record." The audit's
fix: "emit audit row + alert on override fire, require ticket
reference, surface in GST UI."

P131 lands the seam (schema v1.2.27):

- **The ticket gate** — the override branch of
  ``core.enforce_gst_period_lock()`` requires a non-empty
  ``ledgersg.period_lock_override_ticket`` session GUC; an override
  without a ticket is REFUSED (fail-closed: an unattributable
  override never reaches the ledger). The operator contract is the
  GUC pair.
- **The evidence emission** — ``audit.period_lock_override_evidence()``
  (AFTER INSERT OR UPDATE on journal.line; AFTER INSERT OR UPDATE OF
  entry_date, org_id on journal.entry — the same event set the gate
  covers): when the override GUC is on, every written row emits a
  dedicated ``PERIOD_LOCK_OVERRIDE`` ``audit.event_log`` row through
  the SECURITY DEFINER writer ``audit.append_event``, org-anchored on
  the journal entry (the live org-bearing subject; the AFTER timing
  makes the row visible to the org-source SELECT), ``new_data``
  carrying the ticket + the write facts, the actor from
  ``core.current_user_id()``.
- **The vocabulary + the whitelist** — the event_log action CHECK
  gains the word (the P101c double-name drop-list re-ADD);
  append_event's entity whitelist gains ('journal', 'entry').

The GST-UI surface: the audit-log API/UI (the free-string action
column) renders the rows org-scoped — the surface rider (a dedicated
panel) stays registered forward.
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
    AuditEventLog,
    FiscalPeriod,
    FiscalYear,
    GSTReturn,
    JournalEntry,
    JournalLine,
)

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
        org=org, fiscal_year=fy, label="May 2024", period_number=5,
        start_date=date(2024, 5, 1), end_date=date(2024, 5, 31), is_open=True,
    )
    return fy


def _direct_entry(org, the_date, account, poster, entry_number=1):
    """A SHELL-GRADE writer: direct ORM, bypassing every service
    guard — the P121 threat model, now under the override GUC pair."""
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
        narration="P131 override write",
        posted_by=poster,
        posted_at=timezone.now(),
    )
    # P236: the fixture posts a BALANCED pair with consistent base
    # columns — the v1.2.77 validate_balance arms pin base =
    # round(transaction x rate, 4) per line AND the exact base/entry
    # balance (the pre-P236 one-sided zero-base shape slid through the
    # base-only check; a legal posting is the honest substrate for the
    # override-seam probes).
    JournalLine.objects.create(
        org=org,
        entry=entry,
        line_number=1,
        account=account,
        description="P131 override line (DR)",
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
        description="P131 override line (CR)",
        debit=Decimal("0.00"),
        credit=Decimal("100.00"),
        base_debit=Decimal("0.00"),
        base_credit=Decimal("100.00"),
    )
    return entry


def _override(on: bool, ticket: str | None) -> None:
    """The GUC pair helper: (on, ticket) — ticket=None clears it."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SET ledgersg.period_lock_override = %s", ("on" if on else "off",)
        )
        if ticket is None:
            cursor.execute("RESET ledgersg.period_lock_override_ticket")
        else:
            cursor.execute(
                "SET ledgersg.period_lock_override_ticket = %s", (ticket,)
            )


def _override_rows():
    return list(
        AuditEventLog.objects.filter(action="PERIOD_LOCK_OVERRIDE").order_by("id")
    )


# ---------------------------------------------------------------------------
# 1. the ticket gate — the attribution requirement
# ---------------------------------------------------------------------------


class TestTheTicketGateP131:
    def test_the_override_without_a_ticket_is_refused(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """M-03's fail-closed attribution: the override GUC alone no
        longer suffices — an unattributable override write is refused
        at the BEFORE gate, before any row lands."""
        org = test_organisation
        _fy(org)
        _filed_return(org)
        _override(True, None)
        try:
            with (
                pytest.raises(DatabaseError, match="requires a ticket reference"),
                transaction.atomic(),
            ):
                _direct_entry(
                    org, date(2024, 1, 15), test_accounts["1200"], test_user
                )
        finally:
            _override(False, None)
        assert not JournalEntry.objects.filter(
            org=org, entry_date__range=("2024-01-01", "2024-01-31")
        ).exists(), "the refused write must not partially land"
        assert _override_rows() == [], "no evidence row for a refused write"

    def test_the_blank_ticket_is_refused_too(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """A whitespace-only ticket is the empty ticket — the btrim
        gate treats it as absent."""
        org = test_organisation
        _fy(org)
        _filed_return(org)
        _override(True, "   ")
        try:
            with (
                pytest.raises(DatabaseError, match="requires a ticket reference"),
                transaction.atomic(),
            ):
                _direct_entry(
                    org, date(2024, 1, 15), test_accounts["1200"], test_user
                )
        finally:
            _override(False, None)

    def test_the_locked_period_without_the_override_still_refused(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """The P121 gate is unchanged: no GUC pair, no write."""
        org = test_organisation
        _fy(org)
        _filed_return(org)
        with pytest.raises(DatabaseError, match="GST-locked"), transaction.atomic():
            _direct_entry(
                org, date(2024, 1, 15), test_accounts["1200"], test_user
            )


# ---------------------------------------------------------------------------
# 2. the evidence emission — the audit row on every override write
# ---------------------------------------------------------------------------


class TestTheEvidenceEmissionP131:
    def test_the_override_write_lands_the_dedicated_audit_rows(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """M-03's RED row: the GUC-pair override write into a FILED
        period now lands a dedicated PERIOD_LOCK_OVERRIDE row per
        written row (entry + line), org-attributed, ticket-carrying —
        the silent-override era (zero rows, the audit's exact gap) is
        closed."""
        org = test_organisation
        _fy(org)
        _filed_return(org)
        _override(True, "P131-TICKET-42")
        try:
            entry = _direct_entry(
                org, date(2024, 1, 25), test_accounts["1200"], test_user,
                entry_number=7,
            )
        finally:
            _override(False, None)

        rows = _override_rows()
        tables = {r.entity_table for r in rows}
        assert {"entry", "line"} <= tables, (
            f"the override write must emit the entry row AND the line row — "
            f"got {sorted(tables)}"
        )
        assert all(r.entity_schema == "journal" for r in rows)
        assert all(r.org_id == org.id for r in rows), "the org attribution"
        assert all(
            (r.new_data or {}).get("ticket") == "P131-TICKET-42" for r in rows
        ), "every evidence row carries the ticket reference"
        assert any(r.entity_id == entry.id for r in rows), (
            "the entry row's entity_id is the written entry"
        )

    def test_the_line_row_anchors_the_entry_and_carries_the_facts(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """The line row's payload: the entry id + the entry date + the
        table fact — the reconstructable write."""
        org = test_organisation
        _fy(org)
        _filed_return(org)
        _override(True, "P131-T-9")
        try:
            entry = _direct_entry(
                org, date(2024, 1, 25), test_accounts["1200"], test_user,
                entry_number=9,
            )
        finally:
            _override(False, None)

        line_row = [r for r in _override_rows() if r.entity_table == "line"][-1]
        assert line_row.new_data["entry_id"] == str(entry.id)
        assert line_row.new_data["entry_date"] == "2024-01-25"
        assert line_row.new_data["table"] == "line"

    def test_the_re_date_is_refused_by_the_immutability_layer(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """The layered truth: the §11e override lifts the PERIOD LOCK
        only — NOT the P95 header freeze. An entry re-date under the
        override GUC pair passes the period-lock gate (the override)
        and is then refused by journal.prevent_mutation (the header is
        frozen; corrections go through reversal entries). No write, no
        evidence row — the honest layering the P121 gate itself rides
        (tg_enforce… fires before trg_journal_entry_immutable only
        because of the alphabetical trigger order)."""
        org = test_organisation
        _fy(org)
        entry = _direct_entry(
            org, date(2024, 5, 10), test_accounts["1200"], test_user
        )
        _filed_return(org)
        _override(True, "P131-REDATE")
        try:
            entry.entry_date = date(2024, 1, 20)
            with pytest.raises(DatabaseError, match="immutable"), transaction.atomic():
                entry.save(update_fields=["entry_date"])
        finally:
            _override(False, None)
        entry.refresh_from_db()
        assert entry.entry_date == date(2024, 5, 10), "the write did not land"
        assert not [
            r for r in _override_rows() if r.entity_table == "entry"
        ], "no evidence row for a refused write"

    def test_the_no_override_write_emits_no_evidence_row(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """The inertness pin: a normal (unlocked-period, no-GUC) write
        emits NO override row — the seam costs nothing on the hot path.

        The NULL-GUC row: RESET leaves the GUC UNSET (not 'off') —
        current_setting(..., true) then returns NULL, and the evidence
        guard must be NULL-safe (IS DISTINCT FROM 'on') — a bare <> 'on'
        comparison is NULL (not TRUE), falls through, and emits a bogus
        row on EVERY ordinary journal write (the live catch this
        suite's own full-run caught; the strengthened pin)."""
        org = test_organisation
        _fy(org)
        with connection.cursor() as cursor:
            # the UNSET state — the fresh-session default
            cursor.execute("RESET ledgersg.period_lock_override")
            cursor.execute("RESET ledgersg.period_lock_override_ticket")
        _direct_entry(org, date(2024, 5, 15), test_accounts["1200"], test_user)
        assert _override_rows() == []

    def test_the_refused_override_writes_no_evidence_row(
        self, test_organisation: Organisation, test_accounts: dict[str, Account], test_user: AppUser
    ) -> None:
        """A write refused at the gate (locked period, no override)
        never reaches the AFTER emitter — zero rows."""
        org = test_organisation
        _fy(org)
        _filed_return(org)
        with pytest.raises(DatabaseError, match="GST-locked"), transaction.atomic():
            _direct_entry(
                org, date(2024, 1, 15), test_accounts["1200"], test_user
            )
        assert _override_rows() == []


# ---------------------------------------------------------------------------
# 3. the schema pins — the function, the triggers, the vocabulary
# ---------------------------------------------------------------------------


class TestTheSchemaSeamP131:
    def test_the_ticket_gate_and_the_evidence_function_ship(self) -> None:
        sql = _schema_sql()
        assert "ledgersg.period_lock_override_ticket" in sql, (
            "the ticket GUC must be the documented seam"
        )
        assert "period_lock_override_evidence" in sql, (
            "the dedicated evidence emitter must ship"
        )
        assert sql.count("trg_period_lock_override_evidence") >= 4, (
            "BOTH trigger attachments must ship (the DROP + the CREATE for "
            "journal.line and journal.entry)"
        )
        assert "PERIOD_LOCK_OVERRIDE" in sql, "the action word"

    def test_the_vocabulary_admission_is_whitelisted(self) -> None:
        """append_event's entity whitelist admits ('journal', 'entry')
        — the org-anchor of the override evidence."""
        sql = _schema_sql()
        assert "('journal', 'entry')" in sql, (
            "the whitelist entry (the live org-bearing row doctrine)"
        )

    def test_the_p121_override_docstring_is_updated(self) -> None:
        """The service docstring records the landed seam (the P121
        precedent's own contract)."""
        doc = (
            Path(__file__).resolve().parents[2]
            / "apps/gst/services/period_lock.py"
        ).read_text(encoding="utf-8")
        assert "period_lock_override_ticket" in doc, (
            "the docstring must document the ticket GUC pair contract"
        )
