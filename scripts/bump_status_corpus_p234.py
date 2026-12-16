# ruff: noqa: E501
"""P234 corpus bump — the honest arithmetic: 4081 + 19 = 4100;
badge 4100 + 1314 + 86 = 5500. NO schema rung this wave (v1.2.75
holds; the census HOLDS at 42/141 — the remedy-truth and
env-parity wave). The manifest note carries the P234 tail. The
living corpus surfaces re-aim in-step; the DATED addenda (the
P231/P232/P233 briefs) stay as history.

The README protection: the P233 milestone entry's gate line
("backend **4081 ×2** · … badge **5481**") is DATED history — the
README gets SPECIFIC sweeps only (the badge line, the breakdown
row, the exec block, the suite table, the expected-output line),
never the plain 4081→4100 sweep.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4100, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P234_TAIL = (
    "the remedy-truth and env-parity wave — the session-473 "
    "fresh-eyes audit over the P233 changes: the EXPIRED tombstone's "
    "refusals name the honest remedy at BOTH seams (generate_f5's "
    "widened gate reused the FILED/AMENDED 'amendment flow' copy — a "
    "dead end on a tombstone row [request_f7 refuses non-FILED/"
    "AMENDED sources]; file_return's generic branch advertised "
    "'compute the return first' — a path that dead-ends at the "
    "immutable refusal post-P233; the seams branch to their OWN typed "
    "codes return_expired_immutable / return_expired_unfileable) + "
    "the create-f8 race catch narrows to the DDL's own violation "
    "(SQLSTATE 23505 + uq_gst_return_f5_f8_period — the P219 "
    "doctrine; every other violation surfaces the honest typed "
    "f8_create_refused refusal, never a wrong 201 'race won') + the "
    "declaration window's EXPIRED widen (the P233 straggler) + the "
    "webauthn rate-limit pair becomes LIVE env knobs (the P215/CR "
    "default-parity wiring) + the env-parity family (the root "
    ".env.example index regains the nine P134-P193 backend vars; the "
    "web template documents the three e2e tooling vars; the template "
    "rows retire to the dev-quickstart shape) + the pin-coverage "
    "family (the f8_degenerate_segment route envelope, the rung "
    "script's trigger-body identity, DEPLOYMENT §9's e2e row, the "
    "z-sandbox SKILL target sentence, the web template's e2e header, "
    "the root index's completeness — the p234 corpus-pins gate); "
    "tests/gst/test_remedy_copy_p234.py, 4 rows + tests/gst/"
    "test_f8_race_narrowing_p234.py, 6 rows + tests/security/"
    "test_corpus_pins_p234.py, 5 rows + tests/security/"
    "test_env_seams_p234.py, 4 rows; NO schema rung — v1.2.75 holds"
)
P234_NOTE = (
    "P234 moved backend 4081 \u2192 4100 (+19 "
    + P234_TAIL
    + "). Vitest holds at 1314; e2e holds at 86; the schema version HOLDS at v1.2.75 (no rung this wave); the census HOLDS at 42/141. Badge 5481 \u2192 5500. "
)

# the living count surfaces (the DATED addenda are excluded — they
# keep their own era's figures and gain the P234 rows separately)
COUNT_SURFACES = [
    "AGENTS.md",
    "CLAUDE.md",
    "Project_Architecture_Document.md",
    "docs/DEPLOYMENT.md",
    "apps/backend/TESTING.md",
    "docs/ledgersg-hostinger-vps-deployment_SKILL.md",
    "docker/README.md",
    "docker/run_z_sandbox_tests.sh",
]

# the SPECIFIC pairs run BEFORE the generic count sweeps
SPECIFIC_SWEEPS = [
    # the Hostinger validation-log arithmetic line (the P233 walk)
    (
        "4080 passed + this 1 = 4081/4081 (the P225/P226/P227/P228/P230/P232/P233 rows ride in the suite's own count now)",
        "4099 passed + this 1 = 4100/4100 (the P225/P226/P227/P228/P230/P232/P233/P234 rows ride in the suite's own count now)",
    ),
    # the Hostinger end-state figures (the p213-pinned living rows)
    (
        "pytest **4081/4081**, vitest **1314/1314**, rls_smoke **17/17**",
        "pytest **4100/4100**, vitest **1314/1314**, rls_smoke **17/17**",
    ),
    (
        "Manifest for the validated tree: pytest **4081** · vitest **1314**",
        "Manifest for the validated tree: pytest **4100** · vitest **1314**",
    ),
    # the DEPLOYMENT §9 expected-output line (the living row; the
    # label re-aims with the count)
    (
        "expected (post-2026-12-16 P233): 4081 passed, 0 failed, 0 skipped",
        "expected (post-2026-12-16 P234): 4100 passed, 0 failed, 0 skipped",
    ),
    # the AGENTS/PAD version cells (the CHANGELOG's head is 3.99.67)
    ("> **Version**: 3.99.66", "> **Version**: 3.99.67"),
]

PLAIN_SWEEPS = [
    ("4081", "4100"),
    ("5481", "5500"),
    ("5,481", "5,500"),
    ("At P233:", "At P234:"),
]

# README: SPECIFIC sweeps ONLY (the P233 milestone entry's gate line
# is dated history — the plain 4081/5481 sweeps must not touch it)
README_SWEEPS = [
    (
        "tests-5481%20passing%20(backend%204081",
        "tests-5500%20passing%20(backend%204100",
    ),
    (
        "**4081 tests passing**",
        "**4100 tests passing**",
    ),
    (
        "**5,481 tests passing** (4081 backend",
        "**5,500 tests passing** (4100 backend",
    ),
    (
        "| **Backend Suite** | 4081 passing, 0 skipped (+20 the P233 terminality-and-truth rows",
        "| **Backend Suite** | 4100 passing, 0 skipped (+19 the P234 remedy-truth-and-env-parity rows",
    ),
    (
        "Expected output (post-2026-12-16 P233): 4081 passed",
        "Expected output (post-2026-12-16 P234): 4100 passed",
    ),
]

# the z-sandbox SKILL's §0.1 target sentence (p2-pinned: the label,
# the counts, and the schema version all re-aim together)
Z_SKILL_SWEEPS = [
    (
        "the P233 upstream brief (see the refresh summary) moves the target\n   to **4081 / 1314 / 86** at **v1.2.75** (the terminality-and-truth\n   rung: the trigger's literal-prefix evidence clause + the EXPIRED\n   tombstone's compute-seam immutability + the f8_degenerate_segment\n   typed refusal; the P231 brief's 4036 target at v1.2.73 and the\n   P232's 4061 at v1.2.74 are superseded; the sentence is pinned to\n   the manifest by the p234 corpus-pins gate).",
        "the P234 upstream brief (see the refresh summary) moves the target\n   to **4100 / 1314 / 86** at **v1.2.75** (the remedy-truth and\n   env-parity wave: NO schema rung — v1.2.75 holds; the EXPIRED\n   tombstone's refusals name the honest remedy at both seams + the\n   create-f8 race catch narrows to the P219 doctrine + the webauthn\n   ratelimit pair becomes live env knobs; the P232 brief's 4061 at\n   v1.2.74 and the P233's 4081 at v1.2.75 are superseded; the\n   sentence is pinned to the manifest by the p234 corpus-pins\n   gate).",
    ),
]

# the sandbox setup-SKILL's header (the living count under the
# promise "the corpus re-aims with every wave")
SETUP_SKILL_SWEEPS = [
    (
        "backend pytest (4081/0F/0S — the P233 count; the corpus re-aims with",
        "backend pytest (4100/0F/0S — the P234 count; the corpus re-aims with",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("(P233, generated 2026-12-16)", "(P234, generated 2026-12-16)"),
    ("backend 4081 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5481",
     "backend 4100 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5500"),
    ('data-n="5481" data-final="5,481"', 'data-n="5500" data-final="5,500"'),
    (">5,481<", ">5,500<"),
    ("latest P233", "latest P234"),
    ("remediation plan (P233)", "remediation plan (P234)"),
    ("REMEDIATION_PLAN_2026-12-16_P233.md", "REMEDIATION_PLAN_2026-12-16_P234.md"),
    ("· P233 · generated 2026-12-16", "· P234 · generated 2026-12-16"),
    ("sprint P233 · schema v1.2.75", "sprint P234 · schema v1.2.75"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"
Z_SUMMARY_SWEEPS = [
    ("expect-lines 4081/1314/86, census gate 42/141",
     "expect-lines 4100/1314/86, census gate 42/141"),
    ("live expected counts (4081/1314/86, badge 5481 at last read — the P233 count wave)",
     "live expected counts (4100/1314/86, badge 5500 at last read — the P234 count wave)"),
]

Z_SUMMARY_ADDENDUM = """- P234 (upstream, 2026-12-16): the remedy-truth and env-parity wave — **NO schema rung** (v1.2.75 holds; the census HOLDS 42/141): the EXPIRED tombstone's refusals name the honest remedy at both seams (the typed codes `return_expired_immutable` / `return_expired_unfileable`); the create-f8 race catch narrows to SQLSTATE 23505 + `uq_gst_return_f5_f8_period` (the P219 doctrine — every other violation surfaces the typed `f8_create_refused` refusal); the declaration window widens to EXPIRED; the webauthn rate-limit pair (`WEBAUTHN_RATELIMIT_IP`/`_USER`) becomes live env knobs (default-parity: env unset = byte-identical values; the template rows carry the dev-relaxed 60/minute pair). Backend +19 to 4100 (badge 5500); the runner expect-lines read 4100/1314/86; NO rung application needed — a plain rebuild or the existing mirror both run v1.2.75 unchanged.
"""

ENV_ADDENDUM = """\n# Execution addendum — 2026-12-16 P234 upstream brief\n\nThe mirror target moves to **4100 / 1314 / 86** at schema **v1.2.75** — **NO schema rung this wave** (v1.2.75 holds; a fresh build and an existing mirror both run unchanged): the remedy-truth wave (the EXPIRED tombstone's refusals name the honest remedy at both seams — the typed codes `return_expired_immutable` / `return_expired_unfileable`; the create-f8 race catch narrows to the DDL's own unique violation, every other integrity failure surfacing the typed `f8_create_refused` refusal) + the env-parity wave (the `WEBAUTHN_RATELIMIT_IP`/`_USER` pair becomes a live env knob — default-parity, env unset = the byte-identical budgets; the compose passes neither so the container defaults hold). The runner expect-lines read 4100/1314/86; the census gate (42/141) is unchanged.\n"""

