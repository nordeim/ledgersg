# ruff: noqa: E501
"""[HISTORICAL ARTIFACT — P233 correction note] The figures below
(4060/5460) are the PRE-INVARIANT counts: the +1 p228
code-identity row (added after this script was written) moved the
final P232 counts to 4061/5461 — the constants in this script were
hand-corrected (BACKEND = 4061) but the docstring, P232_NOTE and
the sweep literals below still carry the 4060-era figures. The
script has already run; do NOT re-run it (the successor is
scripts/bump_status_corpus_p233.py).

P232 corpus bump — the arithmetic: 4036 + 24 = 4060;
badge 4060 + 1314 + 86 = 5460. Schema rung v1.2.74 (the F8
creation route + the P231-regression repairs); the census HOLDS at
42/141. The manifest note carries the P232 tail. The living corpus
surfaces re-aim in-step; the DATED addenda (the P231 briefs) stay
as history and gain the P232 rows. The label-truth set rides along:
the README's +19 attribution (one wave behind under the 4036 count)
and the version-cell drift (v0.9.3 / v0.9.6 vs the pyproject's
1.0.0).
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4061, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P232_TAIL = (
    "the F8-creation-route wave — the register's head statutory "
    "item (LSG9-M04): the public POST returns/create-f8/ route (the "
    "step-up-gated deregistration journey, scope gst_registration) "
    "over the previously test-only create_f8_final seam + the "
    "filing-completeness gate (an undeclared F8 refuses with the "
    "typed retained_assets_undeclared) + the declaration-staleness "
    "closure (a schedule mutation voids the standing declaration) "
    "+ the P231-regression repairs [schema rung v1.2.74: the "
    "immutability trigger's APPEND-ONLY AMENDED-row evidence clause "
    "(the amend-then-F7 lifecycle filed as an unhandled 500 "
    "post-P231); the 'EXPIRED' status tombstone (the IRAS "
    "deleted-request semantics — a re-request retires the expired "
    "request and mints the successor); the fresh-install FK dedup "
    "(one named FK on source_return_id); the extension past-date "
    "refusal; the middleware session-path cutoff pin; the "
    "serializer read-only lineage triple; "
    "tests/gst/test_f8_creation_route_p232.py, 13 rows + "
    "tests/gst/test_f7_repairs_p232.py, 11 rows]"
)
P232_NOTE = (
    "P232 moved backend 4036 \u2192 4060 (+24 "
    + P232_TAIL
    + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.73 \u2192 v1.2.74 (the F8-creation-route rung); the census HOLDS at 42/141. Badge 5436 \u2192 5460. "
)

# the living count surfaces (the DATED addenda are excluded — they
# keep their own era's figures and gain the P232 rows separately)
COUNT_SURFACES = [
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "Project_Architecture_Document.md",
    "docs/DEPLOYMENT.md",
    "apps/backend/TESTING.md",
    "docs/ledgersg-hostinger-vps-deployment_SKILL.md",
    "docker/README.md",
    "docker/run_z_sandbox_tests.sh",
]

PLAIN_SWEEPS = [
    ("4036", "4060"),
    ("5436", "5460"),
    ("5,436", "5,460"),
    ("At P231:", "At P232:"),
    ("post-2026-12-16 P231", "post-2026-12-16 P232"),
    ("schema v1.2.73", "schema v1.2.74"),
    # the README/CLAUDE version-cell drift (the pyproject is the
    # truth source — 1.0.0; the Z11 label-truth fix)
    ("| **Backend** | v0.9.3 |", "| **Backend** | v1.0.0 |"),
    ("| **Backend** | v0.9.6 |", "| **Backend** | v1.0.0 |"),
    # the README's wave-attribution lag: the +19 that produced 4036
    # was P231's (the F7-supersession wave), never P230's; the +24
    # that produces 4060 is P232's (the Z11 label-truth fix — the
    # attribution and the count move together)
    (
        "+19 the P230 seam-completion wave",
        "+24 the P232 F8-creation-route wave",
    ),
    # the Hostinger validation-log arithmetic line (re-aimed with the
    # wave — the P230/P231 convention)
    (
        "4035 passed + this 1 = 4036/4036 (the P225/P226/P227/P228/P230/P231 rows",
        "4059 passed + this 1 = 4060/4060 (the P225/P226/P227/P228/P230/P231/P232 rows",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("(P231, generated 2026-12-16)", "(P232, generated 2026-12-16)"),
    ("backend 4036 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5436",
     "backend 4060 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5460"),
    ("Schema v1.2.73 · census 42", "Schema v1.2.74 · census 42"),
    ("Figures as of sprint P231 · schema v1.2.73",
     "Figures as of sprint P232 · schema v1.2.74"),
    ('data-n="5436" data-final="5,436"', 'data-n="5460" data-final="5,460"'),
    (">5,436<", ">5,460<"),
    ("latest P231", "latest P232"),
    ("remediation plan (P231)", "remediation plan (P232)"),
    ("REMEDIATION_PLAN_2026-12-16_P231.md", "REMEDIATION_PLAN_2026-12-16_P232.md"),
    ("· P231 · generated 2026-12-16 · schema v1.2.73",
     "· P232 · generated 2026-12-16 · schema v1.2.74"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"
Z_SUMMARY_SWEEPS = [
    ("expect-lines 4036/1314/86, census gate 42/141",
     "expect-lines 4060/1314/86, census gate 42/141"),
    ("live expected counts (4036/1314/86, badge 5436 at last read — the P231 count wave)",
     "live expected counts (4060/1314/86, badge 5460 at last read — the P232 count wave)"),
    ("docs/session_467.md: latest numbered session log (the P231 wave; the native matrix 4036/1314/86); docs/session_465.md is the P230 log",
     "docs/session_469.md: latest numbered session log (the P232 wave; the native matrix 4060/1314/86); docs/session_467.md is the P231 log"),
]

Z_SUMMARY_ADDENDUM = """- P232 (upstream, 2026-12-16): the F8-creation-route wave — schema rung **v1.2.74** (the register's head statutory item LSG9-M04: the public POST returns/create-f8/ route over the previously test-only seam, the `gst_registration` step-up scope; the filing-completeness gate [the typed retained_assets_undeclared refusal]; the declaration-staleness closure; the P231-regression repairs [the APPEND-ONLY AMENDED-row evidence clause on the immutability trigger — the amend-then-F7 lifecycle's 500 closed; the 'EXPIRED' request tombstone + the successor mint; the fresh-install FK dedup]). Backend +24 to 4060 (badge 5460); the runner expect-lines read 4060/1314/86; the schema header reads v1.2.74; the census HOLDS 42/141. The next rebuild picks the rung up from the schema file itself; an EXISTING mirror applies it via `python3 scripts/apply_p232_rung.py` (idempotent — the apply_p231 precedent) or a plain rebuild from scratch.
"""

ENV_ADDENDUM = """\n# Execution addendum — 2026-12-16 P232 upstream brief\n\nThe mirror target moves to **4060 / 1314 / 86** at schema **v1.2.74** (the F8-creation-route rung: the trigger's append-only AMENDED-row evidence clause + the 'EXPIRED' status widening + the fresh-install FK dedup on gst.return). A fresh build picks the rung up from the schema file (the fresh-load shape at the CREATE TABLE + the trigger body); an existing mirror applies it idempotently via `python3 scripts/apply_p232_rung.py` (the apply_p231 precedent). The runner expect-lines and the census gate (42/141) are unchanged in form.\n"""

