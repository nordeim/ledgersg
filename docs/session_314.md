# Session 314 — P152: The DNC-Check Evidence + the Preview↔Server Parity Batch

**Date:** 2026-12-09 · **Base:** `71532b7d` (the user's session-313 record; P151 landed at `5bcc37ee`)
**Inputs:** the P151 plan's §3 forward register (the top two lanes) + audit report 2; the user's standing cycle (no new directive)
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-09_P152.md`

## 1. What this session was

The standing cycle: refresh (the user's `71532b7d` carried `docs/session_313.md` — the record of my session-312/P151 work), baselines exact (pytest 2650, vitest 1017, mobile-nav 17/17 — verdict #111: no TailwindCSS v4 bug, translate PASS), then the register's top two lanes as P152 — **H-03** (the DNC-check evidence) + **M-05** (the preview↔server parity batch). The schema rung **v1.2.41** (COLUMN-ONLY + a CONSTRAINT rider: the census unchanged at 39/129/34).

## 2. The two legs (TDD RED-first)

- **Leg A — the DNC-check evidence (H-03):** `invoicing."contact".dnc_attestation` (JSONB) — the operator's statutory DNC-registry check made a system record (`{checked_at, source, ticket, checked_by}`); the REGISTRY channels (SMS, PHONE — the DNC Registry covers Singapore telephone numbers; EMAIL is not registry-checkable and keeps the consent + unsubscribe regime — the statutory-honest shape) require it FRESHLY (30 days) before the marketing clearance clears. The typed reasons gain `dnc_check_missing` / `dnc_check_stale`; the response carries `attestation_required` + the evidence block (`{source, ticket, checked_at, age_days}`). The write path: the can_manage_org-gated `POST /invoicing/contacts/{id}/dnc-check/` + the `DNC_CHECK_RECORDED` audit row (the vocabulary rider on the event_log's action CHECK — all five single-source lists updated). The web: the data-subject dialog's attestation panel (the fresh/stale/missing chip, the receipt with the ticket + the age, the record form with the source + ticket). The 9-test backend suite + the 4-test vitest suite.
- **Leg B — the preview↔server parity batch (M-05):** the shared contract fixture `docs/parity_fixtures/gst_parity_p152.json` (11 rows spanning the parity matrix — the half-up probe at the exact .xx5 boundary, the BCRS deposit, the historical 8% rate override, the fractional-quantity 4dp boundary, the 10%-discount boundary, the tiny-amount boundary; the expecteds derived ONCE from the server's own engine) + TWO suites reading the SAME file: the vitest batch (the preview engine over every row → the server's figures, numerically) + the pytest batch (the server reproduces every row + the document summary = the exact line sums + the constants pin: 27.50 × 0.09 = 2.475 → 2.48 HALF_UP). The parity the discipline alone used to carry is now a gate on both sides.

## 3. The live finds + the notes

- **The table-name law (the P151 lesson repeated):** the Contact model's `db_table` is schema-qualified (`invoicing."contact"` — not `core.contact`); the rung, the COMMENT, and the DB applies all needed the quoted form.
- **The emission whitelist is (schema, table)-keyed:** the audit emitter's `append_event` whitelist carries `('invoicing', 'contact')` — the entity pair must name the REAL table, not the app label.
- **The action CHECK's single-source doctrine:** the event_log's action vocabulary is pinned across FIVE lists in the schema file (the CREATE + the historical riders) — a new word must join ALL of them (the `test_all_action_check_lists_are_identical` gate), not just the newest rung.
- **The DB-level audit trigger double-writes (legitimately):** one `record_dnc_check` = the contact row's own UPDATE trail (the `trg_audit_contact` trigger) + the explicit `DNC_CHECK_RECORDED` row — the honest assertion counts BY ACTION (the P102 pattern), not the total.
- **The generator's workspace trap:** the fixture generator's first run wrote to `/home/z/my-project/docs/` (the workspace root) instead of the repo — the path must resolve through `ledgersg/`; both suites' paths then agreed (up-five from the web `__tests__`, parents[4] from the pytest suite).
- **The override map is per TAX-CODE, not per line:** `calculateFromLines`'s `rateOverrides` applies to every line of that code — the totals test uses the non-override rows only; and the BCRS base rides `bcrs_deposit_total` (never the subtotal) — the engine's own contract, mirrored in the test's expected.
- **The discount is a percentage:** the TS engine's exact arithmetic is `gross × pct / 100` at 4dp HALF_UP — the generator's first form (raw × pct) produced a negative base; the fixture's rows derive through the engine's exact expression.
- **The contacts page is a card grid (not a table):** the data-subject trigger is the card's `aria-label="Data subject settings for <name>"` button.
- **The idempotence guard's false positive:** a patch script's skip-if-present guard must not test `new in s` when the NEW text begins with the OLD anchor (insertions whose replacement starts with the matched text) — four edits silently skipped until verified at the seams.

## 4. The verification matrix

pytest **2672** (2650 + 9 the DNC suite + 13 the parity batch; ruff 0; mypy ratchet OK — 692/823) · vitest **1035/1035** (1017 + 4 the panel + 14 the parity batch) · tsc 0 · eslint 0 · e2e:full **86/86** · rls_smoke **13/13** (the restarted servers on the new code) · the corpus gate 4/4 (the manifest 2672/1035/86, badge **3793** — computed by Python, never hand-typed) · the mobile-nav 17/17 (verdict #111: NO TailwindCSS v4 bug) · translate PASS · the screenshots (session 314: the canonical 8 at **1616-1623** + the sprint's own surface **1624** the DNC attestation panel) · the API guide **3.85.0** + the P152 addendum (the dnc-check endpoint + the clearance's new fields + the parity fixture's recipe) · both posters · the CHANGELOG 3.85.0 · the DEPLOYMENT §13 v1.2.41 ladder row · `docs/session_314.md` + the worklog entry. `.env.example` unchanged (no new config knobs).

## 5. The forward register (P153 candidates)

The P152 plan's §3: **M-04** (the F7 assistance view) · **M-06** (the breach-corpus gauge) · **M-01** (the 128-bit recovery codes) · **M-03** (the email-verification gate on invitation claims); the myTax integration ADR (the H-02 medium-term evaluation).
