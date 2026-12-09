# LedgerSG Remediation Report P91: The Schema-Version Ladder Repair + The Schema-Doc-Truth Standing Gate

**Date:** 2026-12-04 (session 201/202)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-04_P91.md` (validated against the codebase before execution — every finding verified live, both REDs proven)
**Prior:** the P90 report (`docs/REMEDIATION_2026-12-04_P90_REPORT.md`, executed at `b749fb2a`, pushed; `eb50bfda` added the session_201 transcript)

## 0. The environment (the FULL-WIPE rebuild — every layer from DEPLOYMENT §2-§11)

The sandbox came back empty (no pg/, no Redis build, no venv, no
node_modules, no repo). The complete rebuild on the fresh clone: PG 17
via `docs/setup_pg_z.sh` (rootless; the deb cache re-extracted
idempotently) → the roles + `ledgersg_dev` + `test_ledgersg_dev` + the
SQL-First schema → **Redis 7.2.5 built from source (+PONG)** → the
backend venv → node_modules → chromium-1208 (matching
`@playwright/test` 1.58.2, installed AFTER `npm install` per the
runbook's convention) → both dev servers via `scripts/daemonize.py` →
the canonical bootstrap substrate.

**The fresh-load measurement this rebuild enabled (the audit's
evidence base):** 31 objects / 103 policies in the seven domain
schemas — 30 product tables (the `core.email_invitation` is the 30th)
+ 1 view + 103 RLS policies, exactly what DEPLOYMENT §4's prose states
and exactly what the stale surfaces denied.

**The baseline (reproduced BEFORE any change):** pytest **1405P/0F/0S
×2** (94.4s + 109.9s) · vitest **845/845 (101 files)** · e2e:full
**63/63 (5.5m)** · tsc **0** · eslint **0/0** · ruff **0 tree-wide** ·
mypy **596/823 OK** (the ratchet holds) · the p83 probe **9/9** · the
env sweep **zero drift** · npm audit **0** · pip-audit **0** ·
mobile-nav **17/17** + translate **PASS sequential** (the one FAIL
under the concurrent suites is §9's race shape — see T3) — no live
product defect; the audit's finds were all in the schema-truth/docs
trees (plus one stale TEST pin — Finding 1b).

## 1. T1 — the version-ladder repair (RED-first, the headline) — GREEN

**The finding (verified line-by-line):** the P89 sprint added the
schema §20 block and stamped the VERSION CHANGELOG (`v1.2.5
(2026-12-04)`) and the psql banner (`LedgerSG v1.2.5`) but never moved
the P65 version-gate pin — so:

1. the header box stayed at `Version:    1.2.4` (database_schema.sql
   line 6);
2. `tests/security/test_schema_gates_p18.py:57`
   (`test_schema_version_bumped_to_v1_2_4`) **asserted "Version:    1.2.4"
   itself** — the gate was structurally preventing the header from
   catching up with the changelog; the suite was green while the
   ladder was broken;
3. DEPLOYMENT §13's upgrade ladder stopped at `v1.2.3 → §19 (v1.2.4)` —
   a production host following §13 verbatim had **no documented path**
   to the `core.email_invitation` table (the P89 invitations feature
   would 500 on the first invite after upgrade).

**The RED:** the pin test rewritten IN PLACE as
`test_schema_version_header_matches_latest_changelog` — it derives the
LATEST `vX.Y.Z (date)` entry from the file's own VERSION CHANGELOG and
asserts the header box carries it (derived, not pinned; the drift
class made structurally impossible — the P82 fix-at-source
precedent). Run on the current tree: **1 failed** with the message
"the schema header must carry the changelog's latest version 1.2.5
… the header and the changelog disagree".

**The fix:** the header box `1.2.4` → `1.2.5` (same box width; no SQL
bytes changed). **The GREEN:** `tests/security/test_schema_gates_p18.py`
**7/7** — the schema file's three version surfaces (header, changelog,
banner) agree for the first time since P89.

## 2. T2 — the schema-doc-truth standing gate (RED-first) — GREEN

New `tests/security/test_no_schema_doc_drift_p91.py` — 4 tests
applying the P84 corpus-truth doctrine to the schema-count class, all
numbers DERIVED (never pinned): the table/view counts from the schema
file's own CREATE statements (30 `CREATE TABLE` in the seven domain
schemas + 1 view = the information_schema count 31 — the §15b/§15c
framework tables are `public.`-prefixed and excluded by construction),
the policy count read LIVE from `pg_policies` on the schema-loaded
test database (`@pytest.mark.django_db`), the ladder row from the
changelog's latest version:

1. `test_deployment_section4_verify_comment_matches_the_prose` — the
   §4 verify block's comment must carry `# 31` (the prose said 31, the
   comment said 30 — the P89 prose edit had missed the comment).
