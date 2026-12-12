#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178/P183/P184 header)
"""P194 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P194 suite counts: backend 3247 -> 3313 (+66 the
2026-12-12 audit pair's auth/session rows: the 11-row header-gated
refresh split module [report 2's H-05 — the browser envelope drops the
refresh secret; the X-LedgerSG-API-Client: v1 header selects the body
pair; the refresh + logout input gates], the 4-row forced-reset
re-check module [report 2's M-05 — the flagged user's refresh
blacklists the token, answers the typed 401], the 9-row state-blind
passwordless begin module [report 2's M-04 — the six-state matrix; the
gates fire at the assertion finish], the 29-row guarded WebAuthn
pre-check module [report 2's M-09 — invalid base64 / undersized /
oversized answer the typed webauthn_verification_failed, never a 500],
the 18-row central step-up registry module [report 2's M-08 — the
scope-membership fail-closed validation + the five new gates], the
15-row TOTP escalating-lock ladder module [report 1's M-3 — 15 min ->
60 min -> the 24-hour cap on the cumulative lock_count, schema rung
v1.2.54 ADD COLUMN ONLY], the 7-row honest-mfa_required module
[report 1's M-2 — the doc-correct wording + the device-scoped no-code
charge]); web 1240 -> 1242 (+2 the shared-StepUpPrompt rows on the
passkey card [report 2's M-08 — the typed 403 renders the prompt, the
verified re-fire completes the removal]); e2e 86 UNCHANGED (the
passkey.spec removal leg re-aimed in-place); the web file count stays
151. badge_total computed here, never hand-typed (the P84 doctrine).
ONE schema rung v1.2.53 -> v1.2.54 (ADD COLUMN ONLY: core.totp_device.
lock_count; the census HOLDS at 41/137/35); the API guide moves
3.99.2 -> 3.99.3. The stale-surface catches this cycle: README's
Frontend Unit Tests row sat at the P183-era 1234 (the P191/P193
scripts' web-count pairs silently missed its shape) and docker/
README's web-unit header sat at the P191-era 1237/150 — both re-aimed
in-step here.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3313, 1242, 86
FILES = 151
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3247, "web": 1240, "e2e": 86, "badge": 4573, "files": 151}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P194_TAIL = (
    "report 2's H-05 COMPLETED \u2014 the header-gated refresh-body split (the four "
    "token-minting surfaces render tokens.refresh ONLY for the explicit "
    "X-LedgerSG-API-Client: v1 header; the browser envelope carries access + "
    "access_expires only \u2014 the cookie serves rotation; the refresh + logout views "
    "honour the body refresh field only with the same header); report 2's M-05 "
    "COMPLETED \u2014 the forced-reset re-check at refresh (a flagged user's refresh "
    "BLACKLISTS the presented token and answers the typed 401 "
    "password_reset_required, never the successor); report 2's M-04 COMPLETED \u2014 "
    "the state-blind passwordless begin (locked/flagged/inactive/passkey-less/"
    "unknown emails answer the same shape; the gates fire at the assertion finish, "
    "after the proof identifies the caller); report 2's M-09 COMPLETED \u2014 the "
    "guarded WebAuthn pre-check (malformed authenticatorData \u2014 invalid base64, "
    "undersized, oversized \u2014 answers the typed 400 webauthn_verification_failed, "
    "never a 500); report 2's M-08 COMPLETED \u2014 the central step-up scope registry "
    "+ the five new gates (passkey removal, org deactivation, GST registration, the "
    "conditional GST-settings subset, bank details \u2014 the P150 tier doctrine binds "
    "each); report 1's M-3 COMPLETED \u2014 the TOTP escalating-lock ladder (15 min "
    "\u2192 60 min \u2192 the 24-hour cap on the cumulative core.totp_device.lock_count, "
    "schema rung v1.2.54 ADD COLUMN ONLY \u2014 the census HOLDS at 41/137/35; at "
    "lock_count \u2265 10 the mfa_locked answer carries the recovery-code remedy; each "
    "lock emits the MFA_DEVICE_LOCKED audit row); report 1's M-2 COMPLETED \u2014 the "
    "honest mfa_required posture + the device-scoped no-code charge (the doc "
    "surfaces tell the truth: the challenge FOLLOWS a correct password; a "
    "correct-password-no-code probe increments the counter; a valid code resets it)"
)

P194_NOTE = (
    "P194 moved backend 3247 \u2192 3313 (+66 the 2026-12-12 audit pair's auth/session rows ["
    + P194_TAIL
    + "]); web_unit 1240 \u2192 1242 (+2 the shared-StepUpPrompt rows on the passkey card "
    "[report 2's M-08 COMPLETED \u2014 the typed 403 renders the shared prompt, the "
    "verified re-fire completes the removal]); e2e 86 unchanged (the passkey.spec "
    "removal leg re-aimed in-place through the step-up ceremony). "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P194 moved backend"):
        m["note"] = P194_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-12",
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
    if old_enc not in t and new_enc not in t:
        raise AssertionError("the README badge anchor is missing")
    old_enc = new_enc if old_enc not in t else old_enc
    t = t.replace(old_enc, new_enc)
    t = t.replace(
        f"**{OLD['badge']:,} tests passing** ({OLD['backend']} backend + {OLD['web']} frontend unit + {OLD['e2e']} e2e: 15 always + 71 backend-gated)",
        f"**{BADGE:,} tests passing** ({BACKEND} backend + {WEB} frontend unit + {E2E} e2e: 15 always + 71 backend-gated)",
    )
    assert (
        f"**{BADGE:,} tests passing** ({BACKEND} backend + {WEB} frontend unit + {E2E} e2e: 15 always + 71 backend-gated)"
        in t
    ), "the Test Suites intro must carry the new split"
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped (+47 the P193 statutory rows [",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+66 the P194 auth/session rows ["
        + P194_TAIL + "]; (+47 the P193 statutory rows [",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    # the stale-surface catch: README's Frontend Unit Tests row sat at the
    # P183-era 1234/150 (the earlier scripts' pairs missed its shape)
    t = t.replace(
        "| **Frontend Unit Tests** | 1234 passing (150 files;",
        f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files;",
    )
    assert f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files;" in t, (
        "the Frontend Unit Tests row must carry the measured count "
        "(this cycle's stale-surface catch)"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Backend row + the Frontend row (stale catch) bumped")

    # 2. README's expected-output comment
    p = REPO / "README.md"
    t = p.read_text()
    t = t.replace(
        "# Expected output (post-2026-12-12 P193): 3247 passed, 0 failed, 0 skipped",
        f"# Expected output (post-2026-12-12 P194): {BACKEND} passed, 0 failed, 0 skipped",
    )
    assert f"# Expected output (post-2026-12-12 P194): {BACKEND} passed" in t, (
        "README's expected-output comment must carry the new count"
    )
    p.write_text(t)
    print("README: expected-output comment bumped")

    # 3. CLAUDE.md — the Frontend status row (the p84 gate's own pair)
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    t = t.replace(
        f"16 pages, {OLD['web']} unit + 86 e2e tests",
        f"16 pages, {WEB} unit + 86 e2e tests",
    )
    assert f"16 pages, {WEB} unit + 86 e2e tests" in t, (
        "CLAUDE's Frontend status row must carry the new unit count "
        "(the p84 corpus-truth gate)"
    )
    p.write_text(t)
    print("CLAUDE.md: Frontend status row bumped")

    # 4. PAD + AGENTS — the Test Coverage row + the Test Breakdown twins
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

    # 5. the z-sandbox mirror's expect-lines
    p = REPO / "docker" / "run_z_sandbox_tests.sh"
    t = p.read_text()
    t = t.replace(
        f"#   3. Runs the backend suite ({OLD['backend']}) from the MOUNTED tree",
        f"#   3. Runs the backend suite ({BACKEND}) from the MOUNTED tree",
    )
    t = t.replace(
        f"#   4. Runs the web suite ({OLD['web']}) from the image tree (/app — its",
        f"#   4. Runs the web suite ({WEB}) from the image tree (/app — its",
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

    # 6. the docker README's expected-totals surfaces (incl. the stale
    #    web-unit header the earlier scripts' pairs missed)
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Backend (expect {OLD['backend']} passed — the manifest's own count, see below)",
        f"### Backend (expect {BACKEND} passed — the manifest's own count, see below)",
    )
    t = t.replace(
        "### Web unit (expect 1237 passed, 150 files)",
        f"### Web unit (expect {WEB} passed, {FILES} files)",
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
    assert f"### Web unit (expect {WEB} passed, {FILES} files)" in t, (
        "the docker README's web-unit header must carry the measured count "
        "(this cycle's stale-surface catch)"
    )
    p.write_text(t)
    print("docker/README.md: expected-totals surfaces bumped (incl. the stale web-unit header)")

    # 7. the poster — the badge + the stat-note counts + the meta description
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

    # 8. the sandbox SKILL's §8 pytest + vitest lines
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        ".venv/bin/python -m pytest -q        # 3247 passed, 0 failed, 0 skipped (post-P193 —",
        ".venv/bin/python -m pytest -q        # 3313 passed, 0 failed, 0 skipped (post-P194 — +66 the 2026-12-12 audit pair's auth/session rows ["
        + P194_TAIL + "]; post-P193 —",
    )
    t = t.replace(
        "npx vitest run                       # 1240 passed (151 files) (post-P193 —",
        "npx vitest run                       # 1242 passed (151 files) (post-P194 — +2 the shared-StepUpPrompt rows on the passkey card [report 2's M-08]; post-P193 —",
    )
    assert "# 3313 passed, 0 failed, 0 skipped (post-P194 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    assert "# 1242 passed (151 files) (post-P194 —" in t, (
        "the sandbox SKILL's §8 vitest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    P193_FULL = (
        "# expected (post-2026-12-12 P193): 3247 passed, 0 failed, 0 skipped "
    )
    P194_FULL = (
        "# expected (post-2026-12-12 P194): 3313 passed, 0 failed, 0 skipped "
    )
    t = t.replace(P193_FULL, P194_FULL)
    assert "# expected (post-2026-12-12 P194): 3313 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
