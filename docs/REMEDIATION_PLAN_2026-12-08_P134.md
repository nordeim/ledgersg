# Remediation Plan — P134: the request-transaction guardrails (the app-role DB timeouts) + the tax-point filed-period blocking semantics + the audit-emit metrics seam (audit 1's F-05 executable half + F-01 option (2) + audit 2's M-02 rider)

> **Date:** 2026-12-08 · **Sprint:** P134 · **Session:** 279
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger; the
> P130–P133-relevant rows re-validated in those plans' §0 ledgers).
> This sprint executes the P133 forward register's first three items:
> audit 1's **F-05** (the request-transaction I/O deferral — the
> executable half: the app-role DB timeouts + the PDF-route time budget),
> audit 1's **F-01 option (2)** (the stronger blocking semantics on the
> filed-period tax-point move), and audit 2's **M-02's rider** (the
> emit-failure metrics seam):
>
> - **Audit 1's F-05 (Medium).** "One DB transaction spans the entire
>   org-scoped request … Slow external calls hold locks and connections …
>   Fix: Keep the middleware, but move non-DB I/O (PDF render, SMTP,
>   HTTP) to `transaction.on_commit` hooks or Celery tasks … Set
>   `statement_timeout` / `idle_in_transaction_session_timeout` on the
>   app role. Add a query/time budget test for the PDF route."
>   **This session's re-validation:** the SMTP and AP halves are
>   ALREADY deferred (P7/P18 groundwork — `send_email` queues
>   `send_invoice_email_task`, the Peppol transmit rides
>   `transmit_peppol_invoice_task`, and `common.tenant_context.queue_task`
>   itself defers via `transaction.on_commit` — verified this session).
>   The remaining executable half is the **DB-level bound**: the app
>   role carries NO timeouts today (`pg_roles.rolconfig` empty for
>   `ledgersg_app` — verified live), and the middleware's C-03
>   request-spanning transaction (the RLS doctrine the audit says to
>   KEEP) is bounded by nothing. This rung lands the two named guards +
>   the PDF budget test.
> - **Audit 1's F-01 option (2) (Medium).** "Tax-point move into a
>   filed period silently removes the supply from every F5 … Fix: (1)
>   Return a typed warning object … (2) Better: when the target period
>   is locked, keep the tax point in the earliest open period and record
>   the earlier receipt date separately, **or require an explicit
>   `acknowledge_filed_period=true`**. (3) Add a regression test (RED
>   first, per house style)." The P130 sprint shipped option (1) whole
>   (the typed warning envelope + the audit row + the web toast). This
>   sprint ships the **option-(2) blocking semantics**: the crossing
>   allocation now REQUIRES the explicit acknowledgement — a typed 409
>   refusal carries the full disclosure; the acknowledged retry proceeds
>   with the warning + the audit row carrying the acknowledged marker.
>   **Decision (best judgment, per the standing delegation):** the
>   `acknowledge_filed_period` flag is chosen over the earliest-open-
>   period rewrite because the earlier-of rule is the IRAS statutory
>   rule (the tax point FOLLOWS the payment — rewriting it to the open
>   period would misstate the supply date); the acknowledgement makes
>   the operator's F7-remedy duty explicit instead of silently
>   re-dating the supply.
> - **Audit 2's M-02's rider (Medium).** "App audit emit stays
>   fail-open for non-critical rows (partially remediated) … Fix:
>   publish the classification table, default new security-adjacent
>   emissions to `critical=True`, **metric/alert on all emit
>   failures**." The P132 sprint shipped the classification table +
>   the four critical flips (DEPLOYMENT §12.7). The remaining rider is
>   the **true metrics seam**: process-local emit counters + the
>   health-endpoint `audit_emit` block — a logging outage (the silent
>   fail-open drop) becomes an OPERATIONS-VISIBLE number on the
>   existing health poller, without writing to the DB from inside a
>   DB-failure path (the observability-outage trap: a DB-backed metric
>   dies with the DB outage it measures).
> - **The H-01 live half** — the sandbox `DELIVERED` receipt — stays
>   forward: the CODE half closed in P119/P129 (the single-sourced
>   ProfileID constant + the XML-element equality gates — re-verified
>   this session: `apps/peppol/peppol_profiles.py` is the shared source,
>   the P119 identity tests stand); the LIVE half needs a
>   daemon/network-equipped host with live Storecove AP credentials —
>   not executable in this sandbox, registered honestly.
>
> **Baseline reproduced before any change (this session — the sandbox
> kept the full tree + PG 17 + both DBs + the venv + node_modules +
> chromium; all four services up: PG 5432, Redis 6379, backend :8000
> health 200, web :3000):** backend **2266** (58.63s) · vitest
> **939/939** (154.01s) · tsc **0** · eslint **0 errors / 0 warnings** ·
> ruff **0 tree-wide** · mypy ratchet **682≤823** · env sweep **zero
> drift** · mobile-nav **17/17 — the NINETY-THIRD consecutive verdict:
> NO TailwindCSS v4 bug**.

