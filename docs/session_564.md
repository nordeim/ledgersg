# Session 564 — P279: the manual declaration's controlled supersession (2026-12-21)

## The inputs and the scoping pass

The owner's brief centred on session_562/563 (the P278 wave at dfc848e8 + the owner's session_563 re-upload of the P278 narrative). The environment survived intact (PG v1.2.92, Redis, venv). The re-audit found no new findings beyond the register; the register's most consequential product row — report 2's LSG26-H06 ("Manual coverage declarations have no controlled correction mechanism", Verified; the adjustment-posting workflow) — was taken as the wave. The plan: `docs/REMEDIATION_PLAN_2026-12-20_P279.md`.

## The waves (TDD, RED-first; 11 backend rows + a schema rung)

- **Wave A — the supersession state machine (rung v1.2.92 → v1.2.93):** gst.invoicenow_coverage_document gains declaration_status (ACTIVE|SUPERSEDED), the supersedes_declaration_id self-FK chain, and the supersession_reason/at/by columns; the P264 unique key narrows to ACTIVE rows (a partial unique INDEX — a partial unique cannot ride ALTER TABLE ADD CONSTRAINT, the unique-index form is Django's own UniqueConstraint(condition=) idiom); the manual-evidence guard's THIRD carve-out — the one-shot supersession flip (every other column frozen; the DELETE arm stays absolute — the chain never deletes). The lane: 6 rows (the flip, the one-shot rule, the frozen content, the partial unique, the absolute DELETE, the chain's queryability).
- **Wave B — the correction transaction:** supersede_declaration — the successor row (declare_document's OWN validation path, no second basis) + the audited terminal flip + the VOID audit row (AuditEventLog.emit — the old_data the original's identity, the new_data the reason + the successor) ATOMICALLY. The API route POST invoice-now-coverage/{id}/supersede/ (CanFileGST): the typed refusals (already_superseded 400, not_a_manual_declaration 400, supersession_reason_required 400, the cross-org 404); a failed successor validation rolls the whole correction back (no half-flip).
- **Wave C — the position reads:** the coverage position, the rebuild's existing-rows match, and the declare duplicate gate all filter declaration_status='ACTIVE' — only the effective successor counts; the chain survives for the five-year retention.

## The finds along the way

- A partial unique cannot ride ALTER TABLE ADD CONSTRAINT — the partial form is a unique INDEX.
- The same-transaction now() stability makes an identical re-flip a frozen no-op — the one-shot probe carries new intent (a different reason).
- A trigger RAISE maps to the generic Exception (the P264 house idiom pytest.raises(Exception, match=...)), not IntegrityError (the FK-violation class).
- The audit write path is AuditEventLog.emit (not append_event).
- pg_index's predicate column is indpred (not indexpred).
- The baseline run raced my concurrent model edit (35 failures of the columns-don't-exist class — the standing never-touch-while-the-suite-runs lesson; the P278 gate at 4732 is the true baseline).
- One settlement row (test_l3_a_reversed_journal_is_refused_at_link_time) flaked mid-run and passed standalone — the known concurrency-artifact class; the clean final run confirms 4743.

## The gates

pytest **4743** (4732 + 11; 0 failed 0 skipped) · vitest **holds 1377** (167 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds the 3428 pin (the +3 growth fixed at the source) · schema **v1.2.93** (the rung) · census HOLDS 48/157 (columns + a partial-unique index + a trigger-body swap move no table, no policy) · **e2e:full 86/86 (the 44th consecutive mobile-nav no-Tailwind-v4-bug proof)** · badge **6206**.

## The corpus re-pin

The manifest (backend 4743 · badge 6206 · the P279 note · session_564) · CHANGELOG 3.101.2 · AGENTS 3.101.2 + the count rows + Total Passing 6,206 · CLAUDE 2.186.0 · README badge + standing-gate + database row + the Test Suites intro + the expected-output comment · TESTING.md · the backend README (schema row v1.2.93) + BACKEND_STATUS · the PAD · the poster (13 surfaces) · both sandbox SKILLs · the hostinger SKILL · the docker runner's expect-lines (4743/1377/86) + the z-summary's P279 upstream row + session pointer · DEPLOYMENT's ladder v1.2.93 row · the API guide's P279 Addendum.
