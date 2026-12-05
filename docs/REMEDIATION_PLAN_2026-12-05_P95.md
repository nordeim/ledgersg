# LedgerSG Remediation Plan P95: The Least-Privilege Contained Stack (the App-Role Serving Switch, Loopback-Only Ports, Authenticated Redis, Env-Driven Secrets, Digest-Pinned Images + the Beat Container's Missing Tables) + the Statutory-Currency Truth (the F5 Base-Amount Query, the PINT-SG Identity) + the RLS Fail-Closed Repair (Membership-Based Policies + the Early User Context)

**Date:** 2026-12-05 (session 209/210)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-04_P94.md` (executed at `c512c92f`, pushed; `session_209.md` added the P94 transcript)
**Inputs validated this session (a FULLY-REBUILT stack — the sandbox was wiped to the bare image; PG 17 re-installed rootless via `docs/setup_pg_z.sh`, Redis 7.2.5 rebuilt from source, the venv + node_modules + chromium-1208 reinstalled, both databases re-loaded from `database_schema.sql` at 31 tables / 103 policies, both dev servers up, the canonical demo substrate bootstrapped):** the two independent audit reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-05_1.md` — findings A01–A21 + I01–I03;
`docs/Independent_Code_Review_Audit_Report_2026-12-05_2.md` — findings H-01…H-03, M-01…M-08, L-01…L-05, R-01…R-10, I-01…I-03),
each finding re-verified against the live tree BEFORE this plan was written.

## 0. The baseline (reproduced BEFORE any change, on the rebuilt stack)

| Gate | Result |
| --- | --- |
| pytest (run ×2) | **1423P / 0F / 0S ×2** (47.45s + 34.87s) |
| mobile-nav audit | **17/17** — the THIRTY-SECOND consecutive sprint, no TailwindCSS v4 bug |
| The suites' configs | `apps/web/vitest.config.ts` + `apps/web/playwright.config.ts` present and live (845/845 + 63/63 per the manifest; re-proven POST-change per the standing convention) |
| p83 probe / env sweep / tsc / eslint / ruff / mypy / vitest / e2e:full | in-flight at plan time (P94-identical tree — the P94 POST-change numbers are the expectation; re-proven POST-change per the convention) |

**The sandbox still has NO Docker daemon** — the P11/P93/P94 honesty continues: every
container-path change is verified by the standing static/stack gates, `bash -n`, the
health check's `--self-test`, and the daemonless exit-2 SKIP contract; the live
build-and-boot proof stays registered for a daemon-equipped host.

## 1. The audit validation (every finding re-verified against the live tree)

### 1.1 CONFIRMED (executed/read this session — the P95 execution set)

- **A01 CONFIRMED (High):** `calculation_service.get_f5_box_amounts` sums
  `dl.line_amount` / `dl.gst_amount` (DOCUMENT currency; the query at ~L203) while
  `base_line_amount` / `base_gst_amount` (schema L1120–1121) are stamped at approval
  (`journal_service.py:546–563`) — the base columns exist, are populated, and are never
  read by the F5 path. The SQL function `gst.compute_f5_return` (L1787+) DOES read
  them — two F5 implementations, two truths.
- **A02 CONFIRMED (High, F5 side):** the RS seed row (`f5_purchase_box 5, f5_tax_box 7`,
  `is_reverse_charge TRUE`) flows into the purchase branch which feeds Boxes 5/7/14
  only — **no Box 6 output tax and no Box 1 inclusion for the RC value** (IRAS: the
  Box 14 value is included in Box 1; RC output tax is accounted in Box 6). The
  GL-posting half (self-assessed output/input entries) is a separate seam.
- **A03 CONFIRMED (High):** `xml_mapping_service.py` L57–58 sets
  `profile_id = "urn:peppol:pint:billing-1@sg-1"` (PINT-SG requires
  `ProfileID = urn:peppol:bis:billing`); `TAX_CATEGORY_MAP` (L21–28) emits the generic
  codes `S/Z/E/O/K` — the Singapore list is `SR, SRCA-S, SRCA-C, SROVR, SROVR-RS,
  SROVR-LVG, SRRC, SRLVG, ZR, ES33, ESN33, DS, OS, NA, NG`; `RS → "K"` is the EU
  intra-community code. Also A19 confirmed at L262: `float(tax_code.rate)`.
