#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P184 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P184 suite counts: backend 3094 -> 3106 (+12 the M-01
audit-criticality rows [audit 2's M-01, the standing register's
head]: the new test_mfa_emit_criticality_p184 module's 12 rows [the
four classification rows — the critical kwarg per lifecycle action;
the four rollback rows — the surgical fault-injection, the state
asserted unchanged; the two fail-open pins — the LOGIN/MFA_STEP_UP
residual-availability minute; the two happy-path rows — critical is
not fragile]); web 1234 UNCHANGED; e2e 86 UNCHANGED; the web file
count UNCHANGED at 150 (a backend-only cycle). badge_total computed
here, never hand-typed (the P84 doctrine). NO schema rung (v1.2.49
holds; the census holds at 39/129/34); NO API contract change (the
guide stays 3.98.0 — the emission contract is service-internal).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3106, 1234, 86
FILES = 150
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3094, "web": 1234, "e2e": 86, "badge": 4414, "files": 150}

MANIFEST = REPO / "scripts" / "status_manifest.json"

P184_NOTE = (
    "P184 moved backend 3094 → 3106 (+12 the M-01 audit-criticality rows "
    "[audit 2's M-01, the standing register's head — the four MFA lifecycle "
    "emissions (MFA_ENABLED / MFA_DISABLED / MFA_PASSKEY_ADDED / "
    "MFA_PASSKEY_REMOVED) ride critical=True inside each lifecycle method's "
    "ONE transaction.atomic() block: the mutation and its audit row commit "
    "together or not at all (the P126 membership model); the LOGIN/MFA_STEP_UP "
    "observability words stay fail-open (the audit's own residual-availability "
    "arm, minuted); NO schema rung, NO API contract change — v1.2.49 + 3.98.0 "
    "hold, the census UNCHANGED at 39/129/34]), web_unit 1234 unchanged, "
    "e2e 86 unchanged. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P184 moved backend"):
        m["note"] = P184_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-11",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: backend={BACKEND} web={WEB} e2e={E2E} badge={BADGE}")

    # 1. README.md — the badge surfaces + the Backend Suite row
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
    assert old_enc in t, "the README badge anchor is missing"
    t = t.replace(old_enc, new_enc)
    t = t.replace(
        f"**{OLD['badge']:,} tests passing** ({OLD['backend']} backend + {OLD['web']} frontend unit + {OLD['e2e']} e2e: 15 always + 71 backend-gated)",
        f"**{BADGE:,} tests passing** ({BACKEND} backend + {WEB} frontend unit + {E2E} e2e: 15 always + 71 backend-gated)",
    )
    assert (
        f"**{BADGE:,} tests passing** ({BACKEND} backend + {WEB} frontend unit + {E2E} e2e: 15 always + 71 backend-gated)"
        in t
    ), "the Test Suites intro must carry the new split"
    # the Backend-row bump: the P184 note prepends the standing note
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+12 the P184 M-01 audit-criticality rows [audit 2's M-01, the standing register's head — the four MFA lifecycle emissions (MFA_ENABLED/MFA_DISABLED/MFA_PASSKEY_ADDED/MFA_PASSKEY_REMOVED) ride critical=True inside each lifecycle method's ONE transaction.atomic() block: the mutation and its audit row commit together or not at all, the P126 membership model; the LOGIN/MFA_STEP_UP observability words stay fail-open — the audit's own residual-availability arm, minuted; NO schema rung, NO API change — v1.2.49 + the guide 3.98.0 hold, the census UNCHANGED at 39/129/34]; ",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Backend row bumped")

    # 2. CLAUDE.md — the frontend row UNCHANGED this cycle (web counts
    #    did not move); nothing to edit.

    # 3. PAD — the Test Coverage row (the Test-Breakdown twin's
    #    Frontend Unit row is unchanged)
    p = REPO / "Project_Architecture_Document.md"
    t = p.read_text()
    t = t.replace(
        f"**{OLD['badge']:,} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    )
    assert (
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e "
        in t
    ), "the PAD Test Coverage row must carry the new split"
    p.write_text(t)
    print("PAD: Test Coverage row bumped")

    # 4. AGENTS.md — the Key-Metrics twin
    p = REPO / "AGENTS.md"
    t = p.read_text()
    t = t.replace(
        f"**{OLD['badge']:,} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    )
    assert (
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e "
        in t
    ), "the AGENTS Key-Metrics row must carry the new split"
    p.write_text(t)
    print("AGENTS.md: Key-Metrics twin bumped")

    # 5. the z-sandbox mirror's expect-lines (the count-parity gate's
    #    own doctrine: the runner's + README's expected totals track
    #    THIS manifest).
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
    assert f"expect {BACKEND} passed" in t and f"expect {WEB} passed" in t, (
        "the runner's expect-lines must carry the measured counts"
    )
    p.write_text(t)
    print("docker/run_z_sandbox_tests.sh: expect-lines bumped")

    # 6. the docker README's expected-totals surfaces (the schema pin
    #    stays v1.2.49 — NO rung this cycle; the provenance row stays
    #    the dated historical record)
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
    assert f"### Backend (expect {BACKEND} passed" in t, (
        "the docker README's backend expect header must carry the measured count"
    )
    p.write_text(t)
    print("docker/README.md: expected-totals surfaces bumped")

    # 7. the poster — the badge + the stat-note counts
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
    assert f' data-n="{BADGE}"' in t, "the poster's badge counter must carry the new total"
    p.write_text(t)
    print("poster: badge + stat-note bumped")

    # 8. the sandbox SKILL's §8 pytest line (the vitest line UNCHANGED
    #    — the web counts did not move)
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        f".venv/bin/python -m pytest -q        # {OLD['backend']} passed, 0 failed, 0 skipped (post-P183 —",
        f".venv/bin/python -m pytest -q        # {BACKEND} passed, 0 failed, 0 skipped (post-P184 — +12 the M-01 audit-criticality rows [audit 2's M-01, the standing register's head — the four MFA lifecycle emissions ride critical=True inside each lifecycle method's ONE transaction.atomic() block (the P126 membership model); the LOGIN/MFA_STEP_UP observability words stay fail-open — the residual-availability minute; NO schema rung, NO API change]; post-P183 —",
    )
    assert f"# {BACKEND} passed, 0 failed, 0 skipped (post-P184 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest line bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line (the expected-output
    #    comment surface the corpus gate pins)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        f"# expected (post-2026-12-11 P183): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# expected (post-2026-12-11 P184): {BACKEND} passed, 0 failed, 0 skipped (+12 the P184 M-01 audit-criticality rows [audit 2's M-01, the standing register's head — the four MFA lifecycle emissions fail-closed critical + atomic: the mutation and its audit row commit together or not at all; the LOGIN/MFA_STEP_UP observability words stay fail-open — the residual-availability minute; NO schema rung, NO API contract change]; ",
    )
    assert f"# expected (post-2026-12-11 P184): {BACKEND} passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")


if __name__ == "__main__":
    main()
