# ruff: noqa: E501
"""P231 corpus bump — the honest arithmetic: 4017 + 19 = 4036;
badge 4036 + 1314 + 86 = 5436. Schema rung v1.2.73 (the F7
supersession redesign — the lineage triple + the unique-constraint
split); the census HOLDS at 42/141. The manifest note carries the
P231 tail. The living corpus surfaces re-aim in-step; the DATED
addenda (the P230 briefs) stay as history and gain the P231 rows.
"""

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BACKEND, WEB, E2E = 4036, 1314, 86
BADGE = BACKEND + WEB + E2E
MANIFEST = REPO / "scripts" / "status_manifest.json"

P231_TAIL = (
    "the F7-supersession wave — the register's first statutory "
    "redesign (LSG9-M03): the amendment-request lifecycle's own "
    "lineage [gst.return gains source_return_id + requested_at + "
    "revision_no; the table-level UNIQUE(org, return_type, period) "
    "SPLIT into uq_gst_return_f5_f8_period (the old F5/F8 semantics "
    "exactly) + uq_gst_return_f7_active (one ACTIVE F7 per period, "
    "unlimited historical — F5→F7→F7 produces distinct linked "
    "records); request_f7 mints a SUCCESSOR after a terminal F7 "
    "(never reuses the FILED UUID — the audit's live reproduction) "
    "and refuses a stale source (the lineage tracks myTax's latest); "
    "file_return refuses an expired request (typed "
    "f7_request_expired — day 14 files, day 15 refuses) and marks "
    "the superseded source AMENDED in the same transaction; the "
    "extend-f7-deadline route (the IRAS officer's different "
    "deadline, with the evidence trail); the proposal + confirm "
    "trail source ANY filed type (the F8→F7 lineage); the detail "
    "serializer exposes the lineage triple; "
    "tests/gst/test_f7_supersession_p231.py, 15 rows] + the "
    "seam-hardening set [the refresh-rotation mint-time re-read "
    "(the row-read→mint TOCTOU window closes to the mint span); the "
    "tenant-middleware cutoff pin (a pre-cutoff token is anonymous "
    "in-process too); the flake-closure family extension (the "
    "p173/p174/p179 TOTP-arm reorders + the p139 register-journey "
    "re-mint — the baseline run's own live find); "
    "tests/security/test_seam_hardening_p231.py, 4 rows]"
)
P231_NOTE = (
    "P231 moved backend 4017 \u2192 4036 (+19 "
    + P231_TAIL
    + "). Vitest holds at 1314; e2e holds at 86; the schema version moves v1.2.72 \u2192 v1.2.73 (the F7-supersession rung); the census HOLDS at 42/141. Badge 5417 \u2192 5436. "
)

# the living count surfaces (the DATED addenda are excluded — they
# keep their own era's figures and gain the P231 rows separately)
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
    ("4017", "4036"),
    ("5417", "5436"),
    ("5,417", "5,436"),
    ("At P230:", "At P231:"),
    ("post-2026-12-16 P230", "post-2026-12-16 P231"),
    ("schema v1.2.72", "schema v1.2.73"),
    # the Hostinger validation-log arithmetic line (re-aimed with the
    # wave — the P230 convention)
    (
        "4016 passed + this 1 = 4017/4017 (the P225/P226/P227/P228/P230 rows",
        "4035 passed + this 1 = 4036/4036 (the P225/P226/P227/P228/P230/P231 rows",
    ),
]

POSTER = REPO / "docs" / "ledgersg_poster.html"
POSTER_SWEEPS = [
    ("(P230, generated 2026-12-16)", "(P231, generated 2026-12-16)"),
    ("backend 4017 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5417",
     "backend 4036 · web 1314 · e2e 86 (15 always + 71 gated) · badge 5436"),
    ("Schema v1.2.72 · census 42", "Schema v1.2.73 · census 42"),
    ("Figures as of sprint P229 · schema v1.2.72",
     "Figures as of sprint P231 · schema v1.2.73"),
    ('data-n="5417" data-final="5,417"', 'data-n="5436" data-final="5,436"'),
    (">5,417<", ">5,436<"),
    ("latest P230", "latest P231"),
    ("remediation plan (P230)", "remediation plan (P231)"),
    ("REMEDIATION_PLAN_2026-12-16_P230.md", "REMEDIATION_PLAN_2026-12-16_P231.md"),
    ("· P230 · generated 2026-12-16 · schema v1.2.72",
     "· P231 · generated 2026-12-16 · schema v1.2.73"),
]

Z_SUMMARY = REPO / "docker" / "z_sandbox_last_refresh_summary.md"
Z_SUMMARY_SWEEPS = [
    ("expect-lines 4017/1314/86, census gate 42/141",
     "expect-lines 4036/1314/86, census gate 42/141"),
    ("live expected counts (4017/1314/86, badge 5417 at last read — the P230 count wave)",
     "live expected counts (4036/1314/86, badge 5436 at last read — the P231 count wave)"),
    ("docs/session_465.md: latest numbered session log (the P230 wave; the native matrix 4017/1314/86); docs/session_463.md is the P229 log",
     "docs/session_467.md: latest numbered session log (the P231 wave; the native matrix 4036/1314/86); docs/session_465.md is the P230 log"),
]

