# LedgerSG Remediation Plan P91: The Schema-Version Ladder Repair (the P89 Version-Gate Move That Never Happened) + The Schema-Doc-Truth Standing Gate + The Docs-Truth Batch

**Date:** 2026-12-04 (session 201/202)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-04_P90.md` (executed at `b749fb2a`, pushed; `eb50bfda` added the session_201 transcript)
**Inputs validated this session (a fresh clone + a FULL-WIPE rebuild — every layer
from §2-§11 of DEPLOYMENT.md):** the P91 register inherited from P90 (the
SECURITY DEFINER read functions + the standing F-13 remainder) re-verified
honest — AND the full-sprint audit surfaced a genuine product-truth defect
class the last five sprints walked past: **the schema's own version ladder is
broken.** P89 added the §20 block and stamped the changelog + banner
`v1.2.5`, but never moved the P65 version-gate pin nor the header box — so
the file's header still reads `Version:    1.2.4`, the version-gate test
still PINS 1.2.4, and DEPLOYMENT §13's upgrade ladder (which the gate's own
docstring says "keys off" the header) stops at v1.2.4: a production host on
v1.2.4 has NO documented path to the P89 schema. The audit also found the
P90-class doc-count drift alive in three more surfaces (the §4 verify
comment contradicting its own prose, the sandbox runbook's stale
30-tables/99-policies pair) and a probe-race row gap. This sprint closes
all of it, with the drift class made structurally impossible by a new
standing gate — the P84 corpus-truth doctrine applied to the schema-count
surfaces.

## 1. The findings (verified live, this session)

### Finding 1 — the broken schema-version ladder (the headline; three surfaces disagree, one of them is a TEST)

Verified line-by-line on the current tree (`apps/backend/database_schema.sql`,
`apps/backend/tests/security/test_schema_gates_p18.py`, `docs/DEPLOYMENT.md`):

1. **The header box (database_schema.sql line 6)** reads `Version:    1.2.4`.
   The SAME file's version changelog (line 4083) reads
   `v1.2.5 (2026-12-04) — §20: the email-token invitations (P89)` and the
   psql banner (line 4223) reads `LedgerSG v1.2.5`. P89 added the §20
   block + the changelog entry but never bumped the header — the exact
   move the P65 convention names ("the pin moves with it").
2. **The version-gate test pins the STALE version.**
   `tests/security/test_schema_gates_p18.py:57`
   (`test_schema_version_bumped_to_v1_2_4`) asserts
   `"Version:    1.2.4" in schema_sql`. The gate is therefore structurally
   preventing the header from ever catching up with the changelog: the
   suite is green while the ladder is broken — the pin test asserts the
   WRONG version with full confidence. Its own docstring says the header
   is what "the upgrade ladder in DEPLOYMENT.md §13 keys off it".
3. **DEPLOYMENT §13's upgrade ladder stops at v1.2.3 → §19 (v1.2.4).**
   There is no `v1.2.4 → apply §20 (v1.2.5)` row: a production host
   following §13 verbatim after `git pull` has no documented step that
   creates `core.email_invitation` — the P89 invitations feature would
   500 on the first invite (the table is the §20 CREATE; the models are
   unmanaged mirrors). §4's prose already claims "a fresh v1.2.5 load" —
   the ladder is the surface that forgot.

**The live evidence (this session's fresh-host rebuild):** the schema
loaded from the current file produces `information_schema` counts of 31
objects in the seven domain schemas (30 product tables + 1 view — §4's own
prose states exactly this; the `core.email_invitation` is the 30th table),
103 policies in `pg_policies`, and the pytest suite (1405 ×2) is green
against it. The ladder repair is a docs/test-tree fix — zero product-code
movement; the §20 block itself is correct and idempotent.

### Finding 2 — DEPLOYMENT §4's verify comment contradicts its own prose

§4's prose (updated at P89) says: "a fresh v1.2.5 load carries 30 domain
tables + 1 view in the seven domain schemas this query counts = 31 … the
count is 31 on any schema-load-only host". The verify comment under the
SAME query (the code block) still says `# 30` — the P89 prose edit missed
the inline comment. Measured live this session: the query prints **31** on
a schema-load-only host. The P90 report documented this exact class
("DEPLOYMENT §9's stale count — the corpus gate pins §7, not §9 — the
blind spot"); §4 is another unpinned surface of the same blind spot.

### Finding 3 — the sandbox runbook's stale schema-count pair (two surfaces)

`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`:

1. **§0 convention 6**: "The schema count is 30 tables / 99 policies" —
   the policies claim is stale by one sprint (P89's §17b added the
   email_invitation policy set: **103** policies live, measured on both
   databases this session); the "30 tables" claim is only true of PRODUCT
   tables — the §3 verify query it annotates prints 31 (the audit view).
2. **§3's verification comments**: `# 30` under the information_schema
   query (prints 31 on v1.2.5) and `# 99` under the pg_policies query
   (prints 103). A fresh-host operator following §3 verbatim reads 30/99,
   sees 31/103, and assumes the load hit the wrong database — the exact
   confusion convention 6 warns about.

### Finding 4 — the runbook's sequential-probe row omits the translate probe

§9's race row says "p53/p54/p55 probe FAIL that passes on re-run | probe
raced a concurrent suite". Observed LIVE this session: the translate probe
(`scripts/translate-probe-session53.js`) FAILED its mid-flight
interpolation check (`mids.length < 3`) while pytest + vitest ran
concurrently, and PASSED on the sequential re-run (mid-flight count 7, the
open contract, the transition-property contract and the Escape close all
green) — the same race shape, one probe the row doesn't name. The row
should name it (the next session reading a translate FAIL under load
should not re-derive the diagnosis).

### Finding 5 — the standing register, re-verified honest

- **The SECURITY DEFINER read functions: still honestly unmotivated** (the
  sixth consecutive re-verification, performed live this session with a
  fresh grep walk): every `audit.event_log` reference in the tree is an
  `AuditEventLog.emit` writer (the P65 definer path) plus model/test
  files; no API endpoint reads the audit log; all membership/roster reads
  are org-scoped RLS reads through the ORM. **Registered, deliberately not
  built.**
- **The standing F-13 remainder** (git-lfs / archive-branch /
  skills-submodule): the third-rail class. **Registered, untouched.**
- **The mobile-nav verdict: NO TailwindCSS v4 bug — the TWENTY-EIGHTH
  consecutive sprint.** Verified live this session on a full-wipe rebuilt
  host: `scripts/mobile-nav-audit.js` **17/17** (including the v4
  space-y-trap check), the translate probe **PASS** sequential (mid-flight
  7 — the FAIL under load was Finding 4's race, not a product defect), the
  e2e mobile-nav specs green in the baseline run, and
  `apps/web/src/components/layout/shell.tsx` carries every contract the
  `nextjs16-tailwind4` skill's failure taxonomy names (the symmetric
  `md:` breakpoint pair, the trigger + fixed overlay, the z-index scale,
  the focus trap, the Escape close, the discretely-animatable visibility
  on the transition — P12/P13/P23). The `Tailwind-V4-Validation-Report.md`'s
  five engine-level traps all remain fixed (the `@theme` full-HSL values,
  the pinned v3 palette, the sRGB gradient form, the space-y margin-side
  repair, the `--shadow-sm` token pin — verified present in
  `apps/web/src/app/globals.css`).

### The vitest / playwright suites (the standing ask)

Both suites exist, are configured, and are green on the rebuilt host —
`apps/web/vitest.config.ts` (845/845, 101 files) and
`apps/web/playwright.config.ts` (63/63 via `test:e2e:full`, 15 always-green
+ 48 backend-gated). **No new vitest/playwright tests this sprint**: the
findings live in the backend test tree and the docs trees; a manufactured
frontend spec with no product-code change behind it would be the
speculative-surface class the repo's doctrines reject. The sprint's suite
movement lands in the backend suite (the new gate, T2) — the corpus
manifest moves WITH it (T4).

## 2. The plan (TDD, RED-first where a behavior changes)

### T1 — the version-ladder gate repair (RED-first, the headline)

1. **Rewrite the stale pin in place** (`tests/security/test_schema_gates_p18.py`):
   `test_schema_version_bumped_to_v1_2_4` becomes
   `test_schema_version_header_matches_latest_changelog` — it derives the
   LATEST `vX.Y.Z (YYYY-MM-DD)` entry from the file's own VERSION CHANGELOG
   block and asserts the header box carries that version (derived, not
   pinned: the next schema sprint cannot miss the move again — the drift
   class made structurally impossible at the gate). **The RED: run the
   rewritten test on the current tree — header 1.2.4 vs changelog v1.2.5
   fails with a message naming both.**
2. **The fix**: the header box `Version:    1.2.4` → `Version:    1.2.5`
   (same box width — the surrounding ║ padding is untouched). **GREEN**:
   the rewritten gate passes; the full security-gate file passes; the
   schema file's three version surfaces (header, changelog, banner) agree
   for the first time since P89.

### T2 — the schema-doc-truth standing gate (RED-first, the new file)

New `tests/security/test_no_schema_doc_drift_p91.py` — the P84
corpus-truth doctrine applied to the schema-count surfaces. The gate
derives the canonical numbers from the schema file + the live database
(the suite already runs against the schema-loaded `test_ledgersg_dev`):

- `test_deployment_section4_verify_comment_matches_the_prose` — the §4
  verify block's comment must carry `# 31` (the derived
  tables+view count from the schema file: 30 `CREATE TABLE` in the seven
  domain schemas + 1 view — counted statically from the file, the same
  derivation §4's prose states).
- `test_deployment_section13_ladder_reaches_the_latest_version` — §13's
  ladder must document the step for the changelog's LATEST version
  (`v1.2.4 → apply §20 (v1.2.5)`): derive the latest version from the
  schema changelog, assert §13 names both the version and the section.
- `test_sandbox_runbook_section3_counts_match_the_schema` — the runbook's
  §3 verify comments must carry `# 31` (tables+view) and the LIVE policy
  count (read from `pg_policies` on the test database — 103 post-P89;
  `@pytest.mark.django_db`).
- `test_sandbox_runbook_convention6_names_the_live_policy_count` — §0
  convention 6 must name the live policy count (103), not the P17-era 99.

**The RED**: all four fail on the current tree (the comment says 30, the
ladder lacks the v1.2.5 row, the runbook says 30/99). Then the doc fixes:

1. DEPLOYMENT §4: the verify comment `# 30` → `# 31`.
2. DEPLOYMENT §13: the ladder gains the row
   `v1.2.4 → apply §20 (the email-token invitations, v1.2.5 — idempotent)`.
3. The runbook §0 convention 6: "30 tables / 99 policies" → the live truth
   (30 product tables + 1 view = 31 objects; 103 policies).
4. The runbook §3 comments: `# 30` → `# 31`, `# 99` → `# 103`.

**GREEN**: the gate 4/4; the derivation survives its own self-test (the
counts derived from the file match the counts measured live this session).

### T3 — the runbook race-row extension (docs-only)

§9's sequential-probe row gains the translate probe (the observed FAIL
under a concurrent suite + the PASS sequential, mid-flight 7) — the
failure shape the next session can look up instead of re-derive.

