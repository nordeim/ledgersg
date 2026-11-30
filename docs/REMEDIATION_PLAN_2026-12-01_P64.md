# LedgerSG — Remediation Plan P64: The Audit-Log INSERT Forgery Surface (Proven Live) + The Honest Coverage Ratchet

**Date:** 2026-12-01 (session 148)
**Prior:** `docs/REMEDIATION_PLAN_2026-11-30_P63.md` (executed through `810c8582` + the user's `c11612cf` session-log commit)
**Audit scope:** the standing deferred register's security item (the audit-log `WITH CHECK (TRUE)` surface, registered since P16 — 46 sprints), the user's standing mobile-nav re-check, the vitest/playwright test-suite ask, and the docs alignment (DEPLOYMENT / API guide / .env.example).
**Sandbox path:** the SIXTH recycle — the DEEPEST class since P49: the repo, the venv, node_modules, Redis AND the PG binaries + data dir were ALL taken (nothing survived). Rebuilt from nothing: the clone @`c11612cf` → `bash docs/setup_pg_z.sh` (a FRESH initdb — no §3 repair applicable, the P63 both-sides guard verified green on the fresh extraction) → the roles/databases + the schema load into BOTH DBs (30 domain tables + 47 NUMERIC(19,4) columns, exact) → Redis 8.0.2 rootless → the venv (`python3 -m venv` + `pip install -e ".[dev]"`) → `npm ci` → `npx playwright install chromium` (1208) → the daemonised :8000/:8001-as-ledgersg_app/:3000 stack → the §9 bootstrap → `make substrate-reset` RESET OK (canonical 12/0/1417.00).

**Baseline reproduced before any change (every P63 number exact):** backend **1199P/0F/5S** (bare `pytest` — the P62 addopts guard holding) · the p62 probe **5/5** · the p63 probe **4/4** · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** · ruff production 0 · ruff tests E501 0 · vitest **786/786 (94 files)** + `test:coverage` exit 0 at the ratchet · tsc 0 · eslint 0 · `build:server` green + **prod-CSP 5/5** · **e2e:full 53/53** · the no-backend CI shape **15P/38S** with both backends stopped · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** · `make substrate-reset` RESET OK (12/0/1417.00).

---

## 1. The findings (all validated against the codebase this session)

### P64-M1 (High — the headline): the audit-log INSERT `WITH CHECK (TRUE)` forgery surface — **proven live this session**

`database_schema.sql` line 3692–3693:

```sql
CREATE POLICY rls_insert_event_log ON audit.event_log
    FOR INSERT WITH CHECK (TRUE);  -- the SECURITY DEFINER trigger writes rows
```

The runtime role `ledgersg_app` (non-superuser, no BYPASSRLS — subject to every policy on `audit.event_log`, which carries RLS **FORCE**) can INSERT **any** row directly: any `org_id`, any action in the CHECK vocabulary, any entity attribution. **Executed live this session (the RED proof, 21:15):** connected as `ledgersg_app`, inserted a forged row (`org_id=11111111-…`, `action=CREATE`, `entity core.app_user`) straight into `audit.event_log` — row id 322 landed, verified by SELECT as the superuser, then deleted. The audit trail — the IRAS-compliance surface the schema's own §9 header calls "Immutable Event Log" — is fabricatable by the application role for ANY organisation. Registered since P16, carried 46 sprints ("needs the scoped INSERT policy + the SECURITY DEFINER-only write"), never executed-live until now.

**The second face of the same finding (also proven live):** the ORM's `INSERT … RETURNING id` (Django's PK fetch on PostgreSQL) means the **pre-org LOGIN/LOGOUT row can never land in production** — the RETURNING read must pass the SELECT policy (`org_id = core.current_org_id()` → NULL for the no-context auth flow → rejected), the emission's own try/except swallows the rejection, and the row silently never lands under `ledgersg_app` (executed live: NULL-org `INSERT … RETURNING` → `ERROR: new row violates row-level security policy`; the same INSERT **without** RETURNING lands). The P11/M-8 "pre-org logins" shape only ever landed in the test suite — which runs as the superuser, RLS off. The suite never saw it.

**The fix (both layers, coordinated):**

1. **The scoped policies** (the schema, v1.2.3) — BOTH sides, because the ORM's RETURNING read is governed by the SELECT policy:
   - INSERT: `WITH CHECK ((org_id IS NULL AND core.current_org_id() IS NULL) OR org_id = core.current_org_id())`
   - SELECT: `USING ((org_id = core.current_org_id()) OR (org_id IS NULL AND core.current_org_id() IS NULL))` — the NULL branch lets the ORM's own RETURNING read (the only reader — **no API endpoint reads audit.event_log**, verified: the emission writes and the trigger are the sole consumers) see the pre-org rows a no-context session writes. The banking services' 9 ORM sites all run inside the middleware's org-scoped transaction — verified: every site passes the request's `org_id` — so their INSERT and RETURNING both pass the org-scoped branches; the SECURITY DEFINER trigger (`audit.log_change()`, owned by the schema-loading SUPERUSER `ledgersg`) bypasses RLS entirely — unaffected.

