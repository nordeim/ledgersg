# REMEDIATION PLAN — P230 — 2026-12-16 (session 465)

## The seam-completion wave — the access-revocation check extended to every business view (the P229 objective completed) + the refresh-rotation cutoff + the compose-truth landing

The head: `2b8b381f` (the owner's session-464 log commit on top of
the P229 push `f9b70b44`; the codebase unchanged since P229). The
environment was the full-recycle shape (PG 17 rootless with the
v1.2.72 rung verified on BOTH live DBs, Redis, the venv, node_modules
+ the chromium pair, the :8000/:8001/:3000 trio — all processes
survived the recycle). The baseline re-verified BEFORE any change:
**pytest 3998/3998 (the second clean run; the first run's 2 failures
— p186's org_b row and p139's step-up-begin row — passed isolated
AND in the clean re-run: concurrent-load jitter, the p186 family
documented since the P221 era) · vitest 1314/1314 (160 files) · tsc
0 · eslint 0 · rls_smoke 17/17 as `ledgersg_app` on :8001 ·
mobile-nav family 10/10 live rows (the 4-row CI contract + the
6-row navigation family; the 7 backend-gated rows ride the
e2e:full run — the NINETEENTH consecutive proof target) · census
42/141 on both DBs · schema header v1.2.72 · the P229 gates
18/18**.

## This session's own audit (the mandated fresh-eyes pass over the P229 changes)

