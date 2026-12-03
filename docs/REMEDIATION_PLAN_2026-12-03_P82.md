# LedgerSG — Remediation Plan P82: The Document FX Posting-Basis Pass (the Foreign-Currency Trial Balance) + the Orphaned Rate Table's First Consumer

**Date:** 2026-12-03 (session 182)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-03_P81.md` (executed at `92691f60`, CI GREEN; the user's `ecdda274` added session_183 — the P81 transcript)
**Inputs validated this session:** the P81 deferred register's first item — audit report 2's **F-04 (MEDIUM, VERIFIED)**: *"Foreign-currency documents post unconverted"* — re-verified against the source at every seam this session (the evidence below).

## 1. The finding (verified in source, every seam)

**The trial balance mixes currencies today.** A USD invoice posted in an SGD org lands its USD amounts directly into `journal.line.debit/credit` — the ledger sums SGD and USD as if they were one currency, and every report built on the ledger (TB / P&L / BS) inherits the corruption.

The verified seams:

1. **The journal seam** (`journal_service.py::create_entry` → `JournalLine.objects.create` at line 319): the line dicts carry `account_id/debit/credit/description` ONLY — no `currency`, no `exchange_rate`, no `base_*`. The DB columns exist (`journal.line`: `currency`, `exchange_rate`, `base_debit`, `base_credit` — schema lines 860-890, all `NOT NULL DEFAULT`), but nothing writes them.
2. **The document seam** (`post_invoice` at line 373): the posting lines aggregate `line.line_amount` / `invoice.total_incl` in the document's transaction currency — `invoicing.document` HAS `currency` + `exchange_rate` + `base_subtotal/base_total_gst/base_total_amount` columns (schema lines 1000-1035, `DEFAULT 0`, never written by the posting path); `invoicing.document_line` likewise has `base_line_amount/base_gst_amount/base_total_amount` (`DEFAULT 0`, never written).
3. **The rate table** (`core.exchange_rate`, schema §452 + the `ExchangeRate` model): fully built — `UNIQUE(org_id, currency_code, rate_date)`, the documented IRAS semantics (`1 foreign unit = X SGD`, "consistent rate source per invoice date") — and **ZERO service consumers** (the only references are the model + its `__init__` export; the audit's "no table lookup" verified: payments take a user-supplied rate, documents never resolve one).
4. **The payment seam** (`payment_service.py::create_received/make`): computes `base_amount = amount * exchange_rate` correctly (P16/L1's HALF_UP fix) but hardcodes `fx_gain_loss=0.0000` — a USD payment against a USD invoice posts its legs at the payment-date rate with no realized gain/loss recognition and no cross-check against the invoice-date rate.

**The COA verification (live, this session):** the seeded chart already carries the full FX vocabulary — `7500 Foreign Exchange Gain`, `8100 Foreign Exchange Loss`, plus `1210 Accounts Receivable — Foreign` and `2110 Accounts Payable — Foreign` — so the recognition legs post to REAL seeded accounts (no new accounts, no COA change; the plan resolves 7500/8100 by code, org-scoped).

**The masking (why 1306 tests are green):** every substrate document is SGD (`currency='SGD'`, `exchange_rate=1.0`), so `base = transaction` and the gap is invisible — the exact shape the audit's "ISO-4217 validation + Peppol currency threading make non-SGD documents first-class" describes: the API accepts a USD document, the Peppol payload threads its currency, and the ledger silently mixes currencies.

## 2. The fix (TDD, RED-first) — the posting basis made real

**The design (the schema's own documented intent — `base_*` = "for reporting", SGD is the platform base):**

1. **A rate-resolution service** (`apps/core/services/exchange_rate_service.py`): `resolve_rate(org_id, currency_code, rate_date)` — SGD → 1.0 by definition; foreign → the latest `core.exchange_rate` row at-or-before the date (`rate_date DESC` — the IRAS "consistent source" doctrine), typed `ValidationError` when no rate exists (fail-closed: a foreign document MUST NOT post at a silent 1.0).
2. **The document path**: `post_invoice` resolves the rate once (the document date), stamps `document.exchange_rate` + the `base_*` totals, stamps each line's `base_line_amount/base_gst_amount/base_total_amount`, and posts the journal lines with `currency` + `exchange_rate` + `base_debit/base_credit = amount × rate` (HALF_UP, the P16/L1 money discipline).
3. **The create_entry seam**: accepts optional `currency`/`exchange_rate` per line (backwards-compatible: absent → SGD/1.0, the existing callers' shape) and writes the base columns.
4. **The payment path**: `create_received`/`make` keep the user-supplied rate (the bank's actual rate — the correct source for the cash leg) but cross-check the document rate at allocation time: the AR leg settles at the INVOICE's rate, the cash leg at the payment rate — the difference lands in `fx_gain_loss` + posts to the FX gain/loss account (the schema's own `coa` seeds it — verified below) when the allocation posts.
5. **The fail-closed gate**: a foreign-currency document with no resolvable rate raises a typed 400 (never a silent 1.0); the serializer surfaces it as a field error on `exchange_rate`.

**What this plan deliberately does NOT do** (the honest scope): period-end revaluation of open FX positions (unrealized gain/loss on unsettled AR/AP at period close) — that is a P84-scale reporting feature requiring a revaluation-run model; this sprint closes the POSTING basis (every posted line carries a truthful base value + rates are resolved, not assumed).

## 3. The TDD contract

- **T1 — rate resolution (6 tests):** RED — `resolve_rate` does not exist. GREEN — SGD→1.0; exact-date hit; at-or-before fallback; no-rate → typed ValidationError (not a silent 1.0); the service is the rate table's first consumer; org-scoped (RLS).
- **T2 — the document posting basis (5 tests):** RED — a USD invoice's journal lines carry no currency/base columns and `document.base_*` stay 0. GREEN — the rate resolved at the document date; `document.exchange_rate` stamped; `base_*` totals = transaction × rate; every journal line carries `currency/exchange_rate/base_debit/base_credit`; the entry BALANCES in base currency too (sum(base_debit) == sum(base_credit) — the double-entry invariant, now in both dimensions).
- **T3 — the create_entry seam (3 tests):** optional per-line currency/rate threaded; absent → SGD/1.0 (the 1306 existing callers' shape, byte-compatible); the base columns written.
- **T4 — the payment FX recognition (4 tests):** RED — `fx_gain_loss` is always 0. GREEN — an allocation of a USD payment against a USD invoice at a different payment-date rate recognizes the realized difference into `fx_gain_loss` and posts the FX-gain/loss leg; same-rate → 0 (unchanged); SGD×SGD → untouched (the 1306-baseline inertness).
- **T5 — the fail-closed gate (2 tests):** a foreign document with no rate row → typed 400 naming the currency and date; the error never mentions a 1.0 fallback.

## 4. The gate (post-change)

pytest **(1306 + ~20)P/0F/0S × 2** · vitest **795/795 × 2** (inertness — zero web source change expected) · tsc/eslint 0 · mypy (the ratchet may move — the new service is typed; hold or shrink) · build:server + the prod-CSP smoke 5/5 · **e2e:full 53/53** (the substrate is SGD — the FX path is unit-tested, not substrate-visible) · the CI shape · rls_smoke 13/13 · **mobile-nav 17/17 + the translate probe (the NINETEENTH consecutive sprint — re-proven POST-change)** · the probes (p47/p48/p53/p54/p55/p58/p62/p63/p72f3) · npm audit 0 + pip-audit 0 · the `.env.example` sweep · the docs batch (P82 headers + the API guide's FX section + the .env.example note) · the screenshots (608-615) · the posters aligned.

## 5. The deliverables

This plan · the P82 report · the session-184 log · the worklog entry · the rate-resolution service + the document/journal/payment threading (all TDD RED-first) · the docs batch · the screenshots + the capture/verify scripts · the commit + the SSH-wrapper push + the after-push CI verification.
