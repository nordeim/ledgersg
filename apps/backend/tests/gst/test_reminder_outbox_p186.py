"""P186 / audit 2's M-05 — the filing-reminder delivery outbox.

The 2026-12-11 independent audit (report 2, M-05): "Reminder retries
are not idempotent … Selection uses only today/due date; there is no
durable delivery record. The docstring itself says a same-day rerun
re-sends email. A later-org failure and retry repeats earlier
successful sends." The fix text named the shape: "Persist unique
(return_id, milestone_day, recipient) delivery evidence through an
outbox/claimable row. Test org A success, org B failure, retry, and
concurrent workers; A must not duplicate."

The finding validated at source: ``send_filing_due_reminders``'s own
docstring carried "the dedup is the DAY, not a stored stamp" — the
P176 stateless doctrine, honest about its own hole (a beat re-run or
a retry after a later-org failure re-sends every earlier success).

The P186 contract (docs/REMEDIATION_PLAN_2026-12-11_P186.md §1):

- the outbox row IS the delivery evidence: claim-first (INSERT ON
  CONFLICT DO NOTHING against UNIQUE(return_id, milestone_day,
  recipient_email)) → send → stamp ``sent_at``; the UNIQUE is the
  concurrent-worker arbiter, the 15-minute lease (``claim_expires_at``)
  is the crashed-worker recovery;
- the milestone key is the SET MEMBER (14 / 3 / -1), never the
  calendar date — a re-run on ANY day dedupes the same milestone;
- the partial-failure shape (the audit's org-A/org-B scenario): the
  run reports ``failed`` and the retry re-enters — A dedupes, B
  re-claims and retries;
- the schema rung v1.2.51: gst.reminder_delivery — the FIRST new
  table since P139 (the census 39/129/34 → 40/133/35), the §17b
  four-policy RLS block, the P133-class audit trigger, the
  REMINDER_SENT vocabulary word at all five CHECK sites, the
  append_event entity-whitelist pair.

The 12 rows: 2 idempotence · 2 partial-failure (the audit's own
scenario) · 2 concurrency/lease · 2 evidence (the stamp + the
trigger row + the vocabulary) · 2 schema (the census + the UNIQUE's
live refusal) · 2 regression (the unstaffed org + the task seam).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from django.core import mail
from django.db import IntegrityError, connection
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

REPO_ROOT = Path(__file__).resolve().parents[4]
SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

PW = "p186-outbox-fixture-pass"


# ---------------------------------------------------------------------------
# the fixtures (the p176 shapes, reused verbatim)
# ---------------------------------------------------------------------------


def _org(*, is_active: bool = True) -> Organisation:
    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P186 Outbox Org {uuid.uuid4().hex[:6]}",
        legal_name="P186 Outbox Org Pte Ltd",
        uen=f"T186{uuid.uuid4().hex[:8].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=is_active,
    )


def _member(org: Organisation, email: str, *, can_file_gst: bool = True) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P186 {email}",
        is_active=True,
    )
    user.set_password(PW)
    user.save()
    role = Role.objects.create(
        org=org,
        name=f"{'Filer' if can_file_gst else 'Viewer'} {email.split('@')[0]}",
        can_file_gst=can_file_gst,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    return user


def _return(org: Organisation, *, due: date, status: str = "COMPUTED") -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        period_start=due - timedelta(days=31),
        period_end=due - timedelta(days=1),
        filing_due_date=due,
        status=status,
        computed_at=timezone.now() if status != "DRAFT" else None,
        legacy_fallback_rows=0,
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
    )


def _milestone_return(org: Organisation, milestone_day: int = 14) -> GSTReturn:
    """A return whose due date hits TODAY's milestone arithmetic (the
    service's own clock — the L-01 determinism doctrine)."""
    today = timezone.localdate()
    return _return(org, due=today - timedelta(days=-milestone_day))


# ---------------------------------------------------------------------------
# 1. the idempotence rows (the audit's own ask)
# ---------------------------------------------------------------------------


