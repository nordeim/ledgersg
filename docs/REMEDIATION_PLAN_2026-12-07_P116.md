# Remediation Plan — P116: the CI test-evidence artifact (M-07's
# logs-attached leg)

> **Date:** 2026-12-07 · **Sprint:** P116 · **Session:** 256
> **Source register:** audit 2
> (`docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md`),
> finding **M-07**, re-validated against the **P115-remediated**
> codebase BEFORE this plan was written (HEAD `d1e00005`).
>
> **Baseline reproduced before any change:** backend **1935 ×2**
> (56.33s / 47.72s) · vitest **920/920** · tsc 0 · mobile-nav
> **17/17 — the 58th consecutive verdict: NO TailwindCSS v4 bug** ·
> the stack live (PG 17 :5432, Redis :6379 PONG, backend :8000
> login 200, web :3000 307, test DB 37 domain tables, dev DB
> audit.event_log zero NULL `changed_fields`). The workspace
> survived with its processes — the sixth consecutive session.

## 0. The validation ledger

### The finding (audit 2, M-07, verbatim)

> **M-07 — Medium — bundled `audit_runner` vacuous PASS; counts
> un-re-executed here.** 1,704/905/74-strong signals + mypy strict
> + zero-skip doctrine are real process strengths, but the skill
> runner's PASS is vacuous (Dec-05 check #10, no weight). This
> audit statically counted 1,649 `def test_` (parametrisation
> plausibly bridges to 1,704) without executing the suite.
> · Recommendation: **"Fail-closed runner; P104 contained `test`
> path in CI with logs attached to releases."** · Verified · Open

### Re-validation against the P115 tree (this session) — the honest
### state, leg by leg

1. **The "fail-closed runner" leg — ALREADY true in CI.** The
   `backend-tests` job
   (`.github/workflows/ci.yml:261`) runs `pytest --reuse-db
   --no-migrations -v --tb=short` as a plain step: zero
   `continue-on-error` anywhere in the file (grep-verified), no
   `|| true` on the pytest line — a failing test fails the job.
   The skills-tree `audit_runner` (the vacuous-PASS surface the
   audit named) lives under `skills/` — excluded from repo code
   checks by the operator's own instruction — and the repo's
   authoritative runner IS the CI pytest job. **No work needed on
   this leg** — it gets PINNED so it cannot regress (a
   `continue-on-error` sneaking into the test jobs would
   silently reopen the vacuous-PASS class).

2. **The "contained test path in CI" leg — ALREADY true.** The
   P104 batch moved the test path into CI as its own job with a
   precisely built schema (the psql SQL-first init at ci.yml:136
   context, `--no-migrations --reuse-db` matching pytest.ini's
   own addopts). **No work needed** — pinned alongside leg 1.

3. **The "with logs attached to releases" leg — THE REAL GAP.**
   The backend job ends at `echo "✅ Backend tests completed"`
   with **no log artifact**. The other jobs DO attach evidence
   (`playwright-report` + the live-e2e report, `if: always()` +
   `actions/upload-artifact@v4` ×3), but the single most
   important release artifact — the backend suite's own run log —
   vanishes with the ephemeral runner. A red run's `--tb=short`
   traceback exists only in the Actions console scrollback; a
   green run leaves NO downloadable proof of the count (the
   badge's "1935 passing" claim is unprovable from the artifact
   record). This is exactly the audit's "false release-time
   confidence" impact.

**Also re-validated this session (the neighboring findings, so
the register stays honest):**

- **H-04 (journal header mutability)** — closed by design: no
  PATCH/PUT route exists on the journal views (get/post only);
  `trg_journal_entry_immutable` (P95/A08) freezes the FULL header
  ("Corrections only via reversal entries" — the schema's own
  comment at database_schema.sql:1014); the P106 batch fixed the
  serializer tolerance leg. No action.
- **H-05 (changed_fields NULL)** — closed by P106: the trigger
  computes the diff (schema §"P106/H-05"), the 5-test pin suite
  exists (`test_audit_changed_fields_p106.py`), and the live dev
  DB has **zero** NULL `changed_fields` rows (queried this
  session). No action.
- **L-02 (query budget)** — closed by P113:
  `tests/performance/test_top_endpoint_query_budgets_p113.py`
  carries the 10-endpoint ratcheting budget table the audit asked
  for. No action.
- **M-06 (doc corpus ~1.2 MB)** — still open, registered forward:
  the archival refactor (README 435 KB / worklog 610 KB / AGENTS
  354 KB / CLAUDE 179 KB) is a deliberate multi-sprint surface,
  not a bolt-on.

## 1. The design

**A. The backend CI log artifact.** The pytest step gains
`--junitxml=pytest-report.xml` (the machine-readable count
record: tests, failures, skips, time — the release-evidence
format GitHub summarizes natively) plus `2>&1 | tee
pytest-console.log` (the human traceback record), followed by an
`if: always()` `actions/upload-artifact@v4` step uploading both
under `backend-test-report` — matching the playwright/bandit
precedent already in the file. `set -o pipefail` guards the tee
so a red pytest still fails the step (the fail-closed leg stays
fail-closed — the artifact must never swallow the exit code).

**B. The gate pins (`tests/security/test_ci_evidence_p116.py`,
~7 tests).** The P102 doc-truth precedent applied to the CI
workflow itself:
- the backend job runs pytest with `--junitxml` and the console
  tee (the artifact shape);
- the artifact upload step exists with `if: always()` (red runs
  attach evidence too — the whole point);
- `set -o pipefail` precedes the tee (the fail-closed guard);
- ZERO `continue-on-error` in the file's test jobs (the
  vacuous-PASS drift-breaker);
- the vitest job carries the same junit+artifact contract (the
  frontend twin — `--reporter=junit` or the run-summary JSON, per
  the existing vitest invocation's capability);
- the workflow pins the artifact name `backend-test-report` (the
  release-notes contract surface).

**C. The junit path is gitignored** (`.pytest_cache`/
`pytest-report.xml`/`pytest-console.log` — no workspace litter).

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/security/test_ci_evidence_p116.py` (NEW, ~7
  tests) — the RED pins (the junit/tee/artifact greps fail on the
  current workflow).
- **A2 —** the ci.yml backend-job edit (junitxml + tee +
  pipefail + the artifact step).
- **A3 —** the vitest job's twin (junit reporter + artifact) as
  the same pin-class.
- **A4 —** `.gitignore` entries + the plan-validation pass
  (re-read the changed workflow + tests against the audit's
  recommendation — the standing pre-execution gate).

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1935+7) · vitest 920 · tsc 0 · eslint 0 · ruff 0
· mypy ratchet 690/823 · **e2e:full 81/81** (NOT concurrent with
pytest — the P114 root-cause) · rls_smoke 13/13 · the corpus gate
(manifest bumped FIRST) · the Docker static gates 57/57 · the env
sweep zero drift · the mobile-nav probe (the 59th verdict) · the
screenshots (the canonical session-256 set) pixel-verified ·
**the junit round-trip**: a live local `pytest --junitxml` run
parsed for count/skip/time to prove the artifact format the CI
step now produces.

## 4. Registered forward (deliberately not executed)

The live Docker build-and-boot proof (daemon-equipped host) · the
PINT-SG official artefact vendoring + the live AP round-trip
(R1-M-06) · the MFA/TOTP surface (R2-M-03's code leg) · **M-06
(the doc-corpus archival refactor — the multi-sprint surface)** ·
the F7 annual-consolidation mode · the F8 straddling-supplies
computation · IRAS API filing integration · F-13.