### T4 — the corpus manifest moves (the P84 doctrine at a suite-count CHANGE)

The suite count moves this sprint: backend 1405 → 1405 + N (N = the new
gate's tests; T1's rewrite is count-neutral). Per the P84 doctrine the
manifest AND the six pinned surfaces move in the SAME commit:
`scripts/status_manifest.json` (backend N-bumped, badge_total recomputed),
the README intro/badge/comment rows, the CLAUDE/PAD status rows, and this
file's own §8 note. The e2e count does not move (no new specs); the web
count does not move (no new vitest tests).

### T5 — the standing docs batch (the truth surfaces, all pinned to the POST-P91 state)

1. **DEPLOYMENT.md** — §4's comment fix + §13's ladder row (T2) + §16's
   P91 revision entry (the established appendix order: after the P90
   entry), documenting the ladder repair, the gate, and the full-wipe
   rebuild this session walked.
2. **CLAUDE.md** — the governing header (2.89.0): the P91 status + the
   findings + the gate matrix; P90 demoted to `(prior)`.
3. **AGENTS.md** — the P91 status block (the top-insertion convention),
   closing with the P92 register.
4. **README.md** — the P91 milestone row + the corpus note (the manifest
   MOVES this sprint: backend N-bumped, badge recomputed).
5. **API_CLI_Usage_Guide.md** — the 3.25.0 header + the P91 addendum: NO
   API-surface change this sprint (the honest statement — the ladder
   repair is schema-truth/docs-tree only; the §20 surface is unchanged).
