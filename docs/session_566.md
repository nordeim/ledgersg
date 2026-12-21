# Session 566 — P280: the classification honesty + the correction seam's step-up (2026-12-21)

## The inputs and the scoping pass

The owner's brief centred on session_564/565 (the P279 wave at 768456d0 + the owner's session_565 re-upload of the P279 narrative). The environment survived intact (PG v1.2.93, Redis, venv). The re-audit found no new findings beyond the register; the wave took the register's strongest remaining product row — report 2's LSG26-M03 ("Supply classification still invents certainty for mixed or missing evidence") — plus the P279 register's own rider (the supersede route's step-up). The plan: `docs/REMEDIATION_PLAN_2026-12-20_P280.md`.

## The waves (TDD, RED-first; 15 backend rows + a schema rung)

- **Wave A — the review markers (rung v1.2.93 → v1.2.94):** the coverage supply_type column widens VARCHAR(16) → VARCHAR(24) and its CHECK admits MIXED_REVIEW_REQUIRED + UNKNOWN_REVIEW_REQUIRED; ck_coverage_gst_only_standard admits MIXED as a GST-carrying class. _supply_type restructured: the aggregate GST counts as the SR COMPONENT (never pre-empts the composition count); 2+ families → MIXED; absent evidence → UNKNOWN (never an invented ZERO_RATED); the pure families + the OVR identity quartet hold. The lane: 13 rows.
- **Wave B — the position reads:** the review rows read REVIEW_REQUIRED + count ONLY in the dedicated review_required bucket — excluded from the compliant/overdue denominators until the source evidence resolves (the rebuild re-classifies).
- **Wave C — the step-up rider:** supersede_declaration joins the deliberate statutory acts — require_step_up with the coverage_correction scope (registered in BOTH frozensets, the P218 equality gate); the typed MfaStepUpRequired 403 on a stale/absent/foreign-scope window; the correction lands on the fresh sid-bound window.

## The finds along the way

- The tax code's rate is a FRACTION (chk_rate_range 0..1 — my 9.0000 fixtures were percent); document_line's chk_total_consistency demands total = line + gst; tax_code_id is NOT NULL (the codeless-line branch is defensive-only — the a3b row rides a unit stub).
- supply_type was VARCHAR(16) — the markers are 21/23 chars (the column widening, a third rung step).
- The family flags initialised INSIDE `if lines:` — the hoisted family count hit UnboundLocalError for a line-less document (the P257 c3 row caught it); the flags initialise outside now.
- The step-up scope registry demands BOTH frozensets (the P218 equality gate) — "unregistered step-up scope: 'coverage_correction'" was the typed tell.
- The manual row's projected deadline collapses to the return's own filing date — a past-due return makes every no-evidence row read OVERDUE_NEVER_SUBMITTED (the honest fixture verdict, not PENDING).
- The position's status key is `submission_status` (not `status`).
- The doctrine re-aim: the P257 c4 pin asserted the ZERO_RATED fallback "never an invented label" — the audit's finding is that it WAS the invented label; the pin re-aims to UNKNOWN_REVIEW_REQUIRED.

## The gates

pytest **4758** (4743 + 15; 0 failed 0 skipped) · vitest **holds 1377** (167 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds the 3428 pin · schema **v1.2.94** · census HOLDS 48/157 (a column widening + two CHECK replacements are census-neutral) · **e2e:full 86/86 (6.6m — the 45th consecutive mobile-nav no-Tailwind-v4-bug proof)** · badge **6221**.

## The corpus re-pin

The manifest (backend 4758 · badge 6221 · the P280 note · session_566) · CHANGELOG 3.102.0 · AGENTS 3.102.0 + the count rows + Total Passing 6,221 · CLAUDE 2.187.0 · README badge + standing-gate + database row + the expected-output comment + the Test Suites intro · TESTING.md · the backend README (schema row v1.2.94) + BACKEND_STATUS · the PAD · the poster (13 surfaces) · both sandbox SKILLs (the target sentence + the wave label) · the hostinger SKILL · the docker runner's expect-lines (4758/1377/86) + the z-summary's P280 upstream row + session pointer · DEPLOYMENT's ladder v1.2.94 row · the API guide's P280 Addendum · 5 screenshots.
