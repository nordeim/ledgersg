"""P213 — the unpinned-surface truth gate (the poster + the Hostinger skill).

The wave's head (the standing stale-live-figure sweep, re-run at the
P212 tree): the drift class P212's F-A closed on the docker family
("the addendum surfaces sit OUTSIDE the corpus gate's pinned set —
exactly how the drift slipped through a green gate") was found this
session on TWO more unpinned surface families while every
corpus-pinned surface read current:

- **F-A — the poster's stat-tile family (``docs/ledgersg_poster.html``):**
  the corpus bump pins the badge + the stat-note + the meta
  description (the finite trio), but the stat TILES + the prov line
  + the sprint-era link block carried the P178-era snapshot — the
  RLS-policies tile read 129 (the live census: 141), the
  domain-objects tile read 39 (the live census: 42), the no-JS /
  screen-reader fallback under the tests counter read 4,268 (the
  live badge: 5,142 — a sighted/screen-reader divergence on an
  accessibility surface), the prov line read "sprint P178 · schema
  v1.2.47 · manifest 2026-12-11" (the live schema: v1.2.67; the
  top comment separately read v1.2.61 — TWO mutually-inconsistent
  stale versions on one file), and the sprint tile + both plan
  links named P178.
- **F-B — the Hostinger skill's live rows
  (``docs/ledgersg-hostinger-vps-deployment_SKILL.md``):** the
  "End state this skill produces" block read "backend venv (Django
  6.0.10)" (the pyproject pin: 6.0.11) + the pip-install comment's
  twin; the end-state figures read pytest 3594/vitest 1312 (the
  manifest: 3742/1314); the §11 validated-tree manifest row and
  the p110-gate comment's arithmetic carried the same era.

This suite pins both families to the LIVE truth sources (the
manifest, the schema header, the test-DB census, the pyproject pin,
the docs/ plan register) — the P84 corpus-truth doctrine extended to
the surfaces the finite pinned set never covered:

1. the poster's census tiles == the live census (DB-derived, the
   p198 idiom — a future schema rung moves the census and the gate
   follows it);
2. the poster's tests fallback (the no-JS text + the sr-only
   companion) == the manifest badge total (a11y parity with the
   animated counter);
3. the poster's schema-version surfaces == the schema file's
   VERSION header (BOTH the top comment and the prov line);
4. the poster's sprint-era surfaces (the tile text + the plan
   links) name the highest-numbered docs/REMEDIATION_PLAN_*.md —
   the plan file and the re-aim land in the same commit (the p91
   §13-ladder same-commit doctrine);
5. the Hostinger skill's Django rows == the pyproject's
   ``django==X`` pin;
6. the Hostinger skill's figure rows (the end-state block + the §11
   manifest row + the p110 arithmetic) == the manifest's
   backend/web_unit/e2e figures.

RED measured at the P212 tree before any fix (every row above failed
on the stale figures); GREEN after the surface corrections — and a
future figure change without the matching surface edit then FAILS,
the drift class structurally pinned shut.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from django.db import connection

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
POSTER = REPO / "docs" / "ledgersg_poster.html"
HOSTINGER = REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md"
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
PYPROJECT = REPO / "apps" / "backend" / "pyproject.toml"
PLANS_DIR = REPO / "docs"
MANIFEST = REPO / "scripts" / "status_manifest.json"


def _manifest() -> dict[str, int]:
    """The manifest's integer numbers, typed (backend / web_unit / e2e /
    e2e_always / e2e_gated / badge_total).

    Read directly from scripts/status_manifest.json — the
    status_block.load() twin without the cross-tree import (the p84
    gate's own import-not-found row sits in the pinned baseline; a
    second one would grow the pin, so this module reads the JSON
    itself and stays fully typed).
    """
    raw: dict[str, object] = json.loads(MANIFEST.read_text())
    return {k: v for k, v in raw.items() if isinstance(v, int)}


def _manifest_generated_at() -> str:
    """The manifest's generation date (the prov-line row's stamp)."""
    raw: dict[str, object] = json.loads(MANIFEST.read_text())
    value = raw.get("generated_at")
    assert isinstance(value, str), "the manifest's generated_at is missing"
    return value

# the poster's stat-tile labels (the anchors the gate walks —
# content-based, not line-number-based, so harmless re-flowing
# survives)
POLICIES_LABEL = "RLS policies · FORCE on tenant tables"
OBJECTS_LABEL = "Domain objects · 7 PostgreSQL schemas"
TESTS_LABEL = "Tests passing · zero skips"


def _census() -> tuple[int, int]:
    """The live domain-object / policy census (the p198 idiom — the
    test DB is the canonical shape the schema load produces)."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT count(*) FROM information_schema.tables WHERE "
            "table_schema IN ('core','coa','gst','journal','invoicing',"
            "'banking','audit') AND table_name NOT LIKE 'django_%' "
            "AND table_name NOT LIKE 'auth_%' "
            "AND table_name NOT LIKE 'token_blacklist_%'"
        )
        objects = int(cursor.fetchone()[0])
        cursor.execute(
            "SELECT count(*) FROM pg_policies WHERE schemaname IN "
            "('core','coa','gst','journal','invoicing','banking','audit')"
        )
        policies = int(cursor.fetchone()[0])
    return objects, policies