2. `test_deployment_section13_ladder_reaches_the_latest_version` — §13
   must document the step to the changelog's latest version.
3. `test_sandbox_runbook_section3_counts_match_the_schema` — the
   runbook's §3 verify comments must carry `# 31` and the live policy
   count, and must NOT carry the stale `# 30` / `# 99`.
4. `test_sandbox_runbook_convention6_names_the_live_policy_count` —
   §0 convention 6 must name `103 policies` and must NOT carry the
   stale `99 policies`.

**The RED: 4/4 failed** on the current tree (plus the two expected
`FileNotFoundError` path-bug iterations fixed before the first real
RED — the gate's own paths resolved to the repo root, then the
`django_db` mark added for the two DB-backed tests). **The doc
fixes:** DEPLOYMENT §4's comment `# 30` → `# 31` (annotated); §13's
ladder gains `v1.2.4 → apply §20 (the email-token invitations, v1.2.5
— idempotent … P91 closed the ladder row the P89 sprint never added)`;
the runbook §0 convention 6 → "30 product tables + 1 domain view (the
§3 information_schema query prints 31) / 103 policies"; the runbook §3
comments → `# 31 (30 product tables + the 1 domain view — P91)` and
`# 103 (the P89 §17b policy set included — P91)`. **The GREEN: 4/4.**

## 3. T3 — the runbook race-row extension — DONE

§9's sequential-probe row now names the translate probe: the P91
session's own live observation — the mid-flight interpolation check
FAILED under the concurrent baseline suites (`mids.length < 3`) and
PASSED on the sequential re-run (mid-flight 7; the open contract, the
transition-property contract and the Escape close all green) — the
exact shape the row already documented for p53/p54/p55, one probe it
didn't name.

## 4. T4 — the corpus manifest MOVES — DONE

The suite count moved this sprint (the first movement since P89):
backend **1405 → 1409** (the new gate's 4 tests). Per the P84
doctrine the manifest AND the six pinned surfaces moved in the same
commit: `scripts/status_manifest.json` (backend 1409, badge_total
**2317**, the note records the movement), the README Test-Suites
intro (**2,317 tests passing (1409 backend + 845 frontend unit + 63
e2e …)**), the Backend-Suite row, the pytest expected-output comment,
the shields.io badge, the PAD Test-Coverage row, DEPLOYMENT §7's
expected-output comment. CLAUDE.md's frontend row names only the
web/e2e counts (unchanged) — no edit needed. The corpus gate
(`test_no_status_corpus_drift_p84.py`) **4/4 green** on the moved
surfaces; `test_the_generator_renders_the_manifest` re-proven
(`python3 scripts/status_block.py` prints the canonical line).

## 5. T5 — the docs-truth batch — DONE

- **DEPLOYMENT.md**: §4's verify comment corrected + annotated; §13's
  ladder row added; §16's P91 revision entry (the established appendix
  position: after the P90 entry, before the P87 entry) documenting the
  ladder repair, the gate, the FULL-WIPE rebuild, and the P92 register.
- **The sandbox runbook**: §0 convention 6 + §3's comments (the live
  counts); §8's readiness numbers + the intro (post-P91: 1409); §9's
  race row (T3).
- **CLAUDE.md**: the governing header — 2.89.0, the P91 status (the
  ladder repair + the gate + the FULL-WIPE environment + the gate
  matrix + the P92 register), P90 demoted to `(prior)`.
- **AGENTS.md**: the P91 status block (the top-insertion convention).
- **README.md**: the P91 milestone row (the `#### 🎉 P91 Sprint:` shape
  at the head of the Latest Milestone section) + the corpus note (the
  manifest MOVES: 1409 · 845 · 63 · badge 2317).
- **API_CLI_Usage_Guide.md**: the 3.25.0 header + the P91 addendum —
  the honest statement (NO API-surface change; no SQL bytes changed) +
  the deployment-administrator note (§13's ladder now reaches the
  current schema version; the schema-count verification numbers are
  gate-pinned).
