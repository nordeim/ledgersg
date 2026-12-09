# Session 300 Log — the P145 sprint (the filing-gate quartet + the lockout hardening — the two 2026-12-09 audits' High rows; code-only, v1.2.35 holds)

The workspace had been FULLY reset (only a stale chromium-1200
survived). The four environment legs ran as parallel daemons (PG 17
with both databases at v1.2.35 — the census 39/129 verified on both;
Redis 7.2.5 from source; the backend venv; npm + the matching
chromium-1208), the substrate bootstrapped (login 200), and every
standing baseline reproduced EXACTLY before any change: backend
**2522** · vitest **1005/1005** · tsc 0 · eslint 0/0 · ruff 0 · mypy
ratchet 683/823 · mobile-nav **17/17 (the verdict #107 — NO TailwindCSS
v4 bug)** · the translate probe PASS · the env sweep zero drift.

Both 2026-12-09 audit reports were then validated at HEAD, every named
row re-read at source (the P145 plan's §0 ledger): all of audit 1's
H-01..H-04 + M-01/02/03/04/06/07/08/10 + L-01/L-09 CONFIRMED (three
imprecisions, all in the findings' favor — webauthn_remove_view ALSO
lacks @ratelimit); audit 2's H-01/02/03 + M-01/M-06 CONFIRMED; its
M-07 PARTIALLY CONTRADICTED (the rolling-revenue monitor exists;
the snapshot table is the orphaned half — the remediation shape is
"wire the table", not "build a monitor").

The sprint executed TDD RED-first (each suite RED against the
unchanged tree, then GREEN): **+30 backend tests → 2552** ·
**+4 vitest → 1009** · zero existing-test movement except the two
deliberate doctrine rewrites (the P120 RC-inclusive expectations → the
IRAS-correct figures; the P140 deactivate-bypass pin → the shared
lockout accounting). NO schema change — v1.2.35 holds, the census
UNCHANGED at 39/129/34.

**The verification matrix (the completed round):** pytest
**2552** (the corpus gate 4/4 green — the P125 doctrine pin and the P140
bypass pin rewritten in-step) · vitest **1009/1009** (124 files) · tsc 0
· eslint 0 errors / 0 warnings · ruff 0 tree-wide · mypy **683/823 ZERO
growth** · the Docker static gates **52/52** (the compose healthchecks
+ the onboard subcommand + the v2.9.0 pin all in-contract) · the env
sweep zero drift · mobile-nav **17/17 (the verdict #108: NO TailwindCSS
v4 bug)** · the translate probe PASS · rls_smoke **13/13 as
ledgersg_app** (the 8001 app-role server) · the screenshots: the
canonical 8 (1504-1511) pixel-verified + the sprint's own surface —
**1512 the filing-confirmation dialog** (the period-lock + the myTax
disclosure, captured live against the remediated code).

**The e2e cascade (found + fixed live):** the first e2e:full round
after the P145 changes failed 27/85 — the root cause was NOT the nav or
the filing gates: the mfa journey's recovery-code regex (a stale
`/^[0-9a-f]{10}$/` pin — the deliberate 128-bit change) aborted the
journey MID-WAY (after the confirm, before the disable teardown),
leaving the SHARED per-run pair MFA-enrolled — every subsequent
loginViaUi spec (17) bounced off `mfa_required` at /login/ and the
API-auth specs (9) failed their data assertions. The fix pair: the
spec's regex → `/^[0-9a-f]{32}$/` (the P145 shape) and the login
page's second-factor input `maxLength={10}` → `{32}` (the P140 comment
extended — the 128-bit codes physically fit; inputMode text for the
hex charset). The mobile-nav-ci contract specs (the no-backend pair)
passed throughout — the nav itself was never broken (the probe's 17/17
+ the CI pair prove it); the failures were the shared-credential
cascade.

**The e2e:full round:** the first post-change run failed 27/85 through
the shared-credential cascade above (the stale mfa regex pin aborting
the journey before its teardown); after the fix pair the re-run landed
**85/85 (7.7m)** — the sprint's standing proof, mobile-nav included.

Deliverables: the [P145 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-09_P145.md) ·
the two audit reports it validated · the six P145 test suites ·
[worklog](/home/z/my-project/ledgersg/worklog.md). The forward
register's head is now audit 2's H-01 + audit 1's M-12 (role-scoped
MFA enforcement — the schema rung + the product decision).
