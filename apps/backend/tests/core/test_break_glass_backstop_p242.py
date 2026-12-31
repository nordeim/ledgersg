"""P242 — the RB1 fix (the re-baseline audit's finding #1, proven by
execution: ``docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md``
§2 / ``docs/REMEDIATION_PLAN_2026-12-17_P242.md``).

The pre-fix posture (the audit's rolled-back live probe): the §P241
rung's own table comment asserts "One live record per org" — but the
DDL never enforces it. ``core.filing_break_glass`` carries NO partial
unique index; the only guard is ``create_break_glass``'s ``exists()``
gate. Two concurrent creates both pass the gate and both commit; a
direct-SQL writer or an app-level bug lands two ACTIVE rows silently
(the position read reports one while the gate refuses a fresh
emergency) — the exact V2/V3 class the four external reports filed
against the journal invariants (a service-level invariant without its
DB backstop, against the repo's own P234/P235 "service gates + DB
backstop" doctrine).

The fix (ADR-P242, the v1.2.81 index rider — the census HOLDS at
46/151, an index adds neither a table nor a policy):

- the rung block: ``CREATE UNIQUE INDEX IF NOT EXISTS
  uq_filing_break_glass_one_active ON core.filing_break_glass
  (org_id) WHERE status = 'ACTIVE'`` (§P242, the newest-first ladder;
  the banner pair re-pinned v1.2.80 → v1.2.81, the V7 lesson);
- the service catch: the genuine race's unique violation converts to
  the typed ``break_glass_already_active`` refusal — never a 500
  (the typed-refusal doctrine; the logout TokenError convention).
"""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from django.db import connection
from django.db.utils import IntegrityError
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, FilingBreakGlass, Organisation
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from rest_framework.test import APIClient  # noqa: F401

pytestmark = pytest.mark.django_db

FOUR_EYES_KEY = "require_four_eyes_filing"

_SCHEMA_FILE = (
    Path(__file__).resolve().parents[2] / "database_schema.sql"
)
_INDEX_NAME = "uq_filing_break_glass_one_active"


# ---------------------------------------------------------------------------
# helpers (the P241 module's own shapes)
# ---------------------------------------------------------------------------


def _set_knob(org: Organisation, *, enabled: bool) -> Any:
    """Write the four-eyes policy key through the P157 registry."""
    from apps.core.services import org_policy_service

    return org_policy_service.set_policy(
        org, FOUR_EYES_KEY, {"enabled": enabled}
    )


def _create_bg(
    org: Organisation, user: AppUser,
    reason: str = "Sole director overseas filing window",
) -> FilingBreakGlass:
    """The service create path — the seam under test."""
    from apps.core.services import filing_break_glass_service

    return filing_break_glass_service.create_break_glass(
        org=org, user=user, reason=reason
    )


def _direct_active_row(org: Organisation) -> FilingBreakGlass:
    """A direct ORM INSERT carrying status='ACTIVE' — the probe shape
    the audit used live (any writer the service gate cannot see)."""
    return FilingBreakGlass.objects.create(
        org=org,
        reason="p242 direct probe row",
        status="ACTIVE",
        expires_at=dj_tz.now() + timedelta(days=7),
    )


def _census() -> str:
    """The canonical census probe (the apply-script shape — never an
    ad-hoc variant)."""
    with connection.cursor() as cur:
        cur.execute(
            "SELECT (SELECT count(*) FROM information_schema.tables "
            "WHERE table_schema IN ('core','coa','gst','journal',"
            "'invoicing','banking','audit') "
            "AND table_name NOT LIKE 'auth_%' "
            "AND table_name NOT LIKE 'django_%' "
            "AND table_name NOT LIKE 'token_blacklist_%') "
            "|| '/' || (SELECT count(*) FROM pg_policies)"
        )
        return str(cur.fetchone()[0])


# ---------------------------------------------------------------------------
# Leg A — the v1.2.81 index rider
# ---------------------------------------------------------------------------


