# REMEDIATION PLAN — P239 — 2026-12-17 (session 492)

## The register's next row executed: M05-deeper — the settlement allocation ledger (the owner's instruction: "proceed with the next items in your last remediation plan as your next wave")

The head: `6590edba` (the owner-side commit of the
session_490.md narrative; my own P238 compute wave sits at
`3b62cb19`). The review set (the core docs + session_487 through
490 + the P236/P237/P238 plans + CHANGELOG + worklog) re-validated
against the codebase — every documented status row confirmed (badge
5584, AGENTS 3.99.71, CLAUDE 2.158.0, PAD 3.99.71, census 42/141,
schema v1.2.77, orchestrator v2.16.0, the manifest pins backend
4182 / web_unit 1316 / badge_total 5584). The environment came back
alive after the recycle (PG 17 rootless accepting on 5432, Redis on
:6379, the `:8000` backend `/health/` 200, the `:3000` web pair, the
`:8001` ledgersg_app RLS server `/health/` 200 — all running the
P238 tree). **The last wave validated BEFORE any change**: the P238
full matrix re-run on this exact tree in the previous session
(pytest 4182/4182 · vitest 1316/1316 · tsc 0 · eslint 0 · ruff ×3 0
· mypy 0/0 + 3432/3432 · rls_smoke 17/17 · the mobile-nav live
proof inside e2e:full 86/86), and the P237/P238 source pins
re-confirmed at source this session (the `settlement_amount_mismatch`
/ `nothing_payable` pair at 3890/3903 in return_service.py, the F8
auto-include at the generate_f5 seam, the census probe 42/141 on
ledgersg_dev).

## The scope decision (the register's own doctrine)

The P238 register's remainder names three schema-rung rows:
M05-deeper (the allocation ledger), M06-deeper (the claim-then-verify
lifecycle), M07-deeper (the sole-filer break-glass record) — "each
its own rung+ADR wave". One wave lands ONE rung; the register's
recommended next row — M05-deeper — is this wave, executed
COMPLETELY: the rung, the ledger, the reconciliation read, the
controlled-correction flow, the idempotency contract, the full
matrix. The two remaining rows stay REGISTERED. The dev/demo-posture
family stays IGNORED per the owner's standing instruction.

## ADR-P239 — the settlement allocation ledger (the decision record)

**Context.** The four independent audit reports converge on the same
finding (LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06, all
"Verified live and at source"): the pay seam is one-shot
exact-or-refuse — no partial, over, refund or correction state, no
idempotency key, no reconciliation surface. P237 landed the floor
(the typed `settlement_amount_mismatch` / `nothing_payable` refusals)
and REGISTERED the ledger as its own rung. The reports' recommended
fix: "append-only settlement allocations with full/partial/over/
refund states, idempotency keys, liability/cash reconciliation, and
controlled corrections … kept separate from the statutory amounts",
acceptance: "Full, partial, under, over, refund, sub-S$5,
duplicate-retry, concurrent-payment, and correction scenarios
reconcile to the filed liability to the cent and retain immutable
evidence."

**Decision.**

1. **The rung (v1.2.78).** A NEW table `gst.settlement_allocation`
   — the append-only ledger, separate from the statutory amounts
   (the `gst.return` boxes and the P149 one-shot stamps are never
   mutated by a ledger write):
   - `idempotency_key` with `UNIQUE (return_id, idempotency_key)`
     — the duplicate-retry contract: a retried POST returns the
     SAME row, never a second contribution;
   - `allocation_type` ∈ ('PAYMENT', 'REFUND') — the two money
     directions; `amount` strictly positive (the TYPE carries the
     direction, never the sign);
   - `status` ∈ ('POSTED', 'REVERSED') — a REVERSED row contributes
     zero to the reconciliation but its evidence is retained;
   - `reverses_allocation_id` — the controlled-correction link: the
     replacement row names the mistaken row it supersedes (which
     flips to REVERSED in the same transaction);
   - the NEW `gst.enforce_allocation_append_only` trigger — the
     DB-level immutable-evidence guarantee: DELETE always refuses;
     UPDATE allows ONLY the POSTED→REVERSED status flip (plus
     `updated_at`); an INSERT carrying `reverses_allocation_id`
     requires its target to be POSTED on the same return;
   - the RLS posture: enabled + forced, THREE org-scoped policies
     (SELECT/INSERT/UPDATE) — **NO DELETE policy, NO DELETE grant**
     (append-only is the doctrine; the trigger backstops it);
   - the audit trigger (the P133 class) + `core.set_updated_at` +
     the explicit `ledgersg_app` grant (SELECT/INSERT/UPDATE);
   - the census moves **42/141 → 43/144** (one table, three
     policies — the first census move since P197).

