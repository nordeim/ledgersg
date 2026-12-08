# Session 279 / P134 — the request-transaction guardrails + the filed-period blocking semantics + the audit-emit metrics seam

Continuing the standing sprint — **session 279 / P134** (the
interrupted session-278 continuation, finished whole), executing the
P133 forward register's first three items (audit 1's F-05 executable
half + audit 1's F-01 option (2) + audit 2's M-02 rider — the F-05
leg rides the ONE schema rung **v1.2.30**, role-level guards only, NO
DDL on any table; TDD RED-first). The workspace survived the recycle
(all four services up against the intact canonical substrate); all
baselines were reproduced before any change (pytest 2266 · vitest 939 ·
tsc 0 · eslint 0/0 · ruff 0 · mypy 682≤823 · env sweep zero drift ·
mobile-nav 17/17 — the 93rd verdict).

**F-05's executable half (audit 1, Medium)** — the app-role DB timeouts
rung: RED first (5 failures — `pg_roles.rolconfig` for `ledgersg_app`
verified EMPTY live: no statement_timeout, no
idle_in_transaction_session_timeout). The GREEN: `ALTER ROLE
ledgersg_app SET statement_timeout = '30s'` +
`idle_in_transaction_session_timeout = '60s'` — the C-03
request-spanning transaction (the RLS doctrine the audit says to KEEP)
is bounded by something now. The sprint's own re-validation of the
I/O census: SMTP/AP are ALREADY Celery-deferred (the email task, the
Peppol transmit, `queue_task`'s own `transaction.on_commit`) — the
rung bounds every in-transaction statement; the live dev DB got the
two ALTERs directly (never the full file — the §13 discipline; PG's
SHOW normalizes '60s' to '1min', the test probes the unambiguous
milliseconds form). The PDF-route time-budget tripwire (the audit's
named third half): a 30s wall-clock ceiling on `generate_pdf` + the
deferral-census pin. +7 tests.

**F-01 option (2) (audit 1, Medium)** — the filed-period BLOCKING
semantics: RED first (9 failures — no typed exception, no
`acknowledge_filed_period` anywhere). The GREEN:
`TaxPointFiledPeriodAckRequired` (the typed **409**
`tax_point_filed_period_ack_required` whose `details` carry the SAME
filed-period disclosure the P130 warning carries — the refusal IS the
disclosure; the whole allocate transaction rolls back: the rollback
pin proves no allocation row, no recompute, no tax-point move) + the
optional flag on the three serializer surfaces
(`BulkAllocationSerializer` + the receive/make pair) + the service
gate + the acknowledged audit row's `acknowledged: true` marker (the
operator's F7-amendment duty explicit, the move never silent — the
design call registered in the P133 plan's §4: the ACKNOWLEDGEMENT over
the earliest-open-period rewrite, because the earlier-of rule is the
IRAS statutory rule and re-dating the supply would misstate it).

**THE DISCOVERY of this sprint (pinned as the contract, not papered
over):** the plan's §0 premise — "the CREATE path can move a tax
point into a filed period — a bypass hole; blocking only the bulk
endpoint would leave it open" — is FALSE at today's tree. The payment's
creation entry posts at `entry_date = payment_date`
(`_create_payment_journal_entry`), and `JournalService.create_entry`
refuses EVERY entry dated inside a FILED/AMENDED period
(`assert_not_gst_locked`, the P133-era first line of defence) — and
the crossing helper's window predicate is IDENTICAL to the lock's. Any
world where the create-path crossing would fire is a world where the
creation already refused (the typed 400 "GST-locked", the whole create
rolled back — no orphaned payment, the P16/BE-M4 atomicity holds
through the refusal). The tests pin the TRUE contract: the
filed-world create refuses whole (the statutory lock — the earlier,
STRONGER gate); the acknowledge flag does NOT bypass the statutory
lock (an F7-duty confirmation is not a back-dating license); the flag's
create-path plumbing stays as defense-in-depth so the service contract
is total. The P130 doctrine tests updated in-step (the P133 §4
deliberate product call): the warning/audit/move surfaces now pin on
the ACKNOWLEDGED retry; the refusal world is the P134 suite's own.

**The web half of the blocking semantics** — the ApiError gains the
typed `code` + the structured `details` (the envelope parse passes
them through; byte-compatible with every existing consumer); the zod
schemas (`paymentReceiveInputSchema`/`paymentMakeInputSchema` + the
allocate payload) gain the optional `acknowledge_filed_period`; BOTH
payment forms catch the typed 409 → render the new
`FiledPeriodConfirm` surface (the refusal's own disclosure — the
document number, the moved-to date, the filed period, the F7-remedy
copy) → the acknowledged retry carries the flag; the hooks skip the
generic failure toast for the typed 409 (the confirm surface owns it).
+11 backend tests + 6 web tests (both forms' confirm-retry flows:
render-from-disclosure, retry-carries-the-flag, cancel-dismisses).

