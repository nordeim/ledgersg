# Remediation Plan — P115: the hermetic test posture (L-06)

> **Date:** 2026-12-07 · **Sprint:** P115 · **Session:** 254
> **Source register:** audit 1
> (`docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md`),
> finding **L-06**, re-validated against the **P114-remediated**
> codebase BEFORE this plan was written (HEAD `9ef816b1`).
>
> **Baseline reproduced before any change:** backend **1927 ×2**
> (54.72s / 48.39s) · vitest **920/920** · tsc 0 · mobile-nav
> **17/17 — the 56th consecutive verdict: NO TailwindCSS v4 bug** ·
> the stack live (PG 17 :5432 [test DB 37 domain tables], Redis
> :6379 PONG, backend :8000 login 200, web :3000 307). The
> workspace survived with its processes — the fifth consecutive
> session.

## 0. The validation ledger

### The finding (audit 1, L-06, verbatim)

> **L-06** — `tests/` (docker-stack p93/p94/p98 tests; 21 cache
> tests) — Test suite is **not hermetic**: 4 tests hard-code
> `apps/backend/.venv/bin/python`; 21 require a live Redis; PDF
> tests require system Pango. Fresh-clone `pytest` produced 38
> failures before environment shaping.
> · Fix: *skip-with-reason when the interpreter/service is absent,
> or document prerequisites in TESTING.md* · Confidence: Verified

### Re-validation against the P114 tree (this session) — the honest state

The audit's three legs, re-measured one by one:

1. **The "4 tests hard-code `.venv/bin/python`"** — TRUE but
   narrower than it reads: exactly **3 subprocess-spawn sites**
   remain (`test_docker_backend_stack_p93.py:164`,
   `p94.py:164`, `p110.py:309`), each spawning the repo's own
   health-check script's `--self-test` mode. A fourth reference
   (`p79.py:54`) is a skip-directory TOKEN, not a spawn. On a
   fresh clone WITHOUT `.venv` these three raise
   `FileNotFoundError` — a real non-hermetic failure. **The fix is
   `sys.executable`** (the suite already runs under SOME Python —
   spawning the health check through the SAME interpreter is
   strictly more hermetic and removes the venv-layout assumption
   entirely).

