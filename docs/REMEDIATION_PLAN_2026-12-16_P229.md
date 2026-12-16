# REMEDIATION PLAN — P229 — 2026-12-16 (session 463)

## The register-retirement wave — the access-token resource-layer revocation (V10, the standing register's own "smallest next candidate") + the §15 reference-table grant tightening (LSG10-I04) + the backend-Docker mount bug

The head: `ff6adc45` (the owner's session-462 log commit on top of the
P228 push `05f4ebb3`; the codebase unchanged since). The environment
was the full-recycle shape (PG 17 rootless with the v1.2.71 rung
verified on BOTH live DBs, Redis, the venv, node_modules +
chromium-1208, the :8000/:8001/:3000 trio). The baseline re-verified
BEFORE any change: **pytest 3980/3980 · vitest 1314/1314 · tsc 0 ·
eslint 0 · e2e:full 86/86 · mobile-nav 17/17 live (the dedicated
family run + the e2e:full pass — the EIGHTEENTH consecutive proof, NO
TailwindCSS v4 bug; the mobile navigation menu works as expected; the
standing verdict holds — the CSS-first v4 setup verified at
`src/app/globals.css`) · rls_smoke 17/17 as `ledgersg_app` on :8001 ·
census 42/141 on both DBs · schema header v1.2.71**. The session's
own live finding during the baseline: the 36-row RLS-app-role family
failure was the operator's own password experiment mid-run (the
`ledgersg_app` role re-pinned to its documented dev default
`CHANGE_ME_IN_PRODUCTION` — the tests' own contract; 62/62 on
re-run, then the full suite 3980/3980).

## This session's own audit (the mandated fresh-eyes pass over the recent changes)