Z_SUMMARY_ADDENDUM = """- P231 (upstream, 2026-12-16): the F7-supersession wave — schema rung **v1.2.73** (the F7 amendment-request lifecycle: the lineage triple source_return_id/requested_at/revision_no + the unique-constraint SPLIT — one ACTIVE F7 per period, unlimited historical; the successor mint after a terminal F7; the stale-source refusal; the 14-day expiry gate at filing + the extend-f7-deadline route; the supersession stamping of the source; the any-type proposal source). Backend +19 to 4036 (badge 5436); the runner expect-lines read 4036/1314/86; the schema header reads v1.2.73; the census HOLDS 42/141. The seam-hardening set rides along (the refresh mint-time re-read + the tenant-middleware cutoff pin + the flake-closure extension). The next rebuild picks the rung up from the schema file itself (the fresh-load shape at the CREATE TABLE); an EXISTING mirror applies it via `python3 scripts/apply_p231_rung.py` (idempotent — the apply_p229 precedent) or a plain rebuild from scratch.
"""

ENV_ADDENDUM = """\n# Execution addendum — 2026-12-16 P231 upstream brief\n\nThe mirror target moves to **4036 / 1314 / 86** at schema **v1.2.73** (the F7-supersession rung: the lineage triple + the unique-constraint split on gst.return). A fresh build picks the rung up from the schema file (the fresh-load shape at the CREATE TABLE); an existing mirror applies it idempotently via `python3 scripts/apply_p231_rung.py` (the apply_p229 precedent). The runner expect-lines and the census gate (42/141) are unchanged in form.\n"""

SKILL_ADDENDUM = """\n### P231 session notes (2026-12-16 — the F7-supersession wave)\n\n- The schema rung **v1.2.73** (the F7 amendment-request lifecycle) applied to BOTH live DBs via `python3 scripts/apply_p231_rung.py` (the apply_p229 precedent — idempotent ADD COLUMN/DROP CONSTRAINT/CREATE UNIQUE INDEX/ guarded FK; the verify pass prints `3 columns, 2 partial uniques, 0 old constraint` on each DB).\n- The version-gate sweep: `python3 scripts/reaim_version_gates_p231.py` re-aimed 41 assertion literals across 36 test files (the header/changelog pins 1.2.72 → 1.2.73) — run it BEFORE the gate modules, never after (the gates then assert the new header).\n- The flake-closure doctrine extended: the TOTP-arm family (`_enabled_device`) rides the same second-boundary coin flip the P230 `_enroll_passkey` fix closed — the fix is the ARM-FIRST REORDER (the client token minted after the arm), not a helper signature change. The at-risk classification: only the sites where a client token minted BEFORE the arm is ridden AFTER it through an authenticated surface (p173 ×2, p174 ×1, p179 ×1, p139 ×1 — the register journey needed the helper re-mint because the register ceremony itself rides the client).\n- The fallout run's expected corpus failures: the p84/p213/p216 family fails until the corpus bump lands (the counts 4036/5436 + the poster P231 re-aim) — bump FIRST, then the final matrix.\n"""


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
    if not m["note"].startswith("P231 moved"):
        m["note"] = P231_NOTE + m["note"]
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
        print(f"[p231-bump] {rel}: {hits} literal(s) re-aimed")

    # 3. the poster
    hits = _sweep(POSTER, POSTER_SWEEPS)
    print(f"[p231-bump] docs/ledgersg_poster.html: {hits} literal(s) re-aimed")

    # 4. the z-sandbox summary (the living rows + the P231 addendum)
    hits = _sweep(Z_SUMMARY, Z_SUMMARY_SWEEPS)
    text = Z_SUMMARY.read_text()
    if "P231 (upstream, 2026-12-16)" not in text:
        anchor = "- P230 (upstream, 2026-12-16"
        at = text.index(anchor)
        # insert the P231 row ABOVE the P230 row (newest first)
        text = text[:at] + Z_SUMMARY_ADDENDUM + text[at:]
        Z_SUMMARY.write_text(text)
    print(f"[p231-bump] docker/z_sandbox_last_refresh_summary.md: {hits} literal(s) + the P231 addendum")

    # 5. the env-settings P231 addendum (after the P230 brief's tail)
    env = REPO / "docker" / "env_settings_explained.md"
    text = env.read_text()
    if "P231 upstream brief" not in text:
        anchor = "# Execution addendum — 2026-12-16 P229 upstream brief"
        at = text.index(anchor)
        text = text[:at] + ENV_ADDENDUM.lstrip("\n") + "\n" + text[at:]
        env.write_text(text)
    print("[p231-bump] docker/env_settings_explained.md: the P231 addendum")

    # 6. the sandbox SKILL's P231 notes (appended at the end)
    skill = REPO / "docs" / "ledgersg-dev-sandbox-setup-and-configation_SKILL.md"
    text = skill.read_text()
    if "P231 session notes" not in text:
        text = text.rstrip("\n") + "\n" + SKILL_ADDENDUM
        skill.write_text(text)
    print("[p231-bump] the sandbox SKILL: the P231 notes")


if __name__ == "__main__":
    main()