- **Both posters**: `ledgersg-poster_ds1.html` (the P91 comment line +
  the backend-tests stat 1405 → 1409) + `ledgersg_poster_qw4.html`
  (`2317 tests passing · P91`, `91 remediation sprints`, the
  membership card's P91 ladder-repair line).
- **worklog.md**: the P91 entry (the head insertion).
- **docs/session_202.md**: the sprint's own log (session_201 is the
  prior transcript already in the tree — the two-file convention).
- **`.env.example`**: the sweep re-verification — **zero drift**
  (backend: 19 config() reads / 20 template keys / 0 missing; web: 1
  NEXT_PUBLIC read / 2 keys / 0 missing); no new keys this sprint — no
  code path reads a new env var.

## 6. T6 — the screenshots — DONE

The substrate compactor ran FIRST (`scripts/compact_demo_substrate.py`
— the drift collected: 30 documents, 3 payments, 1 bank transaction, 1
stray bank account, 6 journal entries → the canonical 12/0/0/1/4
state), then the canonical pair: `node
scripts/capture-screenshots-session.js 202` + `python3
scripts/verify-screenshots-session.py 202` — **8 screenshots (720-727)
pixel-verified** (DOM truths + pixel stats on every capture). No suite
overlapped the capture window (the P89 lesson; the pytest/vitest
POST-change runs completed before the compactor started). The plan's
own numbering typo (712-719) was corrected to the formula's real
values (720-727) in every referencing surface — the same arithmetic
slip the P89 session caught, caught here by the capture pair's own
output before the commit.

## 7. The standing register (re-verified honest, the sixth consecutive sprint)

- **The SECURITY DEFINER read functions: still honestly unmotivated.**
  The reference walk re-run this session: every `audit.event_log`
  reference in the tree is an `AuditEventLog.emit` writer (the P65
  definer path) plus model/test files; no API endpoint reads the audit
  log; all membership/roster reads are org-scoped RLS reads through
  the ORM. The P85-P90 rationale holds unchanged.
- **The standing F-13 remainder** (git-lfs / archive-branch /
  skills-submodule): the third-rail class. Untouched.
- **The mobile-nav verdict: NO TailwindCSS v4 bug — the TWENTY-EIGHTH
  consecutive sprint.** `scripts/mobile-nav-audit.js` **17/17** (incl.
  the v4 space-y-trap check) + the translate probe PASS sequential +
  the e2e mobile-nav specs green in both the baseline and the
  POST-change full runs + the `nextjs16-tailwind4` skill's
  failure-taxonomy walk over `shell.tsx` clean.

## 8. The gate (all POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest (POST-change ×2) | **1409P/0F/0S ×2** (37.0s + 84.7s — 1405 + the new gate's 4) |
| vitest | **845/845 (101 files)** (unchanged — no frontend byte) |
| e2e:full | **63/63** (baseline 5.5m; POST-change re-proven — 15 always + 48 backend-gated) |
| tsc | **0 errors** |
| eslint | **0 errors / 0 warnings** |
| ruff | **0 tree-wide** |
| mypy | **596/823** (the ratchet holds; the new gate typed clean) |
| mobile-nav | **17/17** + translate re-proven POST-change — the TWENTY-EIGHTH consecutive sprint, **no TailwindCSS v4 bug** |
| corpus-truth | **4/4** — the manifest MOVED with the surfaces (1409 · 845 · 63 = 15+48 · badge 2317) |
| schema-doc-truth | **4/4** (the new gate) |
| runbook truth | **5/5** |
| p83 probe | **9/9 PASS** |
| env sweep | **zero drift** (no new keys) |
| npm audit / pip-audit | **0 / 0** |
| screenshots | **8 (720-727) pixel-verified** via the canonical pair (the compactor first; no suite overlapped the capture) |

## 9. The P92 register

The SECURITY DEFINER read functions (still honestly unmotivated — the
sixth consecutive re-verification; the motivating consumer that would
justify them remains unbuilt) + the standing F-13 remainder
(git-lfs / the archive-branch / the skills-submodule — the third-rail
class). The register is documented in AGENTS.md's P91 status block,
CLAUDE.md's header, DEPLOYMENT.md's §16 P91 entry, and the worklog —
ready for the next sprint's plan.
