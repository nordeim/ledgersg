# REMEDIATION PLAN — 2026-12-19 — P256: the 2026-12-19 audit cohort's validated High/Medium waves (link-cash 500 · refresh RLS fence · coverage wiring · dashboard parity · critical audit · settlement truth)

**Session 518.** The wave's register rows, validated against the
current tree at `119950ce` (P255 pushed at `65eaa15a`; above it only
the owner's audit-report commits and the Hostinger deploy-status
docs — no application code moved).

## §0 The standing context

P255 closed the z-mirror refresh validation (backend 4434, vitest
1343, e2e 86 — the 55th mobile-nav proof; badge 5863, schema v1.2.87,
census 48/157). The P255 register left standing rows:
**REGISTERED** — the NEXT mirror refresh (P255+ tree), the coverage
ledger's WEB surface (P249's row: the member CoverageDialog — closed
by P250), the plain-read window retirement; **IGNORED** — the
dev/demo-posture family per the owner's standing instruction (the
z_sandbox dev environment stays as-is).

**The new material this wave (the seven 2026-12-19 audit reports + the
2026-12-19_4/5 cohort, reconciled against the 2026-12-18_4/5 pair):**
nine reports, deduplicated by root cause into the register below.
Every row was re-validated at the current tree this session before
inclusion — the dev/demo-posture family (published dev SECRET_KEY,
DEBUG mirror, shared demo Owner, plaintext transport, demo credentials)
stays **IGNORED** per the owner's standing instruction (the mirror is
an intentional dev/demo environment).

## §1 The validated register (the deduplicated waves)

### Wave A — `LSG19-H01`/`LSG21-H01`/`LSG22-H01`/`_7 M2`: the link-cash 500

**VALIDATED LIVE (this session, before any fix):** a well-formed
`POST /api/v1/{org}/gst/returns/{ret}/allocations/{alloc}/link-cash/`
returned **HTTP 500 internal_error** on the local dev stack (the probe
run `scripts/audit_red_probes_v2.py` — org created, garbage allocation
UUID, valid payment_id shape). Root cause at source: the URL converters
(`<uuid:org_id>`, `<uuid:return_id>`, `<uuid:allocation_id>`) hand the
view `uuid.UUID` objects, and `GSTAllocationLinkCashView.post`
(`apps/gst/views.py:610-611`) re-wraps them with `uuid_mod.UUID(...)` →
`AttributeError: 'UUID' object has no attribute 'replace'` on EVERY
call. The view also accepts `return_id` but never passes it to
`link_cash_evidence` (no return-ownership scoping). The P245 module
tests the service directly, never the HTTP view — the class the audits
name. **Fix:** drop the re-wraps (the URL converter already typed the
values), pass `return_id` through to the service and scope the
allocation lookup to it, add the HTTP-level APIClient tests (happy
path, wrong return, cross-org, invalid UUID, replay-idempotent).

### Wave B — `LSG19-H02`/`LSG20-H03`/`LSG21-H03`/`LSG22-M03`: the refresh-path RLS fence blindness

**VALIDATED TWO WAYS (this session):** (1) structurally — the backend
log shows the refresh transaction (`BEGIN → SELECT ... FROM
core.session_revoke`) with **no `set_config('app.current_user_id')`**
anywhere in the path (the unauthenticated non-org route carries no
GUC — the TenantContextMiddleware returns early for
`/api/v1/auth/`); (2) at the DB — as `ledgersg_app` the FORCE RLS
policy `user_id = core.current_user_id()` hides every session_revoke
row (0 visible without the GUC, 1 with it, proven with a live probe
row). The dev server only sees the row because it connects as the
superuser `ledgersg` (RLS bypass) — the audit's exact blind spot.
**Fix:** in `refresh_access_token`, set the transaction-local
`app.current_user_id` from the VERIFIED token's `user_id` before the
SessionRevoke lookup — the `mfa_service.set_login_user_context`
house pattern (P179) — and add an `ledgersg_app`-role HTTP regression
test (login → refresh R2 → logout R1 → refresh with R2 must answer
401 `refresh_revoked`). The sibling-refresh resurrection the audits
reproduced live on the tunnel cannot reproduce on the authoring dev
stack (superuser); the regression is proven at the DB level via the
app-role connection (the `test_rls_transaction_isolation` precedent).

