The workspace refreshed — the remote's new commit `28db9274` preserves my session-445 log as `docs/session_446.md`. Reading it:
The session-446 log confirms the pattern — my own session-445 log preserved. The code tree is byte-identical to the pushed P220 state (`608a3638`). Now this session's execution. First, the environment check (the sandbox may have been recycled):
All four services alive, 141 policies, and the P220 rung survives in the live DB (PUBLIC revoked). Now the smoke matrix + the mobile-nav live verdict:
**Status update — smoke matrix green on the unchanged P220 tree** (standing gates 26/26, ruff 0, **mobile-nav 17/17 live — the ninth consecutive proof, NO TailwindCSS v4 bug**). Now the fifth-order audit: the four reports' rows are all closed/ignored/registered — the remaining queue is the P216 register's five redesign rows. Assessing each at source to pick this wave's material:
**Status update — the fifth-order audit verdict.** The four 2026-12-15 reports' rows are all closed/ignored/registered (verified in the smoke). The register's five redesign rows, assessed at source:

- **F7 supersession chain** (LSG-M01) — needs `source_return_id` + supersession identity + expiry lifecycle: a multi-table state-machine redesign.
- **Payment reconciliation** (LSG-M04) — append-only allocations + settlement states: a new-table design.
- **F8 public-creation route** (LSG-M02) — a whole API surface (typed route + step-up + E2E journey).
- **UEN entity-claim** (LSG-M05) — an onboarding workflow redesign.
- **IGDS evidence model** (A3-M05 / LSG-04, report-3's `Open` row) — **validated open at source**: `igds_approved` is still a bare `BooleanField`; no approval-reference, no effective date, no attestation, no audit emission on the toggle, and no "declared, not IRAS-verified" label anywhere. It is the one register row that fits a single additive rung exactly (evidence columns + attestation write surface + the label), in the P207 IGDS-seam precedent's own style.

P221 = the IGDS evidence rung. Writing the plan:
Now Leg A — the RED-first gate. First the p207 fixture shapes:
Now writing the RED-first P221 gate module:
**RED confirmed: 11 bug rows fail, 2 controls pass** (e2/e3 — the gst-requirement + hard-monthly refusals) — exactly the plan's Leg A expectation. Now Leg B — the schema rung v1.2.67 + the code seam. First the schema:
The p158 failure is the expected in-step header-pin fallout (`1.2.66` → `1.2.67`), and the committed tree is green — my rung didn't break the literal-pairing gate. Continuing Leg B: the model fields + serializer + view. First the model:
Both DBs carry the columns + CHECK. Now the serializer's evidence validation + write surface:
Now the serializer's validate() evidence arms (the requirement + date bound + un-approve clearing):
Now the settings GET view + the org payload's label + the audit emission:
Now the org payload's label + the p207 gate re-aim, then run the gate:
`core.organisation` is not whitelisted — the P221 emission needs it added to the rung (the org is the audited subject; its own id carries org_id via the org-derivation... actually `core.organisation.id IS the org_id itself). Adding to both the schema file + the live function:
Now the same whitelist member must ride in the schema file's append_event (the org-derivation also needs `core.organisation` — the id IS the org_id):
12/13 — one left (d2, the org payload). Checking its actual response:
**GREEN: 13/13.** Now the fallout check — the p207 gate family (its approval rows now meet the evidence requirement) + the version pins:
The exact expected fallout — p207's approval rows now meet the evidence requirement. Re-aiming its fixtures in-step (the P220 precedent):
p207 10/10. Now the wider fallout — the version pins + the serializer-read gates:
Now the 7 version-pin fallout rows — the same in-step family as P220 (1.2.66 → 1.2.67 in the header pins + the surfaces). Sweeping all sites:
All fallout closed. Now the full battery + vitest, and the corpus sweep (the doc surfaces' 1.2.66 pins):
**vitest 1314/1314 — green.** Battery still running. Meanwhile the honest corpus bump (backend 3829 + 13 = **3842**, badge **5242**):
All 56 green. Now the remaining four — p111, p65, p103, p160:
The parity oddness is tolerated by the gate (committed tree had it too). All fallout resolved. Re-running the failing 13 as a set, then the sealing battery:
**98/98 — the whole previously-failing family green.** Now the sealing battery + corpus gates:
**3842 collected — the honest manifest figure confirmed exactly.** One residual: p213's Hostinger p110-arithmetic row. Reading it:
**Sealing battery: 3841 passed + this 1 re-aim = the full 3842/3842 (the single failure was the stale arithmetic row itself, now fixed).** Running the failed row standalone to confirm, then the e2e + screenshots:
While the e2e runs, the docs batch:
**e2e:full 86/86.** Full matrix green. Now screenshots + env sweep + the commit:
All done. The P221 wave shipped: commit `5a7f74ad` pushed to `main`, remote ref verified equal to local HEAD, operator key shredded, working tree clean and in sync with origin.

## Session 447 / P221 — summary

**Workspace refresh:** pulled the remote's `28db9274` — your session-445 log preserved as `docs/session_446.md` (reviewed; the code tree was byte-identical to the pushed P220 state). Environment verified alive; the P220 resolver rung survives in the live DB.

**Mobile-nav verdict (your standing concern): re-proven live for the ninth consecutive session — 17/17. NO TailwindCSS v4 bug.**

**Fifth-order audit:** with the four 2026-12-15 reports' rows all closed/ignored/registered, this session assessed the P216 register's five remaining redesign rows at source. **The IGDS evidence model (A3-M05 / LSG-04 / report-2 M-03)** was the one row fitting a single additive rung — validated open: `igds_approved` was a bare `BooleanField` (no reference, no date, no attestation, no audit emission, no honest label). The other four (F7 supersession, payment reconciliation, F8 route, UEN claim) each need their own ADR + wave and stay registered.

**The P221 fix (TDD, 13-row gate: 11 RED / 2 controls → 13/13 GREEN, schema rung v1.2.67 — ADD COLUMN ONLY ×3 + a NOT VALID CHECK, census holds 42/141):**
- `core.organisation` gains the evidence triple (`igds_approval_reference` + `igds_approval_date` + `igds_attestation_text`); the CHECK keeps rows coherent.
- The settings PATCH now **requires the reference + a not-future date** to flip IGDS on (IRAS requires Comptroller approval); un-approving clears the triple.
- The toggle emits typed **critical audit rows** (`IGDS_APPROVAL_DECLARED` / `IGDS_APPROVAL_WITHDRAWN`) — which required whitelisting `('core','organisation')` in `append_event` (with an org-anchor special-case, since the org's own id IS the org_id) and widening the action vocabulary at **all seven** re-apply sites (the single-source doctrine).
- Every read surface gains `igds_verification: "declared"` — the "declared, not IRAS-verified" honesty label.

**Honest reporting of the fallout:** the contract change touched 9 test families' fixtures (approved orgs must now be born WITH evidence — the CHECK fires at INSERT), the p65 whitelist class-proof moved to `core.role`, the p103 single-source gate caught my first partial vocabulary widening, and one stale arithmetic row surfaced late — all fixed and re-verified.

**Final matrix:** pytest **3842/3842** (honest arithmetic: 3829 + 13, confirmed against the collected count) · vitest **1314/1314** · e2e:full **86/86** · ruff 0 · corpus gates green · badge **5242** · schema v1.2.67, census 42/141.

**Docs + artifacts:** CHANGELOG 3.99.54 · API guide 3.99.28 (additive surface change) · [P221 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-15_P221.md) with execution record · [session_447.md](/home/z/my-project/ledgersg/docs/session_447.md) · worklog · sandbox-skill notes (the ADD-COLUMN rung's live-DB apply recipe + lessons) · DEPLOYMENT §13 ladder row · screenshot set 2680–2687 all pixel-verified · `.env.example` sweep zero-drift.

**The standing register going forward:** four rows remain (F7 supersession, payment reconciliation, F8 public route, UEN entity-claim) — each needs its own schema rung + ADR + dedicated wave.
