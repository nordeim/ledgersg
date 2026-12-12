#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178/P183/P184/P194 header)
"""P195 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P195 suite counts: backend 3313 -> 3356 (+43 the 2026-12-12
audit pair's F8 statutory rows: the 11-row acquired-as-going-concern
conjunct module [report 2's H-06 — schema rung v1.2.55 ADD COLUMN ONLY:
gst.retained_asset.acquired_as_going_concern; the claimed-OR-acquired
class in the $10,000 test; the declaration's threshold_class_sum key],
the 16-row final-segment module [report 2's M-07 — FILED/AMENDED-only
selection bounded by the deregistration date, the typed
outstanding_returns_unfiled refusal at creation + finalization, the
one-calendar-month due date preserving the day], the 7-row
review-invalidation module [report 2's M-10 — the P158 stamp-clear on
every schedule/declaration mutation], the 9-row box6-routed truth
module [report 2's L-01-r2 — BOTH boxes + the 9% reconciliation
observation]); web 1242 UNCHANGED (no frontend change this wave); e2e
86 UNCHANGED; the web file count stays 151. badge_total computed
here, never hand-typed (the P84 doctrine). ONE schema rung v1.2.54 ->
v1.2.55 (ADD COLUMN ONLY: gst.retained_asset.acquired_as_going_concern;
the census HOLDS at 41/137/35); the API guide moves 3.99.3 -> 3.99.4.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3356, 1242, 86
FILES = 151
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3313, "web": 1242, "e2e": 86, "badge": 4641, "files": 151}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P195_TAIL = (
    "report 2's H-06 COMPLETED \u2014 the F8 retained-asset threshold's "
    "claimed-OR-acquired conjunct (schema rung v1.2.55 ADD COLUMN ONLY: "
    "gst.retained_asset.acquired_as_going_concern \u2014 assets obtained as part of "
    "a business transferred as a going concern from a GST-registered person "
    "JOIN input_tax_claimed in the $10,000 open-market-value test; the "
    "declaration JSONB gains threshold_class_sum beside claimed_class_sum; "
    "the MES/A3PL deemed-claimed class rides input_tax_claimed itself); "
    "report 2's M-07 COMPLETED \u2014 the bounded segment + the calendar-month due "
    "date (the segment derives from FILED/AMENDED only, bounded by the "
    "deregistration date \u2014 a future DRAFT can no longer move it past the end; "
    "the typed outstanding_returns_unfiled refusal at creation AND "
    "finalization \u2014 the IRAS 'file all outstanding GST returns' order; the due "
    "date ONE CALENDAR MONTH preserving the day, month-length clamped \u2014 14 Nov "
    "\u2192 14 Dec, the IRAS liquidation example, not the following month's end); "
    "report 2's M-10 COMPLETED \u2014 the review invalidation on evidence mutation "
    "(a REVIEWED F8 that gains/loses a schedule row or re-states its "
    "declarations returns to COMPUTED with the reviewer stamps cleared \u2014 the "
    "P158 precedent: the stamps die with the status they certify; the "
    "trg_audit_gst_return row lands the evidence); report 2's L-01-r2 "
    "COMPLETED \u2014 the box1_box6_routed checklist truth (BOTH boxes must carry "
    "figures \u2014 the pre-fix item read routed on Box 1 alone; the 9% "
    "reconciliation observation + the override-reason rider for divergent "
    "histories)"
)

P195_NOTE = (
    "P195 moved backend 3313 \u2192 3356 (+43 the 2026-12-12 audit pair's F8 "
    "statutory rows ["
    + P195_TAIL
    + "]); web_unit 1242 unchanged (no frontend change this wave); e2e 86 "
    "unchanged. "
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P195 moved backend"):
        m["note"] = P195_NOTE + m["note"]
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
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped (+66 the P194 auth/session rows [",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+43 the P195 F8 statutory rows ["
        + P195_TAIL + "]; (+66 the P194 auth/session rows [",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Backend row bumped")

    # 2. README's expected-output comment
    p = REPO / "README.md"
    t = p.read_text()
    t = t.replace(
        f"# Expected output (post-2026-12-12 P194): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# Expected output (post-2026-12-12 P195): {BACKEND} passed, 0 failed, 0 skipped",
    )
    assert f"# Expected output (post-2026-12-12 P195): {BACKEND} passed" in t, (
        "README's expected-output comment must carry the new count"
    )
    p.write_text(t)
    print("README: expected-output comment bumped")

    # 3. CLAUDE.md — the Frontend status row (the p84 gate's own pair;
    #    web unchanged this wave — the assert still proves the pin)
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    assert f"16 pages, {WEB} unit + 86 e2e tests" in t, (
        "CLAUDE's Frontend status row must carry the unit count "
        "(the p84 corpus-truth gate)"
    )
    p.write_text(t)
    print("CLAUDE.md: Frontend status row verified (web unchanged)")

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
        ".venv/bin/python -m pytest -q        # 3313 passed, 0 failed, 0 skipped (post-P194 —",
        ".venv/bin/python -m pytest -q        # 3356 passed, 0 failed, 0 skipped (post-P195 — +43 the 2026-12-12 audit pair's F8 statutory rows ["
        + P195_TAIL + "]; post-P194 —",
    )
    assert "# 3356 passed, 0 failed, 0 skipped (post-P195 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    assert "# 1242 passed (151 files)" in t, (
        "the sandbox SKILL's §8 vitest line must still carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    P194_FULL = (
        "# expected (post-2026-12-12 P194): 3313 passed, 0 failed, 0 skipped "
    )
    P195_FULL = (
        "# expected (post-2026-12-12 P195): 3356 passed, 0 failed, 0 skipped "
    )
    t = t.replace(P194_FULL, P195_FULL)
    assert "# expected (post-2026-12-12 P195): 3356 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
