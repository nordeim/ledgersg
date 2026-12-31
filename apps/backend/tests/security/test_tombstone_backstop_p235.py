"""P235 / Leg A — the tombstone-backstop family (the W3 finding; the
plan: ``docs/REMEDIATION_PLAN_2026-12-17_P235.md``).

The pre-fix posture (confirmed at source + live DB this session):
the §11e immutability trigger guards ``OLD.status IN
('FILED','AMENDED')`` only — an EXPIRED tombstone passes EVERY arm:
any UPDATE on the retired row lands (the service gates are the only
defense), and a direct DELETE erases the revision history the
retirement code's own doctrine preserves. The retirement write
itself is safe (it lands while OLD.status is still DRAFT/COMPUTED/
REVIEWED — the guard reads OLD, never NEW), the supersession stamp
never touches EXPIRED sources (its own status filter), and every
EXPIRED test fixture is an INSERT — the v1.2.76 widening is safe by
construction.

The fix: the v1.2.76 rung — the DELETE arm's guard tuple widens to
('FILED','AMENDED','EXPIRED') with the tombstone's own message, and
a new UPDATE arm refuses ``OLD.status = 'EXPIRED'`` outright (the
tombstone never mutates). The three bodies in step (the P233
convention): the §11e section, the v1.2.76 rung section, and
``scripts/apply_p235_rung.py``.
"""

from __future__ import annotations

import re
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from django.db import DatabaseError, connection
from django.utils import timezone as dj_timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
RUNG_SCRIPT = REPO / "scripts" / "apply_p235_rung.py"

_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


def _filed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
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


def _expired_f7(
    org: Organisation, source: GSTReturn
) -> tuple[GSTReturn, GSTReturn]:
    first = GSTReturnService.request_f7(
        org_id=org.id,
        return_id=source.id,
        reason="the request that will expire unfiled",
    )
    first.filing_due_date = dj_timezone.localdate() - timedelta(days=1)
    first.save(update_fields=["filing_due_date"])
    successor = GSTReturnService.request_f7(
        org_id=org.id,
        return_id=source.id,
        reason="the fresh request that retires the first",
    )
    first.refresh_from_db()
    assert first.status == "EXPIRED", "the substrate: the P232 tombstone"
    return first, successor


