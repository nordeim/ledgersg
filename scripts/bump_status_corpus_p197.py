#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178/P183/P184/P194/P195/P196 header)
"""P197 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P197 suite counts: backend 3389 -> 3431 (+42 the outbox
wave's four modules: the 10-row email-outbox rung module [schema rung
v1.2.56 — core.email_outbox + the §17b RLS pair + the issuance
evidence trigger, the census 41/137/35 -> 42/141/36], the 17-row
dispatch module [the queue_email service + the dispatch_email_outbox
management command — claim-at-send, retries idempotent, the six send
sites routed: verification, password-reset, invitation,
breach-notification and reminder sends ride the queue, the invoice
multi-part keeps its own send + the queue routing row], the 11-row
verified-gates module [report 1's L-1-r1's full closure — the login
ceremony's state-blind 401 + the calm re-mint, the webauthn finish,
the refresh typed email_verification_required], the 4-row
org-creation gate module [the typed email_not_verified refusal BEFORE
any seed — an unverified creator never mints tenancy]); web 1244 ->
1245 (+1 the register family's re-aimed rows — the accept-panel branch
order + the provider's mint-free register); e2e 86 UNCHANGED (the
re-aimed password-reset + email-invitations journeys ride the same 86
specs); the web file count stays 151. badge_total computed here, never
hand-typed (the P84 doctrine). THE schema rung v1.2.55 -> v1.2.56 (the
§13 row landed in-step with the DDL); the API guide moves 3.99.5 ->
3.99.6; the SKILL's rls_smoke expectation moves 15 -> 17 steps (the
register -> verify -> login chain the P197 gates split).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3431, 1245, 86
FILES = 151
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3389, "web": 1244, "e2e": 86, "badge": 4719, "files": 151}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P197_TAIL = (
    "the standing register's email-outbox dispatcher row COMPLETED \u2014 the "
    "generic email outbox (schema rung v1.2.56: core.email_outbox + the "
    "\u00a717b RLS pair + the issuance evidence trigger \u2014 the census "
    "41/137/35 \u2192 42/141/36; the queue_email service + the "
    "dispatch_email_outbox management command, claim-at-send with "
    "idempotent retries; the six send sites routed \u2014 the verification, "
    "password-reset, invitation, breach-notification and reminder sends "
    "ride the queue, the invoice multi-part keeps its own send + the "
    "queue routing row); report 1's L-1-r1's FULL CLOSURE \u2014 the "
    "verified-email gates (the login ceremony answers the same "
    "state-blind 401 for an unverified email that a wrong password "
    "answers, the calm re-mint rides the P101 machinery; the webauthn "
    "finish + the refresh typed email_verification_required join the "
    "gate; the org-creation refuses the typed email_not_verified BEFORE "
    "any seed \u2014 an unverified creator never mints tenancy); the "
    "register \u2192 verify \u2192 login chain across the scripts (rls_smoke "
    "15 \u2192 17 steps, the substrate bootstrap's quoted-printable token "
    "read, the e2e runner + the password-reset/email-invitations specs "
    "re-aimed)"
)

P197_NOTE = (
    "P197 moved backend 3389 \u2192 3431 (+42 the outbox wave's rows ["
    + P197_TAIL
    + "]); web_unit 1244 \u2192 1245 (+1 the register family's re-aimed "
    "rows); e2e 86 unchanged. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P197 moved backend"):
        m["note"] = P197_NOTE + m["note"]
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
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped (+33 the P196 listing/UX rows [",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+42 the P197 outbox rows ["
        + P197_TAIL + "]; (+33 the P196 listing/UX rows [",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Backend row bumped")

    # 2. README's expected-output comment
    t = p.read_text()
    t = t.replace(
        f"# Expected output (post-2026-12-12 P196): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# Expected output (post-2026-12-12 P197): {BACKEND} passed, 0 failed, 0 skipped",
    )
    assert f"# Expected output (post-2026-12-12 P197): {BACKEND} passed" in t, (
        "README's expected-output comment must carry the new count"
    )
    p.write_text(t)
    print("README: expected-output comment bumped")

    # 3. CLAUDE.md — the Frontend status row (the p84 gate's own pair;
    #    web moved 1244 -> 1245 this wave; idempotent: either state accepted)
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
    print("CLAUDE.md: Frontend status row bumped (web 1244 -> 1245)")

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
        ".venv/bin/python -m pytest -q        # 3389 passed, 0 failed, 0 skipped (post-P196 —",
        ".venv/bin/python -m pytest -q        # 3431 passed, 0 failed, 0 skipped (post-P197 — +42 the outbox wave's rows ["
        + P197_TAIL + "]; post-P196 —",
    )
    assert "# 3431 passed, 0 failed, 0 skipped (post-P197 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    t = t.replace(
        "# 1244 passed (151 files)",
        "# 1245 passed (151 files)",
    )
    assert "# 1245 passed (151 files)" in t, (
        "the sandbox SKILL's §8 vitest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    P196_FULL = (
        "# expected (post-2026-12-12 P196): 3389 passed, 0 failed, 0 skipped "
    )
    P197_FULL = (
        "# expected (post-2026-12-12 P197): 3431 passed, 0 failed, 0 skipped "
    )
    t = t.replace(P196_FULL, P197_FULL)
    assert "# expected (post-2026-12-12 P197): 3431 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
