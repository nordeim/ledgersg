"""P233 / Leg A — the F8 segment/race/lock/trigger family (the
fresh-eyes audit's Low set; the plan:
``docs/REMEDIATION_PLAN_2026-12-16_P233.md``).

The pre-fix posture (confirmed at source this session):

- **The degenerate same-day segment (Z2):** the empty-segment clamp
  fires only on ``segment_start > dereg`` (strict); a same-day
  registration (``gst_reg_date == gst_dereg_date``) or a last filed
  F5 ending ``dereg − 1 day`` derives ``segment_start == dereg`` →
  the insert hits ``chk_return_dates`` → ``IntegrityError`` → 500.
  The rederive seam (``_rederive_f8_segment_if_stale``) carries the
  same off-by-one: an F5 filed through ``dereg − 1`` under a live F8
  saves ``(dereg, dereg)`` → the F5's OWN filing transaction 500s.
- **The idempotence race (Z3):** the filter-then-create is not
  serialized; a concurrent double-POST → one 201, one 500 (the
  partial unique is the backstop — no corruption, a transient 500).
- **The staleness TOCTOU (Z4):** ``_get_f8_for_declaration`` is a
  plain read; a declaration committed between the read and the
  asset insert is never voided.
- **The trigger's LIKE prefix (Z6):** a ``%``/``_`` inside
  OLD.notes acts as a wildcard — a REWRITE of the historical region
  passes the v1.2.74 ``LIKE`` prefix test (the JSONB containment
  half is sound).

The fix this wave: the typed ``f8_degenerate_segment`` refusal (the
create seam) + the ``>=`` clamp (the rederive seam) + the
IntegrityError catch-and-re-read (the race) + the
``select_for_update`` lock (the TOCTOU) + the literal-prefix rung
(schema v1.2.75, all three bodies).
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any, cast
from unittest import mock

import pytest
from django.db import transaction
from django.utils import timezone as dj_timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

SERVICE_SOURCE = (
    Path(__file__).resolve().parents[2] / "apps" / "gst" / "services" / "return_service.py"
)

# the fixture figures (the p231/p232 shape): satisfy the derived-box
# CHECKs at FILED — box4 = box1+2+3, box8 = box6-box7, box18 = box8,
# box20 = 18+19
_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


def _filed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
    """A FILED F5 (direct ORM — the generation/filing path is not
    under test; the period row is the substrate)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=28),
        status="FILED",
        filing_declaration={"amendments": []},
        **_FILED_BOXES,
    )


def _dereg(org: Organisation, reg: date, dereg: date) -> None:
    """The deregistration-ready posture: both statutory dates set
    (the P217 GST-critical columns)."""
    org.gst_reg_date = reg
    org.gst_dereg_date = dereg
    org.save(update_fields=["gst_reg_date", "gst_dereg_date"])