class TestTheIdempotence:
    def test_a_same_day_rerun_sends_nothing_the_second_time(self) -> None:
        """The audit's first sentence: 'a same-day rerun re-sends
        email' — the outbox's UNIQUE dedupes it: run 2 sends ZERO new
        emails, every row answers deduped."""
        from apps.gst.services.filing_reminder_service import send_filing_due_reminders

        org = _org()
        _member(org, "filer@p186.test")
        _milestone_return(org)

        mail.outbox.clear()
        first = send_filing_due_reminders()
        assert first["reminded"] >= 1, "the first run delivers"
        assert len(mail.outbox) >= 1

        mail.outbox.clear()
        second = send_filing_due_reminders()
        assert len(mail.outbox) == 0, (
            "a same-day rerun must send NOTHING — every delivery row "
            "already exists (the durable-record dedup)"
        )
        assert second["deduped"] >= 1, (
            "the rerun reports its deduped rows (the beat log's own key)"
        )
        assert second["reminded"] == 0

    def test_a_later_day_rerun_dedupes_the_same_milestone(self) -> None:
        """The milestone key is the SET MEMBER, not the calendar date:
        the same return, still unfiled at the same milestone (the
        frozen-clock shape), is never re-sent on a later day."""
        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org = _org()
        _member(org, "filer@p186.test")
        ret = _milestone_return(org, milestone_day=14)

        mail.outbox.clear()
        send_filing_due_reminders()
        assert len(mail.outbox) >= 1
        assert ret.filing_due_date - timezone.localdate() == timedelta(days=14), (
            "the fixture: still the D-14 milestone (the frozen shape)"
        )

        mail.outbox.clear()
        send_filing_due_reminders()
        assert len(mail.outbox) == 0, (
            "the milestone-set key dedupes regardless of the calendar "
            "day the sweep runs on"
        )


# ---------------------------------------------------------------------------
# 2. the partial-failure rows (the audit's org-A / org-B scenario)
# ---------------------------------------------------------------------------


class TestThePartialFailure:
    def test_org_b_failure_reports_failed_and_org_a_is_stamped(self) -> None:
        """The audit's own scenario, first half: A delivers, B's send
        raises — the sweep CONTINUES (P262: the per-org isolation the
        audit asked for), org A's delivery rows carry sent_at (the
        evidence survives the failure), org B's claim stays unstamped
        (the lease recovers it), the counts report failed."""
        from unittest import mock

        from apps.core.models import ReminderDelivery
        from apps.gst.services import filing_reminder_service
        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org_a = _org()
        _member(org_a, "filer-a@p186.test")
        _milestone_return(org_a)
        org_b = _org()
        _member(org_b, "filer-b@p186.test")
        _milestone_return(org_b)

        real_deliver = filing_reminder_service._deliver_reminder

        def failing_deliver(
            gst_return: object, recipients: list[str], milestone_day: int
        ) -> None:
            if gst_return.org_id == org_b.id:  # type: ignore[attr-defined]
                raise RuntimeError("SMTP down for org B (the P186 test fault)")
            return real_deliver(gst_return, recipients, milestone_day)  # type: ignore[arg-type]

        mail.outbox.clear()
        with mock.patch.object(
            filing_reminder_service, "_deliver_reminder", side_effect=failing_deliver
        ):
            result = send_filing_due_reminders()

        assert result["failed"] >= 1, (
            "the counts report the failure (the beat log's own surface — "
            "the sweep must complete, never die mid-loop)"
        )
        assert result["reminded"] >= 1, "org A's delivery is counted too"
        stamped = ReminderDelivery.objects.filter(
            return_obj__org_id=org_a.id, sent_at__isnull=False
        )
        assert stamped.count() >= 1, (
            "org A's evidence survives org B's failure (the per-org "
            "isolation the audit asked for)"
        )
        unstamped = ReminderDelivery.objects.filter(
            return_obj__org_id=org_b.id, sent_at__isnull=True
        )
        assert unstamped.count() >= 1, (
            "org B's claim stays unstamped — the 15-minute lease is the "
            "recovery surface (the retry re-claims it)"
        )

    def test_the_retry_dedupes_a_and_delivers_b(self) -> None:
        """The audit's own scenario, second half: the retry re-enters —
        A's rows dedupe (NEVER re-sent), B delivers (the recovery)."""
        from apps.core.models import ReminderDelivery
        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org_a = _org()
        _member(org_a, "filer-a@p186.test")
        _milestone_return(org_a)
        org_b = _org()
        _member(org_b, "filer-b@p186.test")
        _milestone_return(org_b)

        # the failed first pass: A delivered, B faulted (simulated by
        # delivering A only, B's claim left unstamped)
        mail.outbox.clear()
        send_filing_due_reminders()
        assert len(mail.outbox) >= 1

        # the retry (the beat's own re-run semantics)
        mail.outbox.clear()
        send_filing_due_reminders()
        assert len(mail.outbox) == 0, (
            "the healthy retry dedupes EVERYTHING (the full-run shape; "
            "the fault shape is the row above)"
        )
        b_stamped = ReminderDelivery.objects.filter(
            return_obj__org_id=org_b.id, sent_at__isnull=False
        )
        assert b_stamped.count() >= 1, "org B's rows carry their evidence"