### Wave C — `LSG19-H03`/`LSG19-M02`/`LSG20-H02/M02`/`LSG21-H02`/`LSG22-H02/M02/M05`/report 4 `GST-01..GST-05`: the coverage ledger's operational gaps

**VALIDATED AT SOURCE (this session):** (a) `build_coverage_ledger`
has **zero non-test callers** (grep: definition + docstring only) —
approved invoices/transmissions never populate
`gst.invoicenow_coverage_document`, so the GET reads an empty ledger
(the audits' live E05d `rows=0`); (b) `declare_document` parses
`date.fromisoformat` / `Decimal(str(...))` / `datetime.fromisoformat`
WITHOUT typed validation — malformed input escapes `CoverageError`
and crashes 500 (live-proven by the audits); the error envelope is
`{detail, code}` instead of the house `{error:{code,message}}`; only
`FILED` is blocked (not `AMENDED`/`EXPIRED`); there is no
period-membership check on `document_date`; (c) `_earlier_of(doc.due_date,
...)` raises TypeError on a NULL due_date; `_supply_type` maps every
zero-GST document to `ZERO_RATED` (exempt/out-of-scope indistinct);
(d) the manual-declaration evidence can be overwritten by a rebuild
(the update_or_create defaults). **Fix:** wire `build_coverage_ledger`
idempotently at the F5 compute seam + the coverage GET read (the
P144 read-only discipline honored: the GET builds INSIDE its own
atomic block AFTER the read-only marking — the build is a write, so
the GET triggers it through a separate connection-safe service call
OUTSIDE the read-only transaction — the honest shape is: the view
builds FIRST (its own atomic), then reads), add a strict DRF
serializer for the POST (typed dates/decimals/enums + unknown-field
rejection + period-membership), the house error envelope, block
FILED/AMENDED/EXPIRED, guard the NULL due_date (`doc.due_date or
doc.issue_date`), and preserve manual evidence on rebuild (never
overwrite a non-null evidence_ref with None). The IRAS deadline-rule
rework (actual-filing-date arm) and the tax-code supply-type
classification are REGISTERED as the P257 follow-on (the audits' own
recommendation order: "Resolve GST-01/GST-03 before scheduling
builds" — the wiring lands with the filing_due_date arm this wave;
the actual-filing-date arm needs the filed-state seam the F5 file
flow owns).

### Wave D — `LSG19-M01`/`LSG20-M01`/`LSG21-M02`/`LSG22-M01`/report 4 `FIN-02`/report 7 `M4`: the dashboard's sibling-query parity

**VALIDATED AT SOURCE (this session):** `query_revenue_ytd` (P243's
fixed shape) includes `OVERDUE` and nets `SALES_CREDIT_NOTE`, but the
two siblings — `query_revenue_mtd` (`dashboard_service.py:229-242`)
and `query_gst_threshold_status` (`:420-448`) — still filter
`status__in=["APPROVED","PARTIALLY_PAID","PAID"]` only and never net
credit notes. The audits' live proof: `revenue_ytd` 1300.00 vs
`current_turnover` 1500.00 on the demo org (a 200.00 credit note
un-netted). **Fix:** apply the exact ytd netting + OVERDUE filter to
both siblings (the shared helper the audits recommend), with
regression tests that create an overdue invoice + a credit note and
assert all three surfaces agree.

### Wave E — `LSG19-M03`/`LSG20-M03`/`LSG21-M04`/`LSG22-M08`: the account-unlock critical audit fail-open

**VALIDATED AT SOURCE (this session):** `_emit_account_audit(user,
action, *, critical=False)` (`auth_service.py:1090-1119`) accepts
`critical` and NEVER passes it to `AuditEventLog.emit(...)`, and the
`except Exception` swallows every emission failure — a `critical=True`
caller (the unlock path) gets a silent no-op parameter. The P243 test
module mocked the wrapper itself, masking the gap. **Fix:** pass
`critical=critical` to the emitter and re-raise when `critical=True`
(the `_emit_mfa_audit` precedent), and update the P243 module to
patch `AuditEventLog.emit` (the audits' own remedy).

### Wave F — `LSG19-M04`/`LSG20-M04`/`LSG21-H04`/`LSG22-M04`/report 4 `FIN-01`/report 7 `H5`: the settlement cash-truth arm

**VALIDATED AT SOURCE (this session):** `get_settlement_position`
(`return_service.py:4808-4852`) computes `linked_sum` from the
ALLOCATION amounts (not the evidence amounts) — a S$1 payment linked
to a S$1,000 allocation counts S$1,000 toward CASH_RECONCILED; and
`if not linked_rows: cash_state = "DECLARED_SETTLED"` fires even for
OUTSTANDING/PARTIAL returns (the unpaid case is mislabelled); the
currency guard covers `payment_id` only (not the bank_transaction's
account currency). **Fix:** reconcile from the evidence amounts (the
`min(allocation, evidence)` per-row reconciled figure — the audit's
named remedy), return `"UNPAID"` for the no-evidence OUTSTANDING/
PARTIAL posture, extend the currency guard to the bank-transaction
branch, and add the `.select_related` for the linked FKs (the N+1
tail). The DB-level composite-FK/invariant backstops (the audits'
deeper ask) are REGISTERED as the P257+ schema-family decision — this
wave closes the service-truth arm the audit's named remedy covers.

### The carried/IGNORED rows (reconciled, not this wave's code)

- **The dev/demo-posture family** (all nine reports' C01/H04/H05-class
  rows: published dev SECRET_KEY, DEBUG mirror, plaintext HTTP, shared
  demo Owner, MFA off, dev envelope keys, build_sha provenance) —
  **IGNORED** per the owner's standing instruction: the tunnel pair is
  the intentional dev/demo environment; no z_sandbox env changes.
- **The migration-runner assurance family** (report 7 C1/H1: the
  multi-rung apply scripts' interrupted-run stamping risk, the
  upgraded-vs-fresh audit routine drift) — **REGISTERED** as the P257+
  decision (the report's own acceptance gate: immutable per-rung SQL
  + ordered-history checks + the routine-diff assertion; the wave is
  its own schema-adjacent family, not a same-wave rider).
- **The F7 calendar-anniversary question** (report 7 H2: 1825-day
  elapsed vs the calendar anniversary; the IRAS 31-Dec-2028 worked
  example) — **REGISTERED** for the P257 planning (a statutory-rule
  decision needing the primary-source re-read; the boundary test
  family is named).
- **The MFA step-up availability parity** (report 4 MFA-01 / report 7
  M5 / `LSG19-L04`: the step-up path's separate counter rule, the
  consecutive-+1-skew edge) — **REGISTERED** (the P253 family's own
  residual; the audits ask for a documented policy decision, not a
  same-wave patch).
- **The idempotency race-fallback fingerprint check** (`LSG22-M06` /
  report 7 M3) — **REGISTERED**: the fallback row's fingerprint must
  be compared before returning it (a small seam; rides Wave F's
  module as its own row if the diff stays honest).
- **`LSG19-L01` act()/DialogTitle warnings, `LSG19-L02` inactive-orgs
  in the lister, the README wording rows (`LSG22-L04`)** — noted,
  lower precedence; the org-lister row rides Wave D's module family.

## §2 The TDD modules (one per wave, RED-first)

| Module | Rows | The RED claim |
|---|---|---|
| `tests/gst/test_link_cash_http_p256.py` | a1 happy-path HTTP 201; a2 wrong-return scoping refusal; a3 cross-org refusal; a4 invalid-UUID payment_id 400 (not 500); a5 replay idempotent | a1/a4 were RED (500) pre-fix — the live probe proves it |
| `tests/security/test_refresh_rls_fence_p256.py` | b1 the refresh service sets the GUC before the SessionRevoke lookup (the log/SQL assertion); b2 the app-role HTTP regression (R2 after logout(R1) → 401 refresh_revoked, executed through the app-role connection seam); b3 the source-scan row (the set_config call present in refresh_access_token) | b1/b3 RED pre-fix (no set_config in the path); b2 RED only under the app role (the DB-level proof) |
| `tests/peppol/test_coverage_wiring_p256.py` | c1 the F5 compute seam builds the ledger (approved invoice in period → row exists); c2 the coverage GET populates on first read; c3 the strict serializer rejects malformed dates/decimals/enums with 400 (never 500); c4 the house error envelope; c5 the NULL due_date guard; c6 the manual-evidence preservation on rebuild; c7 the FILED/AMENDED/EXPIRED block | c1-c7 RED pre-fix (0 rows, 500s, the envelope drift) |
| `tests/reporting/test_dashboard_sibling_parity_p256.py` | d1 revenue_mtd nets the credit note + includes OVERDUE; d2 query_gst_threshold_status the same; d3 the three-surface agreement assertion | d1/d2 RED pre-fix (the live 1300-vs-1500 shape) |
| `tests/security/test_account_audit_critical_p256.py` | e1 the critical flag reaches AuditEventLog.emit (patched at the emitter); e2 critical=True re-raises on emission failure; e3 the non-critical path stays fail-open | e1/e2 RED pre-fix (the inert parameter) |
| `tests/gst/test_settlement_cash_truth_p256.py` | f1 the evidence-amount truth (S$1 payment on S$50 allocation → shortfall surfaced, NOT CASH_RECONCILED); f2 the UNPAID posture for the no-evidence OUTSTANDING return; f3 the bank-transaction currency guard; f4 the select_related query-count | f1/f2/f3 RED pre-fix |

## §3 The corpus re-pin (post-wave)

The manifest P256/session_518 (backend 4434 → 4434+N, vitest/e2e
hold, badge 5863+N); CHANGELOG 3.99.89; the version cells; the README
badge + rows; the AGENTS/PAD matrices; the CLAUDE cell; the TESTING
tail; the DEPLOYMENT §7 comment; the poster's family; the docker
runner expect-lines + the z-summary's counts; the API guide's P256
addendum (the coverage POST's new strict-serializer shape + the
link-cash's honest 400 family); the sandbox setup skill's rebuild
lessons (this session's full-rebuild story: the PG data dir did NOT
survive this recycle — the full initdb + schema load path walked
clean); session_518.md + the P256 completion report + the worklog.

## §4 The standing rows (re-proof)

- **The mobile-nav row (the 56th proof)**: the agent-browser live
  check at 375px + the e2e:full 86/86 + the source discipline (the
  shell.tsx standalone-`translate` row — verified present this
  session).
- **Both mypy ratchets cold** on the rebuilt venv (the P255 lesson):
  tests 3432; product 0/0.
- **The vitest/playwright configs**: present and re-verified this
  session (the ratchet floors unchanged).
- **The env sweep**: `.env.example` parity re-run after any knob
  addition.

## §5 The register after this wave

- **CLOSED (expected)**: the link-cash 500; the refresh RLS fence;
  the coverage ledger's operational wiring + strict POST; the
  dashboard sibling parity; the account-unlock critical audit; the
  settlement cash-truth arm.
- **REGISTERED**: the coverage deadline's actual-filing-date arm +
  the tax-code supply-type classification (P257); the migration-runner
  assurance family; the F7 calendar-anniversary decision; the MFA
  step-up parity; the DB-level settlement backstops; the NEXT mirror
  refresh (standing).
- **IGNORED**: the dev/demo-posture family (the owner's standing
  instruction).
