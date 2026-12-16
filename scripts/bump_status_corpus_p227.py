# ruff: noqa: E501
"""P227 corpus bump — the honest arithmetic: 3911 + 36 = 3947;
badge 3947 + 1314 + 86 = 5347. Schema rung v1.2.70 (the fresh-load
seal-clobber fix + the posting_txid immutability arm + the twin's OOS
truth — FUNCTION-BODY ONLY, the census HOLDS at 42/141)."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3947, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P227_TAIL = (
    "the fresh-eyes-audit wave — schema rung v1.2.70 [FUNCTION-BODY "
    "ONLY: the fresh-load seal-clobber fix (the v1.2.68 rung's clock "
    "body executed LAST on a fresh top-to-bottom load and clobbered "
    "the v1.2.69 txid seal — the CRITICAL find, reproduced on a "
    "scratch load; the canonical definition now lives in ONE place, "
    "pinned by tests/security/test_schema_ladder_order_p227.py) + the "
    "posting_txid immutability arm (the app-role re-stamp hole, "
    "tests/security/test_posting_txid_immutability_p227.py) + the "
    "compute_f5_return OOS ordering fix + the is_output alignment "
    "(the p148 pin flip + the pure-OS + mis-coded rows)]; the Python "
    "rows: the router core-seam loudness (V5, "
    "tests/core/test_router_boot_honesty_p227.py), the dashboard "
    "filing-deadline alert truth (V6 — the alert keys off the LAST "
    "ENDED period's due date, previously mathematically unreachable), "
    "the settings semi_annual write-refusal (V7), the box-13 OOS "
    "consumer disclosure (V8 — the derived payload key + the review "
    "note), the tax-code honest remedy texts (V9), the output-encoding "
    "pins (V11, report 2's LSG10-I02)"
)
P227_NOTE = "P227 moved backend 3911 \u2192 3947 (+36 " + P227_TAIL + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.69 \u2192 v1.2.70; the census HOLDS at 42/141. Badge 5311 \u2192 5347. "


def _swap(path: Path, pairs: list[tuple[str, str]]) -> None:
    s = path.read_text()
    for old, new in pairs:
        s = s.replace(old, new)
    path.write_text(s)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P227 moved"):
        m["note"] = P227_NOTE + m["note"]
    m.update({"backend": BACKEND, "web_unit": WEB, "e2e": E2E,
              "badge_total": BADGE, "generated_at": "2026-12-16"})
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: {BACKEND}/{BADGE}")

    _swap(REPO / "README.md", [
        ("tests-5311%20passing", f"tests-{BADGE}%20passing"),
        ("backend%203911%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7"),
        ("**5,311 tests passing**", f"**{BADGE:,} tests passing**"),
        ("(3911 backend +", f"({BACKEND} backend +"),
        ("3911 passed, 0", f"{BACKEND} passed, 0"),
        ("| **Backend Suite** | 3911 passing", f"| **Backend Suite** | {BACKEND} passing"),
        ("5,311 gate-pinned", f"{BADGE:,} gate-pinned"),
        ("v1.2.69", "v1.2.70"),
    ])
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        s = f.read_text()
        s = s.replace("At P226: pytest 3911", f"At P227: pytest {BACKEND}")
        s = s.replace("badge 5311", f"badge {BADGE}")
        s = s.replace("| **Backend (pytest)** | 3911 passed / 0 skipped |",
                      f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |")
        s = s.replace("3911 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        s = s.replace("**5,311 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        s = s.replace("| **Total Passing** | **5,311**", f"| **Total Passing** | **{BADGE:,}**")
        s = s.replace("Total: 5,311", f"Total: {BADGE:,}")
        s = s.replace("schema\n> v1.2.69", "schema\n> v1.2.70")
        s = s.replace("schema v1.2.69", "schema v1.2.70")
        f.write_text(s)
    _swap(REPO / "CLAUDE.md", [
        ("**3911 tests passing", f"**{BACKEND} tests passing"),
        ("3911 backend tests", f"{BACKEND} backend tests"),
        ("| **Database** | v1.2.69 |", "| **Database** | v1.2.70 |"),
    ])
    _swap(REPO / "apps" / "backend" / "README.md", [
        ("**Test Count**: 3911 (manifest-pinned", f"**Test Count**: {BACKEND} (manifest-pinned"),
    ])
    _swap(REPO / "apps" / "backend" / "TESTING.md", [
        ("**Test Count**: 3911", f"**Test Count**: {BACKEND}"),
    ])
    _swap(REPO / "docs" / "DEPLOYMENT.md", [
        ("3911 passed", f"{BACKEND} passed"),
        ("# expected (post-2026-12-16 P226): 3911 passed", f"# expected (post-2026-12-16 P227): {BACKEND} passed"),
    ])
    _swap(REPO / "API_CLI_Usage_Guide.md", [
        ("| **Backend (pytest)** | 3911 passed / 0 skipped |",
         f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |"),
        ("**3911 tests passing, 0 failed, 0 skipped**",
         f"**{BACKEND} tests passing, 0 failed, 0 skipped**"),
    ])
    s = (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").read_text()
    s = s.replace("pytest **3911/3911**", f"pytest **{BACKEND}/{BACKEND}**")
    s = s.replace("# 3911 passed", f"# {BACKEND} passed")
    s = s.replace("backend 3911 ·", f"backend {BACKEND} ·")
    s = s.replace("Readiness-gate numbers at this tree: pytest **3911/3911**",
                  f"Readiness-gate numbers at this tree: pytest **{BACKEND}/{BACKEND}**")
    (REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md").write_text(s)
    _swap(REPO / "docker" / "README.md", [
        ("backend **3911 passed**", f"backend **{BACKEND} passed**"),
        ("backend 3911 ·", f"backend {BACKEND} ·"),
        ("expect-lines read **3911/1314/86**, badge 5311",
         f"expect-lines read **{BACKEND}/1314/86**, badge {BADGE}"),
        ("runner's expect-lines read **3911/1314/86** (badge 5311)",
         f"runner's expect-lines read **{BACKEND}/1314/86** (badge {BADGE})"),
        ("Expected suite totals: backend **3911 passed**",
         f"Expected suite totals: backend **{BACKEND} passed**"),
    ])
    _swap(REPO / "docker" / "run_z_sandbox_tests.sh", [
        ("#   backend pytest 3911 passed", f"#   backend pytest {BACKEND} passed"),
        ("Runs the backend suite (3911)", f"Runs the backend suite ({BACKEND})"),
        ("expect 3911", f"expect {BACKEND}"),
    ])
    _swap(REPO / "docker" / "z-sandbox-tests-execution_SKILL.md", [
        ("the runner's expect-lines read **3911/1314/86**",
         f"the runner's expect-lines read **{BACKEND}/1314/86**"),
        ("**3911/1314/86**", f"**{BACKEND}/1314/86**"),
    ])
    _swap(REPO / "docker" / "env_settings_explained.md", [
        ("rows read 3911/1314/86 (badge 5311)", f"rows read {BACKEND}/1314/86 (badge {BADGE})"),
    ])
    # the poster: the tile (+ the data-n attr) + the schema versions +
    # the sprint label + the latest-plan links + the footer stamp
    _swap(REPO / "docs" / "ledgersg_poster.html", [
        ("5,311", f"{BADGE:,}"),
        ('data-n="5311"', f'data-n="{BADGE}"'),
        ("P226", "P227"),
        ("v1.2.69", "v1.2.70"),
        ("1.2.69", "1.2.70"),
        ("generated 2026-12-11", "generated 2026-12-16"),
    ])
    # the Hostinger skill's end-state figures
    _swap(REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md", [
        ("3911 backend", f"{BACKEND} backend"),
        ("badge 5311", f"badge {BADGE}"),
        ("v1.2.69", "v1.2.70"),
    ])
    print("status surfaces bumped to", BACKEND, BADGE)


if __name__ == "__main__":
    main()
