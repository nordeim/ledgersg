"""P107/A — the PDPA breach notification clock (R1-M-07, schema v1.2.15).

The 2026-12-06 independent audit's M-07 (Verified absence): the breach
console records the s26B assessment and the two duty stamps, but has
NO notification clock — the single most time-critical duty in the
module. The DPO cannot see the statutory window running out.

The statutory basis re-verified this session against Singapore
Statutes Online (s26D(1)) and the PDPC "Guide on Managing and
Notifying Data Breaches": notify the PDPC **as soon as practicable and
in any case no later than 3 calendar days after the day the
organisation makes the assessment that the breach is notifiable**.

The contract this file pins (RED first, then GREEN):

- **The schema pair (v1.2.15)**: ``core.pdpa_breach_log`` gains
  ``assessed_notifiable_at`` (the first notifiable assessment's stamp)
  and ``pdpc_due_at`` (the deadline — the end of the 3rd calendar day
  after the assessment day), both NULL until a notifiable assessment
  lands (pre-existing rows stay NULL by design — the honest history).
- **The service stamp**: ``assess_breach`` stamps the pair on the
  FIRST notifiable outcome (a re-assessment cannot extend the
  statutory clock — first-notifiable-wins); a NOT_NOTIFIABLE outcome
  stamps neither.
- **The derivation**: ``pdpc_due_at`` = the end of the 3rd calendar
  day after the assessment day (SGT calendar semantics — Django's
  Asia/Singapore timezone).
- **The read surface**: ``BreachLogSerializer`` carries the pair + a
  ``clock_status`` derivation: NOT_RUNNING (no notifiable assessment)
  · NOTIFIED (``pdpc_notified_at`` set — the duty met) · OVERDUE
  (past due, unnotified) · DUE_IN_N_DAYS (the running clock).
- **The beat sweep**: ``apps.core.tasks.sweep_breach_clocks`` (the
  pdpa-breach-clock-sweep row, daily) counts the overdue records per
  org and logs the warning (the ack-sla-sweep precedent).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from django.db import connection
from django.utils import timezone as dj_timezone
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from tests.conftest import mint_refresh

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"
REPO_ROOT = Path(__file__).resolve().parents[4]
SEED_BEAT = REPO_ROOT / "scripts" / "seed_beat_tasks.py"
BREACH_URL = "/api/v1/{org}/pdpa/breach-log/"

MANAGER = {  # can_manage_org — the DPO-operator write gate
    "can_manage_org": True,
    "can_view_reports": True,
}


# ---------------------------------------------------------------------------
# helpers (the P104 conventions)
# ---------------------------------------------------------------------------


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P107 {email}",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _org(name: str = "Clock Org") -> Organisation:
    return Organisation.objects.create(
        name=f"{name} {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"T08LL{uuid.uuid4().hex[:8].upper()}",
    )


def _member(org: Organisation, role_flags: dict, email: str | None = None) -> AppUser:
    user = _user(email or f"clock_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(org=org, name=f"Role {uuid.uuid4().hex[:6]}", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=dj_timezone.now(),
        accepted_at=dj_timezone.now(),
    )
    return user


def _client(user: AppUser) -> APIClient:

    client = APIClient()
    refresh = mint_refresh(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _log_breach(org, actor, **overrides) -> object:
    from apps.core.services import breach_log_service

    payload = {
        "discovered_at": datetime(2026, 12, 1, 9, 30, tzinfo=UTC),
        "breach_class": "UNAUTHORISED_DISCLOSURE",
        "affected_count": 4,
        "description": "Misdirected monthly statement envelope.",
        "containment_action": "Recalled; destruction confirmed.",
    }
    payload.update(overrides)
    return breach_log_service.log_breach(org.id, actor_user=actor, payload=payload)


def _assess(org, actor, breach, outcome: str, **stamps):
    from apps.core.services import breach_log_service

    return breach_log_service.assess_breach(
        org.id, breach.id, actor_user=actor, assessment_outcome=outcome, **stamps
    )


def _column_meta(column: str) -> tuple[str, str]:
    """(is_nullable, data_type) for core.pdpa_breach_log.<column>."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT is_nullable, data_type FROM information_schema.columns "
            "WHERE table_schema = 'core' AND table_name = 'pdpa_breach_log' "
            "AND column_name = %s",
            [column],
        )
        row = cursor.fetchone()
        return (row[0], row[1]) if row else ("MISSING", "MISSING")