SKILL_ADDENDUM = """\n### P232 session notes (2026-12-16 — the F8-creation-route wave)\n\n- The schema rung **v1.2.74** (the trigger's append-only evidence clause + the 'EXPIRED' status + the FK dedup) applied to BOTH live DBs via `python3 scripts/apply_p232_rung.py` (idempotent; the verify pass prints `evidence-append clause, widened CHECK, sole named FK` on each DB). The fresh-install path re-proven on a scratch DB (FRESH LOAD OK — one named FK, the widened CHECK, the trigger carries the clause).\n- The version-gate sweep: `python3 scripts/reaim_version_gates_p232.py` re-aimed 41 assertion literals across 36 test files (the header/changelog pins 1.2.73 → 1.2.74) — run it BEFORE the gate modules, never after.\n- **The p158 raw-scan lesson (the schema-comment apostrophe class):** the RS-AT description gate (`test_rc_attribution_p158.py`) scans the schema's RAW TEXT for adjacent SQL literal runs — an apostrophe in a NEW comment line (e.g. "the rung's named FK") breaks the quote-pairing for EVERYTHING after it and the gate fails with "the RS-AT description run must be findable". The rule: schema COMMENT lines stay APOSTROPHE-FREE (write "the named rung FK", never "the rung's").\n- **The p119 doctrine collision (the append-only fix):** a broad AMENDED→AMENDED evidence clause (row-minus comparison only) lets a raw `SET notes = 'TAMPERED'` through — the P119 immutability gate catches it. The sanctioned clause must be APPEND-ONLY at the DB level: `NEW.notes LIKE (COALESCE(OLD.notes,'') || '%')` (the notes can only GROW) + `OLD.filing_declaration <@ NEW.filing_declaration` (JSONB containment — the old declaration stays whole inside the new) + the NULL-pair-stays-NULL rule. A rewrite is refused; the service's stamp (prefix append + the amendments push) passes.\n- The fallout run's expected corpus failures: the p84/p213/p214/p216 family fails until the corpus bump lands (the counts 4060/5460 + the poster P232 re-aim) — bump FIRST, then the final matrix.\n"""


