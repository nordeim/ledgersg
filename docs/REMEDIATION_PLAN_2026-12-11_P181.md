# REMEDIATION PLAN — P181 (2026-12-11, session 373)

## The hooks-tier fragility repair (the forward register's own registered head — session 371's P180 register: "the hooks tier passes at 1–4-point margins; six 0%-covered hooks — use-accounts, use-audit-log, use-fiscal, use-pdpa, use-peppol, use-sessions — the next dilution trips it; the repair is this cycle's own shape") + the mandated re-validation batch (the audit pair's landed state, the mobile-nav verdict #153, the vitest/playwright config review, the owner's new tunnel-docs commit `d5435e1c` against the static gates) — NO backend change, NO schema change (v1.2.47 holds), NO API contract change (the guide stays 3.96.0), NO floor change (the ratchet's own doctrine: the dilution is repaired with TESTS, never by lowering the floors)

| Item | Value |
|---|---|
| Input | The owner's continuation cycle (refresh → docs → env → audit → mobile-nav → the vitest/playwright config review → the audit pair's standing register → the remediation plan → TDD execution → screenshots → .env.example → the docs/Docker batch → worklog → commit + push). The workspace pulled to `d5435e1c` (the owner's `docs/session_372.md` + `docker/readme_cloudflare_tunnel_config.md` commit — the raw logs of the owner's own external Cloudflare-Tunnel deployment session over the pushed P180 `bf3c6660`) |
| Base | `d5435e1c` (HEAD at pull; the owner's session-log update over the pushed session-371 state) |
| Doctrine | The P10/M-13 honest-ratchet doctrine and the P65/CFG-M1 floor(measured) convention (raise at the measured floor, NEVER lower) + the P68 precedent (the floor tracks DOWNWARD only for a SHRINKING file set — a file deletion — never for new-file dilution; dilution is repaired with tests). The P160 gate-honesty doctrine: a fragile gate is REGISTERED, never silently avoided. The F-2/P180 decision contract verbatim: tier tests, the floors unchanged |
| Standing gate at base | The hooks tier is NOT red — it passes FRAGILE (the register's own word): measured **59.29 / 53.05 / 51.33 / 59.29** (stmts/branch/funcs/lines, re-measured by execution this session at the pulled HEAD) against the floors **58 / 51 / 49 / 57** — margins of **1.29 / 2.05 / 2.33 / 2.29 points**. The six dilution sources sit at **0%**: use-accounts.ts, use-audit-log.ts, use-fiscal.ts, use-pdpa.ts, use-peppol.ts, use-sessions.ts (626 lines). The whole-suite floor PASSES (74.22-class surfaces all green; the lib tier 90.37/93.96/80.67/90.35, the providers tier 95.45/75/96/96.03 — the P180 repair standing). The rest of the matrix is green at base (the static gates 25 + 68 rows re-run by execution this session: docs-index green at the owner's new session_372.md, the count-parity green at 3063/1189/86, the corpus/sandbox/breach-gauge families, the Docker backend stack family, the health self-test PASS, the env-example sweep zero-drift; the five P179 audit seams re-verified by code read; the mobile-nav verdict #153: 17/17 + the translate probe PASS with 7 mid-flight samples) |
| The decision (the open question this cycle answers) | **TIER TESTS, the floors UNCHANGED** — the register's own registered next-dilution repair, the same shape as P180: six new suites (one per 0% hook), every URL pinned against the backend's URL table, the enabled-gates/invalidations/toasts asserted per the use-banking/use-members conventions (the injected-QueryClient wrapper + the invalidateQueries spy + the real-ApiError importOriginal mock + the toast module mock). The hooks-tier floor stays at 58/51/49/57 — the repair raises the measured tier, never the bar |

---

## 0. The mandated review batch (this cycle's re-validation, all verified by execution or read at `d5435e1c`)

1. **The audit pair's standing state** — both 2026-12-11 reports' actionable findings were closed by P179 (the five key seams re-read this session: `auth_service.py:239` the `webauthn_required` gate; `mfa_service.py:92,101` the `set_config(..., true)` pair; `return_service.py:70` `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}`; `filing_reminder_service.py:103` `accepted_at__isnull=False`; `calculation_service.py:83` the ROUND_HALF_UP). The register is unchanged: H-02's statutory redesign (a product ADR first), H-03/AUD-06's Box-13 GL sourcing, M-01/M-02+M-03/M-05/M-07/M-08, AUD-08, AUD-13, the mypy tests remainder.
2. **The vitest + playwright configs** — reviewed at the pulled HEAD (`apps/web/vitest.config.ts`, `apps/web/playwright.config.ts`): both suites are wired; the coverage ratchet's per-glob floors are the object of THIS cycle's repair-by-tests (the config itself changes ZERO threshold values; the hooks-tier floor 58/51/49/57 stands).
3. **The owner's `d5435e1c` batch** — the external Cloudflare-Tunnel deployment session's docs (docker/README.md +52: the External-access section + pitfalls #19–20; docker/z-sandbox-tests-execution_SKILL.md §12: the external-topology procedure; the P180-count merge verified by the count-parity gate run green this session; docs/session_372.md + docker/readme_cloudflare_tunnel_config.md the raw logs) — all re-verified green by execution (the docs-index family census passes at both new docs; the count-parity gate agrees with the manifest at 3063/1189/86).
4. **The mobile navigation menu** — verdict #153 by execution: 17/17 (the Tailwind v4 trap sweep included) + the translate probe PASS (7 mid-flight samples interpolating the 300 ms slide; Escape closes).
5. **The backend Docker four files + the `docker/` z-sandbox family** — the static gates re-run green by execution this session (68 rows across the p93/p94/p95/p98/p104/p110/p141/p154/p176 family); `check_docker_health.py --self-test` PASS; the `.env.example` trio re-verified by the sweep gate (zero drift, 31 backend + 1 web reads).

**The cycle's live find (F-3, confirmed by execution):** the hooks tier's fragile pass — the six 0% hooks are real production surfaces (the chart-of-accounts picker feed, the governance console's trail read, the fiscal open/close/year console, the PDPA subject-rights surface — consents, DNC clearance, erasure, subject access, the s26 breach console —, the InvoiceNow settings card, the account-security sessions console) with zero tests; any new hook file (or a regression in a covered sibling) trips the tier's 1.29-point floor margin.

---

## 1. The legs (TDD — the RED evidence is the measured 0% per-file rows + the tier's 1–4-point margins; every leg's GREEN is the measured per-file coverage)

### Leg A — `src/hooks/__tests__/use-accounts.test.tsx`
- **The diluter**: `use-accounts.ts` at **0%** (59 lines; the invoice form's per-line posting-account select + the bank-account dialog's GL picker both ride it).
- **The suite**: `useAccounts` orgId-present fetch (the URL `/api/v1/{org}/accounts/` pinned, the `results` unwrap, the envelope `{results, count}`); the filters→queryString building (the undefined-entry filtering, the multi-param order `account_type=REVENUE&is_active=true`, the `is_bank=true` GL-picker variant); the no-filters bare URL (no `?`); the `enabled: !!orgId` gate (null orgId → idle, no fetch); `useRevenueAccounts` (the composed REVENUE + active-only filter pinned as its own URL).

### Leg B — `src/hooks/__tests__/use-audit-log.test.tsx`
- **The diluter**: `use-audit-log.ts` at **0%** (65 lines; the governance console's first reader of `audit.event_log`).
- **The suite**: the no-filter fetch (the bare `/api/v1/{org}/audit-log/` URL, the envelope `{results, count, next, previous, field_level_deltas_from}` pass-through); the full filter set (action + entity_table + limit + offset → `?action=…&entity_table=…&limit=…&offset=…` in the params' own insertion order); the partial filter (limit only); the `enabled: Boolean(orgId)` gate (null orgId → no fetch); the AuditEventRow shape through the query data.

### Leg C — `src/hooks/__tests__/use-fiscal.test.tsx`
- **The diluter**: `use-fiscal.ts` at **0%** (121 lines; the fiscal open/close console — the invoice-approval error's own action surface).
- **The suite**: `useFiscalYears` (the `/api/v1/{org}/fiscal-years/` URL, the `{results, count}` envelope, the enabled gate); `useFiscalPeriods` (the periods twin); the three mutations through the shared `useFiscalMutation` seam — `useOpenFiscalPeriod` (POST `/api/v1/{org}/fiscal-periods/{id}/open/`), `useCloseFiscalPeriod` (POST `.../close/`), `useCloseFiscalYear` (POST `/api/v1/{org}/fiscal-years/{id}/close/`) — each with the success toast's title pinned + BOTH invalidation keys (`[orgId, "fiscal-periods"]` and `[orgId, "fiscal-years"]`) asserted through the invalidateQueries spy; the onError arm (the error-title toast + the message description, the `error.message || "Please try again."` fallback for the empty message).

### Leg D — `src/hooks/__tests__/use-pdpa.test.tsx` (the largest — 257 lines of subject-rights surface)
- **The diluter**: `use-pdpa.ts` at **0%** (the consent lifecycle, the DNC marketing-clearance probe, the retention-floor erasure, the subject-access export, the s26 breach console).
- **The suite**: `useMarketingClearance` (GET `.../invoicing/contacts/{id}/marketing-clearance/?channel=SMS` — the endpoint factory's own `?channel=` suffix pinned; the enabled gate on orgId AND contactId); `useRecordDncCheck` (POST `.../dnc-check/` with the `{source, ticket}` payload; the clearance invalidation `[\"pdpa\", \"clearance\", orgId, contactId]`); `useConsents` (GET `.../consents/` + the enabled gate); `useGrantConsent` (POST `.../consents/` with `{purpose: \"MARKETING\", channel}` pinned); `useWithdrawConsent` (POST `.../consents/{consentId}/withdraw/` with the `{reason}` payload); `useEraseContact` (POST `.../erase/` with the empty-object body; BOTH invalidations — `[\"contacts\", orgId]` and the consents key); `useSubjectAccess` (POST `/api/v1/{org}/pdpa/subject-access/` with `{email}`; the integrity-anchor shape pass-through); `useBreachLog` (GET `/api/v1/{org}/pdpa/breach-log/` + the enabled gate); `useLogBreach` (POST the breach-log collection with the `BreachLogInput` payload; the breach-log invalidation); `useAssessBreach` (PATCH `/api/v1/{org}/pdpa/breach-log/{id}/` with the assessment payload; the id-stripping `{id, ...payload}` destructure pinned).

### Leg E — `src/hooks/__tests__/use-peppol.test.tsx`
- **The diluter**: `use-peppol.ts` at **0%** (76 lines; the InvoiceNow settings card — the \"Send via InvoiceNow\" 400's own remedy surface).
- **The suite**: `usePeppolSettings` (GET `/api/v1/{org}/peppol/settings/`, the PeppolSettings shape, the enabled gate); `useUpdatePeppolSettings` (PATCH the settings URL with the typed payload; the success toast `\"InvoiceNow settings saved\"` + BOTH invalidations — `[orgId, \"peppol-settings\"]` and `[orgId, \"organisation\"]`, the org-keeping-honest comment's own contract; the onError toast with the description fallback `error.message || \"An error occurred while saving.\"`).

### Leg F — `src/hooks/__tests__/use-sessions.test.tsx`
- **The diluter**: `use-sessions.ts` at **0%** (48 lines; the account-security \"where am I signed in\" console).
- **The suite**: `useSessions` (GET `/api/v1/auth/sessions/` — the auth-namespace, self-scoped URL; the `{results, count}` envelope with the `is_current` marker shape); `useRevokeSession` (DELETE `/api/v1/auth/sessions/{jti}/` with the jti path segment pinned; the `[\"auth\", \"sessions\"]` invalidation through the spy).

### The gate proof (the cycle's GREEN, by execution)
- `npx vitest run --coverage` exits **0** with the floors **UNCHANGED** — the hooks tier measures well clear of 58/51/49/57 (the six 0% files at ~100% each: the tier's numerator grows by the 626 dilution lines); the whole-suite floor holds; the lib/providers tiers hold their P180 gains.
- The suite count is whatever the six suites measure (the corpus bump rides the measured number); the coverage-denominator is UNCHANGED in-file-set terms (the new test files sit under `**/__tests__/**`, excluded by the config's own rule — the tests raise the numerators only; the web file count 144 → 150).

---

## 2. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright suites/configs** — reviewed and verified aligned (no config change; the coverage floors stand, the tests do the work).
2. **Screenshots** — the canonical 9-page set for the session (the standing surfaces: login, dashboard, reports, invoices, banking, ledger, settings, mobile-nav closed/open), captured via the arg-driven pair (`scripts/capture-screenshots-session.js 373` + `scripts/verify-screenshots-session.py 373`), saved under `docs/screenshots/` (slots 2044–2052).
3. **`.env.example`** — the trio re-verified by the zero-drift sweep gate (this cycle adds no env surface).
4. **DEPLOYMENT.md** — §7's expected vitest count moves in-step with the measured number; the §16 P181 row.
5. **API_CLI_Usage_Guide.md** — NO API contract change this cycle (the guide's version stays 3.96.0; the P181 addendum records the no-contract-change cycle honestly, the guide's own convention for zero-surface sprints).
6. **`docs/ledgersg_poster.html`** — the counts re-aligned (the badge total with the new web rows).
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts + the session's own lessons.
8. **The backend Docker four files + the `docker/` z-sandbox family** — re-verified green by execution (the static gates at base are green; the z-sandbox expected-totals row moves in-step with the measured web count, the count-parity gate's own doctrine).
9. **The docs batch** — README (the badge/suites surfaces), CLAUDE's Frontend row, PAD's Test Coverage row, AGENTS's twins, CHANGELOG, the corpus bump script (`scripts/bump_status_corpus_p181.py`), the manifest, worklog + `docs/session_373.md`.

## 3. Forward register (registered, not executed)

H-02's statutory redesign (the calendar-year retrospective basis + the strict `>` threshold + the capital-asset exclusion + evidenced forecasts; a product ADR first) · H-03/AUD-06's Box-13 GL sourcing · M-01 (the audit-emit criticality decision) · M-02+M-03 (the rotation/reseal runbook + the ceremony serialization) · M-05 (the reminder outbox) · M-07 (the bounded corpus reader) · M-08 (the F8 retained-asset schedule) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the mypy tests remainder · the remaining fragile-tier siblings (use-reports at 51%, use-policies at 63%, use-toast at 54% — covered but thin; the next register head if the tier dips again).

## 4. The cycle's TODO list (execution order)

- [x] 0. Refresh (git pull to `d5435e1c`), the mandated doc reviews (session_371, the P180 plan, the worklog, session_372)
- [x] 0a. Environment verified SURVIVED (PG 17.12 at v1.2.47 · Redis · both backends · the web dev server; no setup leg re-run)
- [x] 0b. The baseline: the static gates 25 + 68 rows green; the five P179 seams re-verified in code; the mobile-nav verdict #153 + the translate probe PASS; the configs reviewed; the hooks-tier margins re-measured by execution (F-3)
- [x] 0c. The mandated review batch (§0 above)
- [ ] Leg A — use-accounts.ts suite (RED = the 0% row → GREEN = measured)
- [ ] Leg B — use-audit-log.ts suite
- [ ] Leg C — use-fiscal.ts suite
- [ ] Leg D — use-pdpa.ts suite
- [ ] Leg E — use-peppol.ts suite
- [ ] Leg F — use-sessions.ts suite
- [ ] The gate proof: `vitest run --coverage` GREEN, floors unchanged, the tier rows measured
- [ ] The full verification matrix (pytest 3063 ×2 · vitest measured · the coverage gate · tsc/eslint · ruff ×3 · mypy · rls_smoke · mobile-nav + probe · e2e:full · the static gates)
- [ ] The deliverables batch (§2, items 1–9)
- [ ] worklog + session_373 + the corpus bump + the final commit + the SSH-wrapper push