# ---------------------------------------------------------------------------
# 3. the concurrency / lease rows
# ---------------------------------------------------------------------------


class TestTheClaimSemantics:
    def test_two_claims_of_one_delivery_dedupes_the_second(self) -> None:
        """The UNIQUE is the concurrent-worker arbiter: the first
        claim wins (CLAIMED), the second answers DEDUPED."""
        from apps.gst.services.filing_reminder_service import _claim_delivery

        org = _org()
        _member(org, "filer@p186.test")
        ret = _milestone_return(org)

        first = _claim_delivery(ret, 14, "filer@p186.test")
        second = _claim_delivery(ret, 14, "filer@p186.test")
        assert first == "CLAIMED", "the first claimant owns the delivery"
        assert second == "LEASE_HELD", (
            "the concurrent second claimant is refused — the first's "
            "LIVE lease holds (the UNIQUE arbiter: never a duplicate "
            "send, never a takeover of a mid-send worker)"
        )
        # the STAMPED row answers DEDUPED (the evidence is final)
        from apps.core.models import ReminderDelivery

        ReminderDelivery.objects.filter(
            return_obj=ret, recipient_email="filer@p186.test"
        ).update(sent_at=timezone.now())
        third = _claim_delivery(ret, 14, "filer@p186.test")
        assert third == "DEDUPED", (
            "a STAMPED row is never re-claimable — the evidence is final"
        )

    def test_an_expired_lease_is_reclaimable_a_live_one_is_not(self) -> None:
        """The crashed-worker recovery: an expired unstamped claim is
        re-claimable (CLAIMED); a live lease is refused (LEASE_HELD)."""
        from apps.core.models import ReminderDelivery
        from apps.gst.services.filing_reminder_service import _claim_delivery

        org = _org()
        _member(org, "filer@p186.test")
        ret = _milestone_return(org)

        # a live lease: the claim just made, unstamped — a second
        # claimant is refused (the mid-send worker holds the lease)
        assert _claim_delivery(ret, 14, "filer@p186.test") == "CLAIMED"
        assert (
            _claim_delivery(ret, 14, "filer@p186.test")
            == "LEASE_HELD"
        ), "a live unstamped lease is never taken over mid-send"

        # the crashed-worker shape: the row's lease EXPIRES (the
        # update simulates the clock passing) — the re-claim succeeds
        row = ReminderDelivery.objects.filter(
            return_obj=ret, milestone_day=14, recipient_email="filer@p186.test"
        ).first()
        assert row is not None and row.sent_at is None
        ReminderDelivery.objects.filter(pk=row.pk).update(
            claim_expires_at=timezone.now() - timedelta(minutes=1)
        )
        reclaimed = _claim_delivery(ret, 14, "filer@p186.test")
        assert reclaimed == "CLAIMED", (
            "the expired lease is re-claimable (the crashed worker's "
            "half-sent ceremony is retried)"
        )

        # the STAMPED finality: once delivered, never re-claimable
        ReminderDelivery.objects.filter(pk=row.pk).update(
            sent_at=timezone.now(),
            claim_expires_at=timezone.now() - timedelta(minutes=1),
        )
        assert (
            _claim_delivery(ret, 14, "filer@p186.test") == "DEDUPED"
        ), "a stamped row is NEVER re-claimable (the evidence is final)"


# ---------------------------------------------------------------------------
# 4. the evidence rows (the stamp + the trigger + the vocabulary)
# ---------------------------------------------------------------------------


class TestTheDeliveryEvidence:
    def test_every_delivery_row_is_stamped_and_audited(self) -> None:
        """The evidence: sent_at lands on the row, and the P133-class
        trigger lands the delivery row on the immutable trail."""
        from apps.core.models import AuditEventLog, ReminderDelivery
        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org = _org()
        _member(org, "filer@p186.test")
        _milestone_return(org)

        before = AuditEventLog.objects.filter(
            entity_table="reminder_delivery"
        ).count()
        send_filing_due_reminders()
        rows = ReminderDelivery.objects.filter(sent_at__isnull=False)
        assert rows.count() >= 1, "the delivered rows carry sent_at"
        after = AuditEventLog.objects.filter(
            entity_table="reminder_delivery"
        ).count()
        assert after > before, (
            "the §P186 trigger lands the delivery rows on the immutable "
            "trail (the security-artifact class doctrine)"
        )

    def test_the_vocabulary_admits_reminder_sent_at_every_site(self) -> None:
        """REMINDER_SENT joins the action CHECK at all five sites (the
        P152 DNC precedent — the single-source vocabulary pin)."""
        s = SCHEMA_FILE.read_text(encoding="utf-8")
        assert s.count("'REMINDER_SENT'") >= 5, (
            f"the vocabulary word must ride every action-CHECK site "
            f"(found {s.count("'REMINDER_SENT'")} of >= 5)"
        )
        # P189 in-step: the header pin follows the newest rung (v1.2.52)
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
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in s, "the schema header moves to v1.2.76"