6. **Both posters** (`docs/ledgersg-poster_ds1.html` +
   `docs/ledgersg_poster_qw4.html`) — the counts surfaces move with the
   manifest + the sprint-note line (the schema-version ladder repair).
7. **The sandbox runbook** — the §0/§3 count fixes + the §9 row extension
   (T2/T3) + the §8 note stays at the manifest-truth.
8. **worklog.md** — the P91 entry (the head insertion).
9. **docs/session_202.md** — the sprint's own log (session_201 is the
   prior transcript already in the tree — the established two-file
   convention).
10. **`.env.example`** — the sweep re-verification (zero drift expected;
    no new keys — no code path reads a new env var).

### T6 — the screenshots (session 202 → 720-727)

The canonical pair: `node scripts/capture-screenshots-session.js 202` +
`python3 scripts/verify-screenshots-session.py 202` — the 8 standing
surfaces, numbered 720-727 (the formula: 640 + (session−192)×8). The
substrate compactor (`scripts/compact_demo_substrate.py`) runs FIRST, and
NO suite runs overlap the capture (the P89 lesson).

### T7 — the final gates (the standing matrix, all POST-change)

pytest ×2 (1405 + N) · vitest 845/845 (unchanged) · tsc 0 · eslint 0/0 ·
ruff 0 tree-wide · mypy 596/823 (the ratchet holds — the new test files
typed clean) · e2e:full 63/63 (unchanged) · mobile-nav 17/17 + translate
(the TWENTY-EIGHTH consecutive sprint, no TailwindCSS v4 bug) · the
corpus-truth gate 4/4 (the manifest MOVES with the backend bump — the P84
doctrine at a suite-count change) · the p83 probe 9/9 · the env sweep
zero-drift · npm audit 0 + pip-audit 0 · the screenshots pixel-verified.

