# ruff: noqa: E501
"""P226 corpus bump — the honest arithmetic: 3879 + 32 = 3911;
badge 3911 + 1314 + 86 = 5311. Schema rung v1.2.69 (the fiscal-year
tenancy pair + the period/year pairing + the posting_txid lineage
seal + the definer EXECUTE hygiene x7 — the census HOLDS at 42/141)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3911, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P226_TAIL = (
    "the 2026-12-16 three-report wave — schema rung v1.2.69 [the P224 "
    "doctrine completion: the fiscal-year tenancy pair + the period/year "
    "pairing + the posting_txid lineage seal + the definer EXECUTE "
    "hygiene x7, closed TDD-first with "
    "tests/security/test_journal_year_tenancy_seal_p226.py (7 rows — "
    "N1/N2/N4/N5 + the controls) + "
    "tests/security/test_definer_privileges_p226.py (3 rows — the "
    "definer census)]; the Python rows: the tax-code statutory "
    "write-once (LSG10-M01, 5 rows), the dashboard prescribed-period "
    "truth (LSG10-M06, 5 rows), the box13 out-of-scope known "
    "reconciling item (LSG10-L03, 3 rows), the org-create unknown-key "
    "gate (LSG10-L04, 3 rows), the payment-date honesty pair "
    "(LSG10-L02, 3 rows), the router boot honesty (LSG10-L05, 3 rows); "
    "the P224 gate's T11 row fixed for fresh DBs; the docker runner's "
    "evidence-log family"
)
P226_NOTE = "P226 moved backend 3879 \u2192 3911 (+32 " + P226_TAIL + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.68 \u2192 v1.2.69; the census HOLDS at 42/141. Badge 5279 \u2192 5311. "


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P226 moved"):
        m["note"] = P226_NOTE + m["note"]
    m.update({"backend": BACKEND, "web_unit": WEB, "e2e": E2E,
              "badge_total": BADGE, "generated_at": "2026-12-16"})
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    _swap(REPO / "README.md", [
        ("tests-5279%20passing", f"tests-{BADGE}%20passing"),
        ("backend%203879%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
        ("**5,279 tests passing**", f"**{BADGE:,} tests passing**"),
        ("(3879 backend +", f"({BACKEND} backend +"),
        ("3879 passed, 0", f"{BACKEND} passed, 0"),
        ("| **Backend Suite** | 3879 passing", f"| **Backend Suite** | {BACKEND} passing"),
        ("5,279 gate-pinned", f"{BADGE:,} gate-pinned"),
    ])
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P225: pytest 3879", f"At P226: pytest {BACKEND}")
        s = s.replace("badge 5279", f"badge {BADGE}")
        s = s.replace("| **Backend (pytest)** | 3879 passed / 0 skipped |",
                      f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |")
        s = s.replace("3879 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,279 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,279**", f"| **Total Passing** | **{BADGE:,}**")
        s = s.replace("Total: 5,279", f"Total: {BADGE:,}")
        f.write_text(s)
    _swap(REPO / "CLAUDE.md", [
        ("**3879 tests passing", f"**{BACKEND} tests passing"),
        ("3879 backend tests", f"{BACKEND} backend tests"),
        ("| **Database** | v1.2.68 |", "| **Database** | v1.2.69 |"),
    ])
    _swap(REPO / "apps" / "backend" / "README.md", [
        ("**Test Count**: 3879 (manifest-pinned", f"**Test Count**: {BACKEND} (manifest-pinned"),
    ])
    _swap(REPO / "apps" / "backend" / "TESTING.md", [
        ("**Test Count**: 3879", f"**Test Count**: {BACKEND}"),
    ])
    _swap(REPO / "docs" / "DEPLOYMENT.md", [
        ("3879 passed", f"{BACKEND} passed"),
        ("# expected (post-2026-12-15 P225): 3879 passed", f"# expected (post-2026-12-16 P226): {BACKEND} passed"),
        ("v1.2.68  → apply v1.2.69", "v1.2.68  → apply v1.2.69"),
    ])
    _swap(REPO / "API_CLI_Usage_Guide.md", [
        ("| **Backend (pytest)** | 3879 passed / 0 skipped |",
         f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |"),
        ("**3879 tests passing, 0 failed, 0 skipped**",
         f"**{BACKEND} tests passing, 0 failed, 0 skipped**"),
    ])
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3879/3879**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3879 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3879 ·", f"backend {BACKEND} ·")
    s = s.replace("Readiness-gate numbers at this tree: pytest **3879/3879**",
                  f"Readiness-gate numbers at this tree: pytest **{BACKEND}/{BACKEND}**")
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    _swap(REPO / "docker" / "README.md", [
        ("backend **3879 passed**", f"backend **{BACKEND} passed**"),
        ("backend 3879 ·", f"backend {BACKEND} ·"),
        ("expect-lines read **3879/1314/86**, badge 5279",
         f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}"),
        ("runner's expect-lines read **3879/1314/86** (badge 5279)",
         f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})"),
        ("Expected suite totals: backend **3879 passed**",
         f"Expected suite totals: backend **{BACKEND} passed**"),
    ])
    _swap(REPO / "docker" / "run_z_sandbox_tests.sh", [
        ("#   backend pytest 3879 passed", f"#   backend pytest {BACKEND} passed"),
        ("Runs the backend suite (3879)", f"Runs the backend suite ({BACKEND})"),
        ("expect 3879", f"expect {BACKEND}"),
    ])
    _swap(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", [
        ("the runner's expect-lines read **3879/1314/86**",
         f"the runner's expect-lines read **{BACKEND}/1314/86**"),
        ("**3879/1314/86**", f"**{BACKEND}/1314/86**"),
    ])
    _swap(REPO / "docker" / "env_settings_explained.md", [
        ("rows read 3879/1314/86 (badge 5279)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
    ])
    print("status surfaces bumped to", BACKEND, BADGE)


if __name__ == "__main__":
    main()
