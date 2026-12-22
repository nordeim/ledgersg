# REMEDIATION PLAN — P295 (2026-12-23, session 596): the tree's own writability — the read-only volume's fixture truth + the register's standing rows

> The inputs: (a) the standing self-audit mandate re-run over the
> P294 changeset (commit `955f4023`, audited twice — a fresh-eyes
> subagent pass over every family + a personal source verification
> of every finding): **0 Critical, 1 High, 1 Medium, 3 Low, 9
> Info** — the P294 core held (the unique_uen mint, the
> `_canonical_uuid` route gate, the v1.2.100 rung, the rc==3 trio,
> the stamper shape-check, the CSS-compile hardening all verified
> correct against their contracts), but the wave's own headline
> artifact carries a mirror-breaking collision (H-1: the new
> session fixture's unconditional `mkdir` against the mirror's
> read-only `/repo` mount) and the just-repaired ratchet carries a
> false-negative window (M-1). (b) The register's standing rows
> re-validated at HEAD `af5ad4ea` (every row at source): 3 rows
> ADMITTED (the recovery-row unique-completes rung; the apply
> family's 17 ungated siblings; the cross-user logout identity
> gate), 5 rows HELD (FIN-01 netting, OPS-01 pagination, the
> bounded-batch row, BCRS disclosure, SB-I invariants —
> ruling-bound or measurement-gated per their standing
> dispositions). (c) No new audit-report batch landed (the six
> 2026-12-21 reports stay the baseline, 66 in
> `docs/AUDIT_INDEX.md`); their 4 STILL_OPEN partials/residuals
> are verified CLOSED at HEAD (the live `banking.payment` org FK
> reads RESTRICT; the runner header carries 158; the provenance
> rewrite reads `mirror-initdb`; DEPLOYMENT's v1.2.90 entry names
> `apply_p274_rung.py`). (d) The mobile-nav standing probe: 11/11
> green at 375×812 (the 60th consecutive) — the v4
> `transition-[transform,translate,visibility]` contract present;
> no Tailwind v4 bug. (e) The baselines held: pytest 5036/5036
> (bare, zero skip), vitest 169 files / 1390.

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P294-changeset audit family (the standing self-audit mandate)

| # | The finding | Verified at source | Disposition |
| --- | --- | --- | --- |
| H-1 (High) | the whitenoise-closure session fixture (`conftest.py:50-52`) calls `Path(settings.STATIC_ROOT).mkdir(parents=True, exist_ok=True)` unconditionally — on the z-mirror pytest runs from `/repo/apps/backend` and `/repo` is bind-mounted READ-ONLY (`docker-compose-z-dev-sandbox.yml:167` `- ../:/repo:ro`; the runner's own comment at `run_z_sandbox_tests.sh:349` names it; the family already works around it for ruff via `RUFF_CACHE_DIR`); a git checkout never carries the empty `staticfiles/` dir, so on the next mirror run the autouse session fixture raises `PermissionError`/EROFS during setup → EVERY test errors at setup → the 5036-lane fails wholesale — the exact environment this wave was built to unblock | `conftest.py:50-52` + `config/settings/testing.py` (NO STATIC_ROOT override — the grep is empty) + `base.py:299` (`STATIC_ROOT = BASE_DIR / "staticfiles"`, inside the tree) + the compose `:ro` mount | **Wave A** |
| M-1 (Medium) | the warnings ratchet's zero-count repair opens a false-negative: the new discriminator (`warnings_ratchet.py:107-115`) treats a summary carrying "N passed/failed" as measured — but pytest exits 2 with `10 passed, 1 error in 3.4s` when SOME files collect while one fails collection: `measured` matches, the warnings count reads a legitimate 0, and the gate prints `RATCHET OK (0/0)` while part of the family never ran — a partial collection error sails through green (the refusal predicate has no errors arm; the "N failing rows" NOTE fires only for `failed`, never `error`) | `warnings_ratchet.py:83` (rc=2 passes) + `:107-115` (the predicate) | **Wave B** |
| L-1 (Low) | `apply_p294_rung.py`'s `_psql()` regresses to the pre-p278 shape — `PG_BIN` treated as a DIRECTORY (`Path(pgbin) / "psql"`), no existence check, no typed not-found refusal — while its own docstring (copied from p288) documents the BINARY-path convention; p286/p288 carry the settled shape (candidates + `Path.exists()` + typed `SystemExit(2)`); an operator following the family runbook gets an untyped `FileNotFoundError` traceback on a statutory script | `apply_p294_rung.py:28,119-123` vs `apply_p288_rung.py:104-112` | **Wave C** |
| L-2 (Low) | the a2 poison test's cleanup fixture is teardown-ONLY (`test_fixture_isolation_p294.py:136-147` — `yield` first, delete after): a run killed mid-a2 (the mirror's documented stale-PID class — the very scenario the file reproduces) leaves the committed legacy-UEN row behind, and the NEXT run's a2 fails with `IntegrityError` at its own poison insert — the pin becomes the poison (the conftest fixture is immune post-Wave-A; only a2 is a victim) | `test_fixture_isolation_p294.py:136-159` | **Wave C** |
| L-3 (Low) | the P294 correction surfaces themselves carry stale numbers — `docker/z_sandbox_last_refresh_summary.md:116` reads "the badge **6494 → 6510**" (the truth: 5036+1390+86 = **6512**) and "5019 → 5036 (+15)" (the truth: **+17**); `scripts/status_manifest.json`'s note reads "the runner header counts re-pinned … 4292→5019" (the header actually moved 4292→**5036**) — the identical header-truth drift class (L-B/R1-M02b) Wave B set out to close | the summary line + the manifest note vs the runner header (`run_z_sandbox_tests.sh:18` carries 5036) | **Wave B** |
| I-9 (Info) | `apps/backend/staticfiles/` is minted by the new fixture (and by any collectstatic) but absent from `.gitignore` (only `.pytest_cache/` rides it) — future content would surface as untracked noise or sweep into `git add -A` history | `.gitignore:69` | **Wave A** |

