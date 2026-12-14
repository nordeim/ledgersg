# Session 416 — the P208 filing-seam four-eyes wave (2026-12-14)

The owner's continuation session: the workspace refreshed from the
remote (`b2f05fe0` — the remote had advanced with session_415.md, the
prior continuation's own log), the environment survived intact (PG
17.12, Redis 7.2.5, the backend :8000 healthy, the web :3000 live,
the venv, the vitest/playwright configs, the mobile-nav fix at
`shell.tsx:290`). The four 2026-12-13 audit reports' remaining rows
were taken from the P207 §2 forward register, cross-validated at THIS
tree, and the remediation executed TDD-first — the full RED measured
**18 failed / 11 passed** across the four modules before any fix.

**The plan:** `docs/REMEDIATION_PLAN_2026-12-14_P208.md` (the §0a
source-validation ledger, every row measured at THIS tree).

**The wave's legs (all RED measured → GREEN):**

- **Leg A — R9-M2 (report 2's Medium, the P207 forward register's own
  named head): the four-eyes filing toggle.** The audit's live
  evidence: the same Owner moved a return COMPUTED → REVIEWED → FILED
  within one second (reviewer == filer, MFA disabled) — the P154
  segregation gate fires only at ≥2 filing-capable members, and the
  P150 grandfather window passes factor-less privileged actors for 14
  days. The fix, the audit's own named shape (b): the organisation
  policy key `require_four_eyes_filing` (body `{"enabled": true}`)
  riding the P157 registry (the validator, the registry row, the
  description, the CanManageOrg-gated PUT upsert, the member-readable
  list) — and `file_return`'s strict arm: knob ON, reviewer==filer
  REFUSES regardless of the member census (the typed
  `reviewer_filer_same`, the message naming the toggle's own remedy:
  add a second filing-capable member, or the org manager turns the
  policy off — the toggle IS the documented single-user fallback).
  Knob off/absent: the P154 count-based gate unchanged (zero
  regression, pinned). The docs half (c): the guide's step-up-on-filing
  claims now state the 14-day grandfather window next to the claim.
  The audit's part (a) — shortening the P150 window — deliberately NOT
  taken (the repo's documented onboarding tolerance; an owner policy
  decision). RED 9F/3P → GREEN 11/11.
- **Leg B — R9-M1's account-class half (report 2's Medium): the
  manual-journal control-account guard.** The audit's live repro: a
  MANUAL entry `DR 1010 / CR 2600 GST Output Tax` returned 201 — the
  GL GST liability moved with NO Box 6 movement (the silent
  GL-to-F5 reconciliation break). The schema's own `is_control` column
  comment ("Control accounts (AR, AP) receive postings only from
  sub-ledger documents, not manual journals") finally enforced at the
  API: `JournalService.create_entry` refuses MANUAL lines on
  `is_system OR is_control` accounts (the typed
  `system_control_account` naming the offending account + the
  sanctioned paths); the REVERSAL flow and every system posting word
  stay exempt. The fixture alignment: `test_accounts` now mirrors the
  real seed's flags (pre-P208 it stamped `is_system=True` on EVERY
  account — the divergence); the in-step corpus sweep moved ~20 test
  files' MANUAL-entry fixtures off the system accounts (every touched
  test's intent preserved — balance, locking, concurrency,
  pagination). RED 4F/2P → GREEN 6/6.
- **Leg C — R8-L2 (report 4's Low): the frequency-transition
  control.** The settings PATCH refuses a `gst_filing_frequency`
  change while live (DRAFT/COMPUTED/REVIEWED) returns exist — the
  typed field error names the live count + the controlled path (close
  or file the live returns first; the calendar regenerates). The
  caller's OWN frequency word alone fires the census — the P207 IGDS
  monthly FORCE bypasses by construction (the check runs before the
  force injection). RED 2F/3P → GREEN 5/5.
- **Leg D — F-06 (report 1's Low): the Box-13 variance gate + the
  BCRS deposit guard.** (a) The invoice-line serializer refuses an
  `is_bcrs_deposit` line on a REVENUE/OTHER_INCOME account (the
  repo's own Box-13 GL basis pair; the FK-code/char COALESCE) — the
  typed field error names the class + the deposits-liability remedy;
  (b) `file_return` refuses the FILED transition from COMPUTED when
  `box13_gl_variance != 0` — the typed `box13_variance_review_required`
  (the REVIEWED transition IS the attestation the compute's own
  warning always demanded; REVIEWED still files; zero-variance
  COMPUTED still files directly). RED 3F/5P → GREEN 7/7.

**The live cross-family catches:** (1) the p145 stale-computation
triplet's designed exit + the p156 filed-record immutability row both
filed straight from COMPUTED with a nonzero variance — the honest
in-step update inserts the REVIEWED attestation (the gate's own
doctrine), preserving each test's intent; (2) the corpus-wide fixture
flip's blast radius (~20 files) swept one family at a time with the
assertion literals re-aimed; (3) the rls_smoke's verify-email channel
re-found the survived :8001 daemon under the P207-suffixed log name —
the discovery list extended in-step; (4) the P207 corpus narrative
carried an off-by-one (3646/+31 vs the measured 3647/+32) — the P208
bump corrects both narrative surfaces in-step; (5) the baseline's own
honest note: `test_reminder_outbox_p186.py`'s partial-failure row
failed ONCE in the first matrix and passed in isolation AND in the
second full run — a non-reproducing state/order flake, documented.

**The final matrix:** pytest **3676/3676** (+29) · vitest **1312/1312**
(160 files) · e2e:full **86/86** (6.2m foreground — the mobile-nav
17/17, the standing TailwindCSS v4 verdict re-proven: no v4 bug at
this tree) · tsc 0 · eslint 0E/0W · ruff ×2 0 + the bare gate · mypy
ratchet 0/0 (product) + the tests pin **HOLDS at 3441** (the P208
modules fully typed — zero net drift) · rls_smoke **17/17 as
ledgersg_app** · the corpus-drift gate 4/4 · the env sweep zero-drift
(backend 38 keys) · the corpus badge 5045 → **5074**
(`scripts/bump_status_corpus_p208.py` — the ten surfaces + the P207
narrative off-by-one corrected in-step) · 9 screenshots (2330–2338,
session 416). The dev-posture family (the tunnel, the demo
credentials, DEBUG) stayed IGNORED per the owner's standing
instruction.

The forward register (P209 candidates): the envelope unification
family (F-08/R9-L1 — one `custom_exception_handler` envelope, its own
wave), F-09 (the out-of-band MFA notifications — SMTP credentials,
the owner's side), R9-L2 (the lock-cap operator unlock), R9-L6 (the
UEN checksum — conditional on ACRA), R9-L8 (the dashboard threshold
rename — an API rename touching the web client), F-11/F-12, R9-M2's
part (a) (the P150 window policy — the owner decision), the
demo-credential literals rider (the owner decision).