class TestF8SegmentRefusalP233:
    def test_f1_the_same_day_registration_is_refused_typed(
        self, test_organisation: Organisation
    ) -> None:
        """THE degenerate contract: ``gst_reg_date == gst_dereg_date``
        (no filed F5) → the typed ``f8_degenerate_segment`` refusal —
        a one-day registration cannot form a prescribed accounting
        period (``chk_return_dates`` requires start < end). Pre-fix:
        the raw ``IntegrityError`` 500s."""
        _dereg(test_organisation, date(2026, 6, 30), date(2026, 6, 30))
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert getattr(raised.value, "code", None) == "f8_degenerate_segment"

    def test_f2_the_one_day_remainder_is_refused_typed(
        self, test_organisation: Organisation
    ) -> None:
        """The second degenerate shape: a FILED F5 ending
        ``dereg − 1 day`` leaves a one-day final segment — the same
        typed refusal (the operator's remedy: the dates, or the F5's
        correction). Pre-fix: the 500."""
        _dereg(test_organisation, date(2026, 1, 1), date(2026, 6, 30))
        _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 6, 29))
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert getattr(raised.value, "code", None) == "f8_degenerate_segment"

    def test_f3_the_control_the_normal_segment_still_creates(
        self, test_organisation: Organisation
    ) -> None:
        """The honest scope: the normal segment (reg < dereg, no
        F5) → a DRAFT F8 with the derived bounds (the P232
        contract, unchanged)."""
        _dereg(test_organisation, date(2026, 1, 1), date(2026, 6, 30))
        normal = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert normal.return_type == "F8"
        assert normal.period_start == date(2026, 1, 1)
        assert normal.period_end == date(2026, 6, 30)
        assert normal.status == "DRAFT"

    def test_f3b_the_control_the_empty_tail_clamp_still_holds(
        self, test_organisation: Organisation
    ) -> None:
        """The P195 doctrine, unchanged: a FILED F5 ending ON the
        dereg date (the empty tail) → the final period reuses the
        FILED period's own bounds (its own test row — the
        idempotence filter returns any pre-existing F8 first, so
        the clamp case needs the virgin org)."""
        _dereg(test_organisation, date(2026, 1, 1), date(2026, 6, 30))
        _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 6, 30))
        tail = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert tail.return_type == "F8"
        assert tail.period_start == date(2026, 1, 1), (
            "the empty-tail clamp reuses the FILED period's own start"
        )
        assert tail.period_end == date(2026, 6, 30)


class TestF8IdempotenceRaceP233:
    def test_f4_the_lost_race_returns_the_winner(self, test_organisation: Organisation) -> None:
        """The concurrent-world idempotence: the filter goes stale
        (the other transaction's row not yet visible — simulated by
        a one-shot stale filter), the create hits the partial
        unique, and the service CATCHES the violation, re-reads, and
        returns the EXISTING F8 — never a 500. Pre-fix: the raw
        ``IntegrityError`` propagates."""
        _dereg(test_organisation, date(2026, 1, 1), date(2026, 6, 30))
        # the winner's row (committed by "the other transaction")
        winner = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F8",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 6, 30),
            filing_due_date=date(2026, 7, 30),
            status="DRAFT",
        )
        real_filter = GSTReturn.objects.filter
        stale_state = {"used": False}

        def _stale_once(*args: Any, **kwargs: Any) -> Any:
            """The lost race: the idempotence read misses the
            winner's uncommitted row exactly once; every later read
            (the re-read) sees the truth."""
            if kwargs.get("return_type") == "F8" and not stale_state["used"]:
                stale_state["used"] = True
                return real_filter(
                    org_id=kwargs.get("org_id"),
                    return_type="F8",
                    period_end=date(1999, 1, 1),  # the stale miss
                )
            return real_filter(*args, **kwargs)

        with mock.patch.object(GSTReturn.objects, "filter", new=_stale_once):
            result = GSTReturnService.create_f8_final(org_id=test_organisation.id)
        assert result.id == winner.id, (
            "the lost race answers with the winner's F8 (the 201 the route returns — never the 500)"
        )


class TestF8DeclarationLockP233:
    def test_f5_the_declaration_gate_locks_the_row(self) -> None:
        """The TOCTOU closure (the p18 source-level doctrine): the
        shared declaration/schedule gate reads the F8 under
        ``select_for_update`` — the void decision reads a LOCKED row
        (the ``file_return`` lock's own doctrine, one seam up).
        Pre-fix: the plain read."""
        source = SERVICE_SOURCE.read_text(encoding="utf-8")
        body = re.search(
            r"def _get_f8_for_declaration\(.*?\n(.*?)\n    @staticmethod",
            source,
            re.DOTALL,
        )
        assert body, "the shared declaration gate must exist at source"
        assert "select_for_update" in body.group(1), (
            "the declaration/schedule gate must lock the F8 row — "
            "the staleness-closure void decision reads a LOCKED row"
        )