**The clean seams (audited twice, no action)**: the `unique_uen`
mint (the local-company shape passes `validate_uen`; ~29.9
bits/draw — the collision exposure ≈ 5×10⁻⁴ within a 1000-org
run, acceptable for the isolation purpose); the `_canonical_uuid`
route gate (compatible with every lawful mint — the only platform
mints are `RefreshToken.for_user` writing `str(user.pk)` and the
post-gate rotation copy; the edge matrix refused every
non-canonical shape); the v1.2.100 rung (inline §3 and §13 agree
on the constraint name; the DO-block drop-loop is precise and
idempotent; the orphan NOT VALID fallback never deletes a
statutory row); the rc==3 semantics (exit 3 iff every failure was
refused-earlier — `_stamp_schema_rung.py:426-429`); the
`--applied-by` shape-check (runs before any DB touch; excludes
every injection shape; all family labels pass); the four new test
files (17 tests, all behavioral or the established source-pin
idiom); the runner/initdb/health Wave-B truths; the CSS-compile
hardening (verified live: `tailwindcss/index.css` resolves through
the runtime; `tw-animate-css` falls through to `resolve.paths`
probing); the pytest.ini dead-key repair.

### The register's standing rows (re-validated at HEAD, the admission ruling)

| # | The row | Verified at source | Disposition |
| --- | --- | --- | --- |
| R1 (register row 1) | the recovery-row unique-completes constraint — the retention-purge recovery audit row (`RETENTION_PURGE_RECOVERED` in `audit.event_log`) has idempotency enforced ONLY at the application layer (`_recovery_row_claimed`'s check-then-emit, `retention_service.py:1037-1052`, its own docstring names the residual: "both racers check before either commits"); NO unique constraint exists anywhere on `event_log` (the only indexes are the four NON-unique performance indexes at `database_schema.sql:1947-1950`) — two racing `--verify` runs can land duplicate CRITICAL rows | `retention_service.py:1019-1052` + the schema grep (exhaustive — no `CREATE UNIQUE` touches `event_log`) | **Wave D** (rung v1.2.101) |
| R2 (register row 2) | the apply family's remaining sibling gates — 17 of the 19 stamping members (p244/p245/p249/p251/p253/p258/p264/p265/p274/p275/p278/p279/p280/p281/p282/p285/p286) lack the settled ordered-history pre-flight gate (the marker scan: `_pre_flight_gate`/`VERBOSITY=verbose` appear ONLY in p288+p294); the probe-failure honesty split is combined into one "verification FAILED" copy in p278/p280/p281/p282 (and the p264/p265 FINAL probes); **p253 has NO postcondition probe at all** (the DDL's exit code plus the stamper is its whole verification) | the marker scan + `apply_p278_rung.py:140-148` (the combined copy) + `apply_p253_rung.py:84-99` (no probe) | **Wave F** |
| R3 (register row 3) | the cross-user logout RLS shape — `logout_view` (`views/auth.py:249-254`) presents the refresh token to `logout_user` with NO check that the token belongs to `request.user`; the fence write (`auth_service.py:1109-1113`) takes `user_id` from the PAYLOAD while the RLS GUC `app.current_user_id` is set from the ACCESS-TOKEN caller (`tenant_context.py:136-147`); a cross-user presentation hits `WITH CHECK (user_id = core.current_user_id())` (`database_schema.sql:12896-12901`) and answers an unhandled 500 (fail-loud, present since P291, registered P293 Info-7; dev/test run superuser-blind — the same blindness class as P285's R5-H-04; zero tests cover the cross-user shape) | the view + the service + the middleware + the policies, all read at source | **Wave E** |

**The held rows (stay REGISTERED, no action this wave)**: FIN-01
netting (ruling-bound — the settlement owner's signed-net +
counter-leg evidence model; the non-cash P274 guards already
landed); OPS-01 pagination (measurement-gated — the P278
graduation rule; no ceiling failure recorded); the bounded-batch
row (measurement-backed at 10k: 3.67s vs the 60s ceiling, ~16×
headroom); BCRS component disclosure (ruling-bound — the tax
owner's visibility ruling; the mechanical exclusion landed
P285/B3); SB-I invariants (info-level, documented invariants);
S-L2 advisory-lock (design wave the owner calls); the step-up sid
alignment (owner-callable doctrinal); the org-FK family beyond
banking.payment (the owner's retention ruling); the tax-owner
ruling family; the GitHub branch-protection rows; z-mirror rebuild
(the owner's); Django 6.1 (skipped — django-celery-beat 2.9.0 pins
`<6.1`); the dev-mirror posture family (ignored by design).

## §1 The waves (RED → GREEN, every code change test-first)

### Wave A — the tree's own writability (H-1 + I-9)

The doctrine: a test session's writable surfaces must never live
inside the checkout — the mirror's `/repo:ro` mount is the
family's own documented environment, and the suite's noise
closure must hold there exactly as it holds on the authoring
sandbox. The fix decouples at the SETTINGS layer (the same
contract `collectstatic` gives production: STATIC_ROOT is where
the host says it is, never where the tree happens to be).

- **A1** `config/settings/testing.py`: `STATIC_ROOT` rebinds to a
  guaranteed-writable path OUTSIDE the repo tree
  (`Path(tempfile.gettempdir()) / "ledgersg_test_staticfiles"`).
  The conftest session fixture stays (it now ensures the TEMP path
  — belt-and-braces, and w2's pin is the fixture's own contract).
- **A2** RED first: `tests/core/test_static_root_noise_p294.py`
  gains w3 — the read-only-tree contract: the testing profile's
  STATIC_ROOT must resolve OUTSIDE the repo tree (a `Path`
  containment assertion against `BASE_DIR`), so no read-only
  checkout can ever break the session fixture. RED today (the
  current STATIC_ROOT IS `BASE_DIR/"staticfiles"`).
- **A3** the root `.gitignore` gains `apps/backend/staticfiles/`
  (the dev-server/collectstatic artifact never rides `git add`).

### Wave B — the ratchet's own error arm + the correction surfaces' own numbers (M-1 + L-3)

- **B1** `scripts/warnings_ratchet.py`: the refusal predicate
  gains the errors arm, scoped to the SUMMARY LINE (never whole
  stdout — that was the p209-filename false-positive class the
  P294 repair closed): a summary matching `\b\d+ errors?\b`
  refuses (a partial collection never measures a green 0). RED:
  the synthesized partial-collection summary (`10 passed, 1 error
  in 3.4s`) answers the refusal; the clean zero (`1234 passed in
  5.0s`) stays green; the p209-filename stdout shape stays green
  (the regression guard for the P294 fix itself).
- **B2** `docker/z_sandbox_last_refresh_summary.md:116`: the badge
  `6494 → 6510` → `6494 → 6512`; `5019 → 5036 (+15)` →
  `(+17)`.
- **B3** `scripts/status_manifest.json` note: the header re-pin
  reads `4292→5036` (never the intermediate 5019).

### Wave C — the applier's own conventions (L-1 + L-2)

- **C1** `apply_p294_rung.py`'s `_psql()` adopts the p286/p288
  settled shape: candidates (`PG_BIN` as the BINARY path, then
  `shutil.which("psql")`), `Path.exists()` check, the typed
  `SystemExit(2)` "psql not found" refusal; the docstring's
  PG_BIN line stays (it already documents the binary-path
  convention). RED: the missing-psql shape (PG_BIN pointing at a
  non-existent path, no PATH psql) answers the typed exit 2,
  never an untyped traceback.
- **C2** `test_fixture_isolation_p294.py` a2's cleanup fixture
  gains the setup-side arm: the legacy-UEN row is deleted BEFORE
  the poison insert too (a crashed prior run's residue never
  blocks the reproduction; the poison insert becomes
  crash-residue-idempotent).

### Wave D — the recovery-row rung (v1.2.101, register row R1)

- **D1** the schema rung v1.2.101: the partial unique index
  `CREATE UNIQUE INDEX uq_event_log_recovery_completes ON
  audit.event_log ((new_data->>'completes')) WHERE action =
  'RETENTION_PURGE_RECOVERED'` — the family's dirty-volume
  doctrine applies (audit rows are immutable/NO-DELETE: the rung
  counts existing duplicates FIRST — 0 → create; >0 → the
  duplicate-evidence NOTICE + skip, never deletes a statutory row
  to land a constraint). The inline §3 gains the index for fresh
  loads; the §13 rung re-applies for held volumes; the §14
  changelog ladder gains the v1.2.101 entry (NEWEST-FIRST); the
  fresh-boot seed family gains the v1.2.101 row; the version
  banner 1.2.100 → 1.2.101. Census HOLDS 48/158 (an index moves
  no pg_policies rows). RED: the rung test file mirrors the
  family's matrix (the index exists + is partial + is unique; a
  duplicate insert refuses with the unique violation; a
  non-recovery action row with the same completes value COEXISTS
  — the partial predicate's own pin; the re-apply is idempotent;
  the dirty-volume skip lands the NOTICE).
- **D2** `scripts/apply_p295_rung.py`: the family's established
  shape (the pre-flight gate, the stamper with `--rung-version
  1.2.101`, the rc==3 typed already-ahead warning, the
  postconditions: the index exists + is unique + is partial).
- **D3** the emit side: `_emit_recovery_row`'s two call arms
  catch the unique-violation `IntegrityError` as the
  "already-claimed" idempotent outcome (the losing racer of the
  documented both-check-before-either-commit window — the
  residual the register carried since P289 closes at the DB
  layer). The b5f pin strengthens from the sequential shape to
  the true interleave: the DB refusal IS the outcome. RED: the
  interleave test (two emits against one row id — the second
  answers the idempotent catch, exactly one row lands).
- **D4** the in-step re-pins the version bump forces: the
  p286-tail future-row probe (`test_migration_machinery_tail_p286.py:194`
  `1.2.101` → `1.2.102`), the ~33 header-banner pins across the
  test corpus (`Version: 1.2.100` → `1.2.101` — the established
  in-step convention), the v1.2.100 rung test's seed-family
  expectations.

### Wave E — the logout route's own identity gate (register row R3)

- **E1** `auth_service.logout_user` gains the keyword-only
  `caller_id` parameter: after the payload decode, when
  `caller_id is not None`, both sides canonicalize through the
  existing `_canonical_uuid`; a mismatch (or a non-canonical
  payload claim) answers the TYPED `ValidationError`
  (`refresh_not_owned` — the refresh route's own 401 mapping
  family) BEFORE the blacklist AND before the fence write — a
  foreign-credential presentation takes NO side effects (a
  possessor must not DoS the victim's lineage; the refusal itself
  is the report). `caller_id=None` (the default) keeps the
  standalone-service shape for the direct test/admin callers.
- **E2** `views/auth.py` `logout_view`: passes
  `caller_id=request.user.pk`; gains the `except ValidationError`
  → 401 mapping (the refresh view's own shape,
  `{"error": {"code": ..., "message": ...}}`).
- **E3** RED tests: the cross-user shape under the REAL RLS GUC
  (the session sets `app.current_user_id` to the CALLER — not the
  superuser-blind dev shape; a foreign refresh token answers the
  typed 401, NO fence row, NO blacklist row); the lawful same-user
  control (the fence row lands, the blacklist runs, 200); the
  standalone-service control (`caller_id=None` — the pre-gate
  behavior holds); the non-canonical-claim twin (a
  signature-valid empty-user_id refresh under a caller — the
  typed refusal, never the 500).

### Wave F — the apply family's own alignment (register row R2)

- **F1** `scripts/_rung_pre_flight.py`: the shared module — the
  p294 gate extracted verbatim, parameterized
  (`pre_flight_gate(db, psql, env, rung_version, script_label) ->
  str` + `version_tuple`); the docstring names p288/p294 as the
  inline references and the module as the canonical shape for
  future rungs.
- **F2** the 17 ungated siblings adopt it: each gains its
  `RUNG_VERSION` constant (hoisting the literal its stamper
  invocation already carries — one source of truth per file) and
  the gate call before its DDL loop, with the verdict handling
  (already-ahead → the typed skip, exit 3 posture; refused → the
  typed fatal, exit 1). The green path is UNCHANGED when the
  volume is at/below the rung (the gate only adds the refusal).
- **F3** the probe-failure honesty split: p278/p280/p281/p282's
  combined "verification FAILED" copy splits (a failed PROBE —
  rc != 0 — answers "the postcondition probe itself failed
  (fatal)" over an unobserved state; a probe that MEASURED the
  wrong count answers "verification FAILED"); the p264/p265 FINAL
  probes adopt the same split.
- **F4** p253 gains its postcondition probe (the column exists:
  `information_schema.columns` count == 1 for
  `core.totp_device.skipped_window_start`) with the split copy.
- **F5** the tests: the shared module's behavioral matrix (the
  already-ahead volume skips the DDL; the empty ledger proceeds;
  the malformed row answers the typed refusal; the damaged
  held-volume refusal; the fresh-boot discriminator — driven
  against scratch databases, the p244 a2 idiom); the 17 adoptions
  pinned by source (the d3 idiom: each script carries the gate
  import + the gate call before its DDL); the split + p253 probe
  pinned behaviorally (a failing probe answers the probe-failure
  copy, never the verification copy).