Three legs, all read-only against the unfixed tree: the standing
register re-validation (2-a — every P228-dispositioned row re-checked
at source), the three-report closure validation (2-b — all 55 rows of
the 2026-12-16 family re-mapped), and the mandated Docker/docs review
(2-c — the backend contained-stack four + the docker/ mirror suite).
The dev/demo posture family stays IGNORED per the owner's standing
instruction (the z_sandbox tunnel mirrors are intentional; untouched).

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---|---|---|---|
| X1 | **V10 / R3 LSG9-L01 — the access token survives its TTL after the security-lifecycle arm** (the standing register's own "smallest next candidate" per session 462). Four events blacklist every outstanding refresh token — the MFA arm (`mfa_service.py:590`), the MFA disarm (`:655`), change_password (`auth_service.py:742`), and the email-token password reset (`auth_service.py:1074`) — all through the ONE seam `_blacklist_all_user_tokens`, whose own docstring documents the residual ("the acting session's access token survives its own TTL; the refresh rotation is what dies"). `CORSJWTAuthentication` is stock SimpleJWT (`authentication.py:10` — signature+expiry only, no resource-layer session validation); the access TTL is 60 min dev / 15 min prod | Low (Medium for statutory use) | CONFIRMED open at source (all four call sites walked; SimpleJWT `AccessToken` payload carries `iat` as int epoch seconds — verified live) | Schema rung (S1) + Python fixes (P1/P2) + gates (G1) |
| X2 | **LSG10-I04 — the four RLS-absent reference tables carry the blanket §15 DML grant** (`GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA …`): the app role holds DELETE on `core.app_user` (no runtime delete path exists anywhere — verified by sweep; the PDPA erasure redacts, never deletes the row) and full DML on `core.currency`, `coa.account_type`, `coa.account_sub_type` (zero runtime writes — schema-seeded reference data; the only `get_or_create` on AccountType is a superuser-run test). The audit's own posture note: "keep the column-level grants tight" | Info (defence-in-depth) | CONFIRMED at source (§15 grant block walked) + live-DB catalogue | Schema rung (S2) + gates (G2) |
| X3 | **The backend contained-stack compose mounts `../scripts` — which resolves to `apps/scripts`, a directory that does not exist** (the scripts tree lives at the repo root; the P176 gate itself uses `parents[4]/scripts`). Docker creates an empty dir at the path, `/repo-scripts/seed_beat_tasks.py` is missing in the api/beat containers → crash-loop, `up --wait` never converges; the `seed`/`reset` subcommands (`$SCRIPT_DIR/../scripts/…`) miss the same way. The P154/P176 gates assert only the literal string, so the suite stays green over a broken stack — the exact "green gate over a broken state" class | High (the container path is DEAD as written; static-only verifiable here — no Docker daemon in this sandbox) | CONFIRMED by path resolution (`apps/backend/../scripts` = `apps/scripts`, absent; `ls` verified) + the orchestrator grep | Docker fixes (D1) |
| X4 | The orchestrator's `shell` no-arg invocation expands `"${@:-}"` to ONE empty argument (`bash ''` → exit 127, empirically reproducible); `restart` lacks `--wait` (sleep 3, then a stale health probe); `POSTGRES_TEST_DB` is never wired into the compose environment (the health check and `02-test-db.sh` read it from different sides — a host-only export probes a database the db container never created); `check_docker_health.py` carries a dead `APPEND_EVENT_EXISTENCE_SQL` constant and two stale count comments | Low | CONFIRMED at source (bash behaviour test for `shell`) | Docker fixes (D1) |
| X5 | `check_docker_health.py` verifies census 42/141 + the seal body + definer hygiene + beat rows — but NOTHING pins the v1.2.72 class (a column addition + a privilege narrowing). A stale volume missing the rung stays green: the dating stops at the v1.2.17+ `apportionment_rate` marker | Medium (the health check is the contained stack's own truth surface) | CONFIRMED at source (the 12-check walk) | Docker fixes (D2) |
| X6 | The docker/ mirror suite's expect-lines and baselines trail the corpus: `run_z_sandbox_tests.sh` pins backend 3980 at three sites; `docker/README.md`'s proven-live block carries a factually-wrong P225 count (3980 where the P225 refresh measured 3879) + a three-waves-stale "expect 3911" row; `z_sandbox_last_refresh_summary.md`'s context block still reads the P205-era figures; the SKILL's §0.1/§6 baselines read the P178-era counts (1119 web) | Low (docs drift; the parity gate pins the runner's expect-lines only at its own check sites) | CONFIRMED at source (line walks) | Docs batch (D3) |
| X7 | `docs/DEPLOYMENT.md` §12.3 ships the three-statement role hardening as ONE ALTER statement (`ALTER ROLE … WITH LOGIN PASSWORD '…' SET statement_timeout = '30s' SET idle_in_transaction_session_timeout = '60s';`) — invalid PostgreSQL syntax (the SET clauses are a SEPARATE `ALTER ROLE … SET` form); an operator following the runbook verbatim hits the syntax error this session hit live | Low | CONFIRMED live (the exact statement fails with `ERROR: syntax error at or near "SET"`) | Docs batch (D4) |
| X8 | The four statutory redesigns (F7 supersession, F8 final-return creation route, payment reconciliation, UEN claim-verification) + the filing-governance defaults + the GitHub branch-protection owner action remain REGISTERED (each its own rung + ADR + wave — the session-462 register verbatim) | Registered | Re-validated at source (all still open) | stays REGISTERED |
| X9 | The UX/scope notes (the overdue-filing alert variant going silent on/after the due date; the full `today` threading of the remaining dashboard surfaces) remain REGISTERED | Registered | Re-validated at source | stays REGISTERED |

## The standing register after this wave (the two additions retired; the rest unchanged)

The four statutory redesigns + the filing-governance defaults + the
GitHub branch-protection owner action + the UX/scope notes stay
REGISTERED. **V10 retires** (closed by S1/P1/P2/G1 — with the
per-session `revoke_session` single-lineage arm documented as the
remaining TTL rider: a user-initiated single-session sign-out kills
that lineage's refresh but its in-flight access token rides the TTL —
per-user cutoff semantics cannot name ONE lineage without a per-sid
registry, a column the OutstandingToken table does not carry; the
REGISTERED note records it). **LSG10-I04 retires** (closed by S2/G2 —
the §15 rung narrows the reference-table grants to the runtime
reality; the app_user column-level arm stays table-wide by the ORM
full-row contract, documented in the decision register). The
dev/demo posture family stays IGNORED per the owner's standing
instruction.

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Leg B)

### Schema rung v1.2.72 (the §13 ladder discipline: the edits land at the schema file, the rung re-applied to BOTH live DBs, the census HOLDS at 42/141 — one column and grant edits are not policies)

- **(S1) The access-revocation cutoff column (X1):** the base
  `CREATE TABLE core.app_user` gains
  `access_revoked_before TIMESTAMPTZ NOT NULL DEFAULT '1970-01-01 00:00:00+00'`
  (the epoch default: every existing token passes — the cutoff is
  opt-in per security event); the v1.2.72 rung block carries the
  idempotent `ALTER TABLE core.app_user ADD COLUMN IF NOT EXISTS …`
  for in-place hosts. NO CHECK, NO policy — the column is
  operator-invisible through the API (never serialized, never
  writable through any endpoint; the stamp seam is the service layer
  alone).
- **(S2) The §15 reference-grant rung (X2):** after the existing
  §15 DML block, the rung appends:
  `REVOKE DELETE ON core.app_user FROM ledgersg_app;`
  `REVOKE INSERT, UPDATE, DELETE ON core.currency FROM ledgersg_app;`
  `REVOKE INSERT, UPDATE, DELETE ON coa.account_type FROM ledgersg_app;`
  `REVOKE INSERT, UPDATE, DELETE ON coa.account_sub_type FROM ledgersg_app;`
  (REVOKE is natively idempotent; SELECT stays granted everywhere —
  the ORM reads; register/profile-update keep INSERT/UPDATE on
  app_user). The rung comment documents the ORM full-row contract
  (why no column-level arm) and the reference-data posture (why no
  runtime DML).
- **(S3) The version discipline:** the schema header + END banner
  bump v1.2.71 → v1.2.72; a v1.2.72 changelog block documents the
  wave; DEPLOYMENT §13 gains the ladder row (the ALTER + the four
  REVOKEs on BOTH databases); the version-pin sweep re-aims the
  p-family pins. Census: HOLDS 42/141.

### Python fixes

- **(P1) The cutoff stamp (X1):** `_blacklist_all_user_tokens` (the
  ONE seam all four events flow through) additionally stamps
  `access_revoked_before = timezone.now()` on the actor's row (an
  `UPDATE … WHERE pk=`, inside the caller's existing atomic block;
  stamped even when zero tokens were outstanding — the semantics are
  the event, not the token count). The `AppUser` model gains the
  field (`apps/core/models/app_user.py`, `managed=False` per the
  doctrine).
- **(P2) The resource-layer check (X1):** `CORSJWTAuthentication`
  overrides `get_user`: after the stock user fetch (the row is
  already loaded — ZERO extra queries), the token's `iat` (int epoch
  seconds) is compared against the row's cutoff:
  `fromtimestamp(iat, UTC) <= access_revoked_before` → the typed 401
  `access_revoked` (fail-closed on the same second: a token minted
  within the stamp's second is refused — the honest direction; a
  missing `iat` claim is refused too — SimpleJWT always sets it, so
  no live caller regresses). The OPTIONS skip is untouched. The
  client contract: after any of the four events the next request
  401s; the refresh attempt fails (blacklisted); the provider falls
  to /login — the "logout-everywhere" posture the doctrine already
  names.

