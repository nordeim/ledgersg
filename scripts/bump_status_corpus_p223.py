# ruff: noqa: E501
"""P223 corpus bump — the honest arithmetic: 3853 + 15 = 3868;
badge 3868 + 1314 + 86 = 5268. No schema-version change (no rung —
every P223 fix is serializer/view/schema-function-internal code)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3868, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P223_TAIL = (
    "the report-5/report-6 actionable-follow-ups wave — the two "
    "2026-12-15 audit reports' validated code rows closed TDD-first "
    "with tests/core/test_p223_audit_followups.py (15 rows — the "
    "negative journal-amount min_value pair [the LSG8-M02 500→400 "
    "class], the IGDS evidence-only bypass trio [LSG8-M05: a future "
    "or NULL evidence-only date on an approved org is refused], the "
    "truthful-label pair [LSG8-L01: 'declared' only on an approved "
    "org, else 'none', at all three read sites], the unknown-key "
    "false-success + dereg-chronology trio [LSG8-M03: the typed 400 "
    "unknown_settings_key + gst_dereg_date ≥ gst_reg_date], the "
    "emit-savepoint row [LSG8-M06: a failed non-critical emission "
    "rolls back only itself], the append_event org-existence trio "
    "[LSG8-M09: a bogus core.organisation UUID RAISES at the writer "
    "— the live-row SELECT replaced the bare assignment, landed at "
    "the schema file + both live DBs]). NO schema rung — the census "
    "HOLDS at 42/141 and the version HOLDS at v1.2.67"
)
P223_NOTE = "P223 moved backend 3853 \u2192 3868 (+15 " + P223_TAIL + "). Vitest holds at 1314; e2e holds at 86; the schema version HOLDS at v1.2.67 (no rung). Badge 5253 \u2192 5268. "


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P223 moved"):
        m["note"] = P223_NOTE + m["note"]
    m.update({"backend": BACKEND, "web_unit": WEB, "e2e": E2E,
              "badge_total": BADGE, "generated_at": "2026-12-15"})
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    _swap(REPO / "README.md", [
        ("tests-5253%20passing", f"tests-{BADGE}%20passing"),
        ("backend%203853%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
        ("**5,253 tests passing**", f"**{BADGE:,} tests passing**"),
        ("(3853 backend +", f"({BACKEND} backend +"),
        ("3853 passed, 0", f"{BACKEND} passed, 0"),
        ("| **Backend Suite** | 3853 passing", f"| **Backend Suite** | {BACKEND} passing"),
        ("5,253 gate-pinned", f"{BADGE:,} gate-pinned"),
    ])
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P222: pytest 3853", f"At P223: pytest {BACKEND}")
        s = s.replace("badge 5253", f"badge {BADGE}")
        s = s.replace("| **Backend (pytest)** | 3853 passed / 0 skipped |",
                      f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |")
        s = s.replace("3853 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,253 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,253**", f"| **Total Passing** | **{BADGE:,}**")
        f.write_text(s)
    _swap(REPO / "CLAUDE.md", [
        ("**3853 tests passing", f"**{BACKEND} tests passing"),
        ("3853 backend tests", f"{BACKEND} backend tests"),
    ])
    _swap(REPO / "apps" / "backend" / "README.md", [
        ("**Test Count**: 3853 (manifest-pinned", f"**Test Count**: {BACKEND} (manifest-pinned"),
    ])
    _swap(REPO / "apps" / "backend" / "TESTING.md", [
        ("**Test Count**: 3853", f"**Test Count**: {BACKEND}"),
    ])
    _swap(REPO / "docs" / "DEPLOYMENT.md", [
        ("3853 passed", f"{BACKEND} passed"),
        ("# expected (post-2026-12-15 P222): 3853 passed", f"# expected (post-2026-12-15 P223): {BACKEND} passed"),
    ])
    _swap(REPO / "API_CLI_Usage_Guide.md", [
        ("| **Backend (pytest)** | 3853 passed / 0 skipped |",
         f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |"),
        ("**3853 tests passing, 0 failed, 0 skipped**",
         f"**{BACKEND} tests passing, 0 failed, 0 skipped**"),
    ])
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3853/3853**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3853 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3853 ·", f"backend {BACKEND} ·")
    s = s.replace("Readiness-gate numbers at this tree: pytest **3853/3853**",
                  f"Readiness-gate numbers at this tree: pytest **{BACKEND}/{BACKEND}**")
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    _swap(REPO / "docker" / "README.md", [
        ("backend **3853 passed**", f"backend **{BACKEND} passed**"),
        ("backend 3853 ·", f"backend {BACKEND} ·"),
        ("expect-lines read **3853/1314/86**, badge 5253",
         f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}"),
        ("runner's expect-lines read **3853/1314/86** (badge 5253)",
         f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})"),
        ("Expected suite totals: backend **3853 passed**",
         f"Expected suite totals: backend **{BACKEND} passed**"),
    ])
    _swap(REPO / "docker" / "run_z_sandbox_tests.sh", [
        ("#   backend pytest 3853 passed", f"#   backend pytest {BACKEND} passed"),
        ("Runs the backend suite (3853)", f"Runs the backend suite ({BACKEND})"),
        ("expect 3853", f"expect {BACKEND}"),
    ])
    _swap(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", [
        ("the runner's expect-lines read **3853/1314/86**",
         f"the runner's expect-lines read **{BACKEND}/1314/86**"),
        ("**3853/1314/86**", f"**{BACKEND}/1314/86**"),
    ])
    _swap(REPO / "docker" / "env_settings_explained.md", [
        ("rows read 3853/1314/86 (badge 5253)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
    ])
    print("status surfaces bumped to", BACKEND, BADGE)


if __name__ == "__main__":
    main()
