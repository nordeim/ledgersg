# Session 492 — P239: the M05-deeper settlement-allocation ledger wave (the append-only allocations with idempotency keys, liability/cash reconciliation and controlled corrections, ADR-P239, THE SCHEMA RUNG v1.2.78), 4217/5619 (2026-12-17)

## The task (the owner's instruction: "proceed with the next items in your last remediation plan as your next wave after validating the correctness of the last wave")

The workspace stood at `6590edba` (the owner-side commit of the
session_491.md narrative; my own P238 wave sits at `3b62cb19`) — the
tree clean, no pull needed. The review set (the core docs + session_487
through 491 + the P236/P237/P238 plans + CHANGELOG + worklog)
re-validated against the codebase — every documented status row
confirmed (badge 5584, AGENTS 3.99.71, CLAUDE 2.158.0, PAD 3.99.71,
census 42/141, schema v1.2.77, the manifest pins backend 4182 /
web_unit 1316 / badge_total 5584). The environment came back alive
after the recycle (PG 17 rootless accepting on 5432, Redis on :6379,
the `:8000` backend `/health/` 200, the `:3000` web pair, the `:8001`
ledgersg_app RLS server `/health/` 200 — all running the P238 tree;
the live census probe re-read 42/141 on ledgersg_dev).

## The last wave validated BEFORE any change

The P238 matrix re-run stood from the previous session on this exact
tree (pytest 4182/4182 · vitest 1316/1316 · tsc 0 · eslint 0 · ruff ×3
0 · mypy 0/0 + 3432/3432 · rls_smoke 17/17 · e2e:full 86/86 with the
35th consecutive mobile-nav live proof inside); this session
re-confirmed the P238/P237 source pins at source (the F8 auto-include
at the generate_f5 seam, the `settlement_amount_mismatch` /
`nothing_payable` pair at return_service 3890/3903, the P237 file-time
gate) and the live census probe 42/141 before the first change.

## The scope decision (the register's own doctrine)

The P238 register's remainder names three schema-rung rows: M05-deeper
(the allocation ledger — the recommended next), M06-deeper (the
claim-then-verify lifecycle), M07-deeper (the sole-filer break-glass
record) — each "its own rung+ADR wave". One wave lands ONE rung; this
wave executes the recommended row COMPLETELY: ADR-P239 (the
settlement-ledger decision record), the rung, the reconciliation state
machine, the idempotency-first seam, the controlled-correction flow,
the pay-seam bridge, the API pair, the full matrix, the first census
move since P197 carried through every corpus pin. The two remaining
rows stay REGISTERED. The dev/demo-posture family stays IGNORED per
the owner's standing instruction.

## ADR-P239 (the settlement-ledger seam) — the plan: `docs/REMEDIATION_PLAN_2026-12-17_P239.md`

