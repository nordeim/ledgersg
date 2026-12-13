#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P200 header)
"""P203 — the corpus bump (the measured matrix moves the ten status surfaces).

The surfaces (the test_no_status_corpus_drift_p84 gate pins them to the
manifest): scripts/status_manifest.json, README.md (the badge + the
intro + the Backend row), CLAUDE.md (the frontend status row), the PAD
+ AGENTS Test Coverage/Breakdown twins, docker/run_z_sandbox_tests.sh
(the expect-lines), docker/README.md (the expected-totals surfaces),
the poster (badge + stat-note + meta), the sandbox SKILL §8, and
DEPLOYMENT §7's expected line.

Run from the repo root:  python3 scripts/bump_status_corpus_p203.py
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3567, 1297, 86
FILES = 156
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3537, "web": 1287, "e2e": 86, "badge": 4910, "files": 155}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P203_TAIL = (
    "the RC/OVR regime wave [the ADR-P202 execution contract, TDD-first: schema rung v1.2.60 ADD COLUMN ONLY x2 — core.organisation.gst_registration_regime (the NONE/DOMESTIC/RC/OVR vocabulary, at most one class per org) + invoicing.document.supply_class (the STANDARD/IMPORTED_SERVICE/IMPORTED_LVG/REMOTE_SERVICE/LVG vocabulary — the two assessables' flags at the document grain; the census HOLDS at 42/141) + the regime monitors (compute_rc_liability — the purchase-side imported-classes read vs the S$1M 12-month threshold [IRAS e-Tax Guide GST: Reverse Charge 10th ed. section 10.1.1, cited-then-coded]; compute_ovr_liability — the sales-side B2C slice vs S$100K [the section 3.2 non-GST-registered SG-customer test] with the global figure ALWAYS operator-declared; compute_registration_liability — the regime-aware turnover-status dispatch) + the two declaration policy keys (rc_imported_services_forecast + ovr_global_turnover_declared — the P182 forecast shape verbatim) + the settings PATCH's step-up rider (the GST-critical subset) + the web registration-class card + the reports banner's regime-aware copy]"
)


P203_NOTE = (
    "P203 moved backend 3537 \u2192 3567 (+30 the RC/OVR regime wave's rows ["
    + P203_TAIL + "]); web_unit 1287 \u2192 1297 (+10: the turnover-banner "
    "module's five P203 regime rows + the NEW registration-class card "
    "module's five rows); e2e 86 unchanged (the mobile-nav 17/17 standing "
    "TailwindCSS v4 verdict re-proven). The mypy tests fourth slice: the "
    "committed probe's scope-aware body visitor repaired in-step (the "
    "always-True mis-measurement found live), the literal-default class "
    "annotated, the pin 3451 \u2192 3441 — the count may never grow. "
)




def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P203 moved backend"):
        m["note"] = P203_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-13",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: backend={BACKEND} web={WEB} e2e={E2E} badge={BADGE}")

    # 1. README.md — the badge surfaces + the intro + the Backend row
    p = REPO / "README.md"
    t = p.read_text()
    old_enc = (
        f"tests-{OLD['badge']}%20passing%20(backend%20{OLD['backend']}%20%C2%B7%20"
        f"web%20{OLD['web']}%20%C2%B7%20e2e%20{OLD['e2e']})"
    )
    new_enc = (
        f"tests-{BADGE}%20passing%20(backend%20{BACKEND}%20%C2%B7%20"
        f"web%20{WEB}%20%C2%B7%20e2e%20{E2E})"
    )
    assert old_enc in t, "the README badge's encoded old shape is missing"
    t = t.replace(old_enc, new_enc)
    t = t.replace(
        f"multiple layers with **{OLD['badge']:,} tests passing** "
        f"({OLD['backend']} backend + {OLD['web']} frontend unit + {OLD['e2e']} e2e:",
        f"multiple layers with **{BADGE:,} tests passing** "
        f"({BACKEND} backend + {WEB} frontend unit + {E2E} e2e:",
    )
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped",
    )
    t = t.replace(
        "(+33 the P202 standing-register rows [",
        "(+30 the P203 RC/OVR regime rows [" + P203_TAIL + "]; (+33 the P202 standing-register rows [",
    )
    assert f"tests-{BADGE}%20passing" in t
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t
    p.write_text(t)
    print("README.md: badge + intro + Backend row bumped")

    # 2. CLAUDE.md — the frontend status row
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    if f"16 pages, {OLD['web']} unit + 86 e2e tests" in t:
        t = t.replace(
            f"16 pages, {OLD['web']} unit + 86 e2e tests",
            f"16 pages, {WEB} unit + 86 e2e tests",
        )
        p.write_text(t)
    t = p.read_text()
    assert f"16 pages, {WEB} unit + 86 e2e tests" in t
    print(f"CLAUDE.md: Frontend status row bumped (web {WEB})")

    # 3. PAD + AGENTS — the Test Coverage row + the Test Breakdown twins
    for name in ("Project_Architecture_Document.md", "AGENTS.md"):
        p = REPO / name
        t = p.read_text()
        t = t.replace(
            f"**{OLD['badge']:,} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
            f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
        )
        t = t.replace(
            f"| **Backend (pytest)** | {OLD['backend']} passed / 0 skipped |",
            f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |",
        )
        t = t.replace(
            f"| **Frontend Unit** | {OLD['web']} ({OLD['files']} files)",
            f"| **Frontend Unit** | {WEB} ({FILES} files)",
        )
        t = t.replace(
            f"| **Total Passing** | **{OLD['badge']:,}** |",
            f"| **Total Passing** | **{BADGE:,}** |",
        )
        assert (
            f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e "
            in t
        ), f"the {name} Test Coverage row must carry the new split"
        assert f"| **Frontend Unit** | {WEB} ({FILES} files)" in t, (
            f"the {name} Frontend Unit row must carry the measured count"
        )
        p.write_text(t)
        print(f"{name}: Test Coverage + Test Breakdown rows bumped")

    # 4. the z-sandbox mirror's expect-lines
    p = REPO / "docker" / "run_z_sandbox_tests.sh"
    t = p.read_text()
    t = t.replace(
        f"#   3. Runs the backend suite ({OLD['backend']}) from the MOUNTED tree",
        f"#   3. Runs the backend suite ({BACKEND}) from the MOUNTED tree",
    )
    t = t.replace(
        f"#   backend pytest {OLD['backend']} passed · vitest {OLD['web']} passed · e2e {E2E} passed",
        f"#   backend pytest {BACKEND} passed · vitest {WEB} passed · e2e {E2E} passed",
    )
    t = t.replace(
        f'log "backend suite — pytest from /repo/apps/backend (expect {OLD["backend"]} passed)"',
        f'log "backend suite — pytest from /repo/apps/backend (expect {BACKEND} passed)"',
    )
    t = t.replace(
        f'log "web suite — vitest from /app (expect {OLD["web"]} passed)"',
        f'log "web suite — vitest from /app (expect {WEB} passed)"',
    )
    assert f"expect {BACKEND} passed" in t and f"expect {WEB} passed" in t, (
        "the runner's expect-lines must carry the measured counts"
    )
    p.write_text(t)
    print("docker/run_z_sandbox_tests.sh: expect-lines bumped")

    # 5. the docker README's expected-totals surfaces
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Backend (expect {OLD['backend']} passed — the manifest's own count, see below)",
        f"### Backend (expect {BACKEND} passed — the manifest's own count, see below)",
    )
    t = t.replace(
        f"Expected suite totals: backend **{OLD['backend']} passed** · web **{OLD['web']}\npassed ({OLD['files']} files)**",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{WEB}\npassed ({FILES} files)**",
    )
    t = t.replace(
        f"Expected suite totals: backend **{OLD['backend']} passed** · web **{OLD['web']} passed ({OLD['files']} files)**",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{WEB} passed ({FILES} files)**",
    )
    assert f"### Backend (expect {BACKEND} passed" in t, (
        "the docker README's backend expect header must carry the measured count"
    )
    p.write_text(t)
    print("docker/README.md: expected-totals surfaces bumped")

    # 6. the poster — the badge + the stat-note counts + the meta description
    p = REPO / "docs" / "ledgersg_poster.html"
    t = p.read_text()
    t = t.replace(
        f"backend {OLD['backend']} · web {OLD['web']} · e2e {E2E} (15 always + 71 gated) · badge {OLD['badge']}.",
        f"backend {BACKEND} · web {WEB} · e2e {E2E} (15 always + 71 gated) · badge {BADGE}.",
    )
    t = t.replace(
        f"{OLD['backend']:,} backend (pytest) · {OLD['web']:,} web (Vitest) · {E2E} end-to-end (Playwright: 15 always + 71 backend-gated)",
        f"{BACKEND:,} backend (pytest) · {WEB:,} web (Vitest) · {E2E} end-to-end (Playwright: 15 always + 71 backend-gated)",
    )
    t = t.replace(
        f'<b class="num" data-n="{OLD["badge"]}" data-final="{OLD["badge"]:,}"',
        f'<b class="num" data-n="{BADGE}" data-final="{BADGE:,}"',
    )
    t = t.replace(
        f"RLS multi-tenancy and {OLD['badge']:,} gate-pinned tests.",
        f"RLS multi-tenancy and {BADGE:,} gate-pinned tests.",
    )
    assert f' data-n="{BADGE}"' in t, "the poster's badge counter must carry the new total"
    assert f"{BADGE:,} gate-pinned tests" in t, (
        "the poster's meta description must carry the manifest badge "
        "(the p191 claims-wording gate)"
    )
    p.write_text(t)
    print("poster: badge + stat-note + meta-description bumped")

    # 7. the sandbox SKILL's §8 pytest + vitest lines
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        ".venv/bin/python -m pytest -q        # 3537 passed, 0 failed, 0 skipped (post-P202 — +33 the standing-register wave's rows [",
        ".venv/bin/python -m pytest -q        # 3567 passed, 0 failed, 0 skipped (post-P203 — +30 the RC/OVR regime wave's rows ["
        + P203_TAIL + "]; post-P202 — +33 the standing-register wave's rows [",
    )
    t = t.replace(
        "# 1287 passed (155 files) (post-P194",
        "# 1297 passed (156 files) (post-P203 — +10 the P203 rows: "
        "the turnover-banner module's five regime rows + the NEW "
        "registration-class card module's five rows; post-P194",
    )
    assert "# 3567 passed, 0 failed, 0 skipped (post-P203 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    assert "# 1297 passed (156 files)" in t, (
        "the sandbox SKILL's §8 vitest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 8. DEPLOYMENT.md §7's expected pytest line (re-aimed in-step)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        "# expected (post-2026-12-13 P202): 3537 passed, 0 failed, 0 skipped (+33 the p202 standing-register modules [",
        "# expected (post-2026-12-13 P203): 3567 passed, 0 failed, 0 skipped (+30 the p203 RC/OVR regime modules ["
        + P203_TAIL + "]; (+33 the p202 standing-register modules [",
    )
    assert "# expected (post-2026-12-13 P203): 3567 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line re-aimed (post-P203)")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
