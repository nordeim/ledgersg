#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P181 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P181 suite counts: backend 3063 UNCHANGED (no backend
change this cycle), web_unit 1189 -> 1231 (+42 the hooks-tier
fragility repair [the register's head, confirmed by execution: the
hooks tier passed at 1.29-2.33-point margins over the floors
58/51/49/57 with six 0%-covered hooks — use-accounts, use-audit-log,
use-fiscal, use-pdpa, use-peppol, use-sessions — the P180 register's
own next-dilution head]; the repair is TIER TESTS, the floors
UNCHANGED: six new suites — use-accounts 7 rows [the
filters->URLSearchParams building, the enabled gate, useRevenueAccounts'
composed filter; the empty-filters trailing-? edge repaired to the
bare URL], use-audit-log 5 [the P24 envelope pass-through + the filter
insertion order + the enabled gate], use-fiscal 9 [the years/periods
reads + the three mutations through the shared useFiscalMutation seam +
BOTH invalidation keys + the onError arms with the try-again
fallback], use-pdpa 14 [the consent lifecycle + the DNC clearance probe
+ the retention-floor erasure + the subject-access export + the s26
breach console], use-peppol 5 [the settings card read/PATCH + both
invalidations + the onError fallbacks], use-sessions 2 [the console
read + the jti revoke]), e2e 86 UNCHANGED; the web file count 144 ->
150 (six new test files). badge_total computed here, never hand-typed
(the P84 doctrine). The coverage gate stays GREEN with the floors
UNCHANGED — the hooks tier 59.29 -> 72.64 statements, the six dilution
sources at ~100% each.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3063, 1231, 86
FILES = 150
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3063, "web": 1189, "e2e": 86, "badge": 4338, "files": 144}

