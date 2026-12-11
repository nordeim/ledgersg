#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178 header)
"""P182 corpus-truth bump: the manifest + every CURRENT-status surface.

The measured P182 suite counts: backend 3063 -> 3082 (+19 the
registration monitor's STATUTORY-basis redesign [audit 2's H-02, the
standing register's head, ADR-P182-governed]: the new
test_turnover_monitor_statutory_p182 module's 19 rows [the strict
exactly-S$1m boundary, the one-cent crossing + the 30-January
deadline + the overdue state, the year-boundary basis flip, the
capital-asset-only crossing + the mixed case + the run-rate exclusion
+ the F5-boxes still carrying the sale, the mid-year rolling crossing
never firing the statutory bands, the declared-forecast WARNING at
zero trailing sales, the expired forecast, the exactly-at-threshold
forecast, the validator's four typed refusals, the snapshot upsert
writing the two new columns + the NULL-forecast row, the DDL gate
(the two columns + the pinned header), the view pair]); web_unit 1231
-> 1232 (+1 the turnover-banner suite's statutory premise flip [6
rows replacing 5: the calendar-year CRITICAL copy + the deadline +
the overdue state + the open-window variant, the declared-forecast
WARNING copy with the evidence basis, the run-rate WATCH band]);
e2e 86 UNCHANGED; the web file count UNCHANGED at 150 (the suite
replaced in place). badge_total computed here, never hand-typed (the
P84 doctrine). Schema rung v1.2.48 ADDITIVE-ONLY (the census holds
at 39/129/34).
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3082, 1232, 86
FILES = 150
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3063, "web": 1231, "e2e": 86, "badge": 4380, "files": 150}

MANIFEST = REPO / "scripts" / "status_manifest.json"


def main() -> None:
    m = json.loads(MANIFEST.read_text())
    p182_note = (
        "P182 moved backend 3063 → 3082 (+19 the registration monitor's "
        "STATUTORY-basis redesign [audit 2's H-02, the standing register's head, "
        "ADR-P182-governed — schema rung v1.2.48 ADDITIVE-ONLY: the completed "
        "calendar year strictly > S$1M + the 30-January application window, the "
        "capital-asset exclusion riding the FIXED_ASSET COA sub-type, the "
        "operator-declared evidenced forecast (the P157 policy key "
        "gst_registration_forecast), the rolling run-rate informational only] and "
        "web_unit 1231 → 1232 (+1 the turnover-banner suite's statutory premise "
        "flip), e2e 86 unchanged. "
    )
    if not m["note"].startswith("P182 moved backend"):
        m["note"] = p182_note + m["note"]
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
    # the Backend-row bump: the P182 note prepends the standing note
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped (+19 the P182 statutory rows: the registration monitor's ADR-P182 redesign [audit 2's H-02, the standing register's head] — schema rung v1.2.48 ADDITIVE-ONLY [gst.threshold_snapshot's statutory_cy_revenue + forecast_amount, the census UNCHANGED at 39/129/34]: the completed calendar year strictly > S$1M with the 30-January application window + the overdue state, the capital-asset exclusion riding the FIXED_ASSET COA sub-type, the operator-declared evidenced forecast [the P157 policy key gst_registration_forecast], the rolling run-rate informational only; the p155 module's premise rows flipped in-step); ",
    )
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t, (
        "the Backend Suite row must carry the measured count"
    )
    # the Frontend-row bump: the P182 note prepends the standing note
    t = t.replace(
        f"| **Frontend Unit Tests** | {OLD['web']} passing ({OLD['files']} files; +42 the P181 hooks-tier tier-test batch",
        f"| **Frontend Unit Tests** | {WEB} passing ({FILES} files; +1 the P182 statutory premise flip [the turnover-banner suite's 6 rows replacing 5: the calendar-year CRITICAL copy + the 30-January deadline + the overdue state + the open-window variant, the declared-forecast WARNING copy with the operator's own evidence basis riding the copy, the run-rate WATCH band, the quiet NONE + registered-org pins]; +42 the P181 hooks-tier tier-test batch",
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
    #    dated historical record)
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
    assert f"### Backend (expect {BACKEND} passed" in t and (
        f"### Web unit (expect {WEB} passed, {FILES} files)" in t
    ), "the docker README's expected-totals surfaces must carry the measured pair"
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

    # 8. the sandbox SKILL's §8 lines (the measured counts + the
    #    cycle note prepended per the family's own convention)
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        f".venv/bin/python -m pytest -q        # {OLD['backend']} passed, 0 failed, 0 skipped (post-P179 —",
        f".venv/bin/python -m pytest -q        # {BACKEND} passed, 0 failed, 0 skipped (post-P182 — +19 the P182 statutory rows: the registration monitor's ADR-P182 redesign [audit 2's H-02, the standing register's head — the completed calendar year strictly > S$1M + the 30-January window, the capital-asset exclusion riding the FIXED_ASSET COA sub-type, the operator-declared evidenced forecast (the P157 policy key gst_registration_forecast), the rolling run-rate informational only; schema rung v1.2.48 ADDITIVE-ONLY — gst.threshold_snapshot's statutory_cy_revenue + forecast_amount, the census UNCHANGED at 39/129/34]; post-P181 — UNCHANGED by that sprint; post-P179 —",
    )
    t = t.replace(
        f"npx vitest run                       # {OLD['web']} passed ({OLD['files']} files) (post-P181 —",
        f"npx vitest run                       # {WEB} passed ({FILES} files) (post-P182 — +1 the statutory premise flip [the turnover-banner suite's 6 rows replacing 5: the calendar-year CRITICAL copy + the deadline + the overdue state, the declared-forecast WARNING copy with the evidence basis, the run-rate WATCH band]; post-P181 —",
    )
    assert f"# {BACKEND} passed, 0 failed, 0 skipped (post-P182 —" in t and (
        f"# {WEB} passed ({FILES} files) (post-P182 —" in t
    ), "the sandbox SKILL's §8 lines must carry the measured pair"
    p.write_text(t)
    print("sandbox SKILL: §8 pytest + vitest lines bumped")


if __name__ == "__main__":
    main()
