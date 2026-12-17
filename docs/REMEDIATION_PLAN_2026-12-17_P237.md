# REMEDIATION PLAN — P237 — 2026-12-17 (session 488)

## The register-execution wave (the standing register's M04–M07 + W11, the owner's instruction this wave)

The head: `afbe58be` (the session-487 wave — the sixth
status-confirmation, zero-drift; the P236 tree). The environment
inherited alive and verified (PG 17 rootless on 5432, Redis on
:6379, the `:8000` backend `/health/` 200, the `:3000` web pair,
the `:8001` ledgersg_app RLS server `/health/` 200 — the same
posture as the previous three waves). The baseline, re-verified
this session BEFORE any change: **pytest 4142/4142 · vitest
1316/1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 ·
rls_smoke 17/17 · e2e:full 86/86** (the session-487 matrix, the
33rd consecutive mobile-nav live proof).

## The scope decision (the owner's instruction → the honest minimum per item)

The owner instructed: "Proceed with M04–M07 + W11 items in your
last plan." The standing register's own doctrine holds: each
registered row is "its own rung+ADR wave." Five statutory
redesigns do not land honestly in one session; this wave executes
each item's **audit-recommended minimum** — the typed-gate family
the reports themselves name as the floor ("at minimum reject
mismatches pending that redesign") — and re-registers the deeper
redesigns with precise scope notes. NO schema rung this wave: all
five legs are service-layer gates + one settings flag — **schema
v1.2.77 HOLDS, census 42/141 HOLDS on both live DBs.**

## The findings (the register rows, re-validated at source this session)

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---|---|---|---|
| W11 | **The stale-DRAFT-F7 gate order** (P235's register): a DRAFT F7 past its window hits `file_return`'s generic "compute the return first" branch BEFORE the F7-expiry gate — the operator computes a stale request, then discovers the expiry refusal one gate deeper | Info (UX-truth; the pre-existing wrinkle) | CONFIRMED at source: `return_service.py` — the status gate (~1685, generic raise without a code) precedes the `f7_request_expired` gate (~1728); no existing test pins the DRAFT-stale order (the P231 b1 family rides COMPUTED rows) | Leg A |
| M04 | **The F8 retained-asset exact-box gate** (LSG13-M01 / LSG15-M05, both "Verified live and at source" in the reports): declaration presence is the only retained-asset filing blocker; a qualifying claimed-or-acquired OMV > S$10,000 (no going-concern exception, no explicit-none) files with Boxes 1/6 zero — a locally FILED statutory record omitting the deemed supply and output tax | Medium (statutory reporting correctness) | CONFIRMED at source: the checklist (`build_final_return_checklist`) is a READ surface (`never_blocks_filing: True` by the P189/P111 doctrine); the file path's only retained-asset gates are `outstanding_returns_unfiled` + `retained_assets_undeclared`; no service gate reconciles the qualifying OMV into Boxes 1/6; NO existing test successfully files an F8 with a qualifying declared schedule (the F8 file_return calls in the corpus are refusal fixtures) — the gate is additive | Leg B |
| M05 | **The settlement reconciliation minimum** (LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06): the pay seam validates state/one-shot/positivity/date but never reconciles the amount to the filed liability — a S$0.01 payment on a S$81.00 (or S$900.00) filed liability records as one-shot settled evidence | Medium (audit/payable divergence) | CONFIRMED at source: `pay_return` (~3547-3680) — no box8 comparison; the reports' own floor: "At minimum reject mismatches pending that redesign"; the e2e + the pay-test corpus pay EXACTLY the net GST (the UI dialog defaults Box 18 == Box 8) — the exact-match gate is corpus-compatible | Leg C |
| M06 | **The UEN existence-oracle minimum** (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08): global UEN uniqueness + the explicit "An organisation with this UEN already exists." field error on three paths (the serializer guard + the create service's and the PATCH view's IntegrityError fallbacks) answers any caller's is-this-UEN-registered probe | Medium (squatting + enumeration) | CONFIRMED at source: all three sites read the disclosing copy; the corpus's only assertions are NEGATIVE (the message must NOT fire for blank UENs — p206/p217) — the neutralization breaks no pin | Leg D |
| M07 | **The filing-governance secure default** (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09): a privileged factor-less actor files during the 14-day enrolment grace (the P150 doctrine — the e2e owner's own pinned journey); the four-eyes count-based gate (reviewer≠filer when ≥2 filing-capable members) already holds; the sole-filer break-glass record does not exist | Medium (design risk — the reports' own framing: "explicit design choices... not a secure default for public statutory filing") | CONFIRMED at source: `require_step_up` passes factor-less privileged actors within grace (`_gate_privileged_enrolment`); an unconditional default flip would break the documented dev/demo bootstrap (the owner's standing instruction: do not change the z_sandbox dev env) AND the e2e-pinned grandfathered-owner filing journey — the honest seam is a **deployment-profile flag** (`REQUIRE_FILING_MFA`): production defaults ON, development/testing default OFF | Leg E |

## The registered remainder (re-registered, precise scope)

- **M04-deeper**: the auto-include compute (deriving the retained-asset
  supply into Boxes 1/6 at compute time, not just the file-time gate) +
  the cross-cancellation straddle family — its own wave with the compute
  seam's own ADR.
- **M05-deeper**: the append-only settlement-allocation ledger
  (full/partial/over/refund states, idempotency keys, controlled
  corrections) — a schema-rung wave; this wave's typed floor holds the
  line until then.
- **M06-deeper**: the claim-then-verify UEN lifecycle (time-limited
  reservations, audited dispute/transfer, verified ownership) — a
  schema-rung wave.
- **M07-deeper**: the sole-filer break-glass record (explicit,
  time-limited, expiring, audited, independently reviewed) — a
  schema-rung wave. The payment-seam MFA question (should
  `gst_payment` share the strict flag?) rides the same ADR.
- **LSG13-M03** (login rate limiting on the mirror) and the
  **LSG13-M06** (dev envelope keys) family: NOT in this wave's
  register — the dev/demo posture family stays IGNORED per the
  owner's standing instruction (the mirror's profile is intentional).

## The ToDo list (five legs, TDD, each RED-first)

### Leg A — W11: the gate-order redesign (`f7_request_expired` first)

- [ ] RED: `tests/gst/test_stale_draft_f7_order_p237.py` — a DRAFT
  F7 one day past its `filing_due_date` files → the TYPED
  `f7_request_expired` (today: the generic code-less
  "compute the return first" refusal — the test fails on the code
  assertion).
- [ ] Control rows: a FRESH DRAFT F7 (inside the window) still
  refuses with the generic compute-first copy (the honest remedy —
  compute it); the P231 b1 shape (COMPUTED stale F7 →
  `f7_request_expired`) unchanged; the FILED/AMENDED and EXPIRED
  branches unchanged.
- [ ] GREEN: move the F7-expiry gate block inside the status gate,
  after the FILED/AMENDED and EXPIRED branches, before the generic
  raise — the in-step comment documents the W11 reorder (the expiry
  truth precedes the compute remedy).

### Leg B — M04: the `retained_asset_boxes_incomplete` file gate

- [ ] RED: `tests/gst/test_f8_exact_box_gate_p237.py` — the audit's
  executed case: an F8 with one claimed retained asset OMV
  S$10,000.01, declared (the cross-checked total), Boxes 1/6 zero,
  COMPUTED → file → the TYPED `retained_asset_boxes_incomplete`
  carrying both numbers (the qualifying OMV and the 9% output tax).
- [ ] Boundary + exception rows: exactly S$10,000.00 (not
  exceeding) → no gate; the going-concern exception declared →
  files; the explicit-none declaration (empty schedule) → files;
  box1 routed but box6 understated (899.99 < 900.00) → refuses;
  box1 ≥ qualifying + box6 ≥ round(qualifying × 9%, cents) → files
  (over-statement is the other-supplies family — the gate rejects
  MISSING/UNDERSTATED only, the audit's own words).
- [ ] GREEN: the gate inside the F8 block, after
  `retained_assets_undeclared` — derive the qualifying
  claimed-or-acquired conjunct sum from the SCHEDULE (the
  declaration's cross-check already pins it equal), expected tax =
  `(qualifying × 0.09)` quantized to cents ROUND_HALF_UP (the
  filing-presentation precision: the audit's own S$900.00 on
  S$10,000.01).

### Leg C — M05: the settlement reconciliation floor

- [ ] RED: `tests/gst/test_settlement_reconciliation_p237.py` — the
  audit's executed case: a FILED return with Box 8 = S$900.00, a
  S$0.01 payment tendered → the TYPED
  `settlement_amount_mismatch` carrying both numbers; a zero-box8
  FILED row → the TYPED `nothing_payable`; a negative-box8 (refund
  position) row → `nothing_payable`.
- [ ] Control rows: the exact-liability payment records (the
  existing corpus's own shape — box8=900.00/pay 900.00); the
  one-shot, status, positive-amount, and future-date gates
  unchanged.
- [ ] GREEN: the reconciliation block in `pay_return` after the
  positive-amount gate — liability = `box8_net_gst` (== Box 18
  above DRAFT, the DB CHECK identity the UI dialog itself
  presents); the allocation-ledger redesign (partial/over/refund)
  stays REGISTERED.

### Leg D — M06: the neutral duplicate-UEN copy (all three sites)

- [ ] RED: `tests/core/test_uen_neutral_duplicate_p237.py` — a
  duplicate-UEN create answers the NEUTRAL copy (no "already
  exists" disclosure — the existence-oracle assertion); the
  serializer guard's racy-loser fallbacks (create service +
  PATCH view) carry the same neutral copy; the blank-UEN skip and
  the p206/p217 negative rows unchanged.
- [ ] GREEN: one message, three sites: "This UEN cannot be
  registered here — verified entity ownership is required. If this
  is your entity's UEN, complete ownership verification with the
  operator." The claim-then-verify lifecycle stays REGISTERED.

### Leg E — M07: the `REQUIRE_FILING_MFA` production default

- [ ] RED: `tests/gst/test_filing_mfa_required_p237.py` — with the
  flag ON (override_settings): a factor-less PRIVILEGED filer
  inside the enrolment grace → the TYPED `filing_mfa_required`
  pointing at the enrolment route; a TOTP-holding filer → the
  step-up window governs (fresh window files; stale window the
  MfaStepUpRequired 403); with the flag OFF (the dev/test
  default): the grandfathered MFA-less filing still files (the
  e2e-pinned doctrine, byte-identical).
- [ ] Settings-truth rows: `base.py` defines the flag (default
  False); `production.py` overrides the default True; the
  `.env.example` trio carries the key (the sweep's zero-drift
  contract).
- [ ] GREEN: the gate in `file_return` immediately after
  `require_step_up` — flag ON + `_holds_privileged_role(filer)` +
  no confirmed TOTP device and no live passkey → the typed refusal.
  The four-eyes count-based default: VERIFIED-HELD (no change —
  the P154 gate already enforces reviewer≠filer at ≥2 filing
  members). The break-glass record stays REGISTERED.

### The matrix + delivery

- [ ] Full gate re-run: pytest (expected 4142 + the new rows) ·
  vitest 1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 +
  3432/3432 + the new tests' annotations · rls_smoke 17/17 ·
  e2e:full 86/86 (the dev-profile default keeps the grandfathered
  owner journey green) · the env sweep (the new key in template) ·
  the Docker health self-test.
- [ ] The live-DB probe re-run (census 42/141 both DBs — no rung).
- [ ] Docs: CHANGELOG 3.99.70 · `scripts/status_manifest.json` (the
  new backend count + badge total) · the README badge row ·
  AGENTS/CLAUDE/PAD headers · `API_CLI_Usage_Guide.md` (the four
  new typed errors + the flag + the neutral copy + the W11 order
  note) · `.env.example` trio · the poster counts.
- [ ] Screenshots: the remediated dev server (the reports GST tab +
  the payment dialog + the F8/filing surfaces), numbered past the
  P236 set (2835+).
- [ ] worklog (Session 488 prepended) + `docs/session_488.md` ·
  commit on main · the SSH-wrapper push.

## The execution record (appended post-completion — the P235 convention)

**Executed 2026-12-17, session 488** (the log:
`docs/session_488.md`). All five legs landed RED-first exactly as
designed (Legs A–D measured RED on the unfixed tree: A 1 row, B 3
rows, C 3 rows, D 4 rows — each against passing controls; Leg E's
RED was satisfied by construction — the flag must exist before
`override_settings` can carry it, and the e4 control pins the
pre-change default-off path byte-identical):

- **Leg A (W11)**: the `f7_request_expired` gate moved inside the
  status block (after the FILED/AMENDED and EXPIRED branches, before
  the generic compute-first raise) + the fileable-status half kept
  at the original spot — the first placement (inside-only) was
  caught by the leg's own P231-b1 regression control (a COMPUTED
  stale F7 briefly filed — the control refused the shape and the
  two-placement form landed). 3 rows + the F7 family regression
  (39 passed).
- **Leg B (M04)**: the exact-box gate after `retained_assets_undeclared`,
  the qualifying conjunct sum derived from the schedule, the output
  tax quantized to cents ROUND_HALF_UP, the EFFECTIVE as-filed
  figures (a tendered reviewed override wins over the row's current
  figure — the first cut read the pre-override row and the b2/b3
  controls caught it). 9 rows + the F8 family regression (68
  passed). The P232 b4 fixture re-pinned to the routed-boxes
  contract (in-step comment).
- **Leg C (M05)**: the reconciliation floor after the
  positive-amount gate — `nothing_payable` at Box 8 ≤ 0,
  `settlement_amount_mismatch` carrying both numbers otherwise. 6
  rows + the payment family regression (36 passed; the corpus's
  exact-900 fixtures and the e2e dialog-default flow byte-identical).
- **Leg D (M06)**: one neutral copy on all three sites (the
  serializer guard, the create service's and the PATCH view's
  IntegrityError fallbacks); the file-pin row normalizes the source
  (string-literal line-wrapping collapsed) so the pin is
  split-resistant. 5 rows + the UEN family regression (24 passed).
- **Leg E (M07)**: `REQUIRE_FILING_MFA` — base default False,
  production override True; the gate after `require_step_up`
  (flag + `_holds_privileged_role` + the new public
  `filing_actor_is_factorless_privileged` read in mfa_service);
  `REQUIRE_FILING_MFA=` added to `apps/backend/.env.example`. 6 rows.

**The matrix** (the full re-run on the remediated tree): pytest
**4171/4171** (4165 + 6 re-pinned: the first full run surfaced the
expected corpus-pin family — the poster sprint surfaces, the p187
quantize population 81 → 82 re-pinned in-step [the M04 gate's one
production `.quantize` site], the p228 poster-foot pin, and the
P232 b4 fixture — all re-aimed, the second run green) · vitest
**1316/1316** · tsc 0 · eslint 0 · ruff ×3 0 · mypy product 0/0 +
the tests ratchet **3432/3432** (the 29 new rows annotated in-step —
the first ratchet read caught 32 missing annotations, all closed)
· rls_smoke **17/17** on the RESTARTED :8001 server (the inherited
server ran pre-P237 code — both daemons rebuilt on the remediated
tree before the proof) · the env sweep **SWEEP OK** (44 config()
reads / 45 template keys / missing 0 — the new key rides) · the
Docker health self-test PASS. The e2e:full + the live-DB probe
rides the final matrix below.

**The corpus bump**: `scripts/bump_status_corpus_p237.py` — backend
4142 → **4171**, web holds **1316**, e2e holds **86**, badge
**5573**; the surfaces re-aimed (AGENTS 3.99.70 + PAD 3.99.70 +
CLAUDE 2.157.0 + the API guide 3.99.42 + the README badge + the
runner expect-lines + the z-summary addendum + the z-sandbox SKILL
target sentence + the poster counts/sprint). The CHANGELOG gains
the 3.99.70 entry; DEPLOYMENT.md gains §12.9b (the flag runbook).

**The screenshots**: `docs/screenshots/2835-2840` (the login, the
dashboard Command Center, the reports trial-balance tab, the GST F5
returns tab, the settings organisation card, the nav) — captured on
the remediated :3000/:8000 pair.

**NO schema rung** — v1.2.77 holds; the census HOLDS 42/141 on both
live DBs (the probe re-run in the final matrix). The register's
deeper rows (M04-deeper auto-include + cross-cancellation, M05's
allocation ledger, M06's claim-verify lifecycle, M07's break-glass
record) remain REGISTERED — each its own rung+ADR wave.
