# Session 256 — P116: the CI test-evidence artifact

**The task:** the standing template — refresh (pulled `d1e00005`:
P115 complete + the session-255 log), review the core docs + the
session logs + the P115 plan + the worklog, confirm the stack (the
workspace survived with its processes — the sixth consecutive
session), reproduce the baselines, audit with the repo skills, the
mobile-nav check, validate the audits' open register, create +
validate + execute the remediation plan (TDD), the screenshots, the
docs batch, the worklog, the commit + the push.

**The register (audit 2's M-07, re-validated leg by leg):** the
FAIL-CLOSED leg was already true (zero continue-on-error in the
workflow) and is now PINNED; the CONTAINED-TEST-PATH leg was
already true (the P104 batch); the REAL gap closed: the backend CI
job ended at pytest with NO log artifact — both CI test jobs now
emit junit + the teed console, uploaded if:always().

**The neighboring findings re-validated and confirmed closed:** H-04
(no PATCH route + the P95/A08 full-header immutable trigger + the
P106 serializer) · H-05 (the P106 trigger diff + the dev DB at zero
NULL changed_fields, queried live) · L-02 (P113's 10-endpoint
budget table). M-06 (the doc corpus) stays open, registered
forward.

**The sprint (P116, TDD RED-first, 8 pins):** the backend job's
`--junitxml` + `tee pytest-console.log` under `set -o pipefail`
(the artifact must never swallow a red run's exit code) +
`backend-test-report` uploaded `if: always()`; the frontend twin
(vitest junit + `frontend-test-report`); the gate suite pinning
the artifact shape + the fail-closed posture (the vacuous-PASS
drift-breaker); the .gitignore entries; the live junit round-trip
proven (a real --junitxml run parsed: tests/failures/skips/time).

**The honest incident recount:** the first e2e:full run printed
"80 passed" and the diagnostic re-run (bare `npx playwright test`)
produced 55 failures — BOTH were my invocation error: the bare
invocation lacks the runner-minted E2E_DEMO_EMAIL credentials (the
P99/L-04 contract; creds.ts's own guard says exactly this). The
proper `npm run test:e2e:full` is green **81/81 twice**. Lesson
recorded: the e2e suite only ever runs through its runner.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1943 ×2** (46.21s / 59.57s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full (the runner) | **81/81 ×2** (5.1m each) |
| Mobile-nav probe | **17/17 — the 59th consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change; the 58th at baseline) |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus gate / Docker static + edited suites | 4/4 · 51/51 |
| DB schema | v1.2.19 unchanged (NO schema change this sprint) |
| tsc / ruff / mypy / env sweep | 0 / 0 / 690≤823 / zero drift |
| The workflow YAML | parse-verified; both artifact steps if: always() |
| The junit round-trip | live-proven (tests=8 failures=0 skipped=0 time=0.067s) |
| Screenshots | **1152-1159 pixel-verified** |

**The docs batch:** the P116 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P116.md`); the manifest + the
six surfaces (1943 / badge 2944); the README/AGENTS/CLAUDE heads +
the README row (v0.8.1); the DEPLOYMENT revision preamble; the API
guide 3.50.0 (a CI-infrastructure sprint — zero consumer-visible
API change); both posters; the sandbox skill's §8 numbers; the
.env.example P116 re-verification entry; the worklog entry above.

**The forward register (P117 candidates):** the live Docker
build-and-boot proof (daemon-equipped host) · the PINT-SG official
artefact vendoring + the live AP round-trip (R1-M-06) · the MFA/
TOTP surface (R2-M-03's code leg) · **M-06 (the doc-corpus
archival refactor — the multi-sprint surface)** · the F7
annual-consolidation mode · the F8 straddling-supplies computation
· IRAS API filing integration · F-13.