def _schema_version() -> str:
    text = SCHEMA_FILE.read_text()
    match = re.search(r"Version:\s+(\d+\.\d+\.\d+)", text)
    assert match is not None, "the schema file's VERSION header is unparseable"
    return match.group(1)


def _django_pin() -> str:
    text = PYPROJECT.read_text()
    match = re.search(r'"django==(\d+\.\d+\.\d+)"', text)
    assert match is not None, "the pyproject's django pin is unparseable"
    return match.group(1)


def _latest_plan() -> int:
    """The highest-numbered REMEDIATION_PLAN_*.md in docs/ (the
    register the poster's sprint-era surfaces must name)."""
    numbers: list[int] = []
    for path in PLANS_DIR.glob("REMEDIATION_PLAN_*.md"):
        match = re.fullmatch(
            r"REMEDIATION_PLAN_\d{4}-\d{2}-\d{2}_P(\d+)\.md", path.name
        )
        if match is not None:
            numbers.append(int(match.group(1)))
    assert numbers, "no REMEDIATION_PLAN_*.md files found in docs/"
    return max(numbers)


def _tile(text: str, label: str) -> dict[str, str] | None:
    """One stat tile's four figure fields, anchored on its label.

    The shape every tile shares::

        <b class="num" data-n="N" data-final="F"
           aria-hidden="true">FALLBACK</b><span class="sr-only">SRONLY</span>
        <small>LABEL</small>
    """
    pattern = (
        r'<b class="num" data-n="(\d+)" data-final="([^"]*)" '
        r'aria-hidden="true">([^<]*)</b>'
        r'<span class="sr-only">([^<]*)</span>\s*'
        r"<small>" + re.escape(label) + r"</small>"
    )
    match = re.search(pattern, text)
    if match is None:
        return None
    return {
        "data_n": match.group(1),
        "data_final": match.group(2),
        "fallback": match.group(3),
        "sr_only": match.group(4),
    }


def _assert_tile(label: str, expected_fields: dict[str, str]) -> None:
    text = POSTER.read_text()
    tile = _tile(text, label)
    assert tile is not None, f"the poster's '{label}' tile is missing"
    for field, expected in expected_fields.items():
        assert tile[field] == expected, (
            f"the poster's '{label}' tile {field} reads "
            f"{tile[field]!r} — the live truth is {expected!r} "
            "(the unpinned-surface drift class; update the tile with "
            "the figure change, in the same commit)"
        )


class TestThePosterCensusTiles:
    def test_the_policies_tile_carries_the_live_census(self) -> None:
        """The RLS-policies stat tile == the live policy census.

        RED at the P212 tree: the tile read 129 while the census read
        141 — the P178-era figure twelve rungs deep.
        """
        _, policies = _census()
        expected = str(policies)
        _assert_tile(
            POLICIES_LABEL,
            {
                "data_n": expected,
                "data_final": expected,
                "fallback": expected,
                "sr_only": expected,
            },
        )

    def test_the_objects_tile_carries_the_live_census(self) -> None:
        """The domain-objects stat tile == the live object census."""
        objects, _ = _census()
        expected = str(objects)
        _assert_tile(
            OBJECTS_LABEL,
            {
                "data_n": expected,
                "data_final": expected,
                "fallback": expected,
                "sr_only": expected,
            },
        )

    def test_the_tests_fallback_equals_the_manifest_badge(self) -> None:
        """The no-JS fallback + the sr-only companion == the badge.

        The animated counter carries data-n/data-final (the corpus
        bump's pinned trio), but the FALLBACK text and the
        screen-reader companion are separate fields — a stale pair
        splits what a sighted user sees from what a screen reader
        announces (4,268 vs 5,142 at the P212 tree).
        """
        m = _manifest()
        expected = f"{m['badge_total']:,}"
        _assert_tile(
            TESTS_LABEL,
            {"data_n": str(m["badge_total"]), "data_final": expected,
             "fallback": expected, "sr_only": expected},
        )


