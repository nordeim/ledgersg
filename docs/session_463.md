# Session 463 — P229, the register-retirement wave (2026-12-16)

## The environment (the full-recycle shape)

`git pull` brought only the owner's session-462 log commit (`ff6adc45`
on top of the P228 push `05f4ebb3`); the codebase was unchanged since
P228. The recycle kept every binary (the PG 17 data tree with the
v1.2.71 rung, the redis-server binary, the venv, node_modules, the
chromium pair) and lost only the processes — `docs/setup_pg_z.sh`
restarted PG ("[pg] already running"), `docs/setup_leg_redis.sh`
re-proved Redis (+PONG; the "Text file busy" cp warning is the daemon
already holding the binary), and the :8000/:8001/:3000 trio came back
up. The baseline, re-verified BEFORE any change: **pytest 3980/3980 ·
vitest 1314/1314 · tsc 0 · eslint 0 · e2e:full 86/86 · mobile-nav
17/17 live (the dedicated family run + the e2e pass — the EIGHTEENTH
consecutive proof, NO TailwindCSS v4 bug; the CSS-first v4 setup
verified at `src/app/globals.css`) · rls_smoke 17/17 as `ledgersg_app`
on :8001 · census 42/141 on both DBs · schema header v1.2.71**. The
session's own baseline find: a 36-row RLS family failure traced to the
operator's own mid-run password experiment on `ledgersg_app` (the
tests' documented dev default is `CHANGE_ME_IN_PRODUCTION`; 62/62 on
re-run, then the full suite 3980/3980 clean).

## The audit (the mandated fresh-eyes pass)

Three read-only legs over the P228 changes + the standing register +
the mandated Docker/docs review: the register re-validated (every
P228-dispositioned row re-checked at source), the three 2026-12-16
reports' 55 rows re-mapped, and the backend contained-stack + docker/
mirror review (two Explore agents, read-only). The findings — the
validated material for this wave:

- **X1 (V10 / R3 LSG9-L01, "the smallest next candidate" per session
  462):** the four security-lifecycle events blacklist every
  outstanding refresh token through the ONE seam
  `_blacklist_all_user_tokens` — the MFA arm, the MFA disarm,
  change_password, the email-token password reset — but the acting
  sessions' ACCESS tokens ride their TTL (60 min dev / 15 min prod);
  `CORSJWTAuthentication` was stock SimpleJWT (signature+expiry only).
- **X2 (LSG10-I04):** the four RLS-absent reference tables carried the
  blanket §15 DML grant (DELETE on `core.app_user` with no runtime
  delete path anywhere; full DML on `core.currency` /
  `coa.account_type` / `coa.account_sub_type` with zero runtime
  writes).
- **X3 (the container-path CRITICAL):** the backend contained-stack
  compose mounted `../scripts` — resolving to the nonexistent
  `apps/scripts`; the repo root is `../../scripts`. The P154/P176
  gates assert only the literal, so the stack was DEAD as written (the
  api/beat containers crash-loop on the missing
  `seed_beat_tasks.py`; `up --wait` never converges).
- **X4:** the orchestrator's `shell` no-arg expansion (`"${@:-}"` →
  `bash ''` → 127, reproduced), `restart` without `--wait`,
  `POSTGRES_TEST_DB` never wired into the compose, the dead
  `APPEND_EVENT_EXISTENCE_SQL` constant, stale count comments.
- **X5:** `check_docker_health.py` + `02-test-db.sh` verified the
  census/seal/definer truths but nothing pinned the v1.2.72 class —
  a stale volume would stay green.
- **X6:** the docker/ mirror suite's expect-lines and baselines
  trailed the corpus (the runner pinned 3980; the README's P225
  proven-live block carried a factually-wrong count; the SKILL's
  §0.1/§6 read the P178-era figures).
- **X7:** DEPLOYMENT §12.3 shipped the three role-hardening
  statements as ONE invalid ALTER (the SET clauses are a separate
  `ALTER ROLE … SET` form — the exact syntax error this session hit
  live).
- The four statutory redesigns + the filing-governance defaults + the
  branch-protection owner action + the UX/scope notes stay REGISTERED
  (each its own rung + ADR + wave, the session-462 register verbatim).

## The fix (TDD-first — 18 gate rows across 2 modules: 15 RED first, then GREEN; then the fallout classes)

- **The gates RED on the unfixed tree:**
  `tests/security/test_access_revocation_p229.py` (12 rows — the
  four-event family a-d, the fresh-login-after-stamp row e, the
  second-boundary row f, the per-session rider pin g, the
  missing-iat refusal h, the OPTIONS skip i, the zero-token stamp j,
  the rung truth pair) + `tests/security/test_reference_table_grants_p229.py`
  (6 rows — the read-only reference tables a-c, the no-DELETE
  app_user d, the PUBLIC census e, the RLS-absent set pin f). 15 RED
  + 3 controls on the unfixed tree.
- **Schema rung v1.2.72** (the census HOLDS 42/141 — ONE ADDITIVE
  COLUMN + GRANT EDITS): the base `CREATE TABLE core.app_user` gains
  `access_revoked_before TIMESTAMPTZ NOT NULL DEFAULT
  '1970-01-01 00:00:00+00'` (the epoch default: every pre-rung token
  passes; the cutoff is opt-in per event) + the idempotent rung
  ALTER + the four §15 REVOKEs; the version header/banner/changelog
  bumped; applied to BOTH live DBs via `scripts/apply_p229_rung.py`
  (the apply_p228 precedent, with the column + grant-shape truth
  probes).
