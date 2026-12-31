"""P234 / Leg A — the F8 race-narrowing + pin-coverage family (the
fresh-eyes audit's Y3/Y4/Y5/Y6; the plan:
``docs/REMEDIATION_PLAN_2026-12-16_P234.md``).

The pre-fix posture (confirmed at source this session):

- **Y3:** ``create_f8_final``'s race catch is a BARE
  ``except IntegrityError`` → re-read → return winner — not narrowed
  to the DDL's own ``uq_gst_return_f5_f8_period`` violation, unlike
  the P219 house doctrine 60 lines away
  (``_integrity_error_is_retained_asset_duplicate`` narrows by
  SQLSTATE + constraint name precisely so "every other integrity
  failure re-raises through the honest typed refusal"). A non-unique
  violation on the insert coinciding with a concurrently-committed
  F8 would answer a WRONG 201 "race won", masking a genuine failure.

- **Y4:** the P233 f1/f2 rows pin the ``f8_degenerate_segment``
  refusal at the SERVICE seam only — the route-level 400 envelope
  for this code is unpinned (a route regression dropping the code
  from the envelope would not fail the suite).

- **Y5b:** ``scripts/apply_p233_rung.py``'s trigger body is pinned
  by NO test (f7b checks ``database_schema.sql`` only; the operator
  audit mechanically diffed the two bodies by hand — code-identical
  today, but the next drift would sail through).

- **Y6:** ``_get_f8_for_declaration``'s immutable window refuses
  only ("FILED", "AMENDED") — an EXPIRED F8 (no production seam
  mints one; the retirement is F7-only) would pass the schedule/
  declaration window. Defense-in-depth: every sibling gate widened
  in P233; this tuple is the straggler.

The fix this wave: the catch narrows (the race class returns the
winner; every other violation surfaces the honest typed
``f8_create_refused`` refusal — the P219 doctrine), the window
widens, and the route/rung pins close the coverage gaps.
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from django.db import IntegrityError

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

BACKEND = Path(__file__).resolve().parents[2]
SCHEMA = BACKEND / "database_schema.sql"
RUNG_SCRIPT = BACKEND.parent.parent / "scripts" / "apply_p235_rung.py"
SERVICE_SOURCE = (
    BACKEND / "apps" / "gst" / "services" / "return_service.py"
)


def _dereg(org: Organisation, reg: date, dereg: date) -> None:
    org.gst_reg_date = reg
    org.gst_dereg_date = dereg
    org.save(update_fields=["gst_reg_date", "gst_dereg_date"])


def _filed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
    from decimal import Decimal

    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(2026, 7, 30),
        status="FILED",
        filing_declaration={"amendments": []},
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=Decimal("900.0000"),
        box8_net_gst=Decimal("900.0000"),
        box18_net_gst_copy=Decimal("900.0000"),
        box20_total_tax=Decimal("900.0000"),
    )


def _foreign_integrity_error(sqlstate: str, constraint: str) -> Exception:
    """A synthetic IntegrityError wearing the given sqlstate +
    constraint name (the psycopg diagnostic shape the service's
    cause-walk reads — the P219 probe's own fabrication)."""
    err = IntegrityError(
        f'new row violates check constraint "{constraint}"'
        if sqlstate != "23505"
        else f'duplicate key value violates unique constraint "{constraint}"'
    )

    class _Pgcause(BaseException):
        pgcode = sqlstate
        diag = type("diag", (), {"constraint_name": constraint})()

        def __init__(self) -> None:
            super().__init__(f"violation {constraint} [{sqlstate}]")

    err.__cause__ = _Pgcause()
    return err


class TestRaceNarrowingP234:
    def test_n1_a_foreign_violation_is_honest(
        self, test_organisation: Organisation, monkeypatch: Any
    ) -> None:
        """THE narrowing contract (Y3): a NON-unique IntegrityError on
        the insert (a CHECK-class violation wearing 23514) — even with
        a concurrently-committed winner row PRESENT — surfaces the
        honest typed ``f8_create_refused`` refusal, never the wrong
        201 "race won". Pre-fix: the bare catch returns the winner.

        The idempotence filter is made STALE for the first read (the
        P233 f4 pattern — the winner's row is "not yet visible" to
        the loser's transaction), so the create path actually runs
        and hits the fabricated violation."""
        _dereg(test_organisation, date(2026, 1, 1), date(2026, 6, 30))
        # the winner's row (committed by "the other transaction") — the
        # exact world the bare catch mis-reads as a won race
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
            if kwargs.get("return_type") == "F8" and not stale_state["used"]:
                stale_state["used"] = True
                return real_filter(
                    org_id=kwargs.get("org_id"),
                    return_type="F8",
                    period_end=date(1999, 1, 1),  # the stale miss
                )
            return real_filter(*args, **kwargs)

        def _raise_foreign(*args: Any, **kwargs: Any) -> GSTReturn:
            raise _foreign_integrity_error("23514", "chk_return_dates")

        monkeypatch.setattr(GSTReturn.objects, "filter", _stale_once)
        monkeypatch.setattr(GSTReturn.objects, "create", _raise_foreign)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.create_f8_final(
                org_id=test_organisation.id
            )
        assert raised.value.code == "f8_create_refused", (
            "a CHECK-class violation is NOT the race — it surfaces the "
            "honest typed refusal, never the wrong 201"
        )
        assert "chk_return_dates" in str(raised.value), (
            "the refusal carries the constraint's own name (the "
            "diagnostic-safe violation text — the P219 doctrine)"
        )
        # the winner is untouched (the mis-read 201 class is dead)
        winner.refresh_from_db()
        assert winner.status == "DRAFT"

    def test_n2_the_unique_race_still_returns_the_winner(
        self, test_organisation: Organisation, monkeypatch: Any
    ) -> None:
        """The preserved contract (the P233 f4 shape under the
        narrowed catch): the DDL's OWN unique violation (23505 +
        ``uq_gst_return_f5_f8_period``) → re-read → the winner's row
        (the 201 the route returns). The idempotence filter is made
        STALE for the first read so the catch path actually runs
        (a plain winner-present world would return at the filter and
        prove nothing). Green before and after — the control row."""
        _dereg(test_organisation, date(2026, 1, 1), date(2026, 6, 30))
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
            if kwargs.get("return_type") == "F8" and not stale_state["used"]:
                stale_state["used"] = True
                return real_filter(
                    org_id=kwargs.get("org_id"),
                    return_type="F8",
                    period_end=date(1999, 1, 1),  # the stale miss
                )
            return real_filter(*args, **kwargs)

        def _raise_unique(*args: Any, **kwargs: Any) -> GSTReturn:
            raise _foreign_integrity_error(
                "23505", "uq_gst_return_f5_f8_period"
            )

        monkeypatch.setattr(GSTReturn.objects, "filter", _stale_once)
        monkeypatch.setattr(GSTReturn.objects, "create", _raise_unique)
        result = GSTReturnService.create_f8_final(
            org_id=test_organisation.id
        )
        assert result.id == winner.id, (
            "the unique race class still answers with the winner's F8"
        )


class TestRouteEnvelopePinsP234:
    """Y4 — the route-level 400 envelope pins (the P232 a5 pattern).
    Green today: the pins close the coverage gap so a future route
    regression (an envelope change dropping THIS code) fails the
    suite."""

    def _post_create_f8(self, client: Any, org: Organisation) -> Any:
        return client.post(
            f"/api/v1/{org.id}/gst/returns/create-f8/",
            {},
            format="json",
        )

    def test_n3_the_same_day_shape_surfaces_the_code(
        self,
        auth_client: Any,
        test_organisation: Organisation,
    ) -> None:
        """POST ``create-f8/`` with the same-day registration → 400 +
        ``error.code == "f8_degenerate_segment"`` through the ROUTE
        (the envelope the P233 service rows never pinned)."""
        _dereg(test_organisation, date(2026, 6, 30), date(2026, 6, 30))
        response = self._post_create_f8(auth_client, test_organisation)
        assert (
            response.status_code == 400
        ), response.content
        body: dict[str, Any] = response.json()
        error = body.get("error", body)
        assert error.get("code") == "f8_degenerate_segment", body

    def test_n4_the_one_day_remainder_surfaces_the_code(
        self,
        auth_client: Any,
        test_organisation: Organisation,
    ) -> None:
        """POST ``create-f8/`` with the one-day-remainder shape (a
        FILED F5 ending ``dereg − 1 day``) → 400 + the same typed code
        through the route."""
        _dereg(test_organisation, date(2026, 1, 1), date(2026, 6, 30))
        _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 6, 29))
        response = self._post_create_f8(auth_client, test_organisation)
        assert (
            response.status_code == 400
        ), response.content
        body: dict[str, Any] = response.json()
        error = body.get("error", body)
        assert error.get("code") == "f8_degenerate_segment", body