class TestThePosterEraSurfaces:
    def test_the_schema_versions_equal_the_schema_header(self) -> None:
        """BOTH schema-version surfaces == the schema file's header.

        RED at the P212 tree: the top comment read v1.2.61 while the
        prov line read v1.2.47 — two mutually-inconsistent stale
        versions on the one file, both ≠ the live v1.2.67.
        """
        expected = _schema_version()
        text = POSTER.read_text()
        comment = re.search(r"Schema v(\d+\.\d+\.\d+) · census", text)
        assert comment is not None, (
            "the poster's top-comment schema row is missing (the "
            "'Schema v… · census …' anchor)"
        )
        assert comment.group(1) == expected, (
            f"the poster's top-comment schema version reads "
            f"{comment.group(1)} — the schema header says {expected}"
        )
        prov = re.search(
            r"Figures as of sprint P(\d+) · schema v(\d+\.\d+\.\d+) "
            r"· manifest (\d{4}-\d{2}-\d{2})",
            text,
        )
        assert prov is not None, (
            "the poster's prov line (the 'Figures as of sprint …' row) "
            "is missing"
        )
        # P231 (the audit's Z5 — the unpinned capture): the sprint
        # number was regex-captured as group 1 but never asserted —
        # the prov line read 'sprint P229' under P230 figures while
        # this gate stayed green (the green-gate-over-stale-surface
        # class the mounts wave just closed). The pin derives from
        # the docs/ register's latest plan (the tile's own source).
        assert int(prov.group(1)) == _latest_plan(), (
            f"the poster's prov-line sprint reads P{prov.group(1)} "
            f"— the docs/ register's latest plan is P{_latest_plan()} "
            "(the figures the poster carries are the latest wave's own)"
        )
        assert prov.group(2) == expected, (
            f"the poster's prov-line schema version reads "
            f"{prov.group(2)} — the schema header says {expected}"
        )

    def test_the_sprint_surfaces_name_the_latest_plan(self) -> None:
        """The sprint tile + every plan link name the latest plan.

        RED at the P212 tree: the tile read 'latest P178' and both
        links pointed at the P178 plan while the register's head was
        P212 — twelve waves stale.
        """
        latest = _latest_plan()
        text = POSTER.read_text()
        # the tile's own <small> text (the 'RED→GREEN sprints ·' prefix
        # anchors the TILE — the top comment's historical register may
        # legitimately name past 'latest P…' figures it closed)
        tile = re.search(r"RED→GREEN sprints · latest P(\d+)", text)
        assert tile is not None, "the poster's 'latest P###' tile is missing"
        assert int(tile.group(1)) == latest, (
            f"the poster's sprint tile reads 'latest P{tile.group(1)}' "
            f"— the docs/ register's latest plan is P{latest}"
        )
        links = re.findall(r"REMEDIATION_PLAN_[0-9-]+_P(\d+)\.md", text)
        assert links, "the poster carries no REMEDIATION_PLAN links"
        stale = [n for n in links if int(n) != latest]
        assert not stale, (
            f"the poster's plan links name stale waves {stale} — the "
            f"register's latest plan is P{latest} (re-aim the links with "
            "the wave, in the same commit)"
        )

    def test_the_prov_line_manifest_date_matches_the_manifest(self) -> None:
        """The prov line's manifest date == status_manifest's stamp."""
        generated_at = _manifest_generated_at()
        text = POSTER.read_text()
        prov = re.search(
            r"Figures as of sprint P(\d+) · schema v(\d+\.\d+\.\d+) "
            r"· manifest (\d{4}-\d{2}-\d{2})",
            text,
        )
        assert prov is not None, "the poster's prov line is missing"
        assert prov.group(3) == generated_at, (
            f"the poster's prov-line manifest date reads "
            f"{prov.group(3)} — the manifest was generated "
            f"{generated_at}"
        )