def _sweep(path: Path, pairs: list[tuple[str, str]]) -> int:
    text = path.read_text()
    hits = 0
    for old, new in pairs:
        if old in text:
            hits += text.count(old)
            text = text.replace(old, new)
    path.write_text(text)
    return hits


def main() -> None:
    # 1. the manifest
    m = json.loads(MANIFEST.read_text())
    if not m["note"].startswith("P232 moved"):
        m["note"] = P232_NOTE + m["note"]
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

    # 2. the living count surfaces
    for rel in COUNT_SURFACES:
        hits = _sweep(REPO / rel, PLAIN_SWEEPS)
        print(f"[p232-bump] {rel}: {hits} literal(s) re-aimed")

    # 3. the poster
    hits = _sweep(POSTER, POSTER_SWEEPS)
    print(f"[p232-bump] docs/ledgersg_poster.html: {hits} literal(s) re-aimed")

    # 4. the z-sandbox summary (the living rows + the P232 addendum)
    hits = _sweep(Z_SUMMARY, Z_SUMMARY_SWEEPS)
    text = Z_SUMMARY.read_text()
    if "P232 (upstream, 2026-12-16)" not in text:
        anchor = "- P231 (upstream, 2026-12-16"
        at = text.index(anchor)
        # insert the P232 row ABOVE the P231 row (newest first)
        text = text[:at] + Z_SUMMARY_ADDENDUM + text[at:]
        Z_SUMMARY.write_text(text)
    print(f"[p232-bump] docker/z_sandbox_last_refresh_summary.md: {hits} literal(s) + the P232 addendum")

    # 5. the env-settings P232 addendum (above the P231 brief)
    env = REPO / "docker" / "env_settings_explained.md"
    text = env.read_text()
    if "P232 upstream brief" not in text:
        anchor = "# Execution addendum — 2026-12-16 P231 upstream brief"
        at = text.index(anchor)
        text = text[:at] + ENV_ADDENDUM.lstrip("\n") + "\n" + text[at:]
        env.write_text(text)
    print("[p232-bump] docker/env_settings_explained.md: the P232 addendum")

    # 6. the sandbox SKILL's P232 notes (appended at the end)
    skill = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    text = skill.read_text()
    if "P232 session notes" not in text:
        text = text.rstrip("\n") + "\n" + SKILL_ADDENDUM
        skill.write_text(text)
    print("[p232-bump] the sandbox SKILL: the P232 notes")


if __name__ == "__main__":
    main()