### Docker fixes (the contained backend stack)

- **(D1) The mount and invocation repairs (X3/X4):** the compose
  scripts mount `../scripts` → `../../scripts` (the repo root); the
  orchestrator's `seed`/`reset` paths the same; `shell`'s no-arg
  form drops the empty-arg expansion; `restart` gains `--wait`;
  `POSTGRES_TEST_DB` is wired into the compose `db`+`api` environment
  (one source of truth, default `test_ledgersg_dev`); the dead
  constant and the stale count comments re-aimed.
- **(D2) The v1.2.72 probes (X5):** `check_docker_health.py` gains
  the rung pins — the `access_revoked_before` column presence on
  BOTH DBs, the four `has_table_privilege` assertions (no DELETE on
  app_user; no DML on the three reference tables), and the
  `stack_version` marker advances to v1.2.72+; `02-test-db.sh`'s
  fail-closed verification gains the same column+privilege pair.

### The docs batch (D3/D4)

The docker/ mirror refresh (the `run_z_sandbox_tests.sh` expect-lines
+ the README proven-live block + the refresh summary's P229 entry +
the SKILL baselines + the env/tunnel addenda); DEPLOYMENT §12.3's
three-statement fix (X7) + the §13 ladder row; the API guide's 3.99.34
entry (the post-arm 401 contract); the poster stat re-aim; the
sandbox-setup SKILL re-aim; the `.env.example` parity re-proof; the
corpus pins (manifest + the six surfaces) via
`scripts/bump_status_corpus_p229.py`; CHANGELOG 3.99.62; session_463;
the worklog entry.