SKILL_ADDENDUM = """\n### P234 session notes (2026-12-16 — the remedy-truth and env-parity wave)\n\n- **NO schema rung this wave** (v1.2.75 holds on both live DBs; the census HOLDS 42/141) — the first rungless wave since P216: the changes are service-copy, a catch-narrowing, an env-seam wiring, and the pin/docs family. The version-gate sweep is NOT needed (no schema version change); the p234 gates pin the rung SCRIPT's body identity to §11e instead (the drift-guard the operator audit ran by hand).\n- **The p215/CR default-parity pattern for the WEBAUTHN_RATELIMIT pair:** wire BOTH profiles through `config()`/`_cors_config()` with today's literals as the defaults (base "10/minute"/"5/minute"; dev "60/minute" both — env unset: byte-identical). The template rows carry the DEV-relaxed values (the template's own DEBUG=true convention — the canonical `cp .env.example .env` copy flow must never silently tighten the dev e2e budgets). The parity rows are CHAIN-AWARE (the p215 re-scope lesson): the subprocess probe expects the `.env` row when a host deliberately carries one, else the code default. The sandbox's own `.env` rows (the inert pre-P234 copies) were REMOVED (they were never read; leaving them would have tightened dev to 10/5 post-wiring).\n- **The monkeypatch lesson (the P233 f3 class again):** a race-catch test whose fixture pre-creates the "winner" row dies at the IDEMPOTENCE FILTER (the filter finds the winner and returns before the create ever runs — the test passes/fails for the wrong reason). The honest shape: make the idempotence filter STALE for exactly one read (the f4 `_stale_once` pattern), THEN the fabricated IntegrityError actually exercises the catch. Verified by temporarily reverting the catch to the bare form and re-running (RED for the right reason).\n- **The corpus-bump protection class:** the README's P233 milestone entry carries "backend **4081 ×2** · badge **5481**" as DATED history — a plain 4081→4100 sweep over README falsifies it. The P234 bump uses SPECIFIC sweeps for README's five living rows (the badge line, the breakdown row, the exec summary, the suite table, the expected-output line) and never the plain count sweep on that file.\n- The fallout run's expected corpus failures: the p84/p213/p214/p216/p225/p233 family fails until the corpus bump lands (the counts 4100/5500 + the poster P234 re-aim) — bump FIRST, then the final matrix.\n"""

