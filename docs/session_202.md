# Session 202 — the P91 sprint log

**The brief:** the standing sprint template, continued (the corpus now
includes session_201 — the P90 transcript the user committed at
`eb50bfda`). The P91 register inherited from P90: the SECURITY DEFINER
read functions + the standing F-13 remainder.

**The environment (the FULL-WIPE rebuild — every layer from §2-§11):**
the sandbox came back empty this time (no pg/, no redis, no venv, no
node_modules, no repo): fresh clone → `docs/setup_pg_z.sh` (PG 17, the
deb cache re-extracted idempotently) → roles + `ledgersg_dev` +
`test_ledgersg_dev` + the schema (measured live on the fresh v1.2.5
load: **31 objects / 103 policies** — the §3 verify query prints 31,
the pg_policies count 103) → Redis 7.2.5 built from source (+PONG) →
the venv → node_modules → chromium-1208 after `npm install` resolved
1.58.2 → both dev servers via `scripts/daemonize.py` → the canonical
bootstrap substrate. The full P90 baseline reproduced BEFORE any
change: pytest **1405 ×2** · vitest **845/845 (101 files)** ·
e2e:full **63/63 (5.5m)** · tsc 0 · eslint **0/0** · ruff **0
tree-wide** · mypy **596/823** · the p83 probe **9/9** · the env sweep
**zero-drift** — no live product defect.

**The audit (the full-sprint sweep, BEFORE any change):** the P89/P90
surfaces re-verified at the seams (the email-invitation service, the
members views, the three N+1 closures, the P90 row-scoped specs, the
register claim journey, the shell's mobile-nav contracts) — clean.
The sweep's own finds: **Finding 1 — the broken schema-version
ladder** (the P89 sprint stamped the changelog + banner v1.2.5 but
never moved the P65 version-gate pin: the header box stayed 1.2.4, the
gate test asserted 1.2.4 itself, and DEPLOYMENT §13's ladder stopped
at v1.2.4 — no documented upgrade path to the email_invitation table);
**Finding 2 — DEPLOYMENT §4's verify comment said 30 while its own
prose said 31** (live: 31); **Finding 3 — the sandbox runbook's
30-tables/99-policies pair stale by one sprint** (live: 31 objects /
103 policies); **Finding 4 — the runbook's sequential-probe row
doesn't name the translate probe** (observed live: FAIL under the
concurrent baseline suites, PASS sequential — the documented race
shape). The register re-verified honest (the sixth consecutive
sprint): every `audit.event_log` reference is an `.emit` writer; no
endpoint reads the audit log.

**The plan:** `docs/REMEDIATION_PLAN_2026-12-04_P91.md` — written and
validated against the live tree BEFORE execution (every finding
line-referenced; the static derivations the new gate uses verified
against the live database: 30 CREATE TABLE + 1 view = 31 objects,
103 policies on both DBs).

**The execution (TDD RED-first):** T1 — the P65 version-gate pin
rewritten IN PLACE to derive the expected header version from the
file's own changelog; RED proven (header 1.2.4 vs changelog v1.2.5);
the header box fixed to 1.2.5; GREEN 7/7 — the schema file's three
version surfaces agree for the first time since P89, no SQL bytes
changed. T2 — the new standing gate
`tests/security/test_no_schema_doc_drift_p91.py` (4 tests, the P84
doctrine applied to the schema-count class: DEPLOYMENT §4's comment,
§13's ladder row, the runbook's §3 comments + §0 convention 6; the
policy count read LIVE from `pg_policies`); RED 4/4 → the doc fixes
(§4's comment `# 31`, §13's `v1.2.4 → apply §20 (v1.2.5)` row, the
runbook's 31-objects/103-policies pair) → GREEN 4/4. T3 — the
runbook's §9 race row extended with the translate probe. T4 — the
corpus manifest MOVES (the first movement since P89): backend 1405 →
**1409**, badge 2313 → **2317**, the six surfaces in the same commit.
T5 — the docs batch (DEPLOYMENT §16's P91 entry, the runbook's §8
post-P91 numbers, CLAUDE 2.89.0, AGENTS P91, the README P91 milestone,
the API guide 3.25.0 + addendum, both posters, worklog, session_202,
the `.env.example` sweep re-verification — zero drift).

**The gate (POST-change, all green):** pytest **1409P/0F/0S ×2** ·
vitest **845/845** · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
**596/823** · e2e:full **63/63** · mobile-nav **17/17** + translate
re-proven POST-change (the TWENTY-EIGHTH consecutive sprint, no
TailwindCSS v4 bug) · the corpus gate 4/4 (the manifest moved WITH the
surfaces) · the schema-doc gate 4/4 · the runbook truth gate 5/5 · the
p83 probe 9/9 · the env sweep zero drift · npm audit 0 + pip-audit 0 ·
**8 screenshots (720-727)** pixel-verified via the canonical pair (the
substrate compactor first; no suite overlapped the capture).

**The push:** the full change set (the version-gate rewrite + the
header fix + the new gate + the doc-truth batch + the manifest + the
docs batch + the plan/report/this log + the screenshots) committed to
`main` and pushed via the SSH wrapper per the repo's own skill — no
new branch, per the standing instruction.

**The P92 register (handed forward):** the SECURITY DEFINER read
functions (still honestly unmotivated — the sixth consecutive
re-verification) + the standing F-13 remainder (lfs/archive/submodule
— the third-rail class).