**M-02's rider (audit 2, Medium)** — the emit-metrics seam: RED first
(8 errors — `common/audit_metrics` absent). The GREEN: the
process-local counter registry (`emit_total` / `emit_failed` /
`emit_failed_critical` — a CLOSED three-counter surface, `snapshot()`
returns a copy so a read can never mutate the registry, `reset()` for
test isolation) + `emit()`'s three outcome legs wired (success →
total; fail-open → total + failed; critical → +failed_critical — the
fail-open/fail-closed doctrine itself untouched, P126's contract
stands) + the health endpoint's additive `audit_emit` block on BOTH
the 200 and the 503 bodies. The design honors the
observability-outage trap BY CONSTRUCTION: NO DB-backed metric (a
DB-backed counter dies with the DB outage it measures — and emit
failures cluster exactly when the writer is down); process-local
counters read by the health surface is the honest seam for this stack,
which runs no Prometheus today. The alarm convention (published in
DEPLOYMENT §12.7's re-written alerting paragraph): page on
`emit_failed` growth > 0; immediately on any `emit_failed_critical`
growth (a critical failure already rolled a privileged mutation back —
the log-keyed ERROR marker carries the cause; the health block is the
COUNT surface, the structured logs stay the CAUSE surface). +8 tests.

**The in-step pin updates:** the TWELVE standing schema-version pins
across the tree ride the rung to v1.2.30 (p103/p107/p108/p109/p110/
p111/p120/p121/p122/p123/p131 + the p91 ladder) — the same closed
class every schema-version sprint walks; the p91 ladder test went
green with the DEPLOYMENT §13 rung row.

**The Docker-stack review round (the standing ask):** the four
deployment files re-reviewed against the P93–P133 posture — INTACT
(the static gates green, the p110 schema-header pin now at v1.2.30;
nothing in P134's legs touches the stack's runtime behavior — the rung
rides the initdb-loaded schema; the live build proof stays forward,
no Docker daemon in this sandbox).

**The verification matrix (all green):** backend **2292 ×2** (2266 +
26, both runs clean post-docs) · vitest **945/945** (939 + 6) · tsc 0
· eslint 0/0 · ruff 0 tree-wide · mypy ratchet **683≤823** (the +1:
the new exception's status_code Literal assignment — the same
accepted error class as its ten siblings; the touched modules type
clean, the new `audit_metrics` module is strict-clean) · e2e:full
**81/81 ×2 — both runs clean** (the /tmp/backend.log truncated BEFORE
each run, the §7a discipline; the teardown's refresh-token blacklisted
after each) · rls_smoke **13/13 as `ledgersg_app`** (the dedicated
:8001 instance — the LIVE proof the new 30s/60s app-role bounds never
bite the smoke's sub-second queries) · the corpus gate green (manifest
backend 2292 / web 945 / badge **3318**) · the Docker static gates
green · the doc-truth gates green (claims-registry 9/9 + schema-doc
4/4 + corpus 4/4 + hermetic 8/8) · the env sweep zero drift (NO new
key) · mobile-nav **17/17 — the NINETY-FOURTH consecutive verdict: NO
TailwindCSS v4 bug** · screenshots **1320–1327 pixel-verified** (the 8
standing surfaces on the canonical state; the capture script:
`scripts/capture-screenshots-session279.js`).

**The docs batch:** the P134 plan
(`docs/REMEDIATION_PLAN_2026-12-08_P134.md`) · the CHANGELOG entry ·
the manifest bump + the corpus surfaces (the README badge/intro/suite
rows, the CLAUDE Frontend row, the PAD Test Coverage row, the
DEPLOYMENT §7 expected count) · the AGENTS/CLAUDE heads (CLAUDE
2.131.0) · DEPLOYMENT (the P134 revision preamble + the §13 ladder
rung v1.2.29 → v1.2.30 + the §12.7 alerting paragraph re-written
around the metrics seam) · the API guide 3.68.0 (the typed-409 +
`acknowledge_filed_period` + the `audit_emit` addendum with the
round-trip examples) · both posters (ds1 + qw4) · the sandbox skill
(§8's readiness numbers) · this session log · the worklog.

**Registered forward (the P135 register, honestly):** the H-01 live
half (the sandbox DELIVERED receipt — needs a daemon/network-equipped
host with live Storecove AP credentials) · audit 2's H-02
(MFA/TOTP/WebAuthn + step-up for filing/payments/exports) · the F-05
deeper half (a read-only-transaction doctrine for the PDF route — an
architectural change to the C-03 middleware doctrine; the v1.2.30 role
guards bound the risk today) · the dev host-split cookie alignment
(M-05) · the live Docker build proof (no daemon) · IRAS API filing.