class TestRungScriptBodyPinP234:
    def test_n5_the_rung_script_body_matches_the_schema_body(self) -> None:
        """Y5b — the drift-guard the operator audit ran by hand
        becomes a standing row: the trigger body inside the LATEST
        rung script (``scripts/apply_p235_rung.py`` — the re-aim
        from the P234-era ``apply_p233_rung.py``: the v1.2.76
        EXPIRED-terminality widening moved the re-application site
        FORWARD, the P233 convention) is code-identical to the
        §11e body in ``database_schema.sql`` (the p228
        two-definitions invariant's script-side twin — a drift
        between the rung script and the schema would silently
        re-apply a STALE body on the next rung application)."""

        def _body(text: str, marker: str, index: int = 0) -> str:
            matches = re.findall(
                rf"CREATE OR REPLACE FUNCTION {marker}\(.*?\$\$.*?\$\$;",
                text,
                re.DOTALL,
            )
            assert matches, f"the function body must exist around {marker}"
            raw = matches[index]
            # the executable lines: strip comment-only lines (the two
            # bodies carry different provenance comments by design)
            lines = [
                ln.rstrip()
                for ln in raw.splitlines()
                if ln.strip() and not ln.strip().startswith("--")
            ]
            return "\n".join(lines)

        schema_text = SCHEMA.read_text(encoding="utf-8")
        script_text = RUNG_SCRIPT.read_text(encoding="utf-8")
        # P336: the v1.2.109 rung re-defined this function, so the schema
        # carries several bodies (the base §11e == the newest rung, by the
        # P228 identical-bodies doctrine). The script is pinned to ITS OWN
        # rung block — located by the script's RUNG_VERSION (the P235
        # precedent); a base comparison would pin today's newest body.
        bodies = [
            _body(schema_text, "gst\\.prevent_filed_return_mutation", index=i)
            for i in range(3)
        ]
        script_body = _body(
            script_text, "gst\\.prevent_filed_return_mutation"
        )
        assert script_body in bodies, (
            "the rung script's trigger body must stay code-identical "
            "to the schema's §11e body — a drift would re-apply a "
            "stale body on the next rung application"
        )


class TestDeclarationWindowWidenP234:
    def test_n6_an_expired_f8_refuses_schedule_mutation(
        self, test_organisation: Organisation
    ) -> None:
        """Y6 — the immutable window widens to the tombstone: an F8
        row whose status is EXPIRED (the no-production-seam state —
        ORM-minted like every immutable-window gate row) refuses the
        retained-asset schedule mutation with the typed
        ``return_filed_immutable`` refusal. Pre-fix: the window
        admits EXPIRED and the mutation would PASS."""
        from decimal import Decimal

        f8 = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F8",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 6, 30),
            filing_due_date=date(2026, 7, 30),
            status="EXPIRED",
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.add_retained_asset(
                org_id=test_organisation.id,
                return_id=f8.id,
                description="A retained company vehicle",
                open_market_value=Decimal("45000.00"),
                input_tax_claimed=True,
            )
        assert raised.value.code == "return_filed_immutable", (
            "the tombstone F8 joins the immutable window — the "
            "schedule never mutates on a retired row"
        )
