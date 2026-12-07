# Session 254 — P115: the hermetic test posture

**The task:** the standing template — refresh (pulled `9ef816b1`:
P114 complete + the session-253 log), review the core docs + the
session logs + the P114 plan + the worklog, confirm the stack (the
workspace survived with its processes — the fifth consecutive
session), reproduce the baselines, audit with the repo skills, the
mobile-nav check, validate the audits' open register, create +
validate + execute the remediation plan (TDD), the screenshots, the
docs batch, the worklog, the commit + the push.

**The register (audit 1's L-06, re-validated leg by leg):** the
"21 tests require a live Redis" leg is ALREADY the P66 guard (the
availability probe + the documented skip-reason); the "PDF tests
require system Pango" leg is ALREADY mocked at the seam (every
`generate_pdf` caller patches `render_to_string` — no test reaches
`HTML().write_pdf()`); the REAL remaining gaps: the
`.venv/bin/python` spawn sites + TESTING.md's stale prerequisites.

**The sprint (P115, TDD RED-first, 8 pins):** the FIVE
`.venv/bin/python` spawn expressions across the four docker-stack
suites (p93/p94/p98/p110) replaced with `sys.executable`; TESTING
.md's prerequisites truth-up (Redis's run-vs-skip doctrine, the
native-PG path, the no-Pango note, the --self-test exit-2
contract); the doc-truth + drift-breaker pin suite.

**The honest recount:** (1) the plan's initial inventory found
THREE spawn sites — the RED run's drift-breaker caught p98's TWO
extra sites, making the audit's original "4 tests" count exact;
(2) the drift-breaker's first grep was too broad (a `.venv` string
in a .dockerignore needle list is correct content, not a spawn) —
refined to target the spawn expression itself; (3) run 1's single
failure (1934+1) never reproduced across four clean full runs
(1935 ×4) — recorded as a transient, not papered over.

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (quadruple run) | **1935 ×4** (45.66-47.20s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full | **81/81** (4.9m, zero flakes) |
| Mobile-nav probe | **17/17 — the 57th consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change; the 56th at baseline) |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus gate / Docker static + edited suites | 4/4 · 51/51 |
| DB schema | v1.2.19 unchanged (NO schema change this sprint) |
| tsc / ruff / mypy / env sweep | 0 / 0 / 690≤823 / zero drift |
| Screenshots | **1136-1143 pixel-verified** |

**The docs batch:** the P115 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P115.md`, with the honest p98
correction); the manifest + the six surfaces (1935 / badge 2936);
the README/AGENTS/CLAUDE heads + the README row (v0.8.0); the
DEPLOYMENT revision preamble; the API guide 3.49.0 (a
test-infrastructure sprint — zero consumer-visible API change);
both posters; the sandbox skill's §8 numbers; the .env.example P115
re-verification entry; TESTING.md itself (the sprint's own
deliverable); the worklog entry above.

**The forward register (P116 candidates):** the live Docker
build-and-boot proof (daemon-equipped host) · the PINT-SG official
artefact vendoring + the live AP round-trip (R1-M-06) · the MFA/
TOTP surface (R2-M-03's code leg) · the PAD/doc-corpus archival
refactor · the F7 annual-consolidation mode · the F8
straddling-supplies computation · IRAS API filing integration ·
F-13.