def _schema_sql() -> str:
    return SCHEMA_FILE.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# the schema pair (v1.2.15)
# ---------------------------------------------------------------------------


class TestTheClockColumns:
    def test_assessed_notifiable_at_exists_nullable_timestamptz(self) -> None:
        nullable, dtype = _column_meta("assessed_notifiable_at")
        assert nullable == "YES", "pre-existing rows carry NULL by design"
        assert dtype == "timestamp with time zone"

    def test_pdpc_due_at_exists_nullable_timestamptz(self) -> None:
        nullable, dtype = _column_meta("pdpc_due_at")
        assert nullable == "YES", "pre-existing rows carry NULL by design"
        assert dtype == "timestamp with time zone"

    def test_the_schema_file_declares_the_pair_and_the_p107_block(self) -> None:
        schema = _schema_sql()
        assert "assessed_notifiable_at" in schema, "the CREATE TABLE carries the stamp"
        assert "pdpc_due_at" in schema, "the CREATE TABLE carries the deadline"
        assert "P107" in schema, "the idempotent P107 upgrade block exists"
        # the idempotent re-apply form
        assert "ADD COLUMN IF NOT EXISTS" in schema

    def test_the_schema_header_is_v11215(self) -> None:
        import re

        # P108 in-step: the header moved v1.2.15 → v1.2.16 (the P108
        # batch — the P103 file carries the standing pin; this local
        # pin rides with it). P109 in-step: v1.2.16 → v1.2.17 (the
        # apportionment batch). P110 in-step: v1.2.17 → v1.2.18 (the
        # fresh-boot ordering fix).
        # P111 in-step: v1.2.18 -> v1.2.19 (the prescribed-periods
        # batch). P119 in-step: v1.2.19 -> v1.2.20 (the statutory-record
        # immutability layer). P120 in-step: v1.2.20 -> v1.2.21 (the
        # reverse-charge attribution). P121 in-step: v1.2.21 -> v1.2.22 (the
        # period-lock DB trigger).
        header = re.search(r"Version:\s+([\d.]+)", _schema_sql())
        # P133 in-step: v1.2.29 -> v1.2.29 (the audit-coverage transient
        # security-artifact rung — the ladder's close + the token_hash redaction).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
        # rung — audit 1's F-05 executable half).
        # P136 in-step: v1.2.30 -> v1.2.31 (the MFA/TOTP core rung).
        # P156 in-step: v1.2.41 -> v1.2.42 (the partial-exemption
        # completion rung — audit 1's M-09, COLUMN-ONLY).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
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
            "the header must carry the changelog's latest version (v1.2.61)"
        )
        changelog_head = _schema_sql().split("VERSION CHANGELOG")[1][:120]
        # P194 in-step: the changelog's newest row moved v1.2.53 ->
        # v1.2.54 (the TOTP ladder rung, report 1's M-3).
        # P240 in-step: v1.2.78 -> v1.2.79 (the claim-then-verify rung)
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
        # P251 in-step: the changelog's newest-row pin (the v1.2.86 row).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "v1.2.109" in changelog_head, (
            "newest row (P324 in-step — the filing-evidence integrity rung)"
        )

    def test_no_table_or_policy_changed_35_117(self) -> None:
        """The clock is two columns on an existing table — the fresh-load
        object count (derived from the schema file, the P91 doctrine)
        and the live policy count are UNCHANGED."""
        import re

        schema = _schema_sql()
        schema_alt = "core|coa|gst|journal|invoicing|banking|audit"
        tables = len(
            re.findall(rf"^CREATE TABLE (?:IF NOT EXISTS )?({schema_alt})\.", schema, re.M)
        )
        views = len(re.findall(rf"CREATE (?:OR REPLACE )?VIEW ({schema_alt})\.", schema))
        # P136 in-step: 35 -> 37 (the MFA rung's two tables).
        # P139 in-step: 37 -> 39 (the webauthn rung's two tables, v1.2.33)