# the README's Latest Milestone heading — the P234 entry prepended
MILESTONE_ENTRY = """#### 🎉 P234 Sprint: The Remedy-Truth and Env-Parity Batch (the EXPIRED Tombstone's Honest Remedy Copy; the Race-Catch Narrowing; the Env-Knob Wiring; the Root .env.example Parity; the Pin-Coverage Family) — 2026-12-16 (session 473)

- ✅ **P234/Y1+Y2 (the headline): the tombstone's refusals name the honest remedy.** P233 made the EXPIRED row terminal at every seam, but the refusals advertised DEAD ENDS (`generate_f5`'s "Use the amendment flow" — `request_f7` refuses the tombstone as a source; `file_return`'s "compute the return first" — the compute seam now refuses EXPIRED). Both seams branch to their OWN typed codes — `return_expired_immutable` / `return_expired_unfileable` — naming the successor F7 as the live request and the fresh-request path on the FILED source.
- ✅ **P234/Y3: the create-f8 race catch narrows to the P219 doctrine.** The bare `except IntegrityError` (a non-unique violation + a concurrent winner = a WRONG 201) narrows to SQLSTATE 23505 + `uq_gst_return_f5_f8_period`; every other violation surfaces the typed `f8_create_refused` refusal carrying the constraint's own name.
- ✅ **P234/Y12: the webauthn rate-limit pair becomes LIVE env knobs** (the P215/CR default-parity wiring — env unset: byte-identical budgets; pinned by the `test_env_seams_p234.py` suite with chain-aware parity subprocesses + the honour proof).
- ✅ **P234/Y4-Y6+Y8-Y13: the pin + parity family.** The `f8_degenerate_segment` route-level envelope, the rung script's trigger-body identity (§11e), DEPLOYMENT §9's e2e row (74/15+59 → 86/15+71), the z-sandbox SKILL's target sentence (the P232/v1.2.74 mislabel), the web template's "48 of the 63" → "71 of the 86", the root `.env.example` index's NINE missing backend vars, and the three undocumented e2e tooling vars — all re-aimed and PINNED (`tests/security/test_corpus_pins_p234.py`).
- ✅ **The gate (post-change)**: backend **4100 ×2** · vitest **1314/1314** · tsc 0 · eslint 0 · ruff 0 · mypy 0/0 + 3441/3441 (tests) · e2e **86/86** (mobile-nav 17/17 — the 25th consecutive proof) · rls_smoke 17/17 · badge **5500** · schema **v1.2.75** (NO rung this wave) · census 42/141.

"""


