#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178/P183/P184 header)
"""P193 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P193 suite counts: backend 3200 -> 3247 (+47 the
2026-12-12 audit pair's statutory rows: the 14-row period-overlap
module [report 1's H-1 + report 2's H-02 — the frequency binding, the
overlap refusal, the filed gates, the v1.2.53 trigger backstop, the
concurrency serialisation, the F7/F8 exemptions, the adjacency
doctrine], the 4-row IGDS pair-gating module [report 2's H-03 — the
audit's own named missing fixture, non-IGDS + residual apportionment,
pinned at BOTH implementations], the 12-row ghost-id 404 walk [report
1's M-1 — the central handler's ObjectDoesNotExist mapping, the
parametrised endpoint families], the 5-row filed_late module [report
1's M-4 — the derived lateness evidence on the FILED/AMENDED surface],
the 2-row remedy-route module [report 1's L-4], the 7-row
health-detail-gate module [report 1's L-2 — the token-gated detail,
default-open, + the two 503-under-gate rows (the mypy ratchet's own
catch: the DB-down body under the gate carried the None-indexing
crash)], the 3-row token-expiry module [report 1's L-5 / report
2's M-06 — the config-derived access_expires]); web 1237 -> 1240 (+3
the credential-form method=post rows [report 2's H-01 — the no-JS
password-into-URL leak]); e2e 86 UNCHANGED; the web file count 150 ->
151. badge_total computed here, never hand-typed (the P84 doctrine).
ONE schema rung v1.2.52 -> v1.2.53 (TRIGGER-ONLY: the
gst.enforce_gst_period_overlap backstop + the compute_f5_return
IGDS-predicate rider; the census HOLDS at 41/137/35); the API guide
moves 3.99.1 -> 3.99.2 (the 404 mapping, the two 409 envelopes, the
filed_late/days_late fields, the true generation route, the
health-gate note).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3247, 1240, 86
FILES = 151
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3200, "web": 1237, "e2e": 86, "badge": 4523, "files": 150}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P193_NOTE = (
    "P193 moved backend 3200 \u2192 3247 (+47 the 2026-12-12 audit pair's statutory rows "
    "[report 1's H-1 + report 2's H-02 COMPLETED \u2014 the F5 period-overlap trio: the frequency "
    "binding (create_return_periods derives the frequency from core.organisation."
    "gst_filing_frequency; a conflicting body answers the typed 400 "
    "filing_frequency_conflict), the overlap refusal (the typed 409 overlapping_period "
    "naming the conflicting return; exact duplicates stay the idempotent skip's "
    "jurisdiction), the filed gates (generate_f5/file_return refuse the typed 409 "
    "overlapping_filed_period; F5-vs-F5 only \u2014 the F7 exemption holds), and the DB backstop "
    "gst.enforce_gst_period_overlap() (schema rung v1.2.53 TRIGGER-ONLY, the org-row FOR "
    "UPDATE serialisation \u2014 the census HOLDS at 41/137/35); report 2's H-03 COMPLETED \u2014 the "
    "IGDS pair-gating in BOTH implementations (the apportionment block re-derives Boxes "
    "18/20 only for IGDS orgs; the SQL twin gst.compute_f5_return gains the v_igds "
    "predicate \u2014 the audit's own named missing fixture pinned at both paths); report 1's "
    "M-1 COMPLETED \u2014 the ghost-id 404 mapping (the central handler maps Django's "
    "ObjectDoesNotExist to the typed not_found envelope; every unguarded .get() site "
    "inherits it); report 1's M-4 COMPLETED \u2014 the derived filed_late + days_late on the "
    "FILED/AMENDED surface (the lateness evidence no longer vanishes at the penalty "
    "moment); report 1's L-5 / report 2's M-06 COMPLETED \u2014 the config-derived "
    "access_expires; report 1's L-4 COMPLETED \u2014 the true generation route in the file "
    "refusals; report 1's L-2 COMPLETED \u2014 the HEALTH_DETAIL_TOKEN gate (default-open; "
    "the in-network probes send X-Health-Token) + the two 503-under-gate rows (the mypy "
    "ratchet's own catch: the DB-down body under the gate carried the None-indexing "
    "crash \u2014 the typing rider renders the blocks once, both bodies consult their own "
    "None-ness)]; web_unit 1237 \u2192 1240 (+3 the "
    "credential-form method=post rows [report 2's H-01 COMPLETED \u2014 the no-JS "
    "password-into-URL leak closed on the three credential forms]; the eslint trio "
    "cleared \u2014 0 errors / 0 warnings, report 2's L-03 COMPLETED); e2e 86 unchanged. "
)

P193_TAIL = (
    "report 1's H-1 + report 2's H-02 COMPLETED \u2014 the F5 period-overlap trio: the "
    "frequency binding (the org's own gst_filing_frequency is THE pattern; a conflicting "
    "body answers the typed 400 filing_frequency_conflict), the overlap refusal (the "
    "typed 409 overlapping_period; exact duplicates stay the idempotent skip's "
    "jurisdiction), the filed gates (the typed 409 overlapping_filed_period; F5-vs-F5 "
    "only, the F7 exemption holds) and the DB backstop gst.enforce_gst_period_overlap() "
    "(schema rung v1.2.53 TRIGGER-ONLY); report 2's H-03 COMPLETED \u2014 the IGDS "
    "pair-gating in BOTH implementations; report 1's M-1 COMPLETED \u2014 the ghost-id 404 "
    "mapping in the central handler; report 1's M-4 COMPLETED \u2014 the filed_late "
    "derived flag; report 1's L-5 / report 2's M-06 COMPLETED \u2014 the config-derived "
    "access_expires; report 1's L-4 COMPLETED \u2014 the true generation route; report 1's "
    "L-2 COMPLETED \u2014 the HEALTH_DETAIL_TOKEN gate; report 2's H-01 COMPLETED \u2014 "
    "the credential forms' method=post; report 2's L-03 COMPLETED \u2014 the eslint trio"
)


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P193 moved backend"):
        m["note"] = P193_NOTE + m["note"]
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
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+47 the P193 statutory rows ["
        + P193_TAIL + "]; ",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    p.write_text(t)
    print("README.md: badge + intro + the Backend row bumped")

    # 1b. README's Frontend Suite row (the web count DID move this cycle)
    t = p.read_text()
    t = t.replace(
        f"| **Frontend Suite** | {OLD['web']} passing (150 files)",
        f"| **Frontend Suite** | {WEB} passing ({FILES} files)",
    )
    t = t.replace(
        f"| **Frontend Suite** | {OLD['web']}/{OLD['web']} (",
        f"| **Frontend Suite** | {WEB}/{WEB} (",
    )
    p.write_text(t)

    # 2. CLAUDE.md — the Frontend row (the p84 gate's own pair; the web
    #    count moved 1237 -> 1240)
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    t = t.replace(
        f"| **Frontend** | Vitest | ✅ Suite Fully Green | **{OLD['web']} tests passing**",
        f"| **Frontend** | Vitest | ✅ Suite Fully Green | **{WEB} tests passing**",
    )
    t = t.replace(
        f"vitest {OLD['web']}/{OLD['web']} (150 files)",
        f"vitest {WEB}/{WEB} ({FILES} files)",
    )
    t = t.replace(
        f"**{OLD['web']} tests passing** (150 files",
        f"**{WEB} tests passing** ({FILES} files",
    )
    # the p84 corpus gate's own row: the Frontend status row carries
    # the unit + e2e split (the cycle's live catch — the drift gate
    # fired on the split the script's earlier rows did not cover)
    t = t.replace(
        f"16 pages, {OLD['web']} unit + 86 e2e tests",
        f"16 pages, {WEB} unit + 86 e2e tests",
    )
    assert f"16 pages, {WEB} unit + 86 e2e tests" in t, (
        "CLAUDE's Frontend status row must carry the new unit count "
        "(the p84 corpus-truth gate)"
    )
    p.write_text(t)
    print("CLAUDE.md: Frontend row + status-row split bumped")

    # 3. PAD — the Test Coverage row + the Test Breakdown twins
    p = REPO / "Project_Architecture_Document.md"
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
    ), "the PAD Test Coverage row must carry the new split"
    p.write_text(t)
    print("PAD: Test Coverage + Test Breakdown rows bumped")

    # 4. AGENTS.md — the Key-Metrics twin + the Test Breakdown twin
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
    ), "the AGENTS Key-Metrics row must carry the new split"
    p.write_text(t)
    print("AGENTS.md: Key-Metrics + Test Breakdown twins bumped")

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

    # 6. the docker README's expected-totals surfaces
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Backend (expect {OLD['backend']} passed — the manifest's own count, see below)",
        f"### Backend (expect {BACKEND} passed — the manifest's own count, see below)",
    )
    t = t.replace(
        f"### Web unit (expect {OLD['web']} passed — {OLD['files']} files)",
        f"### Web unit (expect {WEB} passed — {FILES} files)",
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
    # the p191 claims-wording gate's own row: the meta description's
    # gate-pinned count follows the manifest badge (the cycle's live
    # catch — the p84 corpus gate + the p191 badge gate BOTH fired)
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
        ".venv/bin/python -m pytest -q        # 3200 passed, 0 failed, 0 skipped (post-P192 —",
        ".venv/bin/python -m pytest -q        # 3247 passed, 0 failed, 0 skipped (post-P193 — +47 the 2026-12-12 audit pair's statutory rows ["
        + P193_TAIL + "]; post-P192 —",
    )
    t = t.replace(
        "npx vitest run                       # 1237 passed (150 files) (post-P191 —",
        "npx vitest run                       # 1240 passed (151 files) (post-P193 — +3 the credential-form method=post rows [report 2's H-01]; post-P191 —",
    )
    assert "# 3247 passed, 0 failed, 0 skipped (post-P193 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")

    # 9. DEPLOYMENT.md §7's expected pytest line
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    P192_FULL = (
        "# expected (post-2026-12-11 P192): 3200 passed, 0 failed, 0 skipped "
    )
    P193_FULL = (
        "# expected (post-2026-12-12 P193): 3247 passed, 0 failed, 0 skipped "
    )
    t = t.replace(P192_FULL, P193_FULL)
    assert "# expected (post-2026-12-12 P193): 3247 passed, 0 failed, 0 skipped" in t, (
        "the DEPLOYMENT §7 expected line must carry the measured count"
    )
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line bumped")

    # 9b. README's own expected-output comment
    p = REPO / "README.md"
    t = p.read_text()
    t = t.replace(
        "# Expected output (post-2026-12-11 P192): 3200 passed, 0 failed, 0 skipped",
        "# Expected output (post-2026-12-12 P193): 3247 passed, 0 failed, 0 skipped",
    )
    assert "# Expected output (post-2026-12-12 P193): 3247 passed" in t, (
        "README's expected-output comment must carry the new count"
    )
    p.write_text(t)
    print("README: expected-output comment bumped")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