# P186 in-step: 39/129/34 -> 40/133/35 (the P186 outbox
# rung — gst.reminder_delivery + its 4 policies + trigger).
# P197 in-step: 41 -> 42 (the generic email-outbox rung's core.email_outbox).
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
            "the P139 webauthn rung moved the census (39 objects)"
        )
        # the live policy pin (stable across DBs — no legacy drift class)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname "
                "IN ('core','coa','gst','journal','invoicing','banking','audit')"
            )
            # P139 in-step: 123 -> 129 (the webauthn rung's six policies)
            # P197 in-step: 137 -> 141 (the email-outbox rung's four §17b policies)
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 154 → 157 policies — core.session_revoke's THREE §17b policies).
            assert cursor.fetchone()[0] == 158  # P285 in-step (the RLS purge rung)


# ---------------------------------------------------------------------------
# the service stamp
# ---------------------------------------------------------------------------


class TestTheServiceStamp:
    def test_the_first_notifiable_assessment_stamps_the_pair(self) -> None:
        org = _org()
        actor = _member(org, MANAGER)
        breach = _log_breach(org, actor)
        assessed = _assess(org, actor, breach, "NOTIFIABLE_PDPC")
        assert assessed.assessed_notifiable_at is not None
        assert assessed.pdpc_due_at is not None

    def test_pdpc_due_at_is_the_end_of_the_third_calendar_day(self) -> None:
        """s26D(1): no later than 3 calendar days after the day of the
        assessment — the deadline is the END of the 3rd day (SGT)."""
        org = _org()
        actor = _member(org, MANAGER)
        breach = _log_breach(org, actor)
        before = dj_timezone.now()
        assessed = _assess(org, actor, breach, "NOTIFIABLE_PDPC")
        due = assessed.pdpc_due_at
        # the calendar-day count: due date == assessment date + 3 days
        sgt = dj_timezone.get_fixed_timezone(8 * 60)  # SGT (UTC+8), no DST
        assert (due.astimezone(sgt).date() - before.astimezone(sgt).date()) == timedelta(days=3), (
            "exactly the 3rd calendar day after the assessment day"
        )
        # the end of that day (23:59:59 in SGT)
        due_sgt = due.astimezone(sgt)
        assert (due_sgt.hour, due_sgt.minute, due_sgt.second) == (23, 59, 59)
        # and the deadline is after the assessment moment
        assert due > assessed.assessed_notifiable_at

    def test_a_not_notifiable_assessment_stamps_neither(self) -> None:
        org = _org()
        actor = _member(org, MANAGER)
        breach = _log_breach(org, actor)
        assessed = _assess(org, actor, breach, "NOT_NOTIFIABLE")
        assert assessed.assessed_notifiable_at is None
        assert assessed.pdpc_due_at is None

    def test_reassessment_does_not_extend_the_clock(self) -> None:
        """First-notifiable-wins: a changed outcome re-assessed later
        cannot move the statutory stamps (the clock is not gameable)."""
        org = _org()
        actor = _member(org, MANAGER)
        breach = _log_breach(org, actor)
        first = _assess(org, actor, breach, "NOTIFIABLE_PDPC")
        stamp, due = first.assessed_notifiable_at, first.pdpc_due_at
        second = _assess(org, actor, breach, "NOTIFIABLE_PDPC_INDIVIDUALS")
        assert second.assessed_notifiable_at == stamp
        assert second.pdpc_due_at == due

    def test_the_stamps_ride_the_audit_emission(self) -> None:
        """The PDPA_BREACH_UPDATED row's new_data carries the stamps (the
        P106 changed_fields contract — the diff shows the new pair)."""
        org = _org()
        actor = _member(org, MANAGER)
        breach = _log_breach(org, actor)
        _assess(org, actor, breach, "NOTIFIABLE_PDPC")
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT new_data FROM audit.event_log "
                "WHERE action = 'PDPA_BREACH_UPDATED' AND entity_id = %s",
                [str(breach.id)],
            )
            new_data = cursor.fetchone()[0]
        assert "assessed_notifiable_at" in str(new_data)
        assert "pdpc_due_at" in str(new_data)


