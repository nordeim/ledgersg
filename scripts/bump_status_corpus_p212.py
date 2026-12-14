#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P212 headers)
"""P212 — the corpus bump (the measured matrix moves the ten status surfaces).

The surfaces (the test_no_status_corpus_drift_p84 gate pins them to the
manifest): scripts/status_manifest.json, README.md (the badge + the
intro + the Backend row + the expected-output comment), CLAUDE.md (the
frontend status row), the PAD + AGENTS Test Coverage/Breakdown twins,
docker/run_z_sandbox_tests.sh (the expect-lines), docker/README.md
(the expected-totals surfaces), the poster (badge + stat-note + meta),
the sandbox SKILL §8, and DEPLOYMENT §7's expected line.

Run from the repo root:  python3 scripts/bump_status_corpus_p212.py
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3742, 1314, 86
FILES = 160
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3739, "web": 1314, "e2e": 86, "badge": 5139, "files": 160}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P212_TAIL = (
    "the dependency-security wave — the standing pip-audit posture check re-run at the P211 tree surfaced SEVEN CVEs in exactly one package, django 6.0.10 (CVE-2026-132092 the range/in-lookup SQL-injection row, -132809 and -124827 the gis pair inert here, -127929 and -119642 the admin changelist pair inert in production, -115868 truncatechars_html, -125673 UpdateCacheMiddleware — every one fixed in the same-line 6.0.11 patch release): the pyproject bump django==6.0.10 to django==6.0.11 + the venv reinstall (pip-audit re-proven 0 known vulnerabilities; npm audit 0, prod + full) + the standing gate tests/security/test_dependency_security_floor_p212.py (the CVE floor row + the manifest-venv coherence row + the floor-constant self-check); NO schema rung — v1.2.65 holds, the census HOLDS at 42/141"
)

P212_NOTE = (
    "P212 moved backend 3739 \u2192 3742 (+3 "
    + P212_TAIL
    + "); vitest holds at 1314; e2e holds at 86. Badge 5139 \u2192 5142. "
)


def main() -> None:
    # 0. the manifest
    m = json.loads(MANIFEST.read_text())
    if "note" in m and not m["note"].startswith("P212 moved"):
        m["note"] = P212_NOTE + m["note"]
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
    # the expected-output comment's wave chain (the P212 row prepended)
    t = t.replace(
        f"# Expected output (post-2026-12-14 P211): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# Expected output (post-2026-12-14 P212): {BACKEND} passed, 0 failed, 0 skipped",
        1,
    )
    t = t.replace(
        "(+13 the p211 security-notification modules [",
        "(+3 the p212 dependency-security floor modules ["
        + P212_TAIL
        + "]; (+13 the p211 security-notification modules [",
        1,
    )
    assert f"tests-{BADGE}%20passing" in t
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t
    assert f"{BACKEND} passed, 0 failed, 0 skipped" in t, (
        "the README expected-output comment must carry the measured count"
    )
    p.write_text(t)
    print("README.md: badge + intro + Backend row + expected comment bumped")

    # 2. CLAUDE.md — the frontend status row (web count unchanged; verify)
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    assert f"16 pages, {WEB} unit + 86 e2e tests" in t
    print(f"CLAUDE.md: Frontend status row verified (web {WEB})")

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

    # 4. the z-sandbox mirror's expect-lines (already re-aimed in-step; verify)
    p = REPO / "docker" / "run_z_sandbox_tests.sh"
    t = p.read_text()
    t = t.replace(
        f"#   3. Runs the backend suite ({OLD['backend']}) from the MOUNTED tree",
        f"#   3. Runs the backend suite ({BACKEND}) from the MOUNTED tree",
    )
    t = t.replace(
        f"#   backend pytest {OLD['backend']} passed · vitest {OLD['web']} passed · e2e {E2E} passed",
        f"#   backend pytest {BACKEND} passed · vitest {OLD['web']} passed · e2e {E2E} passed",
    )
    t = t.replace(
        f'log "backend suite — pytest from /repo/apps/backend (expect {OLD["backend"]} passed)"',
        f'log "backend suite — pytest from /repo/apps/backend (expect {BACKEND} passed)"',
    )
    assert f"expect {BACKEND} passed" in t and f"expect {WEB} passed" in t, (
        "the runner's expect-lines must carry the measured counts"
    )
    p.write_text(t)
    print("docker/run_z_sandbox_tests.sh: expect-lines verified")

    # 5. the docker README's expected-totals surfaces
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Backend (expect {OLD['backend']} passed — the manifest's own count, see below)",
        f"### Backend (expect {BACKEND} passed — the manifest's own count, see below)",
    )
    t = t.replace(
        f"Expected suite totals: backend **{OLD['backend']} passed** · web **{OLD['web']}\npassed ({OLD['files']} files)**",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{OLD['web']}\npassed ({FILES} files)**",
    )
    t = t.replace(
        f"Expected suite totals: backend **{OLD['backend']} passed** · web **{OLD['web']} passed ({OLD['files']} files)**",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{OLD['web']} passed ({FILES} files)**",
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

    # 7. the sandbox SKILL's §8 pytest line (vitest unchanged at 1314)
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        f".venv/bin/python -m pytest -q        # {OLD['backend']} passed, 0 failed, 0 skipped (post-P211 — +13 the out-of-band security-notification wave's rows [",
        f".venv/bin/python -m pytest -q        # {BACKEND} passed, 0 failed, 0 skipped (post-P212 — +3 the dependency-security floor rows ["
        + P212_TAIL + "]; post-P211 — +13 the out-of-band security-notification wave's rows [",
        1,
    )
    assert f"# {BACKEND} passed, 0 failed, 0 skipped (post-P212 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    assert "# 1314 passed (160 files)" in t, (
        "the sandbox SKILL's §8 vitest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest line bumped (vitest unchanged at 1314)")

    # 8. DEPLOYMENT.md §7's expected pytest line (re-aimed in-step)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        f"# expected (post-2026-12-14 P211): {OLD['backend']} passed, 0 failed, 0 skipped (+13 the p211 security-notification modules [",
        f"# expected (post-2026-12-14 P212): {BACKEND} passed, 0 failed, 0 skipped (+3 the p212 dependency-security floor modules ["
        + P212_TAIL + "]; (+13 the p211 security-notification modules [",
        1,
    )
    assert (
        f"# expected (post-2026-12-14 P212): {BACKEND} passed, 0 failed, 0 skipped"
        in t
    ), "the DEPLOYMENT §7 expected line must carry the measured count"
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line re-aimed (post-P212)")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
