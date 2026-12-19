# REMEDIATION PLAN — P263 (2026-12-19, session 532)
## The audit-reports-11–15 validated remediation — the settlement-view truth, the coverage semantics, and the migration provenance

| Item | Value |
|---|---|
| Input | The five NEW independent audit reports `docs/Independent_Code_Review_Audit_Report_2026-12-19_{11,12,13,14,15}.md` (each read in full, every code-level finding re-validated at source in THIS sandbox before admission — see §1), reconciled against the seven prior reports via each report's own reconciliation tables. `skills/` excluded from checking/testing/compilation. |
| Base | `7269e420` (main @ origin; the five report commits over `ee164b29` "z-sandbox deploy and test") |
| Standing register honoured | P260/P261/P262 completion reports re-read: **every wave item COMPLETE**; the only REGISTERED forward item was "the NEXT z-mirror refresh (standing; Docker unavailable in the authoring sandbox)" — this session re-arms it after remediation. The dev/demo-posture family stays **IGNORED** by the owner's standing instruction (z_sandbox dev env settings intentionally deployed as demo: JWT fallback key, DEBUG pages, plain-HTTP 200, public /admin/, shared demo Owner, non-Secure cookies, CORS dev allow-list inert knob, report-only API CSP, Next dev serving — reports 12/13/14's C01/C02/H01/H04/H04/M05/M06 family). |
| Doctrine | TDD RED → GREEN → REFACTOR for every code change (a failing test first, the fix second); SQL-First (no makemigrations); all fixes at the source, never a weakened guardrail; the corpus-count surfaces re-pinned after (manifest + README ×4 + CLAUDE + PAD + DEPLOYMENT §7 + the z-sandbox SKILL §0.1 sentence). |
| Standing gate at base | pytest **4489** (first-run 4488 passed + 1 environmental failure: the p244 a3 apply-path stamp row — the fresh-boot initdb load does not carry the apply-path hash until armed, exactly the z-sandbox runner's own "P244 ledger arming" step; armed → 10/10, the suite's honest 4489) · vitest **1343/1343** (165 files) · tsc 0 · eslint 0 · census **48/157 both DBs** at **v1.2.87** |

---

## 0. The validation ledger (the five reports × this sandbox — every finding re-checked at source before admission)