- **A04 CONFIRMED (High):** schema L3513/L3552/L3593 — the NULL-context read-all branch
  on `core.organisation`, `core.user_organisation`, `core.role`
  (`USING (core.current_org_id() IS NULL OR …)`). The middleware
  (`tenant_context.py`) sets NO context at all on non-org-scoped authenticated paths
  (the org-list route) and verifies membership BEFORE any context is set — the
  NULL-branch is load-bearing for today's flows, which is exactly why the fix must
  ship the early user context together with the membership-based policies (T4).
- **A05 CONFIRMED (High):** `docker-compose.yml` serves the API as `DB_USER: ledgersg`
  (the `POSTGRES_USER` superuser — FORCE RLS is inert for superusers), publishes
  5432/6379 on ALL interfaces, runs Redis with no auth, hardcodes `DEBUG: "true"` +
  an insecure `SECRET_KEY`; `base.py:127–131` defaults `DB_USER/DB_PASSWORD` to
  `ledgersg/ledgersg`; `production.py` gates the SECRET_KEY but has NO superuser-role
  guard.
- **A06 CONFIRMED (High):** `invoice_pdf.html` renders `TOTAL ({{ org.base_currency }})`
  with `{{ document.total_incl }}` (document currency); `_get_pdf_context`
  (`document_service.py:1145–1172`) supplies no base-*/rate values.
- **A07 CONFIRMED (Medium):** `journal_service.py:326` — `line_rate =
  money(exchange_rate)` (4-dp quantiser) while the document basis stamps use the full
  6-dp `doc_rate` (NUMERIC(12,6)); the JPY 1,000,000 @ 0.009123 case diverges by
  S$23.00 between the document base columns and the GL.
- **A08 CONFIRMED (Medium):** `journal.prevent_mutation` (schema L2299–2317) pins only
  `entry_number/entry_date/narration/source_type/source_id/posted_by` — `reference`,
  `posted_at`, `fiscal_period_id` and the `is_reversed/reversed_by_id` pair remain
  mutable (the auditor's P8 probe verified the cross-tenant `fiscal_period_id` move
  live).
- **A12 CONFIRMED (Medium):** `document_service.py:760` guards on
  `getattr(org, "gst_dereg_date", None)` — no such column exists anywhere in the
  schema: dead code, silently not enforced.
- **A19 CONFIRMED (Low):** `float(tax_code.rate)` at `xml_mapping_service.py:262`;
  `assert` for control flow at `payment_service.py:1212`.
- **H-03 PARTIALLY REFUTED (the bounds EXIST):** `reconciliation_service.import_csv`
  already caps at 5 MB (P16/BE-L4) and 10,000 rows (P19/X-M2) — the auditor's
  "no bound observed" is stale; the remaining gaps are the double-pass parse and the
  absent duplicate-contract. **Refuted portion documented; the dedupe contract
  registered forward.**
- **L-01/L-02 CONFIRMED (Low):** `FROM python:3.12-slim` floats (Dockerfile:20);
  `postgres:16-alpine` + `redis:7-alpine` float in the compose; testing CORS is
  allow-all with credentials (contained, registered).