2. **The auth-emission context fix** (the ONE legitimate no-context writer): `_emit_auth_audit` in `apps/core/views/auth.py` (LOGIN line 134 / LOGOUT line 219) writes the user's default-org row **without** setting `app.current_org_id` — under the scoped policy that row would be silently rejected (the emission's own try/except masks it — the audit trail would silently lose every LOGIN row with an org). The fix: when the membership exists, SET LOCAL the org context (the middleware's own proven pattern) inside a transaction around the create; restore the empty context after. The pre-org shape (no membership) needs no context — already passes.

3. **The idempotent §18 block** for existing databases (the §15c/§16/§17 precedent — `DROP POLICY IF EXISTS` + `CREATE POLICY`), the version bump v1.2.2 → v1.2.3 (header, changelog, end-banner), applied to BOTH databases, and §13's migration mapping gains the `v1.2.2 → apply §18 (the scoped audit INSERT policy, v1.2.3)` line.

4. **The standing gate (CI-wired the day it is born — the P63 lesson applied):** a pytest gate `tests/security/test_audit_log_insert_policy_p64.py`:
   - the policy SHAPE via `pg_policies` (RED pre-fix: `with_check = true`);
   - the BEHAVIOR as `ledgersg_app` (the documented precedent — `test_rls_transaction_isolation.py` / `test_concurrency_contracts_p17.py` already connect as `ledgersg_app`/`CHANGE_ME_IN_PRODUCTION`): the forged foreign-org row REJECTED (RED pre-fix: it SUCCEEDS), the NULL-org no-context row ACCEPTED through the ORM shape (INSERT + RETURNING — RED pre-fix on BOTH faces: the forgery-open tree takes the insert, the RETURNING still dies on the SELECT policy), the context-scoped row ACCEPTED, the context-mismatch row REJECTED — all inside rolled-back transactions (no residue);
   - the EMISSION: `_emit_auth_audit` still lands its row for a default-org user AND a pre-org user (the helper fix's regression gate).
   CI runs it with the rest of the suite (the schema init creates `ledgersg_app`; the P63 class — a gate that gates nothing — does not recur).

**The proofs (TDD):** RED — the live forged INSERT this session (id 322) + the new pytest gate RED on the base tree (the forged-insert assertion FAILS because the insert SUCCEEDS; the shape assertion fails on `true`). GREEN — the gate 4/4 on the remediated tree, the live forged INSERT now REJECTED as `ledgersg_app`, the rls_smoke **13/13** re-run as `ledgersg_app` on :8001 (the register→org→…→F5 path still writes its audit rows), a live LOGIN on :8001 whose LOGIN row lands with the org (the emission fix proven under the app role), and the full backend suite re-run green.

**The honest residual (registered):** NULL-org rows with no tenant context remain insertable by the app role (indistinguishable at the DB layer from the legitimate pre-org LOGIN shape). The FULL closure (the SECURITY DEFINER-only writer for every emission site) stays registered — the residual is the org-attribution forgery (the harmful shape) closed, the noise shape bounded to NULL-org rows only.

### P64-M2 (Low): the vitest coverage ratchet sat below the measured floor — the honest bump

`apps/web/vitest.config.ts` whole-suite ratchet: 73/62/70/73 (statements/functions/branches/lines) pinned at P28's measured floor. This session's measured floor: **74.22 / 63.57 / 71.99 / 74.87** (`npm run test:coverage`, exit 0 — ~1pt of unrecorded improvement). The config's own comment: "bump these numbers as coverage improves, never lower them." The bump: whole-suite **74/63/71/74** (floor(measured) — the P28-convention). The per-glob tiers stay at their pins this sprint (their measured mapping needs the json report's per-file aggregation — registered for the next config pass, not worth the risk in a sprint whose center of mass is the schema fix).

**The user's test-suite ask, validated (not a gap — the truthful answer):** the vitest suite (`vitest.config.ts` — the coverage ratchet, the per-glob tiers, 786 tests / 94 files) and the Playwright suite (`playwright.config.ts` — the serial live contract, the no-backend green-by-default subset, the locale/timezone pin) BOTH exist, are wired into CI (`frontend-tests`: tsc → eslint → `test:coverage` → `build:server`; `e2e-tests`: the 15 always-green no-backend specs + the 4 mobile-nav-ci compiled-contract specs), and re-ran green this session. The deliverable for that ask is this honest ratchet bump + the validation recorded in the plan/report — no config needs creating.

### P64-M3 (Low): DEPLOYMENT.md — the step-by-step is buried under 445 lines of revision preamble

The guide's §0–§15 content is the verified path (walked END-TO-END this session on the sixth-recycle fresh host — every documented count reproduced exactly), but a reader meets a 445-line revision-history wall BEFORE "Step-by-step overview". The restructure: title → the one-paragraph "what you are deploying" → the §0 one-page production path → the step-by-step overview table → §1–§15 (unchanged in substance, updated where this session's walk found a delta) → the accumulated revision preamble moves to a "Revision history" appendix at the END (nothing deleted — the history survives verbatim, the guide leads). Plus: the §13 mapping gains the §18 line (M1), the §4 verify block gains the policy-shape check, and the revision header records the P64 fresh-host walk.

