# LedgerSG — Remediation Plan P84: The Corpus-Truth Pass (F-06/14/16) + The Date-Line Test-Stability Defect (found live this session)

**Date:** 2026-12-03 (session 187/188)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-03_P83.md` (executed at `a3eaf056`, pushed; the user's `6d788d9e` added session_187 — the P83 transcript)
**Inputs validated this session:** the P83 deferred register's first item — audit report 2's **F-06 (MEDIUM, VERIFIED)**: *"Systemic documentation drift (headers current, bodies stale)"* — re-verified against the corpus this session (the evidence below), PLUS a live defect found by the fresh-session baseline re-run (the date-line window bug in the P83 test — the exact class the reproduce-the-baseline-before-any-change doctrine exists to catch).

## 1. The findings (verified, this session)

### Finding A — the date-line test-stability defect (executed RED, live)

The fresh-session baseline re-run (`pytest -q` on an untouched tree) failed **`tests/peppol/test_overdue_sweep_p83.py::test_sweep_iterates_every_org`** — 1 failed, 1323 passed. Root cause (probed live):

- The sweep task filters `due_date__lt=timezone.now().date()` — the **UTC calendar date** (Django `USE_TZ=True`).
- The test fixtures used `date.today()` — the **server-local calendar date** (the sandbox clock runs Singapore-aligned, UTC+8).
- Between **16:00 UTC and midnight UTC** (00:00–08:00 Singapore) the two disagree: at 2026-12-03 16:08 UTC, `date.today()` = 2026-12-**04** but `timezone.now().date()` = 2026-12-**03**. The test's `inv2` fixture ("today − 1 day" = 2026-12-03) was NOT `< 2026-12-03` under the task's clock — never marked, assertion failed.
- The P83-time run passed only because it executed **inside the agreement window** (Singapore daytime = both dates equal). A test whose truth depends on the wall-clock hour is not a valid gate (the repo's own doctrine; the P20/FE-M6 locale/timezone pinning precedent).

**The fix (executed this session):** every fixture date in the suite now derives from `_today()` — `timezone.now().date()`, the SAME clock the task filters with — so the suite's truth is date-line-independent at any hour. 4/4 GREEN standalone, ruff clean.

### Finding B — the status-corpus drift (F-06's named surfaces, re-measured live)

| Doc | Line(s) | Stale value | Live value |
|---|---|---|---|
| README.md | 979 (Test Suites intro) | **2,096** (1257+786+53) | 2172 (1324+795+53) |
| README.md | 985 (Backend Suite row) | **1270 passing** | 1324 |
| README.md | 1012 (expected-output comment) | **1279** | 1324 |
| CLAUDE.md | 160 (Frontend row) | **779 unit + 48 e2e (11 always + 37 gated)** | 795 + 53 (15 always + 38 gated) |
| Project_Architecture_Document.md | 432 (Test Coverage row) | **2,026 = 1199 + 779 + 48** | 2172 = 1324 + 795 + 53 |
| docs/DEPLOYMENT.md | 401 (§7 expected comment) | **1279** | 1324 |

(The historical changelog lines — README's per-sprint "The gate" blocks, AGENTS.md's sprint narratives, PAD's per-sprint notes, DEPLOYMENT's §16 revision history — carry their era's numbers VERBATIM by doctrine: they are history, not status. The audit's F-06 fix targets the *status* surfaces: the tables/badges/intros that claim to describe the CURRENT suite.)

## 2. The plan (TDD, RED-first)

### T1 — the standing corpus-truth gate (the audit's own prescribed fix)

A new standing gate `tests/security/test_no_status_corpus_drift_p84.py` + a generator `scripts/status_block.py` (the p68/p69/p70/p71 standing-gate idiom — a reference walk, not a grep):

1. **The generator** reads a single JSON manifest (committed: `scripts/status_manifest.json`) holding the canonical numbers — `{backend: 1324, web: 795, e2e: 53, e2e_always: 15, e2e_gated: 38, badge_total: 2172}` — and renders the one-line status string from it. One source of truth, code-generated.
2. **The gate** walks the six CURRENT-status surfaces (the table above's exact lines) and asserts each carries the manifest's numbers — RED today (all six carry stale values) → GREEN after the T2 corrections. A future count drift without a manifest bump fails the suite — the "headers current, bodies stale" class becomes structurally impossible.
3. The historical changelog lines are explicitly EXCLUDED (the walk targets the six named surfaces + the README badge, nothing else).

### T2 — the corpus corrections (GREEN)

The six status surfaces corrected to the live numbers (1324 backend · 795 web unit · 53 e2e: 15 always + 38 gated · 2172 total). The badge and the badge-total recomputed. Each correction is a one-line edit; the gate then pins them.

### T3 — the date-line fix (already executed — the sprint's found-live bug)

The `_today()` rework in `tests/peppol/test_overdue_sweep_p83.py` (Finding A above) — the plan documents it as the sprint's live finding; the full-suite re-run (T4) re-proves 1324/0.

### T4 — the full gate matrix (post-change)

pytest (1324 expected, ZERO failures this time — the date-line fix re-proven inside the FULL suite run, the exact context where the defect first surfaced) · vitest 795/795 · tsc 0 · eslint 0 · mypy 631/823 · e2e:full 53/53 · mobile-nav 17/17 + translate (the TWENTY-FIRST consecutive sprint) · the probes incl. the new p84 gate · screenshots (the session-188 set) · the docs batch (the eight governing docs' status headers + the posters + the sandbox-setup skill's own environment notes, the user's explicit ask) · the `.env.example` sweep.

## 3. What this plan deliberately does NOT do (the honest scope)

- **F-07's membership-cache invalidation** (P85) and the SECURITY DEFINER read functions — architectural, registered.
- **F-12's BCRS UI affordance** (P86-scale frontend work).
- **F-13's repo hygiene** (LFS/screenshots-archive/skills-submodule) — operator decisions on history.
- A full rewrite of the historical changelog lines — they are history, preserved verbatim by the repo's own doctrine.

## 4. The validation record (pre-execution, this session)

- The baseline re-run on the untouched tree: vitest **795/795** · tsc **0** · eslint **0** · mypy **631/823 (ratchet OK)** · mobile-nav **17/17** + translate **PASS** · the p83 probe **9/9** — but pytest **1 failed, 1323 passed** (the date-line defect, Finding A — diagnosed and fixed above; the full-suite re-run lands in T4).
- The six stale surfaces verified verbatim (the table in Finding B) — grep-anchored line numbers from the live tree at `6d788d9e`.
- The standing-gate idiom verified in-tree: `test_no_dead_service_methods_p68.py`, `test_no_dead_contract_classes_p69.py`, `test_no_dead_settings_keys` (P70), `test_no_dead_migrations_p71.py`, `test_no_dead_test_runner_p79.py` — the p84 gate joins the class.
