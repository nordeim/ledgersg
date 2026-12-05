# LedgerSG Remediation Plan P98 — The Golden-Test Batch (M-02: the Fiscal-Close Contract Published + the Full-FY Golden Test · M-04: the Two-Currency FX-to-GL Golden Test) + the Lint-Mechanical RED at HEAD (T0)

**Date:** 2026-12-06 (session 216/217)
**Inputs:** the two independent audit reports (`..._1.md`, `..._2.md` — re-validated in code this session) + the P97 report's forward register (§4)
**Prior:** P97 (`0674bcbd` + `b7be7cda`, pushed; the AP-secret envelope, the URL allow-list, the CSV dedupe, the CSP flip)
**Doctrine:** every finding re-verified in code BEFORE this plan was written; every fix lands RED-first; the SQL-First architecture (schema v1.2.7 carries forward — no schema change this sprint); `skills/` excluded from every gate.

## 0. The environment + the baseline (re-verified this session)

The full-wipe rebuild (PG 17 via the idempotent `docs/setup_pg_z.sh`, both dev databases +
schema [31 tables / 103 policies — the documented state], Redis 7.2.5 built from source,
the backend venv, web node_modules + the matching chromium-1208, both dev servers via
`scripts/daemonize.py`, the canonical demo substrate). **Baseline BEFORE any change:**
pytest **1511P/0F/0S** · vitest **845/845 (101 files)** · mobile-nav **17/17** · the
translate probe **PASS** · env sweep **zero drift** · mypy ratchet **595/823** — every
number the P97 report recorded, reproduced on the fresh host.

## 1. The audit validation (every register item, in code, TODAY)

**Closed by P95/P96/P97 and re-verified in code this session (no action):**
A01/A02 (the F5 SGD base aggregation + the RC Box-1/Box-6 contract), A03 (the PINT-SG
identity repair), A04 (the membership-based tenant-root RLS), A05 (the least-privilege
stack + the superuser boot guard), A06/A07 (the 6-dp FX rate + the FX PDF + the 6990
rounding line), A08 (the full journal-header immutability), A09 (the actor-hierarchy
guards), A10/H-01 (the `resolve_rate` seam), A12 (the `gst_dereg_date` column), A13 (the
membership audit trail), A15/H-02 (the AP-secret envelope + the egress allow-list —
`common/ap_crypto.py` read this session), A16 (the PDF per-line rate), A17 (the EXACT
balance), A20 (the CSP enforcing flip), H-03's caps + the P97 dedupe (`duplicates[]` in the
envelope), M-01/L-01/L-02/L-05 (the settings/image/CORS/rate-limit hygiene), M-05 (the
sequence concurrency proof).

**Open (validated in code TODAY, the P98 scope):**

- **T0 — the lint-mechanical RED at HEAD.** `make lint-mechanical` (the repo's own
  gate) reports **1 I001** at `apps/peppol/models.py:8` — `git log -L` proves the
  un-sorted `from typing import Any` line arrived with the P97 semantic commit
  (`0674bcbd`). The P97 report's "lint-mechanical 0" claim does NOT reproduce on a
  fresh clone (the format sweep at `b0314e10` runs `ruff format`, which never sorts
  imports — the sweep's own blind spot). A one-line mechanical fix, its own commit,
  the gate re-run green is the proof.
- **T1 — M-02 (report 2) / "close postings" — CONFIRMED as the flag-flip contract,
  UNPUBLISHED and unproven.** `FiscalYearCloseView` (`apps/core/views/fiscal.py:74-108`)
  flips `is_closed/closed_at/closed_by` and posts NOTHING — no retained-earnings
  journal, no P&L reset (and `FiscalPeriodCloseView` likewise flips `is_open`). The
  audit's own fix: "publish the close contract + full-FY golden test." The contract as
  built: closing is a HARD LOCK, not an accounting event — the books carry their
  balances forward; the balances are recomputed per date-window, so the year boundary
  needs no reset entry. The remediation publishes that contract (the plan + the test
  docstring + the view docstring line) and pins it with a golden test.
- **T2 — M-04 (report 2) / "FX-to-GL" — CONFIRMED as computed-and-posted but
  UNPINNED at book level.** `_post_fx_recognition` (`payment_service.py:1068-1162`)
  posts the realized difference to the seeded 7500/8100 FX accounts, and the P82
  suite pins the entry construction (`tests/banking/test_payment_fx_p82.py`) — but no
  golden test ties the WHOLE book: the FX account's GL balance, the AR control
  netting to zero, the cash account carrying the settled base, and the trial balance
  tying with the P&L impact visible. The audit's own fix: "pin with a two-currency
  golden test."

**Registered forward (validated, deliberately not executed):** A11 (F5 Boxes 16–21 —
the schema stops at `box15`, re-verified today), A14 (account security), A18 (the
number-at-approval move — `_get_next_document_number` still runs at draft creation,
re-verified today), M-03 (PDPA), M-06/M-07/M-08, L-04, F-13, the SECURITY DEFINER read
functions, the live Docker build-and-boot proof (still no daemon in this sandbox —
the P93/P94/P95 static gates + the health self-test remain the ceiling).

## 2. The plan (TDD, RED-first)

### T0 — the lint-mechanical fix (FIRST, its own commit)

`ruff check --fix` on the single file (import sort), `make lint-mechanical` re-run
**1 → 0** tree-wide, the full suite re-run green proving behavior-neutrality. Its OWN
commit before any semantic work (the P96 register's own rule).

### T1 — M-02: the fiscal-close contract (the publish + the golden test)

**RED tests (`tests/invariants/test_fiscal_close_contract_p98.py`):**

1. The close posts NO journal: entry count + journal line count are IDENTICAL
   before/after a year close (the flag-flip contract, now pinned — any future
   retained-earnings posting must change this test deliberately, not silently).
2. The full-FY carry-forward: account balances computed across the year boundary are
   unchanged by the close (the books carry; the balances are date-window queries).
3. The lock: journal creation dated inside a CLOSED year's periods is refused (the
   `_get_open_period` seam — `is_open=True` filter — proven at the service level).
4. The precondition: closing a year with open periods is a 400 naming them
   (P8/S-1, pinned).
5. The reopen guard: a closed year's period cannot be reopened (`FiscalPeriodOpenView`
   refuses — P10/M-8, pinned).

