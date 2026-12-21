# REMEDIATION PLAN — P279 (2026-12-21, session 564): the manual declaration's controlled supersession

> **The register's most consequential product row.** Report 2's
> **LSG26-H06** ("Manual coverage declarations have no controlled
> correction mechanism" — Verified route/trigger surface): the P264
> trigger refuses every UPDATE/DELETE on a manual row, and no
> supersede/reverse/withdraw route exists — so "a wrong date,
> counterparty, amount, channel or evidence reference remains
> permanently operative in the coverage position... Operators must
> leave a known incorrect statutory record, create a differently
> keyed duplicate, or use privileged database intervention — **none
> is an acceptable controlled accounting correction workflow**."
>
> The report's recommended fix: retain the immutable original
> evidence, add `supersedes_declaration_id`, a terminal
> REVERSED/SUPERSEDED state, reason/actor/timestamp, and an
> audit-critical correction transaction; position reads use only the
> effective successor while preserving the entire chain (the
> five-year evidence retention the P278 rung now enforces).

## §0 The inputs and the validation pass

| Input | Class | The validated disposition |
| --- | --- | --- |
| The P278 register (`docs/P278_session562_completion_report.md`, re-read in full) | Register | The z-mirror rebuild (the owner's, no feedback) and Django 6.1 (skipped per instruction) stay REGISTERED. The statutory turnover monitor (a tax-owner ruling), the cohort/transaction-date ruling, the stored mixed-supply classification, the IRAS-exception policy beyond F7, the ledger families' retention policy, the GitHub metadata rows, the measurement-backed bounded-batch row (0.31s at 1k — no proven need) stay REGISTERED. **The adjustment-posting workflow (the declaration supersession) — TAKEN (this wave).** |
| The 8 independent audit reports | Re-audit | Re-validated against the P278 tree: R2's LSG26-H06 → this wave's headline. The other reports' actionable findings remain remediated (the re-audit found no new findings beyond the register). |
| The P278 tree's own gates | Baseline | pytest 4732 / vitest 1377 / e2e 86 (the 43rd mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy 3428 / schema v1.2.92 / census 48/157 / badge 6195 — the baseline run re-measured before any change. |

## §1 The remediation waves (executed in this order)

### Wave A — the supersession state machine (schema rung v1.2.93, RED-first)

- **A1 (the RED lane):** `apps/backend/tests/peppol/test_declaration_supersession_p279.py` — the state-machine rows: (a1) the manual row's supersession flip moves ONLY the status/reason/at/by columns (the immutable evidence fields stay frozen — a re-point of any other column still refuses); (a2) the flip is ONE-SHOT (a second supersession update on a SUPERSEDED row refuses); (a3) the chain preserves (the original row survives, its content unchanged); (a4) the unique key is partial — only one ACTIVE row per (org, gst_return, direction, document_type, document_ref); a superseded row's key frees for the successor; (a5) the DELETE arm stays absolute (the chain never deletes — the P278 retention doctrine); (a6) the source-linked (non-manual) rows are unaffected (the build's own policy owns them).
- **A2 (the rung v1.2.93):** `gst.invoicenow_coverage_document` gains `declaration_status TEXT NOT NULL DEFAULT 'ACTIVE'` (CHECK `declaration_status IN ('ACTIVE','SUPERSEDED')`), `supersedes_declaration_id UUID` (self-FK — the successor points at the row it replaces), `supersession_reason TEXT NOT NULL` (nullable until the flip), `superseded_at TIMESTAMPTZ`, `superseded_by_id UUID` (app_user FK ON DELETE SET NULL). The P264 unique key becomes PARTIAL (`WHERE declaration_status = 'ACTIVE'` — only the effective rows hold the key; the superseded chain keeps its immutable identity). The guard trigger's THIRD carve-out: the one-shot supersession flip (`ACTIVE → SUPERSEDED` + the reason/at/by fill; every other column frozen — the same attach-once doctrine as the settlement linkage guard). Applied to both DBs + the schema file + the history stamp.

### Wave B — the correction transaction (the service + the API)

- **B1 (the RED lane, same module):** (b1) `supersede_manual_declaration` creates the successor row (the corrected values, `is_manual=True`, `supersedes_declaration_id` → the original) AND flips the original in ONE transaction; (b2) the audit row lands (the audit-critical correction: the action's old_data carries the original's key fields, the new_data the reason + the successor id); (b3) the typed refusals: superseding a SUPERSEDED row → 409 `already_superseded`; a non-manual row → 400 `not_a_manual_declaration`; a missing/empty reason → 400; a cross-org declaration → 404 (the tenant isolation); (b4) the successor's fields validate exactly as `declare_document`'s (the same validation path, no second basis).
- **B2 (the implementation):** the service method + the API route `POST invoice-now-coverage/{id}/supersede/` (the create/read workflow's own family — the correction is a new sibling, not an UPDATE: the immutable original stays, the successor carries the corrected content). The audit emission rides the same transaction (the un-audited correction is exactly the accountability gap).

### Wave C — the position reads (only the effective successor counts)

- **C1 (the lane + the fix):** the coverage position (the read paths + the rebuild's manual-preservation match + the reconciliation's expected-rows derivation) excludes `SUPERSEDED` rows — the report's "position reads must use only the effective successor while preserving the entire chain". The superseded row never counts toward the position, never blocks the successor's key, and never appears in the operator's exception queue — but stays queryable for the evidence chain (the five-year retention read side).

## §2 The P278 REGISTERED items — the re-validation ledger

| P278 REGISTERED item | This wave's disposition |
| --- | --- |
| The adjustment-posting workflow (the declaration supersession — R2's LSG26-H06) | **TAKEN — the wave's headline.** |
| The statutory turnover monitor; the cohort/transaction-date ruling; the stored mixed-supply classification; the IRAS-exception policy beyond F7; the ledger families' retention policy; the GitHub metadata rows | Still REGISTERED (the product/ruling rows). |
| The bounded-batch reconciliation (0.31s at 1k, measurement-backed) | Still REGISTERED (no proven need). |
| z-mirror; Django 6.1 | The owner's / skipped. |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The successor is a NEW row, never an UPDATE**: the immutable-original doctrine (the report's "retain immutable original evidence") demands the correction be a new sibling carrying `supersedes_declaration_id` — the original row only moves its terminal state (the same shape as the settlement family's `REVERSED` + `reverses_allocation_id` precedent).
2. **The partial unique key**: the existing (org, gst_return, direction, document_type, document_ref) unique constraint would refuse a same-ref correction (the successor collides with the original's key). The honest resolution: the unique key narrows to ACTIVE rows only — one effective declaration per key; the superseded chain keeps its identity without blocking the successor. This mirrors how the build's source-linked rows own their own lifecycle.
3. **SUPERSEDED (not REVERSED)**: the report names both; the coverage declaration is a correction of a CLAIM (not a journal posting to reverse), so SUPERSEDED is the honest terminal word; the settlement family keeps REVERSED for its own postings (no vocabulary collision — different tables).
4. **No MFA seam on this route (yet)**: the coverage declare family currently carries no step-up (the filing-seam endpoints own that gate); the supersede route joins its family's posture. The register keeps a note: if the owner wants the filing-MFA seam extended to coverage corrections, that is a one-line rider on the next wave.

## §4 The gates after (the wave's own acceptance)

pytest **4732 → ~4745** (the supersession lane's ~13 rows) · vitest **holds 1377** (no web change) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.92 → v1.2.93** (the rung) · census: the columns + the partial unique are constraint-level (no table/policy move — HOLDS 48/157) · e2e holds **86** · the corpus re-pin rides the measured counts.
