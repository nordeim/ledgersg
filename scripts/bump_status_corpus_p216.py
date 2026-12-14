# ruff: noqa: E501
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3791, 1314, 86
FILES = 160
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3777, "web": 1314, "e2e": 86, "badge": 5177, "files": 160}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P216_TAIL = (
    "the truth-corpus + payment-evidence-bounds wave — the six 2026-12-14 "
    "round-10 audit reports (docs/Independent_Code_Review_Audit_Report_2026-12-14_{1..6}.md) "
    "validated at the live tree with the full baseline matrix green; their four actionable residuals closed: "
    "(1) the truth-corpus drift family (R10-L3/R10-L6/LSG-08/L-04) — the CURRENT-status surfaces the p84 gate "
    "did NOT pin re-aimed at the manifest/schema-header/pyproject truth sources (the AGENTS.md + PAD headers' "
    "P201-era sentence, the PAD's Total-Passing 4,110/Django 6.0.10/39-objects rows, the CLAUDE backend row's "
    "1642/v1.2.11 figures, the README roadmap's unchecked 2FA/MFA row — the MFA family shipped since P136) + "
    "the p216 gate pins every one of them shut; "
    "(2) the three {value!r} repr-leak sites (R10-L2) — return_service.py lines 2641/2727/2887 moved to the "
    "plain {value!s} rendering the P206 sibling uses; "
    "(3) the IGDS whole-dollar presentation tail (report-4 L-05) — boxes 18/19/20 join _WHOLE_DOLLAR_BOXES "
    "(IRAS: only Boxes 6 and 7 carry cents; the exact figures stay in `boxes`); "
    "(4) the payment-date upper bound (report-6 R10-M3's date half) — GSTReturnPaymentSerializer + the "
    "pay_return parity seam refuse a future settlement date (the typed future_dated_payment refusal); "
    "the standing gate tests/security/test_truth_corpus_payment_bounds_p216.py (14 rows) pins all four "
    "families; NO schema rung — v1.2.65 holds, the census holds at 42/141; the dev/demo posture family "
    "IGNORED per the owner's standing instruction"
)

P216_NOTE = (
    "P216 moved backend 3777 \u2192 3791 (+14 "
    + P216_TAIL
    + "); vitest holds at 1314; e2e holds at 86. Badge 5177 \u2192 5191. "
)


def main() -> None:
    # 0. the manifest
    m = json.loads(MANIFEST.read_text())
    if "note" in m and not m["note"].startswith("P216 moved"):
        m["note"] = P216_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-14",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: backend={BACKEND} web={WEB} e2e={E2E} badge={BADGE}")

    # 1. README.md — the badge + the Test-Suites intro + the Backend row
    readme = REPO / "README.md"
    src = readme.read_text()
    src = src.replace("badge/total-5177", f"badge/total-{BADGE}")
    src = src.replace("**5,177** tests passing", f"**{BADGE:,}** tests passing")
    src = src.replace("3777 backend", f"{BACKEND} backend")
    src = src.replace("**3,777** backend", f"**{BACKEND:,}** backend")
    readme.write_text(src)
    print(f"README: badge {BADGE}")

    # 2. AGENTS.md + the PAD header sentence (the wave's own convention)
    for rel in ("AGENTS.md", "Project_Architecture_Document.md"):
        f = REPO / rel
        src = f.read_text()
        src = src.replace("At P216: pytest 3787", f"At P216: pytest {BACKEND}")
        src = src.replace("badge 5187", f"badge {BADGE}")
        f.write_text(src)
    print(f"headers: At P216: pytest {BACKEND} · badge {BADGE}")

    # 3. CLAUDE.md backend row
    claude = REPO / "CLAUDE.md"
    src = claude.read_text()
    src = src.replace("**3777 tests passing", f"**{BACKEND} tests passing")
    claude.write_text(src)
    print(f"CLAUDE: backend row {BACKEND}")

    # 4. DEPLOYMENT.md §7 expected output comment
    dep = REPO / "docs" / "DEPLOYMENT.md"
    src = dep.read_text()
    src = src.replace("3777 passed", f"{BACKEND} passed")
    dep.write_text(src)
    print(f"DEPLOYMENT: {BACKEND} passed")


if __name__ == "__main__":
    main()
