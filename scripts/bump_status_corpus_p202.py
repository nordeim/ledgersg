#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P200 header; the P203 escape fix — the script landed after session 409's background matrix had passed its scripts-gate rows)
"""P202 — the corpus bump (the measured matrix moves the ten status surfaces).

The surfaces (the test_no_status_corpus_drift_p84 gate pins them to the
manifest): scripts/status_manifest.json, README.md (the badge + the
intro + the Backend row), CLAUDE.md (the frontend status row), the PAD
+ AGENTS Test Coverage/Breakdown twins, docker/run_z_sandbox_tests.sh
(the expect-lines), docker/README.md (the expected-totals surfaces),
the poster (badge + stat-note + meta), the sandbox SKILL §8, and
DEPLOYMENT §7's expected line.

Run from the repo root:  python3 scripts/bump_status_corpus_p202.py
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3537, 1287, 86
FILES = 155
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3504, "web": 1287, "e2e": 86, "badge": 4877, "files": 155}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P202_TAIL = (
    "the scope-stamped step-up windows [schema rung v1.2.59 ADD COLUMN "
    "ONLY — core.app_user.mfa_step_up_scope, report 7's R5-I2: both "
    "factor arms accept the optional registry-validated scope; the "
    "gate's coverage rule — a window covers its OWN scope plus every "
    "NON-stamped scope, and the two crown jewels (filing/role_grants) "
    "demand a window stamped for themselves; a NULL stamp keeps the "
    "shared model for the ordinary seams and re-steps-up for the "
    "stamped pair — fail-closed, additive, non-breaking; the census "
    "HOLDS at 42/141] + the lock-ladder's atomic rung + the REAL TOTP "
    "cap [report 4's N-4 + report 7's race residue: the rung pick "
    "moves INTO the conditional UPDATE as the shared Case() on the "
    "row's own pre-update lock_count — one statement, atomic per-row, "
    "in BOTH factor arms; the 10th lock lands DEVICE_LOCK_CAP_WINDOW "
    "— the device lock no longer self-clears, the recovery-code path "
    "the only self-service exit, the cap copy's promise since P194 "
    "made TRUE; the passkey arm KEEPS the 24-hour wait at its cap — "
    "no recovery codes exist there, hard-locking would brick the "
    "account] + the hint-cookie Domain knob [SESSION_HINT_COOKIE_"
    "DOMAIN — docker/README row 20's registered closure option 2; "
    "unset keeps the host-only DX posture byte-identical, set = the "
    "JS-readable session_hint morsel carries Domain= so the split-"
    "host web origin can read the marker and the pre-flight refresh "
    "survives a reload; the delete clears under the same domain; the "
    "HttpOnly refresh token stays host-only] + the mypy tests TAIL's "
    "third slice [scripts/annotate_single_line_returns_p202.py — the "
    "single-line-signature class the P199/P200 annotators never "
    "owned: 1449 ' -> None' annotations across 232 files, the pin "
    "4314 -> 3451, the count may never grow]"
)

P202_NOTE = (
    "P202 moved backend 3504 \u2192 3537 (+33 the standing-register "
    "wave's rows [" + P202_TAIL + "]); web_unit 1287 unchanged (the "
    "step-up-prompt rows re-aimed STRONGER — the scope now rides both "
    "ceremony POSTs, pinned by the existing module); e2e 86 unchanged "
    "(the mobile-nav 17/17 standing TailwindCSS v4 verdict re-proven). "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P202 moved backend"):
        m["note"] = P202_NOTE + m["note"]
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
        "(+53 the P201 audit-residual rows [",
        "(+33 the P202 standing-register rows [" + P202_TAIL + "]; (+53 the P201 audit-residual rows [",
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
    print(f"CLAUDE.md: Frontend status row holds (web {WEB} unchanged)")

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
        ".venv/bin/python -m pytest -q        # 3504 passed, 0 failed, 0 skipped (post-P201 — +53 the audit-residual wave's rows [",
        ".venv/bin/python -m pytest -q        # 3537 passed, 0 failed, 0 skipped (post-P202 — +33 the standing-register wave's rows ["
        + P202_TAIL + "]; post-P201 — +53 the audit-residual wave's rows [",
    )
    assert "# 3537 passed, 0 failed, 0 skipped (post-P202 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest line bumped (vitest unchanged)")

    # 8. DEPLOYMENT.md §7's expected pytest line (re-aimed in-step)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        "# expected (post-2026-12-13 P201): 3504 passed, 0 failed, 0 skipped (+53 the p201 audit-residual modules [",
        "# expected (post-2026-12-13 P202): 3537 passed, 0 failed, 0 skipped (+33 the p202 standing-register modules ["
        + P202_TAIL + "]; (+53 the p201 audit-residual modules [",
    )
    assert "# expected (post-2026-12-13 P202): 3537 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line re-aimed (post-P202)")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
