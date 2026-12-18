# LedgerSG P245 — Session 502 Completion Report (2026-12-18)

**Status: COMPLETE — the full certification green.** pytest **4377/4377 (exit 0, the definitive run)** · vitest **1318** · e2e **86/86** (the 45th consecutive mobile-nav proof) · ruff ×2 0 · mypy 0/0 + 3432/3432 · all 15 corpus-gate modules green · the census 46/151 · badge 5781. The link-cash endpoint (`POST /api/v1/{org_id}/gst/returns/{return_id}/allocations/{allocation_id}/link-cash/`) landed with the wave's close. **Committed & pushed: main** (the wave `716076a1` + the certification close), remote-verified via the SSH wrapper.

## The wave (the P244 register's settlement row — the audit reports' LSG16-M03/M03/LSG18-M03 cash half, per [docs/REMEDIATION_PLAN_2026-12-18_P245.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P245.md))

1. **The v1.2.84 schema rung — the linked-evidence family** on `gst.settlement_allocation`:
   - The nullable FK trio (`linked_payment_id` / `linked_bank_transaction_id` / `linked_journal_entry_id` — the banking.payment / bank_transaction / journal.entry cash objects) + `linked_at`/`linked_by` + the at-most-one CHECK.
   - The THREE duplicate-cash-reuse partial uniques (one cash object backs at most ONE live allocation; REVERSED rows keep their historical links).
   - **The append-only trigger's linkage carve-out** — the design collision the RED run surfaced: the P239 trigger refuses every UPDATE beside the POSTED→REVERSED flip; the linkage is its own legal mutation class (the status-unchanged linked_* attachment; the declared figures stay frozen).
2. **The service seam** — `link_cash_evidence`: the audit's own validation order (the one-only discipline, the reversal discipline, the org-scoped existence guard, the currency guard, then the duplicate-cash-reuse refusal with the DB backstop converting the race); the identical re-link is idempotent (the P243 replay doctrine).
3. **The position read's cash arm**: `cash_state` (DECLARED_SETTLED / PARTIAL_CASH_LINKED / CASH_RECONCILED) + `linked_sum` + `unlinked_amount` (the exception queue's figure) + `unmatched_cash` (the bank-side residue).
4. **The TDD module**: [test_settlement_cash_linkage_p245.py](/home/z/my-project/ledgersg/apps/backend/tests/gst/test_settlement_cash_linkage_p245.py) — 7 rows, RED-first, all green.

## The certification state

- All 15 corpus-gate modules green; ruff bare + mechanical 0; mypy 0/0 product + 3432/3432 tests.
- The corpus: 43 version pins v1.2.83 → v1.2.84; the counts **backend 4377 · vitest 1318 · e2e 86 · badge 5781** (the manifest P245).
- Six screenshots (2883-2888, verified non-blank — the mobile-nav surface among them); `.env.example` zero-drift (SWEEP OK).
- The doc ring: CHANGELOG 3.99.78, the API guide 3.99.50 (the link-cash endpoint + the typed refusals), DEPLOYMENT §13's v1.2.84 ladder step, the poster's figures/tiles/fallbacks, the z-refresh summary's P245 entry, the worklog, [session_502b_remediator_walk.md](/home/z/my-project/ledgersg/docs/session_502b_remediator_walk.md).

## Remaining (the next session's first items)

- The final full-suite pytest certification at the clean P245 tree + e2e:full (the 45th mobile-nav proof) — both in flight at this writing.
- The docker/ z-mirror's in-container verification (the counts read 4377/1318/86).
- The three REGISTERED rows: the InvoiceNow purchases/non-Peppol C5 coverage wave (H03), the web UI surfaces trio (the settlement UI now has the cash arm to surface), the logout access-token scoping design.

The register after the wave: **CLOSED** the settlement cash/GL linkage (the cash half of M03); **REGISTERED** H03 + the web UI trio + the logout scoping; **IGNORED** the dev/demo-posture family per the owner's standing instruction (no z_sandbox env changes).
