# P117 — Session 258 Final Report (pushed to main @ 16d0d57d)

## What was delivered

**P117: The Token-Theft Runbook + the Honest Blast-Radius Mandate** (audit 2's M-03, the two executable doc legs — the audit's own remedy: "Reword mandate; add token-theft runbook; keep enforced CSP"), executed TDD RED-first (9 backend tests → 1952), pushed as 2 commits (`76485c18` feat + `16d0d57d` docs) via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` (remote verified @ `16d0d57d` == HEAD, working tree clean, operator key shredded).

### The honest validation (leg by leg)
- **The CSP leg — already true and pinned** (P97/A15 + the P106 hardening); the Trusted-Types sub-leg is conditional on an HTML rendering surface that does not exist.
- **The mandate reword — closed**: the zero-JWT-exposure mandate is now stated as zero exposure **at rest**; the README claim site + the Architecture doc + the security table's new M-03 row state the honest refresh-vs-access blast radius (the ≤15-minute in-memory access window vs the 7-day revocable refresh session) with the runbook link.
- **The token-theft runbook — closed**: `docs/TOKEN_THEFT_RUNBOOK.md` — the triage table (which artifact × blast radius × immediate action), the response ladder wired to the LIVE P105 endpoints (`GET /api/v1/auth/sessions/`, `POST /api/v1/auth/sessions/<jti>/`, `POST /api/v1/auth/logout/`, the password-change revocation), the detection surfaces, and the tripwires. The endpoints were live-verified against the running backend (sessions 200 + logout 200), and the 9-pin doc-truth suite pins them against the urlconf (drift-proof).

### The neighboring findings re-validated and confirmed closed
- **M-08 in full** (the prescribed-period offset + the F7 request path + the F8 final-return + the IGDS Box 18-21 gating — P111/A-D, verified in code this session).
- The non-executable forward items (the live Docker build proof — no daemon; the PINT-SG artefacts + the IRAS API filing — external) stay registered; **M-06** (the doc corpus) stays open as the deliberate multi-sprint surface.

### The honest OOM incident recount
Five consecutive e2e:full runs printed 80/81 with one DIFFERENT late-suite test SIGKILLed at 0ms each time; dmesg showed the host OOM killer firing at a ~1.9 GB chromium MainThread. Root cause: the **unrotated 150 MB `/tmp/backend.log`** (seven survived sessions of dev-server logs) × the password-reset spec's `readBackendLog` (readFileSync + two .replace() passes ≈ 450 MB of transient strings per call, ×3 calls per test). The fix was operational — `truncate -s 0 /tmp/backend.log` — and then e2e:full was **81/81 twice**. Not a code regression; the lesson is recorded as the sandbox skill's new §7a (check the log FIRST when a worker dies at SIGKILL).

### Verification matrix (all green)
backend **1952 ×2** (51.97s / 50.77s) · vitest **920/920** · tsc 0 · ruff 0 · mypy 690≤823 · **e2e:full 81/81 ×2** (after the OOM root-cause) · rls_smoke 13/13 · corpus 4/4 (badge 2944→**2953**) · Docker static + edited suites 51/51 · env sweep zero drift · **mobile-nav 17/17 — the 61st consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change) · the runbook's endpoints live-verified · screenshots **1168-1175 pixel-verified**.

### Docs batch
P117 plan; manifest + six surfaces (1952/2953); README/AGENTS/CLAUDE heads + row (v0.8.2, CLAUDE 2.114.0) + the security table's M-03 row; DEPLOYMENT preamble; API guide 3.51.0 (a docs-truth sprint — zero consumer-visible API change); both posters; sandbox skill §8 + the new §7a (the OOM lesson); `.env.example` P117 entry; worklog + session_258 log.

### Forward register (P118 candidates)
Live Docker build-and-boot proof (daemon-equipped host) · PINT-SG official artefacts + live AP round-trip (R1-M-06) · **M-06 (the doc-corpus archival refactor)** · MFA/TOTP · IRAS API filing · F-13.

Key artifacts: docs/TOKEN_THEFT_RUNBOOK.md · docs/REMEDIATION_PLAN_2026-12-07_P117.md · docs/session_258.md · worklog.md · docs/screenshots/1168-1175_session258.png · apps/backend/tests/security/test_token_theft_runbook_p117.py