## 0. The validation ledger (this session's re-validation of the three P134 findings at the P133 tree)

Re-checked finding-by-finding at HEAD `66573f50` (the P133 tree + the
user's session-log commit) before planning:

| ID | Sev | Status at P133 | This session's re-validation |
|---|---|---|---|
| audit 1 F-05 (executable half) | Medium | OPEN — this sprint | The middleware verified in full (`common/middleware/tenant_context.py`, 312 lines): `response = self.get_response(request)` runs INSIDE `with transaction.atomic():` — the C-03 doctrine (SET LOCAL is transaction-scoped; the audit's own fix says KEEP it). **The I/O census:** `send_email` → `send_invoice_email_task` via `queue_task` (Celery — `apps/invoicing/services/document_service.py:1347-1348`); the Peppol transmit → `transmit_peppol_invoice_task` (Celery — `apps/peppol/tasks.py:43`); `queue_task` itself defers non-eager via `transaction.on_commit` (`common/tenant_context.py:78`) — SMTP and AP are OUT of the request transaction already. The remaining in-request hold: the WeasyPrint render (`InvoicePDFView.get` → `generate_pdf`, views-verified) and every ordinary query path — all unbounded. **`pg_roles.rolconfig` for `ledgersg_app` is EMPTY (verified live): no statement_timeout, no idle_in_transaction_session_timeout.** The dev backend connects as `ledgersg` (superuser, verified) — a rung on the APP role does not touch the dev server or the pytest suite; the rls_smoke stack (ledgersg_app) and the Docker app container carry fast queries only (smoke 13/13 finishes in seconds — the bound is generous by design). Confirmed. |
| audit 1 F-01 option (2) | Medium | OPEN — this sprint | The P130 warning path verified in full (`payment_service.py` ≈ L761-L820): the crossing detection, the `tax_point_warnings` envelope, the whitelisted audit row — all live and green. **The block does not exist:** `grep acknowledge` over `apps/banking/` returns zero hits — no serializer carries `acknowledge_filed_period`, no typed refusal exists. The endpoint surfaces verified: the bulk-allocate path (`PaymentAllocateView` + `BulkAllocationSerializer`) AND the create-with-allocations paths (`PaymentReceiveSerializer`/`PaymentMakeSerializer` → `create_*_with_allocations` → `allocate(initial=True)`) — **both can move a tax point into a filed period; blocking only one would leave the other as a bypass hole** (the web's own allocation UI rides the CREATE path — `receive-payment-form` posts inline `allocations`, form-verified). The web hooks verified: `useAllocatePayment` (no component consumer yet), `useReceivePayment`/`useMakePayment` (the forms' path), the zod warning schema (`taxPointFiledPeriodWarningSchema`, schema-verified). The typed-409 convention verified (`common/exceptions.py`: the LedgerSGException hierarchy + the custom handler's error envelope). Confirmed. |
| audit 2 M-02 (rider) | Medium | OPEN — this sprint | The P132 classification table stands (DEPLOYMENT §12.7; the four critical flips verified in the P132 ledger). **The metrics seam does not exist:** `grep metric` over the backend returns only the dashboard's financial metrics (business reporting, not emit observability); `emit()` (models/audit_event_log.py, read in full) logs failures at WARNING/ERROR but records NO counter anywhere; the health endpoint (`config/urls.py::health_check`, read in full) returns only status/database/version — an operator polling health CANNOT see that emissions are failing. The fail-open drop stays invisible to ops. Confirmed: the rider is real. |
| H-01 live half | High | FORWARD (stays) | The code half re-verified standing: `apps/peppol/peppol_profiles.py` single-sources the identity (the generator + mapper both import it — the P129 reconciliation), `test_pint_sg_identity_p119.py` gates the XML-element equality. The LIVE half (a sandbox `DELIVERED` receipt attached to the release record) requires a Storecove sandbox account + live AP transmission — not executable in this sandbox (no live AP credentials, the standing constraint). Registered forward honestly. |

## 1. The design (the legs, TDD RED-first — Leg A rides schema v1.2.30; B/C are app/web-level)

### A. The request-transaction guardrails (audit 1's F-05, the executable half — schema rung v1.2.30)

**A1 — the app-role DB timeouts (the rung).** `ALTER ROLE ledgersg_app
SET statement_timeout = '30s'` + `ALTER ROLE ledgersg_app SET
idle_in_transaction_session_timeout = '60s'` — the two guards the audit
names. Values (best judgment, documented in the rung comment): 30s
bounds any single OLTP statement (the heaviest live query — the F5
compute at dev-catalogue scale — completes in well under a second; 30s
is a failure bound, not a latency target); 60s bounds the
idle-in-transaction window (the C-03 request-spanning transaction held
across a slow PDF render — the render itself completes in ~1-3s in
dev; 60s catches the pathological hang, not the honest render). The
rung block rides at the END of the schema file after the P133 rung
(the house end-of-file ladder position — the p104 convention the p110
fresh-boot gate enforces; the ALTER references no table, and the role
is created at the §15 grants block well before). The version header
bumps **v1.2.29 → v1.2.30** + the changelog entry + the §13 ladder row
in DEPLOYMENT.md + the in-step version pins across the tree (the
standing trap list: p103/p107/p110/p111/p120/p121/p122/p123/p131/p133).

**A2 — the PDF-route time budget test (the audit's named third
half).** `tests/performance/test_pdf_route_time_budget_p134.py`: a
wall-clock budget pin on `DocumentService.generate_pdf` over the
canonical demo document — generous ceiling (30s) so it is a
regression tripwire (a WeasyPrint dependency regression or a template
 pathology), never a flake; plus the pin that the view's route shape
 is unchanged (the deferral census row: SMTP/AP already Celery — the
 doctrine comment the test pins against drift).

**A3 — the tests (RED first).** `tests/security/test_app_role_timeouts_p134.py`
(the P132/P133 static+live gate conventions): RED — the live
`pg_roles.rolconfig` for `ledgersg_app` carries BOTH timeouts (today:
empty → RED); the schema file carries the two `ALTER ROLE … SET` lines
+ the version header `1.2.30` + the changelog row; the live probe — a
fresh scratch connection as `ledgersg_app` proves `SHOW
statement_timeout` answers `30s` (the role-level SET is the connection
default). GREEN — the rung applied to BOTH databases (the live dev DB
gets the two ALTERs directly — no full-file reload, the §13 discipline;
the test DB via the disposable-suite load + the rung).

### B. The filed-period blocking semantics (audit 1's F-01 option (2))

**B1 — the typed refusal.** `common/exceptions.py` gains
`TaxPointFiledPeriodAckRequired(LedgerSGException)`: status **409**,
code `tax_point_filed_period_ack_required`, the message naming the
IRAS remedy, `details` carrying the SAME disclosure the P130 warning
carries (document_id/document_number, tax_point_moved_to, filed_period
{period_start, period_end, status, return_type}) — the refusal IS the
disclosure.

**B2 — the service gate.** `PaymentService.allocate(...,
acknowledge_filed_period: bool = False)`: when the crossing is not None
and the flag is False → raise the typed refusal (the transaction rolls
back — the allocation does not happen; the refusal body carries the
full filed-period disclosure); when True → the existing P130 path
unchanged (the move + the warning envelope + the audit row) with ONE
additive marker: the audit row's `new_data` gains
`"acknowledged": True` (the operator explicitly confirmed the F7
duty — the trail distinguishes the acknowledged move from a silent
one). The `initial=True` internal path passes the caller's flag
through (`create_*_with_allocations` reads
`data.get("acknowledge_filed_period")`) — no bypass hole.

**B3 — the wire surfaces.** Three serializers gain the optional
`acknowledge_filed_period = serializers.BooleanField(required=False,
default=False)`: `BulkAllocationSerializer` (the bulk-allocate
endpoint), `PaymentReceiveSerializer` + `PaymentMakeSerializer` (the
create-with-allocations paths). The views pass the validated flag
through (`PaymentAllocateView`, the receive/make views). Additive —
the no-flag request behaves as today until the crossing fires.

**B4 — the web confirm-retry.** The zod schemas
(`paymentReceiveInputSchema`/`paymentMakeInputSchema` +
the allocate payload) gain the optional `acknowledge_filed_period`
boolean; the hooks (`useReceivePayment`, `useMakePayment`,
`useAllocatePayment`) pass it; BOTH payment forms
(`receive-payment-form.tsx`, `make-payment-form.tsx`) catch the typed
409 (the ApiError carries the typed code) → render the confirm dialog
(the filed period + the F7-remedy copy, the P130 toast's wording)
→ retry with the flag. The acknowledged retry's warning toast still
fires (the P130 surface unchanged).

**B5 — the tests (RED first).** Backend
`tests/banking/test_filed_period_ack_p134.py`: the crossing
allocation WITHOUT the flag → 409 + the typed code + the
details-carrying disclosure + NO allocation row landed (the rollback
pin); WITH the flag → 200/201 + the warning envelope + the audit row
carrying `acknowledged: true`; the create-with-allocations path both
shapes (the receive form's own route); the no-crossing world unchanged
(the flag never required — the additive contract). Web vitest: the two
forms' typed-409 confirm-retry flows (the dialog renders the filed
period; the retry carries the flag; the success toast rides).

### C. The audit-emit metrics seam (audit 2's M-02 rider)

**C1 — the counters.** `common/audit_metrics.py`: a process-local
counter registry — `emit_total`, `emit_failed`, `emit_failed_critical`
(+ a monotonic `snapshot()` accessor). NO DB writes from the metric
path (the observability-outage trap: the metric must survive the DB
outage it measures — a DB-backed counter dies with the outage;
process-local + the health surface is the honest seam for this stack,
which has no Prometheus today).

**C2 — the emit() wiring.** `AuditEventLog.emit()` records the outcome
into the counters (success → total; failure → total + failed; the
critical failure → +failed_critical) — one line on each branch, the
fail-open/fail-closed doctrine untouched.

**C3 — the health surface.** `config/urls.py::health_check` gains the
additive `"audit_emit"` block: `{"total": N, "failed": M,
"failed_critical": K}` (the snapshot at answer time; the healthy AND
the unhealthy bodies both carry it — the emission counters are
meaningful even when the DB is down, which is exactly the outage class
they measure). The alerting convention: an operator (or the Docker
healthcheck / any uptime poller) alarms on `failed` > 0 growth — the
seam the audit asked for, on the endpoint the deployment already
polls. The unauthenticated-surface doctrine holds: aggregate counts
only, no payloads, no org identifiers.

**C4 — the tests (RED first).** `tests/core/test_audit_emit_metrics_p134.py`
(the health-test RequestFactory conventions): RED — the health body
carries the `audit_emit` block (today: absent → RED); a forced emit
failure (the cursor mocked to raise — the P13 test's patch pattern)
increments `failed` while the row lands nowhere; the critical failure
increments `failed_critical`; a successful emit increments `total`; the
unhealthy body ALSO carries the block (the outage-shape pin). The
counters reset between tests (the registry's `reset()` for test
isolation).

### D. The Docker-stack review round + the docs + corpus batch

**D1 — the Docker-stack review (the standing ask).** The four
deployment files (`apps/backend/docker-compose.yml`,
`apps/backend/docker-initdb/02-test-db.sh`,
`apps/backend/backend_api_service_docker.sh`,
`apps/backend/tests/check_docker_health.py`) re-reviewed against the
P93–P133 posture; any genuine defect repaired with the in-step gate
pin updates (the schema-header pin inside the p110 gate moves to
v1.2.30). The live build-and-boot proof stays deferred (no Docker
daemon in this sandbox — the P11/P93 constraint, verified standing).

**D2 — the docs + corpus batch.** The P134 plan (this file) · the
CHANGELOG entry · the manifest bump (backend 2266 → 2266+N, web 939 →
939+M, e2e 81 unchanged, badge recompute) + the corpus surfaces
(README badge/suites/Backend Suite row; CLAUDE Frontend row; PAD Test
Coverage row; DEPLOYMENT expected-count; the sandbox skill §8
numbers) · the AGENTS/CLAUDE heads (CLAUDE 2.131.0) · DEPLOYMENT (the
P134 revision preamble + **the §13 ladder rung v1.2.29 → v1.2.30**) ·
the API guide (the typed 409 + the `acknowledge_filed_period`
parameter + the health `audit_emit` block — an addendum) · both
posters' counts · the worklog + the session_279 log. The
`.env.example` sweep re-proves zero drift (NO new env key this
sprint).

## 2. The work items (TDD, RED-first)

- **A —** the RED app-role timeout suite → the GREEN rung v1.2.30
  (the two ALTER ROLE SETs + the header + the changelog + the §13
  ladder row + the in-step pins + the p110 pin) + the PDF time-budget
  tripwire.
- **B —** the RED filed-period-ack suite (backend + web) → the GREEN
  typed refusal + the flag plumbing (three serializers + the service
  gate + the acknowledged audit marker) + the web confirm-retry on
  both payment forms.
- **C —** the RED metrics suite → the GREEN counters + the emit wiring
  + the health `audit_emit` block.
- **D —** the Docker review round + the docs + corpus batch (manifest
  bumped FIRST) + the verification matrix + the screenshots (the
  session-279 pair) + the worklog + the session_279 log.

## 3. The verification gate (POST-change, the full table)

**The schema refresh mechanics (the §4 discipline):** the live dev DB
(`ledgersg_dev`) gets the two ALTER ROLE SET statements directly (the
rung, never the full file — the §13 ladder warning); the test DB
carries them via the suite's own load path; both re-verified by the
timeout tests themselves (the live `pg_roles`/`SHOW` probes).

pytest full ×2 (**2266+N**) · vitest **939+M/939+M** (the two payment
forms' confirm-retry flows) · tsc 0 · eslint 0 errors / 0 warnings ·
ruff 0 tree-wide · mypy ratchet **682≤823 — ZERO growth** (the touched
modules type clean; the new test modules typed) · **e2e:full 81/81 ×2**
(the `/tmp/backend.log` truncation before each run, the §7a/§9 lesson —
TRUNCATE, never rm; the e2e payment flows carry no filed-period
crossing — the P130-era verification holds, re-proven live) ·
rls_smoke **13/13** (the app-role timeouts must NOT bite the smoke —
the bound is 30s/60s vs the smoke's sub-second queries; a live proof
row) · the corpus gate (manifest bumped FIRST) · the Docker static
gates (the p110 pin at v1.2.30) · the doc-truth gates (re-run AFTER the
doc batch) · the env sweep (zero drift — no new key) · the mobile-nav
probe (the NINETY-FOURTH verdict) · the screenshots (pixel-verified) ·
**schema v1.2.30** (the header + the changelog + the §13 ladder rung;
35 domain objects / 117 policies UNCHANGED — role-level guards only,
no DDL on any table).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs a
   daemon/network-equipped host with live Storecove AP credentials
   (the code half closed P119/P129; the receipt is the remaining
   proof).
2. **Audit 2's H-02** — MFA/TOTP/WebAuthn + step-up for
   filing/payments/exports + breach-corpus screening (the long-term
   register's head).
3. **The dev host-split cookie alignment** (audit 2's M-05) · the live
   Docker build proof (the no-daemon constraint, standing) · IRAS API
   filing (the long-term register).
4. **The F-05 deeper half** — a read-only-transaction doctrine for the
   PDF route (the audit's "SET with a short-lived transaction" option)
   is an architectural change to the C-03 middleware doctrine; the
   v1.2.30 role guards bound the risk today; registered, not faked.
