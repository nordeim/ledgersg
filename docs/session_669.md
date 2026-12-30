# Session 669 — P332 (2026-12-30)

**The wave**: the registered rows of audit report 4, re-validated and
taken — the schema file's populated-database guard (S-4, the P330
incident's own class), the v1.2.108 posture rung (S-1 + S-5), and the
P331 review follow-through.

## The environment (the full-survival shape)

PG (both databases at rung v1.2.107), Redis, both dev servers, the ssh
shim and chromium were alive at session start; the readiness probes
sufficed. `git pull` brought the owner's `f888534a` (only
`docs/session_668.md`). No new independent audit reports landed.

## The register (§0 of `docs/REMEDIATION_PLAN_2026-12-30_P332.md`)

Report 4's registered rows one by one: S-1 (`chk_igds_evidence` NOT
VALID — `convalidated = f` on both databases, zero violating rows),
S-4 (the `DROP SCHEMA` head — every documented load path is a fresh
database), S-5 (the dead INSERT grant — both writers SECURITY DEFINER)
validated and taken; S-2/S-3 stay registered; the L-rows stay design
rows. The P331 diff under fresh eyes: two follow-through checks closed
at source (the login serializer's `max_length=64`; the reseal command's
console output), and an independent review of the code diff — no
critical/high/medium defect, one LOW note (the P331 postcondition also
matched a comment) taken as Wave C.

## A — the populated-database guard (LOW, data-loss class)

RED first: a real-PG rehearsal on a scratch database — the fresh load
lands, a sentinel row is planted, a SECOND bare load returned 0 after
wiping it. The guard sits before the DROP block: `SELECT EXISTS (…
pg_tables …) \gset`, `\if :ledger_schema_populated` → `\if
:{?ledgersg_force_reload}` echoes the deliberate reload, `\else`
echoes `LEDGERSG: REFUSED …` and raises (ON_ERROR_STOP aborts). GREEN:
the refused load leaves the sentinel and the schemas intact; the flagged
load reloads and wipes, as asked.

## B — the v1.2.108 posture rung (LOW/INFO)

The §13 block (VALIDATE + REVOKE, idempotent NOTICEs) lives BELOW the
P325 block — the p325 applier's guard reads "the first DO after its
banner", and placing the new block above it made `apply_p325_rung.py`
answer "the rung DDL drifted" (caught by running the earlier guards
before the drill). The P332 applier anchors on its own `RAISE NOTICE`
line. Applied + stamped on both live databases (`convalidated = t`,
`has_table_privilege(… 'INSERT') = f`, SELECT kept). ~49 pins re-aimed;
the container-lane mirror (2 probes + `verify_p332_rung_or_die` + the
orchestrator's 2.51.0 entry).

## C — the P331 review follow-through (LOW)

The P331 postconditions now match the quoted whitelist member, never
the bare word the function body's comment also names.

## Gates

pytest **5457/0/0**, vitest **1475/1475 (181 files)**, tsc **0**, eslint **0**, ruff ×3 **0**, the mypy ratchets **0/0 (product) + 3428/3428 (tests)**, e2e **86**, the populated-upgrade drill **PARITY** (the p332 applier replayed over the populated scratch volume), rls_smoke **17/17**, the env sweep **zero drift**, npm audit **0**, the mobile-nav live audit **17/17** (no Tailwind v4 bug). The attempt-measure honestly recorded: the first full run measured 5450 + 7 — six the P64/P65 audit-log refusal rows correctly detecting that a direct insert now dies at the ACL before the RLS policy (re-aimed to accept either refusal), one the audit-index line reading the documentation mid-re-pin.

## The corpus re-pin

The manifest P332/session_669 — 5457 (+12) / 1475 / 86 / 7018; schema
v1.2.108; CHANGELOG 3.153.0; AGENTS/PAD 3.153.0; ledgersg_SKILL 2.106.0;
CLAUDE 2.216.0; the API guide's P332 addendum; the audit index (92
reports, P332); README (the container note → v2.51.0); DEPLOYMENT (the
rung-family entry + the guard note); the docker family; the poster; the
dev-sandbox skill (the flag on the test-DB reload + the P332 lessons).
Screenshots: `docs/screenshots/p332_{login_desktop,dashboard_desktop,reports_f5_desktop,mobile_nav_open}.png`.