### Wave G — the corpus + the owner-mandated deliverables

- **G1** the corpus re-pin: `scripts/status_manifest.json`,
  README, AGENTS, PAD, CLAUDE, ledgersg_SKILL, the poster, both
  docker lines, DEPLOYMENT, API guide, TESTING.md, the dev-sandbox
  skill — the new counts, the v1.2.101 banner, the P295 wave.
- **G2** the root `.env.example` re-validation sweep (the
  variable-per-read parity against `config.settings` + the web
  pair).
- **G3** the DEPLOYMENT/API-guide alignment review against the
  wave's seams (the logout caller contract; the rung manifest's
  v1.2.101 entry; the apply-family gate doctrine).
- **G4** the screenshots: the canonical P-series pair (login,
  dashboard, mobile-dashboard, mobile-nav-open, reports) from the
  remediated dev servers, PIL-verified, under `docs/screenshots/`.
- **G5** `worklog.md` + `CHANGELOG.md` (3.117.0) +
  `docs/session_596.md`.

## §2 The gate matrix (the definitive run)

pytest (bare, `--reuse-db --no-migrations`) — the full count with
the Wave A–F additions, ZERO skip; vitest 169+ files / 1390+
tests; `npm run typecheck` 0; `npm run lint` 0; e2e
`npm run test:e2e:full` 86+; `make lint` ×3 + `make typecheck` +
`make lint-mypy` + `make lint-mypy-tests` + `make warnings-ratchet`
(the errors arm live); census 48/158 on both DBs at v1.2.101;
corpus drift gate green; screenshots PIL-verified.