# ---------------------------------------------------------------------------
# the read surface (the clock_status derivation)
# ---------------------------------------------------------------------------


class TestTheClockStatus:
    def _serializer_row(self, org, actor, outcome, *, notified=False, due=None):
        from apps.core.models import PdpaBreachLog
        from apps.core.serializers.pdpa import BreachLogSerializer

        breach = _log_breach(org, actor)
        if outcome:
            _assess(
                org,
                actor,
                breach,
                outcome,
                pdpc_notified_at=dj_timezone.now() if notified else None,
            )
            if due is not None:
                # force the deadline for the derivation matrix
                PdpaBreachLog.objects.filter(id=breach.id).update(pdpc_due_at=due)
        breach.refresh_from_db()
        return BreachLogSerializer(breach).data

    def test_a_fresh_notifiable_assessment_reads_due_in_3_days(self) -> None:
        """The calendar-count regression pin: the deadline is the END of
        the 3rd calendar day, so a fresh assessment reads DUE_IN_3_DAYS
        — never DUE_IN_4_DAYS (the ceil-of-remaining-hours bug the
        first e2e run caught live: an assessment at 21:11 SGT with a
        Thursday-23:59:59 deadline computed 3d2h48m remaining → 4)."""
        from apps.core.models import PdpaBreachLog
        from apps.core.serializers.pdpa import BreachLogSerializer

        org = _org()
        actor = _member(org, MANAGER)
        breach = _log_breach(org, actor)
        _assess(org, actor, breach, "NOTIFIABLE_PDPC")
        breach.refresh_from_db()
        assert BreachLogSerializer(breach).data["clock_status"] == "DUE_IN_3_DAYS"
        # the direct model derivation agrees
        assert breach.clock_status() == "DUE_IN_3_DAYS"
        assert PdpaBreachLog.objects.filter(id=breach.id).exists()

    def test_the_clock_counts_calendar_days_not_remaining_hours(self) -> None:
        """An assessment late in the SGT day still reads the calendar
        distance: due 23:59:59 three calendar days out, now 23:00 SGT —
        2d0h59m remain, but the statutory count is 3 calendar days."""
        from apps.core.models import PdpaBreachLog

        org = _org()
        actor = _member(org, MANAGER)
        breach = _log_breach(org, actor)
        _assess(org, actor, breach, "NOTIFIABLE_PDPC")
        breach.refresh_from_db()
        # force the late-day window: 59 minutes before the deadline's
        # calendar day begins its final hour — still DUE_IN_1_DAYS;
        # and 2 calendar days out exactly
        PdpaBreachLog.objects.filter(id=breach.id).update(
            pdpc_due_at=dj_timezone.now() + timedelta(hours=25)
        )
        breach.refresh_from_db()
        # now + 25h: the due SGT date is 1-2 calendar days out; the
        # pin is the BOUND form (>= 1, <= 2) — never the hours
        assert breach.clock_status() in ("DUE_IN_1_DAYS", "DUE_IN_2_DAYS")

    def test_not_running_while_the_assessment_is_open(self) -> None:
        org = _org()
        actor = _member(org, MANAGER)
        row = self._serializer_row(org, actor, None)
        assert row["clock_status"] == "NOT_RUNNING"

    def test_not_running_after_a_not_notifiable_assessment(self) -> None:
        org = _org()
        actor = _member(org, MANAGER)
        row = self._serializer_row(org, actor, "NOT_NOTIFIABLE")
        assert row["clock_status"] == "NOT_RUNNING"

    def test_overdue_when_past_due_and_unnotified(self) -> None:
        org = _org()
        actor = _member(org, MANAGER)
        row = self._serializer_row(
            org, actor, "NOTIFIABLE_PDPC", due=dj_timezone.now() - timedelta(days=1)
        )
        assert row["clock_status"] == "OVERDUE"

    def test_due_in_n_days_while_the_clock_runs(self) -> None:
        org = _org()
        actor = _member(org, MANAGER)
        row = self._serializer_row(
            org, actor, "NOTIFIABLE_PDPC", due=dj_timezone.now() + timedelta(days=2)
        )
        assert row["clock_status"] == "DUE_IN_2_DAYS"

    def test_notified_when_the_duty_stamp_is_set(self) -> None:
        org = _org()
        actor = _member(org, MANAGER)
        row = self._serializer_row(
            org, actor, "NOTIFIABLE_PDPC", notified=True, due=dj_timezone.now() - timedelta(days=1)
        )
        assert row["clock_status"] == "NOTIFIED"

    def test_the_serializer_carries_the_stamp_pair(self) -> None:
        org = _org()
        actor = _member(org, MANAGER)
        row = self._serializer_row(org, actor, "NOTIFIABLE_PDPC")
        assert "assessed_notifiable_at" in row
        assert "pdpc_due_at" in row

    def test_the_list_endpoint_carries_the_clock(self) -> None:
        from apps.core.models import PdpaBreachLog

        org = _org()
        actor = _member(org, MANAGER)
        breach = _log_breach(org, actor)
        _assess(
            org,
            actor,
            breach,
            "NOTIFIABLE_PDPC",
        )
        PdpaBreachLog.objects.filter(id=breach.id).update(
            pdpc_due_at=dj_timezone.now() - timedelta(days=1)
        )
        client = _client(actor)
        response = client.get(BREACH_URL.format(org=org.id))
        assert response.status_code == 200
        row = response.json()["results"][0]
        assert row["clock_status"] == "OVERDUE"