| Report finding | Severity | Validated at source in THIS sandbox | Disposition |
|---|---|---|---|
| R14 **AUDIT-H01** settlement view drops all cash fields | High | **CONFIRMED** — `apps/gst/views.py` `GSTReturnSettlementView.get` builds an explicit dict WITHOUT `cash_state`/`linked_sum`/`unlinked_amount`/`unmatched_cash`/`cash_shortfall`/`reconciled_cash` and without `linked_*` on allocation rows; the service (`return_service.py:4860–4868`) returns them; the web `settlement-dialog.tsx` + `use-reports.ts:442–457` render them (permanently null over HTTP) | **Wave A1** |
| R11 **FIN-01** / R15 **GST-01** signed bank debit doubles shortfall | High | **CONFIRMED** — `return_service.py:4798–4843`: `ev = a.linked_bank_transaction.amount` (negative for debits per `bank_transaction.py:35–40` "Positive = credit in, Negative = debit out") flows straight into `reconciled += ev`; a −100 debit on a 100 liability yields reconciled −100, shortfall 200, `PARTIAL_CASH_LINKED`. No direction/void/currency gate at the read; journal arm counts the full allocation unconditionally | **Wave A2** |
| R11 **DB-01** / R12 **C02** apply_p243 sends comments not DDL + wrong census | Critical (upgrade path) | **CONFIRMED** — `apply_p243_rung.py:159` requires `"48/157"` immediately after the five riders (which add NO table/policy; a .81 baseline holds 45/150 — the script aborts on its own census gate); the P259 "fix" broke the genuine .81-upgrade shape | **Wave F1** |
| R11 **DB-02** / R12 **C02** / R15 **DB-02** stamp/probe fail-open family | High | **CONFIRMED** — `_stamp_schema_rung.py:_header_version()` stamps the schema FILE's current header (v1.2.87), never the rung being applied; `apply_p249_rung.py` parity probe uses an incomplete routine identifier (42883) and skips comparison on probe failure; `apply_p253_rung.py` iterates DDL then seed without stopping on a failed first command; `apply_p245_rung.py` prints stamp errors as warnings | **Wave F2/F3/F4** |
| R15 **DB-01** / R14 **M06** no apply_p258_rung for held volumes | High | **CONFIRMED** — P258's three composite FKs exist in `database_schema.sql:10084–10139` (fresh loads carry them) but no `scripts/apply_p258_rung.py` exists; an upgraded volume reaches "1.2.87" labels with three single-column FKs | **Wave F5** |
| R11 **GST-01** / R12 **H02** / R14 **H03** / R15 **GST-02** deadlines: doc-date pre-filing, no filing-time rebuild | High | **CONFIRMED** — `_coverage_deadline` pre-filing = `_earlier_of(doc.due_date, filing_due_date)` (payment terms, not the statutory outer bound); `build_coverage_ledger` is called ONLY at the F5 compute seam (`return_service.py:1576`); `file_return` (sets `filed_at` at :2465) never rebuilds; the SQL column comment (:1294 + :12507) still documents the superseded document-due rule | **Wave B2** |
| R11 **GST-02** / R12 **H03** / R14 **H02** / R15 **GST-03** ZR → EXEMPT | High | **CONFIRMED** — `_supply_type`: for a ZR line (`is_gst_charged=True`, `rate=0`) the `rate > 0` test never sets `gst_charged_any` and never clears `exempt_all` → `EXEMPT`; OS/OP lines (`is_gst_charged=False`) also land `EXEMPT` | **Wave B1** |
| R11 **GST-03** / R12 **H05** / R14 **M03** / R15 **GST-04** timestamp-only SUBMITTED | Medium | **CONFIRMED** — `_row_status`: `if row.evidence_ref or row.submitted_at: return "SUBMITTED"` | **Wave B3** |
| R12 **M01** / R14 **M03** `?return_id=not-a-uuid` → 500 | Medium | **CONFIRMED** — `peppol/views.py:_get_return` feeds the raw string to `qs.filter(id=return_id)` → unhandled `ValidationError` → 500; a well-formed foreign return raises `UnauthorizedOrgAccess` (403) instead of the 404 shape | **Wave B4** |
| R15 **API-01** channel vocabulary mismatch | Medium | **CONFIRMED** — `declare_document` accepts `OTHER`; the DB CHECK on `gst.invoicenow_coverage_document.channel` permits only `PEPPOL`/`NON_PEPPOL` → an OTHER declaration dies at INSERT (500 class) | **Wave B5** |
| R11 **OPS-01** / R12 **H04** AP onboarding fields silent no-op | Medium | **CONFIRMED** — `PeppolSettingsSerializer` declares only enabled/participant/provider/retry/auto_transmit; PATCH with AP url/key/legalEntityId returns `updated_fields: []` (plain DRF drops undeclared keys) | **Wave B6** |
| R11 **MFA-01** / R12 **L01** / R14 **M05** / R15 **MFA-01** step-up replay divergence | Medium | **CONFIRMED** — login (mfa_service.py:921) uses `_replay_refused(device, matched)`; `step_up` (:1025) still pre-checks `matched <= device.last_used_counter` — the P257 "ONE policy" docstring overstates the code | **Wave C** |
| R14 **M01** / R11 **FIN-02** race fallback outside a savepoint | Medium | **CONFIRMED** — `record_allocation`: the `IntegrityError` handler's `GSTSettlementAllocation.objects.filter(...).first()` runs inside the OUTER atomic block with no inner savepoint → PostgreSQL 25P02 aborted-transaction `InternalError` instead of the typed race answer | **Wave A3** |
| R14 **M02** refresh `else`-branch clears the GUC before the fence read | Medium | **CONFIRMED** — `auth_service.py:544–551`: the `else` arm's `with transaction.atomic():` closes before `SessionRevoke.objects.filter(...).exists()` — outside middleware (no outer ATOMIC) the transaction-local `app.current_user_id` is gone → FORCE RLS reads 0 rows as `ledgersg_app` | **Wave D1** |
| R14 **M04** settlement residuals (bank currency, select_related, journal leg, re-pointing) | Medium | **CONFIRMED at source** — link-time currency guard is payment-only (:4643–4659); `get_settlement_position` reads `a.linked_payment`/`a.linked_bank_transaction` per row (N+1); the journal arm contributes the full allocation with no cash-leg measurement; the append-only trigger permits re-pointing a non-null `linked_*` | **Wave A2** (read-side direction+currency+journal-leg + select_related); the SQL trigger re-pointing guard **REGISTERED** (needs its own DDL rung + trigger family review) |
| R13 **H02** / R14 **L01** / R12 **L03** org list returns deactivated orgs | Low/High(escalated) | **CONFIRMED** — `organisations.py:98` filters membership only | **Wave D2** |
| R12 **M06** dashboard fail-open → `SAFE` zeros | Medium | **CONFIRMED** — `dashboard_service.py:184–213`: the broad except returns `_get_empty_dashboard()` with `gst_threshold_status: "SAFE"`, zero revenue, zero GST | **Wave E1** |
| R12 **M05** threshold ≠ statutory turnover | Medium | **Reasoned at source** — trailing-365 sales sum, not the IRAS retrospective/prospective tests | **Wave E2 (label+docs)** + REGISTER the statutory turnover monitor |
| R12 **M02** coverage applicability/cohort decision absent | Medium | **Reasoned** — every F5 compute builds rows; no per-org mandate state | **REGISTERED** (needs an evidence-backed org-level decision model + versioned IRAS rule set — a P264+ product wave) |
| R12 **M03** / R15 **PERF-01** one-sided completeness + unbounded builder | Medium | **Reasoned** — `missing_source_rows` compares source refs only; the builder scans ALL org transmissions + per-document row reads/writes in one transaction | **Wave B7** (prefetch/batch the read path) + REGISTER the two-way reconciliation |
| R11 **GST-04** F7 request can span the cutoff | Medium | **Reasoned** — both paths gate at creation; a request's own lifetime may outlive the horizon | **REGISTERED** (the reports' acceptance requires tax-owner confirmation of exception policy) |
| R11 **DOC-01** / R15 **DOC-01** docs conflicts | Low | **CONFIRMED** — `docker/README.md:125,142` carry .58/42/141 stale rows vs :25–40's .87/48/157; `README.md:1877` IGDS wording vs the guide's approved/non-approved split; the SQL deadline comments | **Wave G** |
| R12 **L02** / R13 **L02** operator docs overstate closures | Low | **CONFIRMED** — API guide rows claiming filed-rows re-materialisation, one TOTP policy, migration parity-before-stamp | **Wave G** (rewritten with this wave's real closures) |
| R14 **L02** vitest `act()` warnings | Low | Observed in prior runs | **REGISTERED** (test hygiene; no behavior defect) |
| R11 **MFA-01** consecutive-skew second jump | Medium | Reasoned | rides **Wave C** (the stamp overwrite condition) |

**Ignored by owner standing instruction (dev/demo posture, NOT this wave):** the published JWT fallback key, DEBUG/admin/plain-HTTP exposure, non-Secure cookies, shared demo Owner without MFA, Next dev serving/`unsafe-eval`, CORS dev knob, API CSP report-only, `build_sha` lag (report-only commits). These are the intentional z_sandbox demo-environment settings; the z_sandbox dev env configuration is NOT changed by this wave.

---

## 1. The wave's own validation method (how §0 was produced)

Every row above was re-checked in this sandbox against `7269e420`: the cited source spans were read directly (`apps/gst/views.py`, `apps/gst/services/return_service.py`, `apps/peppol/services/coverage_service.py`, `apps/peppol/views.py`, `apps/core/views/organisations.py`, `apps/core/services/mfa_service.py`, `apps/core/services/auth_service.py`, `apps/reporting/services/dashboard_service.py`, `scripts/apply_p{243,249,245,253}_rung.py`, `scripts/_stamp_schema_rung.py`, `database_schema.sql` comments + the live DB CHECK constraint via psql), the arithmetic defect was traced by hand through the `get_settlement_position` cash block, and the environmental p244 a3 failure was reproduced and explained (the initdb load is not the apply path until armed — the z-sandbox runner's own documented step). Where a report's claim could NOT be confirmed at source it is labelled Reasoned and REGISTERED rather than coded.

## 2. The remediation waves (executed in this order)

### Wave A — the settlement cash truth, end to end (High)
- **A1 — the view.** `GSTReturnSettlementView.get` serializes the six P245/P256 cash fields (`cash_state`, `linked_sum`, `unlinked_amount`, `unmatched_cash`, `cash_shortfall`, `reconciled_cash`) + `linked_payment_id`/`linked_bank_transaction_id`/`linked_journal_entry_id`/`linked_at` per allocation row. RED: a routed `APIClient.get` test asserting every field on `GET /settlement/` (the reports' own acceptance — service-only tests and mocked frontend tests both missed the gap).
- **A2 — the arithmetic.** `get_settlement_position`: evidence admission gates direction + void + currency: a `PAYMENT` allocation expects an outgoing movement (a bank debit, negative; a `MADE` payment), a `REFUND` expects an incoming credit; wrong-direction/voided/mismatched-currency evidence contributes ZERO to `reconciled_cash` (it keeps the row `PARTIAL_CASH_LINKED` — the reports' `LINKED_UNVERIFIED` doctrine in the existing vocabulary); magnitude still capped `min(allocation, evidence)`; the journal arm keeps the explicit-assertion doctrine (documented) but no longer counts UNPOSTED journal entries. `.select_related("linked_payment", "linked_bank_transaction")` kills the N+1. RED rows: debit-direction, credit-on-payment (zero contribution), voided payment (zero), bank currency mismatch (zero), partial, excess, refund-positive, journal.
- **A3 — the savepoint.** `record_allocation`: the `create()` gets an inner `with transaction.atomic():` so the `IntegrityError` fallback lookup runs on a live transaction. RED: the existing race rows stay green + the new savepoint row (a simulated IntegrityError then a readable fallback query).

### Wave B — the InvoiceNow coverage semantics (High)
- **B1 — `_supply_type` dispatch.** Classify by the tax code's OWN identity (the F5 box family), never amount/rate inference: codes `ZR`/`ZP`/`ME` (or `f5_supply_box == 2`) → `ZERO_RATED`; `ES` family (`ES`/`ES33`/`ESN33`/`EP`, box 3) → `EXEMPT`; `OS`/`OP` → `OUT_OF_SCOPE`; any charged line with rate > 0 → `STANDARD_RATED`; mixed documents → the explicit mixed verdict (not a collapse). RED: pure ZR row, pure ES33 row, pure OS row, mixed SR+ZR row (the reports' golden fixtures, against the SEEDED codes).
- **B2 — the statutory deadline.** Pre-filing: the deadline is the `filing_due_date` (the provisional outer bound — payment terms leave the rule); post-filing: `min(filed_at.date(), filing_due_date)` (the P257 pair). `file_return` re-materialises the ledger in the same transaction (the filing seam calls `build_coverage_ledger`), and `declare_document` derives the deadline through the same helper. The stale SQL column comments (`:1294`, `:12507`) are corrected in the schema file (comment-only, the P252 docs-only precedent — NO rung bump; census holds 48/157). RED: pre-filing row (filing due, not doc due), early-filing row (min(filed, due)), on-time row, the filed-return rebuild row.
- **B3 — the evidence states.** `_row_status`: a timestamp without `evidence_ref` is `DECLARED`, never `SUBMITTED`; `SUBMITTED` requires the evidence reference (the AP/IRAS id). The payload grows `submission_evidence` fields. RED: timestamp-only row, ref-only row, ref+timestamp row.
- **B4 — the typed 400/404.** `_get_return`: `return_id` is parsed as UUID (typed 400 `coverage_invalid_return_id` on malformed); a well-formed but foreign/unknown return returns the 404 shape (not 403). RED: malformed-uuid GET row, unknown-return GET row (both routed).
- **B5 — the channel vocabulary.** `declare_document` accepts only `PEPPOL`/`NON_PEPPOL` (the DB CHECK's own set — `OTHER` is a typed refusal, never a 500-at-INSERT). RED: the OTHER refusal row.
- **B6 — the AP onboarding fields.** `PeppolSettingsSerializer` gains write-only `access_point_url` (HTTPS-only, host allow-list), `access_point_api_key` (write-only, never rendered), `access_point_legal_entity_id` (numeric string) — the PATCH no-op closes. RED: the write row (updated_fields carries them, read-back is redacted), the HTTP-URL refusal row.
- **B7 — the builder's read path.** `build_coverage_ledger` prefetches `lines__tax_code`, scopes the transmission scan to the period's own document ids, and bulk-reads the existing rows (the N+1/per-document lookup family). RED: query-count row (assert ≤ the bounded count at N documents).

### Wave C — the MFA step-up parity (Medium)
`step_up` uses the SAME `_replay_refused` decision as login; a second consecutive future-jump re-stamps the skipped window (the `is None` condition removed). RED: the +1-skew-then-step-up row, the double-jump row, the replay row (consumed code still refused at both arms).

### Wave D — the auth fence + the org list (Medium)
- **D1:** the `refresh_access_token` else-branch moves the `SessionRevoke` read INSIDE the atomic block. RED: the else-branch row (the fence read runs with the GUC set).
- **D2:** `GET /organisations/` filters `is_active=True` by default; managers may pass `include_inactive=true` (documented). RED: inactive-org-hidden row, include_inactive row.

### Wave E — the dashboard honesty (Medium)
- **E1:** the fail-open shape returns an explicit degraded state — `dashboard_state: "ok" | "degraded"`, the degraded payload carries `gst_threshold_status: "UNAVAILABLE"` (never `SAFE`), zero figures labelled degraded, a correlation id in the log. The web dashboard renders the degraded banner (it already handles unknown statuses honestly). RED: injected-failure row (never SAFE), healthy row (state ok).
- **E2:** the threshold metric is labelled the non-statutory rolling-sales indicator it is (payload field `gst_threshold_basis: "rolling_sales_non_statutory"` + API guide note); the statutory turnover monitor is REGISTERED for a future wave.

### Wave F — the migration-runner provenance (High for held volumes)
- **F1:** `apply_p243_rung.py` asserts the ERA census: 45/150 after its own riders on a .81 baseline (the documented interrupted-run shape), 48/157 only when the baseline was already current — both paths tested.
- **F2:** `_stamp_schema_rung.py` stamps the RUNG VERSION the caller passes (new `--rung-version` arg; the apply scripts pass their own rung, never the file header).
- **F3:** `apply_p249_rung.py`: the parity probe uses the complete `audit.append_event` identity (regprocedure/pg_get_functiondef on the exact signature), comparison failure is FATAL (no warning-then-done), empty/multiple matches refuse.
- **F4:** `apply_p253_rung.py`: `PG_BIN` falls back to `shutil.which("psql")`; a failed DDL command aborts before the seed; the seed stamps through `_stamp_schema_rung` (F2's rung-versioned path).
- **F5:** NEW `scripts/apply_p258_rung.py` — the three composite FKs for held volumes: checks the three single-column FKs' presence, validates existing references, drops the single-column FKs, adds the `(org_id, linked_*)` composites inside one transaction with the parent `(org_id, id)` uniques, stamps v1.2.87-rung with its own postcondition probe; idempotent re-run safe. (No version bump — the rungs already end at 1.2.87; this is the missing transition script for the existing label, per the reports' "ship the transition" ask.)

### Wave G — the documentation truth (Low)
- **G1:** `docker/README.md` stale rows (125/142: .58/42/141 → the .87/48/157 pair); `README.md:1877` IGDS derivation wording aligned to the guide's approved/non-approved split.
- **G2:** `API_CLI_Usage_Guide.md` — the overstated rows (filed-rows re-materialisation → NOW TRUE at B2; the "one TOTP policy" → NOW TRUE at Wave C; migration parity-before-stamp → NOW TRUE at F3), plus the new settlement cash fields, the DECLARED state, the AP fields, the org list filter, the deadline rule.
- **G3:** the schema deadline comments (rides B2), the sandbox skill's §0.1 target sentence (re-pinned to the new counts).
- **G4:** the corpus surfaces re-pinned: `scripts/status_manifest.json` + README ×4 + CLAUDE + PAD + DEPLOYMENT §7 + the z-sandbox SKILL sentence + the poster row (the user's poster update rides this).

## 3. Out of scope (REGISTERED, with owners)

1. The z-mirror refresh itself (Docker unavailable in this sandbox — the standing REGISTER; the refreshed image carries this wave's code on the next `run_z_sandbox_tests.sh` cycle).
2. The dev/demo-posture family (owner-ignored).
3. The statutory taxable-turnover monitor (needs the IRAS retrospective/prospective tests as a service of its own).
4. The two-way coverage reconciliation + per-org applicability/cohort model + the versioned IRAS rule set (a product wave; needs owner product decisions).
5. The `enforce_allocation_append_only` re-pointing/correction-type SQL guard (its own DDL rung + trigger review).
6. The vitest `act()` warnings cleanup (test hygiene).
7. F7 request-lifetime vs statutory-horizon interplay (needs tax-owner confirmation of exception policy).

## 4. The gates after (the wave's own acceptance)

- pytest at the new count, 0 failed, 0 skipped (ZERO-SKIP doctrine), `--reuse-db --no-migrations`.
- vitest 1343+ (new frontend rows where the web surfaces change: the settlement dialog already renders the fields — a component test asserts the null-safety of the degraded dashboard state if changed), tsc 0, eslint 0.
- The corpus surfaces re-pinned and green (`test_no_status_corpus_drift_p84`, `test_corpus_pins_p234/p235`, the z-sandbox sentence).
- The schema census 48/157 holds (comment-only schema edit; `psql -f` reload verified).
- CHANGELOG entry (3.99.96) + worklog + session log + the docs batch (this file's own §5 register).