## §4 The in-flight finds (surfaced DURING execution — added to scope, all TDD-first)

- **L-1b (the convention clash, found by C1's own live re-check)** —
  the L-1 repair exposed the deeper split: the SHARED stamper's
  `_psql_args` treated PG_BIN as a DIRECTORY while the p286/p288
  appliers (and the repaired p294) treat it as the BINARY path — one
  invocation chain, two conventions; an operator following the
  runbook (the binary path) got the applier working and the STAMP
  step crashing with an untyped FileNotFoundError/NotADirectoryError
  (reproduced live: `apply_p294_rung.py` rc=1 mid-stamp). The
  stamper's resolution becomes DUAL-TOLERANT (a file → use it; a
  directory → PG_BIN/psql; neither → which psql; nothing found → the
  typed exit-2 refusal) — pinned by d2d (the refused-earlier probe
  under the binary-path convention, exit 3, no write). The Wave-F
  adoption then surfaced the SAME split in the p244-family's
  `_resolve` (PG_BIN as directory) and the p253-family's
  `_psql`/`_psql_args` (the sandbox-path default + directory join):
  both families adopt the dual-tolerant resolution (live-verified:
  all 17 siblings answer the typed exit 3 against the live v1.2.101
  volumes with the DDL never running).
- **The test-volume orphan residue** — the rung DDL's re-apply on
  test_ledgersg_dev answered the 21-orphan NOTICE (the baseline
  suite's committed payment rows whose orgs the replica-mode cleanup
  fixtures deleted — the P294 session's own 3-orphan class, grown by
  the interim full-suite runs). Cleaned (21 rows) + the payment FK
  VALIDATED — the rung's own doctrine ("validate after the cleanup").
