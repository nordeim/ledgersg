# LedgerSG Remediation Report P98: The Golden-Test Batch (M-02: the Fiscal-Close Contract Published + the Full-FY Golden Test · M-04: the Two-Currency FX-to-GL Golden Book) + the Lint-Mechanical RED at HEAD (T0) + the Docker Agent Ergonomics

**Date:** 2026-12-06 (session 216/217)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P98.md` (validated against the codebase before execution — every finding re-verified in code, TDD RED-first)
**Prior:** the P97 report (`docs/REMEDIATION_2026-12-05_P97_REPORT.md`, executed at `0674bcbd`, pushed; the AP-secret envelope + the URL allow-list + the CSV dedupe + the CSP flip)

## 0. The environment + the baseline

The full-wipe rebuild (PG 17 via the idempotent `docs/setup_pg_z.sh`, both dev databases
+ the SQL-First schema [31 tables / 103 policies — the documented state], Redis 7.2.5
built from source, the backend venv, the web node_modules + the matching chromium-1208,
both dev servers via `scripts/daemonize.py`, the canonical demo substrate).
**Baseline before any change:** pytest **1511P/0F/0S** · vitest **845/845 (101 files)** ·
mobile-nav **17/17** · the translate probe **PASS** · env sweep **zero drift** · mypy
ratchet **595/823** — every number the P97 report recorded, reproduced on the fresh host.

## 1. The audit validation (the register items, in code)

**One BASELINE DEVIATION discovered and fixed (T0):** `make lint-mechanical` — the repo's
own gate — reported **1 I001** at HEAD (`apps/peppol/models.py:8`; `git log -L` proves the
un-sorted import arrived with the P97 semantic commit `0674bcbd`). The P97 report's
"lint-mechanical 0" claim did NOT reproduce on the fresh clone: the format sweep
(`b0314e10`) runs `ruff format`, which never sorts imports. Fixed mechanically (own commit
`0176a5fb`), the gate re-run green the proof, the full suite re-run green (1511) proving
behavior-neutrality.

**The register's M-02/M-04 batch — CONFIRMED and executed (T1/T2):**

- **M-02 (the close contract) — CONFIRMED as the flag-flip, UNPUBLISHED and unproven.**
  `FiscalYearCloseView` flips `is_closed/closed_at/closed_by` and posts NOTHING.
  Remediation per the audit's own fix: publish the contract + pin it (5 tests).
- **M-04 (the FX-to-GL posting) — the audit's "untraced" concern was a REAL defect
  cluster.** The golden test's RED run exposed THREE production defects (§2).

**REGISTERED forward (validated, deliberately not executed):** A11 (F5 Boxes 16–21 — the
schema stops at `box15`, re-verified), A14 (account security), A18 (the
number-at-approval move — `_get_next_document_number` still runs at draft creation,
re-verified), M-03 (PDPA), M-06/M-07/M-08, L-04, F-13, the SECURITY DEFINER read
functions, the live Docker build-and-boot proof (still no daemon in this sandbox).

## 2. The remediation (TDD RED-first — the golden batch)

1. **T0 — the lint-mechanical opener** (own commit `0176a5fb`): the I001 fix, the gate
   1 → 0, the suite re-run green.
2. **T1 — M-02 (`tests/invariants/test_fiscal_close_contract_p98.py`, 5 tests):** the
   published close contract pinned — close posts NO journal (entry/line counts identical
   across the close; any future retained-earnings posting must change the test
   DELIBERATELY); the books carry forward (the trial balance identical across the
   boundary, the uncached proof); the lock refuses entries in the closed year; the
   closed-year period cannot be reopened; the close precondition names the open periods.
3. **T2 — M-04 (`tests/invariants/test_fx_gl_golden_p98.py`, 4 tests):** the two-currency
   golden book — the AR/AP control nets to ZERO after settlement, 7500/8100 carry
   exactly the realized difference, the bank carries the settled base, the whole trial
   balance ties in BASE currency, the void reversal nets the book back. **The RED run
   exposed THREE real defects, all fixed:**
   - **The recognition entry's "balancing leg" landed on the FX ACCOUNT itself**
     (`Dr 7500 x / Cr 7500 x` — the P&L impact netted to zero; AR left carrying the
     residual as a phantom credit). The leg now restores the AR/AP CONTROL account
     (`_recognition_control_account`: AR for RECEIVED, AP for MADE — mirroring the
     payment entry's own resolution); `booked_base` is finally read (the control leg's
     description).
   - **`create_made` recognized NOTHING** — `fx_gain_loss` hardcoded `0.0000`, the
     recognizer never called. The MADE twin now recognizes with the inverted sign
     (`fx_gain_loss = booked_base − payment_base`: paying more base than booked is a
     LOSS).
   - **The trial-balance and account-balance reads summed the TRANSACTION-currency
     columns** (`l.debit/l.credit`) while the schema's own contract says
     `base_debit/base_credit` are "Amounts in BASE currency (SGD) — for reporting" — an
     FX book's trial balance mixed USD with SGD amounts while the report was labelled in
     the org's base currency. `JournalService.get_trial_balance`,
     `AccountService.get_trial_balance`, and `AccountService.get_account_balance` now
     read the base columns (SGD-only books are byte-identical: rate 1 ⇒ base ==
     transaction per line — the demo substrate, the e2e book, and every existing SGD
     test are inert; the full suite re-run green is the proof).
4. **The Docker agent-ergonomics batch (own commit `1cbfbfe5`):** the orchestrator's
   `seed` + `manage` subcommands (the turnkey `up && seed && smoke` agent path — the
   canonical demo substrate bootstrapped through the published API port, no host-side
   venv), the api service's OWN compose healthcheck (`up --wait` now gates on the serving
   process answering `/api/v1/health/`), beat's redis dependency, the env-driven
   `POSTGRES_TEST_DB`, and the health check's BOTH-DATABASES probe (both dev databases
   carry the 31 SQL-First domain objects, asserted inside the db container) — pinned by
   the NEW standing gate `tests/security/test_docker_backend_stack_p98.py` (6 tests,
   static — still no daemon in this sandbox).

## 3. The gate (POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest | **1526P/0F/0S ×2** (1511 + 9 golden-batch + 6 Docker-gate) |
| vitest | **845/845 (101 files)** |
| e2e:full | **63/63** |
| `ruff check .` | **0 tree-wide** |
| `make lint-mechanical` | **0** (1 → 0 at T0 — the opener's own proof) |
| `make format-check` | **0** |
| mypy ratchet | **595/823, measured FLAT** (the +1 the new helper introduced — the missing return annotation — fixed in-sprint) |
| env sweep | **zero drift** |
| mobile-nav | **17/17** + translate — the THIRTY-SIXTH consecutive sprint, **no TailwindCSS v4 bug** |
| rls_smoke | **13/13 as `ledgersg_app`** |
| build:server + prod-csp-smoke | green + **5/5** |
| corpus-truth | the manifest moved: backend **1511 → 1526**, badge **2419 → 2434**; the six surfaces in the same batch |
| screenshots | **832-839** pixel-verified (the standing surfaces on the reset canonical substrate) |

## 4. The honest notes

- No schema change this sprint (v1.2.7 carries forward — the golden batch and the Docker
  pass are Python/config/tests).
- The vitest + playwright configs were verified aligned and green as-is (the P98 sprint is
  backend-only; no config change was warranted — modifying a green, ratcheted config
  without cause would violate the no-speculative-scaffolding convention).
- The `.env.example` files carry zero new keys this sprint (the sweep gate re-run
  zero-drift); they were re-verified against every `config()` read in the tree.
- The live Docker build-and-boot proof remains registered (no daemon in this sandbox);
  the four static stack gates (P93/P94/P95/P98) + the health self-test remain the
  ceiling here.
- **The M-04 defect class is the sprint's honest headline**: the audit's "computed but
  GL posting untraced" was precisely right — the P82 suite pinned the entry's
  construction while the P&L impact silently netted to zero. The golden book is the
  proof class the audits asked for, and it found what the entry-level tests could not.