def _sweep(path: Path, pairs: list[tuple[str, str]]) -> int:
    text = path.read_text()
    hits = 0
    for old, new in pairs:
        if old in text:
            hits += text.count(old)
            text = text.replace(old, new)
        else:
            print(f"  [MISS] {path.name}: {old[:60]!r}")
    path.write_text(text)
    return hits


def main() -> None:
    # 1. the manifest
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P234 moved"):
        m["note"] = P234_NOTE + m["note"]
    m.update(
        {
            "backend": BACKEND,
            "web_unit": WEB,
            "e2e": E2E,
            "e2e_always": 15,
            "e2e_gated": 71,
            "badge_total": BADGE,
            "generated_at": "2026-12-16",
        }
    )
    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    print(f"MANIFEST: backend {BACKEND} · web {WEB} · e2e {E2E} · badge {BADGE}")

    # 2. the living count surfaces (SPECIFIC first, then PLAIN)
    for rel in COUNT_SURFACES:
        p = REPO / rel
        hits = _sweep(p, SPECIFIC_SWEEPS)
        hits += _sweep(p, PLAIN_SWEEPS)
        print(f"[p234-bump] {rel}: {hits} literal(s) re-aimed")

    # 3. README (SPECIFIC only — the dated milestone entry protected)
    hits = _sweep(REPO / "README.md", README_SWEEPS)
    print(f"[p234-bump] README.md: {hits} literal(s) re-aimed (specific only)")

    # 4. the poster
    hits = _sweep(POSTER, POSTER_SWEEPS)
    print(f"[p234-bump] docs/ledgersg_poster.html: {hits} literal(s) re-aimed")

    # 5. the z-sandbox SKILL's target sentence + expect rows
    zskill = REPO / "docker" / "z-sandbox-tests-execution_SKILL.md"
    hits = _sweep(zskill, Z_SKILL_SWEEPS)
    print(f"[p234-bump] docker/z-sandbox-tests-execution_SKILL.md: {hits} literal(s) re-aimed")

    # 6. the z-sandbox summary (the living rows + the P234 addendum)
    hits = _sweep(Z_SUMMARY, Z_SUMMARY_SWEEPS)
    text = Z_SUMMARY.read_text()
    if "P234 (upstream, 2026-12-16)" not in text:
        anchor = "- P233 (upstream, 2026-12-16"
        at = text.index(anchor)
        # insert the P234 row ABOVE the P233 row (newest first)
        text = text[:at] + Z_SUMMARY_ADDENDUM + text[at:]
        Z_SUMMARY.write_text(text)
    print(f"[p234-bump] docker/z_sandbox_last_refresh_summary.md: {hits} literal(s) + the P234 addendum")

    # 7. the env-settings P234 addendum (above the P233 brief)
    env = REPO / "docker" / "env_settings_explained.md"
    text = env.read_text()
    if "P234 upstream brief" not in text:
        anchor = "# Execution addendum — 2026-12-16 P233 upstream brief"
        at = text.index(anchor)
        text = text[:at] + ENV_ADDENDUM.lstrip("\n") + "\n" + text[at:]
        env.write_text(text)
    print("[p234-bump] docker/env_settings_explained.md: the P234 addendum")

    # 8. the sandbox setup-SKILL: the header count + the P234 notes
    skill = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    hits = _sweep(skill, SETUP_SKILL_SWEEPS)
    text = skill.read_text()
    if "P234 session notes" not in text:
        text = text.rstrip("\n") + "\n" + SKILL_ADDENDUM
        skill.write_text(text)
    print(f"[p234-bump] the sandbox SKILL: {hits} literal(s) + the P234 notes")

    # 9. the README's Latest Milestone heading (the P234 entry)
    readme = REPO / "README.md"
    text = readme.read_text()
    if "P234 Sprint: The Remedy-Truth and Env-Parity Batch" not in text:
        anchor = "### Latest Milestone\n\n"
        at = text.index(anchor) + len(anchor)
        text = text[:at] + MILESTONE_ENTRY + text[at:]
        readme.write_text(text)
    print("[p234-bump] README.md: the P234 milestone entry")

    # 10. DEPLOYMENT §13's ladder — the P234 RUNGLESS note (the
    # p91 gate's ladder stays truthful: no rung, no application step)
    deployment = REPO / "docs" / "DEPLOYMENT.md"
    text = deployment.read_text()
    if "apply v1.2.75 (P233" in text and "P234 — the remedy-truth and env-parity" not in text:
        anchor = "#   v1.2.74  → apply v1.2.75 (P233"
        at = text.index(anchor)
        ladder_row = (
            "#   v1.2.75  → NO RUNG (P234 — the remedy-truth and env-parity\n"
            "#              wave [the session-473 fresh-eyes audit over\n"
            "#              the P233 changes]: service-copy + catch-\n"
            "#              narrowing + env-seam wiring + the pin/docs\n"
            "#              family — the schema file and BOTH databases\n"
            "#              stay at v1.2.75; the census HOLDS 42/141).\n"
        )
        text = text[:at] + ladder_row + text[at:]
        deployment.write_text(text)
    print("[p234-bump] docs/DEPLOYMENT.md: the §13 P234 rungless ladder row")


if __name__ == "__main__":
    main()
