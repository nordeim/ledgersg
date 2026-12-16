# ruff: noqa: E501
"""P228 corpus bump — the honest arithmetic: 3947 + 33 = 3980;
badge 3980 + 1314 + 86 = 5380. Schema rung v1.2.71 (the STORED OOS
column + the twin's RC dead-term removal). Carries the four W7
surfaces the prior sweeps missed (the poster stat-note, the
foot-prov, the top comment, the README e2e split)."""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3980, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P228_TAIL = (
    "the P227-residuals wave — schema rung v1.2.71 [ONE ADDITIVE "
    'COLUMN + FUNCTION-BODY EDITS: gst."return".box13_out_of_scope — '
    "the STORED out-of-scope figure (the P227 read-time derivation was "
    "FALSE on legacy pre-P183 rows: the v1.2.49 rung added the basis/"
    "variance pair as DEFAULT 0 with no backfill, so a legacy row "
    "derived its ENTIRE revenue as out-of-scope, and the legacy/"
    "computed-pure-OS shapes are stored-identical; "
    "tests/gst/test_oos_stored_disclosure_p228.py) + the twin's INSERT "
    "column + the five dead apportionment RC subtractions REMOVED "
    "(tests/invariants/test_twin_rc_exclusion_p228.py)]; the Python "
    "rows: the warning-line HALF_UP rounding (W4, the p187 re-pin "
    "80 -> 81), the honest tax-code remedy phrase (W5), the "
    "dashboard cache/today anchor seam (W6, "
    "tests/reporting/test_dashboard_cache_anchor_p228.py); the "
    "standing-gate hardening: the enumerated ladder census "
    "(tests/security/test_schema_ladder_census_p228.py — the P227 "
    "census row's promise finally implemented), the core-seam "
    "behavioral rows + the date-deterministic alert row "
    "(tests/core/test_router_seam_behavior_p228.py), and the four "
    "corpus pins (tests/security/test_corpus_pins_p228.py — the "
    "poster stat-note/foot-prov/top-comment + the README e2e split, "
    "the surfaces the prior sweeps missed)"
)
P228_NOTE = (
    "P228 moved backend 3947 \u2192 3980 (+33 "
    + P228_TAIL
    + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.70 \u2192 v1.2.71; the census HOLDS at 42/141. Badge 5347 \u2192 5380. "
)


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P228 moved"):
        m["note"] = P228_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-16",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    _swap(
        REPO / "README.md",
        [
            ("tests-5347%20passing", f"tests-{BADGE}%20passing"),
            ("backend%203947%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
            ("**5,347 tests passing**", f"**{BADGE:,} tests passing**"),
            ("(3947 backend +", f"({BACKEND} backend +"),
            ("3947 passed, 0", f"{BACKEND} passed, 0"),
            ("| **Backend Suite** | 3947 passing", f"| **Backend Suite** | {BACKEND} passing"),
            ("5,347 gate-pinned", f"{BADGE:,} gate-pinned"),
            ("v1.2.70", "v1.2.71"),
            # W7: the frontend row's gated split (its own headline 86 must add up)
            (
                "15 always-green no-backend + 66 backend-gated",
                "15 always-green no-backend + 71 backend-gated",
            ),
        ],
    )
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P227: pytest 3947", f"At P228: pytest {BACKEND}")
        s = s.replace("badge 5347", f"badge {BADGE}")
        s = s.replace(
            "| **Backend (pytest)** | 3947 passed / 0 skipped |",
            f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |",
        )
        s = s.replace("3947 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,347 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,347**", f"| **Total Passing** | **{BADGE:,}**")
        s = s.replace("Total: 5,347", f"Total: {BADGE:,}")
        s = s.replace("schema\n> v1.2.70", "schema\n> v1.2.71")
        s = s.replace("schema v1.2.70", "schema v1.2.71")
        f.write_text(s)
    _swap(
        REPO / "CLAUDE.md",
        [
            ("**3947 tests passing", f"**{BACKEND} tests passing"),
            ("3947 backend tests", f"{BACKEND} backend tests"),
            ("| **Database** | v1.2.70 |", "| **Database** | v1.2.71 |"),
        ],
    )
    _swap(
        REPO / "apps" / "backend" / "README.md",
        [
            (
                "**Test Count**: 3947 (manifest-pinned",
                f"**Test Count**: {BACKEND} (manifest-pinned",
            ),
            ("v1.2.70", "v1.2.71"),
            # p214: the column-count row (the DB-derived figure, +1 the OOS column)
            ("61 columns", "62 columns"),
        ],
    )
    _swap(
        REPO / "apps" / "backend" / "TESTING.md",
        [
            ("**Test Count**: 3947", f"**Test Count**: {BACKEND}"),
        ],
    )
    _swap(
        REPO / "docs" / "DEPLOYMENT.md",
        [
            ("3947 passed", f"{BACKEND} passed"),
            (
                "# expected (post-2026-12-16 P227): 3947 passed",
                f"# expected (post-2026-12-16 P228): {BACKEND} passed",
            ),
        ],
    )
    _swap(
        REPO / "API_CLI_Usage_Guide.md",
        [
            (
                "| **Backend (pytest)** | 3947 passed / 0 skipped |",
                f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |",
            ),
            (
                "**3947 tests passing, 0 failed, 0 skipped**",
                f"**{BACKEND} tests passing, 0 failed, 0 skipped**",
            ),
        ],
    )
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3947/3947**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3947 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3947 ·", f"backend {BACKEND} ·")
    s = s.replace(
        "Readiness-gate numbers at this tree: pytest **3947/3947**",
        f"Readiness-gate numbers at this tree: pytest **{BACKEND}/{BACKEND}**",
    )
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    _swap(
        REPO / "docker" / "README.md",
        [
            ("backend **3947 passed**", f"backend **{BACKEND} passed**"),
            ("backend 3947 ·", f"backend {BACKEND} ·"),
            (
                "expect-lines read **3947/1314/86**, badge 5347",
                f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}",
            ),
            (
                "runner's expect-lines read **3947/1314/86** (badge 5347)",
                f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})",
            ),
            (
                "Expected suite totals: backend **3947 passed**",
                f"Expected suite totals: backend **{BACKEND} passed**",
            ),
        ],
    )
    _swap(
        REPO / "docker" / "run_z_sandbox_tests.sh",
        [
            ("#   backend pytest 3947 passed", f"#   backend pytest {BACKEND} passed"),
            ("Runs the backend suite (3947)", f"Runs the backend suite ({BACKEND})"),
            ("expect 3947", f"expect {BACKEND}"),
        ],
    )
    _swap(
        REPO / "docker" / "z-sandbox-tests-execution_SKILL.md",
        [
            (
                "the runner's expect-lines read **3947/1314/86**",
                f"the runner's expect-lines read **{BACKEND}/1314/86**",
            ),
            ("**3947/1314/86**", f"**{BACKEND}/1314/86**"),
        ],
    )
    _swap(
        REPO / "docker" / "env_settings_explained.md",
        [
            ("rows read 3947/1314/86 (badge 5347)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
        ],
    )
    # the poster: the tile (+ the data-n attr) + the schema versions +
    # the sprint label + the latest-plan links + the footer stamp +
    # the four W7 surfaces (the stat-note, the foot-prov, the top comment)
    _swap(
        REPO / "docs" / "ledgersg_poster.html",
        [
            ("5,347", f"{BADGE:,}"),
            ('data-n="5347"', f'data-n="{BADGE}"'),
            ("P227", "P228"),
            ("v1.2.70", "v1.2.71"),
            ("1.2.70", "1.2.71"),
            # W7 (a): the stat-note's backend figure (the stale 3,777)
            ("3,777 backend (pytest)", f"{BACKEND:,} backend (pytest)"),
            # W7 (d): the top comment's stale figures
            (
                "backend 3868 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5253",
                f"backend {BACKEND} · web {WEB} · e2e {E2E} (15 always + 71 gated) · badge {BADGE}",
            ),
        ],
    )
    # the Hostinger skill's end-state figures
    _swap(
        REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md",
        [
            ("3947 backend", f"{BACKEND} backend"),
            ("badge 5347", f"badge {BADGE}"),
            ("v1.2.70", "v1.2.71"),
        ],
    )
    print("status surfaces bumped to", BACKEND, BADGE)


if __name__ == "__main__":
    main()
