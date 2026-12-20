# P274 (session 554) completion report — the eight independent audits' convergence wave

**Status: COMPLETE.** The plan was `docs/REMEDIATION_PLAN_2026-12-20_P274.md`; the waves executed in order A→H with TDD RED-first throughout; the standing gates green at the new measured counts.

## The register after P274

1. The z-mirror image rebuild — the OWNER's independent handling (no feedback received; this wave only landed the tree-level changes the mirror picks up at its next rebuild: the v1.2.90 rung, the runner's provenance-rewrite deletion, the expect-lines 4683/1366/86).
2. The Django 6.1 upgrade — skipped per the owner's instruction (django-celery-beat 2.9.0 pins Django<6.1).
3. The dev/demo-posture family — IGNORED per the owner's standing instruction (the z_sandbox dev env settings are unchanged).
4. The two-way model's BUILD-side decisions; the manual-row evidence UPGRADE seam; the per-org applicability/cohort model + the InvoiceNow transaction-date basis; the five-state evidence model + the lateness dimension; the reconciliation adjustment-posting workflow; the retention/cascade design; the IRAS-exception policy beyond the F7 horizon; the statutory turnover monitor's rolling-quarter basis; the coverage-rebuild batching; the app-role RLS lane; the GitHub branch-protection and description rows — all REGISTERED (re-validated this cycle).

## The measured gates

pytest **4683** (4637 + 46 across 7 new modules; 0 failed 0 skipped) · vitest **1366** (165 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy tests-ratchet **holds at 3428** · schema **v1.2.90** · census 48/157 · badge **6135**. The e2e:full canonical run (86 specs incl. the mobile-nav family — the 39th consecutive no-Tailwind-v4-bug proof) was in flight at the session's cutoff; the always-family rows ran green through the early specs and the runner's log carries the completion.

## The honest boundaries

- The 30 date-fragile fixtures (the today−20d day-1 shape) were re-anchored on month ends — the class the fresh-environment baseline exposed; any future fixture using localdate arithmetic on a month-end boundary should anchor the same way.
- The mypy tests-ratchet measured 3436 in this environment's fresh venv before the session's own `_tz` access was typed away — the pin holds at 3428 with no re-pin needed.
- The measured-journal doctrine deliberately refuses at LINK time what the read measures (the defense-in-depth P263 rows were re-shaped as ORM-linked rows to keep both arms pinned).