Two read-only Explore legs (AUDIT-1: the security seam at source;
AUDIT-2: the Docker/docs/e2e claims vs the tree) + the operator's
own source verification of the two critical findings. The
dev/demo posture family stays IGNORED per the owner's standing
instruction (the z_sandbox tunnel mirrors are intentional;
untouched).

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---|---|---|---|
| Y1 | **The P229 revocation check guards ONLY the auth namespace — 12 view modules (101 view classes) override `authentication_classes = [JWTAuthentication]` (stock SimpleJWT: signature+expiry, NO cutoff check)**: coa (7 classes), banking (13), journal (9), peppol (4), gst (21), invoicing (16), reporting (4), core: audit_log (2), pdpa (8), organisations (8), members (5), fiscal (4). Every module imports stock SimpleJWT and sets the class per-view; only the DEFAULT class (`CORSJWTAuthentication`) carries the P229 `get_user` cutoff. A pre-cutoff access token therefore authenticates on EVERY business surface — invoices, banking, journals, GST filing, COA, Peppol, reports, PDPA contact PII, org/member/role management, fiscal periods, the audit log — until its TTL (60 min dev / 15 min prod). The P229 "the residual window shrinks to under one second" claim holds only for `/api/v1/auth/*` | **High** (the wave's core objective unfulfilled for the majority of the API) | CONFIRMED at source (the 12 imports + 101 class-override sites walked; `config/settings/base.py:305-307` default vs the per-view overrides; no test pins the business views' authentication class) | B1 + G1 |
| Y2 | **The refresh rotation never consults the cutoff** (`auth_service.refresh_access_token` — the P194/P157/P197 gates but no cutoff read): a refresh presented BEFORE the security event's sweep, whose successor is outstood AFTER the sweep's `OutstandingToken` SELECT, escapes blacklisting entirely (READ COMMITTED race, the ~5-30ms critical section) — the successor's access tokens carry `iat > cutoff` and pass BOTH the P229 check and (per Y1) every business view: a full 7-day lineage resurrected. Even absent the race, the check is the honest defense-in-depth mirror of the access-side gate | **High** (defense-in-depth; the race shrinks the window from forever to the straddle) | CONFIRMED at source (the 470-618 walk; the sweep at 830-838; the successor outstand at 603) | B2 + G1 |
| Y3 | **The webauthn arm/remove stamp the cutoff OUTSIDE their atomic blocks** (`webauthn_service.py:544` and `:1119` — both `blacklist_all_user_tokens(user)` calls sit after the `with transaction.atomic():` tail), unlike the TOTP arm/disarm which deliberately places the same call INSIDE (`mfa_service.py:590`, `:655`). A crash between the credential write and the revoke leaves the factor armed/removed with every session alive and no cutoff stamp (the fail-open residue class P184 closed for the audit emission) | Medium | CONFIRMED at source (both blocks read; the TOTP contrast) | B3 + G1 |
| Y4 | **The P229 gates exercise only `/api/v1/auth/me/`** — the Y1 bypass surface, the webauthn events, and the refresh-vs-cutoff interaction are all unpinned (the gates stayed green over the majority-bypass posture) | Medium | CONFIRMED at source (the 12 rows all hit `ME`) | G1 (the new module) |
| Y5 | `change_password`'s write+stamp tail is not atomic at the SERVICE seam (`auth_service.py:721-742` — `user.save()` and `_blacklist_all_user_tokens` in two implicit transactions). Production HTTP is covered by `ATOMIC_REQUESTS=True`; service-level callers (tests, future non-HTTP seams) get the crash window. Inconsistent with the other events' atomic shape | Low | CONFIRMED at source | B4 |
| Y6 | An unvalidated `iat` type raises an unhandled 500: `authentication.py:91` `datetime.fromtimestamp(int(iat), tz=UTC)` — a correctly-signed token with a non-numeric/out-of-range `iat` raises `ValueError`/`TypeError`/`OverflowError` (SimpleJWT's `verify()` checks only exp/jti/type — the iat coercion is ours) | Low (robustness; requires the signing key) | CONFIRMED at source | B5 + G1 |
| Y7 | Doc drift: (a) `auth_service.py:798-806` and the model help_text say "at or before the stamp" — the implemented semantics are floored STRICT `<` (a same-second mint SURVIVES); (b) the "four security-lifecycle events" wording understates: SIX call sites stamp the seam (the TOTP arm/disarm + the webauthn arm/remove + change_password + the email-token reset — the webauthn pair documented nowhere) | Low (docs) | CONFIRMED at source | B6 |
| Y8 | The §15 blanket grant (`GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES…`) silently undoes the four P229 REVOKEs on any §15 re-run (the block is documented as idempotently re-runnable; the REVOKEs live only in the v1.2.72 rung) — an operator re-applying §15 alone reverts LSG10-I04 until the rung re-runs | Low (operator hazard) | CONFIRMED at source (the §15/rung ordering) | B7 |
| Y9 | **The P229-claimed compose mount fix was NEVER LANDED**: `apps/backend/docker-compose.yml:190,280` still read `- ../scripts:/repo-scripts:ro` — resolving to the nonexistent `apps/scripts` (the repo scripts live at the root). The P229 plan, session_463, the docker/ refresh summary, and env_settings_explained all claim the `../../scripts` fix landed; the p154/p176 gates still pin the BROKEN literal (`"../scripts:/repo-scripts:ro" in compose`) — the "Docker static family 134/134" stayed green over the dead stack (the exact green-gate-over-broken-state class X3 itself named). The stack remains DEAD as written (api/beat crash-loop on the missing `seed_beat_tasks.py`) | **Critical** (the contained path) | CONFIRMED at source (compose lines 190/280 + `ls apps/` + `git log -S'../../scripts'` empty) | C1 + C-gates |
| Y10 | The orchestrator's `shell` dispatch drops its args: `shell)   stack_shell ;;` — no `shift`, no `"$@"`; the with-args branch inside `stack_shell` is DEAD code (a function's `$#` comes from the call site). `orchestrator shell -c 'pwd'` silently no-ops (exit 0, nothing ran) — the P229 repair landed only half | Medium | CONFIRMED (the dispatch read + the empirical mock the audit reproduced) | C2 |
| Y11 | `POSTGRES_TEST_DB` wiring is one-sided: the compose db env carries it (P229) but `stack_test` hardcodes `-e DB_NAME=test_ledgersg_dev` — a renamed test DB creates db-side + probes the health check but the contained suite then runs against a nonexistent database | Medium | CONFIRMED at source (`backend_api_service_docker.sh:506`) | C3 |
| Y12 | The orchestrator banner still reads `v2.14.0 (P227…)` / `Last Updated: 2026-12-15` — P229 changed behavior with no bump/history (the repo's own every-wave convention); the p154 gate asserts `v2.14.0` with a message that says "must read 2.13.0" | Low | CONFIRMED at source | C4 |
| Y13 | A malformed `case` glob in `stack_version` (`f|f|f|f|false|false|false|false|"f|f|f|f")` — dead alternatives; works only because the healthy string matches the quoted literal | Low | CONFIRMED at source | C5 |
| Y14 | The health-check P229 grant probes are one-privilege-per-table sentinels (4 of the 10 revoked privileges): `currency.INSERT`, `account_type.UPDATE`, `account_sub_type.DELETE`, `app_user.DELETE` — a partial drift (e.g. `UPDATE` on `core.currency` re-granted) reads HEALTHY. The exhaustive census exists in the pytest gate; the standalone health check cannot see partial drift | Low | CONFIRMED at source | C6 |
| Y15 | `docker/README.md`'s historical addenda are internally contradictory after the P229 retroactive re-aim (the P215 addendum states its own wave badge 5177 and, eight lines later, "the runner's expect-lines read 3998/1314/86 (badge 5398)") | Low (docs) | CONFIRMED at source | D1 |
| Y16 | `docker/README.md:18` comparison row still reads "PostgreSQL | 16 (production contract)" — both stacks pin `postgres:17-trixie` since P179 | Low (docs) | CONFIRMED at source | D2 |
| Y17 | The e2e passkey/passwordless cascade exposure remains (no resilient teardown: a spec failing mid-flight leaves the passkey registered and cascades `webauthn_locked` through every later spec — the session-463 live root-cause). The fix changes the run-user contract (a dedicated per-spec user) or needs a best-effort afterEach re-login that the lock itself defeats | Registered | CONFIRMED structural | stays REGISTERED |
| Y18 | The P194 breach-flag residual (a flagged user's pre-flag access token rides its TTL) — the flag-set blacklists only the presented refresh; the cutoff tool now exists but the P194 doctrine deliberately documents the residual ("the already-minted short access token lives out its life; the retire-password flow is the only way back"). After B1 the residual is bounded by the 15-min prod TTL on every surface | Registered | CONFIRMED at source | stays REGISTERED |
| Y19 | The four statutory redesigns + the filing-governance defaults + the branch-protection owner action + the UX/scope notes + the per-session `revoke_session` TTL rider + the tests-tree mypy pin + the daemon-equipped `up && onboard` run — the standing register, unchanged | Registered | Re-validated | stays REGISTERED |

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Legs B/C, then D)

NO schema rung this wave — v1.2.72 HOLDS (the only database_schema.sql
edit is a COMMENT; the census HOLDS at 42/141).

### Leg A — the gate module (RED first)

`tests/security/test_access_revocation_p230.py`:

- **Rows a1-a12 (Y1):** a pre-cutoff access token is refused with the
  typed 401 `access_revoked` on ONE business endpoint per module —
  `/api/v1/{org}/accounts/` (coa), `/banking/bank-accounts/`,
  `/journal-entries/`, `/peppol/transmission-log/`, `/gst/tax-codes/`,
  `/invoicing/contacts/`, `/reports/dashboard/metrics/`, `/audit-log/`
  (audit_log), `/pdpa/subject-access/` (pdpa), `/` (organisations
  detail), `/members/`, `/fiscal-periods/` (fiscal). Each row: mint
  the token, verify the endpoint answers 200/4xx-with-auth (NOT the
  revoked 401), sleep past the second, stamp the cutoff directly on
  the row, expect the typed 401. RED today (the stock class
  authenticates the pre-cutoff token).
- **Row a13 (control):** a POST-cutoff (fresh) token on one business
  endpoint passes — the honest-living direction.
- **Rows b1-b2 (Y2):** b1 — a refresh token minted strictly before
  the cutoff (direct row stamp between mint and rotation) is REFUSED
  at `/api/v1/auth/refresh/` with the typed refusal; b2 — a fresh
  post-cutoff lineage rotates fine (the control).
- **Rows c1-c2 (Y3):** the webauthn arm (the service ceremony with
  the software authenticator) stamps the cutoff; the webauthn removal
  (the step-up window + `remove_credential`) stamps the cutoff —
  both rows read `access_revoked_before` off the row after the event.
- **Row d1 (Y6):** a correctly-signed token whose `iat` claim is a
  non-numeric string answers the typed 401 (NOT a 500).

### Leg B — the security seam (the code)

- **(B1) Repoint the 12 view modules to the project class:** each
  module's import `from rest_framework_simplejwt.authentication
  import JWTAuthentication` becomes `from apps.core.authentication
  import CORSJWTAuthentication`, and every
  `authentication_classes = [JWTAuthentication]` becomes
  `authentication_classes = [CORSJWTAuthentication]` (101 sites — a
  mechanical sweep, verified by grep after). The OPTIONS-skip
  semantics are IDENTICAL to the auth namespace every e2e test
  already exercises (browser preflights are short-circuited by
  `CorsMiddleware` before DRF; a non-preflight OPTIONS becomes
  anonymous → refused by `IsAuthenticated` — the same posture
  `/api/v1/auth/*` has carried since P13). No consumer depends on
  the stock-class metadata behavior (no test pins it — verified).
- **(B2) The refresh-rotation cutoff gate:** inside
  `refresh_access_token`, after the P194 forced-reset block, the
  presented refresh token's `iat` is compared against the row's
  cutoff (the SAME floored STRICT-`<` semantics as the access side):
  a refresh minted strictly before the cutoff's whole second is
  refused with the typed `access_revoked` (best-effort blacklist of
  the presented token first — the P194 shape; the guards mirror its
  AttributeError/TokenError catches). The straddle race shrinks to
  the same sub-second residual the access side documents.
- **(B3) The webauthn atomic tails:** both `blacklist_all_user_tokens`
  calls move INSIDE their `transaction.atomic()` blocks (the TOTP
  arm/disarm shape — the credential write, the audit emission, and
  the session revocation commit together or not at all); the comments
  re-aimed (the P172/P184 doctrine extended to the revocation).
- **(B4) The change_password tail:** the write+stamp pair
  (`user.save(...)` + `_blacklist_all_user_tokens(user)`) lands
  inside ONE `transaction.atomic()` (the ATOMIC_REQUESTS safety net
  stays for HTTP; the service seam is now self-sufficient — the
  P159 rule's own recipe).
- **(B5) The iat coercion guard:** the `datetime.fromtimestamp(int(iat))`
  call is wrapped — `(TypeError, ValueError, OverflowError, OSError)`
  → the typed 401 `access_revoked` (fail-closed; a garbage claim is
  never a working session).
- **(B6) The doc alignment:** the "at or before" wording in
  `auth_service`'s blacklist docstring + the model help_text re-aimed
  to the floored STRICT-`<` truth; the "four events" wording becomes
  "six events" (the TOTP arm/disarm + the passkey arm/remove + the
  password change + the email-token reset) in the living docs (the
  gate headers are historical records and stay).
- **(B7) The §15 warning comment** (database_schema.sql, comment
  ONLY): the blanket-grant block gains the warning that the four
  v1.2.72 REVOKEs are post-conditions of any §15 re-run (no
  apostrophes — SKILL convention 14; no version bump).

### Leg C — the Docker truth (the contained stack)

- **(C1) Land the mount fix:** compose lines 190/280
  `../scripts:/repo-scripts:ro` → `../../scripts:/repo-scripts:ro`
  (the repo root is two levels above `apps/backend/`); re-aim the
  p154/p176 gate literals AND their docstrings to the FIXED shape
  (the gates then assert the truth, not the bug).
- **(C2) The shell dispatch:** `shell) shift; stack_shell "$@" ;;`
  (the with-args branch stops being dead code; the comment already
  documents the contract).
- **(C3) The stack_test wiring:** `-e DB_NAME="${POSTGRES_TEST_DB:-test_ledgersg_dev}"`
  + the help-text row re-aimed.
- **(C4) The banner:** orchestrator `v2.14.0` → `v2.15.0` with the
  P229+P230 history lines; `Last Updated: 2026-12-16`; the p154
  banner gate re-aimed (assertion AND message — the message that
  still says 2.13.0 fixed).
- **(C5) The glob:** collapse `f|f|f|f|false|false|false|false|"f|f|f|f")`
  to the one quoted alternative.
- **(C6) The exhaustive grant probes:** `check_docker_health.py`'s
  P229 block and `02-test-db.sh`'s `verify_p229_rung_or_die` check
  ALL THREE DML kinds on each reference table + the DELETE on
  app_user (10 privileges, not 4 sentinels).
- **(C7) The static family re-run:** the P110/P141/P154/P176 gates
  over the repaired files (bash -n, the YAML parse, the literal
  assertions) — no Docker daemon exists here (the standing
  limitation; the registered `up && onboard` row).

### Leg D — the docs batch

The corpus bump (`scripts/bump_status_corpus_p230.py` — the p229
precedent; backend 3998 + the gate rows, badge re-aim) + the six
corpus surfaces (README badge/rows/comments, CLAUDE rows, AGENTS/PAD
headers + Key-Metrics/Test-Breakdown, DEPLOYMENT §7) + the poster
stat-note + TESTING.md's tail count + the docker/ mirror suite
(runner expect-lines, the README living block) + the sandbox-setup
SKILL's P230 notes + API_CLI_Usage_Guide's new entry (the 401
`access_revoked` now applies to EVERY authenticated endpoint + the
refresh refusal contract) + CHANGELOG 3.99.63 + D1/D2 (the docker
README historical-addenda restoration + the PG row) + the
`.env.example` parity re-proof (no new env vars) + the screenshots
(session-465 set, the P228/P229 surface mirrored) + session_465 +
this plan's execution record + the worklog entry.

## The decision register (the open questions, decided)

- **The class unification (Y1):** three candidates — (a) repoint the
  12 modules to `CORSJWTAuthentication`; (b) mint a second project
  class (`CutoffJWTAuthentication`, stock + the check) to preserve
  the stock-OPTIONS behavior on business views; (c) move the check
  into a DRF permission. DECIDED: (a) — ONE project class is the
  architecture the settings default already names; the OPTIONS-skip
  is a CORS contract the auth namespace has carried since P13 and
  the business modules' per-view stock import is the drift (the
  OPTIONS short-circuit for preflights lives in `CorsMiddleware`,
  which sits FIRST — before CSP, before CommonMiddleware); no test
  or consumer pins the stock-class metadata behavior on business
  endpoints (verified by sweep). Option (b) doubles the surface for
  zero consumer value; option (c) runs AFTER authentication (the
  request would carry an authenticated user through the permission
  chain — the wrong layer for a credential-lifecycle check).
- **The refresh semantics (Y2):** the floored STRICT-`<` mirror (a
  same-second-minted refresh survives) over the SELECT ... FOR
  UPDATE serialization — DECIDED: the mirror, the same trade P229
  documented for the access side (the JWT `iat` carries whole
  seconds; the sub-second straddle is beyond the spec) and the same
  typed refusal; the row-lock serialization would add lock
  contention on the hottest table for a residual already bounded
  under one second. The straddle residual is REGISTERED.
- **The webauthn doccount (Y7):** "six events" everywhere the living
  docs describe the stamp family — the P229 plan's "four" was the
  REGISTERED list (the four the audit named), the webauthn pair
  stamped from day one through the same seam (the honest count).
- **The P194 residual (Y18):** NOT stamped this wave — the doctrine
  ("the already-minted short access token lives out its life") is a
  documented decision, not an oversight; after B1 the residual is
  TTL-bounded on every surface. REGISTERED with the B1 note.
- **The e2e cascade (Y17):** REGISTERED — the resilient-teardown fix
  either changes the run-user contract (a second minted pair for
  two specs) or needs a recovery path the lock itself defeats; the
  specs are green and the failure mode is documented in
  session_463's record.

## The verification matrix (the wave's Definition of Done)

pytest (new total = 3998 + the P230 rows) · vitest 1314/1314 · tsc 0
· eslint 0 · e2e:full 86/86 on the remediated tree (the business
endpoints now enforce the cutoff — every e2e flow holds fresh
tokens; the passkey/passwordless bounce contract unchanged) ·
mobile-nav family 17/17 (the NINETEENTH consecutive live proof, NO
TailwindCSS v4 bug) · rls_smoke 17/17 · the census HOLDS 42/141 on
both live DBs · the schema header HOLDS v1.2.72 (comment-only edit)
· the Docker static family green over the FIXED literals · the
corpus pins green · the env parity 213/213 · the screenshots set
refreshed under `docs/screenshots/` (the session-465 surface) ·
commit + the SSH-wrapper push, main only.

---

## The execution record (session 465 — the plan validated, then executed)

Executed 2026-12-16, session 465, on the plan exactly as written
above, with these amendments the live RED run demanded (all recorded
in `docs/session_465.md`):

- **The d1 row re-aimed (the PyJWT decode boundary):** the planned
  "signed token with a non-numeric iat" shape never reaches our
  coercion — PyJWT 2.15.1's `_validate_iat` rejects the non-int AND
  the future iat at decode (the stock `token_not_valid` 401). The
  REACHABLE hazard is a huge NEGATIVE integer iat (decode+verify
  pass, `datetime.fromtimestamp` raises unhandled). The d1 row
  mints `iat = -(10**20)`; d1b pins the string-shape decode
  rejection.
- **The b2 control needed `email_verified_at`:** the P197
  unverified-email gate refuses the rotation BEFORE the cutoff
  check — a control row without the verified flag is a false RED.
- **The journal endpoint shape:** the entries list lives at
  `journal-entries/entries/` (the include prefix + the module's own
  path), not the bare prefix.
- **The two ruff in-step catches:** the gate module's import order
  (I001) and the 12 repointed modules' first-party import
  re-sorting (the swapped import moved from the third-party block
  to the first-party block) — both auto-fixed, both behavior-neutral.
- **The p104 gate re-aim:** the P62-doctrine pin moved from the
  bare `DB_NAME=test_ledgersg_dev` literal to the
  POSTGRES_TEST_DB-parameterised form (the default still the
  doctrine's own name).
- **The orchestrator banner has TWO sites:** the header comment AND
  the runtime `show_help` banner — both bumped to v2.15.0; the
  p110/p154 banner pins re-aimed in-step (the p154 message's own
  stale "must read 2.13.0" fixed to the honest text).
- **The live flake root-caused and closed (the final runs' own
  find):** the p139/p202/p178 service-path webauthn rows rode the
  P229 same-second grace — the `auth_client` fixture's token is
  minted at fixture setup, `_enroll_passkey` STAMPS the cutoff, and
  a second-boundary crossing between the two kills the pre-arm
  token (a ~30% coin flip the full suite kept landing on: the row
  failed on the PRE-CHANGE baseline run too, proving it
  pre-existing). The fix: `_enroll_passkey` gains the optional
  `client` param that re-mints the caller's token post-arm (the
  session-463 e2e doctrine applied to the service path); the eleven
  post-arm call sites in p139/p202/p178 now pass the client. The
  p186 reminder-outbox row keeps its documented P221-era
  load-sensitivity (it failed only under concurrent load this
  session — a different class, left as registered).
- **The final matrix:** pytest 4017/4017 (3998 + 19) · vitest
  1314/1314 · tsc 0 · eslint 0 · ruff 0 · rls_smoke 17/17 ·
  e2e:full 86/86 on the remediated tree · mobile-nav 17/17 (the
  TWENTIETH consecutive proof, NO TailwindCSS v4 bug) · census
  HOLDS 42/141 · schema HOLDS v1.2.72 · the Docker static family
  green over the FIXED literals · the corpus pins green · the env
  parity holds · the screenshots 2764-2773 (the pairs verified
  distinct) · badge 5398 → 5417 (the manifest via
  `scripts/bump_status_corpus_p230.py`).
- **The register after:** the standing register rows unchanged
  (Y19); the two new REGISTERED rows are the e2e cascade exposure
  (Y17 — the resilient-teardown fix changes the run-user contract
  or needs a recovery path the lock itself defeats) and the P194
  breach-flag TTL residual (Y18 — the doctrine documents it; after
  Y1 it is TTL-bounded on every surface). The dev/demo posture
  family stays IGNORED per the owner's standing instruction.
