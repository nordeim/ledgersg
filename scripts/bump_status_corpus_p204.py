#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P200 header)
"""P204 — the corpus bump (the measured matrix moves the ten status surfaces).

The surfaces (the test_no_status_corpus_drift_p84 gate pins them to the
manifest): scripts/status_manifest.json, README.md (the badge + the
intro + the Backend row), CLAUDE.md (the frontend status row), the PAD
+ AGENTS Test Coverage/Breakdown twins, docker/run_z_sandbox_tests.sh
(the expect-lines), docker/README.md (the expected-totals surfaces),
the poster (badge + stat-note + meta), the sandbox SKILL §8, and
DEPLOYMENT §7's expected line.

Run from the repo root:  python3 scripts/bump_status_corpus_p204.py
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3579, 1306, 86
FILES = 158
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3567, "web": 1297, "e2e": 86, "badge": 4950, "files": 156}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P204_TAIL = (
    "the regime-evidence wave [the P203 forward register's snapshot rows, TDD-first: schema rung v1.2.61 ADD COLUMN ONLY x5 on gst.threshold_snapshot (registration_regime + rc_imported_services_value + ovr_b2c_remote_value + ovr_global_turnover_declared + regime_alert_level — the class evidence alongside the domestic reads; the census HOLDS at 42/141) + the record_snapshot regime dispatch (the RC CY imported read / the OVR B2C slice + the declared global; the domestic columns keep their meaning for every org — zero drift) + the two API snapshot bodies' five additive keys + the quote-to-invoice conversion's supply-class carry (a REMOTE_SERVICE quote converts REMOTE_SERVICE — the class-loss rider) + the rls_smoke self-contained verify channel (the daemon-family candidates + the tail-grep resend doctrine — the token_used false-FAIL closed)]"
)

P204_NOTE = (
    "P204 moved backend 3567 \u2192 3579 (+12 the regime-evidence wave's rows ["
    + P204_TAIL + "]); web_unit 1297 \u2192 1306 (+9: the supply-class payload "
    "module's six builder/schema rows + the NEW invoice-form select module's "
    "three rows); e2e 86 unchanged (the mobile-nav 17/17 standing TailwindCSS "
    "v4 verdict re-proven). The mypy tests TAIL: the committed probe's "
    "literal-default classification predicate repaired at the root (the "
    "coincidence match that mislabeled refused defs as candidates), the "
    "honest tail re-measures EMPTY, the pin HOLDS at 3441 \u2014 the count "
    "may never grow. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P204 moved backend"):
        m["note"] = P204_NOTE + m["note"]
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
        "(+30 the P203 RC/OVR regime rows [",
        "(+12 the P204 regime-evidence rows [" + P204_TAIL + "]; (+30 the P203 RC/OVR regime rows [",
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
        ".venv/bin/python -m pytest -q        # 3567 passed, 0 failed, 0 skipped (post-P203 — +30 the RC/OVR regime wave's rows [",
        ".venv/bin/python -m pytest -q        # 3579 passed, 0 failed, 0 skipped (post-P204 — +12 the regime-evidence wave's rows ["
        + P204_TAIL + "]; post-P203 — +30 the RC/OVR regime wave's rows [",
    )
    t = t.replace(
        "# 1297 passed (156 files) (post-P203",
        "# 1306 passed (158 files) (post-P204 — +9 the P204 rows: "
        "the supply-class payload module's six builder/schema rows + "
        "the NEW invoice-form select module's three rows; post-P203",
    )
    assert "# 3579 passed, 0 failed, 0 skipped (post-P204 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    assert "# 1306 passed (158 files)" in t, (
        "the sandbox SKILL's §8 vitest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 8. DEPLOYMENT.md §7's expected pytest line (re-aimed in-step)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        "# expected (post-2026-12-13 P203): 3567 passed, 0 failed, 0 skipped (+30 the p203 RC/OVR regime modules [",
        "# expected (post-2026-12-13 P204): 3579 passed, 0 failed, 0 skipped (+12 the p204 regime-evidence modules ["
        + P204_TAIL + "]; (+30 the p203 RC/OVR regime modules [",
    )
    assert "# expected (post-2026-12-13 P204): 3579 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line re-aimed (post-P204)")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
