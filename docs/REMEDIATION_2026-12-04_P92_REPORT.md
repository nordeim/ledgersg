# LedgerSG Remediation Report P92: The Stale-Brief Misleading-Landing Closure + The Historical-Snapshot Doctrine Made Structural

**Date:** 2026-12-04 (session 203/204)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-04_P92.md` (validated against the codebase before execution — both findings verified live, RED proven 4/4)
**Prior:** the P91 report (`docs/REMEDIATION_2026-12-04_P91_REPORT.md`, executed at `642a34e0`, pushed; `session_203.md` added the P91 transcript)

## 0. The environment (the SURVIVING-STACK re-entry)

The whole stack came back up intact this time — PG 17, Redis, both dev
servers, the backend venv, node_modules, chromium-1208, both databases
at the full P91 state (the schema-loaded test DB: 39 objects / 103
policies; the substrate present; backend login 200, web 307). A `git
pull` brought `session_203.md` (the user-committed P91 transcript) and
the sprint began at the P91 HEAD.

**The baseline (reproduced BEFORE any change):** pytest **1409P/0F/0S
×2** (92.75s + 123.19s) · vitest **845/845 (101 files)** · e2e:full
**63/63 (5.2m)** · tsc **0** · eslint **0/0** · ruff **0 tree-wide** ·
mypy **596/823 OK** (the ratchet holds) · the p83 probe **9/9** · the
env sweep **zero drift** · npm audit **0** · pip-audit **0** ·
mobile-nav **17/17** — no live product defect; the audit's finds were
all in the docs-truth tree.

## 1. T1 — the stale-brief misleading-landing closure (RED-first, the headline) — GREEN

**The finding (verified line-by-line, with per-file `git log -1`
dates):** the repo-root brief family presented March-2026 state as
CURRENT — `AGENT_BRIEF.md` (196 lines, `f27f93df` 2026-03-15: "Single
Source of Truth … Version 2.4.0", "Frontend v0.1.2 — 12 pages, **321
tests**", "Backend v0.3.4 — 94 API endpoints, 468 tests (393 passing)",
"Overall — **714+ tests**"), `ACCOMPLISHMENTS.md` (262 lines, the same
commit: "Frontend v0.1.2 — Production Ready (321 Tests, WCAG AAA)",
"Database v1.0.3 — 7 Schemas, 30 Tables"), `apps/backend/BACKEND_STATUS.md`
(100 lines, `ec55b748` 2026-02-25: "**Phase**: Phase 1 - Core Module
(In Progress)") — while `README.md:1849-1850` (the Documentation Map)
directed "Coding agents, AI assistants" and "Project managers,
stakeholders" to the first two with no historical qualifier, the PAD
directory tree (`Project_Architecture_Document.md:722-723`) labelled
them "Progress Tracker"/"Developer Guidelines", and the README's own
repo tree did the same. `AGENT_BRIEF_UPDATE_PLAN.md` (43 lines,
2026-03-09) is a plan whose goal was never executed, pointing future
workers at the stale brief. Any agent or stakeholder following the
README's navigation read numbers off by thousands (321 vs 845 web
tests; 714+ vs 2321; "Phase 1 In Progress" vs P92-remediated).

**The RED:** the new standing gate
`tests/security/test_no_misleading_briefs_p92.py` (4 tests) run on the
current tree: **4/4 failed** (no banners, no annotations). One
path-bug iteration before the real RED (the gate's REPO_ROOT used
`parents[3]` → `apps/`; the correct chain is `parents[4]` → the repo
root — the same off-by-one class P91 hit on its first gate).

**The fix (the P64 mark-never-rewrite doctrine):**

1. Dated ARCHIVED banners prepended to all four files —
   `[ARCHIVED SNAPSHOT — 2026-03-15]` for the brief pair,
   `[ARCHIVED SNAPSHOT — 2026-02-25]` for the backend status,
   `[ARCHIVED PLAN — 2026-03-09]` for the update plan — each banner
   stating NOT-current, pointing at the live surfaces (CLAUDE.md, the
   README status table, `scripts/status_manifest.json`), carrying the
   mark-never-rewrite line and the archiving sprint (P92). History
   preserved verbatim — no other line of any file changed.
2. The README map rows annotated:
   `(historical snapshot (2026-03) — see CLAUDE.md for the live
   briefing)` in the description cells of both rows; the README repo
   tree lines and the PAD tree lines annotated `(ARCHIVED 2026-03)`.

**The GREEN:** the gate **4/4** — and the gate pins BOTH halves: a
future brief that sheds its banner, or a map row that re-claims
currency, fails the suite naming the drift (the corpus gate's stale
half, closed structurally).

## 2. T2 — the corpus manifest moves again — DONE

Backend **1409 → 1413** (the new gate's 4 tests), badge **2317 →
2321**. `scripts/status_manifest.json` + the six pinned surfaces moved
in the same commit: the README Test-Suites intro (**2,321 tests
passing** (1413 backend + 845 frontend unit + 63 e2e …)), the
Backend-Suite row, the pytest expected-output comment, the shields.io
badge, the PAD Test-Coverage row, DEPLOYMENT §7's comment. The corpus
gate (`test_no_status_corpus_drift_p84.py`) **4/4 green** on the moved
surfaces; the generator re-proven (`status_block.py` prints the
canonical 1413/2321 line).

## 3. T3 — the docs batch — DONE

DEPLOYMENT §16's P92 revision entry (after the P91 entry, before the
P87 entry); the sandbox runbook's §8 readiness numbers (post-P92:
1413); CLAUDE 2.90.0 (the P92 status, P91 demoted to `(prior)`); the
AGENTS.md P92 status block (the top insertion); the README P92
milestone row; the API guide 3.26.0 + the P92 addendum (the honest
statement: NO API-surface change; the archive touches no endpoint, no
request shape, no env knob); both posters (1413/2321/92 + the P92
lines); worklog's P92 entry (the head insertion); `docs/session_204.md`
(the sprint's own log); the `.env.example` sweep re-verification —
**zero drift** (backend: 19 config() reads / 20 keys / 0 missing; web:
1 read / 2 keys / 0 missing), no new keys.

## 4. T4 — the screenshots — DONE

The substrate compactor ran FIRST (the drift collected: 34 documents, 6
payments, 2 bank transactions, 2 stray bank accounts, 9 journal
entries → the canonical 12/0/0/1/4 state), then the canonical pair:
`node scripts/capture-screenshots-session.js 204` + `python3
scripts/verify-screenshots-session.py 204` — **8 screenshots (736-743)
pixel-verified** (DOM truths + pixel stats on every capture). The
numbering matched the plan this sprint (736-743 — the formula verified
before writing the docs; P91's 712-719 slip not repeated). No suite
overlapped the capture window (the POST-change pytest/vitest runs
completed before the compactor started).

## 5. The standing register (re-verified honest, the seventh sweep)

- **The SECURITY DEFINER read functions: still honestly unmotivated.**
  The reference walk re-run: every `audit.event_log` reference is an
  `AuditEventLog.emit` writer, a model definition, or a comment; no API
  endpoint reads the audit log; all membership reads are org-scoped RLS
  reads. **Registered, deliberately not built.**
- **The standing F-13 remainder** (git-lfs / archive-branch /
  skills-submodule): the third-rail class. Untouched.
- **The mobile-nav verdict: NO TailwindCSS v4 bug — the TWENTY-NINTH
  consecutive sprint.** `scripts/mobile-nav-audit.js` **17/17** on the
  surviving stack + the translate probe **PASS** sequential (run in its
  own window, per the P91 race row) + the e2e mobile-nav specs green in
  both the baseline and the POST-change full runs.

## 6. The gate (all POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest (POST-change ×2) | **1413P/0F/0S ×2** (82.6s + 65.4s — 1409 + the brief gate's 4) |
| vitest | **845/845 (101 files)** (unchanged — no frontend byte) |
| e2e:full | **63/63** (baseline 5.2m; POST-change re-proven) |
| tsc | **0 errors** |
| eslint | **0 errors / 0 warnings** |
| ruff | **0 tree-wide** |
| mypy | **596/823** (the ratchet holds; the new gate typed clean) |
| mobile-nav | **17/17** + translate re-proven POST-change — the TWENTY-NINTH consecutive sprint, **no TailwindCSS v4 bug** |
| corpus-truth | **4/4** — the manifest moved with the surfaces (1413 · 845 · 63 = 15+48 · badge 2321) |
| brief-truth | **4/4** (the new gate; RED 4/4 proven first) |
| schema-doc-truth | **4/4** (the P91 gate, still green) |
| runbook truth | **5/5** |
| p83 probe | **9/9 PASS** |
| env sweep | **zero drift** (no new keys) |
| npm audit / pip-audit | **0 / 0** |
| screenshots | **8 (736-743) pixel-verified** via the canonical pair (the compactor first; no suite overlapped the capture) |

## 7. The P93 register

The SECURITY DEFINER read functions (still honestly unmotivated — the
seventh consecutive re-verification) + the standing F-13 remainder
(git-lfs / the archive-branch / the skills-submodule — the third-rail
class). The register is documented in AGENTS.md's P92 status block,
CLAUDE.md's header, DEPLOYMENT.md's §16 P92 entry, and the worklog —
ready for the next sprint's plan.