- **The NEW finding (this session's own audit — the P94 beat container cannot boot):**
  schema v1.2.5 §15c deliberately omits the `django_celery_beat` tables
  ("no beat in the documented runtime" — L4148), but P94 added the beat service with
  the pinned DatabaseScheduler (`CELERY_BEAT_SCHEDULER`,
  `config/settings/base.py:295`). On a fresh volume the beat container crash-loops
  (`relation … django_celery_beat_* does not exist`). The P94 static gates could not
  see this (no daemon); the live-build register now has a named defect.

### 1.2 REGISTERED FORWARD (validated, deliberately not executed this sprint — the P96+ register)

- **A02's GL half** (self-assessed output/input postings for RC), **A09** (role-hierarchy
  checks), **A10/H-01** (the `(code, date) → rate` resolver + effectivity rejection —
  the seam is confirmed: `document_service` uses whatever rate the chosen row carries;
  the fix touches the document-creation contract and deserves its own RED-first sprint),
  **A11** (F5 Boxes 9–12/15 capture + 16–21 schema), **A13** (audit-trail breadth),
  **A14** (account security), **A15/H-02** (AP-secret encryption + SSRF allow-list),
  **A16** (per-line GST on the PDF), **A17** (exact-balance + the FX rounding-difference
  line — pairs with A07's fuller design), **A18** (number allocation at approval),
  **A20** (backend CSP enforcement), **A21** (doc-integrity surfaces), **H-02**,
  **H-03-remainder** (dedupe), **M-01** (SECRET_KEY default removal), **M-02–M-08**,
  **L-02/L-04/L-05**, **I01–I03**.

## 2. The plan (TDD, RED-first)

### T1 — the Docker least-privilege stack (the headline; the user brief + A05 + L-01 + the beat fix)

New standing gate `apps/backend/tests/security/test_docker_backend_stack_p95.py`
(RED-first, ~6 tests), extending the P93/P94 contracts (their constants move WITH the
truth — the living-contract convention):

1. `test_compose_serves_as_the_least_privilege_app_role` — the parsed api/celery/beat
   environment carries `DB_USER: ledgersg_app` (NOT the superuser) and a
   `DB_PASSWORD` sourced from the environment; the db block no longer contains any
   literal superuser credential line (the anchor stays credential-free).
2. `test_compose_publishes_infrastructure_ports_on_loopback_only` — 5432 and 6379 are
   bound `127.0.0.1:…` (the API port 8000 stays the served surface).
3. `test_redis_requires_authentication` — the redis service command requires a
   password (`--requirepass`), `REDIS_URL` carries it, and the compose redis
   healthcheck authenticates.
4. `test_secrets_and_debug_are_env_driven` — `DEBUG` defaults to `"false"`;
   `SECRET_KEY` is `${…:?…}`-required (no insecure literal in the file).
5. `test_images_are_digest_pinned` — postgres/redis/python base references carry
   `@sha256:` digests.
6. `test_beat_container_finds_its_tables + 03-app-role.sh` — §15c creates the
   `django_celery_beat` tables (granted to `ledgersg_app`), and
   `docker-initdb/03-app-role.sh` sets the app-role password from the environment
   (cluster-wide, both databases) with the documented parity default.

**The fixes:**

- `docker-compose.yml`: the app-role env switch (DB_USER/DB_PASSWORD via the anchor),
  `POSTGRES_APP_PASSWORD` on the db service, loopback-only 5432/6379, redis
  `--requirepass ${REDIS_PASSWORD}` + authenticated healthcheck, `DEBUG: "${…:-false}"`,
  `SECRET_KEY: "${…:?…}"`, digest-pinned images.
- `database_schema.sql` §15c: the `django_celery_beat` DDL (rendered from the pinned
  package's own migration — `manage.py sqlmigrate django_celery_beat 0001` — the
  SQL-First doctrine's framework-table precedent), `CREATE TABLE IF NOT EXISTS`,
  granted to `ledgersg_app`; schema banner + §20 changelog **v1.2.6**.
- `docker-initdb/03-app-role.sh`: `ALTER ROLE ledgersg_app PASSWORD :'pw'` from
  `POSTGRES_APP_PASSWORD` (default the schema's parity password) + the grant sweep for
  post-initdb-created tables (the §15 default-assumes doctrine), echoed.
- `tests/check_docker_health.py`: the redis container's health expectation stays the
  container status (unchanged) but the self-test fixtures gain the app-role parity
  (the env contract note); `--self-test` still PASS daemonless.
- `backend_api_service_docker.sh` **v2.2.0**: `up` generates `.docker.env` (a random
  SECRET_KEY + the parity defaults) and passes `--env-file` when present; `.docker.env`
  git-ignored; the smoke credentials stay env-overridable.
- The P93/P94 gates' living constants move (DB_USER=ledgersg_app, the env contract
  gains REDIS_PASSWORD, the version pattern v2.x).

### T2 — A01/A02(F5 side): the F5 base-currency truth

- `get_f5_box_amounts` sums `base_line_amount` / `base_gst_amount` (the SGD
  reporting columns) — the Python path now MATCHES the SQL function's existing
  basis (two implementations, one truth).
- The purchase branch gains the RC contract: `is_reverse_charge` lines add the
  net value to **Box 1** (IRAS: the Box 14 value is included in Box 1) and the
  GST to **Box 6** (RC output tax), keeping Box 5/7/14 as today.
- Tests (RED-first): a USD sales invoice at a non-1.0 rate asserts every box in
  SGD (the document-currency boxes are the RED expectation); an RS purchase
  asserts Boxes 1/6/14; the tie-out test extends with the FX case.

### T3 — A03/A19: the PINT-SG identity repair

- `profile_id: "urn:peppol:bis:billing"` (the PINT-SG profile), customization
  unchanged (`urn:peppol:pint:billing-1@sg-1`).
- `TAX_CATEGORY_MAP` re-keyed to the Singapore list, every seeded code mapped
  (`SR→SR, ZR→ZR, ES→ES33, OS→OS, TX→SR, TX-E→…, BL→…, ZP→ZR, RS→SRRC` — each
  mapping chosen against the official PINT-SG codelist and documented inline);
  the unknown-code path FAILS CLOSED (a clear error, never the generic `O`).
- `float(tax_code.rate)` → `Decimal` (A19, same file).
- Golden tests (RED-first): one per seeded category asserting the emitted
  `cbc:TaxExemptionReason`/category code + the ProfileID/customization pair.

### T4 — A04: the RLS fail-closed repair (policies + the early user context)

- `tenant_context.py`: after authentication, EVERY authenticated request opens the
  request transaction EARLY and sets `app.current_user_id` BEFORE the membership
  verification (the org context stays post-verification; non-org-scoped
  authenticated paths now carry the user context — currently they carry none).
- Schema v1.2.6 §17: the three NULL-context SELECT policies become membership-based
  (`user_id = core.current_user_id()` on user_organisation;
  `id IN (SELECT org_id FROM core.user_organisation WHERE user_id =
  core.current_user_id())` on organisation; the same membership clause + `org_id IS
  NULL` on role) — the pre-org routes (login/register) keep working because they
  never read tenant rows; org creation keeps working through the existing
  transaction-local `set_config` (P14/C-1) plus the now-set user context.
- Behavioral tests (RED-first, the `ledgersg_app` connection pattern from
  `test_rls_transaction_isolation.py:151`): NULL-context SELECT returns **zero**
  organisation/membership rows; the user context sees only their own; the
  register→login→create-org→list-orgs journey still passes as the app role
  (`scripts/rls_smoke.py` re-proven POST-change).

### T5 — A05 (code side): the superuser boot guard

- `production.py` (+ `service.py` if it doesn't inherit): a Django system check
  (`check_runtime_db_role`) that connects and queries
  `SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname = current_user` and
  raises `ImproperlyConfigured`-class errors on TRUE — mirroring the SECRET_KEY
  gate's shape, executed by the compose's own `manage.py check` before runserver.
- Test (RED-first): the check fires on a superuser-stubbed connection and passes on
  an app-role stub.

### T6 — A06 + A07: the FX presentation pair

- A07: a `rate()` 6-dp quantiser in `common/decimal_utils.py`; the journal line's
  `line_rate` uses it (the document basis already carries 6-dp). Test (RED-first):
  the JPY 1,000,000 @ 0.009123 entry's GL base equals 9,123.0000 (the 4-dp truncation
  yields 9,100 — the RED expectation).
- A06: `_get_pdf_context` gains `base_total_gst`, `exchange_rate`, `currency`;
  the template shows the TOTAL in the DOCUMENT currency, an explicit "GST in
  {base}" line + the exchange rate for non-SGD documents (SGD documents render
  unchanged). Test (RED-first): the rendered context/HTML for a USD invoice carries
  the SGD GST and the rate; the SGD invoice is byte-stable.

### T7 — A08: the journal-header immutability completion

- `journal.prevent_mutation` (schema v1.2.6) additionally pins `reference`,
  `posted_at`, `fiscal_period_id`; `is_reversed` may only move false→true and
  `reversed_by_id` only from NULL to the reversal entry that itself carries
  `reversal_of_id = OLD.id`; `org_id` stays RLS-pinned.
- Test (RED-first, the app-role probe pattern): the four mutation probes now raise;
  the legitimate reversal flow (posting a reversal entry) still flips the pair.

### T8 — A12: the deregistration guard goes live

- Schema v1.2.6: `core.organisation` gains `gst_dereg_date DATE` (nullable); the
  Organisation model mirrors it; `document_service.py:760`'s guard becomes live
  code. Test (RED-first): a deregistered org cannot issue a GST invoice dated
  after the dereg date (the column today is the getattr no-op).

### T9 — A19 (the assert): `payment_service.py:1212`

- The type-narrowing `assert` becomes an explicit typed exception (the bandit B101
  finding) with the same impossible-by-construction contract; mypy stays green.

### T10 (stretch — executes only if it lands cleanly RED-first): A10/H-01's effectivity slice

- Document-creation validates the chosen tax code's `effective_from/to` against the
  document date (a 7%-row on a 2026 invoice is rejected). Tests: the historical-rate
  rows (7/8/9%) behave. The full `resolve_rate(code, date)` seam stays P96-registered.

### T11 — the corpus manifest + the docs batch

- `scripts/status_manifest.json` moves with the new test count (the P84 gate); the
  six surfaces + badge move in the same commit.
- `docs/DEPLOYMENT.md` — the Docker route block (the least-privilege switch, the
  `.docker.env` flow, digest pins) + §4's v1.2.6 numbers + §16's P95 entry; the
  fresh-host walkthrough re-validated top to bottom (the user brief's ask).
- `API_CLI_Usage_Guide.md` — the 3.29.0 header + the P95 addendum (the F5
  base-currency change is the user-visible one: box amounts are now SGD for FX
  documents).
- Both posters, README (the Docker rows + the P95 milestone), AGENTS.md (the P95
  block), CLAUDE.md (2.93.0), the sandbox runbook §8, `worklog.md`, and
  `docs/session_210.md`.
- `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` — updated to this
  session's experience (the full-wipe rebuild path, this time from a bare image).
- `.env.example` — the sweep re-verification (zero drift expected; the compose-side
  `REDIS_PASSWORD`/`POSTGRES_APP_PASSWORD` are CONTAINER-side variables, not
  code-read ones — the honest note lands in the report).

### T12 — the screenshots (session 210 → 784–791)

The canonical pair: `node scripts/capture-screenshots-session.js 210` +
`python3 scripts/verify-screenshots-session.py 210` — the 8 standing surfaces, numbered
784–791 (640 + (210−192)×8). The substrate compactor runs FIRST; no suite overlaps
the capture window.

### T13 — the final gates (all POST-change)

pytest ×2 (the moved count) · vitest · tsc 0 · eslint 0/0 · ruff 0 · mypy (the
596/823 ratchet holds — moved only if the new code is fully typed) · e2e:full ·
mobile-nav 17/17 + translate (sequential) · the corpus gate · the P95/P94/P93 gates ·
the brief gate · the schema-doc gate (v1.2.6) · the runbook truth gate · the p83
probe · the env sweep · npm audit + pip-audit · the screenshots pixel-verified ·
`scripts/rls_smoke.py` against the dev servers POST-change.

## 3. The validation of this plan against the codebase (performed before execution)

- A01: the base columns exist (schema L1020, L1120–1121), are stamped at approval
  (journal_service L546–563), and the Python query never reads them (read in full).
- A02: the RS seed row + the purchase branch read in full (the box contract above
  is the code's own mapping vocabulary).
- A03: the map + the ID pair read in full; the seeded code list is exactly
  `SR/ZR/ES/OS/TX/TX-E/BL/ZP/RS` (+ the historical 7/8% rows).
- A04: the three policies read in full (L3513/3552/3593); the middleware read in
  full — the early-user-context restructure keeps the C-03 transaction doctrine
  (the same atomic-opened-here pattern the unauthenticated branch already uses);
  the P14/C-1 set_config in `create_organisation` (read in full) keeps the INSERT
  path viable; `core.user` carries no RLS SELECT policy (login is view-level — the
  fix's scope is exactly the three tables).
- A05: the compose read in full (the anchor, the published ports, the superuser
  serving); §15 provisions `ledgersg_app` with the grants the serving switch needs
  (L3118–3152 + §15c public grants) — the rls_smoke 13/13 history proves the request
  surface works as the app role.
- The beat finding: schema L4148 documents the omission; base.py:295 pins the
  DatabaseScheduler — the crash-loop is a two-fact deduction, gated statically.
- A08: the trigger read in full; the reversal flow's UPDATE shape verified during
  execution (the allowed-transition design comes from the reversal service's own
  write pattern).
- A12: `grep gst_dereg_date` → exactly the dead guard (no column, no model field).
- The schema ladder: `test_schema_gates_p18.py` + `test_no_schema_doc_drift_p91.py`
  pin v1.2.5 — both move with the v1.2.6 bump (the P91 doctrine).
- The corpus gate surfaces: manifest + README intro/badge/row + CLAUDE/PAD rows +
  runbook §7 note + this file's §0 — all move in the same commit.

## 4. The open decisions (resolved here, per the sprint's standing authority)

1. **The app-role switch keeps the parity password as the container default**
   (`CHANGE_ME_IN_PRODUCTION`) — the 13 RLS tests and the runbook's documented
   convention depend on it; the compose documents the override (`POSTGRES_APP_PASSWORD`).
   A non-parity default would break the documented test contract for zero security
   gain in a loopback-bound dev stack.
2. **`SECRET_KEY` becomes compose-required with an orchestrator-generated
   `.docker.env`** — NOT a hardcoded literal (A05) and NOT silently defaulted (the
   generator makes the safe path the easy path); `.docker.env` is git-ignored.
3. **Redis auth lands in the container stack** (loopback-only + `--requirepass`):
   the same contained environment is the cloud-deployment path the audit flagged;
   the sandbox Redis stays passwordless (loopback-only, the runbook's own shape) —
   the compose env is self-contained.
4. **Digest pins are resolved live at execution** from the registries (postgres /
   redis / python) and pinned in-tree; if registry access fails from the sandbox the
   pins stay tagged and the gate registers the gap honestly.
5. **The beat DDL is rendered from the pinned package's own migration**
   (`sqlmigrate django_celery_beat 0001`) — hand-writing it would drift from the
   pinned model set; the SQL-First §15c framework-table precedent is the doctrine.
6. **A02 executes its F5 half only** — the Box-1/Box-6/Box-14 contract is
   self-contained and testable; the GL self-assessment postings are a coherent P96
   unit (half-fixing them risks an unbalanced partial posting — worse than a
   documented gap).
7. **A04 ships policy + middleware together** — either alone breaks the app (the
   org-list route reads memberships with no context today); the pair is one atomic
   change, re-proven by rls_smoke + the suite.
8. **No new vitest/playwright tests are manufactured** — the sprint's findings live
   in the backend/container tree (the P94 honesty doctrine); the suites stay
   configured and green, re-proven POST-change, and any frontend-relevant surface
   (the PDF is backend-rendered) lands in pytest.
9. **The schema version moves to v1.2.6** (beat tables + gst_dereg_date + the §17
   policies + the §11c trigger) — one bump, one changelog step, one doc set.
10. **No Docker build happens in this sandbox** (no daemon — the P93/P94 ceiling):
    the gates, `bash -n`, the self-test, and the schema-load proof (the v1.2.6 file
    loads cleanly into a scratch database, 31+ tables / 103 policies) are the
    verification; the live build-and-boot proof stays registered.
