# LedgerSG — Remediation Plan (P56 Sprint: The Cold-Reload Silence — The INFO-45-1 Closed, Eleven Sprints After Its Registration)

**Date:** 2026-11-30 (session 128)
**Base commit:** `449b5f39` (main — post-P55 + the session-127 log)
**Method for execution:** TDD at both layers — the RED is the measured noise reproduced by execution on the base tree (`scripts/p56-probe-cold-reload-silence.js` S1: a real UI login, then a FULL reload — **2 noisy 401s on `/auth/me/`** measured, the session surviving — plus the new unit spec `src/lib/__tests__/api-client-cold-reload-prerefresh.test.ts` pinning the pre-refresh contract the base tree does not have); the GREEN is the same probe and spec green on the remediated tree (the reload boots through the pre-refresh: the `session_hint` evidence + no in-memory token → refresh FIRST → the boot's calls carry a fresh token — **0 noisy 401s, one round trip saved per 401** — while a fully anonymous reload stays refresh-silent) + the full live gate + the full matrix. `skills/` excluded from all checks/tests/compilation; **this sprint deliberately touches production source** — the first `src/` change since P44 — exactly one file (`src/lib/api-client.ts`, ~25 lines) plus its specs; no backend changes (the backend's 401 semantics are correct — the defect is purely the client's firing order); no schema changes (v1.2.2 carries forward).

---

## 0. The detailed TODO list (the execution checklist)

- [ ] T1 — **the fix** (`src/lib/api-client.ts`, the single production change): in `fetchWithAuth`, when there is session evidence (the `session_hint` marker cookie) but no in-memory access token, **refresh FIRST** (the existing single-flight `tryRefreshToken`) instead of firing the request anonymous and eating the 401 — the request then carries the fresh token. A failed pre-refresh sets the `sessionKnownDead` flag so the subsequent 401 path takes the failure path (clearAuth + redirect + throw) WITHOUT a second refresh POST against the same dead cookie (exactly one attempt per dead-session reload — the P4/E-1 no-pointless-refresh principle preserved). The flag resets in `setAccessToken` (login/register/refresh-success). The retry-on-401 path below stays untouched as the mid-flight expiry fallback (the in-memory token going stale mid-session).
- [ ] T2 — **the new unit spec** (`src/lib/__tests__/api-client-cold-reload-prerefresh.test.ts`, 4 scenarios): (1) no token + the hint cookie → the FIRST fetch is the refresh POST, the request then carries the Bearer (no no-auth fire, no 401); (2) no token + NO cookie → the request fires directly (the P4/E-1 anonymous guard — no pre-refresh, no flood); (3) the dead-cookie case → exactly ONE refresh POST, the request still fires (the login/register endpoints must not bounce a re-login behind the refresh failure), the 401 path takes the failure path without a second refresh, the ApiError(401) + the redirect; (4) the flag resets via `setAccessToken` (a fresh login re-arms the pre-refresh).
- [ ] T3 — **the two mechanism-pinned specs updated** (the behavior-change contract): `api-client-auth.test.ts`'s cold-reload spec (the "3 calls: no-auth → refresh → retry" contract) and the evidence-gate's "a 401 WITH the hint cookie still refreshes and retries" — both re-pinned to the new 2-call contract (the refresh first, then the request with the Bearer). The other specs verified order-agnostic on the new flow (the dead-session spec and the P17 redirect specs keep their outcomes; the anonymous-guard spec unchanged; the single-flight spec's in-memory-token scenario untouched).
- [ ] T4 — **the new e2e test** (`e2e/session.spec.ts`, the P4/E-1 file's natural continuation): "the cold reload is silent — no 401 round trips (P56/FE-M1)": a UI login, then a full reload with the 401 responses captured — assert the session survives AND zero 401s on a live session. **The e2e count 48 → 49.**
- [ ] T5 — **the standing probe** (`scripts/p56-probe-cold-reload-silence.js`, already written and RED-executed): S1 the cold-reload silence (0 noisy 401s + the session survives), S2 the anonymous-reload guard (post-logout: zero refresh POSTs, stays on /login — the guard that keeps the fix from over-reaching; passes on the base tree too, by design).
- [ ] T6 — the probe + the spec GREEN on the remediated tree.
- [ ] T7 — the full live gate: `npm run test:e2e:full` **49/49** (RUN ALONE — the P54 lesson's serial order).
- [ ] T8 — the full matrix on the remediated tree: backend 1199P/0F/5S (unchanged — zero backend files) · vitest **783/783 (93 files)** (779 + the new spec's 4) · `tsc` 0 · eslint 0E/0W (alone) · rls_smoke 13/13 · mobile-nav 17/17 (the eightieth + eighty-first settlements) + the `translate` probe · the P46-P55 probes re-PASS · **the P56 probe 2/2** · ruff 148/73 exact · `make lint-mechanical` exit 0 · `npm audit` 0 · `build:server` green + `prod-csp-smoke.js` 5/5 · the coverage ratchet green.
- [ ] T9 — 8 DOM-verified + pixel-verified screenshots (400-407, the session conventions) on the canonical state (`make substrate-reset` first).
- [ ] T10 — the `.env.example` zero-drift sweep (the P56 surface reads no new env vars — the fix is pure client logic).
- [ ] T11 — the docs truth pass: README (the P56 milestone + the Overall row P0–P56 + the counts 783/49), CLAUDE 2.56.0 → 2.57.0, AGENTS (the header truths + the P56 lesson), SKILL 2.42.0 → 2.43.0, PAD 3.45.0 → 3.46.0, DEPLOYMENT (the P56 revision note), the API guide validated (**NO bump — no contract change; the 401→refresh→retry mechanism becomes refresh-first, same endpoints, same outcomes**), ci.yml (the counts), the worklog, the session-128 log, this plan's report.
- [ ] T12 — the three commits (the code, the screenshots, the docs) + the push via the SSH wrapper (the `--remote` override) + the post-push raw logs (session-129/130).

---

## 1. The audit (Mode C) — the findings

### Medium (the headline)

**E2E-P56-M1 — the cold-reload `/auth/me/` 401→refresh→retry noise (the registered INFO-45-1, closed eleven sprints after its P45 registration; re-observed in every session since).**

- **The measured state (this session, base tree `449b5f39`, the probe's RED run):** a real UI login, then a FULL page reload — the session survives (correct, `session.spec.ts`'s own acceptance) but the reload window contains **2 noisy 401s, both on `/auth/me/`** (React StrictMode's dev double-mount fires the boot effect twice; both calls fire anonymous), 1 refresh POST, 38 requests. The mechanism (read from source): the access token is in-memory ONLY (the zero-JWT-exposure mandate — never storage), so every cold reload boots with no token; `checkSession` fires `GET /auth/me/` **anonymous**, eats the 401, refreshes through the HttpOnly cookie (the `session_hint` evidence gate — P4/E-1), and retries. The user-visible outcome is correct; the cost is a failed round trip per 401, a red line in every console (the registered noise), and a boot slowed by the 401+retry sequence.
- **The fix (T1):** fire the refresh BEFORE the request when the evidence exists but the token does not. One round trip saved per cold reload (3 calls → 2), zero red lines, the same session-survival outcome — and the mid-flight expiry fallback (the retry-on-401) stays for the case the fix cannot see (the token going stale mid-session).

### Low

**E2E-P56-L1 — the docs truths: the standard roll-forward, with the counts moving for the first time since P49.** The vitest count 779 → **783** (the new spec's 4 scenarios), the e2e count 48 → **49** (the silent-reload test), the file counts 92 → **93**. README, CLAUDE 2.57.0, AGENTS, SKILL 2.43.0, PAD 3.46.0, DEPLOYMENT (the revision note), the API guide (**no bump — validated live**), ci.yml, the worklog + the session-128 log + this plan's report.

## 2. The standing verdicts (re-settled this session, base tree)

- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — `mobile-nav-audit.js` 17/17 (the eightieth settlement) + the `translate` probe PASS; the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted; `docs/Tailwind-V4-Validation-Report.md` re-read.
- **Vitest + Playwright suites: in place and current — and this sprint ADDS to both** (a new spec file + a new e2e test): `apps/web/vitest.config.ts` (the per-glob coverage ratchet) + `apps/web/playwright.config.ts` (the serial live contract) driving the suites; no config changes required (the additions ride the existing configs).
- **The recent-changes audit (the P55 commits):** the root Makefile + the reset script + the p55 probe re-read — sound (the gated composition, the verification step, the contract-shape lesson applied). The `make substrate-reset` flow re-verified live this session (the captures' preparation).
- **The environment:** the RECOVERED-host path again.

## 3. The execution plan (phases)

### Phase 1 — RED (executed and preserved on the base tree)

1. The probe (executed): S1 **FAIL** — 2 noisy 401s on `/auth/me/` (the URL list printed); S2 not reached.
2. The new unit spec (to execute): scenario 1 fails — the base tree's first fetch is the endpoint no-auth, not the refresh POST.

### Phase 2 — GREEN (the implementation)

| Task | Fix | Verification |
|---|---|---|
| T1 | **The pre-refresh + the known-dead flag** in `fetchWithAuth` + the `setAccessToken` reset. | S1 flips: 0 noisy 401s, the session survives; the spec's scenario 1 flips: the refresh fires first. |
| T2-T4 | **The specs** (the new file, the two re-pinned, the new e2e test). | The full vitest run 783/783; the e2e 49/49. |
| T5-T6 | **The probe** (already written). | S2 stays green (the anonymous guard — the fix must not over-reach). |

### Phase 3 — the full gate matrix (the remediated tree, the canonical substrate)

1. `make substrate-reset` (the P55 single command — the substrate story's own gate).
2. The full live gate: `npm run test:e2e:full` **49/49**, run ALONE.
3. The full matrix: backend **1199P/0F/5S** · vitest **783/783 (93 files)** · `tsc` 0 · whole-tree eslint **0E/0W** (alone) · `rls_smoke` **13/13** · `mobile-nav-audit.js` **17/17** (the eighty-first settlement) + the `translate` probe PASS · the P46-P55 probes re-PASS · **the P56 probe 2/2** · `build:server` green + `prod-csp-smoke.js` **5/5** · `make lint-mechanical` exit 0 · ruff **148/73** exact · `npm audit` 0 · the coverage ratchet green.
4. Screenshots: 8 DOM-verified + pixel-verified captures (`docs/screenshots/400-407_*_session128.png`, md5-unique).
5. The `.env.example` truth sweep (zero drift — no new env vars).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the P56 milestone section; the Overall row P0–P56; the counts 783/93 files/49 e2e |
| CLAUDE.md | version 2.56.0 → 2.57.0, the status prepend |
| AGENTS.md | the header gate row; the P56 lesson (the evidence-gated pre-emptive refresh) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.42.0 → 2.43.0 |
| Project_Architecture_Document.md | version 3.45.0 → 3.46.0; the auth-flow note (the cold-reload boot sequence) |
| docs/DEPLOYMENT.md | the P56 revision note |
| API_CLI_Usage_Guide.md | **validated, no version bump** — the mechanism note (the refresh-first boot), no contract change |
| worklog.md | the session-128 entry (prepended) |
| docs/session_128.md | the polished session log |
| .github/workflows/ci.yml | the header counts (779 → 783, 48 → 49) |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the cold-reload 401 console-noise class (E2E-P56-M1 — closes the registered INFO-45-1, eleven sprints after its registration; the first production `src/` change since P44).

**Registered this sprint (documented residuals, not shipped):** none material expected (the fix's blast radius is one file + its specs; the flag semantics are pinned by scenario 3/4).

**Still deferred (with rationale, unchanged unless noted):** INFO-52-1's response-size trade (drift-controlled since P53); INFO-48-1 (the persisted-recognition-state question); INFO-48-2 (the currency-allocation model); INFO-47-1 (the legacy unallocated residual); the loading-window submit race (the P44 register); the quote-email product decision (the P39 register); the ruff semantic batch — **148 production findings** (the mypy-gate conversation stays the registered precondition); the tests/-tree residual — **73** (E501×73); the `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18; the Storecove adapter's outbound call; the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; CI hardening (the mypy gate); the version-story reconciliation — the P21–P55 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The RED evidence preserved (the probe's 2-noisy-401 output on the base tree + the spec's RED run).
- The GREEN: the probe 2/2 PASS (0 noisy 401s + the session survives + the anonymous guard) + the spec green + the e2e 49/49 (the new silent-reload test green).
- The full matrix green on the remediated tree (every Phase-3 gate, counts exact: 1199P · 783/783 · ruff 148/73 · 17/17 · 13/13 · 5/5 · 49/49).
- The production diff is exactly ONE source file (`src/lib/api-client.ts`) + the spec files + the probe + the docs + the captures.
- The docs pass complete (every Phase-4 row); the plan + the report under `docs/` in the `REMEDIATION_*_P56` convention; the session-128 log; the worklog entry; 8 pixel-verified screenshots (400-407); the `.env.example` sweep documented (zero drift); the API guide validation recorded (no bump).
- The push: three commits to `main` via the SSH wrapper (the `--remote` override), then the post-push raw logs (session-129/130).

## 6. Open decisions (resolved with judgment)

- **The pre-refresh lives in `fetchWithAuth`, not the auth-provider.** The api-client is the single auth path (P3/D-2's own mandate) — every caller (the provider's boot, the react-query prefetches, the blob downloads) gets the fix at once; a provider-level fix would sequence only the provider's own calls.
- **The request still fires after a failed pre-refresh.** The login/register endpoints are anonymous-capable; bouncing a re-login behind the refresh failure (the redirect) would break the P10/H-2 self-serve loop. The flag + the 401-failure path handle the dead session with exactly one refresh POST.
- **The anonymous boot's own 401 stays.** A visitor with no session must ask `/auth/me/` and receive the 401 "no session" answer — that is the legitimate anonymous question, not noise; the registered class was specifically the 401-on-a-LIVE-session.
- **The mechanism-pinned specs are re-pinned, not deleted.** The cold-reload contract changes (3 calls → 2) — the specs are updated to the new contract with the old documented in the comments (the honest behavior-change record).
- **The mobile-nav verdict needs no code change; the vitest/playwright configs need no change** (the additions ride the existing configs).