MANIFEST = REPO / "scripts" / "status_manifest.json"


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    p181_note = (
        "P181 moved web_unit 1189 → 1231 (+42 the hooks-tier fragility repair "
        "[the register's head, confirmed by execution: the hooks tier passed "
        "at 1.29–2.33-point margins over the floors 58/51/49/57 with six "
        "0%-covered hooks — use-accounts, use-audit-log, use-fiscal, "
        "use-pdpa, use-peppol, use-sessions — the P180 register's own "
        "next-dilution head]; the repair is TIER TESTS, the floors UNCHANGED: "
        "six new suites — use-accounts 7 rows [the filters→URLSearchParams "
        "building, the enabled gate, useRevenueAccounts' composed filter; the "
        "empty-filters trailing-? edge repaired to the bare URL], "
        "use-audit-log 5 [the P24 envelope pass-through + the filter "
        "insertion order + the enabled gate], use-fiscal 9 [the years/periods "
        "reads + the three mutations through the shared useFiscalMutation "
        "seam + BOTH invalidation keys + the onError arms with the try-again "
        "fallback], use-pdpa 14 [the consent lifecycle + the DNC clearance "
        "probe + the retention-floor erasure + the subject-access export + "
        "the s26 breach console], use-peppol 5 [the settings card read/PATCH "
        "+ both invalidations + the onError fallbacks], use-sessions 2 [the "
        "console read + the jti revoke]), backend 3063 unchanged, e2e 86 "
        "unchanged. "
    )
    if not m["note"].startswith("P181 moved web_unit"):
        m["note"] = p181_note + m["note"]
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

    # 1. README.md — the badge surfaces + the Frontend-row bump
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
    # the Frontend-row bump: the P181 note prepends the P180-era note
    t = t.replace(
        f"| **Frontend Unit Tests** | {OLD['web']} passing ({OLD['files']} files; +70 the P180 coverage-ratchet tier-test batch",
        f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files; +42 the P181 hooks-tier tier-test batch (the register's head, confirmed by execution: the hooks tier passed at 1–4-point margins over the floors 58/51/49/57 with six 0%-covered hooks — use-accounts, use-audit-log, use-fiscal, use-pdpa, use-peppol, use-sessions — the P180 register's own next-dilution head; six suites: use-accounts 7 [the filters→querystring building with the empty-filters trailing-? edge repaired to the bare URL, the enabled gate, useRevenueAccounts' composed filter], use-audit-log 5 [the P24 envelope, the filter insertion order, the enabled gate], use-fiscal 9 [the years/periods reads + the three mutations' URLs + both invalidation keys + the onError arms], use-pdpa 14 [the consent lifecycle, the DNC clearance probe, the erasure, the subject-access export, the s26 breach console], use-peppol 5 [the settings read/PATCH + both invalidations + the onError fallbacks], use-sessions 2 [the console read + the jti revoke]; the coverage gate GREEN with the floors UNCHANGED — the hooks tier 59.29 → 72.64 statements; the file count 144 → 150); +70 the P180 coverage-ratchet tier-test batch",
    )
    assert f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files" in t, (
        "the Frontend Unit row must carry the measured pair"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Frontend-row bumped")

    # 2. CLAUDE.md — the Frontend status row
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    t = t.replace(
        f"16 pages, {OLD['web']} unit + {E2E} e2e tests (15 always + 71 backend-gated",
        f"16 pages, {WEB} unit + {E2E} e2e tests (15 always + 71 backend-gated",
    )
    assert f"16 pages, {WEB} unit + {E2E} e2e tests (15 always + 71 backend-gated" in t, (
        "the CLAUDE frontend row must carry the new pair"
    )
    p.write_text(t)
    print("CLAUDE.md: Frontend row bumped")

    # 3. PAD — the Test Coverage row + the Test-Breakdown twin
    p = REPO / "Project_Architecture_Document.md"
    t = p.read_text()
    t = t.replace(
        f"**{OLD['badge']:,} Tests Passing** | {BACKEND} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    )
    assert (
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e "
        in t
    ), "the PAD Test Coverage row must carry the new split"
    t = t.replace(
        f"| **Frontend Unit** | {OLD['web']} ({OLD['files']} files) |",
        f"| **Frontend Unit** | {WEB} ({FILES} files) |",
    )
    p.write_text(t)
    print("PAD: Test Coverage row + Test-Breakdown twin bumped")

    # 4. AGENTS.md — the Key-Metrics twin + the Test-Breakdown row
    p = REPO / "AGENTS.md"
    t = p.read_text()
    t = t.replace(
        f"**{OLD['badge']:,} Tests Passing** | {BACKEND} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e ",
    )
    assert (
        f"**{BADGE:,} Tests Passing** | {BACKEND} Backend + {WEB} Frontend unit + {E2E} e2e "
        in t
    ), "the AGENTS Key-Metrics row must carry the new split"
    t = t.replace(
        f"| **Frontend Unit** | {OLD['web']} ({OLD['files']} files) |",
        f"| **Frontend Unit** | {WEB} ({FILES} files) |",
    )
    p.write_text(t)
    print("AGENTS.md: Key-Metrics twin + Test-Breakdown bumped")

    # 5. the z-sandbox mirror's expect-lines (the count-parity gate's
    #    own doctrine: the runner's + README's expected totals track
    #    THIS manifest).
    p = REPO / "docker" / "run_z_sandbox_tests.sh"
    t = p.read_text()
    t = t.replace(
        f"#   4. Runs the web suite ({OLD['web']}) from the image tree (/app — its",
        f"#   4. Runs the web suite ({WEB}) from the image tree (/app — its",
    )
    t = t.replace(
        f"#   backend pytest {BACKEND} passed · vitest {OLD['web']} passed · e2e {E2E} passed",
        f"#   backend pytest {BACKEND} passed · vitest {WEB} passed · e2e {E2E} passed",
    )
    t = t.replace(
        f'log "web suite — vitest from /app (expect {OLD["web"]} passed)"',
        f'log "web suite — vitest from /app (expect {WEB} passed)"',
    )
    assert f"expect {WEB} passed" in t, "the runner's expect-line must carry the measured count"
    p.write_text(t)
    print("docker/run_z_sandbox_tests.sh: expect-lines bumped")

    # 6. the docker README's expected-totals surfaces (the gated row +
    #    the per-suite expect header; the provenance row stays the
    #    dated historical record)
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Web unit (expect {OLD['web']} passed, {OLD['files']} files)",
        f"### Web unit (expect {WEB} passed, {FILES} files)",
    )
    t = t.replace(
        f"web **{OLD['web']}\npassed ({OLD['files']} files)**",
        f"web **{WEB}\npassed ({FILES} files)**",
    )
    assert f"### Web unit (expect {WEB} passed, {FILES} files)" in t, (
        "the docker README's web-unit header must carry the measured pair"
    )
    p.write_text(t)
    print("docker/README.md: expected-totals surfaces bumped")

    # 7. the poster — the badge + the stat-note counts
    p = REPO / "docs" / "ledgersg_poster.html"
    t = p.read_text()
    t = t.replace(
        f"backend {BACKEND} · web {OLD['web']} · e2e {E2E} (15 always + 71 gated) · badge {OLD['badge']}.",
        f"backend {BACKEND} · web {WEB} · e2e {E2E} (15 always + 71 gated) · badge {BADGE}.",
    )
    t = t.replace(
        f"{BACKEND:,} backend (pytest) · {OLD['web']:,} web (Vitest) · {E2E} end-to-end (Playwright: 15 always + 71 backend-gated)",
        f"{BACKEND:,} backend (pytest) · {WEB:,} web (Vitest) · {E2E} end-to-end (Playwright: 15 always + 71 backend-gated)",
    )
    t = t.replace(
        f'<b class="num" data-n="{OLD["badge"]}" data-final="{OLD["badge"]:,}"',
        f'<b class="num" data-n="{BADGE}" data-final="{BADGE:,}"',
    )
    assert f' data-n="{BADGE}"' in t, "the poster's badge counter must carry the new total"
    p.write_text(t)
    print("poster: badge + stat-note bumped")

    # 8. the sandbox SKILL's §8 vitest line (the measured counts + the
    #    cycle note prepended per the family's own convention)
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        f"npx vitest run                       # {OLD['web']} passed ({OLD['files']} files) (post-P180 —",
        f"npx vitest run                       # {WEB} passed ({FILES} files) (post-P181 — +42 the P181 rows: the hooks-tier fragility repaired [the tier passed at 1.29–2.33-point margins over the floors 58/51/49/57 with six 0%-covered hooks — use-accounts, use-audit-log, use-fiscal, use-pdpa, use-peppol, use-sessions — the P180 register's own head; the floors UNCHANGED]: use-accounts x7 [the filters→querystring building + the trailing-? edge repaired] + use-audit-log x5 [the P24 envelope + the filter order] + use-fiscal x9 [the three mutations + both invalidations + the onError arms] + use-pdpa x14 [the consent lifecycle + the DNC probe + the erasure + the subject access + the breach console] + use-peppol x5 [the settings card + both invalidations + the onError fallbacks] + use-sessions x2 [the console read + the jti revoke]; the coverage gate GREEN, the hooks tier 59.29 → 72.64 statements; post-P180 —",
    )
    assert f"# {WEB} passed ({FILES} files) (post-P181 —" in t, (
        "the sandbox SKILL's vitest line must carry the measured pair"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 vitest line bumped")


if __name__ == "__main__":
    main()