class TestTriggerLiteralPrefixP233:
    """The v1.2.75 rung's DB-level contract: the AMENDED-row evidence
    append's notes prefix test is LITERAL (a wildcard-bearing
    historical region cannot be rewritten through the LIKE escape),
    while the sanctioned shapes (the pure suffix append; the NULL
    introduction — the service stamp's own zero-notes shape) pass."""

    def _amended(self, org: Organisation, notes: str | None) -> GSTReturn:
        # the DB column is nullable (the managed=False divergence:
        # the model declares a str field); the cast documents it for
        # mypy
        return GSTReturn.objects.create(
            org=org,
            return_type="F7",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="AMENDED",
            notes=cast("str", notes),
            filing_declaration=None,
        )

    def test_f6_the_wildcard_rewrite_is_refused(self, test_organisation: Organisation) -> None:
        """OLD.notes carries a ``%`` (the operator override text that
        lands in notes at filing); a REWRITE of the wildcard region —
        ``'Filed; override 100% of box 1'`` → ``'Filed; override
        100FORGED TEXT of box 1'`` — passes the v1.2.74 LIKE (the
        pattern's own ``%`` swallows the forged text and the literal
        tail still matches) but must be REFUSED by the v1.2.75
        literal prefix. Pre-fix: the rewrite lands."""
        row = self._amended(test_organisation, "Filed; override 100% of box 1")
        with pytest.raises(Exception, match="statutory record"), transaction.atomic():
            GSTReturn.objects.filter(id=row.id).update(
                notes="Filed; override 100FORGED TEXT of box 1"
            )

    def test_f6b_the_pure_suffix_append_still_passes(self, test_organisation: Organisation) -> None:
        """The control: the SERVICE's own shape — the notes grown by
        a suffix (the supersession stamp) — passes whatever wildcard
        characters the historical region carries."""
        row = self._amended(test_organisation, "Filed; override 100% of box 1")
        stamp = dj_timezone.now().strftime("%Y-%m-%d %H:%M")
        GSTReturn.objects.filter(id=row.id).update(
            notes=(
                "Filed; override 100% of box 1\n"
                f"[{stamp}] Amendment: superseded by the F7 revision 2"
            )
        )
        row.refresh_from_db()
        assert row.notes is not None and "superseded" in row.notes

    def test_f7_the_null_introduction_stays_sanctioned(
        self, test_organisation: Organisation
    ) -> None:
        """The service stamp's own zero-notes shape: OLD.notes NULL →
        NEW.notes the fresh evidence line — the zero-length prefix
        argument (an explicit sanction, no longer a ``'%'`` pattern
        accident). GREEN before and after the rung."""
        row = self._amended(test_organisation, None)
        stamp = dj_timezone.now().strftime("%Y-%m-%d %H:%M")
        GSTReturn.objects.filter(id=row.id).update(
            notes=(
                f"[{stamp}] Amendment: superseded by the F7 revision 1 "
                "— its revised figures replace this filing."
            )
        )
        row.refresh_from_db()
        assert row.notes is not None and "superseded" in row.notes

    def test_f7b_the_schema_source_carries_the_literal_prefix(
        self,
    ) -> None:
        """The p18 source-level pin: all three trigger bodies (the
        §11e section + the v1.2.75 rung) carry the literal prefix
        test, and the LIKE form is gone from the evidence-append
        clause. Pre-fix: RED (the LIKE form)."""
        schema = (Path(__file__).resolve().parents[2] / "database_schema.sql").read_text(
            encoding="utf-8"
        )
        literal = (
            "left(NEW.notes, length(COALESCE(OLD.notes, '')))\n"
            "               IS NOT DISTINCT FROM COALESCE(OLD.notes, '')"
        )
        assert schema.count(literal) >= 2, (
            "the §11e section AND the rung section both carry the "
            "literal prefix test (the apply script mirrors the rung)"
        )
        # the LIKE escape is gone from the evidence-append clause
        like_form = re.search(
            r"NEW\.notes LIKE \(COALESCE\(OLD\.notes, ''\) \|",
            schema,
        )
        assert like_form is None, "the LIKE prefix test (the wildcard escape) is retired"
