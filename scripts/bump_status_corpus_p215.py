#!/usr/bin/env python3
# ruff: noqa: E501 — this file's business is long lines: the wrap pairs carry the exact corpus replace-pair strings as data (the P59 convention, the P178-P215 headers)
"""P215 — the corpus bump (the measured matrix moves the status surfaces).

The surfaces (the test_no_status_corpus_drift_p84 gate pins them to the
manifest): scripts/status_manifest.json, README.md (the badge + the
intro + the Backend row + the expected-output comment), CLAUDE.md (the
frontend status row), the PAD + AGENTS Test Coverage/Breakdown twins,
docker/run_z_sandbox_tests.sh (the expect-lines), docker/README.md (the
expected-totals surfaces), the poster (badge + stat-note + meta + the
tests tile's four fields + the sprint-era surfaces re-aimed at P215),
the sandbox SKILL §8, DEPLOYMENT §7's expected line, and the
app-tier family's in-step re-aims (apps/backend/TESTING.md's tail
count + the Hostinger skill's figure rows — the p213/p214 gates' own
pinned surfaces).

Run from the repo root:  python3 scripts/bump_status_corpus_p215.py
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 3777, 1314, 86
FILES = 160
BADGE = BACKEND + WEB + E2E
OLD = {"backend": 3764, "web": 1314, "e2e": 86, "badge": 5164, "files": 160}
MANIFEST = REPO / "scripts" / "status_manifest.json"

P215_TAIL = (
    "the host-adaptation env-seam merge wave — the Hostinger VPS change request CR-1…CR-4 (docs/changes_merge_request_with_justifications.md, the pending upstream decision Addendum 8 records) merged upstream as four default-parity env seams: CR-4 the playwright webServer.url readiness probe honours PLAYWRIGHT_BASE_URL (the baseURL line's own expression — a hardcoded loopback probe never reuses the running server on a host where the dev server is reachable at the env URL but not at loopback, the duplicate-dev-server .next corruption class); CR-2 the testing cache LOCATION honours TEST_REDIS_URL in the same file's own P62/BE-C1 DB_NAME doctrine (os.environ.get, invocation-env-only — the CR document's config() form measurably resolves an EMPTY .env row to '' instead of the default, the decouple empty-row trap the .env.example→.env copy flow would trip); CR-1 the development ALLOWED_HOSTS honours the env seam in the base profile's own Csv() idiom (base.py:97's exact cast, the P96 loopback-pair default posture preserved); CR-3 the five live-DB DSN test files (9 sites) honour TEST_PG_HOST via the concatenation form (the {db} placeholder + the literal 5432 port untouched; the literal VPS socket path merged NOWHERE — the never-merge guard row pins that): the standing gate tests/security/test_host_adaptation_env_seams_p215.py (13 rows — the seam rows + the default-parity controls + the env-honour subprocess proofs + the never-merge guard) pins every seam to the default-parity contract (env unset → byte-identical values, the canonical/CI/docker behaviour unchanged by construction); NO schema rung — v1.2.65 holds, the census HOLDS at 42/141; NO production behaviour change"
)

P215_NOTE = (
    "P215 moved backend 3764 \u2192 3777 (+13 "
    + P215_TAIL
    + "); vitest holds at 1314; e2e holds at 86. Badge 5164 \u2192 5177. "
)


def main() -> None:
    # 0. the manifest
    m = json.loads(MANIFEST.read_text())
    if "note" in m and not m["note"].startswith("P215 moved"):
        m["note"] = P215_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "badge_total": BADGE,
            "generated_at": "2026-12-14",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"manifest: backend={BACKEND} web={WEB} e2e={E2E} badge={BADGE}")

    # 1. README.md — the badge surfaces + the intro + the Backend row
    #    + the expected-output comment's wave chain (the P215 row
    #    prepended)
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
    assert old_enc in t, "the README badge's encoded old shape is missing"
    t = t.replace(old_enc, new_enc)
    t = t.replace(
        f"multiple layers with **{OLD['badge']:,} tests passing** "
        f"({OLD['backend']} backend + {OLD['web']} frontend unit + {OLD['e2e']} e2e:",
        f"multiple layers with **{BADGE:,} tests passing** "
        f"({BACKEND} backend + {WEB} frontend unit + {E2E} e2e:",
    )
    t = t.replace(
        f"| **Backend Suite** | {OLD['backend']} passing, 0 skipped",
        f"| **Backend Suite** | {BACKEND} passing, 0 skipped",
    )
    t = t.replace(
        "(+13 the p214 app-tier doc-truth modules [",
        "(+13 the p215 host-adaptation env-seam modules ["
        + P215_TAIL
        + "]; (+13 the p214 app-tier doc-truth modules [",
        1,
    )
    t = t.replace(
        f"# Expected output (post-2026-12-14 P214): {OLD['backend']} passed",
        f"# Expected output (post-2026-12-14 P215): {BACKEND} passed",
        1,
    )
    assert f"tests-{BADGE}%20passing" in t
    assert f"| **Backend Suite** | {BACKEND} passing, 0 skipped" in t
    assert f"{BACKEND} passed, 0 failed, 0 skipped" in t, (
        "the README expected-output comment must carry the measured count"
    )
    p.write_text(t)
    print("README.md: badge + intro + Backend row + expected comment bumped")

    # 2. CLAUDE.md — the frontend status row (web count unchanged; verify)
    p = REPO / "CLAUDE.md"
    t = p.read_text()
    assert f"16 pages, {WEB} unit + 86 e2e tests" in t
    print(f"CLAUDE.md: Frontend status row verified (web {WEB})")

    # 3. PAD + AGENTS — the Test Coverage row + the Test Breakdown twins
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

    # 4. the z-sandbox mirror's expect-lines (the runner's three surfaces)
    p = REPO / "docker" / "run_z_sandbox_tests.sh"
    t = p.read_text()
    t = t.replace(
        f"#   3. Runs the backend suite ({OLD['backend']}) from the MOUNTED tree",
        f"#   3. Runs the backend suite ({BACKEND}) from the MOUNTED tree",
    )
    t = t.replace(
        f"#   backend pytest {OLD['backend']} passed · vitest {OLD['web']} passed · e2e {E2E} passed",
        f"#   backend pytest {BACKEND} passed · vitest {OLD['web']} passed · e2e {E2E} passed",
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

    # 5. the docker README's expected-totals surfaces
    p = REPO / "docker" / "README.md"
    t = p.read_text()
    t = t.replace(
        f"### Backend (expect {OLD['backend']} passed — the manifest's own count, see below)",
        f"### Backend (expect {BACKEND} passed — the manifest's own count, see below)",
    )
    t = t.replace(
        f"Expected suite totals: backend **{OLD['backend']} passed** · web **{OLD['web']} passed ({OLD['files']} files)**",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{OLD['web']} passed ({FILES} files)**",
    )
    t = t.replace(
        f"Expected suite totals: backend **{OLD['backend']} passed** · web **{OLD['web']}\npassed ({OLD['files']} files)**",
        f"Expected suite totals: backend **{BACKEND} passed** · web **{OLD['web']}\npassed ({FILES} files)**",
    )
    assert f"### Backend (expect {BACKEND} passed" in t, (
        "the docker README's backend expect header must carry the measured count"
    )
    assert f"Expected suite totals: backend **{BACKEND} passed**" in t, (
        "the docker README's expected-totals row (the wrapped or single-line "
        "shape) must carry the measured count — the p178 parity gate pins it"
    )
    p.write_text(t)
    print("docker/README.md: expected-totals surfaces bumped")

    # 6. the poster — the badge + the stat-note counts + the meta
    #    description + the tests tile's FOUR fields + the sprint-era
    #    surfaces re-aimed at P215 (the p213 gate's own pinned rows)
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
        f'<b class="num" data-n="{OLD["badge"]}" data-final="{OLD["badge"]:,}" aria-hidden="true">{OLD["badge"]:,}</b><span class="sr-only">{OLD["badge"]:,}</span>',
        f'<b class="num" data-n="{BADGE}" data-final="{BADGE:,}" aria-hidden="true">{BADGE:,}</b><span class="sr-only">{BADGE:,}</span>',
    )
    t = t.replace(
        f"RLS multi-tenancy and {OLD['badge']:,} gate-pinned tests.",
        f"RLS multi-tenancy and {BADGE:,} gate-pinned tests.",
    )
    t = t.replace(
        "Figures as of sprint P214 · schema v1.2.65 · manifest 2026-12-14",
        "Figures as of sprint P215 · schema v1.2.65 · manifest 2026-12-14",
    )
    t = t.replace(
        "REMEDIATION_PLAN_2026-12-14_P214.md",
        "REMEDIATION_PLAN_2026-12-14_P215.md",
    )
    t = t.replace(
        "remediation plan (P214)",
        "remediation plan (P215)",
    )
    t = t.replace(
        "RED→GREEN sprints · latest P214",
        "RED→GREEN sprints · latest P215",
    )
    assert f' data-n="{BADGE}"' in t, "the poster's badge counter must carry the new total"
    assert f"{BADGE:,} gate-pinned tests" in t, (
        "the poster's meta description must carry the manifest badge "
        "(the p191 claims-wording gate)"
    )
    assert "latest P215" in t, "the poster's sprint tile must carry the new wave"
    assert "REMEDIATION_PLAN_2026-12-14_P215.md" in t, (
        "the poster's plan links must carry the new wave's plan"
    )
    p.write_text(t)
    print("poster: badge + stat-note + meta + tests tile + sprint surfaces bumped")

    # 7. the sandbox SKILL's §8 pytest line (vitest unchanged at 1314)
    p = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    t = p.read_text()
    t = t.replace(
        f".venv/bin/python -m pytest -q        # {OLD['backend']} passed, 0 failed, 0 skipped (post-P214 — +13 the app-tier doc-truth rows [",
        f".venv/bin/python -m pytest -q        # {BACKEND} passed, 0 failed, 0 skipped (post-P215 — +13 the host-adaptation env-seam rows ["
        + P215_TAIL + "]; post-P214 — +13 the app-tier doc-truth rows [",
        1,
    )
    assert f"# {BACKEND} passed, 0 failed, 0 skipped (post-P215 —" in t, (
        "the sandbox SKILL's §8 pytest line must carry the measured count"
    )
    assert "# 1314 passed (160 files)" in t, (
        "the sandbox SKILL's §8 vitest line must carry the measured count"
    )
    p.write_text(t)
    print("sandbox SKILL: §8 pytest line bumped (vitest unchanged at 1314)")

    # 8. DEPLOYMENT.md §7's expected pytest line (re-aimed in-step)
    p = REPO / "docs" / "DEPLOYMENT.md"
    t = p.read_text()
    t = t.replace(
        f"# expected (post-2026-12-14 P214): {OLD['backend']} passed, 0 failed, 0 skipped (+13 the p214 app-tier doc-truth modules [",
        f"# expected (post-2026-12-14 P215): {BACKEND} passed, 0 failed, 0 skipped (+13 the p215 host-adaptation env-seam modules ["
        + P215_TAIL + "]; (+13 the p214 app-tier doc-truth modules [",
        1,
    )
    assert (
        f"# expected (post-2026-12-14 P215): {BACKEND} passed, 0 failed, 0 skipped"
        in t
    ), "the DEPLOYMENT §7 expected line must carry the measured count"
    p.write_text(t)
    print("DEPLOYMENT.md: §7 expected line re-aimed (post-P215)")

    # 9. the app-tier family's in-step re-aims (the p213/p214 gates'
    #    own pinned surfaces): the TESTING.md tail count + the
    #    Hostinger skill's figure rows
    p = REPO / "apps" / "backend" / "TESTING.md"
    t = p.read_text()
    t = t.replace(
        f"**Test Count**: {OLD['backend']} (manifest-pinned",
        f"**Test Count**: {BACKEND} (manifest-pinned",
    )
    assert f"**Test Count**: {BACKEND} (manifest-pinned" in t, (
        "the TESTING.md tail count must carry the measured count"
    )
    p.write_text(t)
    print("apps/backend/TESTING.md: tail count re-aimed in-step")

    p = REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md"
    t = p.read_text()
    t = t.replace(
        f"pytest **{OLD['backend']}/{OLD['backend']}**, vitest **{OLD['web']}/{OLD['web']}**",
        f"pytest **{BACKEND}/{BACKEND}**, vitest **{OLD['web']}/{OLD['web']}**",
    )
    t = t.replace(
        f"pytest **{OLD['backend']}** · vitest **{OLD['web']}**",
        f"pytest **{BACKEND}** · vitest **{OLD['web']}**",
    )
    t = t.replace(
        f"# → {OLD['backend'] - 1} passed + this 1 = {OLD['backend']}/{OLD['backend']}",
        f"# → {BACKEND - 1} passed + this 1 = {BACKEND}/{BACKEND}",
    )
    assert f"pytest **{BACKEND}/{BACKEND}**" in t, (
        "the Hostinger skill's end-state figure row must carry the measured count"
    )
    p.write_text(t)
    print("Hostinger skill: figure rows re-aimed in-step")

    print(f"ALL SURFACES BUMPED: backend {BACKEND} · web {WEB} ({FILES} files) · e2e {E2E} · badge {BADGE}")


if __name__ == "__main__":
    main()
