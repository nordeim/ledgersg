# REMEDIATION PLAN — P180 (2026-12-11, session 371)
## The frontend coverage-ratchet standing-red repair (the F-2 register head, confirmed by execution: the src/lib + src/providers per-glob floors sit above the measured 138-file surface — the tier tests close the dilution at its four sources: webauthn.ts 3.3%, utils.ts 7.1%, providers/index.tsx 0%, api-client.ts 68.7%) + the mandated re-validation batch (the audit pair's landed state, the Docker/z-sandbox families, the mobile-nav verdict) — NO backend change, NO schema change, NO floor change (the ratchet's own doctrine: the dilution is repaired with TESTS, never by lowering the floors)

| Item | Value |
|---|---|
| Input | The owner's continuation cycle (refresh → docs → env → audit → mobile-nav → the vitest/playwright config review → the audit pair's standing register → the remediation plan → TDD execution → screenshots → .env.example → the docs/Docker batch → worklog → commit + push). The workspace pulled to `52024757` (the owner's `docs/session_370.md` raw-log commit — the session-369 delivered-state re-validation record — over the pushed `e1081e87`) |
| Base | `52024757` (HEAD at pull; the owner's session-log update over the pushed session-369 state) |
| Doctrine | The P10/M-13 honest-ratchet doctrine and the P65/CFG-M1 floor(measured) convention (raise at the measured floor, NEVER lower) + the P68 precedent (the floor tracks DOWNWARD only for a SHRINKING file set — a file deletion — never for new-file dilution; dilution is repaired with tests). The P160 gate-honesty doctrine: a standing-red gate is recorded, never silently avoided. The F-2 record's own decision contract: "the repair (tier tests or the floor(measured) re-pin) is REGISTERED — a decision, never a silent lowering" |
| Standing gate at base | The coverage gate `vitest run --coverage` is **RED (F-2, reproduced by execution this session)**: src/lib tier measured **68.04 / 73.86 / 50.42 / 68.92** (stmts/branch/funcs/lines) against the floors **75 / 80 / 57 / 77** — all four fail; src/providers tier measured **60 / 51.92 / 56 / 59.4** against the floors **63 / 58 / 63 / 62** — all four fail. The whole-suite floor PASSES (76.89 / 72.95 / 65.55 / 77.88 vs 74 / 63 / 71 / 74); the hooks tier passes but barely (59.29 / 53.04 / 51.33 / 59.34 vs 58 / 51 / 49 / 57 — margins of 1–4 points, REGISTERED as fragile, not repaired this cycle). The rest of the matrix is green from the session-369 re-validation at the same tree (pytest 3063/3063 · vitest 1119/1119 · tsc 0 · eslint 0E · ruff ×3 · mypy 0/0 · rls_smoke 13/13 · e2e:full 86/86 · mobile-nav verdict #151 · the Docker/z-sandbox/docs-index static gates — the docs-index gate re-verified green at the owner's new `session_370.md` by execution this session) |
| The decision (the open question this cycle answers) | **TIER TESTS.** The P65 floor(measured) re-pin convention exists for honest re-measurement of a CHANGED surface, but applying it here would LOWER four lib floors and four providers floors against a LIVE surface — exactly the "silent lowering" the F-2 record forbids. The dilution's four sources are real production surfaces with zero tests (the WebAuthn seam carries the passkey login ceremony — 3.3% coverage on a HIGH-severity auth surface is itself a finding); the repair is the tests, the floors stay untouched |

---

## 0. The mandated review batch (this cycle's re-validation, all verified by execution or read at `52024757`)

1. **The audit pair's standing state** — both 2026-12-11 reports' actionable findings were closed by P179 (verified: the five key seams re-read this session — `auth_service.py:239` `webauthn_required` for the passkey-only caller; `mfa_service.py:92,101` `set_config(..., true)` both branches; `return_service.py:70` `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}`; `filing_reminder_service.py:103` `accepted_at__isnull=False`; `calculation_service.py:83` `ROUND_HALF_UP`). The register is unchanged: H-02's statutory redesign (a product ADR first), H-03/AUD-06's Box-13 GL sourcing, M-01/M-02+M-03/M-05/M-07/M-08, AUD-08, AUD-13, the mypy tests remainder.
2. **The vitest + playwright configs** — reviewed at the pulled HEAD (`apps/web/vitest.config.ts`, `apps/web/playwright.config.ts`): both suites are wired, the coverage ratchet's floors are the object of THIS cycle's repair (the config itself changes ZERO threshold values); the testDir/include/coverage-exclusion conventions hold.
3. **The backend Docker four files + the `docker/` z-sandbox family** — the static gates re-run green by execution this session (the p95/p110/p154 + docs-index + root-artefact family: 36 passed); the health-check self-test PASS; no drift to repair.
4. **The mobile navigation menu** — the mandated Tailwind v4 check rides the POST-change verdict (#152) with the translate probe (session 369's #151 stands as the PRE-change baseline at the same tree).

**The cycle's live find (confirmed by execution):** F-2's standing-red coverage gate, reproduced at the pulled HEAD with the full per-file dilution map (webauthn.ts 3.3% · utils.ts 7.1% · providers/index.tsx 0% · api-client.ts 68.7% with the endpoints factories + the queryClient default-options callbacks uncovered · auth-provider.tsx 60.6% with the switchOrg/hasPermission/useAuth-throw paths uncovered).

---

## 1. The legs (TDD — the RED evidence is the standing coverage gate itself; every leg's GREEN is the measured per-file coverage above the tier floors)

### Leg A — the lib tier's webauthn.ts suite (`src/lib/__tests__/webauthn.test.ts`)
- **The diluter**: `webauthn.ts` at **3.3%** statements (219 lines; only the module preamble executes) — the WebAuthn ceremony seam that the passkey login step, the settings passkey card and the step-up prompt's webauthn mode ALL ride; a HIGH-severity auth surface with zero tests.
- **The suite**: the base64url codec round-trip (the buffer→base64url→buffer identity; the URL-safe alphabet mapping; the padding normalization branches — len%4==0 no-pad and the 4-len%4 pad; the impossible 2/3 remainder case documented); `parseRegistrationOptions` (challenge/user.id → Uint8Array, displayName's `?? name` fallback, excludeCredentials mapping with the empty-default); `parseAssertionOptions` (challenge buffer, allowCredentials, userVerification passthrough); `webAuthnAvailable` (false: no `window.PublicKeyCredential`; false: `navigator.credentials` without both methods; true: the complete mock); `createPasskey` (the mocked `navigator.credentials.create` → the serialized payload — id, rawId, clientDataJSON, attestationObject, getTransports; the `getTransports?.() ?? []` fallback; the null-credential typed throw); `getPasskeyAssertion` (the mocked `navigator.credentials.get` → the assertion payload — authenticatorData, signature, userHandle present→serialized / null→undefined).

### Leg B — the lib tier's utils.ts suite (`src/lib/__tests__/utils.test.ts`)
- **The diluter**: `utils.ts` at **7.1%** (only `cn`'s import side executes; lines 22–77 — formatCurrency/formatDate/generateId/debounce — never run).
- **The suite**: `cn` (the tailwind-merge conflict resolution: "px-2 px-4" → "px-4"; the conditional-class composition; the falsy-filter); `formatCurrency` (number → "S$"; string → "S$"; NaN → "S$ 0.00"; decimals=0; a negative); `formatDate` (an ISO string; a Date object; an invalid → "Invalid date"; custom options); `generateId` (the prefix form; two calls unique); `debounce` (the trailing-only call after the delay; rapid re-calls reset the timer — one invocation; the args pass through).

### Leg C — the lib tier's api-client.ts completion (`src/lib/__tests__/api-client-endpoints-completion.test.ts` + `src/lib/__tests__/api-client-query-client.test.ts`)
- **The diluter**: `api-client.ts` at **68.7%** (funcs 48.8%) — the uncovered spans are the `endpoints` factory families never called by any test (gst/accounts/reports/quotes/fiscal/peppol + the banking transaction tail — each factory's object literal only executes when called) and the `queryClient` default-options callbacks (the retry predicate, retryDelay, the mutations onError).
- **The suites**: (a) the endpoints completion — every never-called factory family walked with the exact URL strings pinned (the alignment convention the existing `api-client-endpoints.test.ts` family established): `gst()` (taxCodes/calculate/returns/returnDetail/returnFile/f7Proposal/returnReview/returnAmend/returnDeadlines/turnoverStatus/turnoverSnapshots/returnPay), `accounts()`, `reports()`, `quotes()`, `fiscal()` (incl. the openPeriod twin), `peppol()`, and the banking tail (makePayment/allocatePayment/voidPayment/transactions/transactionImport/transactionReconcile/transactionUnreconcile/transactionSuggestMatches); (b) the queryClient default-options suite — the queries retry predicate (an ApiError 401 → false; 403 → false; a generic error at failureCount 0/1 → true, at 2 → false), the retryDelay exponent with the 30000 cap, the mutations' `retry: 0`, the mutations' onError (an ApiError → `console.error` with the message; a non-ApiError → not called).

### Leg D — the providers tier's index.tsx smoke (`src/providers/__tests__/providers-index.test.tsx`)
- **The diluter**: `providers/index.tsx` at **0%** (the Providers composition root — QueryClientProvider + AuthProvider + Toaster — never mounted).
- **The suite**: mounts `<Providers>` with children (the composition renders the child); `useAuth()` inside resolves a defined context (the AuthProvider is wired); the index's `useAuth` re-export is the same hook (the public surface). The Toaster mount is asserted present (the toast surface rides the tree).

### Leg E — the providers tier's auth-provider completion (`src/providers/__tests__/auth-provider-completion.test.tsx`)
- **The diluter**: `auth-provider.tsx` at **60.6%** (funcs 58.3%) — the uncovered paths: `switchOrg`'s found/not-found branches, `hasPermission`'s no-role/false/true rows, the `useAuth` outside-provider throw.
- **The suite**: `switchOrg` with a listed org fires the select; with an unknown id is the documented no-op (no crash, no state change); `hasPermission` with no currentRole → false; with the role's flag true → true; false → false; `useAuth()` rendered outside `<AuthProvider>` → the typed throw "useAuth must be used within an AuthProvider"; `refreshOrganisations` refetches the list.

### The gate proof (the cycle's GREEN, by execution)
- `npx vitest run --coverage` exits **0** with the floors **UNCHANGED** — the src/lib and src/providers tiers measure above 75/80/57/77 and 63/58/63/62; the whole-suite floor holds; the README's Frontend Coverage Gate row moves ⚠️ → ✅ with the honest P180 repair note.
- The tier-test count is whatever the five suites measure (the corpus bump rides the measured number); the coverage-denominator is UNCHANGED (the new test files sit under `**/__tests__/**`, excluded by the config's own rule — the tests raise the numerators only).

---

## 2. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright suites/configs** — reviewed and verified aligned (no config change; the coverage floors stand).
2. **Screenshots** — the canonical 9-page set for the session (the standing surfaces: login, dashboard, reports, invoices, banking, ledger, settings, mobile-nav closed/open), captured via the arg-driven pair (`scripts/capture-screenshots-session.js 371` + `scripts/verify-screenshots-session.py 371`), saved under `docs/screenshots/` (slots 2035–2043).
3. **`.env.example`** — the trio re-verified by the zero-drift sweep gate (this cycle adds no env surface).
4. **DEPLOYMENT.md** — §7's expected vitest count moves in-step with the measured number; the §16 P180 row.
5. **API_CLI_Usage_Guide.md** — NO API contract change this cycle (the guide's version stays 3.96.0; the P180 addendum records the no-contract-change cycle honestly, the guide's own convention for zero-surface sprints).
6. **`docs/ledgersg_poster.html`** — the counts re-aligned (the badge total with the new web rows).
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts + the session's own lessons.
8. **The backend Docker four files + the `docker/` z-sandbox family** — re-verified green by execution this session (36 static rows + the health self-test); the z-sandbox expected-totals row moves in-step with the measured web count (the count-parity gate's own doctrine).
9. **The docs batch** — README (the Frontend Coverage Gate row ⚠️→✅; the badge/suites surfaces), CLAUDE's Frontend row, PAD's Test Coverage row, CHANGELOG, the corpus bump script (`scripts/bump_status_corpus_p180.py`), the manifest, worklog + `docs/session_371.md`.

## 3. Forward register (registered, not executed)

The hooks tier's fragility (passing at 1–4-point margins: six 0%-covered hooks — use-accounts/use-audit-log/use-fiscal/use-pdpa/use-peppol/use-sessions — the next dilution trips it; the tier-test repair is the same shape as this cycle's Legs) · H-02's statutory redesign (the calendar-year retrospective basis + the strict `>` threshold + the capital-asset exclusion + evidenced forecasts; a product ADR first) · H-03/AUD-06's Box-13 GL sourcing · M-01 (the audit-emit criticality decision) · M-02+M-03 (the rotation/reseal runbook + the ceremony serialization) · M-05 (the reminder outbox) · M-07 (the bounded corpus reader) · M-08 (the F8 retained-asset schedule) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the mypy tests remainder (unchanged).

## 4. The cycle's TODO list (execution order)

- [x] 0. Refresh (git pull to `52024757`), the mandated doc reviews (session_369, the P179 plan, the worklog, session_370)
- [x] 0a. Environment verified SURVIVED (PG 17.12 at v1.2.47 census 129 policies re-verified · Redis · both backends · the web dev server; no setup leg re-run)
- [x] 0b. The baseline: the coverage gate RED reproduced by execution with the per-file dilution map; the static gates 36 rows green; the P179 seams spot-verified in code
- [x] 0c. The mandated review batch (§0 above)
- [ ] Leg A — webauthn.ts suite (RED = the standing gate + the 3.3% file → GREEN = measured)
- [ ] Leg B — utils.ts suite
- [ ] Leg C — api-client.ts completion (the endpoints factories + the queryClient callbacks)
- [ ] Leg D — providers/index.tsx smoke
- [ ] Leg E — auth-provider.tsx completion
- [ ] The gate proof: `vitest run --coverage` GREEN, floors unchanged, the tier rows measured
- [ ] The full verification matrix (pytest 3063 ×2 · vitest measured ×2 · coverage gate · tsc/eslint · ruff ×3 · mypy · rls_smoke · mobile-nav #152 + translate probe · e2e:full · the static gates)
- [ ] The deliverables batch (§2, items 1–9)
- [ ] worklog + session_371 + the corpus bump + the final commit + the SSH-wrapper push