2. **The reconciliation state machine (the position read).** The
   liability is the FILED `box8_net_gst` (the P237 contract, ==
   Box 18 above DRAFT); the settled figure is the signed sum of
   POSTED rows (PAYMENT `+amount`, REFUND `-amount`); the legacy
   P149 stamp contributes IMPLICITLY on pre-rung rows only
   (`paid_at` set and no `pay-seam:{return_id}` ledger row — the
   honest bridge for rows the ledger never saw; post-rung
   `pay_return` writes the ledger row itself, so the stamp is
   never double-counted). The states:
   - liability > 0: `OUTSTANDING` (nothing allocated) → `PARTIAL`
     → `SETTLED` (== to the cent) → `OVERPAID` (credit = excess);
     `0 < liability < S$5.00` with nothing allocated reads
     **`NO_PAYMENT_REQUIRED`** — the IRAS sub-S$5 disregard
     (iras.gov.sg, Completing GST returns: "If the net GST payable
     or refundable is less than $5, you do not need to make payment
     or receive a refund. The amount will not be carried forward");
   - liability == 0: `NOTHING_PAYABLE` (the P237 doctrine);
   - liability < 0: `REFUND_PENDING` (IRAS owes `|liability|`) →
     `REFUND_RECEIVED`; `−S$5 < liability < 0` reads
     **`NO_REFUND_MADE`** — the same disregard, the refund side
     (IRAS keeps it);
   - PAYMENT allocations require a positive liability (a refund
     position takes no money-to-IRAS evidence — the P237
     `nothing_payable` doctrine carried); REFUND allocations
     require IRAS-side money to receive (the overpaid credit or
     the refund position itself) and REFUSE beyond it (the typed
     `refund_exceeds_credit` — a fabricated refund is never
     recorded).

3. **The seams.** `pay_return` KEEPS its exact-match one-shot
   contract (the P237 floor; the existing `/pay/` route and the
   payment dialog are unchanged) and appends its ledger row in the
   SAME transaction (key `pay-seam:{return_id}`) — the one-shot
   evidence and the ledger never diverge. The NEW
   `POST /api/v1/{org_id}/gst/returns/{id}/allocations/` records
   PAYMENT/REFUND/correction allocations (the step-up seam rides
   the service, the `gst_payment` scope — the pay seam's own);
   `GET /api/v1/{org_id}/gst/returns/{id}/settlement/` reads the
   position (the liability, the payments/refunds sums, the
   outstanding/credit/refund-outstanding figures, the state, the
   sub-S$5 disclosure, the immutable allocation rows). The
   correction is a POST to the allocations route carrying
   `reverses_allocation_id` — the service flips the target to
   REVERSED and appends the replacement in one transaction; the
   mistaken row's evidence is retained, its contribution drops to
   zero, and the position re-reads to the cent.

4. **What stays out.** The statutory boxes never move (the
   amendment flow stays THE remedy for wrong FIGURES; the ledger
   corrects wrong BANK evidence — exactly the distinction the
   audit drew: "the amendment flow is not a valid accounting
   correction for a wrong bank amount"). No frontend change rides
   this wave (the payment dialog's `/pay/` contract is untouched);
   vitest/tsc/eslint/e2e hold at their P238 counts. M06-deeper and
   M07-deeper stay REGISTERED — each its own rung+ADR wave.

## The ToDo list

### Leg A — the rung (v1.2.78)

- [ ] RED: the schema rows in
  `tests/gst/test_settlement_allocation_ledger_p239.py` — the
  table EXISTS with the columns/constraints (idempotency UNIQUE,
  the type/status CHECKs, the positive-amount CHECK); the
  append-only trigger (a DELETE refuses; an amount UPDATE refuses;
  the POSTED→REVERSED flip is the only legal UPDATE; a correction
  INSERT against a non-POSTED target refuses); the RLS posture
  (enabled + forced + 3 policies + NO delete grant); the census
  tuple **(43, 144)**.
- [ ] GREEN: the §P239 block in `database_schema.sql` (CREATE TABLE
  + the triggers + RLS + grants + the index) + the header/changelog
  bump (v1.2.78) + `scripts/apply_p239_rung.py` (both live DBs, the
  census probe expecting 43/144) + the p103/p207 in-step pins.

### Leg B — the model + the service

- [ ] RED: the service rows — the position read (all states), the
  allocation gates, the idempotent retry, the correction flow, the
  `pay_return` ledger append, the legacy implicit bridge.
- [ ] GREEN: the `GSTSettlementAllocation` model
  (`managed=False`, the retained_asset precedent) +
  `GSTReturnService.record_allocation` (the PAYMENT/REFUND/correction
  dispatch, the step-up + status gates inside the row lock, the
  idempotency-first ordering) + `get_settlement_position` (the
  reconciliation read) + the `pay_return` append.

### Leg C — the API surface

- [ ] RED: the serializer/URL rows (the allocation payload with the
  idempotency key; the settlement read shape).
- [ ] GREEN: `GSTSettlementAllocationSerializer` + the
  allocations/settlement views + the URL pair, all under the pay
  family's own permission posture (writes `CanFileGST`, reads
  `IsOrgMember`).

### Leg D — the matrix + the corpus + the docs

- [ ] The full matrix on the remediated tree: pytest (the expected
  corpus-pin family first run — the p207 census tuple + the p103
  header — re-pinned in-step, then green) · vitest 1316 · tsc 0 ·
  eslint 0 · ruff ×3 0 · mypy 0/0 + the tests ratchet 3432 (the new
  module fully annotated) · rls_smoke 17/17 · e2e:full 86/86 (the
  mobile-nav live proof rides inside) · the env sweep SWEEP OK.
- [ ] The corpus bump (`scripts/bump_status_corpus_p239.py`): the
  backend count moves 4182 → 4182+N, the badge re-aims, every
  corpus-truth surface follows (AGENTS/PAD/CLAUDE headers, the
  README badge row, the API guide version ladder PREPEND, the
  poster, TESTING.md, DEPLOYMENT §7, the Hostinger figures, the
  docker runner expect-lines, the z-summary addendum, the z-sandbox
  SKILL target sentence, the dev-sandbox SKILL header).
- [ ] CHANGELOG 3.99.72; the screenshots on the remediated
  :3000/:8000 pair under `docs/screenshots/`; the worklog (Session
  492 prepended) + `docs/session_492.md` + this plan.

## The acceptance evidence (the reports' own list, to the cent)

Full (an exact allocation → SETTLED) · partial (500 of 900 →
PARTIAL, outstanding 400.00) · under (the next 400 → SETTLED) ·
over (1000 of 900 → OVERPAID, credit 100.00) · refund (the credit
refunded → SETTLED; a refund beyond the credit refused; the
refund position received in full → REFUND_RECEIVED) · sub-S$5 (a
3.00 liability → NO_PAYMENT_REQUIRED; a −3.00 liability →
NO_REFUND_MADE — the IRAS disregard, verified against
iras.gov.sg) · duplicate-retry (the same idempotency key returns
the same row, one contribution) · concurrent-payment (two keys,
both land, the sum reconciles) · correction (the mistaken row
REVERSED with its evidence retained, the replacement POSTED, the
position re-reads to the cent) — and the P237 floor stays green
(the one-shot `/pay/` contract unchanged).