## 3. The validation of this plan against the codebase (performed before execution)

- Finding 1 verified line-by-line: the header box (line 6), the changelog
  entry (line 4083), the banner (line 4223), the pin test
  (`test_schema_gates_p18.py:57-71`), and DEPLOYMENT §13's ladder
  (read in full — the last row is the v1.2.3 → §19 row).
- Finding 2 verified: §4's prose ("= 31 … the count is 31 on any
  schema-load-only host") read against the code-block comment (`# 30`);
  the live count measured on the fresh load (31) this session.
- Finding 3 verified: the runbook §0 convention 6 + §3 comments read on
  the current tree; the live counts measured on BOTH databases (103
  policies each; 31 objects on the schema-load-only test DB).
- Finding 4 verified live: the translate probe FAIL under the concurrent
  baseline suites + PASS on the sequential re-run (the §9 row's exact
  shape, one probe it doesn't name).
- Finding 5 verified: the audit-log reference grep walk re-run (all
  `.emit` writers); the register re-read.
- The baseline reproduced BEFORE any change (this session, the full-wipe
  rebuild): pytest **1405 ×2** (94.4s + 109.9s) · vitest **845/845 (101
  files)** · tsc 0 · eslint **0/0** · ruff **0 tree-wide** · mypy
  **596/823** · env sweep **zero drift** · mobile-nav **17/17** ·
  translate PASS sequential · the p83 probe **9/9** · npm audit 0 ·
  pip-audit 0 · e2e:full in-flight at plan time (63/63 expected — the P90
  gate; re-proven POST-change per the standing convention).
- The static derivations the gate will use verified against the live
  database this session: 30 `CREATE TABLE` statements in the seven domain
  schemas (grep-counted from the file) = 30 product tables (the live
  listing matches — the §15b/§15c framework tables are `public.`-prefixed
  and excluded by the derivation); 1 view; `pg_policies` = 103 on both
  databases.

## 4. The open decisions (resolved here, per the sprint's standing authority)

1. **The gate derives instead of pins.** The P65 pin test hardcoded
   "1.2.4" and that is exactly why the ladder broke silently — the gate
   was green while the version truth was stale. The rewrite derives the
   expected version from the changelog (the file's own source of truth)
   and the new gate derives the counts from the file + the live database.
   A future schema sprint that forgets a surface fails the suite naming
   the drift — the P84 doctrine's "structurally impossible" standard.
2. **The stale pin test is rewritten IN PLACE, not deleted** — the file
   owns the schema gates; the test's intent (the header reflects the
   latest schema state) is preserved, its mechanism fixed.
3. **No product-code changes this sprint.** The §20 block, the services,
   the views and the frontend surfaces are all correct; the findings are
   version-truth, docs-truth and test-tree. The SECURITY DEFINER register
   stays honestly unmotivated (Finding 5).
4. **The corpus manifest moves this sprint** (backend N-bumped) — the
   first movement since P89; the six surfaces move in the same commit.
5. **No new vitest/playwright tests** — the standing ask is satisfied by
   the suites' verified-green configs; the honest statement is recorded
   in §1 and the P91 report.