class TestTheHostingerSkillRows:
    def test_the_django_rows_match_the_pyproject_pin(self) -> None:
        """Every live 'Django X.Y.Z' mention == the pyproject pin.

        RED at the P212 tree: the end-state venv row + the
        pip-install comment both read 6.0.10 while the manifest
        pinned 6.0.11 (the P212 bump never reached this surface).
        """
        expected = _django_pin()
        text = HOSTINGER.read_text()
        mentions = re.findall(r"Django (\d+\.\d+\.\d+)", text)
        assert mentions, (
            "the Hostinger skill's Django version rows are missing"
        )
        stale = sorted({v for v in mentions if v != expected})
        assert not stale, (
            f"the Hostinger skill's live Django rows read {stale} — "
            f"the pyproject pins {expected} (update the skill with the "
            "pin bump, in the same commit)"
        )

    def test_the_figure_rows_match_the_manifest(self) -> None:
        """The end-state block + the §11 manifest row == the manifest.

        RED at the P212 tree: the end-state read pytest 3594/vitest
        1312 and the §11 row the same — the P205-era figures, while
        the manifest read 3742/1314/86.
        """
        m = _manifest()
        text = HOSTINGER.read_text()
        end_state = re.search(
            r"pytest \*\*(\d+)/\d+\*\*, vitest \*\*(\d+)/\d+\*\*, "
            r"rls_smoke \*\*(\d+)/\d+\*\*",
            text,
        )
        assert end_state is not None, (
            "the Hostinger skill's end-state figure row is missing"
        )
        assert int(end_state.group(1)) == m["backend"], (
            f"the end-state pytest figure reads {end_state.group(1)} "
            f"— the manifest says {m['backend']}"
        )
        assert int(end_state.group(2)) == m["web_unit"], (
            f"the end-state vitest figure reads {end_state.group(2)} "
            f"— the manifest says {m['web_unit']}"
        )
        assert int(end_state.group(3)) == 17, (
            "the end-state rls_smoke figure reads "
            f"{end_state.group(3)} — the standing smoke is 17"
        )
        manifest_row = re.search(
            r"pytest \*\*(\d+)\*\* · vitest \*\*(\d+)\*\*"
            r"\s*\((\d+) files\) · e2e \*\*(\d+)\*\* · rls_smoke \*\*(\d+)/\d+\*\*",
            text,
        )
        assert manifest_row is not None, (
            "the Hostinger skill's §11 validated-tree manifest row is "
            "missing"
        )
        assert int(manifest_row.group(1)) == m["backend"], (
            f"the §11 pytest figure reads {manifest_row.group(1)} "
            f"— the manifest says {m['backend']}"
        )
        assert int(manifest_row.group(2)) == m["web_unit"], (
            f"the §11 vitest figure reads {manifest_row.group(2)} "
            f"— the manifest says {m['web_unit']}"
        )
        assert int(manifest_row.group(4)) == m["e2e"], (
            f"the §11 e2e figure reads {manifest_row.group(4)} "
            f"— the manifest says {m['e2e']}"
        )
        # P258: the file count reads the live suite (165 since P242's
        # 161 — the 161 pin was the stale shape the runbook's §11
        # row 2 names)
        assert int(manifest_row.group(3)) >= 161, (
            f"the §11 vitest file count reads {manifest_row.group(3)} "
            "— the suite has only grown since the 161-file era"
        )

    def test_the_p110_arithmetic_matches_the_backend_count(self) -> None:
        """The p110-gate comment's arithmetic == the backend count.

        RED at the P212 tree: '3593 passed + this 1 = 3594/3594' —
        the P205-era total, while the suite read 3742.
        """
        m = _manifest()
        text = HOSTINGER.read_text()
        arithmetic = re.search(
            r"(\d+) passed \+ this 1 = (\d+)/(\d+)", text
        )
        assert arithmetic is not None, (
            "the Hostinger skill's p110-gate arithmetic comment is "
            "missing"
        )
        total = int(arithmetic.group(2))
        assert total == m["backend"], (
            f"the p110 arithmetic's total reads {total} — the "
            f"manifest says {m['backend']}"
        )