- **The Python rows:** the `AppUser` model gains the field; the seam
  `_blacklist_all_user_tokens` stamps the cutoff (even with zero
  outstanding tokens — the semantics are the EVENT); the
  `CORSJWTAuthentication.get_user` resource-layer check (ZERO extra
  queries — the stock fetch already loads the row).
- **The RED run's own live finds, fixed in-step:** (1) the harnesses
  mint post-arm tokens in the SAME wall-clock second — the original
  `<=` comparison killed them (a 40-row false-positive family); the
  second-boundary trade now floors the cutoff to its whole second and
  compares STRICT `<` (a same-second mint survives — the JWT `iat`
  claim carries whole seconds; the residual window shrinks from the
  TTL to under one second); (2) the p158 catalogue-parity regex broke
  three thousand lines away — a stray apostrophe in a P229 schema
  comment flipped the adjacent-literal string parity (SKILL
  convention 14, no apostrophes in SQL comments); (3) the 36-row
  version-pin sweep (36 + 5 pins re-aimed to v1.2.72); (4) the webauthn
  `_register_passkey` harness re-mints its token after the passkey
  arm (the fixture token dies with the arm); (5) the P228 push
  shipped with the product mypy ratchet RED (3 rows in
  `config/urls.py` — the P226/P227-era include seams lacked return
  annotations; fixed `URLPattern | URLResolver | None`; the tests-tree
  mypy pin reads 3441 against a P228 tree that measures 3550 — the
  +109 debt is pre-existing, REGISTERED, the p199 gate still passes);
  (6) the e2e passkey/passwordless specs re-driven to the new
  post-arm contract (the bounce to /login IS the proof; a spec that
  fails mid-flight leaves the passkey registered and cascades a
  `webauthn_locked` account through every later spec — the 15-failure
  run root-caused live) and the runner's corpus leg needs the backend
  started as `manage.py runserver 127.0.0.1:8000` exactly (a
  `0.0.0.0:8000` bind makes the forced-reset leg skip SOFT).
- **The Docker repairs:** the compose `../../scripts` mounts, the
  orchestrator's seed/reset paths + the `shell` no-arg repair +
  `restart --wait`, `POSTGRES_TEST_DB` wired into the compose db env,
  the health check's P229 rung probes (the column + the read-only
  reference grants on both DBs, the self-test's stale-volume cases),
  `02-test-db.sh`'s `verify_p229_rung_or_die`, and the orchestrator
  `version` markers (the column + the grant shape, with the
  STALE-volume warnings). Verified statically (bash -n, YAML parse,
  the P110/P141/P154/P176 gates — 134/134) — no Docker daemon exists
  in this sandbox (the standing limitation).
- **The docs batch:** the manifest 3998/1314/86/5398 (via
  `scripts/bump_status_corpus_p229.py`), the six corpus surfaces
  (README badge/rows/comments, CLAUDE rows, AGENTS/PAD headers +
  Key-Metrics/Test-Breakdown rows, DEPLOYMENT §7), the poster (P229
  tiles/stat-note/foot-prov/schema), CHANGELOG 3.99.62, the API guide
  3.99.34 (the post-event 401 `access_revoked` contract + the
  same-second semantics), DEPLOYMENT §12.3's three-statement fix +
  §13's v1.2.72 ladder row, the Hostinger skill's figures, TESTING.md's
  tail count, the docker/ mirror suite (the P229 brief + the SKILL
  baselines + the env/tunnel addenda + the runner's 3998
  expect-lines), the sandbox-setup SKILL's P229 notes, and the
  `.env.example` parity re-proof (213 rows; the wave adds no env
  var).

## The final matrix (the wave's Definition of Done)

pytest **3998/3998** · vitest **1314/1314** · tsc 0 · eslint 0 · ruff
0 · mypy product ratchet **0/0** (the in-step urls.py fix) ·
rls_smoke **17/17** as `ledgersg_app` on :8001 · **e2e:full 86/86**
(the corpus leg live — the third run, after the passkey/passwordless
re-drive; the first run's 15 failures root-caused to the mid-flight
spec abandonment cascade) · mobile-nav 17/17 live (the EIGHTEENTH
consecutive proof, NO TailwindCSS v4 bug) · census **42/141** on both
DBs · schema **v1.2.72** on both DBs · the Docker static family
134/134 · the corpus pins 60/60 · the env parity 213/213 · the
screenshots 2754–2763 (the P228 surface set mirrored: login,
dashboard, invoices, ledger, settings, banking, the reports pair with
the tabs verified distinct, the mobile-nav pair with the drawer
verified open) · badge **5380 → 5398**.

## The standing register after this wave

The four statutory redesigns (F7 supersession, the F8 final-return
creation route, payment reconciliation, the UEN claim-verification)
+ the filing-governance defaults + the GitHub branch-protection owner
action + the UX/scope notes (the overdue-filing alert variant, the
full `today` threading) stay REGISTERED. Two additions retired:
**V10** (closed; the per-session `revoke_session` single-lineage rider
stays TTL-riding — per-user cutoff semantics cannot name ONE lineage
without a per-sid registry) and **LSG10-I04** (closed; the app_user
column-level arm deliberately NOT taken — the ORM full-row SELECT
contract). New REGISTERED debt from this session's finds: the
tests-tree mypy pin (published 3441 vs the P228 tree's 3550; the P229
tree measures 3541 — 9 fewer, the gate modules typed at birth) and
the full `up && onboard` on a fresh volume (no Docker daemon here —
the standing limitation). The dev/demo posture family stays IGNORED
per the owner's standing instruction.
