"""P210/X-4 — the global-role seed idempotence (the external API
authorization audit's finding 4, validated live on its substrate).

The audit: "Two identical global system 'Owner' roles on this substrate
(org=NULL, seeded 11 minutes apart) — Postgres UNIQUE(org, name) cannot
dedupe NULL-org rows. Cosmetic duplicate dropdown rows; flags
identical, no privilege difference. Worth a seed-idempotence check
upstream."

Validated at this tree: the ``database_schema.sql`` §14a "System Roles"
block INSERTs the five global roles (org NULL by column omission) as a
bare multi-row VALUES insert — no guard. Postgres UNIQUE(org, name)
treats NULL orgs as DISTINCT (two NULL-org rows never conflict), so a
re-run of the seed block (the VPS re-bootstrap class) silently appends
a second Owner/Viewer/… row — the audit's live substrate carried the
duplicate pair. The other §14 seed families carry explicit PKs whose
re-run fails LOUD (duplicate-key); the roles family is the
silent-duplicate outlier.

The fix (schema rung v1.2.64): every global-role INSERT becomes the
guarded ``INSERT … SELECT … WHERE NOT EXISTS (SELECT 1 FROM core.role
WHERE org_id IS NULL AND name = …)`` form — idempotent re-runs, ZERO
new objects (the census HOLDS at 42/141).

This suite pins:

1. the source-level guard — every role INSERT in §14a carries the
   WHERE NOT EXISTS clause (the bare VALUES form is gone);
2. the DB proof — the extracted §14a statements executed TWICE against
   the live test DB add ZERO global rows (pre-P210 the first execution
   alone appended five).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from django.db import connection

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"

SECTION_START = "14a. System Roles"
SECTION_END = "14b. Account Types"

GLOBAL_ROLE_NAMES = ("Owner", "Admin", "Accountant", "Bookkeeper", "Viewer")


def _section() -> str:
    sql = SCHEMA.read_text()
    begin = sql.index(SECTION_START)
    finish = sql.index(SECTION_END, begin)
    return sql[begin:finish]


def _insert_statements() -> list[str]:
    """The INSERT statements of §14a — comments stripped, split on the
    statement terminator, trimmed to the INSERT keyword (the section
    header text ahead of the first statement is not SQL)."""
    section = _section()
    without_comments = re.sub(r"--[^\n]*", "", section)
    statements = [s.strip() for s in without_comments.split(";") if s.strip()]
    out: list[str] = []
    for s in statements:
        if "INSERT INTO core.role" in s:
            out.append(s[s.index("INSERT"):])
    return out


def _global_role_count() -> int:
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM core.role WHERE org_id IS NULL")
        return int(cursor.fetchone()[0])


class TestRoleSeedIdempotenceP210:
    def test_every_role_insert_carries_the_guard(self) -> None:
        """Row 1 — the source-level gate: each role INSERT is the
        guarded INSERT…SELECT…WHERE NOT EXISTS form (the audit's
        seed-idempotence check made structural)."""
        statements = _insert_statements()
        assert statements, "§14a must carry INSERT statements"
        assert len(statements) == len(GLOBAL_ROLE_NAMES), (
            f"§14a must carry one guarded INSERT per system role "
            f"(got {len(statements)} for {len(GLOBAL_ROLE_NAMES)} roles)"
        )
        for name in GLOBAL_ROLE_NAMES:
            guarded = [s for s in statements if f"'{name}'" in s]
            assert len(guarded) == 1, f"the {name} INSERT must exist exactly once"
            stmt = guarded[0]
            assert "WHERE NOT EXISTS" in stmt.upper(), (
                f"the {name} INSERT must carry the NOT EXISTS guard "
                f"(the re-run dedupe — the audit finding)"
            )
            assert "org_id IS NULL" in stmt, (
                f"the {name} guard must scope the NULL-org (global) row"
            )

    @pytest.mark.django_db
    def test_the_seed_re_runs_add_no_global_rows(self) -> None:
        """Row 2 — the DB proof: executing the §14a statements TWICE
        against the already-seeded test DB appends ZERO global roles
        (pre-P210 a single re-run appended five — the audit's live
        duplicate)."""
        before = _global_role_count()
        statements = _insert_statements()
        with connection.cursor() as cursor:
            for _round in (1, 2):
                for stmt in statements:
                    cursor.execute(stmt)
        after = _global_role_count()
        assert after == before, (
            "the guarded seed is idempotent: re-running the §14a block must "
            f"append ZERO global rows (before {before}, after {after})"
        )

    @pytest.mark.django_db
    def test_the_five_system_roles_exist_exactly_once(self) -> None:
        """Row 3 — the standing census control: the five system roles
        exist, each exactly one global row (the canonical substrate
        shape the dropdowns build on)."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT name, COUNT(*) FROM core.role "
                "WHERE org_id IS NULL GROUP BY name ORDER BY name"
            )
            rows = dict(cursor.fetchall())
        for name in GLOBAL_ROLE_NAMES:
            assert rows.get(name) == 1, (
                f"the {name} global role must exist exactly once (got {rows.get(name)})"
            )
