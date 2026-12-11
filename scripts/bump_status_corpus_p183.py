#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P183 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P183 suite counts: backend 3082 -> 3094 (+12 the F5
Box-13 P&L-sourcing rows [audit 2's H-03 + audit 1's AUD-06, the
standing register's head, ADR-P183-governed]: the new
test_box13_gl_sourcing_p183 module's 12 rows [the posted operating
revenue tie, the journal-only revenue inclusion, the grant exclusion,
the agency-receipt exclusion, the fixed-asset-disposal exclusion, the
capital-asset document line's GL-basis exclusion + the document-basis
carry + the variance disclosure, the credit-note netting through the
GL, the posted USD sale's SGD base, the mixed-book payload, the
supply-boxes-unchanged pin, the SQL-twin agreement, the DDL gate]); web
1232 -> 1234 (+2 the F5 panel's Box-13 reconciliation note rows); e2e
86 UNCHANGED; the web file count UNCHANGED at 150 (the suite appended
in place). badge_total computed here, never hand-typed (the P84
doctrine). Schema rung v1.2.49 ADDITIVE-ONLY (the census holds at
39/129/34).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3094, 1234, 86
FILES = 150
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3082, "web": 1232, "e2e": 86, "badge": 4400, "files": 150}

MANIFEST = REPO / "scripts" / "status_manifest.json"


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    p183_note = (
        "P183 moved backend 3082 → 3094 (+12 the F5 Box-13 P&L-sourcing rows "
        "[audit 2's H-03 + audit 1's AUD-06, the standing register's head, "
        "ADR-P183-governed — schema rung v1.2.49 ADDITIVE-ONLY: the GL journal "
        "read on REVENUE-typed accounts as the Box-13 basis, the document-sum "
        "disclosed as the reconciliation basis + the variance, the supply-side "
        "boxes unchanged] and web_unit 1232 → 1234 (+2 the F5 panel's Box-13 "
        "reconciliation note rows), e2e 86 unchanged. "
    )
    if not m["note"].startswith("P183 moved backend"):
        m["note"] = p183_note + m["note"]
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

    # 1. README.md — the badge surfaces + the two suite rows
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
    # the Backend-row bump: the P183 note prepends the standing note
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+12 the P183 P&L-sourcing rows: the F5 Box-13's accounting-basis repair [audit 2's H-03 + audit 1's AUD-06, ADR-P183 — schema rung v1.2.49 ADDITIVE-ONLY [gst.return's disclosed reconciliation pair], the census UNCHANGED at 39/129/34]: the GL journal read on REVENUE-typed accounts as the Box-13 basis [the IRAS exclusions ride the COA — the type-7 OTHER_INCOME family never feeds it], the pre-P183 document-sum disclosed as the reconciliation basis + the variance WARNed, the supply-side boxes unchanged, the SQL twin in-step; the p160/p148/tieout/p95 premise rows flipped in-step); ",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    # the Frontend-row bump: the P183 note prepends the standing note
    t = t.replace(
        f"| **Frontend Unit Tests** | {OLD['web']} passing ({OLD['files']} files; +1 the P182 statutory premise flip",
        f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files; +2 the P183 Box-13 reconciliation note rows [the F5 panel's variance note: both figures surface + the divergence class + the REVIEWED attestation remedy; the quiet-at-zero tie pin; the Box-13 label repair — 'Total value of supplies' → 'Total value of revenue', the IRAS form's own noun]; +1 the P182 statutory premise flip",
    )
    assert f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files" in t, (
        "the Frontend Unit row must carry the measured pair"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Backend/Frontend rows bumped")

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
        f"**{OLD['badge']:,} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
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
        f"**{OLD['badge']:,} Tests Passing** | {OLD['backend']} Backend + {OLD['web']} Frontend unit + {E2E} e2e ",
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

    # 6. the docker README's expected-totals surfaces (the gated row +
    #    the per-suite expect header; the provenance row stays the
    #    dated historical record) + the live first-boot schema pin
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Backend (expect {OLD['backend']} passed — the manifest's own count, see below)",
        f"### Backend (expect {BACKEND} passed — the manifest's own count, see below)",
    )
    t = t.replace(
        f"### Web unit (expect {OLD['web']} passed, {OLD['files']} files)",
        f"### Web unit (expect {WEB} passed, {FILES} files)",
    )
    t = t.replace(
        f"Expected suite totals: backend **{OLD['backend']} passed** · web **{OLD['web']}\npassed ({OLD['files']} files)**",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{WEB}\npassed ({FILES} files)**",
    )
    # the live first-boot schema pin v1.2.48 -> v1.2.49 (+ the
    # v1.2.48-volume upgrade note: the idempotent ALTER pair)
    t = t.replace(
        "`01-schema.sql` (the full v1.2.48 schema into `ledgersg_dev`) →",
        "`01-schema.sql` (the full v1.2.49 schema into `ledgersg_dev`) →",
    )
    t = t.replace(
        "(A volume built at v1.2.47 can instead apply the P182 rung's",
        "(A volume built at v1.2.48 can instead apply the P183 rung's",
    )
    t = t.replace(
        """idempotent `ADD COLUMN IF NOT EXISTS` pair — `ALTER TABLE
gst.threshold_snapshot ADD COLUMN IF NOT EXISTS
statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0, ADD COLUMN
IF NOT EXISTS forecast_amount NUMERIC(12,4` — on both databases;
fresh volumes simply boot at v1.2.48.)""",
        """idempotent `ADD COLUMN IF NOT EXISTS` pair — `ALTER TABLE
gst."return" ADD COLUMN IF NOT EXISTS box13_document_basis
NUMERIC(19,4) NOT NULL DEFAULT 0, ADD COLUMN IF NOT EXISTS
box13_gl_variance NUMERIC(19,4` — on both databases; fresh volumes
simply boot at v1.2.49.)""",
    )
    assert "the full v1.2.49 schema into" in t and (
        "simply boot at v1.2.49" in t
    ), "the docker README's schema pin must carry v1.2.49"
    p.write_text(t)
    print("docker/README.md: expected-totals surfaces + the schema pin bumped")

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

    # 8. the sandbox SKILL's §8 lines (the measured counts + the
    #    cycle note prepended per the family's own convention)
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        f".venv/bin/python -m pytest -q        # {OLD['backend']} passed, 0 failed, 0 skipped (post-P182 —",
        f".venv/bin/python -m pytest -q        # {BACKEND} passed, 0 failed, 0 skipped (post-P183 — +12 the F5 Box-13 P&L-sourcing rows [audit 2's H-03 + audit 1's AUD-06, ADR-P183 — the GL journal read on REVENUE-typed accounts as the Box-13 basis, the document-sum disclosed + the variance WARNed, schema rung v1.2.49 ADDITIVE-ONLY, the census UNCHANGED at 39/129/34]; post-P182 —",
    )
    t = t.replace(
        f"npx vitest run                       # {OLD['web']} passed ({OLD['files']} files) (post-P182 —",
        f"npx vitest run                       # {WEB} passed ({FILES} files) (post-P183 — +2 the F5 panel's Box-13 reconciliation note rows [the variance note + the quiet-at-zero tie pin]; post-P182 —",
    )
    assert f"# {BACKEND} passed, 0 failed, 0 skipped (post-P183 —" in t and (
        f"# {WEB} passed ({FILES} files) (post-P183 —" in t
    ), "the sandbox SKILL's §8 lines must carry the measured pair"
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line (the expected-output
    #    comment surface the corpus gate pins)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        f"# expected (post-2026-12-11 P182): {OLD['backend']} passed, 0 failed, 0 skipped",
        f"# expected (post-2026-12-11 P183): {BACKEND} passed, 0 failed, 0 skipped (+12 the P183 P&L-sourcing rows: the F5 Box-13's accounting-basis repair [audit 2's H-03 + audit 1's AUD-06, ADR-P183 — the GL journal read on REVENUE-typed accounts as the Box-13 basis, the document-sum disclosed + the variance WARNed, schema rung v1.2.49 ADDITIVE-ONLY]; ",
    )
    assert f"# expected (post-2026-12-11 P183): {BACKEND} passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")


if __name__ == "__main__":
    main()
