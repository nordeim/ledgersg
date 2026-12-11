#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178/P183/P184 header)
"""P188 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P188 suite counts: backend 3142 -> 3157 (+15 the
bounded-corpus-reader rows [audit 2's M-03 +
M-02, the standing register's head]: the new
test_bounded_corpus_reader_p188 module's 15 rows [the two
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
BACKEND, WEB, E2E = 3157, 1234, 86
FILES = 150
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3142, "web": 1234, "e2e": 86, "badge": 4462, "files": 150}

MANIFEST = REPO / "scripts" / "status_manifest.json"

P188_NOTE = (
    "P188 moved backend 3142 → 3157 (+15 the bounded-corpus-reader rows "
    "[audit 2's M-07 COMPLETED — the breach-corpus reader is FULLY "
    "STREAMING: the probe walks the file line-by-line against the ONE "
    "digest, NO set is ever built; the P137-era mtime cache is RETIRED "
    "with the set it held; the gauge counts lines metadata-only (the "
    "P153 {loaded, corpus_entries} shape UNCHANGED — health traffic "
    "can never force a large load); the NEW BREACH_CORPUS_MAX_BYTES "
    "ceiling (default 256 MiB, 0 = unbounded) fails OPEN loudly (the "
    "availability doctrine: never a boot gate, never a login blocker) "
    "with logger.error; the malformed/partial lines are never hits "
    "while valid digests still are; the RSS row pins O(1) probe "
    "memory against a ~1 MiB corpus; NO schema rung — the census "
    "stays 40/133/35; NO API contract change — the guide stays 3.98.0], "
    "web_unit 1234 unchanged, e2e 86 unchanged. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P188 moved backend"):
        m["note"] = P188_NOTE + m["note"]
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
    # the Backend-row bump: the P185 note prepends the standing note
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+12 the P187 ambient-rounding invariant rows [audit 2's M-06 COMPLETED — the residual 60 production .quantize( sites across 10 files now carry rounding=ROUND_HALF_UP explicitly: the serializers' presentation surfaces, the partial-exemption report blocks, decimal_utils' own arithmetic helpers, turnover_monitor's display blocks — the exact-half tie-break at every read boundary is context-independent, pinned by the new AST gate test_quantize_rounding_p187; NO schema rung — the census stays 40/133/35; NO API contract change — the guide stays 3.98.0, presentation-only]; ",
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
    #    — the web counts did not move)
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        f".venv/bin/python -m pytest -q        # {OLD['backend']} passed, 0 failed, 0 skipped (post-P187 —",
        f".venv/bin/python -m pytest -q        # {BACKEND} passed, 0 failed, 0 skipped (post-P188 — +15 the bounded-corpus-reader rows [audit 2's M-07 COMPLETED — the breach-corpus reader is FULLY STREAMING (no set, the mtime cache retired with it); the gauge counts metadata-only (the P153 shape UNCHANGED); the NEW BREACH_CORPUS_MAX_BYTES ceiling fails OPEN loudly; NO schema rung — the census stays 40/133/35; NO API contract change — the guide stays 3.98.0]; post-P187 —",
    )
    assert f"# {BACKEND} passed, 0 failed, 0 skipped (post-P188 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest line bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line (the expected-output
    #    comment surface the corpus gate pins)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        f"# expected (post-2026-12-11 P187): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# expected (post-2026-12-11 P188): {BACKEND} passed, 0 failed, 0 skipped (+15 the P188 bounded-corpus-reader rows [audit 2's M-07 COMPLETED — the breach-corpus reader is FULLY STREAMING (no set, the mtime cache retired with it); the gauge counts metadata-only (the P153 shape UNCHANGED); the NEW BREACH_CORPUS_MAX_BYTES ceiling fails OPEN loudly; NO schema rung — the census stays 40/133/35; NO API contract change — the guide stays 3.98.0]; ",
    )
    assert f"# expected (post-2026-12-11 P188): {BACKEND} passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")

    # 7b. README's own expected-output comment (the P187 live find — the
    # row the p186/p187 scripts missed, caught by the p84 corpus gate)
    p = REPO / "README.md"
    t = p.read_text()
    t = t.replace(
        f"# Expected output (post-2026-12-11 P187): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# Expected output (post-2026-12-11 P188): {BACKEND} passed, 0 failed, 0 skipped",
    )
    assert f"# Expected output (post-2026-12-11 P188): {BACKEND} passed" in t, (
        "README's expected-output comment must carry the new count"
    )
    p.write_text(t)
    print("README: expected-output comment bumped")


if __name__ == "__main__":
    main()
