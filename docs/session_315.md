Starting the P151 remediation cycle. First, refreshing the workspace and verifying current state.
`session_313.md` is the user's record of my P151 work — no new directive. This is **session 314 / P152** (canonical screenshots 1616-1623 + sprint 1624 per the formula). Starting the baselines + reading the register's findings (H-03/M-04/M-05/M-06):
All baselines exact (2650 / 1017 / 17-17 / translate — verdict #111: no TailwindCSS v4 bug). Writing the P152 plan:
The P152 plan is saved. Leg A RED — the Contact model + the existing PDPA test fixture pattern:
The fixture pattern is clear. Writing the Leg A RED suite:
RED proof (9/9). Checking one failure's shape (the fixture validity) before the GREEN:
The fixture is valid — the vocabulary is missing. Checking the URL pattern + the audit row's entity names, then writing the GREEN:
All the pieces are mapped. Writing the Leg A GREEN patch:
The table-name trap again (the P151 lesson). Checking:
The idempotence guard false-positives on insertions that begin with the anchor text. Verifying what actually landed:
The guard skipped four edits as false positives. Applying them directly:
The model field was also a false-positive skip (the guard matched the old anchor), and the schema rung from run 1 still carries the wrong table name. Checking + fixing both:
The audit whitelist keys on the real table (`invoicing.contact`). Checking the whitelist + fixing the emission:
The whitelist carries `('invoicing', 'contact')` — fixing my emission's pair:
The event_log's action CHECK needs the new vocabulary word — a constraint rider. Finding the CHECK:
Adding the vocabulary word as the rung's constraint rider + applying to both dev DBs:
Two test-shape issues (the stale object + the audit count). Checking whether `invoicing.contact` carries a DB audit trigger:
The P102 precedent counts by action. Fixing my two test shapes:
**Leg A GREEN (9/9).** The churn census:
The pin family. The succession bump + the ladder row:
The single-source gate — the word lists must all match. Checking which lists diverge:
The single-source doctrine — every list must carry the word. Syncing all five:
**The vocabulary gate 8/8.** The quality gates:
Ruff clean. Checking the +6 mypy errors in the new code:
The ratchet's green; the file's 190 are historical debt. Moving to the Leg A web half — the dialog's shape:
The pattern is clear. Writing the Leg A web RED suite:
RED proof (4/4). The GREEN — the hooks' existing shapes:
tsc clean. The suites:
The pre-filled source input doubles the typed text. Fixing the test (clear first):
**Leg A web GREEN (4/4).** Leg B — the two engines' shapes:
The shared boundary is clear. The TS rate map + the file layout:
Writing the Leg B fixture generator (the server as the authority) + running it:
Two fixture bugs (the discount ratio + the 4dp strings). Checking the TS discount semantics + the server's `money()`:
The exact contract is clear (the /100 discount + the 4dp forms). Fixing the generator:
The fixture is clean (the half-up probe: 2.475 → 2.48 ✓). Writing the two parity suites:
The lines pass (the parity holds). The two test-shape errors:
Two finds: the fixture landed outside the repo (the generator's path), and the totals test's override map pollutes all SR rows. Fixing both:
Pytest 13/13. The vitest totals failure's detail:
The arithmetic says the gst should match — printing the live values:
The gst matches; the subtotal's semantics differ (the BCRS base rides `bcrs_deposit_total`, not `subtotal` — the engine's contract). Fixing the test's expected:
**Leg B GREEN (14/14 + 13/13) — the parity gate is live.** The full rounds:
**All green: backend 2672 · vitest 1035 · mypy 692/823.** Restarting the backends + the e2e + rls_smoke:
The e2e runs. Writing the docs batch (the arithmetic by Python this time):
The e2e uses its per-run book — the capture can run in parallel. Checking the dialog's trigger first:
Cards, not rows — clicking the button directly:
1624 captured. The e2e's progress + the session record while it finishes:
The comma form again. Fixing:
**The corpus gate 4/4.** Waiting for the e2e:
**E2E:FULL 86/86** (exit 0). The canonical captures:
The session is complete — all commits pushed to `main` and the remote verified at `70ebbe7d`. Here is the final report.

## What this session (314 / P152) did

Your `71532b7d` commit carried `docs/session_313.md` (the record of my session-312/P151 work — no new directive), so this session followed the standing cycle. The baselines reproduced exactly (pytest 2650, vitest 1017, mobile-nav 17/17 — verdict #111: no TailwindCSS v4 bug, translate PASS), then the register's top two lanes ran as P152 — **H-03** (the DNC-check evidence) + **M-05** (the preview↔server parity batch). The schema rung **v1.2.41** (COLUMN-ONLY + a CONSTRAINT rider: the census unchanged at 39/129/34).

**1. Leg A — the DNC-check evidence (H-03):** `invoicing."contact".dnc_attestation` (JSONB) — the operator's statutory DNC-registry check made a system record (`{checked_at, source, ticket, checked_by}`). The REGISTRY channels (SMS, PHONE — the DNC Registry covers Singapore telephone numbers; **EMAIL is not registry-checkable** and keeps the consent + unsubscribe regime — the statutory-honest shape) require it FRESHLY (30 days) before the marketing clearance clears; the typed reasons gain `dnc_check_missing` / `dnc_check_stale`. The write path is the can_manage_org-gated `POST /invoicing/contacts/{id}/dnc-check/` with the `DNC_CHECK_RECORDED` audit row (the vocabulary rider — all five single-source action lists updated). The web: the data-subject dialog's attestation panel (the fresh/stale/missing chip, the receipt, the record form). 9 backend tests + 4 vitest.

**2. Leg B — the preview↔server parity batch (M-05):** the shared contract fixture `docs/parity_fixtures/gst_parity_p152.json` — 11 rows spanning the parity matrix (the half-up probe at the exact .xx5 boundary: 27.50 × 0.09 = 2.475 → 2.48, the BCRS deposit, the historical 8% override, the fractional-quantity and discount boundaries), the expecteds derived from the server's own engine — plus TWO suites reading the SAME file (the vitest preview batch + the pytest server batch, the constants pinned on both sides). The parity the discipline alone used to carry is now a gate.

**The live finds worth knowing:** the table-name law again (the Contact model's `db_table` is `invoicing."contact"`); the audit emission whitelist is (schema, table)-keyed; the action CHECK's single-source doctrine (a new word joins all five lists); the DB-level audit trigger's legitimate double-write (count by ACTION — the P102 pattern); the fixture generator first wrote outside the repo (the workspace-path trap); the rate-override map is per TAX-CODE not per line; the BCRS base rides `bcrs_deposit_total`; the discount is a percentage (`gross × pct / 100` at 4dp HALF_UP); the contacts page is a card grid; and the patch-script guard's false positive (never test `new in s` when the replacement begins with the matched anchor — four edits silently skipped until verified at the seams).

**Verification (all executed):** pytest **2672** · vitest **1035/1035** · tsc/eslint/ruff 0 · mypy ratchet OK (692/823) · e2e:full **86/86** (exit 0, first run) · rls_smoke **13/13** · the corpus gate 4/4 (manifest 2672/1035/86, badge **3793** — computed by Python, never hand-typed) · mobile-nav 17/17 + translate PASS. `.env.example` unchanged (no new config knobs).

**Deliverables:** the [P152 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P152.md), [session_314.md](/home/z/my-project/ledgersg/docs/session_314.md), the worklog entry, the API guide 3.85.0 + the P152 addendum (the dnc-check endpoint + the clearance's new fields + the parity recipe), CHANGELOG 3.85.0, both posters, the DEPLOYMENT §13 v1.2.41 ladder row, and the screenshots **1616-1623** (pixel-verified) + **1624** (the DNC attestation panel).

**Forward register (P153):** M-04 (the F7 assistance view) · M-06 (the breach-corpus gauge) · M-01 (the 128-bit recovery codes) · M-03 (the email-verification gate); the myTax integration ADR.

**Push:** via the SSH wrapper — `remote verified: refs/heads/main @ 70ebbe7d == local HEAD`; the key material shredded in both copies.