2. **The "21 tests require a live Redis"** — **already remediated
   by the P66 sprint**: `tests/security/test_rate_limiting.py`
   (the only live-Redis-connecting suite — 11 tests, the
   `from_url`/`ping()` probe at `:34-50`) carries the
   `_redis_cache_available()` guard with the documented
   skip-reason ("Redis unreachable — the rate-limit counters need
   the cache backend"). The other "redis" greps are
   monkeypatch/env-var shapes that never connect. **No work
   needed** — the plan records this as done.

3. **The "PDF tests require system Pango"** — **already
   remediated by design**: the definitive probe (every
   `generate_pdf` caller cross-checked against its mocks) shows
   every PDF test patches at the `render_to_string` seam
   (`test_quote_pdf_p8.py` — 3 calls, 4 patches;
   `test_concurrency_contracts_p17.py` — 1 call, 7 patches) or
   renders the template string only (`test_pdf_line_rate_p96.py`,
   `test_credit_note_pdf_p37.py`, `test_fx_precision_p95.py` —
   `render_to_string`, never `HTML().write_pdf()`). **No test in
   the tree reaches WeasyPrint's Pango layer.** The audit's Pango
   claim predates the mock-at-the-seam refactor. **No work
   needed** — recorded.

4. **TESTING.md's Prerequisites section is stale and incomplete**
   — the actual remaining gap: it documents ONLY "docker-compose
   up -d db" + "source .venv/bin/activate"; it does NOT name
   Redis (required for 11 rate-limit tests to RUN rather than
   skip), the native-PG alternative path (the repo's own
   `docs/setup_pg_z.sh` — the sandbox the suite actually runs in),
   or the `--self-test` degradation contract. The audit's own
   remedy names this leg: "or document prerequisites in
   TESTING.md".

**The verdict:** L-06's remaining executable surface is exactly
two items — the `sys.executable` hermeticity of the 3 spawn sites,
and the TESTING.md prerequisites truth-up — plus a **doc-truth
test pinning both** (the P102 `test_pdpa_doc_truth` precedent: a
test that fails when the doc and the tree drift apart again).

**Execution-time correction (the honest ledger):** the initial
inventory found THREE spawn sites (p93/p94/p110); the RED run's
drift-breaker grep caught a FOURTH file the plan's inventory
missed — `test_docker_backend_stack_p98.py` carries **TWO** spawn
sites (lines 167 + 187). The audit's original count ("4 tests
hard-code the venv python") was therefore exact: p93 + p94 + p110
+ p98 = four test files. All five spawn expressions across the
four files now use `sys.executable`; the pin's grep targets the
spawn expression itself (the `.venv" / "bin" / "python"` path
built for a subprocess arg), not mere mentions (a `.venv` string
in a `.dockerignore` needle list is correct content, not a
spawn).

## 1. The design

**A. `sys.executable` at the 3 spawn sites** — replace
`str(BACKEND / ".venv" / "bin" / "python")` with `sys.executable`
in `p93/p94/p110`. Semantics: the health check is spawned under
whatever interpreter runs the suite — a fresh clone under any
venv name, a system Python, or a container Python all work; the
`.venv` layout assumption disappears. The health check's
`--self-test` is pure-logic (already proven by these very tests)
so it has NO Django imports — any Python 3.12+ can run it.

**B. TESTING.md Prerequisites truth-up** — the section gains the
four-service truth: (1) PostgreSQL — the native rootless path
(`docs/setup_pg_z.sh`) OR docker-compose; the test DB
(`test_ledgersg_dev`) is auto-created by the e2e globalSetup or
`manage.py migrate`; (2) Redis — REQUIRED for 11 rate-limit
tests to run (they skip-with-reason without it — the P66 guard);
(3) the venv — any name/location (the suite spawns its helpers
via `sys.executable` — P115); (4) the `--self-test` degradation
contract (exit 2 = SKIP, never a traceback, without a Docker
daemon). The zero-skip full-env doctrine stays stated.

**C. The doc-truth + hermeticity pin** —
`tests/security/test_hermetic_posture_p115.py` (~8 tests):
- the 3 spawn sites contain `sys.executable` and no
  `.venv/bin/python` spawn (grep pins — the drift-breaker);
- TESTING.md names Redis, the skip-with-reason doctrine, the
  native-PG path, and `sys.executable`;
- the rate-limit guard exists and its skip reason string is
  intact (the P66 contract);
- no test in the tree reaches `write_pdf(` (the Pango-seam pin);
- the `--self-test` exit-2 contract is exercised through
  `sys.executable` (a live spawn proving the hermetic path).

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/security/test_hermetic_posture_p115.py` (NEW,
  ~8 tests) — the RED pins (the spawn-site greps fail on the
  current `.venv` paths; the TESTING.md greps fail on the missing
  Redis/PG notes).
- **A2 —** the 3 spawn-site edits (`p93/p94/p110` →
  `sys.executable` + the `import sys` where needed).
- **A3 —** the TESTING.md Prerequisites truth-up.
- **A4 —** the plan-validation pass: re-read the changed tests +
  docs against the codebase (the standing pre-execution gate).

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1927+N) · vitest 920 · tsc 0 · eslint 0 · ruff 0
· mypy ratchet ≤690/823 · **e2e:full 81/81** (NOT concurrent with
pytest — the P114 root-cause) · rls_smoke 13/13 · the corpus gate
(manifest bumped FIRST) · the Docker static gates 57/57 · the env
sweep zero drift · the mobile-nav probe (the 57th verdict) · the
screenshots (the canonical session-254 set) pixel-verified.

## 4. Registered forward (deliberately not executed)

The live Docker build-and-boot proof (daemon-equipped host) · the
PINT-SG official artefact vendoring + the live AP round-trip
(R1-M-06 — needs verified upstream sources) · the MFA/TOTP
surface (R2-M-03's code leg) · the PAD/doc-corpus archival
refactor · the F7 annual-consolidation mode · the F8
straddling-supplies computation · IRAS API filing integration ·
F-13.
