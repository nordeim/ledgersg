# Session 258 — P117: the token-theft runbook + the honest blast-radius mandate

**The task:** the standing template — refresh (pulled `983543c6`:
P116 complete + the session-257 log), review the core docs + the
session logs + the P116 plan + the worklog, confirm the stack (the
workspace survived with its processes — the seventh consecutive
session), reproduce the baselines, audit with the repo skills, the
mobile-nav check, validate the audits' open register, create +
validate + execute the remediation plan (TDD), the screenshots, the
docs batch, the worklog, the commit + the push.

**The register (audit 2's M-03, re-validated leg by leg):** the CSP
leg was already enforced and pinned; the Trusted-Types sub-leg is
conditional on an HTML rendering surface that does not exist; the
TWO REAL LEGS were the doc gaps — no honest blast-radius statement
anywhere, and no token-theft runbook despite the P105
session-revocation surface being fully built. Both closed.

**The neighboring findings re-validated and confirmed closed:** M-08
in full (the prescribed-period offset + F7 + F8 + the IGDS Box 18-21
gating — P111/A-D, verified in code this session). The
non-executable forward items (the live Docker build proof — no
daemon; PINT-SG artefacts — external; the IRAS API filing —
external) stay registered; M-06 (the doc corpus) stays open.

**The sprint (P117, TDD RED-first, 9 pins):** the runbook
(`docs/TOKEN_THEFT_RUNBOOK.md` — the triage table, the response
ladder wired to the LIVE P105 endpoints, the detection surfaces,
the tripwires) + the mandate reword (the zero-JWT-exposure mandate
is zero exposure **at rest** — the README claim site + the
Architecture doc + the security table's M-03 row) + the 9-pin
doc-truth suite pinning the runbook's endpoints against the urlconf
(drift-proof). The runbook's endpoints live-verified against the
running backend (sessions 200 + logout 200).

**The honest OOM incident recount:** five consecutive e2e:full runs
printed 80/81 with one DIFFERENT late-suite test SIGKILLed at 0ms
each time; dmesg showed the host OOM killer at a ~1.9 GB chromium
MainThread. Root cause: the unrotated 150 MB `/tmp/backend.log`
(seven survived sessions of dev-server logs) × the password-reset
spec's `readBackendLog` (readFileSync + two .replace() passes ≈
450 MB of transient strings per call, ×3 calls per test). The fix
was operational — `truncate -s 0 /tmp/backend.log` — and then
e2e:full was **81/81 twice**. Not a code regression; the lesson is
the sandbox skill's new §7a (check the log FIRST when a worker
dies at SIGKILL).

**The verification matrix (all green):**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1952 ×2** (51.97s / 50.77s) |
| Web vitest | **920/920** (113 files; zero web-source changes) |
| e2e:full (the runner) | **81/81 ×2** (after the OOM root-cause above) |
| Mobile-nav probe | **17/17 — the 61st consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change; the 60th at baseline) |
| rls_smoke (`ledgersg_app`) | 13/13 |
| Corpus gate / Docker static + edited suites | 4/4 · 51/51 |
| DB schema | v1.2.19 unchanged (NO schema change this sprint) |
| tsc / ruff / mypy / env sweep | 0 / 0 / 690≤823 / zero drift |
| The runbook's endpoints | live-verified (sessions 200 + logout 200) |
| Screenshots | **1168-1175 pixel-verified** |

**The docs batch:** the P117 plan
(`docs/REMEDIATION_PLAN_2026-12-07_P117.md`); the manifest + the
six surfaces (1952 / badge 2953); the README/AGENTS/CLAUDE heads +
the README row (v0.8.2) + the security table's M-03 row; the
DEPLOYMENT revision preamble; the API guide 3.51.0 (a docs-truth
sprint — zero consumer-visible API change); both posters; the
sandbox skill's §8 numbers + the new §7a (the OOM lesson); the
.env.example P117 re-verification entry; the worklog entry above.

**The forward register (P118 candidates):** the live Docker
build-and-boot proof (daemon-equipped host) · the PINT-SG official
artefact vendoring + the live AP round-trip (R1-M-06) · **M-06 (the
doc-corpus archival refactor — the multi-sprint surface)** · the
MFA/TOTP surface · IRAS API filing integration · F-13.