- **The in-step test re-aims (the stronger contract's honest cost)**
  — the gate's typed exit 3 changed four behavioral pins that drove
  the OLD semantics (p263's f5a idempotent re-run + f5b swap; the
  p286-tail c2b already-ahead; the p287 b1/b1b visibility pair): the
  scratch volumes (fresh loads seeded at the head) now gate every old
  rung to the no-op, so f5a/c2b re-aim at the exit-3 truth and
  f5b/b1/b1b wind the scratch LEDGER back to the rung's era (the
  true held-volume shape). The f6 source pin re-aims at the
  RUNG_VERSION constant (the same doctrine, one source of truth).
- **The final-phase find (the Wave-G re-pin's own gap, caught by the
  definitive run)** — the session boundary cut the final verification
  mid-flight; the post-recycle definitive re-run answered 5081/8: the
  Wave-G corpus re-pin had been written after the last full suite
  run, so its green was an inference. The 8: three p216-family
  version literals still asserting v1.2.100 (the in-step comments
  present, the literals un-flipped, and the P295 comment copy
  described the v1.2.100 change — all corrected at the assertions);
  five correction-surface pins (the AGENTS version cell + Total; the
  PAD backend/version cells; the z-sandbox summary pointer rows; the
  dev-sandbox setup-skill header). The triage also caught the
  unguarded truth drift: six living docs claimed the vitest count at
  170 files where both measured runs read 169 (the P294-era records
  stay history). All repaired in-step; the corpus families
  re-verified; the definitive gates re-OBSERVED (5089/5089 ZERO
  skip, e2e 86/86 the full minted lane, vitest 1390/1390, tsc 0,
  eslint 0). The lesson rides §3 decision 5: a corpus re-pin is
  green only when the definitive run observes it.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The H-1 fix layer** — the settings rebind (over a
   try/except in the fixture): the closure decouples from tree
   writability at the layer that OWNS the value; the fixture
   stays as the belt-and-braces existence guarantee; w1/w2 stay
   green in every environment (verified against their assertion
   shapes — w2 reads `settings.STATIC_ROOT`, w1 measures the
   middleware load's warnings).
2. **The logout gate placement** — the service carries the gate
   (over a view-only check): the service stays standalone-drivable
   (`caller_id=None` preserves the direct-caller shape), the view
   is the one place the caller identity exists, and the refusal
   is the refresh route's own typed-401 family. NO side effects on
   a foreign presentation (the blacklist of a foreign token would
   hand any possessor a session-DoS vector; the possession is
   already the compromise — the refusal is the report).
3. **The shared module for the 17** (over 17 inline copies): one
   canonical extraction of the battle-tested p294 gate; p288/p294
   keep their inline gates as the references (the family note
   documents the shape; no battle-tested statutory script is
   rewritten without cause).
4. **v1.2.101 for the recovery row** (the register's own "needs
   its own rung" note): the partial unique index + the
   dirty-volume doctrine; the emit-side catch converts the losing
   racer to the idempotent outcome — the documented P289 residual
   closes at the DB layer, the same layer that owns every other
   immutability guarantee on `audit.event_log`.
5. **The in-step re-pins ride their waves** (over a deferred
   batch): the version-family pins move WITH the banner bump (the
   P294 lesson — a deferred re-pin is a race the definitive run
   always loses).
