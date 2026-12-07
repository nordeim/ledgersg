# P115 — Session 254 Final Report (pushed to main @ c266e9e3)

## What was delivered

**P115: The Hermetic Test Posture** (audit 1's L-06 — the audit's own remedy: "skip-with-reason when the interpreter/service is absent, or document prerequisites in TESTING.md"), executed TDD RED-first (8 backend tests → 1935), pushed as 2 commits (`87e0aeea` feat + `c266e9e3` docs) via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` (remote verified @ c266e9e3 == HEAD, working tree clean, operator key shredded).

### The honest validation (leg by leg)
- **The "21 tests require a live Redis" leg — ALREADY remediated (P66)**: `test_rate_limiting.py` carries `_redis_cache_available()` + the documented skip-reason. Pinned so it never regresses.
- **The "PDF tests require system Pango" leg — ALREADY remediated**: the definitive cross-check shows every `generate_pdf` caller patches at `render_to_string`; no test in the tree reaches `HTML().write_pdf()`. Pinned.
- **The real gaps, now fixed**:
  1. The FIVE `.venv/bin/python` spawn expressions across the four docker-stack suites (p93/p94/p98/p110) replaced with `sys.executable` — any venv name, a system or a container Python works; the fresh-clone FileNotFoundError seam is gone. **The RED run's drift-breaker caught p98's TWO extra sites the plan's inventory missed — making the audit's original "4 tests" count exact.**
  2. TESTING.md's prerequisites truth-up: Redis's run-vs-skip doctrine, the native-PG path (docs/setup_pg_z.sh), the no-Pango note, the `--self-test` exit-2 SKIP contract.
  3. The doc-truth + drift-breaker pin suite (8 tests — the P102 precedent).

### Verification matrix (all green)
backend **1935 ×4** (45.66-47.20s) · vitest **920/920** · tsc 0 · ruff 0 · mypy 690≤823 · **e2e:full 81/81** (4.9m) · rls_smoke 13/13 · corpus 4/4 (badge 2928→**2936**) · Docker static + edited suites 51/51 · env sweep zero drift · **mobile-nav 17/17 — the 57th consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change) · screenshots **1136-1143 pixel-verified**.

### Honest recount
Run 1's single failure (1934+1) never reproduced across FOUR clean full runs (1935 ×4) — recorded as a transient in the worklog/session log, not papered over.

### Docs batch
P115 plan (with the p98 correction); manifest + six surfaces (1935/2936); README/AGENTS/CLAUDE heads + README row (v0.8.0, CLAUDE 2.112.0); DEPLOYMENT preamble; API guide 3.49.0 (zero consumer-visible API change); both posters; sandbox skill §8; `.env.example` P115 entry; TESTING.md itself (the sprint's own deliverable); worklog + session_254 log.

### Forward register (P116 candidates)
Live Docker build-and-boot proof (daemon-equipped host) · PINT-SG official artefacts + live AP round-trip (R1-M-06) · MFA/TOTP (R2-M-03's code leg) · PAD/doc-corpus archival · F7 annual consolidation · F8 straddling supplies · IRAS API filing · F-13.

Key artifacts: docs/REMEDIATION_PLAN_2026-12-07_P115.md · docs/session_254.md · worklog.md · docs/screenshots/1136-1143_session254.png · apps/backend/tests/security/test_hermetic_posture_p115.py · apps/backend/TESTING.md
