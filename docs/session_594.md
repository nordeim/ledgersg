# Session 594 — P294: the mirror's own isolation — the fixture's run-unique UEN + the v1.2.100 payment-retention rung

> The plan: `docs/REMEDIATION_PLAN_2026-12-23_P294.md`. The inputs:
> three convergent channels — (a) the owner's z-mirror feedback
> (`docs/z_sandbox_deploy_run_tests_log.md`, the post-P293 rebuild at
> HEAD `dcfecef4`: the deployment itself verified — census 48/158 on
> both DBs, the health probe green, the demo substrate seeded — but
> the suites RED: 3544 `organisation_uen_key` UniqueViolations on the
> hardcoded UEN `123456789A` cascading into 1772 errors, 3 vitest
> CSS-compile failures, 1373-vs-1389 collection drift; the log's own
> verdict: "the backend suite needs test-isolation fixes (unique UEN
> per fixture / test, service-name connections) at the code level —
> this is independent of the container purge/rebuild"); (b) the
> standing self-audit mandate re-run over the P293 changeset (commit
> `f35c116b`, audited twice — a fresh-eyes subagent pass over each
> family [argv/triplet, fence, survivors/twins, health-probe,
> apply-gate copy] + a personal source verification of every
> finding): **0 Critical, 0 High, 0 Medium, 1 Low, 5 Info** (the
> P293 core held at every seam); (c) the six 2026-12-21 independent
> audit reports re-validated a THIRD time at HEAD `4da9efce`: 33
> finding-halves already fixed by P285–P293 (no regression), 8
> deferred-registered (the owner's ruling families), 5
> invalid-for-this-env (the dev-mirror posture family — ignored by
> design per the standing instruction), and exactly 2 STILL-OPEN
> partials (report 5's banking.payment org-FK half; report 6's
> runner-provenance half) plus 2 narrow residuals (report 1's runner
> header drift; report 2's DEPLOYMENT v1.2.90 wording gap). The
> standing exclusions hold: z-mirror rebuild stays the owner's (this
> wave acts ONLY on the mirror's reported findings); Django 6.1
> stays skipped (django-celery-beat 2.9.0 pins `<6.1`); the
> dev-mirror posture family stays ignored-by-design.

## The environment (the full-rebuild walk)

The sandbox was fully recycled — every setup leg re-walked from the
repo's own scripts: rootless PG 17 (`docs/setup_pg_z.sh`), the roles
+ BOTH databases + the SQL-First schema (census 48/158 verified on
both), Redis 7.2.5 from source, the backend venv, the web
node_modules + the matching chromium-1208, the `.env` pair, both dev
servers, and the demo substrate (`bootstrap_demo_substrate_session40.sh`
+ the compactor — 12 documents, 12 journal entries, 1 contact, 1
bank account). **The session's own live find (the P294 environment
lesson, folded into the dev-sandbox SKILL + this session's §grant
rider):** the skill §3's blanket app-role grant + the three statutory
REVOKEs leaves ELEVEN further grant-posture rows red on the first
baseline (the v1.2.72 reference-table quartet, the p239/p240/p241
no-DELETE trio, the p244 rung-ledger SELECT-only, the P286/D1
six-auth-table family, the session_revoke/coverage pair) — the full
§15 posture restore (every schema-inline REVOKE + narrowing GRANT)
returns the first baseline to green; the honest alternative is to
skip the blanket grant on the test DB entirely (the schema load
already provisions the correct posture).

## The mobile-nav proof (the 59th consecutive — pre-wave)

The live drawer contract at 375×812 via the real dev servers: the
aside's computed `transition-property: transform, translate,
visibility` (the standalone `translate` property — the Tailwind v4
fix present and behavioral), `visibility: visible` when open, 8 nav
links + the org link (9 links) in the open drawer, Escape closes,
the X toggle is the real hit target. The full mobile-nav spec pair
(`e2e/mobile-nav.spec.ts` + `mobile-nav-ci.spec.ts`): **11/11 live
passed**. **NO TailwindCSS v4 bug** — the 59th consecutive proof;
the z-mirror's 3 CSS-compile failures were environmental (the test's
manual `node_modules` path probing breaks under the container image
layout), NOT a code regression — the same 3 tests pass green on a
clean local install, and Wave B hardens the resolver so the layout
can never break them again.

## The waves (all TDD: every code change RED first)

**Wave A — the fixture's own name (the mirror's test-isolation
prescription).** The shared `test_organisation` fixture
(`tests/conftest.py:93`) hardcoded UEN `123456789A` and the
`tests/test_api_endpoints.py` local twin hardcoded the same literal
— under `--reuse-db`, ANY committed row with that UEN (a
`transaction=True` class whose teardown never ran: a crashed run, a
killed concurrent process — the mirror's exact stale-PID shape)
poisoned every later fixture use. The `unique_uen()` run-unique mint
(the local-company form `^\d{9}[A-Z]$`, uuid-seeded — the discipline
30+ per-test sites already apply) lands in the shared fixture + the
twin; the p17 mutability assertion captures the minted value. Pinned
by `tests/test_fixture_isolation_p294.py` (a1 the mint's validity +
run-uniqueness across 100 draws, a2 the poisoned-volume survival —
the mirror's exact failure shape reproduced as the RED matrix, a3
the twin's adoption by source). 3 tests.

**Wave B — the mirror's own config truths.** The runner
(`docker/run_z_sandbox_tests.sh`): the header stops contradicting
its own gate (157 → 158 policies; 4292 → the live backend count);
the fresh-boot provenance rewrite finally tells the truth
(`applied_by='manual'` → `'mirror-initdb'` — the P285/F4 promise;
the health probe's `<> 'fresh-boot'` tolerance verified so the probe
stays green); `TEST_PG_HOST` is exported beside the loopback
forwarder (the P215/CR-3 seam the 16 direct-psycopg files honour).
The CSS-compile companion
(`shell-compiled-transition-css.test.ts`): the bare-import resolver
rides the runtime's own module resolution (`createRequire` +
`resolve.paths` — the exports-restricted `tw-animate-css` manifest
still leaves the package root findable for direct reads) with the
legacy path probes as fallback, the file gains
`@vitest-environment node` (no DOM needed; one less transform layer
— the global setup gains the DOM guard), and the NEW
layout-independence pin (the resolver survives a relocated web root
— the mirror's failure class). The Playwright reporter gains the
JUnit XML (`playwright-report.xml` — the e2e lane joins the
backend/vitest evidence contract; both CI e2e jobs upload it).

**Wave C — the refresh route's own gate (the P293 audit's F-1).**
The P293 lawful-claim gates protected the two WRITERS only — a
signature-valid not-yet-blacklisted refresh token with a
non-canonical user_id claim (`""`/`0`) still reached the fence read
(`SessionRevoke.objects.filter(user_id=refresh["user_id"], ...)`)
and the user lookup with the RAW claim, answering the unhandled
ValidationError/AttributeError 500 — the exact class the P293 title
targeted, half-closed. The `_canonical_uuid` gate at the route's top
answers the typed refusal BEFORE any DB read (c1/c1b drive
`refresh_access_token` directly — the route-level b4-twin; c1c the
lawful-rotation control). The folds: a bool sid is not a rowable
lineage key (c2 — `isinstance(True, int)` recorded `sid='True'`
fence rows from a foreign mint); the sweep's `user_key`/raw-claim
asymmetry aligns to one comparison shape; the `_canonical_uuid`
local UUID import folds to the module import; the admin command's
two `survivors` access shapes align to direct access; the stamper's
`--applied-by` gains the typed shape-check
(`^[A-Za-z0-9._:-]{1,100}$` — the one remaining operator-supplied
SQL-interpolated literal joins the argv seam's refusal family; every
in-family value passes, the injection shapes refuse naming the
flag). 6 tests.

**Wave D — the v1.2.100 payment-retention rung + the apply family.**
`banking.payment`'s org FK CASCADE → RESTRICT (report 5's L-01 OPEN
half — the journal.entry twin went RESTRICT at v1.2.98; the
statutory payment record never reads as org-delete-cascadable; NO
code path deletes organisations, the lifecycle is
soft-deactivate). The inline §3 definition moves to RESTRICT for
fresh loads + the §13 rung (the v1.2.98 (c) DO-block shape verbatim:
drop whatever org FK the volume carries, re-add RESTRICT, the orphan
NOT VALID fallback — never deletes a statutory row to land a
constraint) + the §14 changelog entry (NEWEST-FIRST) + the
fresh-boot seed. `scripts/apply_p294_rung.py` (the pre-flight gate
family shape + the rc==3 convention + the RESTRICT/one-constraint
postconditions). **The first live apply answered the doctrine:** the
test DB's 3 orphaned residue rows landed NOT VALID (forward-enforced),
were cleaned, the constraint validated. The rc==3 trio
(p244/p249/p251 — the P293 register's Info-5) adopts the settled
already-ahead warning. DEPLOYMENT's v1.2.90 entry names the real
apply path (the append_event ORDER BY repair rides
`apply_p274_rung.py`'s §P274b arm). 6 tests. **The census HOLDS
48/158** (an FK action move adds no table, no policy); schema
v1.2.99 → **v1.2.100**.

**The in-step re-pins the rung owns:** the schema-header literals in
test_rc_attribution_p158 / test_webauthn_p139 /
test_webauthn_probe_ladder_rung_p198 / test_schema_rls_generator_drift_p103
/ test_retention_rung_p285 / test_known_role_password_p122 /
test_truth_corpus_payment_bounds_p216 / test_security_notifications_p211
/ test_docker_backend_stack_p110 (the P156/P157 convention); the
p244 a2 fresh-boot probe loses its lexical `ORDER BY version DESC`
(it answered 1.2.99 the moment the header moved to v1.2.100 — the
lexical comparison '9' > '1'; the stamper's own `_version_tuple`
doctrine exists for exactly this) and interpolates only the
shape-asserted repo banner; the p286 c2b scratch future-row rides
1.2.101 (the seed now carries 1.2.100); the schema's own comment
parity (the §0.14a apostrophe trap — three apostrophes in the
v1.2.100 comments flipped the RS-AT literal-run pairing; removed at
source).

## The gate-hygiene tail (the definitive run's own finds)

The first full-suite candidate raced the corpus re-pin edits (the
run captured mid-edit states: 31 version-family failures whose test
files still pinned `1.2.99` while the schema header had already
moved to `1.2.100`). The completion — the 33 remaining live pins
across 30 files moved to `1.2.100` (the same P294 in-step comment
convention; the context-pinned mover fails loudly on drift), the
two re-run halves green (195 + 261), the
definitive suite then 5034/5034 and, after the tail below, the
final 5036/5036.

Running the session's full gate set then surfaced THREE latent
defects the earlier waves had never lit up:

**F-1 — the whitenoise noise closure (the warnings ratchet's own
subject).** The P266 third-party warnings ratchet (a manual gate
outside CI) measured 199 against its 196 pin — +3. The
discriminating experiment: the P268 pin-era TREE re-run in THIS
environment answers exactly 196 (a git worktree at `41021b11`) —
the pin was honest; the +3 is the P274/P275/P282 waves' three new
client-instantiating family tests (the ratchet is not in the
canonical session gate list, so five sessions missed it). ALL 199
were ONE message: whitenoise's `No directory at: .../staticfiles/`
— one UserWarning per test Client middleware load on a dev tree
without `collectstatic` (the middleware re-reads STATIC_ROOT every
chain build). The honest fix at source, not a filter: a
session-scoped autouse fixture (`tests/conftest.py`) ensures
STATIC_ROOT exists before the FIRST Client loads — the same
contract `collectstatic` gives production. Pinned by
`tests/core/test_static_root_noise_p294.py` (w1: a fresh Client's
middleware load answers zero `No directory at` warnings — the RED
shape on a fresh checkout; w2: STATIC_ROOT exists by session
start). The family count collapsed 199 → 0.

**F-2 — the pytest.ini dead key (P187's cache-disable never
engaged).** The last family warning was
`PytestConfigWarning: Unknown config option: -p no` — P187's
`-p no:cacheprovider` sat at column 0, OUTSIDE the `addopts`
block, so configparser read it as a top-level option named `-p no`
and pytest ignored it: the cache provider was never actually
disabled (`.pytest_cache` kept minting in `apps/backend/`) AND
every run paid the config warning. The flag moves INTO `addopts`
(P187's intent finally engaged, verified live: no cache minted,
zero warnings).

**F-3 — the ratchet's own zero-count bug.** With the family at a
legitimate 0, `warnings_ratchet.py`'s empty-summary heuristic
false-positived — `"error" in stdout.lower()` matches the collected
PATHS themselves (the `test_error_envelope_unification_p209.py`
filename carries the substring), so a
clean zero-warning run answered "collection error; refusing to
count 0". The branch was never exercisable before (the family never
measured 0). The honest discriminator: a run whose summary carries
"N passed/failed" measured something — count the legitimate 0;
only a run with no measured outcome refuses.

The re-pin: `--update-baseline` moves the warnings pin DOWN
196 → 0 (the ratchet's own doctrine — an honest shrink AFTER
fixing, never an up-move). The corpus rides the new counts:
backend 5036 (5019 + 17: the waves' 15 + the closure's 2), badge
6512.

## The measured gates

- **Backend pytest 5036/5036** (5019 + 17, ZERO-SKIP, the canonical
  bare-`pytest` scope — the definitive run post-re-pin + post
  gate-hygiene tail: the +2 are the whitenoise closure's w1/w2)
- **vitest 1390/1390** (170 files — the +1 is the CSS-compile
  resolver's layout-independence pin) · **tsc 0 · eslint 0** (the
  whole-tree CI gate, `npx eslint . --max-warnings 5`)
- **ruff ×3 0 · mypy 0/0 + 3428/3428** (both ratchets hold) ·
  **warnings-ratchet 0/0** (re-pinned DOWN 196 → 0 — the honest
  shrink the whitenoise closure bought; see the gate-hygiene tail
  below)
- **e2e 86/86** (the canonical full runner, re-run post-tail with
  the junit reporter emitting `playwright-report.xml` — Wave B5's
  own evidence) · **mobile-nav 11/11 live** (the 59th consecutive
  no-Tailwind-v4-bug proof; the capture re-run through the .mjs
  rewrite answers the same drawer contract:
  `visibility: visible`,
  `transition-property: transform, translate, visibility`, 8 links)
- **census 48/158 on both DBs at v1.2.100** (the canonical
  framework-excluding probe)
- The 5-shot p294 screenshot set PIL-verified (login, dashboard,
  reports, mobile-dashboard, mobile-nav-open — all five hashes
  unique, non-blank) with the drawer contract probe inside the
  capture (`visibility: visible`,
  `transition-property: transform, translate, visibility`, 8 nav
  links + the org link in the open drawer at 375×812)
- The full corpus re-pin (manifest 5036/1390/86 badge 6512 P294
  session_594; README + the Docker-alternatives quick-start section;
  AGENTS/PAD/CLAUDE + the P294 milestone; ledgersg_SKILL 2.78.0; the
  poster; both docker lines; DEPLOYMENT §7 + the v1.2.100 rung
  manifest entry; the API guide's P294 Addendum; the hostinger +
  dev-sandbox skills; TESTING.md; the runner header/provenance/TEST_PG_HOST)

## The deliverables beyond the code waves

- The `.env.example` P294 sweep row (the parity re-verified live:
  47 backend config() reads ⊆ the 48 template keys; 1 web read ⊆ 2
  template keys — zero drift)
- The backend Docker lane's P294 truths: `02-test-db.sh` gains the
  v1.2.100 RESTRICT first-boot probe + the honest `initdb-apply`
  provenance; `check_docker_health.py` gains the steady-state
  RESTRICT twin (the probes tuple); the compose/orchestrator carried
  no stale pins (verified)
- README's Quick Start gains the containerized-alternatives section
  (Option A the contained backend stack — the AI-agent lane with the
  per-service bind knobs; Option B the z-dev-sandbox mirror);
  AGENTS' contained-backend paragraph carries the P294 health-contract
  note
- `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` gains
  the grant-posture restore lesson (the 11-row first-baseline
  signature + the full §15 posture rider + the skip-the-blanket-grant
  alternative) — this session's own live find
- `docker/z_sandbox_last_refresh_summary.md` gains the P294 upstream
  row (the rung to apply at the mirror: `apply_p294_rung.py`)

## The REGISTERED items after P294

The S-L2 residue (the advisory-lock provable closure); the
recovery-row unique-completes constraint; the step-up family's sid
alignment; the cross-user logout RLS shape; the org-FK CASCADE
family beyond banking.payment (bank_account + the settings tables —
the owner's retention ruling); the populated-volume rehearsal (the
owner's z-mirror); the tax-owner ruling family; FIN-01 netting;
OPS-01 pagination; the bounded-batch row; the BCRS component
disclosure; the SB-I invariants; branch protection (the owner's);
z-mirror rebuild (the owner's); Django 6.1 (skipped); the
dev-mirror posture family (ignored by design).
