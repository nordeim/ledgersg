# REMEDIATION PLAN — P226 — 2026-12-16 (session 456)

## The 2026-12-16 three-report wave — the P224 doctrine completion (fiscal-year tenancy + the same-transaction lineage seal) + the report-2 code-level rows (schema rung v1.2.69: +5 constraints/FKs, +1 column, +1 rewritten trigger, +7 privilege revokes; the census HOLDS at 42/141)

The head: `86036ebf` (the owner's audit-report commits — the three
`Independent_Code_Review_Audit_Report_2026-12-16_{1,2,3}.md` files; the
codebase unchanged since the P225 push `4d5dc3ce`). The environment was
rebuilt from scratch this session (rootless PG 17 via `docs/setup_pg_z.sh`,
Redis 7.2.5 from source, the backend venv, the web node_modules +
chromium-1208, both databases loaded from `database_schema.sql` at
v1.2.68 with the census pair verified 42/141, the P199 statutory
REVOKEs re-applied, the demo substrate bootstrapped, the :8000/:8001/:3000
trio up). The baseline re-verified BEFORE any change: **pytest 3878/3879
(1 fresh-DB failure — the T11 row's own fresh-volume bug, row F9 below)**
· **vitest 1314/1314** · tsc 0 · eslint 0 · ruff whole-tree 0 ·
**rls_smoke 17/17** · **mobile-nav 7/7 LIVE via the repo's own runner —
the FOURTEENTH consecutive proof, NO TailwindCSS v4 bug** (the mobile
navigation menu works as expected; the standing verdict holds).

## The three reports (reviewed + validated against the codebase this session)

Report 1 (LSG9-*, 17 findings), report 2 (LSG10-*, 21 findings), report 3
(LSG9-*, 17 findings) — all three NO-GO verdicts rest on the SAME five
pillars: the dev/demo posture family (the tunnel mirrors — IGNORED per
the owner's standing instruction), and four statutory-lifecycle
redesigns (F7 supersession, F8 creation route, payment reconciliation,
UEN claim-verification) that each need their own schema rung + ADR +
dedicated wave (the P216/P224/P225 register — STAY REGISTERED). The
actionable code-level rows validated at source this session and closed
by THIS wave:

| # | Finding (reports) | Severity | Validation this session | Fix (row) |
|---|---|---|---|---|
| F1 | `journal.entry.fiscal_year_id` tenant-blind + year/period mismatch possible (R1 LSG9-M01, R2 LSG10-M02 — probes N1/N2 reproduced live by report 2) | Medium | CONFIRMED at source: `database_schema.sql:1030` single-column FK; P224's composite family covers `fiscal_period_id` only | Schema rung v1.2.69 (a)+(b) |
| F2 | The P224 timestamp seal does not prove same-transaction lineage (R1 LSG9-M02, R2 LSG10-M03 — probes N4/N5 reproduced live: the t0/t1/t2 interleaving + a future `posted_at`) | Medium | CONFIRMED at source: `seal_line_insert` compares `posted_at` vs `pg_stat_activity.xact_start` — a parent posted LATER in another transaction passes the clock | Schema rung v1.2.69 (c) — the `posting_txid` lineage seal |
| F3 | Statutory GST rate + F5 box mapping editable in place by a tenant user (R2 LSG10-M01 — `PATCH {"rate":"0.05"}` → 200 live) | Medium | CONFIRMED at source: `TaxCodeService.update_tax_code`'s `setattr` loop + `TaxCodeUpdateSerializer.rate` declared | Python fix (P1) |
| F4 | Dashboard GST period + due date hard-coded to calendar quarters + day 30 (R2 LSG10-M06 — MONTHLY org mis-shown live) | Medium | CONFIRMED at source: `dashboard_service.py:90-111` + `:445-470` ignore `gst_filing_frequency`/`gst_prescribed_offset_months`; `return_service.py` carries the correct arithmetic | Python fix (P2) |
| F5 | Payment date off-by-one day in two read surfaces (R2 LSG10-L02 — `paid_at` renders the UTC instant `2026-12-09T16:00:00+00:00` for a `2026-12-10` SGT payment; the already-recorded message prints the UTC date) | Low | CONFIRMED at source: `get_payment`'s `obj.paid_at.isoformat()` + `{gst_return.paid_at:%Y-%m-%d}` on the UTC-stored stamp | Python fix (P3) |
| F6 | Box-13 variance false positive on out-of-scope supplies (R2 LSG10-L03 — a pure-OS org is forced through REVIEWED every period) | Low | CONFIRMED at source: `calculation_service.py` feeds `box13_document_basis` from supply boxes 1/2/3 only; OS (NULL supply box) revenue reaches the GL basis but not the document basis — a KNOWN reconciling item, not a divergence | Python fix (P4) + the SQL twin in the rung |
| F7 | Org creation silently ignores unsupported keys (R2 LSG10-L04 — `gst_filing_frequency` accepted-then-dropped) | Low | CONFIRMED at source: `OrganisationCreateSerializer` has no unknown-key refusal (the P223 settings-PATCH class, create path) | Python fix (P5) |
| F8 | Router hides module failures (`config/urls.py` `with suppress(ImportError)` — a broken `gst` import removes the whole module API while `/health/` stays green) (R2 LSG10-L05) | Low | CONFIRMED at source: `config/urls.py:272-292` | Python fix (P6) |
| F9 | **The P224 gate's T11 row fails on a FRESH test DB** (found by THIS session's baseline — the row's `SELECT id FROM core.app_user LIMIT 1` on a second connection returned no rows on the never-run suite; the prior sessions' DB carried committed residue) | Medium (test debt) | REPRODUCED: `TypeError: 'NoneType' object is not subscriptable` at `test_journal_insert_seal_p224.py:279` — 3878/3879 on the fresh DB | Test fix (P7) — the row builds its own committed `app_user` |
| F10 | 7 of 8 SECURITY DEFINER functions retain PUBLIC EXECUTE (R1 LSG9-L01, R2 LSG10-L01 — verified on a fresh load by report 2) | Low | CONFIRMED live: `has_function_privilege('public', …)` true for all but `resolve_enforced_mfa_bindings` (the P220 pair) | Schema rung v1.2.69 (d) — the P220 pattern ×7 |
| F11 | Canonical runner hides failing test identity behind tail-truncated output (R1 LSG9-L02 — the P225 refresh record's own "lost to the runner's tail-3 truncation") | Low | CONFIRMED at source: `docker/run_z_sandbox_tests.sh:301` `| tail -3`, `:313` `| tail -4` | Runner fix (P8) |
| F12 | Current-status drift outside the pinned README table (R1 LSG9-L03, R2 LSG10-L06, R3 LSG9-L04 — the AGENTS/PAD/CLAUDE headers say v1.2.67, the schema end banner says v1.2.14, the README footer says 2026-11-27/P17, the P224 plan heading says 42/144) | Low | CONFIRMED at source on every named surface | Docs fix (P9) + the corpus re-aim |

## The owner's standing IGNORE instruction (applied, unchanged)

The dev/demo posture family stays IGNORED — R1's LSG9-C01/H01/H02/M08,
R2's LSG10-C01/H01/H02/M04/M08, R3's C01/H01/H02/M07/L02/I03: the
`ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop` Cloudflare
tunnels are INTENTIONAL dev/demo/testing mirrors of the z_sandbox; no
dev-env setting, key, credential, tunnel posture or demo-credential
change this wave (the z_sandbox dev env is untouched). The JWT
runner-fallback chain, the development profile's envelope keys, the
shared demo credential and the mirror's rate-limit posture are all
deployment-posture rows on that family.

## The registered redesigns (NOT this wave — each needs its own rung + ADR)

F7 supersession/expiry/lineage (PR-19) · the F8 public creation route +
retained-asset completeness gates (PR-20) · append-only payment
reconciliation (PR-21) · UEN claim-verification/dispute handling
(PR-22) · four-eyes/privileged-MFA defaults (PR-23) · GitHub branch
protection + signed commits (R1 LSG9-L04 — an owner GitHub-settings
action, not a repo change). The M04 login-throttle mirror posture is
dev/demo family (the P193 knobs `Z_SANDBOX_TRUSTED_PROXIES` /
`RATELIMIT_IP_META_KEY` already exist; documented in
`docker/readme_cloudflare_tunnel_config.md`).

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Leg B)

### Schema rung v1.2.69 (the §13 ladder discipline: the rung lands at the schema file + BOTH live DBs, idempotent DO blocks, NOT VALID → VALIDATE)

**(a) The fiscal-year tenancy pair** (F1, the audit's own recipe):
- `core.fiscal_year` `UNIQUE (id, org_id)` — the composite parent key;
- `journal.entry` composite FK `(fiscal_year_id, org_id)` →
  `core.fiscal_year (id, org_id)` NOT VALID → VALIDATE — closes probe N1
  (an org-A entry carrying org B's fiscal year).

**(b) The period↔year pairing** (F1's N2 arm):
- `core.fiscal_period` `UNIQUE (id, fiscal_year_id)` — the pairing key;
- `journal.entry` composite FK `(fiscal_period_id, fiscal_year_id)` →
  `core.fiscal_period (id, fiscal_year_id)` NOT VALID → VALIDATE — an
  entry's period must belong to the entry's OWN fiscal year (closes
  probe N2: FY2025 paired with a Jan-2026 period of the same org).

**(c) The same-transaction lineage seal** (F2 — the `posting_txid` clock):
- `journal.entry` `ADD COLUMN posting_txid BIGINT NOT NULL DEFAULT
  txid_current()` — the entry's own posting-transaction identity
  (backfill: legacy rows carry the sentinel 0 — never appendable, which
  is the correct posture for already-posted entries);
- `journal.seal_line_insert()` REWRITTEN: a line may only join an entry
  whose `posting_txid` equals the CURRENT `txid_current()` — the
  t0/t1/t2 interleaving (N4: txn A starts, B posts+commits, A appends)
  and the future-`posted_at` shape (N5) are refused by IDENTITY, not by
  a clock; the service layer's single-transaction posting (entry + all
  lines in one `transaction.atomic()`, `journal_service.py:315/811`)
  passes untouched. The posted_at comparison is retired (subsumed);
  a NULL-`posted_at` branch stays unnecessary (`posted_at` is NOT NULL).

**(d) The definer EXECUTE hygiene** (F10 — the P220 pattern ×7):
- `REVOKE EXECUTE ON FUNCTION … FROM PUBLIC` for
  `audit.append_event(13 args)`, `audit.log_change()`,
  `core.claim_webauthn_credential(TEXT)`,
  `core.list_organisation_ids(BOOLEAN, BOOLEAN)`,
  `core.list_overdue_breach_org_ids()`,
  `core.purge_expired_pdpa_tokens(INT)`,
  `gst.list_inflight_transmission_pairs()` — each already carries an
  explicit `GRANT … TO ledgersg_app` (or rides the §15 blanket grant);
  the owner keeps EXECUTE implicitly as the loading superuser.

**(e) The `gst.compute_f5_return` SQL twin** (F6): the out-of-scope
document-sum joins the Python compute's `box13_out_of_scope` disclosure
— the variance subtracts the KNOWN reconciling item (one implementation
basis, one truth).

The census arithmetic: constraints/FKs/columns/triggers/privileges are
NOT RLS policies — the pair HOLDS at **42/141**; the only bumps are the
schema version header (v1.2.68 → **v1.2.69**) + the version-pin sweep
(the p110/p141/p103/p216/p107/p214 families) + DEPLOYMENT §13's ladder
row.

### Python fixes

- **(P1) Tax-code statutory write-once (F3):** `update_tax_code` refuses
  value-changes to the statutory family (`rate`, `f5_supply_box`,
  `f5_purchase_box`, `f5_tax_box`, `is_gst_charged`, `effective_from`,
  `effective_to`, `is_input`, `is_output`) on org-owned rows with the
  typed `statutory_field_immutable` 400 (a no-op resubmission of the
  identical value passes — idempotent PATCHes stay legal); `name`,
  `description`, `is_active` stay editable. The serializer keeps
  `rate` declared so the 0..1 range gate (P17/BE-M6) still fires FIRST
  — the p17 contract row stays green.
- **(P2) Dashboard period truth (F4):** a pure prescribed-period helper
  in `return_service` (`current_prescribed_period(frequency, offset,
  today)` — the same anchor arithmetic `create_return_periods` carries:
  MONTHLY calendar months, QUARTERLY the (m − offset) mod 3 anchor,
  due date the LAST day of the month following period end);
  `dashboard_service`'s two hard-coded blocks read the org's
  `gst_filing_frequency` + `gst_prescribed_offset_months` and call it.
- **(P3) Payment date honesty (F5):** `get_payment` renders
  `timezone.localtime(obj.paid_at).date().isoformat()` (the org-zone
  DATE the operator declared); the already-recorded message formats the
  localtime date.
- **(P4) Box-13 known reconciling item (F6):** `calculation_service`
  accumulates `box13_out_of_scope` (the SALES-side rows whose tax code
  carries NO supply box — the OS family) and the variance reads
  `gl_revenue − box13_document_basis − box13_out_of_scope`; the OOS
  figure rides the compute payload as a disclosed key (the
  `residual_input_tax` disclosure pattern).
- **(P5) Org-create unknown keys (F7):** `OrganisationCreateSerializer`
  rejects unknown payload keys with the typed 400 (the P223
  settings-PATCH class, create path) — `gst_filing_frequency` on create
  now names its remedy (the settings PATCH) instead of being dropped.
- **(P6) Router boot honesty (F8):** the seven `with suppress(ImportError)`
  blocks become try/except that LOG at ERROR and re-raise OUTSIDE tests
  (a broken module import fails the boot loudly; the test settings keep
  the tolerant shape) + a route-census smoke row pinning the mounted
  module prefixes.

### Test/runner fixes

- **(P7) The T11 fresh-DB self-sufficiency (F9):** the row's committed
  substrate on connection 1 INSERTs its own `core.app_user` row (email
  `p226-t11-<marker>@ledgersg.sg`) and removes it in the teardown — the
  row no longer depends on committed residue from earlier runs.
- **(P8) The runner's full-log teeing (F11):** `run_z_sandbox_tests.sh`
  tees the backend + web + e2e suites to timestamped artifacts under
  `docker/logs/` (complete streams), prints the failing-summary tail +
  exit code + the artifact path, and FAILS if the evidence log cannot
  be written — the tail-3 truncation class is gone.

### Docs fixes (P9)

The AGENTS/PAD headers + the CLAUDE Database row re-aimed to the
post-rung figures; the schema END banner (`LedgerSG v1.2.14 —
PostgreSQL 16 Database Initialization`) re-aimed to the live version;
the README footer's historical stamp refreshed with the
manifest-riding note; the P224 plan heading's `42/144` typo corrected
to the body's own 42/141; DEPLOYMENT §13's ladder row appended.

## The gate modules (Leg A — RED first, then GREEN)

1. `tests/security/test_journal_year_tenancy_seal_p226.py` — N1 (cross-
   tenant fiscal year refused), N2 (wrong-year period refused), N4 (the
   t0/t1/t2 interleaving refused — two connections), N5 (future
   posted_at refused — two connections) + the controls (the service
   posting path, the reversal service, the P224 four probes' family
   stays green, the legacy-sentinel rule).
2. `tests/security/test_definer_privileges_p226.py` — no SECURITY
   DEFINER function in the domain schemas carries PUBLIC EXECUTE;
   `ledgersg_app` retains EXECUTE on the serving set (the census row).
3. `tests/gst/test_tax_code_statutory_immutability_p226.py` — a rate
   value-change on an org-owned row is the typed 400; a no-op resubmit
   passes; `name`/`description`/`is_active` still edit; the p17
   out-of-range contract stays green.
4. `tests/reporting/test_dashboard_period_truth_p226.py` — MONTHLY org:
   the calendar-month period + last-day-of-next-month due date;
   offset-QUARTERLY org (Dec–Feb): the staggered window; calendar
   QUARTERLY: unchanged; the due date is never day 30 of a 31-day month.
5. `tests/gst/test_box13_out_of_scope_p226.py` — a pure-OS period
   computes variance 0 (no REVIEWED forcing); the OOS disclosure rides
   the payload; a mixed SR+OS period keeps the SR basis intact.
6. `tests/core/test_org_create_unknown_keys_p226.py` —
   `gst_filing_frequency` on create is the typed 400 naming the
   settings PATCH remedy; the known keys still create.
7. `tests/gst/test_payment_date_honesty_p226.py` — the nested
   `payment.paid_at` renders the declared SGT date; the
   already-recorded message names the same date.
8. `tests/core/test_router_boot_honesty_p226.py` — the route census
   (every module prefix mounted) + the ERROR-log seam.

## The verification matrix (the wave's Definition of Done)

pytest (new total = 3879 + the P226 rows) · vitest 1314/1314 · tsc 0 ·
eslint 0 · ruff ×2 0 · rls_smoke 17/17 · mobile-nav 7/7 live (re-proven
BEFORE the rung lands) · the corpus family green (p84/p159/p178/p213/
p214/p216/p110/p141/p154/p160 + the P225 gate) · the census HOLDS
42/141 on both DBs · the §13 ladder applied to BOTH live DBs · the
schema end banner + AGENTS/PAD/CLAUDE/README rows re-aimed · the
manifest + badge re-aimed (backend 3879 → the new total) · the
screenshots set refreshed under `docs/screenshots/` · the
`.env.example` zero-drift check · the docs batch (CHANGELOG, this plan's
execution record, session_456, worklog) · commit + the SSH-wrapper push,
main only.

## The decision register (the open questions, decided)

- **The N5 `posted_at` forcing**: the audit's "trigger forces now()"
  arm is NOT taken — the txid identity seal already refuses every
  cross-transaction append regardless of the clock, and forcing
  `posted_at` would change the service layer's explicit
  `posted_at=timezone.now()` stamping contract for no additional
  security (the seal no longer reads the clock at all). Registered as
  the residual if a same-transaction timestamp-laundering shape ever
  surfaces.
- **The write-once no-op allowance (P1)**: an idempotent PATCH
  resubmitting the identical statutory value passes (not a change);
  only value-changes refuse. The audit's stricter "refuse any edit"
  reading would break legitimate client re-submissions for zero
  additional safety.
- **The box-13 shape (P4)**: the OOS figure is a NEW disclosed payload
  key (the `residual_input_tax` pattern), NOT a new DB column — the
  variance column's semantics become "the UNEXPLAINED divergence",
  which is exactly what the P208 gate consumes.

---

## The execution record (session 456 — the plan validated, then executed)

**Leg A (the gates, RED first):** the eight gate modules written and
proven RED on the unfixed tree for exactly the right reasons — the
N1/N2/N4/N5 probes COMMITted (the year tenancy + the clock seal's
interleaving/future shapes), the definer census read 7 PUBLIC-EXECUTE
offenders, the rate value-change returned 200, the MONTHLY dashboard
answered a calendar quarter + day 30, the pure-OS period read variance
10.00, `gst_filing_frequency` on create returned 201-then-dropped, the
nested `payment.paid_at` rendered the UTC instant, and the router's
`_include_org_module` seam did not exist. The controls (the service
posting path, the reversal, the no-op resubmit, the p17 range contract,
the known-key create, the top-level timestamp) stayed GREEN on the
unfixed tree — the regression guards pinned.

**Leg B (the rung, v1.2.69):** the schema file + BOTH live DBs (the
§13 ladder discipline): `uq_fiscal_year_id_org` +
`fk_entry_fiscal_year_org` + `uq_fiscal_period_id_year` +
`fk_entry_period_year` (NOT VALID → VALIDATE), the `posting_txid`
column (BIGINT NOT NULL DEFAULT txid_current(), the legacy backfill
sentinel 0), the REWRITTEN `journal.seal_line_insert` (the posting
IDENTITY, not a clock), and the definer REVOKE×7 + GRANT×7. Two
discoveries shipped inside the rung:

- **The `append_event` grant hole** — the revoke exposed that
  `audit.append_event` had NEVER carried an explicit `ledgersg_app`
  grant (the app-role writer path in
  `apps/core/models/audit_event_log.py` rode PUBLIC execute); the
  revoke-alone would have broken the audit writer. The explicit GRANT
  is the pair's second half (the P220 shape) — caught by the gate's
  own serving-role row.
- **The §13 idempotence exception class** — the P224-era
  `EXCEPTION WHEN duplicate_object` does NOT catch a re-applied
  UNIQUE constraint (`42P07 duplicate_table`, "relation already
  exists"); the v1.2.69 DO blocks catch both
  (`duplicate_object OR duplicate_table`), making the rung safely
  re-runnable (proven: the second application exits 0 on both DBs).

**The box13 SQL twin:** `gst.compute_f5_return` gains
`v_box13_out_of_scope` (the SALES-side no-supply-box document-sum) and
the variance line reads `v_box13 - v_box13_document_basis -
v_box13_out_of_scope` — one implementation basis, one truth with the
Python compute.

**Leg B (the Python rows):** the tax-code statutory write-once
(`statutory_field_immutable`, the service seam), the dashboard's
prescribed-period truth (`GSTReturnService.current_prescribed_period`
— the SAME anchor arithmetic `create_return_periods` carries; both
hard-coded blocks re-aimed), the payment-date honesty (the nested
surface renders the org-zone DATE; the message prints localtime), the
box13 OOS known-reconciling item (the `box13_out_of_scope` disclosure
+ the UNEXPLAINED-divergence variance), the org-create unknown-key
gate (the P223 class, create path), and the router boot honesty
(`_include_org_module` + `URLCONF_TOLERANT_IMPORTS` in testing.py +
the route census).

**The T11 fresh-DB fix:** the P224 gate's T11 row now builds its own
committed `core.app_user` in the substrate (the fresh-DB failure this
session's baseline caught — 3878/3879 on the never-run suite) and
removes it in the teardown.

**The runner evidence family:** `docker/run_z_sandbox_tests.sh` tees
the backend/web/e2e suites to `docker/logs/<stamp>/*.log`, prints the
failing-identity block + the artifact path on failure, and FAILS if
the evidence log cannot be written; `docker/logs/` is gitignored.

**The fallout re-aimed in-step:** the version-pin sweep (the v-prefixed
+ the bare-quoted pins, 36+13 files, v1.2.68 → v1.2.69); the
corpus bump `scripts/bump_status_corpus_p226.py` (badge 5279 → 5311,
backend 3879 → 3911; the README/AGENTS/PAD/CLAUDE/backend-README/
TESTING.md/DEPLOYMENT/API-guide/sandbox-SKILL/docker-family surfaces);
the poster (P226, v1.2.69, tile 5,311, the links re-aimed); the
Hostinger skill's end-state figures; the p213/p225/p160 gates re-proven
green. The historical narrative (the P224/P225 sentences in the
manifest note, the era comments in the pin files) keeps its own truth —
the sweep's historical corruptions were caught and restored.

**The final matrix:** pytest **3911/3911** (3879 + 32, the honest
arithmetic confirmed twice — the p186 reminder row is a one-off
ordering flake that passes in isolation and in the re-run) · vitest
1314/1314 · tsc 0 · eslint 0 · ruff whole-tree 0 · rls_smoke 17/17 ·
mobile-nav 7/7 live (the FOURTEENTH consecutive proof, re-proven BEFORE
the rung landed) · the census HOLDS 42/141 on BOTH live DBs + the
fresh scratch load (exit 0, 42/141, 0 PUBLIC-EXECUTE definers) · the
corpus family green.

**The standing register after this wave:** the four statutory redesigns
(F7 supersession, F8 creation route, payment reconciliation, UEN
claim-verification) + the filing-governance defaults + the GitHub
branch-protection owner action stay REGISTERED; the dev/demo posture
family stays IGNORED per the owner's standing instruction.