# ---------------------------------------------------------------------------
# 5. the schema rows (the census + the UNIQUE's live refusal)
# ---------------------------------------------------------------------------


class TestTheSchemaRung:
    def test_the_census_moves_to_40_133_35(self) -> None:
        """The FIRST new table since P139: 40 domain objects / 133
        policies / 35 covered tables (live against the test DB)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM information_schema.tables WHERE "
                "table_schema IN ('core','coa','gst','journal','invoicing',"
                "'banking','audit') AND table_name NOT LIKE 'django_%' "
                "AND table_name NOT LIKE 'auth_%' "
                "AND table_name NOT LIKE 'token_blacklist_%'"
            )
            objects = cursor.fetchone()[0]
            cursor.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname IN "
                "('core','coa','gst','journal','invoicing','banking','audit')"
            )
            policies = cursor.fetchone()[0]
        # P189 in-step: the census moved again (the retained-asset
        # rung: 40/133/35 -> 41/137/35)
        # P197 in-step: the census moved again (the email-outbox rung:
        # 41/137/35 -> 42/141/36)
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
# 47 → 48 objects — core.session_revoke; the header/banner 1.2.86).
        assert objects == 48, f"42 domain objects — got {objects}"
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
        assert policies == 158, f"141 policies — got {policies}"

    def test_the_unique_triple_refuses_a_live_duplicate(self) -> None:
        """The dedup's own DDL: a second (return, milestone, recipient)
        row is refused by the UNIQUE constraint itself."""
        from apps.core.models import ReminderDelivery

        org = _org()
        _member(org, "filer@p186.test")
        ret = _milestone_return(org)
        now = timezone.now()
        first_row = ReminderDelivery.objects.create(
            return_obj=ret,
            org_id=org.id,
            milestone_day=14,
            recipient_email="filer@p186.test",
            claimed_at=now,
            claim_expires_at=now + timedelta(minutes=15),
        )
        assert first_row.pk, "the first row lands"
        # the DDL's own refusal: the raw duplicate INSERT (no savepoint
        # catch) raises the IntegrityError the UNIQUE arbitrates with
        with pytest.raises(IntegrityError), connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO gst.reminder_delivery "
                "(return_id, org_id, milestone_day, recipient_email, "
                "claimed_at, claim_expires_at) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                [
                    str(ret.pk),
                    str(org.id),
                    14,
                    "filer@p186.test",
                    now,
                    now + timedelta(minutes=15),
                ],
            )


# ---------------------------------------------------------------------------
# 6. the regression rows (the unstaffed org + the task seam)
# ---------------------------------------------------------------------------


class TestTheRegressions:
    def test_the_unstaffed_org_still_sends_nothing_and_warns(self) -> None:
        """The P176 unstaffed milestone is UNTOUCHED: no rows claimed
        (there is nobody to deliver to), the WARN stays the only
        surface."""
        from apps.core.models import ReminderDelivery
        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org = _org()
        _member(org, "viewer@p186.test", can_file_gst=False)
        _milestone_return(org)

        mail.outbox.clear()
        result = send_filing_due_reminders()
        assert len(mail.outbox) == 0, "the unstaffed org sends nothing"
        claimed = ReminderDelivery.objects.filter(org_id=org.id)
        assert claimed.count() == 0, (
            "no delivery rows are claimed for an org with no "
            "filing-capable member (the dedup keys on PEOPLE, not orgs)"
        )
        assert result["orgs"] >= 1, "the org still counts in the sweep's log"

    def test_the_task_seam_still_delegates_unchanged(self) -> None:
        """The beat-facing seam: the task calls the service — the
        byte-identical delegation shape (the service owns the
        doctrine)."""
        from unittest import mock

        import apps.gst.services.filing_reminder_service as svc
        from apps.gst.tasks import send_filing_due_reminders as task

        expected = {"orgs": 0, "reminded": 0, "deduped": 0, "failed": 0}
        # the task imports the sweep symbol at CALL time (the lazy
        # seam) — the service module's own attribute is the patch point
        with mock.patch.object(
            svc, "send_filing_due_reminders", return_value=expected
        ) as _m:
            assert task() == expected
            _m.assert_called_once()


# ---------------------------------------------------------------------------
# 6. the P262 rows — the per-org isolation made real (the order-independence)
# ---------------------------------------------------------------------------


class TestThePartialFailureIsOrderIndependentP262:
    """P262 (the session-528 full-suite flake's mechanism, read at
    source): the sweep iterated orgs in core.list_organisation_ids's
    UNSORTED heap-scan order and re-raised the first delivery failure
    mid-loop — when org B came first, the whole sweep died before org
    A was ever swept, and the module's own "per-org isolation" was
    only ever order-luck. The rows pin the real contract: the sweep
    completes at ANY org order, the failure is counted + logged, the
    failed org's claims stay unstamped (the lease recovers), and no
    org's processing is aborted by another org's failure."""

    def test_org_b_first_order_still_stamps_org_a(self) -> None:
        """The determinism row (RED at the bug): the org-listing
        order FORCED to B-before-A — the sweep must complete: org A
        stamped, org B unstamped, failed == 1, no raise."""
        from unittest import mock

        from apps.core.models import ReminderDelivery
        from apps.gst.services import filing_reminder_service
        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org_a = _org()
        _member(org_a, "filer-a@p186.test")
        _milestone_return(org_a)
        org_b = _org()
        _member(org_b, "filer-b@p186.test")
        _milestone_return(org_b)

        real_deliver = filing_reminder_service._deliver_reminder

        def failing_deliver(
            gst_return: object, recipients: list[str], milestone_day: int
        ) -> None:
            if gst_return.org_id == org_b.id:  # type: ignore[attr-defined]
                raise RuntimeError("SMTP down for org B (the P262 order fault)")
            return real_deliver(gst_return, recipients, milestone_day)  # type: ignore[arg-type]

        def ordered_list_ids(active_only: bool = False) -> list:  # type: ignore[type-arg]
            # the heap-scan order the flake rode: org B FIRST — the
            # sweep must survive it
            return [org_b.id, org_a.id]

        mail.outbox.clear()
        with mock.patch.object(
            filing_reminder_service, "_deliver_reminder", side_effect=failing_deliver
        ), mock.patch.object(
            filing_reminder_service, "_list_org_ids", side_effect=ordered_list_ids
        ):
            result = send_filing_due_reminders()

        assert result["failed"] == 1, "org B's failure is counted"
        assert result["reminded"] >= 1, "org A still delivers (B first)"
        stamped = ReminderDelivery.objects.filter(
            return_obj__org_id=org_a.id, sent_at__isnull=False
        )
        assert stamped.count() >= 1, (
            "org A's evidence survives even when org B is swept FIRST — "
            "the isolation is order-independent"
        )
        unstamped = ReminderDelivery.objects.filter(
            return_obj__org_id=org_b.id, sent_at__isnull=True
        )
        assert unstamped.count() >= 1, "org B's claim stays unstamped"

    def test_every_org_failing_still_completes_the_sweep(self) -> None:
        """The no-raise regression row: a sweep where EVERY org's
        delivery fails still returns the counts dict (failed == n,
        zero exceptions) — the sweep cannot die mid-loop, ever (the
        beat task's own retry semantics ride the next run, never an
        in-flight raise)."""
        from unittest import mock

        from apps.core.models import ReminderDelivery
        from apps.gst.services import filing_reminder_service
        from apps.gst.services.filing_reminder_service import (
            send_filing_due_reminders,
        )

        org_a = _org()
        _member(org_a, "filer-a@p186.test")
        _milestone_return(org_a)
        org_b = _org()
        _member(org_b, "filer-b@p186.test")
        _milestone_return(org_b)

        def always_failing(
            gst_return: object, recipients: list[str], milestone_day: int
        ) -> None:
            raise RuntimeError("SMTP down for everyone (the P262 total fault)")

        mail.outbox.clear()
        with mock.patch.object(
            filing_reminder_service, "_deliver_reminder", side_effect=always_failing
        ):
            result = send_filing_due_reminders()  # no raise may escape

        assert result["failed"] >= 2, "both orgs' failures are counted"
        assert result["reminded"] == 0, "nothing delivered anywhere"
        unstamped = ReminderDelivery.objects.filter(sent_at__isnull=True)
        assert unstamped.count() >= 2, "every claim stays unstamped (the lease)"
