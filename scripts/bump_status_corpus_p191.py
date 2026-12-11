#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178/P183/P184 header)
"""P190 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P190 suite counts: backend 3173 -> 3187 (+14 the
deactivate-step-up rows [audit 2's M-03 +
M-02, the standing register's head]: the new
test_mfa_deactivate_step_up_p190 module's 14 rows [the two
supersede observables — the second begin sees the first's superseded
state; the two typed-conflict refusals — the DDL backstops answered
typed, never an IntegrityError 500; the four reseal rows — the
dry-run inert / the commit reseals / the idempotent no-op / the
unknown-key failure reported with the healthy rows still re-sealed;
the two source-gate rows — the lock-before-mint order + the
no-secret-logging walk; the two single-ceremony happy paths]); web
1234 UNCHANGED; e2e 86 UNCHANGED; the web file count UNCHANGED at
150 (a backend-only cycle). badge_total computed here, never
hand-typed (the P84 doctrine). ONE schema rung v1.2.49 -> v1.2.50
(INDEX-ONLY: the live-challenge partial-unique index
uq_webauthn_challenge_live_kind — the census HOLDS at 39/129/34);
NO API contract change (the guide stays 3.98.0 — both repairs are
service-internal, the two new typed refusals ride the existing
error envelope).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3199, 1237, 86

P191_TAIL = (
    "audit 1's AUD-13 COMPLETED — the compliance-wording product copy: the neutral-wording wave (the label surfaces carry 'IRAS F5-Ready' [the README tagline, the layout title, the not-found echo, the shell footer]; the layout description carries the audit's own sentence 'Prepares IRAS GST F5 figures (submission on myTax)'; the README badges 'IRAS F5 Preparation' + 'audit findings triaged'; the § header → 'IRAS F5 Preparation'; the poster meta 4,130 → 4,510; the registry's doctrine preamble) + the p191 wording gate (12 rows: the banned-phrase census + the required-wording + the badge + the header + the citation guard — the ASSERTION is banned, never the regulation CITATION) + the root-census dir-branch fix (the node_modules build-state find); NO schema rung — the census HOLDS at 41/137/35; the API guide stays 3.99.1 (copy-only)"
)
P190_TAIL = (
    "audit 1's AUD-08 COMPLETED — the MFA disarm joins the step-up-gated seam family: the require_step_up(scope='mfa_deactivate') gate between the device read and the P184 atomic tail (the password re-auth stays first; the factor-less caller keeps the mfa_not_enabled shape); the view threads actor_sid (the P149 lineage); the mfa-card UI joins the StepUpPrompt family (3 vitest rows); NO schema rung — the census HOLDS at 41/137/35; the API guide moves 3.99.0 → 3.99.1"
)
P189_TAIL = (
    "audit 2's M-08 COMPLETED — the F8 retained-asset schedule: the NEW gst.retained_asset table (schema rung v1.2.52, the census 40/133/35 → 41/137/35) + the retained_asset_declaration JSONB + the declare-final/schedule POST surfaces + the five-row checklist READ surface (never_blocks_filing; Box 1/6 stays the operator's own overrides); the API guide moves 3.98.0 → 3.99.0"
)
FILES = 150
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3187, "web": 1237, "e2e": 86, "badge": 4510, "files": 150}

MANIFEST = REPO / "scripts" / "status_manifest.json"

P191_NOTE = (
    "P191 moved backend 3187 → 3199 (+12 the claims-wording rows "
    "[audit 1's AUD-13 COMPLETED — the compliance-wording product copy: "
    "the neutral-wording wave ('IRAS F5-Ready' on the label surfaces — "
    "the README tagline, the layout title, the not-found echo, the shell "
    "footer; the audit's own sentence 'Prepares IRAS GST F5 figures "
    "(submission on myTax)' on the layout description; the README badges "
    "'IRAS F5 Preparation' + 'audit findings triaged'; the § header "
    "IRAS 2026 Compliance → IRAS F5 Preparation; the poster's meta count "
    "4,130 → 4,510 [the drift find]; the registry's doctrine preamble] + "
    "the p191 wording gate (the banned-phrase census [4 rows] + the "
    "required-wording rows [3] + the badge rows [2] + the header rows [2] "
    "+ the citation guard — the regulation CITATIONS stay: Reg 11, the "
    "5-year floor, the statutory basis; the ASSERTION is banned, never "
    "the citation) + the root-census dir-branch fix (the node_modules "
    "build-state find: the tracked-content doctrine now applies to dirs "
    "too)]; web_unit 1234-count UNCHANGED at 1237 (the copy wave touched "
    "no web rows — the one gst-engine test-header neutralisation was "
    "in-place), e2e 86 unchanged. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P191 moved backend"):
        m["note"] = P191_NOTE + m["note"]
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
    if old_enc not in t and new_enc not in t:
        raise AssertionError("the README badge anchor is missing")
    # idempotence: a partial run may have already moved the badge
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
    # the Backend-row bump: the P185 note prepends the standing note
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+12 the P191 claims-wording rows ["
        + P191_TAIL + "]; ",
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
    # the Test Breakdown table's Backend row (the P184 bump miss —
    # repaired by the p159 gate; the bump script now owns BOTH rows)
    t = t.replace(
        f"| **Backend (pytest)** | {OLD['backend']} passed / 0 skipped |",
        f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |",
    )
    t = t.replace(
        f"| **Total Passing** | **{OLD['badge']:,}** |",
        f"| **Total Passing** | **{BADGE:,}** |",
    )
    assert (
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e "
        in t
    ), "the PAD Test Coverage row must carry the new split"
    assert (
        f"| **Backend (pytest)** | {BACKEND} passed / 0 skipped |" in t
    ), "the PAD Test Breakdown row must carry the measured count"
    p.write_text(t)
    print("PAD: Test Coverage + Test Breakdown rows bumped")

    # 4. AGENTS.md — the Key-Metrics twin + the Test Breakdown twin
    #    (the p159 gate's own pair — the P184 bump miss repaired at
    #    the baseline, now script-owned)
    p = REPO / "AGENTS.md"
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
        f"| **Total Passing** | **{OLD['badge']:,}** |",
        f"| **Total Passing** | **{BADGE:,}** |",
    )
    assert (
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e "
        in t
    ), "the AGENTS Key-Metrics row must carry the new split"
    assert (
        f"| **Total Passing** | **{BADGE:,}** |" in t
    ), "the AGENTS Test Breakdown total must carry the measured count"
    p.write_text(t)
    print("AGENTS.md: Key-Metrics + Test Breakdown twins bumped")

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
    t = t.replace(
        f'log "web suite — vitest from /app (expect {OLD["web"]} passed)"',
        f'log "web suite — vitest from /app (expect {WEB} passed)"',
    )
    assert f"expect {BACKEND} passed" in t and f"expect {WEB} passed" in t, (
        "the runner's expect-lines must carry the measured counts"
    )
    p.write_text(t)
    print("docker/run_z_sandbox_tests.sh: expect-lines bumped")

    # 6. the docker README's expected-totals surfaces (the schema pin
    #    moves v1.2.49 -> v1.2.50 — the INDEX rung; the provenance row
    #    stays the dated historical record)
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
    #    this cycle — the web count DID move: 1234 -> 1237; the SKILL's
    #    own vitest line re-pins too)
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    P190_LIVE_TAIL = (
        "the P190 deactivate step-up gate: deactivate() gains the sid parameter + "
        "the require_step_up(scope='mfa_deactivate') gate between the device read "
        "and the P184 atomic tail; the view threads actor_sid; the mfa-card UI "
        "joins the StepUpPrompt family; NO schema rung"
    )
    t = t.replace(
        f".venv/bin/python -m pytest -q        # {OLD['backend']} passed, 0 failed, 0 skipped (post-P190 — +14 the deactivate-step-up rows ["
        + P190_LIVE_TAIL + "]; post-P189 —",
        f".venv/bin/python -m pytest -q        # {BACKEND} passed, 0 failed, 0 skipped (post-P191 — +12 the claims-wording rows ["
        + P191_TAIL + "]; post-P190 —",
    )
    t = t.replace(
        "npx vitest run                       # 1237 passed (150 files) (post-P190 — +3 the mfa-card step-up rows",
        "npx vitest run                       # 1237 passed (150 files) (post-P191 — the web count UNCHANGED at 1237 [the P191 copy wave touched no web rows — the gst-engine test-header neutralisation was in-place]; post-P190 — +3 the mfa-card step-up rows",
    )
    assert f"# {BACKEND} passed, 0 failed, 0 skipped (post-P191 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line (the expected-output
    #    comment surface the corpus gate pins)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    P190_LIVE = (
        "# expected (post-2026-12-11 P190): " + str(OLD['backend']) + " passed, 0 failed, 0 skipped "
        "(+14 the P190 deactivate-step-up rows [the P190 deactivate step-up gate: "
        "deactivate() gains the sid parameter + the require_step_up(scope='mfa_deactivate') "
        "gate between the device read and the P184 atomic tail; the view threads "
        "actor_sid; the mfa-card UI joins the StepUpPrompt family; NO schema rung — "
        "the census HOLDS at 41/137/35; the API guide moves 3.99.0 → 3.99.1]; "
    )
    P191_FULL = (
        f"# expected (post-2026-12-11 P191): {BACKEND} passed, 0 failed, 0 skipped "
        "(+12 the P191 claims-wording rows [" + P191_TAIL + "]; "
    )
    t = t.replace(P190_LIVE, P191_FULL)
    assert f"# expected (post-2026-12-11 P191): {BACKEND} passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")

    # 7b. README's own expected-output comment (the P187 live find — the
    # row the p186/p187 scripts missed, caught by the p84 corpus gate)
    p = REPO / "README.md"
    t = p.read_text()
    t = t.replace(
        f"# Expected output (post-2026-12-11 P190): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# Expected output (post-2026-12-11 P191): {BACKEND} passed, 0 failed, 0 skipped",
    )
    assert f"# Expected output (post-2026-12-11 P191): {BACKEND} passed" in t, (
        "README's expected-output comment must carry the new count"
    )
    p.write_text(t)
    print("README: expected-output comment bumped")


if __name__ == "__main__":
    main()
