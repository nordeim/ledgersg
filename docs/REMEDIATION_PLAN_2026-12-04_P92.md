# LedgerSG Remediation Plan P92: The Stale-Brief Misleading-Landing Closure (the March-2026 Brief Family Presented as Current) + The Historical-Snapshot Doctrine Made Structural

**Date:** 2026-12-04 (session 203/204)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-04_P91.md` (executed at `642a34e0`, pushed; `session_203.md` added the P91 transcript)
**Inputs validated this session (a SURVIVING full stack — PG/Redis/both dev
servers/venv/node_modules/chromium-1208 all up, both databases at the full
P91 state):** the P92 register inherited from P91 (the SECURITY DEFINER
read functions + the standing F-13 remainder) re-verified honest — the
SEVENTH consecutive sweep — AND the full-sprint audit surfaced a genuine
misleading-landing defect class the corpus gate's allowlist never covered:
**the repo-root brief family presents March-2026 state as CURRENT.** The
README's Documentation Map actively directs "Coding agents, AI
assistants" to `AGENT_BRIEF.md` — a 2026-03-15 snapshot claiming
"v2.4.0 / 321 tests / 94 API endpoints / 714+ tests" — and "Project
managers, stakeholders" to `ACCOMPLISHMENTS.md` (the same snapshot
vintage: "Frontend v0.1.2 — 321 Tests", "Backend 459 collected / 385
passing", "Database v1.0.3 — 30 Tables"); the PAD directory tree labels
them "Progress Tracker" / "Developer Guidelines" with no historical
marker; and `apps/backend/BACKEND_STATUS.md` (2026-02-25, "Phase 1 -
Core Module (In Progress)") sits in the backend tree where any agent
landing on it reads a project that is 90+ sprints behind. The live
truth (the P91 gate matrix): 1409 backend · 845 web · 63 e2e · schema
v1.2.5 · badge 2317 — off by thousands from what the briefs claim. This
sprint closes the class the way the P64 doctrine treats history — mark
it, never rewrite it — and makes the closure structural with a standing
gate.

## 1. The findings (verified live, this session)

### Finding 1 — the stale-brief misleading-landing class (the headline; four surfaces, two of them live maps)

Verified line-by-line on the current tree (`git log -1` per file):

1. **`AGENT_BRIEF.md`** (196 lines; last commit `f27f93df`, 2026-03-15):
   the header claims "Single Source of Truth for coding agents and
   human developers — Version 2.4.0"; the Current-Status table claims
   "Frontend v0.1.2 — 12 pages, **321 tests**", "Backend v0.3.4 — 94
   API endpoints, 468 tests (393 passing)", "Overall — **714+ tests**".
   No sprint marker, no archive marker — a reader cannot tell it is
   seventy-plus sprints stale.
2. **`ACCOMPLISHMENTS.md`** (262 lines; same commit, same vintage):
   "Frontend: v0.1.2 — Production Ready (321 Tests, WCAG AAA)",
   "Backend: v0.3.4 (94 API endpoints, 459 Tests Collected, 385
   Passing)", "Database: v1.0.3 — 7 Schemas, 30 Tables".
3. **`apps/backend/BACKEND_STATUS.md`** (100 lines; last commit
   `ec55b748`, 2026-02-25): "**Phase**: Phase 1 - Core Module (In
   Progress)" — the February state, sitting in the backend tree where
   a backend-focused agent lands first.
4. **The live maps present them as current**: `README.md:1849-1850`
   (the Documentation Map's "For Agents and Developers" table) rows
   read "`AGENT_BRIEF.md | Agent guidelines, architecture details |
   Coding agents, AI assistants`" and "`ACCOMPLISHMENTS.md | Feature
   completion log, milestones, changelog | Project managers,
   stakeholders`" — no historical qualifier anywhere; and
   `Project_Architecture_Document.md:722-723` (the directory tree)
   labels them "Progress Tracker" / "Developer Guidelines".

**The harm:** the README is the repo's landing page; its Documentation
Map is the first navigation an agent or stakeholder takes. Following it
lands on numbers that are wrong by an order of magnitude (321 vs 845
web tests; 714+ vs 2317 total; "Phase 1 In Progress" vs P91-remediated)
— the exact misleading-landing class the docs-truth doctrine exists to
kill, invisible to every existing gate because the corpus gate pins the
CURRENT surfaces (README/CLAUDE/PAD/DEPLOYMENT) but never forbade the
STALE ones from presenting themselves as current.

### Finding 2 — the never-executed update plan

**`AGENT_BRIEF_UPDATE_PLAN.md`** (43 lines; 2026-03-09): a plan whose
goal is "update AGENT_BRIEF.md for InvoiceNow/Peppol Phase 3-4" — never
executed (the brief still says Phase 1-4 complete as of March, and the
project moved on past it by 90+ sprints). A stale plan pointing future
workers at a stale brief doubles the misleading surface. (2026-03-09's
own vintage means the Peppol phases it describes have long since
shipped — the repo's ACCOMPLISHMENTS and CLAUDE lineage record the
completion.)

### Finding 3 — the standing register, re-verified honest (the seventh sweep)

- **The SECURITY DEFINER read functions: still honestly unmotivated.**
  The reference walk re-run this session: every `audit.event_log`
  reference in the tree is an `AuditEventLog.emit` writer (the P65
  definer path), a model definition, or a comment; no API endpoint
  reads the audit log; all membership/roster reads are org-scoped RLS
  reads through the ORM. **Registered, deliberately not built.**
- **The standing F-13 remainder** (git-lfs / archive-branch /
  skills-submodule): the third-rail class. **Registered, untouched.**
- **The mobile-nav verdict: NO TailwindCSS v4 bug — the TWENTY-NINTH
  consecutive sprint.** `scripts/mobile-nav-audit.js` **17/17** on the
  surviving stack (incl. the v4 space-y-trap check); the translate
  probe runs sequentially after the suites land (the P91 race row);
  the e2e mobile-nav specs green in the baseline run;
  `shell.tsx`'s contracts (the symmetric `md:` pair, the trigger +
  overlay, the focus trap, the Escape close, the visibility-on-
  transition, the z-index scale) re-verified against the
  `nextjs16-tailwind4` skill's failure taxonomy.

### The vitest / playwright suites (the standing ask)

Both suites exist, are configured, and run green on the surviving
stack — `apps/web/vitest.config.ts` (845/845, 101 files) and
`apps/web/playwright.config.ts` (63/63 via `test:e2e:full`, 15
always-green + 48 backend-gated). **No new vitest/playwright tests this
sprint**: the findings are docs-truth; the sprint's suite movement
lands in the backend suite (the new gate) and the manifest moves WITH
it. The honest statement is recorded here and in the P92 report.

## 2. The plan (TDD, RED-first where a behavior changes)

### T1 — the historical-snapshot standing gate (RED-first, the headline)

New `tests/security/test_no_misleading_briefs_p92.py` — 4 tests. The
doctrine: history is preserved verbatim (the P64 "mark, never rewrite"
principle); what changes is that every member of the brief family
CARRIES the archive marker, and the live maps ANNOTATE it. The gate
pins both halves, so a future brief that sheds its banner (or a map
row that re-claims currency) fails the suite naming the drift:

1. `test_the_brief_family_carries_the_archive_banner` — each of
   `AGENT_BRIEF.md`, `ACCOMPLISHMENTS.md`, `apps/backend/BACKEND_STATUS.md`
   must contain the marker `[ARCHIVED SNAPSHOT — ` (the dated banner)
   AND the two live-surface pointers (`CLAUDE.md` and
   `scripts/status_manifest.json`) within the banner's vicinity (the
   banner's own lines).
2. `test_agent_brief_update_plan_carries_the_archive_banner` — the
   stale plan must carry `[ARCHIVED PLAN — ` with the same live
   pointers (its goal was never executed; the note says so).
3. `test_readme_documentation_map_annotates_the_brief_family` — the
   README's map rows for `AGENT_BRIEF.md` and `ACCOMPLISHMENTS.md`
   must carry the historical annotation ("historical snapshot (2026-03)")
   in the same row (the description cell), so the map can no longer
   present them as live guidance.
4. `test_pad_directory_tree_annotates_the_brief_family` — the PAD tree
   lines for the same pair must carry the `(ARCHIVED 2026-03)`
   annotation.

**The RED:** all four fail on the current tree (no banners, no
annotations). Then the fixes:

1. The four-file banner batch: the dated
   `[ARCHIVED SNAPSHOT — 2026-03-15]` block at the top of
   `AGENT_BRIEF.md` and `ACCOMPLISHMENTS.md` (each naming its own
   snapshot date), `[ARCHIVED SNAPSHOT — 2026-02-25]` for
   `apps/backend/BACKEND_STATUS.md`, `[ARCHIVED PLAN — 2026-03-09]`
   for `AGENT_BRIEF_UPDATE_PLAN.md` — each banner: the NOT-current
   statement, the live-surface pointers (CLAUDE.md, the README status
   table, scripts/status_manifest.json), the P64 mark-never-rewrite
   line, the archiving sprint (P92). No other line of either file
   changes — history stays verbatim.
2. The README map rows: the two description cells gain
   "(historical snapshot (2026-03) — see CLAUDE.md for the live
   briefing)"; the audience cells stay (an agent may still want the
   history).
3. The PAD tree lines: "Progress Tracker" →
   "Progress Tracker (ARCHIVED 2026-03)" and "Developer Guidelines" →
   "Developer Guidelines (ARCHIVED 2026-03)".

**GREEN:** the gate 4/4; the corpus gate still 4/4 (the README rows'
other cells unchanged); the full security tree green.

### T2 — the corpus manifest moves (the P84 doctrine at a suite-count change)

Backend 1409 → 1409 + N (N = the new gate's 4 tests → **1413**), badge
2317 → **2321**. `scripts/status_manifest.json` + the six pinned
surfaces (the README intro/badge/comment/Backend-Suite row, the PAD
Test-Coverage row, DEPLOYMENT §7's comment) move in the same commit.

### T3 — the standing docs batch (the truth surfaces, all pinned to the POST-P92 state)

1. **DEPLOYMENT.md** — §16's P92 revision entry (after the P91 entry).
2. **CLAUDE.md** — the governing header (2.90.0): the P92 status; P91
   demoted to `(prior)`.
3. **AGENTS.md** — the P92 status block (the top-insertion
   convention), closing with the P93 register.
4. **README.md** — the P92 milestone row + the corpus note (the
   manifest moves) + the Documentation Map annotations (T1).
5. **API_CLI_Usage_Guide.md** — the 3.26.0 header + the P92 addendum:
   NO API-surface change (the honest statement; the brief-family
   archive does not touch any endpoint or request shape).
6. **Both posters** (`docs/ledgersg-poster_ds1.html` +
   `docs/ledgersg_poster_qw4.html`) — the counts surfaces move with
   the manifest (1413/2321/92) + the sprint-note line.
7. **The sandbox runbook** — §8's readiness numbers (post-P92: 1413)
   if the suite count moved; no §9 row this sprint (no new
   environment lesson — the surviving-stack re-entry matched the
   documented runbook exactly).
8. **worklog.md** — the P92 entry (the head insertion).
9. **docs/session_204.md** — the sprint's own log (session_203 is the
   prior transcript already in the tree — the two-file convention).
10. **`.env.example`** — the sweep re-verification (zero drift
    expected; no new keys).

### T4 — the screenshots (session 204 → 736-743)

The canonical pair: `node scripts/capture-screenshots-session.js 204` +
`python3 scripts/verify-screenshots-session.py 204` — the 8 standing
surfaces, numbered 736-743 (the formula: 640 + (session−192)×8). The
substrate compactor runs FIRST, and NO suite runs overlap the capture
(the P89/P91 lesson).

### T5 — the final gates (the standing matrix, all POST-change)

pytest ×2 (1413) · vitest 845/845 (unchanged) · tsc 0 · eslint 0/0 ·
ruff 0 tree-wide · mypy 596/823 (the ratchet holds) · e2e:full 63/63
(unchanged) · mobile-nav 17/17 + translate (the TWENTY-NINTH
consecutive sprint, no TailwindCSS v4 bug) · the corpus-truth gate 4/4
(the manifest moves with the surfaces) · the new brief gate 4/4 · the
schema-doc gate 4/4 · the runbook truth gate 5/5 · the p83 probe 9/9 ·
the env sweep zero-drift · npm audit 0 + pip-audit 0 · the screenshots
pixel-verified.

## 3. The validation of this plan against the codebase (performed before execution)

- Finding 1 verified line-by-line: the four files' headers/status
  claims read on the current tree; the last-committed dates pulled via
  `git log -1` per file (`f27f93df` 2026-03-15, `ec55b748` 2026-02-25);
  the README map rows (1849-1850) and the PAD tree lines (722-723) read
  verbatim — no historical marker on any of them.
- Finding 2 verified: `AGENT_BRIEF_UPDATE_PLAN.md` read in full (43
  lines, the goal never executed).
- Finding 3 verified: the audit.event_log reference walk re-run (all
  `.emit` writers/model definitions/comments); the register re-read.
- The baseline reproduced BEFORE any change (this session, the
  surviving stack): pytest **1409** (run 1: 92.75s) · vitest in-flight
  (845 expected — no frontend byte moved since P91's green) · tsc 0 ·
  eslint 0/0 · ruff 0 tree-wide · mypy 596/823 · the env sweep
  zero-drift · mobile-nav 17/17 · the p83 probe 9/9 · npm audit 0 ·
  pip-audit 0 · e2e:full in-flight at plan time (63/63 expected — the
  P91 gate; re-proven POST-change per the standing convention).
- The banner/marker strings verified absent on the current tree (the
  RED precondition): no `[ARCHIVED SNAPSHOT` or `[ARCHIVED PLAN`
  anywhere in the four files; no "historical snapshot" or
  "ARCHIVED 2026-03" in README/PAD.

## 4. The open decisions (resolved here, per the sprint's standing authority)

1. **Mark, never rewrite** (the P64 doctrine): the brief family's 600
   lines of March/February state are preserved verbatim behind dated
   archive banners. Rewriting them to the P91 truth would forge
   "current" documents that drift again — the class the corpus gate
   exists to kill; archiving them kills the misleading-landing harm
   without a maintenance burden.
2. **The gate pins BOTH halves** (the banners AND the map
   annotations): either half regressing fails the suite. The banner
   marker string is dated (fixed) — the live-surface pointers are
   what keeps the archive navigable.
3. **The manifest moves this sprint** (backend 1409 → 1413, badge →
   2321) — the second movement in two sprints; the six surfaces move
   in the same commit.
4. **No new vitest/playwright tests** — the standing ask is satisfied
   by the suites' verified-green configs; the honest statement is
   recorded in §1 and the P92 report.
5. **BACKEND_STATUS.md is archived, not deleted** — it sits in the
   backend tree (a plausible agent landing spot); the banner + the
   backend's own README note keep it navigable.