class TestTheTombstoneBackstopP235:
    def test_b1_the_direct_update_on_a_tombstone_is_refused(
        self,
        test_organisation: Organisation,
    ) -> None:
        """W3 — the UPDATE arm: a direct UPDATE on an EXPIRED row
        (the SQL-level-actor shape — a figure mutation the service
        gates would never see) is refused by the trigger. Pre-fix:
        the UPDATE passes (the guard tuple omits EXPIRED)."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        tombstone, _successor = _expired_f7(test_organisation, jan)
        # the box-consistent mutation (box4 = box1 + box2 + box3 kept
        # true) isolates the TRIGGER as the only possible refusal — a
        # box-inconsistent update would trip chk_box4_total FIRST and
        # the test would prove the CHECK, not the backstop (the
        # f3-tautology class, caught and closed mid-RED)
        with pytest.raises(DatabaseError, match="retired tombstone"):
            GSTReturn.objects.filter(id=tombstone.id).update(
                box1_std_rated_supplies=Decimal("1.0000"),
                box4_total_supplies=Decimal("1.0000"),
            )

    def test_b2_the_direct_delete_on_a_tombstone_is_refused(
        self,
        test_organisation: Organisation,
    ) -> None:
        """W3 — the DELETE arm: a direct DELETE on an EXPIRED row is
        refused (the tombstone preserves the revision history — the
        retirement code's own doctrine). Pre-fix: the DELETE passes
        (the guard tuple omits EXPIRED)."""
        jan = _filed_f5(test_organisation, date(2026, 2, 1), date(2026, 2, 28))
        tombstone, _successor = _expired_f7(test_organisation, jan)
        with pytest.raises(DatabaseError, match="retired tombstone"):
            GSTReturn.objects.filter(id=tombstone.id).delete()

    def test_b3_the_control_the_retirement_flow_still_lands(
        self,
        test_organisation: Organisation,
    ) -> None:
        """The retirement control (the unchanged contract): the
        ACTIVE→EXPIRED tombstone write still lands (the guard reads
        OLD — the row being retired is DRAFT/COMPUTED/REVIEWED at
        the write), and the successor mint is an INSERT (triggers of
        this family do not fire on INSERT)."""
        jan = _filed_f5(test_organisation, date(2026, 3, 1), date(2026, 3, 31))
        tombstone, successor = _expired_f7(test_organisation, jan)
        assert tombstone.status == "EXPIRED", (
            "the retirement write landed (the guard reads OLD — the "
            "pre-retirement status is not in the refused set)"
        )
        assert successor.status == "DRAFT", "the successor mint landed"
        assert successor.revision_no == 2, "the successor is revision 2"
        assert GSTReturn.objects.filter(id=tombstone.id).exists(), (
            "the tombstone row survives (never a row DELETE)"
        )

    def test_b4_the_three_trigger_bodies_stay_identical(self) -> None:
        """The P233 n5 convention, re-aimed at the v1.2.76 rung: the
        §11e body, the v1.2.76 rung section's body, and
        ``scripts/apply_p235_rung.py``'s body are code-identical
        (comment-stripped) — a drift between them would silently
        re-apply a STALE body on the next rung application. Pre-fix:
        the rung section and the script do not exist."""
        rung_text = RUNG_SCRIPT.read_text(encoding="utf-8")
        script_body = self._body(rung_text)

        schema_text = SCHEMA.read_text(encoding="utf-8")
        # the §11e canonical body: the FIRST definition
        schema_body = self._body(schema_text)

        # the three definitions: §11e (the canonical body), this rung's
        # v1.2.76 re-application, and the v1.2.109 re-application (P336 —
        # the FILED→AMENDED arm gained the P232 append-only conditions)
        starts = [
            m.start()
            for m in re.finditer(
                r"CREATE\s+OR\s+REPLACE\s+FUNCTION\s+"
                r"gst\.prevent_filed_return_mutation\s*\(",
                schema_text,
                re.IGNORECASE,
            )
        ]
        assert len(starts) == 3, (
            "the p228 definitions invariant: §11e + the rung re-applications "
            f"— got {len(starts)} definitions"
        )

        def _block_body(start: int) -> str:  # P337: _code_lines joins — the annotation was the P336 slip
            return self._code_lines(schema_text[start : schema_text.find("$$;", start)])

        # P336: §11e == the NEWEST body (the p228 invariant, also pinned in
        # test_schema_ladder_census_p228); THIS rung's twin-source doctrine is
        # its own block — the script's embedded body == the v1.2.76 section
        # (the historical body is never rewritten by a later rung)
        assert schema_body == _block_body(starts[-1]), (
            "the §11e body must stay code-identical to the NEWEST rung body "
            "(the p228 invariant)"
        )
        assert script_body == _block_body(starts[1]), (
            "the rung script's trigger body must stay code-identical to its "
            "own v1.2.76 section's body (the twin-source doctrine)"
        )

        # the v1.2.76 shape itself: the tombstone's TWO arms present
        # (the DELETE arm with the revision-history message; the
        # UPDATE arm with the terminality message — each arm carries
        # its own honest message, never a shared FILED/AMENDED copy)
        body_lines = schema_body.splitlines()
        assert any(
            "OLD.status = 'EXPIRED'" in ln and "pg_trigger_depth" in ln
            for ln in body_lines
        ), "the DELETE arm guards the tombstone (depth-gated)"
        assert any(
            ln.strip().startswith("IF OLD.status = 'EXPIRED' THEN")
            for ln in body_lines
        ), "the UPDATE arm guards the tombstone"
        assert any(
            "terminal and never mutates" in ln for ln in body_lines
        ), "the UPDATE arm's message names the terminality doctrine"
        assert any(
            "tombstone preserves the revision history" in ln
            for ln in body_lines
        ), "the DELETE arm's message names the history-preservation doctrine"

    def test_b5_the_live_db_carries_the_widened_body(self) -> None:
        """The live-probe row (the P233 convention): the rung has
        been applied to this database — ``pg_get_functiondef``
        carries the EXPIRED arms. Pre-fix: the live body guards
        FILED/AMENDED only."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_get_functiondef("
                "'gst.prevent_filed_return_mutation'::regproc)"
            )
            row = cursor.fetchone()
        assert row, "the function must exist"
        body = row[0]
        assert "OLD.status = 'EXPIRED'" in body, (
            "the tombstone's guard arms exist on this database"
        )
        assert "terminal and never mutates" in body, (
            "the UPDATE arm's terminality message is live on this database"
        )
        assert "tombstone preserves the revision history" in body, (
            "the DELETE arm's history-preservation message is live on "
            "this database"
        )

    @staticmethod
    def _body(text: str) -> str:
        match = re.search(
            r"CREATE\s+OR\s+REPLACE\s+FUNCTION\s+"
            r"gst\.prevent_filed_return_mutation\s*\(",
            text,
            re.IGNORECASE,
        )
        assert match, "the function body must exist"
        raw = text[match.start() : text.find("$$;", match.start())]
        return TestTheTombstoneBackstopP235._code_lines(raw)

    @staticmethod
    def _code_lines(block: str) -> str:
        lines = [
            ln.rstrip()
            for ln in block.splitlines()
            if ln.strip() and not ln.strip().startswith("--")
        ]
        return "\n".join(lines)
