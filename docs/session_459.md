# Session 459 / P227 — the fresh-eyes-audit wave (the fresh-load seal clobber + the txid re-stamp hole + the twin's dead OOS arm)

The workspace survived the recycle in the FULL-SURVIVAL shape (the
whole stack up: PG 17 with the v1.2.69 rung applied, Redis, the
venv, node_modules + chromium-1208, the :8000/:8001/:3000 trio) —
`git pull` brought only the owner's session-log commit (`9844dce3`
on top of the P226 push `1f2d3ab7`). The §1 survey + the §8
readiness probe alone (zero rebuild), then the baseline re-verified
BEFORE any change: **pytest 3911/3911 · vitest 1314/1314 · tsc 0 ·
eslint 0 · ruff ×2 0 · rls_smoke 17/17 · mobile-nav 7/7 LIVE via
the repo's own e2e:full runner — the FIFTEENTH consecutive proof, NO
TailwindCSS v4 bug** (the standing verdict holds).

## This session's own audit — the mandated fresh-eyes pass over the recent changes

Three read-only legs (the schema-rung review, the Python-rows
review, the three-report closure validation — every P226-closed row
re-verified present at source/on the live DBs, 12/12). The
validated findings:

1. **The CRITICAL fresh-load find (V1):** the changelog ladder is
   newest-first, so the v1.2.68 rung's clock-based
   `seal_line_insert` definition executed LAST on every fresh
   top-to-bottom load — silently clobbering the v1.2.69 txid seal
   (reproduced empirically on a scratch DB: exit 0, census 42/141, 0
   PUBLIC-EXECUTE definers, and the DEFEATED clock body). Every
   fresh deployment, fresh Docker volume, and volume-wiping refresh
   shipped the N4/N5 bypasses with every countable gate green. The
   fix: the v1.2.68 block's DDL removed (one canonical definition) +
   the seal-body probes (the initdb chain, the health contract, the
   file-order gate rows) + the fresh scratch-load validation script.
2. **The txid re-stamp hole (V2):** `posting_txid` was not in the
   `prevent_mutation` guard list — an app-role re-stamp +
   same-transaction line INSERT defeated the seal. The v1.2.70 §11c
   guard (a NON-NULL posting_txid may never change; the
   NULL-allowance keeps the fresh-load backfill legal).
3. **The twin's dead OOS arm (V3+V4):** the `compute_f5_return`
   variance assignment ran before the OOS SELECT INTO (the OOS
   subtraction was dead code — the stored variance read OOS revenue
   as UNEXPLAINED, the exact LSG10-L03 false positive on the twin
   side; the p148 gate even pinned the divergent 50.0000 against
   the Python 0.00) + the `is_output` predicate drift. Fixed + the
   p148 pin flipped to the one-truth 0.0000.
4. **The Python rows:** the router's core org-scoped include still
   swallowed ImportError (V5 — the residual of the LSG10-L05 class;
   now loud + census-pinned), the dashboard's filing-deadline alert
   was mathematically unreachable (V6 — keyed to the current
   period's due date, always ≥28 days out; now keyed to
   `last_ended_prescribed_period`), the settings PATCH accepted
   unservable semi_annual writes (V7 — now refused; the P201 legacy
   doctrine preserved), `box13_out_of_scope` never reached an API
   consumer (V8 — now derived in the detail payload + the review
   note), the tax-code refusal messages advertised blocked remedies
   (V9 — honest texts).
5. **The dropped report rows:** R3 LSG9-L01 (the access-token TTL
   after the MFA arm) joins the four-eyes/privileged-MFA register
   with an explicit disposition (V10); R2 LSG10-I02 (the
   output-encoding tests) closed by the escape-assertion pins (V11);
   R3 LSG9-L03 closed as already-documented (V12); the reported
   P226-plan F12 typo was a false alarm (V13 — the text already
   reads L06).

## The final matrix

pytest **3947/3947** (+36 the gate rows) · vitest 1314/1314 · tsc 0
· eslint 0 · ruff ×2 0 · rls_smoke 17/17 (re-proven after the twin
body change) · e2e **86/86** (the mobile-nav family the FIFTEENTH
consecutive live proof, NO TailwindCSS v4 bug) · the census HOLDS
42/141 · **the fresh scratch load: exit 0, census 42/141, 0
PUBLIC-EXECUTE definers, the seal body IS the txid version, the
guard present** (the P226 validation's blind spot closed) · badge
5311 → 5347 · schema v1.2.69 → v1.2.70 · the `.env.example`
zero-drift check: exact key parity.

## The docs + Docker batch

CHANGELOG 3.99.60 · the P227 plan + execution record · the API guide
3.99.32 (the five consumer-visible changes) · the poster (P227,
v1.2.70, tile 5,347) · the sandbox SKILL convention 13 (the
changelog-ladder ordering trap — countable-green validations are not
body validations) · DEPLOYMENT §13's v1.2.70 ladder row · the
backend Docker contracts (the seal-body probe in `02-test-db.sh` +
`check_docker_health.py`, the orchestrator v2.14.0) · the docker/
mirror brief (the P227 addendum — the standing wipe requirement
carries) · the corpus re-aim (the p227 bump script) · the
session-459 screenshot set 2734-2743 (10 pages, pixel-verified, the
reports frame on the Balance Sheet tab — the duplicate class caught
and re-captured).

## The register after this wave

The four statutory redesigns (F7 supersession, F8 creation route,
payment reconciliation, UEN claim-verification) + the
filing-governance defaults + the GitHub branch-protection owner
action + the V10 access-token row stay REGISTERED; the dev/demo
posture family stays IGNORED per the owner's standing instruction.