## The gate modules (Leg A — RED first, then GREEN)

1. `tests/security/test_access_revocation_p229.py` — (a) the MFA
   arm: a pre-arm access token's next authenticated call answers the
   typed 401 `access_revoked`; (b) the disarm parity; (c) the
   change_password parity; (d) the email-token reset parity; (e) a
   FRESH login after the stamp passes (iat > cutoff — the re-login
   remedy works); (f) the same-second fail-closed row (a token
   minted within the stamp's second is refused); (g) the per-session
   `revoke_session` does NOT trip the cutoff (the single-lineage
   rider documented — the current behavior pinned); (h) the
   missing-`iat` token refused (fail-closed); (i) the OPTIONS skip
   unaffected; (j) the stamp lands even with zero outstanding tokens.
2. `tests/security/test_reference_table_grants_p229.py` — the live-DB
   census (both DBs, via `has_table_privilege`): (a) `core.currency`:
   SELECT yes, INSERT/UPDATE/DELETE no; (b) `coa.account_type`: same;
   (c) `coa.account_sub_type`: same; (d) `core.app_user`:
   SELECT/INSERT/UPDATE yes, DELETE no; (e) PUBLIC holds nothing on
   all four; (f) the cutoff column exists with the epoch default.
3. The existing family re-aims: the version-pin sweep (schema header
   v1.2.72), the docker static gates (the P110/P154/P176 family re-run
   over the repaired compose/orchestrator), and the e2e mfa spec's
   post-arm legs re-driven (the 401-bounce contract; adjusted to the
   new session contract if RED demands it).

## The verification matrix (the wave's Definition of Done)

pytest (new total = 3980 + the P229 rows) · vitest 1314/1314 · tsc 0
· eslint 0 · e2e:full 86/86 (the mfa legs re-driven on the remediated
tree) · mobile-nav 17/17 live re-proof · rls_smoke 17/17 · the census
HOLDS 42/141 on both live DBs · the v1.2.72 rung applied to BOTH live
DBs (`scripts/apply_p229_rung.py`) · the fresh scratch load: exit 0,
census 42/141, 0 PUBLIC-EXECUTE definers, the column present, the
four REVOKEs effective · the corpus family green (the badge/manifest
re-aim via the p229 bump script) · the Docker static family (bash -n,
YAML parse, the P110/P154/P176 gates) · the screenshots set refreshed
under `docs/screenshots/` (the session-463 set) · the `.env.example`
zero-drift check · the docs batch (CHANGELOG, this plan's execution
record, session_463, worklog, the API guide note, the poster,
DEPLOYMENT §12.3/§13, the README/AGENTS/PAD/CLAUDE headers, the
docker/ mirror addendum) · commit + the SSH-wrapper push, main only.

## The decision register (the open questions, decided)

- **The iat-cutoff vs a per-`sid` registry (X1):** a sid registry
  (per-lineage revocation) would need a new table or an
  OutstandingToken column — a schema rung either way, plus a join on
  every authenticated request. The iat-cutoff needs ONE column on a
  row the authenticator already loads, carries the same fail-closed
  semantics for the four-event family (every token minted BEFORE the
  event dies; every token minted after lives), and the same-second
  edge fails CLOSED (the honest direction). The per-session
  single-lineage arm stays TTL-riding (documented in the register) —
  the trade for zero-extra-query revocation.
- **The kill-the-acting-session UX (X1):** arming/disarming now signs
  the actor out everywhere, including the acting browser session. The
  alternative (re-minting tokens in the arm response) adds client-side
  token-store wiring for no security gain — the actor just proved
  password possession; the re-login with the NEW factor is the
  ceremony's own proof. The doctrine already names arming "the
  change_password posture" — the logout-everywhere family. DECIDED:
  the honest bounce; the API guide documents the contract.
- **The app_user column-level arm (X2):** NOT taken — the Django ORM
  full-row SELECT (every model field, every load) makes a column
  allowlist a no-op pin that would break loudly on the next model
  field. The DELETE revocation is the real narrowing (no runtime
  delete path exists); the reference tables lose ALL runtime DML
  (schema-seeded data). DECIDED: table-level REVOKEs, the §15 rung
  comment documents why.
- **The Docker verification posture:** no Docker daemon exists in this
  sandbox — the container-path claims stay verified by the static
  family (bash -n, YAML parse, the P110/P154/P176 literal gates over
  the repaired files) + the LIVE PG-level reproduction of every
  behaviour the probes assert (the rung ALTER/REVOKEs applied to both
  live DBs through the same statements). The full `up && onboard`
  on a fresh volume stays registered for a daemon-equipped host (the
  standing limitation, unchanged).

---

## The execution record (session 463 — the plan validated, then executed)

Executed 2026-12-16, session 463, on the plan exactly as written
above, with these amendments the live RED run demanded (all recorded
in `docs/session_463.md`):

- **The second-boundary semantics (row f, amended):** the RED run
  exposed the original `<=` comparison killing every post-arm token
  minted within the same wall-clock second (a 40-row false-positive
  family across the MFA harnesses). The check now floors the cutoff
  to its whole second and compares STRICT `<` — a same-second mint
  SURVIVES (the JWT `iat` claim carries whole seconds; sub-second
  ordering is beyond the spec); the residual window shrinks from the
  TTL to under one second. The decision register's iat-cutoff entry
  stands; the fail-closed arm survives only on the missing-`iat` side.
- **The p158 parity-regex break:** a stray apostrophe in a P229
  schema comment flipped the adjacent-literal string parity three
  thousand lines away (SKILL convention 14 — no apostrophes in SQL
  comments); the fix is the comment, never the regex.
- **The version-pin sweep:** 36 + 5 pins across 41 test files
  re-aimed from v1.2.71 to v1.2.72 (the mechanical ladder step every
  rung pays).
- **The webauthn harness:** `_register_passkey` re-mints its token
  after the passkey arm (the fixture token dies with the arm); the
  e2e passkey/passwordless specs re-driven to the post-arm contract
  (the bounce to /login IS the proof; the mid-flight abandonment
  cascade root-caused live to `webauthn_locked` — complete the
  teardown before the assertions) + the corpus leg's
  `127.0.0.1:8000` shape requirement.
- **The P228-published mypy debt:** the product ratchet was RED at
  the pulled tree (3 rows, `config/urls.py` — the P226/P227-era
  seams lacked return annotations); fixed in-step
  (`URLPattern | URLResolver | None`). The tests-tree pin (3441)
  was published against a tree measuring 3550 — REGISTERED as
  pre-existing debt; the P229 tree measures 3541 (9 fewer; the two
  gate modules typed at birth); the p199 gate passes as-is.
- **The final matrix:** pytest 3998/3998 · vitest 1314/1314 · tsc 0
  · eslint 0 · ruff 0 · mypy product 0/0 · rls_smoke 17/17 ·
  e2e:full 86/86 (the corpus leg live) · mobile-nav 17/17 (the
  EIGHTEENTH consecutive proof, NO TailwindCSS v4 bug) · census
  42/141 · schema v1.2.72 on both DBs · the Docker static family
  134/134 · the corpus pins 60/60 · the env parity 213/213 · the
  screenshots 2754-2763 · badge 5380 → 5398 (the manifest via
  `scripts/bump_status_corpus_p229.py`).
- **The register after:** the four statutory redesigns + the
  filing-governance defaults + the branch-protection owner action +
  the UX/scope notes stay REGISTERED; V10 and LSG10-I04 RETIRED (the
  per-session `revoke_session` rider stays TTL-riding — documented);
  the new REGISTERED rows: the tests-tree mypy debt and the
  daemon-equipped `up && onboard` run. The dev/demo posture family
  stays IGNORED per the owner's standing instruction.
