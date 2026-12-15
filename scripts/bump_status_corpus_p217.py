# ruff: noqa: E501
"""P217 corpus bump — backend 3791 → 3807 (+16), badge 5191 → 5207."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3807, 1314, 86
FILES = 160
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P217_TAIL = (
    "the invoicing-truth + settings-surface wave — the four 2026-12-15 audit reports "
    "(docs/Independent_Code_Review_Audit_Report_2026-12-15_{1..4}.md) validated at the live tree "
    "with the full baseline matrix green (pytest 3791 · vitest 1314 · e2e:full 86 first-run clean · "
    "the mobile-nav family 13/13 live — NO TailwindCSS v4 bug, the fifth consecutive live proof); "
    "their five actionable code-level residuals closed TDD-first: "
    "(1) the DocumentSummaryView AR/AP split (A3-M01) — total_outstanding re-derived through the "
    "dashboard service's own _netted_outstanding semantics (the CN nets the AR figure, payables "
    "reported separately as total_outstanding_ap, the CN never counts overdue); "
    "(2) the manual-journal guard narrowing (A3-M02/LSG-M08) — the seeded equity class (3000/3200) "
    "posts (the sanctioned opening-capital path); the GST pair + controls + retained earnings stay "
    "refused; "
    "(3) the IntegrityError constraint-name mapping (A3-L03/LSG-L04) — only organisation_uen_key "
    "maps to the UEN field error, every other violation surfaces the typed integrity_refused; "
    "(4) the CN-against-DRAFT refusal (A3-L01) — the original must be post-approval; "
    "(5) the gst_dereg_date settings surface (LSG-M02) — the field joins the settings GET + PATCH "
    "(step-up-gated under the GST-critical family, set-requires-gst_registered); "
    "the standing gate tests/invoicing/test_summary_journal_org_truth_p217.py (16 rows) pins all "
    "five families; NO schema rung — v1.2.65 holds, the census holds at 42/141; the dev/demo "
    "posture family IGNORED per the owner's standing instruction"
)

P217_NOTE = (
    "P217 moved backend 3791 \u2192 3807 (+16 " + P217_TAIL + "); vitest holds at 1314; "
    "e2e holds at 86. Badge 5191 \u2192 5207. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if "note" in m and not m["note"].startswith("P217 moved"):
        m["note"] = P217_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-15",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: backend={BACKEND} web={WEB} e2e={E2E} badge={BADGE}")

    readme = REPO / "README.md"
    src = readme.read_text()
    src = src.replace("badge/total-5191", f"badge/total-{BADGE}")
    src = src.replace("**5,191 tests passing", f"**{BADGE:,} tests passing")
    src = src.replace("(3791 backend +", f"({BACKEND} backend +")
    src = src.replace("3791 passed, 0", f"{BACKEND} passed, 0")
    src = src.replace("backend%203791%20%C2%B7", f"backend%20{BACKEND}%20%C2%B7")
    readme.write_text(src)
    print(f"README: badge {BADGE}")

    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        src = f.read_text()
        src = src.replace("At P216: pytest 3791", f"At P217: pytest {BACKEND}")
        src = src.replace("badge 5191", f"badge {BADGE}")
        src = src.replace("3791 Backend + 1314 Frontend", f"{BACKEND} Backend + 1314 Frontend")
        src = src.replace("**5,191 Tests Passing**", f"**{BADGE:,} Tests Passing**")
        src = src.replace("| **Total Passing** | **5,191**", f"| **Total Passing** | **{BADGE:,}**")
        f.write_text(src)
    print(f"headers: At P217: pytest {BACKEND} · badge {BADGE}")

    claude = REPO / "CLAUDE.md"
    src = claude.read_text()
    src = src.replace("**3777 tests passing", f"**{BACKEND} tests passing")
    claude.write_text(src)

    dep = REPO / "docs" / "DEPLOYMENT.md"
    src = dep.read_text()
    src = src.replace("3777 passed", f"{BACKEND} passed")
    dep.write_text(src)

    runner = REPO / "docker" / "run_z_sandbox_tests.sh"
    src = runner.read_text()
    src = src.replace("Runs the backend suite (3791)", f"Runs the backend suite ({BACKEND})")
    src = src.replace("expect 3791", f"expect {BACKEND}")
    runner.write_text(src)

    skill = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    src = skill.read_text()
    src = src.replace("pytest -q        # 3791 passed", f"pytest -q        # {BACKEND} passed")
    skill.write_text(src)
    print("surfaces re-aimed")


if __name__ == "__main__":
    main()
