# P116 — Session 256 Final Report (pushed to main @ 5f03bfe3)

## What was delivered

**P116: The CI Test-Evidence Artifact** (audit 2's M-07 "logs-attached" leg — the audit's own remedy: "Fail-closed runner; P104 contained test path in CI with logs attached to releases"), executed TDD RED-first (8 backend tests → 1943), pushed as 2 commits (`0298e537` feat + `5f03bfe3` docs) via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` (remote verified @ 5f03bfe3 == HEAD, working tree clean, operator key shredded).

### The honest validation (leg by leg)
- **The fail-closed leg — already true, now PINNED**: the backend CI job runs pytest as a plain step; zero `continue-on-error` in the workflow, no `|| true`. The 8-pin suite's drift-breaker guards this permanently.
- **The contained-test-path leg — already true (the P104 batch)**: pinned alongside.
- **The real gap, now closed**: the backend CI job ended at pytest with NO log artifact while the playwright/bandit jobs uploaded theirs. Now both CI test jobs emit `--junitxml` + the teed console log under `set -o pipefail` (the artifact can never swallow a red run's exit code), uploaded as `backend-test-report` / `frontend-test-report` with `if: always()` — a red run is exactly the run whose evidence matters. Release-time confidence is now provable from the artifact record, not asserted.

### The neighboring findings re-validated and confirmed closed (the register stays honest)
- **H-04** (journal header mutability): no PATCH/PUT route exists; `trg_journal_entry_immutable` (P95/A08) freezes the FULL header; the P106 serializer fix.
- **H-05** (changed_fields NULL): the P106 trigger diff + the 5-test pin suite + the live dev DB at ZERO NULL rows (queried this session).
- **L-02** (query budget): P113's 10-endpoint ratcheting budget table.
- **M-06** (the doc corpus): stays open, registered forward as a deliberate multi-sprint surface.

### Verification matrix (all green)
backend **1943 ×2** (46.21s / 59.57s) · vitest **920/920** · tsc 0 · ruff 0 · mypy 690≤823 · **e2e:full 81/81 ×2** · rls_smoke 13/13 · corpus 4/4 (badge 2936→**2944**) · Docker static + edited suites 51/51 · env sweep zero drift · **mobile-nav 17/17 — the 59th consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change) · the workflow YAML parse-verified · the junit round-trip live-proven (a real `--junitxml` run parsed: tests/failures/skips/time) · screenshots **1152-1159 pixel-verified**.

### Honest incident recount
The first e2e:full run printed "80 passed" and the diagnostic re-run (bare `npx playwright test`) produced 55 failures — BOTH were my invocation error, not a code regression: the bare invocation lacks the runner-minted `E2E_DEMO_EMAIL` credentials (the P99/L-04 contract; `creds.ts`'s own guard message says exactly this). The proper `npm run test:e2e:full` is green **81/81 twice**. Lesson recorded in the worklog and session log: the e2e suite only ever runs through its runner.

### Docs batch
P116 plan; manifest + six surfaces (1943/2944); README/AGENTS/CLAUDE heads + row (v0.8.1, CLAUDE 2.113.0); DEPLOYMENT preamble; API guide 3.50.0 (a CI-infrastructure sprint — zero consumer-visible API change); both posters; sandbox skill §8; `.env.example` P116 entry; worklog + session_256 log.

### Forward register (P117 candidates)
Live Docker build-and-boot proof (daemon-equipped host) · PINT-SG official artefacts + live AP round-trip (R1-M-06) · MFA/TOTP (R2-M-03's code leg) · **M-06 (the doc-corpus archival refactor)** · F7 annual consolidation · F8 straddling supplies · IRAS API filing · F-13.

Key artifacts: docs/REMEDIATION_PLAN_2026-12-07_P116.md · docs/session_256.md · worklog.md · docs/screenshots/1152-1159_session256.png · apps/backend/tests/security/test_ci_evidence_p116.py · .github/workflows/ci.yml
