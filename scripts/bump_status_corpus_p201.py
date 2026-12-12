#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P200 header)
"""P201 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P201 suite counts: backend 3451 -> 3504 (+53 the
audit-residual wave's rows [the five 2026-12-12 independent audits'
validated residuals, TDD-first: the IGDS file-seam gate (the audits'
one High — a non-IGDS org's FILED receipt no longer leaks the IGDS
18/20 pair; _derive_igds_boxes threaded through compute-initial,
compute-final AND the ungated file_return seam), the F5↔FILED-F8
cross-type overlap guard (service + create-side + the v1.2.58 trigger
rung — TRIGGER-BODY-ONLY, the census HOLDS at 42/141; F7s stay exempt,
LIVE F8s stay re-derivable), the web safeRedirect guard (the
backslash-blind open-redirect closed at all three login sites), the
Low-cluster closes (the negative-rate typed refusal, the F8-shaped
duplicate-window skip, the unknown-frequency echo-check refusal, the
FORWARD monthly anchor, the unified TOTP code, the FILED-status
amendment copy, the relative pagination links, the package-derived
health version + the LEDGERSG_BUILD_SHA knob, the as-filed receipt
hash, the contact-role gate) + the backend Docker build-provenance
batch (the compose build anchor + the Dockerfile ARG/ENV bake + the
orchestrator's seamless checkout-SHA default + the health checker's
fail-soft provenance parse)]); web 1279 -> 1287 (+8 the safe-redirect
module + the mfa-card unify rows); the web file count 154 -> 155 (+1
src/lib/__tests__/safe-redirect.test.ts). e2e 86 UNCHANGED (the
mobile-nav 17/17 verdict re-proven on the standing TailwindCSS v4
gate). badge_total computed here, never hand-typed (the P84
doctrine). The mypy tests pin HOLDS at 4314 (the measured 4312 —
shrink headroom 2; the pin never rises). NO new policy/trigger/index
beyond the v1.2.58 rung (the census HOLDS at 42/141); the API guide
moves 3.99.7 -> 3.99.8 (the error-code/shape notes).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3504, 1287, 86
FILES = 155
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3451, "web": 1279, "e2e": 86, "badge": 4816, "files": 154}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P201_TAIL = (
    "the audits' one High closed (the IGDS file-seam gate — "
    "_derive_igds_boxes threaded through compute-initial, compute-final "
    "AND the ungated file_return seam; a non-IGDS org's FILED receipt no "
    "longer leaks the IGDS 18/20 pair; the REVIEWED box19 override meets "
    "the typed igds_section_requires_approval refusal, never a 500) + "
    "the F5\u2194FILED-F8 cross-type overlap guard (service + create-side "
    "+ the v1.2.58 trigger rung — TRIGGER-BODY-ONLY, the census HOLDS at "
    "42/141; F7s stay exempt per the P153 amendment contract, LIVE F8s "
    "stay re-derivable per the P196 doctrine) + the web safeRedirect "
    "guard (the backslash-blind open-redirect residual closed at all "
    "three login sites: new-URL origin-checked, backslash-refused) + the "
    "Low-cluster closes (the negative-rate typed refusal, the F8-shaped "
    "duplicate-window skip, the unknown-frequency echo-check refusal, "
    "the FORWARD monthly anchor per the P158 contract, the unified "
    "invalid_totp, the FILED-status amendment copy, the relative "
    "pagination links, the package-derived health version + the "
    "LEDGERSG_BUILD_SHA build-provenance knob, the as-filed receipt "
    "hash, the contact-role gate) + the backend Docker build-provenance "
    "batch (the compose build anchor + the Dockerfile ARG/ENV bake + "
    "the orchestrator's seamless checkout-SHA default + the health "
    "checker's fail-soft provenance parse)"
)

P201_NOTE = (
    "P201 moved backend 3451 \u2192 3504 (+53 the audit-residual wave's "
    "rows [" + P201_TAIL + "]); web_unit 1279 \u2192 1287 (+8 the "
    "safe-redirect module + the mfa-card unify rows); the web file "
    "count 154 \u2192 155; e2e 86 unchanged (the mobile-nav 17/17 "
    "standing TailwindCSS v4 verdict re-proven). "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P201 moved backend"):
        m["note"] = P201_NOTE + m["note"]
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
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped (+2 the P200 mirror-residual rows [",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+53 the P201 audit-residual rows ["
        + P201_TAIL + "]; (+2 the P200 mirror-residual rows [",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Backend row bumped")

    # 2. README's expected-output comment
    t = p.read_text()
    t = t.replace(
        f"# Expected output (post-2026-12-12 P200): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# Expected output (post-2026-12-13 P201): {BACKEND} passed, 0 failed, 0 skipped",
    )
    assert f"# Expected output (post-2026-12-13 P201): {BACKEND} passed" in t, (
        "README's expected-output comment must carry the new count"
    )
    p.write_text(t)
    print("README: expected-output comment bumped")

    # 3. CLAUDE.md — the Frontend status row (the p84 gate's own pair)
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
    print(f"CLAUDE.md: Frontend status row bumped (web {OLD['web']} -> {WEB})")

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
        ".venv/bin/python -m pytest -q        # 3451 passed, 0 failed, 0 skipped (post-P200 — +2 the mirror-residual wave's rows [",
        ".venv/bin/python -m pytest -q        # 3504 passed, 0 failed, 0 skipped (post-P201 — +53 the audit-residual wave's rows ["
        + P201_TAIL + "]; post-P200 — +2 the mirror-residual wave's rows [",
    )
    assert "# 3504 passed, 0 failed, 0 skipped (post-P201 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    t = t.replace(
        "# 1279 passed (154 files)",
        "# 1287 passed (155 files)",
    )
    assert "# 1287 passed (155 files)" in t, (
        "the sandbox SKILL's §8 vitest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line (re-aimed in-step)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        "# expected (post-2026-12-12 P200): 3451 passed, 0 failed, 0 skipped (+2 the p200 CORS-knob module [",
        "# expected (post-2026-12-13 P201): 3504 passed, 0 failed, 0 skipped (+53 the p201 audit-residual modules ["
        + P201_TAIL + "]; (+2 the p200 CORS-knob module [",
    )
    assert "# expected (post-2026-12-13 P201): 3504 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line re-aimed (post-P201)")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
