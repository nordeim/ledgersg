# LedgerSG — Remediation Report P64: The Audit-Log INSERT Forgery Surface (Proven Live) + The Honest Coverage Ratchet

**Date executed:** 2026-12-01 (session 148) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-12-01_P64.md` · **Base:** `c11612cf` (the user's session-log commit over the P63 pushes)
**Sandbox path:** the SIXTH recycle — the DEEPEST class since P49 (the repo, the venv, node_modules, Redis AND the PG binaries + data dir were all taken; the §1–§11 fresh-install path ran end-to-end from nothing, every P63 baseline number reproduced exactly BEFORE any change).

---

## 1. The executed fixes (all TDD, RED-first)

### P64-M1 (High — the headline): the audit-log INSERT `WITH CHECK (TRUE)` forgery surface — closed after 46 sprints on the register, proven live for the first time

**The finding, both faces executed live this session:**
- **The forgery:** as `ledgersg_app` (the runtime role, bound by audit.event_log's FORCE RLS), a forged foreign-org row (`org_id=11111111-…`, `action=CREATE`, entity `core.app_user`) was INSERTED straight into `audit.event_log` under the v1.2.2 policy — row id 322 landed, was verified by SELECT, then was cleaned. The runtime role could fabricate audit history attributed to ANY org.
- **The second face:** the ORM's `INSERT … RETURNING id` (Django's PK fetch on PostgreSQL) is governed by the SELECT policy — so the pre-org LOGIN/LOGOUT row (P11/M-8: `org_id` NULL, no tenant context) never landed in production under the app role: the emission's try/except silently swallowed the rejection (executed live: NULL-org `INSERT … RETURNING` → `ERROR: new row violates row-level security policy`; the same INSERT **without** RETURNING lands). The test suite never saw it — it runs as the superuser, RLS off.

**The fix (both layers, coordinated):**
- **The schema v1.2.3 §18 block:** the INSERT policy becomes `WITH CHECK ((org_id IS NULL AND core.current_org_id() IS NULL) OR org_id = core.current_org_id())` and the SELECT policy gains the NULL branch `OR (org_id IS NULL AND core.current_org_id() IS NULL)` — the two legitimate shapes preserved (the pre-org auth row; the org-scoped emission under the tenant context — the banking services' 9 ORM sites all run inside the middleware's org-scoped transaction, verified: every site passes the request's `org_id`); foreign-org forgeries rejected. No API endpoint reads `audit.event_log` (verified — the emission writes and the SECURITY DEFINER trigger are the sole consumers; the trigger, owned by the schema-loading SUPERUSER, bypasses RLS and is unaffected). The §17 fresh-load form made byte-identical; the §18 in-place block (idempotent DROP+CREATE, the §15c/§16/§17 precedent) applied to BOTH databases; the header/changelog/end-banner bumped to v1.2.3.
- **The `_emit_auth_audit` fix** (the ONE legitimate no-context writer, `apps/core/views/auth.py`): when the user has a default org, SET LOCAL the org context around the LOGIN/LOGOUT insert (the middleware's own proven pattern) and restore the empty context after; the pre-org shape (no membership) passes the policies' NULL branches as-is.

**The standing gate (CI-wired the day it is born — the P63 lesson applied):** `tests/security/test_audit_log_insert_policy_p64.py` — 7 scenarios: the policy SHAPE via `pg_policies` (RED pre-fix: `with_check = true`); the BEHAVIOR as `ledgersg_app` (the documented connection precedent): the forged foreign-org row REJECTED, the NULL-org no-context row ACCEPTED through the ORM shape (INSERT + RETURNING — RED pre-fix on BOTH faces), the context-scoped row ACCEPTED, the context-mismatch row REJECTED; the EMISSION: a real login lands its row for BOTH the default-org user and the pre-org user. **RED 4/7 on the base tree → GREEN 7/7 on the remediated tree.** CI runs it with the rest of the backend-tests suite (the schema init creates `ledgersg_app`; the P59/P63 "gate that gates nothing" class does not recur). The version gate (`test_schema_gates_p18.py`) moved its pin v1.2.2 → v1.2.3, split into three assertions with the old two preserved.

**The live proofs (all executed):** the forged INSERT now REJECTED as `ledgersg_app`; the NULL-org `INSERT … RETURNING` now lands; a live LOGIN on the :8001 app-role instance lands its LOGIN row WITH the org (row id 350 — the production-shaped emission path, proven under the scoped policies); `rls_smoke` **13/13** re-run as `ledgersg_app`; the full suite **1207P/0F/5S**.

### P64-M2: the vitest whole-suite coverage ratchet — the honest bump

The config's own convention ("bump these numbers as coverage improves, never lower them") was unapplied since P28: the pin sat at 73/62/70/73 while the session-measured floor was 74.22/63.57/71.99/74.87. **The bump:** whole-suite 73/62/70/73 → **74/63/71/74** (floor(measured), the P28 convention); `npm run test:coverage` exits 0 at the new floor; the suite count unchanged (786/786, 94 files). The per-glob tiers stay at their pins this sprint (the text-reporter rows do not map 1:1 to the threshold engine's globs — the json-based aggregation is the registered follow-up). **The user's vitest/playwright test-suite ask, validated:** both suites exist, are mature (`vitest.config.ts`: the coverage ratchet + the per-glob tiers; `playwright.config.ts`: the serial live contract, the no-backend green-by-default subset, the locale/timezone pin), and are wired into CI (frontend-tests: tsc → eslint → `test:coverage` → `build:server`; e2e-tests: the 15 always-green no-backend specs + the 4 mobile-nav-ci compiled-contract specs) — no gap existed; the ratchet bump is this sprint's honest config-file change.

### P64-M3: DEPLOYMENT restructured — the step-by-step guide now leads

The 437-line revision-history preamble that sat between the intro and "Step-by-step overview" moved **verbatim** to the new §16 "Revision history" appendix at the end (nothing deleted; new revision notes prepend there going forward). The guide (the §0 one-page production path + the §1–§15 steps) now leads the document. Content updates: §4 gains the v1.2.3 policy-shape verification query + the §18 in-place block for existing v1.2.2 databases; §7's expected count 1199 → 1207; §12.3 gains the live login-audit-row check (the P64 proof, in the runtime-role verification block); §13's upgrade ladder gains the `v1.2.2 → apply §18 (v1.2.3)` line.

### P64-M4 + M5: the API guide re-validation + the .env.example sweep

The API guide re-validated live against the fresh stack (the health envelope, the login `{user, tokens}` shape, the organisations LIST envelope, the documents `?type=` filter, the malformed-`date_from` 400, the `not-a-uuid` 404) + the P64 addendum (no API-surface change — the one behavioral truth worth recording: LOGIN/LOGOUT audit rows now actually land in production-shaped runs). The `.env.example` zero-drift sweep re-executed live: the backend's 18-key set matches the settings' reads exactly; the web's 2 live variables match the five documented reader sites; the root index gains the P64 entry (the P64 surfaces add NO environment variable).

## 2. The P64 gate (measured on the remediated tree, every number executed)

pytest **1207P/0F/5S** (1199 baseline + 7 audit-policy gates + the version-gate split) · the p62 probe **5/5** · the p63 probe **4/4** · **the audit-policy gate 7/7** (NEW) · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** · ruff production **0** · ruff tests E501 **0** · vitest **786/786 (94 files)** + `test:coverage` green at the RAISED ratchet (74/63/71/74) · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15 passed / 38 skipped with both backends stopped** · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** (the standing concern: working as expected, NO TailwindCSS v4 bug — re-proven live twice this session) · `make substrate-reset` **RESET OK** (canonical 12 documents · 0 payments · aged 1417.00) · 8 screenshots (464-471) DOM-truth asserted + pixel-verified · the `.env.example` zero-drift sweep (backend 18 keys; web 2 live variables; the P64 entry logged).

## 3. The screenshots

8 captures on the reset canonical substrate (`docs/screenshots/464-471_*_session148.png`): the standing set — the credit-note canonical substrate, the invoices canonical set, the GST F5 computed, the aged-AR netted at 1,417.00, the trial balance, the dashboard canonical mirror, the banking truthful-empty, and the open mobile nav (375px) — each with its truth markers verified in-DOM before capture and the pixel content verified (1280×800 / 375×667, non-blank, unique md5 per file).

## 4. What P64 deliberately did not do (the carry-forward)

- **The audit-log residual:** NULL-org rows with no tenant context remain insertable by the app role (indistinguishable at the DB layer from the legitimate pre-org LOGIN shape) — the FULL closure (SECURITY DEFINER-only writers for every emission site) stays registered.
- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the migration-weight decisions, registered and carried.
- The per-glob coverage-tier bump (the json-based aggregation follow-up); the standing P21–P63 carry-forward register otherwise unchanged.

## 5. Confidence labels

- The forgery surface and its closure: **proven by execution** (the forged row landed pre-fix as id 322; the same insert REJECTED post-fix; the NULL-org RETURNING shape failed pre-fix and lands post-fix — all as `ledgersg_app` on the live database).
- The emission fix in the production shape: **proven by execution** (the live login on the :8001 app-role instance lands its LOGIN row with the org — row id 350).
- The standing gate's CI-green claim: **reasoned with direct evidence** — the gate is a pytest file in the suite the backend-tests job already runs (the exact mechanism the P62/P63 wiring probes pin); it executed green locally in the exact suite invocation CI uses (`pytest --reuse-db --no-migrations`), and CI's schema init creates `ledgersg_app` (the §4 load) with the documented dev password the gate reads — the same precedent `test_rls_transaction_isolation.py` and `test_concurrency_contracts_p17.py` already rely on.
- The mobile-nav verdict: **proven live** (17/17 + translate PASS, twice — the baseline and the remediated tree).
- The coverage ratchet: **proven by execution** (`test:coverage` exit 0 at the raised floor; the measured numbers in the run log).