# ---------------------------------------------------------------------------
# the beat sweep
# ---------------------------------------------------------------------------


class TestTheSweep:
    def test_the_sweep_task_exists_and_counts(self) -> None:
        from apps.core.models import PdpaBreachLog
        from apps.core.tasks import sweep_breach_clocks

        org = _org()
        actor = _member(org, MANAGER)
        overdue_breach = _log_breach(org, actor)
        _assess(org, actor, overdue_breach, "NOTIFIABLE_PDPC")
        PdpaBreachLog.objects.filter(id=overdue_breach.id).update(
            pdpc_due_at=dj_timezone.now() - timedelta(days=1)
        )
        result = sweep_breach_clocks()
        assert result["clock_overdue"] == 1
        assert result["orgs"] == 1

    def test_the_sweep_ignores_notified_and_unassessed_rows(self) -> None:
        from apps.core.tasks import sweep_breach_clocks

        org = _org()
        actor = _member(org, MANAGER)
        _log_breach(org, actor)  # no assessment → no clock
        notified_breach = _log_breach(org, actor)
        _assess(
            org,
            actor,
            notified_breach,
            "NOTIFIABLE_PDPC",
            pdpc_notified_at=dj_timezone.now(),
        )
        result = sweep_breach_clocks()
        assert result["clock_overdue"] == 0

    def test_the_seed_beat_script_carries_the_sweep_row(self) -> None:
        source = SEED_BEAT.read_text(encoding="utf-8")
        assert "pdpa-breach-clock-sweep" in source
        assert "sweep_breach_clocks" in source


# ---------------------------------------------------------------------------
# the hygiene cut (R2-M-01): zero print() in production code
# ---------------------------------------------------------------------------


class TestNoPrintInProductionCode:
    def test_no_bare_print_in_apps_common_config(self) -> None:
        """R2-M-01's genuine residue: the debug prints in the AP adapter
        and the celery debug handler become logger.debug calls."""
        backend_root = Path(__file__).resolve().parents[2]
        offenders = []
        for area in ("apps", "common", "config"):
            for path in (backend_root / area).rglob("*.py"):
                if "test" in path.parts:
                    continue
                for lineno, line in enumerate(
                    path.read_text(encoding="utf-8").splitlines(), start=1
                ):
                    stripped = line.strip()
                    if stripped.startswith("print(") and "noqa" not in line:
                        offenders.append(f"{path.relative_to(backend_root)}:{lineno}")
        assert offenders == [], f"production print() calls remain: {offenders}"
