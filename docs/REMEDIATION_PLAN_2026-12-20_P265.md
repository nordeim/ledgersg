# REMEDIATION PLAN — P265 (2026-12-20, session 536)

## The standing-register closure — the framework alignment, the tax-point basis, the linkage guard, and the runner honesty

| Item | Value |
|---|---|
| Input | The standing registers of P263 (`docs/REMEDIATION_PLAN_2026-12-19_P263.md` §3) + P264 (`docs/REMEDIATION_PLAN_2026-12-19_P264.md` §3), each item **re-validated at source in THIS sandbox against `155c2334` (post-P264)** before admission; the five audit reports 11–15 **re-validated end-to-end against the current tree by an independent pass** (every FIXED finding confirmed in code; the pass's two residuals are THIS wave's Waves D + F); the task's mandated deliverable batch (the test-suite configs, the screenshots, the .env.example, the DEPLOYMENT/API-guide/poster/sandbox-SKILL updates, the backend-Docker + docker/ series). `skills/` excluded from checking/testing/compilation. |
| Base | `155c2334` (main @ origin — the P264 completion + session_535) |
| Standing register honoured | **Django 6.0.11 → 6.1.4** (P264's explicit "its own wave P265+" row — the stubs-compat pre-flight run and green, below) · **N-08** (the tax-point period membership — the generate_f5 dependency analysis DONE, below) · **the allocation linkage re-pointing guard** (P263 §3 item 5; P264 closed only the coverage sibling) · **the vitest act() hygiene** (registered by P263/P264 twice) · the R11 DOC-01 + R15 DB-02 residuals the independent re-validation pass caught (below). The dev/demo-posture family stays **IGNORED** (the owner's standing instruction — the z_sandbox env is NOT changed by this wave). |
| Doctrine | TDD RED → GREEN → REFACTOR for every code change (a failing test first, the fix second); SQL-First (no makemigrations; the rung ladder carries the DDL, the banner moves v1.2.88 → v1.2.89); all fixes at the source, never a weakened guardrail; the corpus-count surfaces re-pinned after. |
| Standing gate at base | pytest **4573** · vitest **1343/1343** (165 files) · e2e **86/86** · tsc 0 · eslint 0 · census **48/157 both DBs** at **v1.2.88** · the mypy ratchets 0/0 + 3431/3431 · ruff ×3 0 · badge **6002** |

---

## 0. The validation ledger (the register + the re-validation pass × this sandbox at `155c2334`)

