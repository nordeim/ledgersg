# P275 (session 556) completion report — the two-way reconciliation model's BUILD side

**Status: COMPLETE.** The plan (`docs/REMEDIATION_PLAN_2026-12-20_P275.md`) executed in order A–E, TDD RED-first throughout; the standing gates green at the new measured counts.

## The register after P275

1. The z-mirror image rebuild — the OWNER's (no feedback received; a fresh initdb load lands v1.2.91 directly — the columns are ADD COLUMN IF NOT EXISTS, idempotent).
2. The Django 6.1 upgrade — skipped per the owner's instruction.
3. The evidence endpoint's WEB affordance — REGISTERED for the next wave (the backend seam + the API guide landed; the dialog's "add evidence" UI row follows).
4. The per-org applicability/cohort model + the InvoiceNow transaction-date basis — still REGISTERED (a tax-owner ruling).
5. The five-state evidence model + the lateness dimension — still REGISTERED.
6. The reconciliation adjustment-posting workflow; the retention/cascade design; the IRAS-exception policy beyond F7; the rolling-quarter turnover basis; the coverage-rebuild batching at SCALE (the query-shape slice landed in Wave B); the app-role pytest lane; the GitHub metadata rows — all still REGISTERED.

## The measured gates

pytest **4702** (4683 + 19; 0 failed 0 skipped) · vitest **1366** (165 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy tests-ratchet holds **3428** · schema **v1.2.91** · census **48/157** (the fresh scratch load verified) · e2e:full **86/86** (the 40th consecutive mobile-nav proof) · badge **6154**.

## The honest boundaries

- The checksum is a CACHE, never a rule: the field comparison remains the staleness authority (the fast path skips only when the stored digest matches AND the identity triple matches).
- The deletion policy removes source-linked rows at BUILD time only — the between-builds drift window keeps its disclosure role (the P268 family unchanged).
- The P274 health-check probe gap is closed this wave (the P274 z-summary row's claim of "the health check's v1.2.90 attribution-freeze probes" was not true at P274 — it is true now, at v1.2.91 + the content-identity probe).