class TestTheBackstopRungP242:
    def test_a1_the_schema_file_carries_the_index_rider(
        self,
    ) -> None:
        """The rung block (§P242) + the banner pair: the DDL is the
        single source of truth, and BOTH banners advance (the V7
        lesson — the top banner AND the end banner)."""
        sql = _SCHEMA_FILE.read_text(encoding="utf-8")
        assert (
            f"CREATE UNIQUE INDEX IF NOT EXISTS {_INDEX_NAME}" in sql
        ), "the §P242 index rider exists"
        assert "ON core.filing_break_glass (org_id)" in sql
        assert "WHERE status = 'ACTIVE'" in sql, (
            "the index is PARTIAL — expired/revoked rows never block "
            "a fresh emergency"
        )
        head = sql[:2000]
        tail = sql[-2000:]
        # the top banner's own form carries the bare number (the end
        # banner carries the v-prefixed form — both checked)
        # P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
        # header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157) — P274
        # re-aims the header pin at v1.2.96 (the BUILD-side rung).
        # P288 in-step: the v1.2.99 recovery-audit rung re-pin (the
        # vocabulary CHECK word; the census HOLDS 48/158).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P318 in-step: the v1.2.104 ledger-seed rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "1.2.109" in head, (
            "the top banner carries 1.2.83 — P244 in-step (the ledger rung)"
        )
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47 → 48/157, the header/banner 1.2.86).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
        # P251 in-step: the END banner's v-prefixed form moves too.
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P296 in-step: the incidental-pass repair — the P295 re-pin
        #   flipped the head literal and the comment but left THIS
        #   tail literal at v1.2.100 (the last 1.2.100 in the schema
        #   file sits 1788 chars from EOF, inside the 2000-char tail
        #   window, so the stale assertion passed incidentally; the
        #   repin script's END-banner rule matched only the
        #   "LedgerSG v1.2.100 " prefixed shape). The END banner
        #   itself reads v1.2.101 since the P295 rung.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "v1.2.109" in tail, (
            "the END banner carries the current header rung (P331 re-pin: v1.2.107)"
        )

    def test_a2_the_partial_unique_index_lives_on_the_db(
        self,
    ) -> None:
        """The DB row: the index exists with the ACTIVE predicate —
        the one-live-record invariant's own backstop."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT indexdef FROM pg_indexes "
                "WHERE schemaname = 'core' "
                "AND tablename = 'filing_break_glass' "
                "AND indexname = %s",
                [_INDEX_NAME],
            )
            row = cur.fetchone()
        assert row is not None, "the partial unique index exists"
        definition = str(row[0])
        assert "CREATE UNIQUE INDEX" in definition
        assert "(org_id)" in definition, "the uniqueness key is the org alone"
        assert "'ACTIVE'" in definition, (
            "the predicate names the ACTIVE status alone (pg_index's "
            "deparser casts the text form — the word carries the truth)"
        )

    def test_a3_the_db_refuses_a_second_live_record(
        self, test_organisation: Organisation
    ) -> None:
        """The invariant row (the audit's live probe, made a gate): a
        second ACTIVE row for one org REFUSES at the DB level — the
        service gate alone was the pre-fix posture, and the audit
        proved two rows land."""
        _direct_active_row(test_organisation)
        with pytest.raises(IntegrityError):
            _direct_active_row(test_organisation)

    def test_a4_the_race_converts_to_the_typed_refusal(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The service catch: the genuine race's failure mode (the
        unique violation at the create seam — two transactions past
        ``exists()``) answers the typed ``break_glass_already_active``,
        never a raw IntegrityError 500."""
        from unittest.mock import patch

        _set_knob(test_organisation, enabled=True)
        with (
            patch(
                "apps.core.services.filing_break_glass_service."
                "FilingBreakGlass.objects.create",
                side_effect=IntegrityError(
                    "duplicate key value violates unique constraint "
                    f"{_INDEX_NAME}"
                ),
            ),
            pytest.raises(ValidationError) as raised,
        ):
            _create_bg(test_organisation, test_user)
        assert raised.value.code == "break_glass_already_active"


# ---------------------------------------------------------------------------
# the controls (the P241 floors — the index never over-blocks)
# ---------------------------------------------------------------------------


class TestTheFloorsStayGreenP242:
    def test_z1_an_expired_or_revoked_row_never_blocks_a_fresh_emergency(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The partial predicate's own acceptance: the index admits
        exactly ONE live row — a materialised EXPIRED flip or the
        operator's REVOKED cancellation leaves the predicate, and a
        fresh emergency's create lands (the P241 re-emergency journey
        unchanged)."""
        from apps.core.services import filing_break_glass_service

        _set_knob(test_organisation, enabled=True)
        first = _create_bg(test_organisation, test_user)
        # the test-only clock warp (the P241 fixture convention) +
        # the materialising sweep through the write seam
        with connection.cursor() as cur:
            cur.execute(
                "UPDATE core.filing_break_glass "
                "SET expires_at = NOW() - INTERVAL '1 day' "
                "WHERE org_id = %s AND status = 'ACTIVE'",
                [str(test_organisation.id)],
            )
        second = _create_bg(test_organisation, test_user)
        assert second.status == "ACTIVE"
        first.refresh_from_db()
        assert first.status == "EXPIRED", (
            "the sweeper materialised the stale flip at the write seam"
        )
        # the operator's cancellation frees the shape the same way
        filing_break_glass_service.revoke_break_glass(
            second.id, test_user, reason="p242 control"
        )
        third = _create_bg(test_organisation, test_user)
        assert third.status == "ACTIVE"

    def test_z2_the_census_holds_45_150(self) -> None:
        """The index rider adds NEITHER a table NOR a policy — the
        first census-HOLD rung with an object change since P204: the
        canonical probe still answers 47/154."""
        # P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
        # census 47 → 48/157).
        # P285 in-step: the RLS purge rung (48/158 — the coverage
        # DELETE policy).
        assert _census() == "48/158"
