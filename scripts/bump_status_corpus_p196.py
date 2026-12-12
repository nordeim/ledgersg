#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178/P183/P184/P194/P195 header)
"""P196 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P196 suite counts: backend 3356 -> 3389 (+33 the 2026-12-12
audit pair's listing/UX rows: the 7-row paginated returns module [report
2's L-02-r2 — the P24/BE-M1 additive contract, the deterministic
-period_start, id order, the P28 pushdown family's fifth surface], the
+1 P28 pushdown row [the same surface's SQL-bounded gate], the 9-row
calm-register module [report 1's L-1-r1 — the enumeration-blind 201,
the no-mint posture, the register -> login ceremony], the 5-row
tax-code row-truth module [report 1's L-3-r1 — the additive is_current
+ effective_to keys], the 3-row UEN format-disclosure module [report
1's L-7-r1 — the scope note + the acceptance pins], the 8-row
F8-segment re-derivation module [the P195-registered edge — the F8's
period_start follows the FILED record at a post-creation F5 filing]);
web 1242 -> 1244 (+2: the register-page 401+400 split rows + the
org-creation disclosure row); e2e 86 UNCHANGED; the web file count
stays 151. badge_total computed here, never hand-typed (the P84
doctrine). NO schema rung this wave (every leg is code/copy — the
census HOLDS at 41/137/35); the API guide moves 3.99.4 -> 3.99.5.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3389, 1244, 86
FILES = 151
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3356, "web": 1242, "e2e": 86, "badge": 4684, "files": 151}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P196_TAIL = (
    "report 2's L-02-r2 COMPLETED \u2014 the paginated GST returns list (the "
    "P24/BE-M1 additive contract: ?limit=N&offset=M answers "
    "{results, count(TOTAL), next, previous} with the deterministic "
    "-period_start, id order; without limit the response stays "
    "byte-identical {results, count}; the P28 pushdown family's fifth "
    "surface \u2014 the SQL-bounded fetch + the COUNT(*) total); report 1's "
    "L-1-r1 COMPLETED \u2014 the calm, enumeration-blind register (the SAME "
    "201 {message} body for a fresh address [the account is created] and "
    "a taken one [nothing happens \u2014 no account, no mutation, no "
    "delivery]; NO tokens mint at register \u2014 the login ceremony is the "
    "only minting step; the web chain register \u2192 login keeps the "
    "user-visible journey unchanged; the register\u2192login chain oracle "
    "is the documented residual, bounded by the 5/hour/IP rate limit + "
    "the account-creation trail); report 1's L-3-r1 COMPLETED \u2014 the "
    "tax-code LIST row truth (the additive is_current \u2014 the row's own "
    "truth against today, never the effective_on filter's echo \u2014 + "
    "effective_to; the default list keeps the full rate history, the "
    "P14/M-10 band-dedup stands); report 1's L-7-r1 COMPLETED \u2014 the "
    "format-only UEN disclosure (ACRA publishes no checksum \u2014 the "
    "refusal copy + the web org-creation helper disclose the scope; the "
    "audit's arbitrary-check-letter examples stay ACCEPTED, pinned by "
    "test); the P195-registered edge COMPLETED \u2014 the F8-segment "
    "re-derivation at a post-creation F5 filing (the live F8's "
    "period_start follows the FILED record under the F8's row lock; a "
    "REVIEWED F8 re-enters COMPUTED with the stamps cleared; the "
    "degenerate tail reuses the F5's own bounds \u2014 the creation clamp "
    "mirrored; FILED/AMENDED F8s never touched)"
)

P196_NOTE = (
    "P196 moved backend 3356 \u2192 3389 (+33 the 2026-12-12 audit pair's "
    "listing/UX rows ["
    + P196_TAIL
    + "]); web_unit 1242 \u2192 1244 (+2 the register-page 401/400 split "
    "rows + the org-creation disclosure row); e2e 86 unchanged. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P196 moved backend"):
        m["note"] = P196_NOTE + m["note"]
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
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped (+43 the P195 F8 statutory rows [",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+33 the P196 listing/UX rows ["
        + P196_TAIL + "]; (+43 the P195 F8 statutory rows [",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Backend row bumped")

    # 2. README's expected-output comment
    t = p.read_text()
    t = t.replace(
        f"# Expected output (post-2026-12-12 P195): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# Expected output (post-2026-12-12 P196): {BACKEND} passed, 0 failed, 0 skipped",
    )
    assert f"# Expected output (post-2026-12-12 P196): {BACKEND} passed" in t, (
        "README's expected-output comment must carry the new count"
    )
    p.write_text(t)
    print("README: expected-output comment bumped")

    # 3. CLAUDE.md — the Frontend status row (the p84 gate's own pair;
    #    web moved 1242 -> 1244 this wave; idempotent: either state accepted)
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
    print("CLAUDE.md: Frontend status row bumped (web 1242 -> 1244)")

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

    # 6. the docker README's expected-totals surfaces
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
        ".venv/bin/python -m pytest -q        # 3356 passed, 0 failed, 0 skipped (post-P195 —",
        ".venv/bin/python -m pytest -q        # 3389 passed, 0 failed, 0 skipped (post-P196 — +33 the 2026-12-12 audit pair's listing/UX rows ["
        + P196_TAIL + "]; post-P195 —",
    )
    assert "# 3389 passed, 0 failed, 0 skipped (post-P196 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    t = t.replace(
        "# 1242 passed (151 files)",
        "# 1244 passed (151 files)",
    )
    assert "# 1244 passed (151 files)" in t, (
        "the sandbox SKILL's §8 vitest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    P195_FULL = (
        "# expected (post-2026-12-12 P195): 3356 passed, 0 failed, 0 skipped "
    )
    P196_FULL = (
        "# expected (post-2026-12-12 P196): 3389 passed, 0 failed, 0 skipped "
    )
    t = t.replace(P195_FULL, P196_FULL)
    assert "# expected (post-2026-12-12 P196): 3389 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
