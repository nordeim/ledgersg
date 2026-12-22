# REMEDIATION PLAN — P294 (2026-12-23, session 594): the mirror's own isolation — the fixture's shared name + the validated open tails

> The inputs: (a) the owner's z-mirror feedback channel —
> `docs/z_sandbox_deploy_run_tests_log.md` (the post-P293 mirror
> rebuild at HEAD `dcfecef4`; deployment itself verified: census
> 48/158 both DBs, health probe green, substrate seeded; the SUITES
> red — backend 3144 passed / 100 failed / 1772 errors dominated by
> 3544 `organisation_uen_key` UniqueViolations on the hardcoded UEN
> `123456789A`, web 1360 passed / 3 failed / 10 skipped with the
> three CSS-compile failures, e2e never reached); the log's own
> verdict: "the backend suite needs test-isolation fixes (unique UEN
> per fixture / test, service-name connections) at the code level" —
> code-level, NOT a rebuild defect. (b) The standing self-audit
> mandate re-run over the P293 changeset (commit `f35c116b`), audited
> twice (a fresh-eyes subagent pass over each family [argv/triplet,
> fence, survivors/twins, health-probe, apply-gate copy] + a personal
> source verification of every finding): **0 Critical, 0 High, 0
> Medium, 1 Low, 5 Info** — the P293 core held (the argv seam's
> typed refusal real and end-to-end, the canonical-triplet
> enforcement exhaustive, the fence gates placed exactly as the copy
> claims, the twin predicate sound, no new resurrection path).
> (c) The six 2026-12-21 independent audit reports — re-validated
> AGAIN at HEAD `4da9efce` (a third pass over every finding):
> 33 finding-halves ALREADY_FIXED by P285–P293 (no regression), 8
> DEFERRED_REGISTERED (the owner's ruling families), 5
> INVALID_FOR_THIS_ENV (the dev-mirror posture family — ignored by
> design per the owner's standing instruction), and exactly **2
> STILL_OPEN partials** (report 5's L-01 banking.payment org-FK
> half; report 6's M09 runner-provenance half) plus 2 narrow
> residuals (report 1's M02 runner-header drift; report 2's DB-01
> DEPLOYMENT v1.2.90 wording gap). No new audit-report batch landed
> (the six 2026-12-21 reports stay the baseline, 66 in
> `docs/AUDIT_INDEX.md`).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The mirror-feedback family (the owner's own feedback channel)

| # | The finding | Verified at source | Disposition |
| --- | --- | --- | --- |
| M-A (Medium) | the shared `test_organisation` fixture hardcodes UEN `123456789A` — under `--reuse-db` ANY committed row with that UEN (a `transaction=True` class whose teardown never ran: a crashed run, a killed concurrent process — the mirror's exact shape, stale PID 84 + PID 742) poisons EVERY subsequent fixture use: 3544 UniqueViolation occurrences cascading into 1772 errors across 281 files. The mirror log's own prescription: "unique UEN per fixture / test" | `tests/conftest.py:93` (the fixture) + the repo's own established per-test idiom (`uen=f"T{uuid.uuid4().hex[:9].upper()}"` — 30+ sites) | **Wave A** |
| M-B (Medium) | `tests/test_api_endpoints.py:69` creates its OWN org with the SAME hardcoded UEN — the same collision class from a second entry point (its org collides with the fixture's when both run against a poisoned volume, and with each other across `--reuse-db` runs if it commits) | `tests/test_api_endpoints.py:64-80` | **Wave A** |
| L-A (Low) | `tests/integration/test_api_contract_p17.py:231` asserts the literal `== "123456789A"` — a fixture-value dependency that breaks the moment the fixture goes unique | `test_api_contract_p17.py:228-232` | **Wave A** |
| M-C (Medium) | the mirror's 3 vitest CSS-compile failures (`shell-compiled-transition-css.test.ts` — all 3 tests) — environmental, NOT a code regression: the file PASSES at HEAD on a clean local install (verified 3/3 twice this session, full suite 169 files / 1389 green), but its `loadStylesheet` probes `node_modules` by MANUAL PATH GUESSING (`webRoot/node_modules/<id>` candidates) and runs under jsdom though it needs only Node APIs — exactly the fragile shape that breaks under a mirror container's module layout (the mirror also collected 1373 vs 1389 — the same environmental drift class) | the test file's `loadStylesheet` candidates + the local green runs | **Wave B** (harden: `createRequire`-based resolution + `@vitest-environment node`) |
| L-B (Low) | `docker/run_z_sandbox_tests.sh` header contradicts its own gate: line 16 "48 objects / 157 policies" vs the census gate at :189-194 expecting "48 158"; line 18 "the backend suite (4292)" vs the EXPECTED block :40 and the manifest (5019) — the identical drift class report 1's M02 flagged | `run_z_sandbox_tests.sh:16,18` vs `:40, :189-194` | **Wave B** |
| L-C (Low) | the runner still rewrites the initdb fresh-boot row to `applied_by='manual'` — the P285/F4 promise ("the runner stops rewriting the fresh-boot row to manual") never landed; the row's own provenance is dishonest (the mirror's initdb load IS its apply path — the value should SAY so; the health probe only demands `applied_by <> 'fresh-boot'`, which an honest value satisfies) | `run_z_sandbox_tests.sh:203-209` + `check_docker_health.py:338-343` (the probe's own tolerance) | **Wave B** (`'manual'` → `'mirror-initdb'`) |
| L-D (Low) | the direct-connection tests' host seam exists (P215/CR-3 `TEST_PG_HOST`) but the runner's pytest invocation never exports it — the loopback forwarder carries the whole lane alone; `-e TEST_PG_HOST=127.0.0.1` documents the seam AND belt-and-braces the forwarder (the forwarder stays: the p244 psql-shim gates ride it) | `run_z_sandbox_tests.sh:347-353` vs the 16 `TEST_PG_HOST`-honouring files | **Wave B** |

### The P293-changeset audit family (the standing self-audit mandate)

| # | The finding | Verified at source | Disposition |
| --- | --- | --- | --- |
| F-1 (Low) | the falsy-`user_id` 500 class is closed only on the REPLAY path — the P293 lawful-claim gates protect the two WRITERS (`_revoke_replayed_lineage`, the logout fence) but a signature-valid not-yet-blacklisted refresh token carrying `user_id=''`/`0` still reaches `SessionRevoke.objects.filter(user_id=refresh["user_id"], ...)` and `AppUser.objects.filter(pk=...)` with the RAW claim → unhandled ValidationError/AttributeError 500 on `/api/v1/auth/refresh` (the exact class the wave's title targets; the b4 test drives the sweep directly, never the route) | `auth_service.py:572-574` (fence read), `:637` (user lookup) vs the P293 commit message's route-level claim | **Wave C** (one `_canonical_uuid` gate at the top of `refresh_access_token` + the route-level b4-twin) |
| F-2 (Info) | `_fence_sid_is_rowable` accepts bool sids (`isinstance(True, int)` is True → `sid="True"` fence rows from a foreign mint) | `auth_service.py:1126-1131` | **Wave C** (bool exclusion — one comparison) |
| F-3 (Info) | redundant function-local `from uuid import UUID` inside `_canonical_uuid` while the module already imports it | `auth_service.py:1116` vs `:15` | **Wave C** |
| F-4 (Info) | the admin command reads `survivors` two ways — `report.get("survivors", [])` at :290 (P292-era defensive) vs direct `report['survivors']` at :312 | `retention_purge_admin.py:290` vs `:312` | **Wave C** (one shape wins) |
| F-5 (Info) | `--applied-by` remains the one operator-supplied literal f-string-interpolated into the stamper's SQL (the P293 triplet gate closed the version completely) | `_stamp_schema_rung.py:363-369` | **Wave C** (typed shape-check `^[A-Za-z0-9._:-]{1,100}$` — the same refusal family) |
| F-6 (Info) | the sweep's `user_key`/raw-`user_id` asymmetry — the initial filter uses the canonical UUID object, the re-check loop and the fence `get_or_create` still use the raw claim (provably value-identical post-gate, but one refactor from divergence) | `auth_service.py:1258` vs `:1300, :1248` | **Wave C** |

**The clean seams (audited twice, no action)**: the argv seam's
typed refusal and read ordering; the canonical-triplet enforcement
(empirically exhaustive over every loose shape); the fence gates'
placement (unusable user_id → honest `return 0`, callers refuse at
both sites; over-long sid → fence skipped, sweep still blacklists);
the RLS `set_config` now provably canonical; the twin predicate
(prefix + digest); the in-place list mutation (twin-chaining); the
`code != 0` probe split; the apply-gate copy pin; all 23 p293 tests
behavioral (real DB rows, real filesystem, real subprocess, mocks
only at true boundaries); no dead code or copy-paste errors beyond
the Info folds above.

### The six-report re-validation tails (the STILL_OPEN partials)

| # | The finding | Verified at source | Disposition |
| --- | --- | --- | --- |
| R5-L01b (Low) | `banking.payment`'s org FK still `ON DELETE CASCADE` (journal.entry's twin was fixed to RESTRICT at v1.2.98/P286-D3; the banking half stayed) — the statutory payment record reads as org-delete-cascadable; NO code path deletes organisations (verified: zero `Organisation...delete()` sites), so the fix is the dormant-risk closure the v1.2.98 arm already established for the GL | `database_schema.sql:1703` vs `:1113` (the fixed journal twin) + the v1.2.98 rung's own (c) arm | **Wave D** (rung v1.2.100 — the identical DO-block shape) |
| R6-M09b (Low) | the runner-provenance half — see L-C above (same finding, re-validated) | as L-C | **Wave B** |
| R1-M02b (Medium-residual) | the runner header drift — see L-B above (same finding, re-validated) | as L-B | **Wave B** |
| R2-DB01b (Low-residual) | `DEPLOYMENT.md`'s v1.2.90 entry points operators at the schema's standalone §13 block AND claims it covers the `audit.append_event` ORDER BY repair — but the standalone block re-applies only `gst.enforce_allocation_append_only`; the append_event body rides ONLY `scripts/apply_p274_rung.py`, which the guide never references | `DEPLOYMENT.md:4242-4248` vs `database_schema.sql:13339-13464` + `apply_p274_rung.py:19-87` | **Wave D** (the doc names the real apply path) |
| P293-Info-5 (Low, was REGISTERED) | the older apply trio (p244/p249/p251) treats the stamper's rc==3 (already-ahead) as a FATAL "STAMP FAILED" — fail-closed and benign, but the newer convention (p278+: the typed already-ahead warning) is the family's own settled shape; re-validated still present at all three sites | `apply_p244_rung.py:109-111` + the p249/p251 twins vs `apply_p288_rung.py:342-348` (the settled shape) | **Wave D** (the trio adopts the settled shape) |

### The register's standing rows (re-validated at HEAD, stay REGISTERED)

The S-L2 residue (the advisory-lock provable closure — a design
wave the owner calls); the apply-rung family's remaining sibling
gates beyond the rc==3 trio; the recovery-row unique-completes
constraint (needs its own rung; the duplicate is benign); the
step-up family's sid alignment (`mfa_service.py:1027` +
`webauthn_service.py:858` — fail-closed, outside the fence family,
an owner-callable doctrinal wave); the cross-user logout RLS shape
(pre-existing since P291, fail-loud); the populated-volume rehearsal
(the owner's z-mirror — NO rung to apply); the tax-owner ruling
family (InvoiceNow period basis, applicability cohort, ME/NA
folding, the turnover statutory basis); FIN-01 netting; OPS-01
pagination; the bounded-batch row; the BCRS component disclosure;
the SB-I invariants; the org-FK CASCADE family beyond banking.payment
(bank_account + the settings/membership tables — the owner's
retention ruling; this wave closes ONLY the validated payment half);
the GitHub branch-protection rows (the owner's); z-mirror rebuild
(the owner's — this wave acts ONLY on the mirror's reported
findings, per the standing instruction); Django 6.1 (skipped —
django-celery-beat 2.9.0 pins `<6.1`); the dev-mirror posture
family (ignored by design — jesspete.shop is the intentional
synthetic demo).

### The environment find (this session's own live lesson — a doc debt, not a code defect)

The dev-sandbox skill §3's post-schema blanket grant block + the
three statutory REVOKEs is INSUFFICIENT on a fresh rebuild: the
blanket grant silently defeats ELEVEN further §15/rung grant
postures (the v1.2.72 reference-table quartet, the p239/p240/p241
no-DELETE trio, the p244 rung-ledger SELECT-only, the P286/D1
six-table DELETE family, the session_revoke/coverage no-DELETE
pair) — the first baseline fails exactly the 11 grant-posture rows
until the schema's own full REVOKE/narrowing set is re-applied
(the `restore_grant_posture.sh` shape this session validated). The
skill doc and DEPLOYMENT.md must teach the full posture restore.
→ **Wave E**.

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the fixture's own name (the UEN isolation)

The doctrine: a shared fixture's natural-key value is test-isolation
surface — the SAME uniqueness discipline the suite already applies
per-test (`uen=f"T{uuid.uuid4().hex[:9].upper()}"`, 30+ sites)
belongs IN the shared fixture. The fix NEVER weakens any assertion:
every test that needs a specific UEN keeps it (its own local org);
the fixture's value was never semantically load-bearing — only
`test_api_contract_p17.py:231` reads the literal, and it reads it
as "the stored UEN must be untouched" (a mutability assertion, not
a value assertion).

- **A1** `tests/conftest.py`: a module-level `unique_uen()` helper
  (the `_UEN_LOCAL_COMPANY` shape `^\d{9}[A-Z]$` — 9 random digits +
  a fixed check letter, `uuid4`-seeded, run-unique); the
  `test_organisation` fixture adopts it. RED: a new isolation test
  asserting two fixture instantiations in one session yield
  different UENs AND every generated value passes
  `apps.core.validators.validate_uen`.
- **A2** `tests/test_api_endpoints.py`: its own org creation adopts
  the same helper (its UEN was never asserted by value — verified).
- **A3** `tests/integration/test_api_contract_p17.py:231`: the
  assertion compares the org's own stored value (capture before the
  PATCH), never the literal.

### Wave B — the mirror's own config truths (runner + CSS hardening + evidence contract)

- **B1** `docker/run_z_sandbox_tests.sh:16` `157 policies` → `158`;
  `:18` `(4292)` → `(5019)` — the header stops contradicting its
  own gate and the manifest.
- **B2** `docker/run_z_sandbox_tests.sh:207` the provenance rewrite
  `applied_by='manual'` → `applied_by='mirror-initdb'` (the row's
  own truth: the mirror's initdb load IS its apply path; the health
  probe's `<> 'fresh-boot'` tolerance verified — the probe stays
  green; the P285/F4 promise finally lands).
- **B3** the runner's pytest invocation exports
  `-e TEST_PG_HOST=127.0.0.1` (the P215/CR-3 seam the 16
  direct-connection files honour — the forwarder stays for the
  psql-shim gates; the seam is now exercised, documented, and no
  longer forwarder-single-threaded).
- **B4** `apps/web/src/components/layout/__tests__/shell-compiled-transition-css.test.ts`:
  the `loadStylesheet` resolver adopts `createRequire(import.meta.url).resolve`
  for the bare imports (`tailwindcss`, `tw-animate-css`) with the
  manual path probing as fallback, and the file gains
  `// @vitest-environment node` (it needs no DOM; the mirror's
  jsdom transform layer is one less failure surface). RED: the
  test's assertions are unchanged — it must stay green locally AND
  survive a relocated module layout (a scratch-layout probe).
- **B5** `apps/web/playwright.config.ts`: the reporter list gains
  `["junit", { outputFile: "playwright-report.xml" }]` — the e2e
  lane joins the backend/vitest JUnit evidence contract (P116).

### Wave C — the refresh route's own gate (the P293 audit folds)

- **C1** `auth_service.py` `refresh_access_token`: one
  `_canonical_uuid(refresh.get("user_id"))` gate immediately after
  token construction — a non-canonical user_id answers the typed
  ValidationError (the route's own 401 mapping), never a 500 at the
  fence read or the user lookup. RED: the route-level b4-twin
  (drive `refresh_access_token` directly with a signature-valid
  falsy-user_id token — RED today as the unhandled 500 class).
- **C2** `_fence_sid_is_rowable`: `not isinstance(sid, bool) and …`
  (a JSON `true` claim is not a lineage key). RED: the bool-claim
  probe asserts no fence row with `sid="True"`.
- **C3** the `user_key` asymmetry: the re-check loop and the fence
  `get_or_create` adopt the canonical `user_key` (value-identical
  post-gate; one comparison shape).
- **C4** `_canonical_uuid`'s local UUID import folds to the module
  import; `retention_purge_admin.py`'s two `survivors` access
  shapes align to direct access (the key is unconditional since
  P292).
- **C5** `_stamp_schema_rung.py`: `--applied-by` gains the typed
  shape-check (`^[A-Za-z0-9._:-]{1,100}$` — the argv seam's own
  refusal family; every in-repo caller's literal passes: verified
  against all 18 apply-family invocations). RED: the dangling/garbage
  shapes answer the typed refusal naming the flag.

### Wave D — the rung + the apply family (v1.2.100)

- **D1** the schema rung v1.2.100: `banking.payment`'s org FK
  CASCADE → RESTRICT — the v1.2.98 (c) arm's identical DO-block
  shape (drop whatever org FK the volume carries, re-add as
  RESTRICT, the orphan fallback lands NOT VALID — never deletes a
  statutory row to land a constraint). The inline §3 definition
  (line 1703) moves to RESTRICT for fresh loads (the journal.entry
  precedent); the §13 rung re-applies for held volumes; the §14
  changelog ladder gains the v1.2.100 entry (NEWEST-FIRST); the
  fresh-boot seed family gains the v1.2.100 row. Census HOLDS
  48/158 (an FK action moves no pg_policies rows). Schema version
  banner 1.2.99 → 1.2.100. RED: the rung test file mirrors
  `test_rung_v1_2_98_p286.py`'s FK arm (the constraint's action is
  `RESTRICT`, the name is the family convention, a re-apply is
  idempotent, the orphan path lands NOT VALID).
- **D2** `scripts/apply_p294_rung.py`: the family's established
  shape (extraction guard, the stamper with `--rung-version
  1.2.100`, the rc==3 typed already-ahead warning — the settled
  convention from day one).
- **D3** the rc==3 trio: `apply_p244_rung.py`, `apply_p249_rung.py`,
  `apply_p251_rung.py` adopt the settled `returncode == 3` typed
  already-ahead warning (the p278+ shape) — the family's last
  three rc-blind holdouts. RED: the trio's stamp-failure tests
  assert rc==3 exits 0-with-warning and rc==1 stays fatal.
- **D4** `docs/DEPLOYMENT.md`'s v1.2.90 entry names the real apply
  path: the standalone §13 block re-applies ONLY
  `gst.enforce_allocation_append_only`; the `audit.append_event`
  ORDER BY repair rides `scripts/apply_p274_rung.py` (the §P274b
  arm + the `_VERIFY_ORDERED` postcondition).

### Wave E — the corpus + the owner-mandated deliverables

- **E1** the corpus re-pin: `scripts/status_manifest.json`, README,
  AGENTS, PAD, CLAUDE, ledgersg_SKILL, the poster, both docker
  lines, DEPLOYMENT, API guide, TESTING.md, the dev-sandbox skill —
  the new counts, the v1.2.100 banner, the P294 wave.
- **E2** the root `.env.example` re-validation sweep (the
  variable-per-read parity against `config.settings` + the web
  pair; the Docker-knob section rides the E4 posture).
- **E3** `docs/DEPLOYMENT.md`: the fresh-host step-by-step rewrite
  (git clone → PG 17 → Redis → venv → schema → rungs → .env →
  migrate → substrate → web → both servers → the gate matrix),
  including the §3 grant-posture restore lesson (the 11-row
  first-baseline signature and the full REVOKE set).
- **E4** the backend Docker lane (the owner's ask: a fully
  contained backend-services environment an AI agent can drive
  with or without the frontend): `apps/backend/docker-compose.yml`
  (the 5-service stack — db/redis/api/celery/beat — health
  contracts, the test-DB provisioning), `docker-initdb/02-test-db.sh`
  (the test DB + the writer-truth probes), `backend_api_service_docker.sh`
  (the up/seed/smoke/health/db/manage/query/update/reinit/down
  verbs), `tests/check_docker_health.py` (the probe family).
- **E5** the alternative-deployment docs: README, AGENTS, CLAUDE
  (the Docker method section), `docker/` folder
  (`docker-compose-z-dev-sandbox.yml`, `README.md`,
  `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh`,
  `env_settings_explained.md`, `z_sandbox_last_refresh_summary.md`)
  — the z-sandbox mirror's own runbook re-pinned to the P294
  truths (counts, provenance, the seam exports).
- **E6** `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`:
  the grant-posture restore step (this session's own live lesson —
  the 11-row signature, the full REVOKE set, the second-run-green
  shape) + the baseline numbers.
- **E7** `API_CLI_Usage_Guide.md` alignment review (the endpoint
  inventory against the current URLconf; the counts).
- **E8** `docs/ledgersg_poster.html` re-pin (the badge, the wave,
  the v1.2.100 line).
- **E9** the screenshots: the canonical P-series pair (login,
  dashboard, mobile-dashboard, mobile-nav-open, reports) from the
  remediated dev servers, PIL-verified, under `docs/screenshots/`.
- **E10** `worklog.md` + `CHANGELOG.md` (3.116.0) + the session log.

## §2 The gate matrix (the definitive run)

pytest (bare, `--reuse-db --no-migrations`) — the full count with
the Wave-A/C/D additions, ZERO skip; vitest 169+ files / 1389+
tests; `npm run typecheck` 0; `npm run lint` 0; e2e
`npm run test:e2e:full` 86+; the standalone mobile-nav probe (the
59th consecutive green); `make lint` ×3 + `make typecheck` +
`make lint-mypy` + `make lint-mypy-tests` + `make warnings-ratchet`
(shrink-only); `rls_smoke` 17/17; census 48/158 on both DBs at
v1.2.100; corpus drift gate green; screenshots PIL-verified.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The fixture-UEN shape** — `^\d{9}[A-Z]$` (the local-company
   format, the fixture's own current shape) over the T-prefixed
   entity format: value-shape-preserving, zero downstream
   assertions read the format.
2. **banking.payment only** in rung v1.2.100 — the R5-L01b
   validated half; the broader org-FK family (bank_account, the
   settings tables) stays REGISTERED for the owner's retention
   ruling (the same surgical discipline v1.2.98 applied to
   journal.entry alone).
3. **`mirror-initdb`** as the honest provenance value (over
   dropping the rewrite entirely): the health probe's apply-path
   stamp demands a non-fresh-boot row for the current version and
   the UNIQUE(version) constraint forbids a second row — the
   rewrite stays, its value starts telling the truth.
4. **The CSS-compile hardening keeps the fallback probing** —
   `createRequire` first (the layout-proof shape), the manual
   candidates second (the no-installed-deps edge), so no current
   environment regresses.
5. **rc==3 trio in THIS wave** (over leaving it REGISTERED): the
   P293 register itself carried it as the family note's tail, the
   fix is three 6-line adoptions of the family's own settled
   convention, and the wave already touches the rung machinery.

## §4 The gate-hygiene tail (found DURING the definitive run — added to scope)

The definitive run itself surfaced work the plan had not
registered; all validated at source before admission, all executed
TDD-first:

- **The definitive-run race** — the first full-suite candidate ran
  while the corpus re-pin edits were still landing: 31
  version-family failures whose test files still pinned `1.2.99`
  against the already-moved `1.2.100` header. The 33 remaining
  live pins across 30 files re-pinned (the established in-step
  convention), halves re-run green (195 + 261).
- **The whitenoise noise closure (the warnings ratchet's own
  subject)** — the P266 ratchet measured 199 vs its 196 pin. The
  discriminating experiment (P268 pin-era TREE re-run in THIS
  environment: exactly 196) proves the +3 is tree growth the
  manual gate missed for five sessions; ALL 199 were ONE message
  (whitenoise `No directory at: .../staticfiles/`, one per
  test-Client middleware load). Fix at source: the session-scoped
  autouse fixture ensures STATIC_ROOT before the first Client
  (`tests/conftest.py`), pinned w1/w2
  (`tests/core/test_static_root_noise_p294.py`, RED on a fresh
  checkout). Family count 199 → 0; the baseline re-pins DOWN
  196 → 0.
- **The pytest.ini dead key** — P187's `-p no:cacheprovider` sat
  outside `addopts` (a `-p no` unknown-option warning every run;
  the cache provider never actually disabled). The flag moves into
  `addopts`; verified live (no cache minted, zero warnings).
- **The ratchet's own zero-count bug** — the never-exercised
  empty-summary branch false-positived on the substring "error"
  in collected test PATHS. The honest discriminator lands: a
  summary with "N passed/failed" measured something.

Final gates: pytest **5036/5036** (5019 + 17) · vitest 1390 ·
e2e 86 (junit emitted) · warnings-ratchet **0/0** · badge **6512**.
