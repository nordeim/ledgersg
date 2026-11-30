# LedgerSG — Remediation Plan P60: The P59 Truths — The tsc Regression My Own Sprint Shipped + The Truth-Completion Sprint

**Date:** 2026-11-30 (session 140)
**Prior:** `docs/REMEDIATION_PLAN_2026-11-30_P59.md` (executed at commits `70c7d194`→`a088f442`→`54486660`→`856bf901`; **the P59 REPORT file was never written** — this plan's T2 closes that)
**Audit scope:** the P59 artifacts themselves (the self-audit) + the register remainder (the tests-tree E501, the docs version story, the ci.yml comment drift).
**Baseline reproduced before any change:** backend 1199P/0F/5S · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** (the P59 re-pin) · ruff production 4 (N818×1 + the 3 app-tests E501) / tests 73 · vitest 786/786 (94 files) · mobile-nav 17/17 + translate PASS · rls_smoke 13/13 · e2e:full pending-baseline (the P59 count: 53/53).

---

## 1. The findings (validated against the codebase this session)

### P60-1 (Critical — the headline): the P59 sprint shipped a tsc regression

`apps/web/src/components/layout/__tests__/shell-compiled-transition-css.test.ts` (the P59/FE-P59-M2 companion) carried:

```ts
// @ts-expect-error — tailwindcss ships no exported types for compile()
import { compile } from "tailwindcss";
```

The comment's premise is FALSE on this tree — Tailwind 4.2.1 DOES ship types for `compile()` — so the directive is UNUSED, and **`npx tsc --noEmit` fails with TS2578** (verified live this session: `error TS2578: Unused '@ts-expect-error' directive`). The P59 session ran vitest + eslint on the new file but never re-ran the tsc gate after adding it — the CI frontend job (TypeScript Strict Check) would have failed on the very next push. The repo's own P16 lesson ("6 errors lived for a sprint because no CI step ran lint") repeated at the local level: a gate not re-run after a diff is a gate not enforced.

**The fix (T1):** delete the directive (the import is fully typed). RED: `tsc --noEmit` exits 1 (proven this session before the fix). GREEN: exit 0 + the companion still 3/3 + eslint 0 (all re-proven this session). Committed with the honest story.

### P60-2 (High): the P59 report file never landed

The convention (P58 and every sprint before): `REMEDIATION_PLAN_<date>_P<N>.md` + `REMEDIATION_<date>_P<N>_REPORT.md`. P59's time budget ran out before the report was written; the worklog + session_138 log record the sprint, but `docs/` carries no `REMEDIATION_2026-11-30_P59_REPORT.md` — the README's report-chain link table cannot reference it, and the next sprint's "Prior" pointer has no artifact to cite.

**The fix (T2):** write the P59 report retroactively but truthfully — including the T1 defect above (the report must record that the sprint's own companion broke tsc and P60 caught it; a report that hides its sprint's regression is a false report).

### P60-3 (Medium): the tests-tree E501 batch — 73 in `tests/` + 3 in `apps/*/tests/`

The registered remainder from P58/P59 (the two-tree convention: production wrapped in P59, tests deferred). `ruff check tests --select E501` → 73; `ruff check apps --select E501` → 3 (peppol test_schema_fixes ×1, reporting test_dashboard_gst ×2 — tests files under the apps tree).

**The fix (T3):** the full ×76 wrap batch (line-wrapping only), verified by ruff 0 + the pytest suite green (the tests' runtime proof) + lint-mechanical 0.

### P60-4 (Medium): the docs version story trails two sprints behind

- `README.md`: the Overall line says "P0–P58 Remediated"; the sprint sections stop at P58; no P59 section exists. The e2e count references (49) trail the real 53.
- `CLAUDE.md` + `AGENTS.md`: the Status lines say "P57 Remediated" (P58's updates were partial); the mypy pin is described at 860 (the real pin: **859** after P59's shrink).
- `Project_Architecture_Document.md` + `ledgersg_SKILL.md`: no P59 story (the no-backend nav spec + the compiled-CSS companion + the lint-scripts gate are architecture-relevant: they changed what CI enforces).
- `ci.yml`: the e2e comment says "the always-green 11 specs" (the real no-backend count since P59: **15**); the backend banner's count-history narrative stops at P57.

**The fix (T4):** the truth batch — README gains the P59 + P60 sections + the Overall line to P60 + the counts (786/94, 53 e2e, mypy 859, lint-scripts 0); CLAUDE/AGENTS status lines + the 860→859 refs; PAD/SKILL the P59/P60 story (the two-tier nav contract + the new gates); ci.yml's two comment blocks.

### P60-5 (Low): DEPLOYMENT.md + the API guide trail the tree

DEPLOYMENT.md documents the P58 repair sub-path but not P59's `make lint-scripts` (a fresh-host operator following §9's gate list would miss it) and carries 860-era mypy references. The API guide's addendum convention (one per sprint, "no API-surface change" for tooling-only sprints) has no P59 entry.

**The fix (T5):** DEPLOYMENT's gate list gains lint-scripts; the mypy refs to 859; the API guide gains the P59/P60 addendum (no API-surface change — both sprints are test-tree/tooling/docs).

## 2. What this plan deliberately does NOT do

- **No N818 rename** (18 usages — the standing deferral, unchanged).
- **No schema changes** (v1.2.2 carries forward; INFO-48-1/48-2 + the audit-log RLS surface stay registered).
- **No changes to the standing probes / live e2e contracts** — the P60 diff is: ONE frontend test-file line (the tsc fix), tests-tree line-wrapping, and docs. Zero production source files.

## 3. The TDD contract per task

- **T1:** RED = tsc exit 1 (proven pre-fix this session); GREEN = tsc 0 + companion 3/3 + eslint 0 (proven post-fix this session).
- **T2:** the report cites every P59 commit + the T1 regression honestly; its claims check against the pushed tree.
- **T3:** RED = ruff tests E501 73 + apps E501 3; GREEN = 0 + 0, pytest 1199P/5S, lint-mech 0.
- **T4/T5:** every count in the updated docs re-measured from the tree this session (no invented numbers); the ci.yml comments match the real spec counts (`npx playwright test --list`).

## 4. The gate (post-change, the full matrix)

pytest 1199P/0F/5S · lint-mech 0 · lint-scripts 0 · lint-mypy 859/859 · ruff production **1** (N818 only) / tests **0 E501** · vitest 786/786 · tsc 0 · eslint 0 · the no-backend playwright run (the CI shape: 15 passed / 38 skipped) · e2e:full 53/53 ALONE · rls 13/13 · mobile-nav 17/17 + translate PASS · the standing probes (P46-P58) · `make substrate-reset` RESET OK · screenshots (the new set) · the .env.example zero-drift re-verify.

## 5. The deliverables

The plan (this file) · the P59 report (T2) · the P60 report · the session-140 log · the worklog entry · the docs truth batch (README/CLAUDE/AGENTS/PAD/SKILL/ci.yml/DEPLOYMENT/API guide) · the screenshots · the commits + the SSH-wrapper push to main.
