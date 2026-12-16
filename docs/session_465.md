# Session 465 — P230, the seam-completion wave (2026-12-16)

## The environment (the full-survival recycle)

`git pull` brought only the owner's session-464 log commit (`2b8b381f`
on top of the P229 push `f9b70b44`); the codebase was unchanged since
P229. The recycle kept every binary (the PG 17 data tree with the
v1.2.72 rung, the redis-server binary, the venv, node_modules, the
chromium pair) and — this time — even the PROCESSES survived (the PG,
Redis, and the :8000/:8001/:3000 trio were all still up; the backend
pair was restarted only to pick up the wave's code). The baseline,
re-verified BEFORE any change: **pytest 3998/3998 (the SECOND clean
run — the first run's 2 failures [the p186 org_b row + the p139
step-up-begin row] passed isolated AND in the clean re-run:
concurrent-load jitter, the p186 family the P221-era note already
documents; the lesson recorded in the sandbox SKILL's P230 notes) ·
vitest 1314/1314 (160 files) · tsc 0 · eslint 0 · rls_smoke 17/17 as
`ledgersg_app` on :8001 · e2e:full 86/86 (the mobile-nav family
inside — 10 dedicated rows + the 7 backend-gated rows riding the
full runner — the NINETEENTH consecutive live proof, NO TailwindCSS
v4 bug; the CSS-first v4 setup verified at `src/app/globals.css`) ·
census 42/141 on both DBs · schema header v1.2.72 · the P229 gates
18/18**.

## The audit (the mandated fresh-eyes pass over the P229 changes)

Two read-only Explore legs (AUDIT-1: the security seam at source —
authentication.py, auth_service.py, mfa_service.py,
webauthn_service.py, the model, the schema rung, both gate modules;
AUDIT-2: the Docker/docs/e2e claims vs the tree — the compose, the
orchestrator, 02-test-db.sh, the health check, both e2e specs, the
docker/ mirror suite) + the operator's own source verification of
the two critical findings. The dev/demo posture family stays
IGNORED per the owner's standing instruction. The findings — the
validated material for this wave (the full table in the P230 plan):

- **Y1 (High):** the P229 revocation check guarded ONLY the auth
  namespace — 12 view modules (101 view classes) overrode
  `authentication_classes = [JWTAuthentication]` with STOCK
  SimpleJWT (signature+expiry, no cutoff): a pre-cutoff access
  token authenticated on EVERY business surface until its TTL.
- **Y2 (High):** the refresh rotation never consulted the cutoff —
  a straddling rotation (presented token passing check_blacklist
  before the sweep's SELECT, successor outstood after it) escaped
  blacklisting entirely and resurrected a full lineage.
- **Y3 (Medium):** the webauthn arm/remove stamped the cutoff
  OUTSIDE their atomic blocks (the TOTP arm/disarm shape puts the
  same call INSIDE — the fail-open residue class).
- **Y9 (Critical):** the P229-claimed compose `../../scripts` mount
  fix NEVER LANDED — the tree still carried `../scripts` (resolving
  to the nonexistent `apps/scripts`); the stack was dead as written
  while four doc surfaces claimed the repair AND the p154/p176
  gates pinned the BROKEN literal green (the exact
  green-gate-over-broken-state class X3 itself named). Confirmed by
  `git log -S'../../scripts'` returning nothing.
- **Y10-Y16:** the orchestrator `shell` dispatch dropped its args
  (the with-args branch was dead code — `shell -c 'pwd'` silently
  no-oped); `stack_test` hardcoded the test DB name; the banner
  unbumped (v2.14.0/P227); a malformed case glob; the health-check
  grant probes sampled one privilege per table (4 of 10); the
  docker/README historical addenda contradicted themselves after
  the P229 retroactive re-aim; the stale PG-16 row.
- The register holds: the four statutory redesigns, the
  filing-governance defaults, the branch-protection owner action,
  the UX/scope notes, the per-session `revoke_session` rider, the
  tests-tree mypy pin, the daemon-equipped `up && onboard` run, the
  e2e cascade exposure (Y17 — a dedicated run user or a recovery
  path the lock itself defeats; REGISTERED), and the P194
  breach-flag residual (Y18 — the doctrine documents it; after Y1
  the residual is TTL-bounded on every surface; REGISTERED).

## The fix (TDD-first — 19 gate rows: 14 RED first, then GREEN; NO schema rung)

- **The gates RED on the unfixed tree:**
  `tests/security/test_access_revocation_p230.py` — the twelve
  per-module business refusals (a1-a12, one org-scoped GET per
  module: coa/banking/journal/peppol/gst/invoicing/reporting/
  audit_log/pdpa/organisations/members/fiscal), the fresh-token
  control (a13), the refresh pair (b1 the pre-cutoff refusal, b2
  the fresh-lineage control), the webauthn pair (c1-c2 — the
  six-event family pinned; GREEN from the start, the stamping
  itself landed with P229), and the iat pair (d1 the huge-NEGATIVE
  integer — the REACHABLE coercion hazard; d1b the string shape —
  PyJWT rejects it at decode). 14 RED + 4 controls/pins.
- **(B1) The class unification:** the 12 modules repointed to
  `apps.core.authentication.CORSJWTAuthentication` (101 sites via
  `scripts/repoint_auth_classes_p230.py`; verified zero stock
  imports left outside the class module itself; ruff re-sorted the
  first-party imports in-step). The OPTIONS-skip contract is
  identical to the auth namespace every e2e test exercises
  (browser preflights are short-circuited by `CorsMiddleware`
  before DRF; no test or consumer pins the stock-class metadata
  behavior — verified by sweep).
- **(B2) The refresh-rotation cutoff gate:** after the P194
  forced-reset block, the presented token's `iat` is compared
  against the row's cutoff (the SAME floored STRICT-`<` semantics;
  best-effort blacklist first — the P194 shape with its
  AttributeError/TokenError guards); the typed refusal is
  `access_revoked`.
- **(B3/B4) The atomic tails:** both webauthn
  `blacklist_all_user_tokens` calls moved INSIDE their
  `transaction.atomic()` blocks; `change_password`'s write+stamp
  pair wrapped in ONE atomic block (the service seam now
  self-sufficient — the P159 rule's own recipe).
- **(B5) The iat coercion guard:** the `datetime.fromtimestamp`
  wrapped — `(TypeError, ValueError, OverflowError, OSError)` →
  the typed 401 (the RED run's own find: PyJWT 2.15.1's
  `_validate_iat` rejects the non-int and FUTURE iat at decode, so
  the reachable hazard is the huge NEGATIVE integer; the d1 row
  re-aimed accordingly, d1b pins the decode boundary).
- **(B6/B7) The doc truth:** the six-event family (the TOTP
  arm/disarm + the passkey arm/remove + the password change + the
  email-token reset) and the floored STRICT-`<` wording re-aimed in
  the living docs (authentication.py, the service docstrings, the
  model help_text); the §15 operator-warning COMMENT in
  database_schema.sql (any §15 re-run MUST be followed by the four
  v1.2.72 REVOKEs; no apostrophes — SKILL convention 14; NO rung).
- **The Docker truth (static-verified — no daemon here):** the
  compose mounts `../scripts` → `../../scripts` (BOTH services) +
  the p154/p176 gate literals re-aimed to the FIXED shape with the
  history named in the docstrings; the p104 gate re-aimed to the
  POSTGRES_TEST_DB-parameterised DB_NAME; the orchestrator `shell`
  dispatch `shift; stack_shell "$@"`; `stack_test` honours
  `POSTGRES_TEST_DB`; the banner v2.14.0 → v2.15.0 (the runtime
  banner AND the header history) + the p110/p154 banner pins
  re-aimed; the malformed case glob collapsed to the one quoted
  alternative; the exhaustive TEN-privilege grant census in
  `check_docker_health.py` + `02-test-db.sh` +
  the orchestrator's version probe (the healthy answer is ten
  pipe-joined falses); bash -n + the YAML parse + the
  P110/P141/P154/P176/P104 gates all green over the FIXED literals.

## The live flake root-caused and closed (the final runs' own find)

The final full-suite runs kept landing on ONE webauthn row per run
(the p139 step-up-begin row, then the p202 mirror row — each
passing in most runs and failing without concurrent load). The
root cause, isolated by driving the failing row in a loop: the
service-path harness family rode the P229 same-second grace — the
`auth_client` fixture mints its token at setup, `_enroll_passkey`
STAMPS the cutoff, and a second-boundary crossing between the two
kills the pre-arm token (the coin flip lands ~30% of runs; the row
failed on the PRE-CHANGE baseline run too — pre-existing since
P229, not a P230 regression). The fix: `_enroll_passkey` gains the
optional `client` param that re-mints the caller's token post-arm
(the session-463 e2e doctrine applied to the service path); the
eleven post-arm call sites across p139/p202/p178 now pass the
client; six consecutive stress runs of the previously-flaky family
came back clean. The p186 row keeps its documented P221-era
load-sensitivity (concurrent load only — a different class).

## The final matrix (the wave's Definition of Done)

pytest **4017/4017** (3998 + 19) · vitest **1314/1314** · tsc 0 ·
eslint 0 · ruff 0 (the two in-step catches: the p230 module's
import order + the 12 modules' first-party import re-sorting) ·
rls_smoke 17/17 as `ledgersg_app` on :8001 (the restarted pair) ·
e2e:full 86/86 on the remediated tree · mobile-nav 17/17 live (the
TWENTIETH consecutive proof counting the baseline's nineteenth, NO
TailwindCSS v4 bug) · census **HOLDS 42/141** on both DBs · schema
**HOLDS v1.2.72** (the comment-only edit verified against the
p103/p158 gates) · the Docker static family green over the FIXED
literals · the corpus pins green (the manifest 4017/1314/86/5417
via `scripts/bump_status_corpus_p230.py`; the six corpus surfaces +
the poster + TESTING.md + the docker/ runner expect-lines + the
Hostinger skill + the z-sandbox SKILL/summary/env addenda re-aimed)
· the env parity holds (no new env vars) · the screenshots
**2764-2773** (the P229 surface set mirrored; the reports-tab pair
and the drawer pair verified DISTINCT; the drawer-open shot's
right-band dimming 18.9 → 8.0 matches the P229 pair's proven
signature) · badge **5398 → 5417**.

## The standing register after this wave

The four statutory redesigns (F7 supersession, the F8 final-return
creation route, payment reconciliation, the UEN claim-verification)
+ the filing-governance defaults + the GitHub branch-protection
owner action + the UX/scope notes + the per-session `revoke_session`
TTL rider + the tests-tree mypy debt + the daemon-equipped
`up && onboard` run + the e2e cascade exposure (Y17) + the P194
breach-flag TTL residual (Y18 — now bounded by the business-surface
cutoff) stay REGISTERED. The dev/demo posture family stays IGNORED
per the owner's standing instruction.