The four independent audit reports converge on the same finding
(LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06, all "Verified live
and at source"): the pay seam is one-shot exact-or-refuse — no
partial, over, refund or correction state, no idempotency key, no
reconciliation surface. P237 landed the floor (the typed
`settlement_amount_mismatch` / `nothing_payable` refusals) and
REGISTERED the ledger as its own rung. This wave lands the reports'
recommended fix in full: the append-only ledger with the
full/partial/over/refund states, the idempotency keys, the
liability/cash reconciliation and the controlled corrections, kept
SEPARATE from the statutory amounts.

**The rung (v1.2.77 → v1.2.78, the first census move since P197).**
The NEW `gst.settlement_allocation`: the idempotency UNIQUE
`(return_id, idempotency_key)` (the duplicate-retry contract — a
retried POST answers the SAME row, never a second contribution);
`allocation_type` ∈ ('PAYMENT','REFUND') with `amount` STRICTLY
positive (the TYPE carries the direction, never the sign); `status` ∈
('POSTED','REVERSED') — a REVERSED row contributes zero but its
evidence is retained; `reverses_allocation_id` — the
controlled-correction link. The NEW
`gst.enforce_allocation_append_only` trigger: DELETE always refuses;
UPDATE allows ONLY the POSTED→REVERSED flip (any other column drift
refuses — the jsonb-minus-pair comparison; REVERSED is terminal); the
correction INSERT requires a POSTED same-return target. THREE
org-scoped §17b policies (SELECT/INSERT/UPDATE) — NO DELETE policy,
NO delete grant (the p229 app_user REVOKE precedent: absence is the
append-only backstop beside the trigger). The p103/p207 in-step
pins; `scripts/apply_p239_rung.py` applied the rung to BOTH live
databases (idempotent), the census probe confirming 43/144 on each.

**The reconciliation state machine.** The liability is the FILED
`box8_net_gst`; the settled figure is the signed sum of POSTED rows
(PAYMENT `+amount`, REFUND `-amount`); the states: `OUTSTANDING` →
`PARTIAL` → `SETTLED` → `OVERPAID` (credit = the excess) beside
`NOTHING_PAYABLE` / `REFUND_PENDING` / `REFUND_PARTIAL` /
`REFUND_RECEIVED`, with the IRAS sub-S$5 disregard at the boundary —
**verified against iras.gov.sg "Completing GST returns"**: "If the net
GST payable or refundable is less than $5, you do not need to make
payment or receive a refund. The amount will not be carried forward
to the next accounting period" — the states `NO_PAYMENT_REQUIRED`
and `NO_REFUND_MADE` carry it, `sub_sgbfive_disregard: true`
discloses it. The legacy bridge: a pre-rung P149 stamp (paid_at set,
no pay-seam ledger row) contributes IMPLICITLY and is disclosed
under `legacy_payment_evidence` — the honest reconciliation for rows
the ledger never saw, never a double count (post-rung `pay_return`
writes the ledger row itself, so the stamp is counted exactly once).

**The seams.** `record_allocation` — the idempotency-first read (a
retried key answers the SAME row BEFORE any gate can refuse), the row
lock + the `gst_payment` step-up (the pay seam's own scope, the P173
sid threading), the status gates (the pay template's own copies,
EXPIRED its own refusal), the type dispatch: PAYMENT requires a
positive liability (the P237 `nothing_payable` doctrine carried), a
REFUND requires IRAS-side money (the overpaid credit or the refund
position) and refuses beyond it (the typed `refund_exceeds_credit`
carrying both numbers); the correction dispatch (`reverses_allocation_id`):
the target must be a POSTED ledger row on the same return, of the
SAME money direction (the typed `allocation_not_correctable` /
`correction_type_mismatch`); the pay-seam row is NOT
ledger-correctable (its correction path is the amendment flow — the
P149 one-shot doctrine); the replacement is judged against the
position WITHOUT its target; the flip and the append land in ONE
transaction. `pay_return` KEEPS its exact-match one-shot contract and
appends its own ledger row in the same transaction (the
`pay-seam:{return_id}` key); on a return whose ledger already holds
POSTED rows the pay seam answers the typed
`already_settled_via_allocations` (the stamps would double-count the
same money — the two-surface honesty). The API pair:
`POST /api/v1/{org_id}/gst/returns/{id}/allocations/` (CanFileGST +
the step-up, 201 with the row, the idempotent retry 201 both times)
and `GET …/settlement/` (member-open, the P210 read doctrine) with
the cents-quantized 2dp figures.

## The matrix on the remediated tree

Both backend daemons RESTARTED first (the inherited `--noreload`
servers ran pre-P239 code — the P238 lesson): the `:8000` canonical
pair and the `:8001` ledgersg_app RLS server both `/health/` 200 on
the P239 tree. **pytest 4217/4217** — the honest arithmetic 4182 +
35, measured on the CANONICAL bare invocation (the `tests/`-scoped
invocation misses the 418 `apps/peppol/tests/` rows the ini's
`tests/**/*.py` pattern collects — the run-1 discovery, re-measured
`--collect-only` 4217 vs 3799); the FIRST full run surfaced the
expected corpus-pin family (69 rows — the first census move since
P197 re-aims every historical census/header pin: the p186-era ladder
39/129 → 43/144, the covered-tables family 37 → 38, the
version-banner family, the p103 schema gates, the p207 census tuple,
the docker container cluster — `check_docker_health.py` +
`docker-initdb/02-test-db.sh` re-aimed in-step — the p187 quantize
population 84 → 86, the p214 backend-README schema/column rows, the
p91 DEPLOYMENT §4/§13 + the runbook §3 rows, the p228/p234 corpus
pins); the repin rides `scripts/p239_repin_corpus.py` (66 live pins
moved with the P239 in-step annotation — the p186 convention) + the
hand pins (the p187, the p111 CREATE-TABLE count, the p183 header,
the p207 guide-head window widened 36000 → 40000 with the
newest-head assertions extended). The SECOND ring (11 rows — the
p216/p159/p84/p191 metric surfaces: the AGENTS/PAD Test-Coverage
rows, the breakdown tables, the README Backend-Suite row, the CLAUDE
Database row [42 domain tables / 144 policies], the poster meta
badge 5,619) re-aimed; the third scoped run one flake (the p136
deactivate wrong-password row — the known timestep/lockout class,
re-proven 121/121 green in the isolated MFA-neighborhood run); the
canonical run **4217/4217, zero failures** (425.69s).
**vitest 1316/1316** (161 files — no web change, the payment
dialog's /pay/ contract untouched) · **tsc 0** · **eslint 0** ·
**ruff ×3 0** (two C416 + one E501 + one SIM105 caught in-step and
fixed — the `contextlib.suppress` conversion) · **mypy 0/0 + the
tests ratchet 3432/3432** (the 35 new rows fully annotated in-step;
the product ratchet caught 2 views.py rows — the isinstance
narrowing replaced the ignore comment) · **rls_smoke 17/17** as
ledgersg_app on the restarted :8001 · **e2e:full 86/86** (6.6m — the
36th consecutive mobile-nav live proof inside, NO TailwindCSS v4
bug; the P150 payment-evidence spec drives the pay seam on the
remediated tree) · **the env sweep SWEEP OK** (44 config() reads /
45 template keys / missing 0; web 1/2/0 — zero drift, the wave adds
no new keys) · the Docker health self-test PASS (the constants
43/144 + the fake defaults in-step).

## The corpus surfaces re-aimed

The corpus bump (`scripts/bump_status_corpus_p239.py`): backend 4182 →
4217, badge 5584 → 5619, the manifest re-aimed (wave P239, session_log
session_492). AGENTS 3.99.72 + PAD 3.99.72 (the headers, the
Test-Coverage rows, the breakdown tables, the Total rows) · CLAUDE
2.159.0 (the Backend row 4217 + the Database row v1.2.78 / 42 domain
tables / 144 policies) · the README badge row + the Backend-Suite row
(+35 the P239 rows) + the Database row v1.2.78 · the API guide
3.99.44 (the P239 statement PREPENDED to the preserved ladder — the
four consumer-visible changes: the allocations POST, the correction
dispatch, the settlement GET, the pay-seam append + the
`already_settled_via_allocations` refusal) · the poster (the
census tiles 43/144, the covered-tables 38, the meta badge 5,619,
the sprint surfaces P239, the plan link
REMEDIATION_PLAN_2026-12-17_P239.md) · TESTING.md tail · DEPLOYMENT
§7 + the §4 verify comment (43) + the §13 ladder's v1.2.78 row · the
Hostinger skill figures + the p110 arithmetic (4216 + 1 = 4217) ·
the docker runner expect-lines + the docker/README expect line ·
the z-summary addendum + the session pointer · the z-sandbox SKILL
target sentence · the dev-sandbox SKILL header + the runbook census
rows (43/144 — the p91 convention6 gate). CHANGELOG 3.99.72. The
screenshots `docs/screenshots/2847-2852` (session 492) — the login,
the dashboard Command Center, the reports GST-F5 tab (the settlement
wave's adjacent surface), the banking accounts, the settings
organisation card, the mobile nav — captured on the remediated
`:3000`/`:8000` pair (all six non-blank with distinct hashes; the
first 2850 attempt caught the unauthenticated-context trap — re-shot
with the login flow, the hash distinct).

## The register after this wave

M06-deeper (the claim-then-verify UEN lifecycle — time-limited
reservations, audited dispute/transfer, verified ownership; a
schema-rung wave) and M07-deeper (the sole-filer break-glass record —
explicit, time-limited, expiring, audited, independently reviewed; a
schema-rung wave, the payment-seam MFA question rides the same ADR)
remain REGISTERED — each its own rung+ADR wave. The dev/demo-posture
family stays IGNORED per the owner's standing instruction.
