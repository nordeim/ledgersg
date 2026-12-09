# LedgerSG — Remediation Report P82: The FX Posting-Basis Pass (the Foreign-Currency Trial Balance) + the Orphaned Rate Table's First Consumer

**Date executed:** 2026-12-03 (session 182) · **Base:** `ecdda274` (main)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-03_P82.md` · **Session log:** `docs/session_184.md`
**The finding:** audit report 2's **F-04 (MEDIUM, VERIFIED)** — the P81 deferred register's first item, re-verified at every seam this session before execution.

## 1. The verified seams (all four)

1. **Journal**: `JournalLine.objects.create` wrote no `currency/exchange_rate/base_debit/base_credit` (columns existed, default SGD/1/0/0).
2. **Document**: `post_invoice` posted TRANSACTION amounts; the `base_*` columns (document + line level) defaulted 0 and were never written.
3. **Rate table**: `core.exchange_rate` (full IRAS-rate-store DDL + model) had **zero service consumers** — orphaned infrastructure.
4. **Payment**: `fx_gain_loss=0.0000` hardcoded; the payment rate was never cross-checked against the invoice's booked rate.

## 2. The executed remediation (TDD RED-first, +14 tests, all GREEN)

- **T1 — `ExchangeRateService`** (`apps/core/services/exchange_rate_service.py`, 6 tests): the rate table's first consumer. SGD=1.0 by definition; the latest at-or-before row (the IRAS consistent-source doctrine); **fail-closed** — a missing rate raises a typed `ValidationError` naming the currency and date (never the silent 1.0); org-scoped; future rows never used.
- **T2 — the document seam** (4 tests): `post_invoice` resolves the rate at the document date, stamps the document's `exchange_rate` + `base_subtotal/base_total_gst/base_total_amount` + every line's `base_*`, threads currency+rate through all six posting-line shapes; the entry **balances in both dimensions** (sum(base_debit)==sum(base_credit), test-pinned).
- **T3 — the `create_entry` seam**: optional per-line `currency/exchange_rate` (absent → SGD/1.0 — every pre-P82 caller byte-compatible); `base_debit/base_credit = money(amount × rate)` (the P16/L1 HALF_UP discipline).
- **T4 — the payment seam** (4 tests): the realized difference lands in `fx_gain_loss` + posts to the seeded **7500 FX Gain / 8100 FX Loss** accounts (verified live in the seed chart; the test fixture chart was extended to mirror them). The AR leg settles at the invoice's BOOKED base; the cash leg at the payment rate. **Recognition runs only against POSTED documents** — an unposted document has no booked basis (the P48 suite's semantics preserved, 26/26 GREEN). Same-rate → 0; SGD×SGD → byte-identical inertness.
- **The bonus finding (found by the mypy ratchet, fixed at the root)**: the exception base's untyped constructors made every `raise LedgerSGException(...)` tree-wide an untyped call — typing three parameters eliminated the whole `no-untyped-call` class: **the ratchet shrank 819 → 631 (a 192-error tree-wide shrink)**.

## 3. The gate (post-change, every number executed)

pytest **1320P/0F/0S ×2** (1306 + 14) · vitest **795/795 ×2** (inertness — zero web source change) · tsc 0 · eslint 0 · ruff 0 (all touched files) · mypy **631/823 — the ratchet SHRANK by 192** · `build:server` green + the prod-CSP smoke 5/5 · **e2e:full 53/53** + the deterministic RESET OK (12 documents · 4 contact(s) · aged 1417.00) · the p47/p48/p53/p54/p55/p58/p62/p63 probes PASS · **mobile-nav 17/17 + the translate probe PASS — the NINETEENTH consecutive sprint, NO TailwindCSS v4 bug (re-proven POST-change)** · 8 screenshots (608-615) DOM-truth asserted + pixel-verified · npm audit 0 + `--omit=dev` 0 + pip-audit 0 · the `.env.example` sweep holds (the P82 entry).

## 4. The non-goal (documented honestly)

Period-end **revaluation** of open FX positions (unrealized gain/loss on unsettled AR/AP at period close) remains a roadmap item — a reporting feature requiring a revaluation-run model; this sprint closed the POSTING basis.