| Item | Severity | Validated at source in THIS sandbox | Disposition |
|---|---|---|---|
| **Django 6.0.11 → 6.1.4** | Strategic (register) | **ATTEMPTED IN-WAVE — BLOCKED UPSTREAM (the attempt's own evidence)**: the pip install itself succeeds, but **django-celery-beat 2.9.0 — the latest release on the 2026-12-20 index (`pip index versions`, pre-releases included) — pins `Django<6.1,>=2.2`** in its own METADATA (wheel inspected). With `django==6.1.4` + `django-celery-beat==2.9.0` the pyproject set becomes UNSOLVABLE (`ResolutionImpossible` — the fresh-host/container `pip install -e ".[dev]"` fails; the z-sandbox backend image build breaks). The ecosystem fact discovered: **Django 6.1 removed `RemovedInDjango61Warning`** (wheel's `django/utils/deprecation.py` inspected — the module ships `RemovedInNextVersionWarning` + the calendar-versioned `RemovedInDjango2028Warning`), so `pytest.ini`'s P264 error line must move to the forward family ON ANY future 6.1 bump. **The pivot**: the runtime pin holds 6.0.11 (blocker documented in pyproject + this register); the STUBS align to the runtime — django-stubs 5.2.9 (the Django 5.2 line — a pre-existing mismatch) → **6.0.9** (the 6.0 line, metadata-clean against 6.0.11). | **Wave A** (the stubs alignment + the documented block) |
| **N-08** coverage period membership reads `issue_date`, not the tax point | Medium | **IMPACT UNBLOCKED — the dependency analysis the register asked for, DONE**: `calculation_service.py:335` computes the F5 boxes on `COALESCE(d.tax_point_date, d.document_date)` (the IRAS earlier-of basis) and `return_service.py:2240-2253` (the staleness gate) already uses the SAME `period_basis` Q idiom. `coverage_service.py:230-234` filters `issue_date__gte/lte` alone — a document whose payment moved its tax point INTO the period (the IRAS earlier-of rule, the P179 scenario) sits in the F5 boxes but is MISSING from the coverage ledger (and the inverse). **The decision (this wave's own, per the open-question authority): the coverage ledger must mirror the return's own computation basis** — it exists to reconcile against the F5 return; a different date basis makes the reconciliation structurally inconsistent. The fix reuses the codebase's own established idiom verbatim — no new tax policy is invented. | **Wave B** |
| The allocation linkage **re-pointing** gap (R14 M04's residual; P263 §3 item 5) | High (DB integrity) | **CONFIRMED** — `database_schema.sql:9986-10035`: the P245 carve-out admits ANY status-unchanged UPDATE whose only drift is the `linked_*` family, including **value → different value (re-point)** and **value → NULL (unlink)**. The service seam already refuses re-linking (`cash_evidence_already_linked`, P245's typed refusal) — the DB trigger is the missing twin. P264's RUNG-2 closed only the COVERAGE sibling (`coverage_guard_manual_evidence`); the ALLOCATION sibling is the last row of the immutability family. | **Wave C** (rides the v1.2.89 rung) |
| **R15 DB-02 residual** — `apply_p245_rung.py` still fail-open on the stamp | Medium (upgrade path) | **CONFIRMED** — `scripts/apply_p245_rung.py:98-106`: a failed rung stamp prints `stamp warning: …` then `done — both databases carry v1.2.84` (exit 0), and the stamp call passes NO `--rung-version` (it stamps the schema FILE's current header — the exact F2 defect class the P263 wave fixed for p249/p253/`_stamp_schema_rung` but never for p245, which its own §0 named). The independent re-validation pass caught the miss. | **Wave D** |
| **R11 DOC-01 residual** — the two Wave-G rows P263 claimed but never landed | Low (doc truth) | **CONFIRMED** — `docker/README.md:125` ("the full v1.2.58 schema") + `:142` ("fresh volumes simply boot at v1.2.58, census **42 objects / 141 policies**") while `docker/docker-compose-z-dev-sandbox.yml:114` mounts the LIVE `database_schema.sql` (banner v1.2.88, census 48/157); `README.md:1876-1879` still says Boxes 18-21 "derives them for every filer" vs the guide's gated IGDS behavior (`API_CLI_Usage_Guide.md:4373-4388`). Git confirms neither P263 (`25c7dc7f`) nor P264 (`72bc0742`) touched these lines — the P263 Wave G1 claim was incomplete. | **Wave F** (the rows re-pinned to the live pair, riding this wave's own rung numbers) |
| **vitest `act()` warnings** | Low (test hygiene; registered twice) | **CONFIRMED** — 17 test files emit the family: "An update to X inside a test was not wrapped in act(...)", "A component suspended inside an `act` scope, but the `act` call was not awaited", and "The current testing environment is not configured to support act(...)". **Root cause validated**: `apps/web/src/__tests__/setup.ts` never sets `IS_REACT_ACT_ENVIRONMENT` (React 19.2.3 + RTL 16.3.2 + vitest 4.1.12 require the flag in the setup file); the remaining genuine wrap/await gaps surface after the flag lands. | **Wave E** |
| E111 boot drift gate compares `MAX(version)` vs the file header only | Low | **CONFIRMED as designed** (warning-level, not the object-set proof R11 DB-02 sketched) — no wave ever claimed it; the full object-set proof is a boot-time design change (needs its own checks-family review). Stays REGISTERED. | REGISTERED |
| The statutory turnover monitor · the two-way coverage reconciliation · the per-org applicability/cohort model · the reconciliation adjustment-posting workflow · the retention/cascade conflict · the F7 request-lifetime interplay · the GitHub description change (owner action) · the z-mirror image rebuild (Docker unavailable in the authoring sandbox — the configs update this wave; the image refresh rides the next `run_z_sandbox_tests.sh` cycle) | — | The standing register rows, unchanged by this pass (each needs a product/design/owner decision or a Docker host). | REGISTERED |

**Ignored by owner standing instruction (dev/demo posture, NOT this wave):** the published JWT fallback key, DEBUG/admin/plain-HTTP exposure, non-Secure cookies, shared demo Owner, Next dev serving, the CORS dev allow-list, API CSP report-only. The z_sandbox dev env configuration is NOT changed by this wave.

---

## 1. The wave's own validation method (how §0 was produced)

Every row above was re-checked in this sandbox against `155c2334`: the register rows read from the P263/P264 plans and their current code sites re-read directly (`calculation_service.py:335`, `return_service.py:2240-2253`, `coverage_service.py:230-234`, `database_schema.sql:9986-10035`, `scripts/apply_p245_rung.py:90-110`, `docker/README.md:120-145`, `README.md:1870-1882`, `apps/web/src/__tests__/setup.ts`); the Django 6.1.4 + django-stubs 6.1.3 wheels DOWNLOADED and their metadata/deprecation modules inspected (the `RemovedInDjango61Warning` removal verified in the wheel's own source, not assumed); the pip dry-run resolution executed against the installed pin set; the five audit reports 11–15 re-validated end-to-end by an independent pass (every FIXED finding's fix confirmed at its code site; the two residuals admitted above); the vitest act() warnings reproduced live (17 files enumerated); the environment gates re-verified (both DBs at v1.2.88 · 48/157 · the seven E101 schemas present · the backend :8000 + web :3000 healthy).

---

## 2. The remediation waves (executed in this order)

### Wave A — the framework alignment (the stubs-to-runtime alignment + the documented 6.1 block)
- **A1 (the block, documented):** the 6.1.4 bump was attempted and is **BLOCKED UPSTREAM** — django-celery-beat 2.9.0 (latest) pins `Django<6.1`; the pin set must stay solvable for fresh hosts/containers. The block lands in `pyproject.toml`'s comment + `pytest.ini`'s note (the 6.1 warning-family move — `RemovedInNextVersionWarning` + `RemovedInDjango2028Warning` — is pre-documented for the wave that re-opens it).
- **A2 (the stubs alignment):** `django-stubs` 5.2.9 (the Django 5.2 line — a pre-existing mismatch with the 6.0.11 runtime) → **6.0.9** (the 6.0 line); the venv installs the pair; the pyproject pins move in-step. The mypy ratchets re-measure under the 6.0-line stubs — a stubs-induced move is the documented P235 exception (re-pinned AT the measured value, never to force a pass); ruff ×3 re-verified.
- **A3 (the runtime proof):** the full suite runs on the restored 6.0.11 + the aligned stubs — green at the standing count (the stubs change must move zero runtime rows); the corpus version surfaces HOLD at 6.0.11 (nothing re-pins).

### Wave B — the coverage period-basis alignment (N-08 — the register's tax-point row)
`build_coverage_ledger`'s document filter moves from `issue_date__gte/lte` to the computation's OWN basis: `Q(tax_point_date__range=(period_start, period_end)) | Q(tax_point_date__isnull=True, issue_date__range=(…))` — the `period_basis` idiom verbatim from `return_service.py:2240-2253`, which mirrors `calculation_service.py:335`'s COALESCE. RED rows (the P263 golden-fixture idiom): (a) a document issued BEFORE the period whose payment moved its tax point INTO the period → the row appears (the P179 scenario, was missing); (b) a document issued IN the period whose tax point sits in a DIFFERENT period → no row (was included — the ledger overcounted); (c) the tax_point_date-NULL control (issue_date drives, unchanged). The deadline derivation and the row fields are unchanged (the row's `document_date` stays the document's own date — the provenance field, not the membership key).

### Wave C — the allocation linkage re-pointing guard (the last immutability sibling; the v1.2.89 rung)
- **C1 (the trigger):** the P245 carve-out's UPDATE branch admits ONLY fresh attachment — each `linked_*` column either unchanged or `NULL → value`; a re-point (`value → different value`) and an unlink (`value → NULL`) raise the typed exception naming the append-only doctrine. The service seam's existing `cash_evidence_already_linked` refusal is unchanged (the DB trigger is its twin, not its replacement). RED: the schema-family SQL rows (re-point refused · unlink refused · fresh attach admitted · the identical re-attach idempotent · the POSTED→REVERSED correction flip unaffected).
- **C2 (the rung):** banner v1.2.88 → **v1.2.89**; the trigger-body change rides `database_schema.sql` (fresh loads) + NEW `scripts/apply_p265_rung.py` (the apply_p264 pattern: pre-flight probes, the CREATE OR REPLACE inside one transaction, the postcondition probe, the rung-versioned stamp, idempotent re-run — validated live against both dev DBs). The census HOLDS 48/157 (a trigger body moves neither count).

### Wave D — the migration-runner p245 closure (R15 DB-02's residual)
`apply_p245_rung.py`: the stamp failure becomes FATAL (`SystemExit(1)` — never "warning" then "done"); the stamp call passes `--rung-version 1.2.84` (the F2 doctrine — the RUNG's version, not the live file header). RED: a row in the P263 migration-runner family (the script's stamp failure aborts — the p249/p253 pattern asserted for p245).

### Wave E — the web test-suite config + the act() hygiene (the register's standing row + the task's config ask)
- **E1 (the setup flag):** `apps/web/src/__tests__/setup.ts` sets `IS_REACT_ACT_ENVIRONMENT = true` (the React 19 + RTL 16 + vitest 4 requirement) — the "not configured to support act" family vanishes.
- **E2 (the genuine wraps):** the remaining real warnings (the not-wrapped/not-awaited classes) fixed per-file with the idiomatic `await userEvent`/`act` wraps — no warning suppression, no console mock (the setup file's own commented-out block stays commented). The suite holds 1343+ green; any file whose fix would alter assertions is fixed with the assertion intent preserved.
- **E3 (the config alignment):** `vitest.config.ts` (the coverage ratchet floors re-verified at the measured values — moved UP if the new rows improved them, never down) + `playwright.config.ts` verified aligned with the remediated codebase (no frontend-surface change rides this wave — the e2e suite holds 86 with the mobile-nav family intact).

### Wave F — the doc-truth residuals (R11 DOC-01's missed pair)
- `docker/README.md:125,142` — the stale `v1.2.58 / 42 objects / 141 policies` rows re-pinned to the live pair (this wave's own v1.2.89 / 48/157), with the historical execution-record rows (the P215-era narrative) left verbatim.
- `README.md:1876-1879` — the Boxes 18-21 IGDS wording aligned to the guide's approved/non-approved split (the same fix shape as the P263 G1 row that claimed it).

### Wave G — the deliverables batch (the task's mandated rows)
- **G1 (env):** the `.env.example` drift sweep (the three repo files vs the settings' live key set — zero drift expected; any new key lands in-step).
- **G2 (screenshots):** the P265 set (7 captures — login · dashboard · banking · reports · settings · mobile dashboard · mobile nav drawer) saved to `docs/screenshots/`, PIL-verified non-blank with distinct hashes; the mobile-nav capture re-proves the no-Tailwind-v4-bug posture at the true 375px viewport.
- **G3 (DEPLOYMENT.md):** the fresh-host step-by-step re-validated end-to-end at the new versions (the §2 11-step condensed block from `git clone` through the verification matrix + the §1-§11 detailed sections), the rung ladder's v1.2.89 row, the counts.
- **G4 (API guide):** the P265 Addendum (the coverage ledger's tax-point basis · the linkage re-pointing refusals at the DB · the p245 stamp closure · the Django 6.1.4 posture row).
- **G5 (poster):** `docs/ledgersg_poster.html`'s labels re-pinned (the schema/badge/count tiles).
- **G6 (sandbox SKILL):** `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` — this session's environment experience folded in.
- **G7 (backend Docker):** `apps/backend/backend_api_service_docker.sh` 2.24.0 → 2.25.0 (the P265 changes); `docker-compose.yml` / `docker-initdb/02-test-db.sh` / `tests/check_docker_health.py` verified at the live constants (both derive dynamically — the verification documented); any agent-driven cloud-deployment improvement the verification surfaces lands in-step.
- **G8 (docker/ series):** `docker/docker-compose-z-dev-sandbox.yml` (verified against the Django 6.1.4 build), `docker/run_z_sandbox_tests.sh` (the expect-lines at the new backend count), `docker/README.md`, `docker/z-sandbox-tests-execution_SKILL.md`, `docker/env_settings_explained.md`, `docker/z_sandbox_last_refresh_summary.md` (the P265 row) — the series mirrors this wave's code for the next `run_z_sandbox_tests.sh` cycle.

### Wave H — the corpus re-pin + the logs
The manifest (backend count · badge · the P265 note) · CHANGELOG (3.99.98) · the PAD + README standing-gate rows · CLAUDE (2.172.0) · the schema-version in-step family (the twin-alignment header 1.2.89 · the rung-history stamp probes · the health checker's stamp SQL · DEPLOYMENT §7 · the z-sandbox SKILL sentence) · worklog + session log + the completion report.

---

## 3. Out of scope (REGISTERED, with owners)

1. The z-mirror image REBUILD (standing — no Docker daemon in the authoring sandbox; the docker/ configs ride this wave, the image refresh rides the next `run_z_sandbox_tests.sh` cycle).
2. The statutory taxable-turnover monitor (the IRAS retrospective/prospective tests as a service).
3. The two-way coverage reconciliation + the per-org applicability/cohort model + the versioned IRAS rule set (a product wave; owner decisions).
4. The reconciliation adjustment-posting workflow (the CA-signed account-code decision).
5. The retention/cascade conflict (the retention/legal-hold design decision).
6. The F7 request-lifetime vs statutory-horizon interplay (the tax-owner's exception policy).
7. The GitHub repository description change (the owner's action).
8. The E111 object-set boot proof (warning-level today; a checks-family design change).
9. The third-party warnings shrink-only error ratchet lane (the F1 fallback row — the Django-family error line ships in Wave A2; third-party deprecations stay `default`).
10. The p198 residual: `returns-pagination-p198.test.tsx` still prints the "not configured to support act" stderr family (25×/run) — the RTL asyncWrapper DESIGN interaction (waitFor deliberately clears IS_REACT_ACT_ENVIRONMENT while the react-query resolution lands against the open act queue). The genuine not-wrapped and suspended classes are fixed wave-wide (16 of the 17 warning files clean; the act() register row's own list); this one needs either an RTL upstream change or a per-test transport-mock redesign (resolve the query promise inside the act scope deterministically) — REGISTERED, not papered over.

## 4. The gates after (the wave's own acceptance)

- pytest at the new count, 0 failed, 0 skipped (ZERO-SKIP doctrine), the canonical bare-`pytest` scope, `--reuse-db --no-migrations`, on Django 6.0.11 (the 6.1.4 bump BLOCKED UPSTREAM — §0 row 1) with the aligned django-stubs 6.0.9 and the P264 warning family as errors.
- vitest 1343+ · tsc 0 · eslint 0 (the act() hygiene rides green — the genuine not-wrapped and suspended classes eliminated wave-wide; the p198 asyncWrapper residual REGISTERED §3).
- e2e 86/86 (the live-backend full run — the mobile-nav family intact).
- The corpus surfaces re-pinned and green (the P84/P234/P235 pin family; the schema-version in-step set at v1.2.89).
- The schema census HOLDS 48/157 both DBs; the banner reads v1.2.89; the stamp re-arms (the p244 a3 apply-path posture); `apply_p265_rung.py` proven live + idempotent on both databases.
- The mypy ratchets green at the re-measured values (any stubs-induced move documented, never forced).
- CHANGELOG (3.99.98) + worklog + session log + the docs batch (§2 Wave G).
