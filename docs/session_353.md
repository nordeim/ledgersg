# Session 353 — P172 — the audit-residual closure + the P171-loss recovery slice

The full task chain (the owner's cycle prompt): the workspace refresh
(clone — the sandbox was fully reset), the docs review, the environment
legs, the codebase audit with the repo's own skills, the mobile-nav
verdict, the vitest/playwright verification, the two audit reports
validated against the live tree, the remediation plan, the TDD
execution, the screenshots, the `.env.example` verification, the
DEPLOYMENT/API-guide/poster/SKILL/Docker batch, and the commit + push
(the P171 session's own unfinished step — THIS time it landed).

## The state at start (validated, not assumed)

- `git log` over the fresh clone: `158cd31c` (the owner's z-sandbox
  batch: the docker/ z-sandbox updates + the two live RLS GUC-pinning
  fixes + the session_352 record) over `01d96e6d` (the session_351
  record) over the pushed P170 `156859a0`. **P171's `1a55241d` is
  ABSENT** — the session-352 record's push never landed.
- The P171-loss measurement: the top-level tests/ tree re-measures
  **4399 raw / 286 files** — the exact pre-P171 baseline. The work is
  genuinely gone.
- The `158cd31c` RLS fixes (the invitation claim's bare fetch + the
  membership accept's GUC pin) — read, understood, validated intact.

## The environment (the four legs, re-run)

PG 17 rootless via `setup_pg_z.sh` · Redis 7.2.5 from source · the
backend venv (`pip install -e ".[dev]"`) · node_modules + the
chromium-1208 pair. Both databases + the v1.2.44 schema loaded.

**The session's own trap (now a documented step):** the first full
pytest run failed 22 tests — every suite that connects as
`ledgersg_app`/`ledgersg_owner` (the RLS fail-closed, MFA-RLS,
audit-SECDEF, timeout families). The schema's §15 provisions both roles
NOLOGIN (P122's fail-closed posture — a bare `psql -f` ships no
password). The §3 ALTER ROLE pair on BOTH databases restored the
baseline. DEPLOYMENT §4b + the sandbox SKILL §8a-nonies now carry the
seam as an explicit step with both shapes (the load-time
`--set=app_password` seam and the post-load ALTER).

## The baselines (all green after the seam)

pytest 2931/2931 · vitest 1075/1075 (138 files) · tsc 0 · eslint 0E ·
ruff 0 both gates · mypy ratchet 0/0 (the venv-python invocation) ·
mobile-nav audit **17/17 — verdict #138: NO TailwindCSS v4 bug** · the
translate probe PROBE PASS · the 7-spec e2e mobile-nav band green
through the per-run credential runner · e2e:full 86 (85 passed + 1
documented fail-soft skip) · env sweep zero drift.

## The audit reports (validated finding-by-finding)

**Report 1** (MFA/GST): all four High findings closed by P145–P154
with dedicated suites; **M-01 OPEN** (passkey UV never required — the
P161 register's own mis-sweep conflated it with audit 2's M-01 entropy
row); M-06 partial (the seam census still reads 5 call sites); M-08
partial (the PAD/AGENTS Box 13 row still misdescribed); **L-02
partial** (the exception echo at `webauthn_service.py:280`/`:610` +
the unconditional consume at `:301`/`:620`).

**Report 2**: 17/20 closed; H-02 (the myTax integration) deferred by
its own ADR; **L-01 partial** (the TTL constants' doctrine note).

## The sprint (the plan's legs, TDD RED-first)

- **Leg A — M-01 (the passwordless UV demand):** RED (4 rows: the
  begin options carry `userVerification: "required"`; the UV-less
  passwordless assertion refused; the login-kind UV-less assertion
  still passes — the conditional's other arm; the happy path with UV)
  → GREEN: `UserVerificationRequirement.REQUIRED` at the begin (the
  enum, not the string — the `options_to_json` AttributeError was
  caught live and fixed in the same RED-GREEN cycle) + the UV-flag
  pre-check at the finish (the counter pre-check's precedent) + the
  library's own `require_user_verification` backstop. The
  `SoftwareAuthenticator` gained the honest `user_verified` switch
  (the helper, never a faked verified flag).
- **Leg B — L-02 (the ceremony hardening):** the exception-text
  containment (the generic client message + the server-side logged
  detail) + the conditional challenge consumption
  (`consumed_at__isnull=True` + the rowcount witness + the typed
  `webauthn_challenge_consumed`). **The P159 atomic lint gate caught
  the first draft live** (a write preceding the typed raise outside
  atomic): the write + consume + raise now share ONE
  `transaction.atomic()` — a lost race rolls the paired credential
  write back (better semantics than the draft). The race test is a
  REAL simulation: the concurrent winner's write lands inside a
  `mock.patch` of the library verifier's own window.
- **Leg C — the doc residuals:** the PAD/AGENTS Box 13 row reworded
  (both copies, the P159 two-copies doctrine), the TTL doctrine ADR,
  the stale amend comment.
- **Leg D — the P171 recovery slice:** conftest (17 — the rebind block
  kept with block-level ignores, the P171 lesson applied), the
  middleware pair (20), the performance pair (17), the
  check_docker_health (11) — the slice **65 raw → 0**, triple-gated.

## The verification matrix (final, all green)

pytest **2940/2940 (+9)** · vitest **1075/1075** · e2e:full **86** ·
tsc 0 · eslint 0E · ruff 0 both gates · mypy ratchet **0/0** ·
rls_smoke 13/13 · mobile-nav **17/17 (verdict #138)** + translate
PROBE PASS · env sweep zero drift · corpus gates green after the
manifest bump (backend 2940, badge **4101** — the six surfaces + the
README badge moved in-commit) · the Docker static gates 72/72 · the
SKILL truth gates 8/8.

## The deliverables

The plan ([REMEDIATION_PLAN_2026-12-10_P172.md]) · CHANGELOG 3.99.5 ·
DEPLOYMENT §4b + the §16 P172 row · the API guide 3.93.0 (the P172
addendum — the new typed codes are additive API surface) · the
PAD/AGENTS corpus surfaces + the Box 13 row · the TTL ADR
([ADR-P172-TTL-doctrine.md]) · the sandbox SKILL §8a-nonies (four
lessons: the 22-failure seam, the ratchet's interpreter, the
mobile-nav audit's dependencies, the P171-loss validation doctrine) ·
the poster P172 alignment · the docker/README current-state rows (the
historical run records kept verbatim — the mark-never-rewrite
doctrine) · the session_353 screenshot set (1870–1878, 9/9
md5-unique, pixel-verified) · the `.env.example` trio re-verified
against the sweep gate · this log + the worklog entry.

## The push

The wrapper (`docs/ssh_git_wrapper_v3.py`) with the owner's key via
`--key-stdin`: the dry-run first, then the push, then the remote-ref
verification, then the key shred. (The P171 session's failure was
precisely this step — no ssh binary; this environment has none either,
so the wrapper's paramiko shim path was prepared per the runbook's
Appendix A.)