### P64-M4 (Low): API_CLI_Usage_Guide.md — the live re-validation + the P64 addendum

No API-surface change in P64 (the audit policy is DB-layer; the emission fix is behavior-preserving — the API contract unchanged). The addendum documents exactly that, plus the live spot-checks re-run this session (the health endpoint, the auth register/login shape, the documents list envelope) against the fresh stack.

### P64-M5 (Low): the .env.example zero-drift sweep — re-verified, the P64 entry

Re-verified live this session: the backend's 18-key set matches `config/settings/*.py`'s reads exactly (16 decouple + the CORS multi-line + the framework's DJANGO_SETTINGS_MODULE); the web's 2 live variables match the five documented reader sites; the root index documents both. The P64 re-verification entry joins the root `.env.example`'s log (the P51+ convention), recording that the P64 surfaces (the §18 policy, the emission helper, the pytest gate) add no new environment variable.

### The standing concerns (validated, no action needed this sprint)

- **Mobile-nav (the user's standing concern): working as expected, NO TailwindCSS v4 bug** — re-proven live this session (the 17/17 standalone audit including the `[v4] space-y explicit-margin trap check`, the translate probe PASS with 7 mid-flight samples + `transitionProperty: transform, translate, visibility`, the e2e:full 53/53 including the P23/FE-M1 compiled-contract spec, the CI-shape 15P/38S including the 4 mobile-nav-ci specs). The v4 trap register (5 traps, `docs/Tailwind-V4-Validation-Report.md`) stays closed.
- INFO-48-1 (the persisted-recognition-state schema question) + INFO-48-2 (the currency-allocation model) — the migration-weight product decisions, carried again.

## 2. What this plan deliberately does NOT do

- **No new API endpoints, no serializer changes, no frontend source changes.**
- **No model changes** (the policy is pure DDL — no column touched; the conformance gate's scope is column shapes).
- **No CI workflow changes** (the new pytest gate rides the existing backend-tests pytest step — the P63 wiring covers it; the p63 probe's S-scenarios stay green untouched).
- **No per-glob coverage-tier bumps** (registered; whole-suite only this sprint).
- **No database reloads** — the §18 block applies in-place to both databases (the §16/§17 idempotent-block precedent).

## 3. The TDD contract per task

- **T1 (M1):** RED = the new pytest gate on the base tree (the shape check reads `true`; the behavior check's forged insert SUCCEEDS and the assertion FAILS) + this session's live forged row (id 322, already executed + cleaned). GREEN = the gate 4/4 on the remediated tree; the live forged INSERT rejected as `ledgersg_app`; the NULL-org + context-scoped inserts accepted; the rls_smoke 13/13 re-run as `ledgersg_app`; a live LOGIN on :8001 lands its audit row with the org; the full backend suite 1199P/0F/5S + the P11 audit-emission tests still green.
- **T2 (M2):** RED = the documented headroom (measured 74.22/71.99/63.57/74.87 vs the pin 73/70/62/73 — the bump convention unapplied since P28). GREEN = `npm run test:coverage` exit 0 at the new floor 74/63/71/74, and the suite count unchanged (786/786).
- **T3 (M3):** the restructure validated by re-reading the file top-to-bottom (the steps reachable within one page; the history preserved verbatim at the end; §13/§4 updated) + every documented count still true.
- **T4/T5:** the addendum/entry validated against the live stack (the API spot-checks executed; the env sweep re-executed).
- **The gate (post-change):** the full matrix re-measured on the remediated tree (§4 below).

## 4. The gate (post-change, the full matrix)

pytest **1199P/0F/5S + the NEW audit-policy gate (+N, first count at execution)** · the p62 probe **5/5** · the p63 probe **4/4** · `make lint-mechanical` 0 · `make lint-scripts` 0 (the §18 SQL and the helper join no gated class) · `make lint-mypy` **859/859** · ruff production 0 · ruff tests E501 0 · vitest **786/786 (94 files)** + `test:coverage` green at the RAISED ratchet (74/63/71/74) · tsc 0 · eslint 0 · `build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15P/38S** with both backends stopped · rls_smoke **13/13 as `ledgersg_app`** (the remediated-tree re-run) · the live LOGIN-on-:8001 audit-row proof · **mobile-nav 17/17 + the translate probe PASS** · `make substrate-reset` RESET OK (12/0/1417.00) · the screenshots (464-471) DOM-truth asserted + pixel-verified · the `.env.example` zero-drift sweep (backend 18 keys; web 2 live variables; the P64 entry logged).

## 5. The deliverables

The plan (this file) · the P64 report · the session-148 log · the worklog entry · the §18 policy block + the v1.2.3 schema bump · the emission-helper fix · the pytest standing gate · the vitest ratchet bump · the DEPLOYMENT restructure + the §13/§4 updates · the API-guide addendum · the corpus truth pass (README/CLAUDE/AGENTS/SKILL/PAD) · the `.env.example` P64 entry · the screenshots 464-471 · the commits + the SSH-wrapper push to main (`--remote git@github.com:nordeim/ledgersg.git`).