**GREEN = the contract published**: the docstrings + this plan + the report state it;
no production change expected (any RED that is a real defect becomes its own fix).

### T2 — M-04: the two-currency FX-to-GL golden test

**RED tests (`tests/invariants/test_fx_gl_golden_p98.py`):**

1. The golden story: a USD invoice approved at rate X (booked base stamped), a
   payment received at rate Y ≠ X → `payment.fx_gain_loss` = the realized difference,
   the FX account (7500 gain / 8100 loss) GL BALANCE equals the difference exactly,
   the AR control account nets to zero on the settled document, the bank account
   carries the settled base.
2. The trial balance ties: Σ debits == Σ credits over the whole book with the FX
   recognition entries in (the invariant holds WITH the P&L impact present).
3. The two-sided story: the gain case AND the loss case (Y < X → 8100 debit), the
   RECEIVED twin AND the MADE twin, and the void reversal netting the book back.

**The RED run revealed THREE real defects (the golden test doing exactly what the
audit commissioned it for):**

- **The recognition entry's "balancing leg" lands on the FX ACCOUNT itself**
  (`Dr 7500 5 / Cr 7500 5` — the P&L impact nets to zero, AR left carrying the
  -5 credit). The intended design (the docstring's own words: "the AR/AP leg at
  the document's BOOKED base") never got built — `booked_base` is received and
  never read. GREEN: the balancing leg goes to the AR/AP CONTROL account (Dr AR
  for a gain; Cr AR for a loss; the AP mirror for MADE), the FX leg stays on
  7500/8100, and the control account nets to zero.
- **`create_made` recognizes NOTHING** — `_initial_fx_recognition` is never
  called on the MADE path (`fx_gain_loss` hardcoded 0.0000). GREEN: the same
  recognition block as `create_received`, the AP twin.
- **The trial-balance and account-balance reads sum the TRANSACTION-currency
  columns** (`l.debit/l.credit`) — the schema's own §"Amounts in BASE currency
  (SGD) — for reporting" comment (`base_debit/base_credit`) is ignored, so an
  FX book's trial balance mixes USD and SGD amounts while the report is labelled
  in the org's base currency. GREEN: `JournalService.get_trial_balance`,
  `AccountService.get_trial_balance`, and `AccountService.get_account_balance`
  read the base columns (SGD-only books are byte-identical: rate 1 ⇒
  base == transaction for every line — the demo substrate, the e2e book, and
  every existing SGD test are inert).

**GREEN = the three fixes above + the pinning** (the golden story asserted at
the GL/account-balance level — the audit's missing proof — held only after the
recognition entry, the MADE twin, and the base-column reads were corrected).

## 3. The verification gate (POST-change, the full table)

pytest (full suite, ×2 — the corpus manifest moves 1511 → 1511+N) · vitest 845 ·
`ruff check .` 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy
ratchet 595 FLAT · env sweep zero drift · mobile-nav 17/17 + translate · rls_smoke
13/13 as `ledgersg_app` · e2e:full 63/63 · the corpus manifest move + the six
surfaces · screenshots (the session block, pixel-verified) · the vitest/playwright
config alignment re-verified (no config change expected — P98 is backend-test-only).

## 4. The standing briefs

Docker: the P95 least-privilege stack stands; this sprint ADDS the orchestrator's
agent ergonomics pass (the `seed`/`manage` subcommands + the api healthcheck + the
both-databases health assertion + the 02-test-db.sh env-driven name) — static gates
re-run, the live build-and-boot proof stays registered (no daemon here). Docs: the
P98 report + session_216 + worklog + the README/AGENTS/CLAUDE Docker-alternative
sections + the DEPLOYMENT.md fresh-host guide + the API guide alignment + the posters
+ the dev-sandbox skill update. `.env.example`: zero new keys expected (test-only).
