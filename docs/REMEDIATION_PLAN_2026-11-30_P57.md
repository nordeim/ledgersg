# LedgerSG — Remediation Plan (P57 Sprint: The Mypy Gate — The Register's Standing Precondition, Closed With a Real Artifact)

**Date:** 2026-11-30 (session 132)
**Base commit:** `bedb0758` (main — post-P56 + the session-131 log)
**Method for execution:** the fresh-host path first (this session's own story: the sandbox was FULLY recycled — the clone, the venv, node_modules, Redis, the PG binaries all gone; the PG **data directory survived** and was REPAIRED: 12 emptyable runtime subdirectories recreated, the stale `postmaster.pid` removed, the WAL replay clean — the databases, the roles, AND the demo substrate survived intact [25u/25o/21doc/9pay → `make substrate-reset` → the canonical 12/0/aged 1417.00]; Redis reinstalled rootless per DEPLOYMENT §5; the venv [django 6.0.10] + node_modules + chromium-1208 rebuilt; the daemonised stack up on :8000/:8001-as-`ledgersg_app`/:3000). Then the TDD-shaped gate sprint: the RED = the gate's own regression-catch proven by execution (a temporarily injected type error MUST flip the ratchet to FAIL — a gate that cannot fail is not a gate); the GREEN = the ratchet passing at the pinned baseline + the config/ slice at zero. `skills/` excluded from all checks/tests/compilation; the production diff is deliberately small (annotations + the mypy config — no behavior changes; the full pytest suite re-proves the runtime).

---

## 0. The detailed TODO list (the execution checklist)

- [ ] T1 — **the measurement** (done, the audit's core finding): `mypy apps common config` (strict, the django+drf plugins — already installed and configured since the early sprints, the Makefile's own `typecheck` target) reports **1894 errors in 122 files** on the full tree; **898 errors in 79 files** on the production-only scope (`/tests/` excluded — the repo's two-tree convention: the tests' verification is the pytest suite itself, and their 996 findings are the same annotation debt, not defects). The class histogram (production scope): no-untyped-def ×~500, no-untyped-call ×~300 (the cascade of the missing annotations), type-arg ×~100, misc/arg-type/assignment/no-any-return the rest; the per-app split: banking 166 · invoicing 154 · core 137 · gst 99 · journal 74 · peppol 68 · coa 59 · reporting 37 · config 36 · common 15. The spot-audit of the suspicious classes (name-defined, operator, attr-defined) — all typed-dict/star-import inference artifacts, no live defects (the register's stance confirmed).
- [ ] T2 — **the scope + the ratchet** (`scripts/mypy_ratchet.py`): the gate runs mypy on the production scope (apps common config, `--exclude '/tests/'`), counts the errors, compares to the pinned baseline (**898**), exits 0 at ≤ baseline with the shrink report, exits 1 with the delta at > baseline. `--update-baseline` rewrites the pin (for the honest shrink commits ONLY — the count may never grow). The backend Makefile target **`lint-mypy`** (the gate's entry point, alongside `lint-mechanical`).
- [ ] T3 — **the CI step** (`.github/workflows/ci.yml`): the backend job gains the mypy-ratchet step (the register's "CI hardening (the mypy gate)" line becomes real).
- [ ] T4 — **the first shrink slice: `config/` to zero** (36 → 0, the baseline re-pinned at 860): the `urls.py` view annotations (real `HttpRequest`/`HttpResponse` annotations), the `ratelimits.py` signatures, the settings star-import name-defined class suppressed per-module in `[tool.mypy]` (THE documented suppression — exactly the ruff per-file-ignores story: the split-settings pass-through contract stays in ONE documented place), the decouple/celery import-untyped handled with the module-level `ignore_missing_imports` overrides (the standard stubs-missing practice, documented).
- [ ] T5 — **the probe** (`scripts/p57-probe-mypy-gate.py`): S1 the ratchet passes at the pinned baseline (the count printed); S2 the regression-catch (a temp file with a type error injected → the ratchet exits 1 naming the file → removed → the ratchet passes again — the RED-proof); S3 the config/ tree annotation-clean (mypy config/ = 0 errors).
- [ ] T5b — **the E2E-P57-M2 fix (found mid-sprint, the fresh-host discovery)**: the compactor's cross-universe dashboard-cache sweep (redis-py deleting the `:1:dashboard:{org}` key in BOTH db 0 and db 1 after the configured-universe delete) — the RED (the p53's serial-sequence failure, reproduced 3×) and the GREEN (the same sequence green end-to-end) both preserved.
- [ ] T6 — the runtime re-proof: the full pytest suite green (the annotations are signature-only; the suite proves the runtime unchanged).
- [ ] T7 — the full matrix on the remediated tree: backend 1199P/5S · vitest 783/783 (93 files) · e2e:full **49/49 ALONE** · `tsc` 0 · eslint 0E/0W · rls_smoke 13/13 · mobile-nav 17/17 (the eighty-second + eighty-third settlements) + the `translate` probe PASS · the P46-P56 probes re-PASS · **the P57 probe 3/3** · ruff **148/73** exact · `make lint-mechanical` exit 0 · **`make lint-mypy` exit 0 at 862** · `npm audit` 0 · build:server + prod-CSP 5/5.
- [ ] T8 — 8 DOM-verified + pixel-verified screenshots (408-415, the session conventions) on the canonical state.
- [ ] T9 — the `.env.example` zero-drift sweep (the P57 surfaces read no new env vars — the gate reads the same DB_* + REDIS_URL the dev stack always did).
- [ ] T10 — the docs truth pass: README (the P57 milestone + the Overall row P0–P57), CLAUDE 2.57.0 → 2.58.0, AGENTS (the header truths + the P57 lesson), SKILL 2.43.0 → 2.44.0, PAD 3.46.0 → 3.47.0, DEPLOYMENT (the P57 revision note + the fresh-host PG-repair block — this session's own recovery story is a NEW documented path: the surviving data dir + the emptyable-runtime-dir repair), the API guide validated (**NO bump — zero API surface changes**), ci.yml (the mypy step + the counts), the worklog, the session-132 log, this plan's report.
- [ ] T11 — the three commits (the gate + the slice, the screenshots, the docs) + the push via the SSH wrapper (the `--remote` override) + the post-push raw logs (session-133/134).

---

## 1. The audit (Mode C) — the findings

### Medium (the headline)

**BE-P57-M1 — the register's standing precondition has no artifact: the mypy gate.** The tooling exists (mypy 1.19.1 installed; `[tool.mypy]` strict + the django/drf plugins + the settings module configured; the Makefile's own `typecheck` target) but the gate was never run to a policy: `make typecheck` exits 1 at **1894 errors (122 files, 188 checked)** — an unpinned, un-gated, un-triaged mass. The register has carried "the ruff semantic batch — its mypy-gate conversation stays the registered precondition" and "CI hardening (the mypy gate)" for 20+ sprints; the conversation resolves with a real artifact: **the measured baseline, the two-tree scope decision, the shrink-only ratchet, the CI step, and the first slice.**

### Medium (the second, found mid-sprint — the fresh-host discovery)

**E2E-P57-M2 — the compactor's dashboard-cache invalidation is a CROSS-UNIVERSE NO-OP.** The CACHES default is `redis://localhost:6379/1` (db 1) while the dev stack's runserver convention starts with `REDIS_URL=redis://127.0.0.1:6379/0` (db 0); the compactor's spawn env (the p53 probe's `COMPACTOR_ENV`, and the plain `make substrate-reset` shell) carries no REDIS_URL — so `DashboardService().invalidate_dashboard_cache(org)` deletes from **db 1, a universe the server never reads**. The consequence, deterministic on this session's fresh-empty-Redis host (reproduced 3×): the p53's drift-measurement dashboard read writes the drift-era value (2528.80) with the 300-second TTL; the compaction runs; the "invalidation" misses; the p53's post-compaction mirror assertion reads the STALE entry → `mirrorOk: false` (aged 1417.00 ✓ vs the dashboard 2,528.80 ✗) — and the p55's drift-step p47 fails the same way. **The recovered hosts of the earlier sessions passed only by TTL timing luck** (the stale entries happened to expire before the verification reads) — a latent defect the fresh host exposed. The fix: the compactor's invalidation gains a raw cross-universe sweep (redis-py deleting the `:1:dashboard:{org}` key in BOTH db 0 and db 1, best-effort per universe, logged) after the configured-universe delete — the invalidation lands regardless of which REDIS_URL convention the server runs under. Verified: the exact serial sequence that failed 3× now passes end-to-end (the p53's post-compaction mirror `dashboard SGD 1,417.00 (mirror true)`).

### Low

**BE-P57-L1 — the docs truths: the standard roll-forward** (README, CLAUDE 2.58.0, AGENTS, SKILL 2.44.0, PAD 3.47.0, DEPLOYMENT [the P57 note + the fresh-host PG-repair block], ci.yml, the worklog + the session-132 log + this plan's report).

**INFO-P57-1 (registered) — the full-strict (tests-included) count is 1894, the production-only count is 898.** The gate pins 898 → 860 (after the config/ slice). The tests tree's 996 findings stay OUT of the gate (the two-tree convention; their verification is the pytest suite); registered as the measured fact for any future sprint that wants the tests-in-scope conversation.

**INFO-P57-2 (registered) — the p46-after-compaction interaction (observed, not a defect):** the p46 marker-reuse probe's no-growth contract requires a marker-carrying substrate; the p53's compaction deletes the markers (its own S2 proves the self-healing re-creation), so a p46 run immediately after a compaction necessarily "grows" once (the re-creation). The canonical probe order (the e2e first — the markers exist — then the probes) is the documented sequence; running the p46 on a freshly compacted book without the healing run first is the registered sequence-sensitivity note.

## 2. The standing verdicts (re-settled this session, the fresh-host tree)

- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — `mobile-nav-audit.js` 17/17 (the eighty-second settlement, on the REBUILT stack) + the `translate` probe PASS; the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted; `docs/Tailwind-V4-Validation-Report.md` re-read.
- **Vitest + Playwright suites: in place and current — no changes required this sprint** (the P56 additions rode them; this sprint is backend-gate-side): 783 unit specs (93 files) + 49 e2e specs, all green in the baseline.
- **The recent-changes audit (the P56 commit `f58fbd69`):** the api-client pre-refresh re-read with fresh eyes on the fresh host — the pre-flight condition, the flag's reset points (setAccessToken AND clearAuth), the failure path's single-attempt semantics all re-verified live (the P56 probe re-run this session: 2/2 PASS on the rebuilt stack).
- **The environment: the FULLY-RESET path, walked and documented** — including the NEW recovery sub-path (the surviving PG data dir + the runtime-dir repair), which DEPLOYMENT.md gains as a §3 refinement.

## 3. The execution plan (phases)

### Phase 1 — RED (the gate's own regression-catch, proven by execution)

1. The ratchet script written with the pin at 898.
2. **S2 of the probe** (the RED-proof): a temp file with a deliberate type error is injected into the scope → the ratchet MUST exit 1 naming the file → removed → the ratchet passes again. A gate that cannot fail is not a gate.
3. The config/ slice's RED: `mypy config/` reports 36 errors (the list above).

### Phase 2 — GREEN (the implementation)

| Task | Fix | Verification |
|---|---|---|
| T2 | **the ratchet** (`scripts/mypy_ratchet.py` + `make lint-mypy`) | S1 passes at 898 (the shrink report printed) |
| T3 | **the CI step** | the ci.yml diff (the step runs `make lint-mypy`) |
| T4 | **the config/ slice** (urls.py + ratelimits.py annotations; the settings star-import per-module suppression; the decouple/celery module overrides) | `mypy config/` = 0 errors; the ratchet re-pinned at 862; the full pytest suite green (the runtime unchanged) |
| T5 | **the probe** | S1+S2+S3 = 3/3 PASS |

### Phase 3 — the full gate matrix (the remediated tree, the canonical substrate)

1. `make substrate-reset` (the substrate stays canonical from the fresh-host rebuild; re-run before the e2e).
2. The full live gate: `npm run test:e2e:full` **49/49**, run ALONE.
3. The full matrix: backend **1199P/0F/5S** · vitest **783/783 (93 files)** · `tsc` 0 · whole-tree eslint **0E/0W** (alone) · `rls_smoke` **13/13** · `mobile-nav-audit.js` **17/17** (the eighty-third settlement) + the `translate` probe PASS · the P46-P56 probes re-PASS · **the P57 probe 3/3** · `build:server` green + `prod-csp-smoke.js` **5/5** · `make lint-mechanical` exit 0 · ruff **148/73** exact · **`make lint-mypy` exit 0 at 862** · `npm audit` 0.
4. Screenshots: 8 DOM-verified + pixel-verified captures (`docs/screenshots/408-415_*_session132.png`, md5-unique).
5. The `.env.example` truth sweep (zero drift — no new env vars).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the P57 milestone section; the Overall row P0–P57 |
| CLAUDE.md | version 2.57.0 → 2.58.0, the status prepend |
| AGENTS.md | the header gate row; the P57 lesson (a gate that cannot fail is not a gate; pin the mass, shrink it, never let it grow) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.43.0 → 2.44.0 |
| Project_Architecture_Document.md | version 3.46.0 → 3.47.0; the typing-gate note |
| docs/DEPLOYMENT.md | the P57 revision note + the §3 fresh-host PG-repair block (the runtime-dir repair walk) |
| API_CLI_Usage_Guide.md | **validated, no version bump** — zero API surface changes |
| worklog.md | the session-132 entry (prepended) |
| docs/session_132.md | the polished session log |
| .github/workflows/ci.yml | the mypy-ratchet step + the header note |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** "CI hardening (the mypy gate)" — the gate now exists as a real artifact (the measured baseline 898 → 860, the ratchet, the CI step, the config/ slice at zero); the ruff semantic batch's precondition ("the mypy-gate conversation") RESOLVES to "the gate exists; the UP batch may proceed sprint-by-sprint under the same ratchet". **And E2E-P57-M2 (found this sprint): the compactor's cross-universe cache invalidation** — the sweep lands in both dev Redis universes; the p53's post-compaction mirror holds deterministically (the previous sessions' passes were TTL timing luck, now structural).

**Registered this sprint (documented residuals, not shipped):** INFO-P57-1 (the full-strict tests-included count 1894 vs the gated production count 898 → 862 — the tests-tree scope question stays a future conversation).

**Still deferred (with rationale, unchanged unless noted):** INFO-52-1's response-size trade (drift-controlled since P53); INFO-48-1 (the persisted-recognition-state question); INFO-48-2 (the currency-allocation model); INFO-47-1 (the legacy unallocated residual); the loading-window submit race (the P44 register — its own rationale stands: not humanly reachable); the quote-email product decision (the P39 register); **the ruff semantic batch — 148 production findings (the mypy gate now exists: the UP batch becomes a per-sprint ratchet-driven shrink, no longer blocked)**; the tests/-tree residual — **73** (E501×73); the `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18; the Storecove adapter's outbound call; the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; the version-story reconciliation — the P21–P56 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The RED evidence preserved (the ratchet's injected-error FAIL output + the config/ 36-error list).
- The GREEN: the ratchet exit 0 at 862 (the shrink from 898 reported) + `mypy config/` = 0 + the full pytest suite green (the runtime re-proof).
- The full matrix green on the remediated tree (every Phase-3 gate, counts exact: 1199P · 783/783 · 49/49 · ruff 148/73 · 17/17 · 13/13 · 5/5 · the ratchet 862).
- The production diff: `config/urls.py` + `config/ratelimits.py` (annotations only) + `pyproject.toml` (the mypy config additions) + the two new scripts + the docs — **zero behavior changes** (the pytest suite re-proves it).
- The docs pass complete (every Phase-4 row); the plan + the report under `docs/` in the `REMEDIATION_*_P57` convention; the session-132 log; the worklog entry; 8 pixel-verified screenshots (408-415); the `.env.example` sweep documented (zero drift); the API guide validation recorded (no bump).
- The push: three commits to `main` via the SSH wrapper (the `--remote` override), then the post-push raw logs (session-133/134).

## 6. Open decisions (resolved with judgment)

- **The gate's scope: production-only, the tests excluded.** The two-tree convention (ruff 148/73) maps directly: the tests' mypy debt (996 findings) is the same annotation mass with a different owner (the pytest suite verifies them); gating them would pin a count nobody benefits from shrinking. The full-strict count is documented (INFO-P57-1) for the future conversation.
- **The ratchet, not the big-bang fix.** 898 strict findings is 20+ sprints of annotation work; the repo's own closed-class story (the ruff gates) proves the pattern: pin, gate, shrink. The config/ slice (36 → 0) is the first honest shrink — real annotations for the runtime surfaces, documented per-module suppressions for the two contract-shaped classes (the star-import pass-through, the stubs-missing imports).
- **The baseline pins at 862 AFTER the slice** (the shrink is part of the same sprint; the ratchet's history: 898 measured → 862 pinned — the delta is the sprint's contribution).
- **`make typecheck` (the strict run) stays as-is** — the developer-facing full report; `make lint-mypy` is the GATE (the scoped ratchet). Two names, two purposes, both documented.
- **The mobile-nav verdict needs no code change; the vitest/playwright configs need no change** (this sprint adds no frontend tests — the gate is backend-side; the counts stay 783/93 files + 49).
