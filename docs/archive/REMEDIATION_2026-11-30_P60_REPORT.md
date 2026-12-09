# LedgerSG — Remediation Report P60: The P59 Truths — The tsc Regression My Own Sprint Shipped + The Truth-Completion Sprint

**Date executed:** 2026-11-30 (session 140) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-11-30_P60.md` (committed `39b789b3`) · **Commits:** `39b789b3` (the tsc fix + the plan) → `c40791de` (the tests E501 batch + the P59 report) → `0f9d61ea` (the docs truth batch) → the final pushes (the screenshots + the logs)
**Base:** `01fae1a1` (the user's session-log commit over the P59 pushes) · **Sandbox path:** the SURVIVED-workspace path (repo, PG, venv, node_modules intact; only Redis restarted — the first session since P49 not to rebuild)

---

## 1. The executed fixes (all TDD, RED-first)

### P60-C1 (Critical — the headline): the P59 sprint shipped a tsc regression

`apps/web/src/components/layout/__tests__/shell-compiled-transition-css.test.ts` (the P59/FE-P59-M2 companion) carried:

```ts
// @ts-expect-error — tailwindcss ships no exported types for compile()
import { compile } from "tailwindcss";
```

The premise is FALSE on this tree — Tailwind 4.2.1 ships the types — so the directive was UNUSED and `npx tsc --noEmit` failed **TS2578** (proven live on the pulled tree before the fix). The P59 session ran vitest + eslint on the new file but never re-ran the tsc gate after the diff; the CI frontend job (TypeScript Strict Check) would have failed on the next push. The repo's own P16 lesson — "6 errors lived for a sprint because no CI step ran lint" — repeated at the local level: **a gate not re-run after a diff is a gate not enforced.**

Fix: delete the directive. RED: tsc exit 1 (pre-fix, this session). GREEN: tsc 0 + the companion 3/3 + eslint 0 (post-fix, this session).

### P60-T2: the P59 report written

`docs/REMEDIATION_2026-11-30_P59_REPORT.md` — the artifact the P59 session's time budget could not write. It records the sprint's five fixes with their proofs AND its own shipped regression (§2's honest asterisk): a report that hides its sprint's defect is a false report.

### P60-T3 (BE-P60-M3): the tests-tree E501 register CLOSED — 76 → 0

The registered remainder from P58/P59 (the two-tree convention: production's 37 wrapped by P59; tests' 76 deferred). Executed in two passes:

1. `ruff format --line-length 100` over the 15 files → 59 cleared (the formatter refuses to break string literals; it also re-flowed the files, which surfaced a few new near-limit lines, all under 100 after the second pass).
2. The 17 string-literal remainder hand-wrapped via `scripts/p60_wrap_e501_tests.py` (the exact pairs): the two XML fixtures get their long `xmlns:cbc` namespace attribute onto its own line (insignificant attribute whitespace — same XML semantics, and the suite's schema gates re-prove the fixtures parse and validate), the assertion messages become implicit f-string concatenation, the two signature wraps, the dict-literal wrap, the two `in str().lower()` chains hoisted to a local.

**Result: ruff E501 is 0 across the WHOLE tree** (production 37 by P59 + tests 76 by P60). Verified: pytest **1199P/0F/5S** (the XML fixtures still validate), `make lint-mechanical` 0, `make lint-mypy` **859/859**, ruff production **1** (the single registered N818).

### P60-T4: the docs truth batch (seven files)

- **README.md**: the Overall line to P0–P60; the full P59 and P60 sprint sections prepended (the honest tsc-regression story included in both).
- **CLAUDE.md / AGENTS.md**: the status lines to P60 with the live gate baseline (the counts re-measured this session, nothing inherited).
- **ledgersg_SKILL.md**: the `project_state` chain prepended with the P59/P60 headlines (the two-tier nav contract, lint-scripts, the E501 closures, the mypy 859 shrink).
- **Project_Architecture_Document.md**: the note chain gains the P59 + P60 notes.
- **.github/workflows/ci.yml**: the e2e header (the "11 specs" → the real **15**, with the P59 story), the backend banner's P59/P60 lines prepended to the count narrative, the ruff register comment (the E501/S110 closures; the single N818 remains), the version line — **YAML re-validated after the edits**.
- **docs/DEPLOYMENT.md**: the two mypy-860 references annotated with the 859 shrink (the P58 narrative is historical — true at the time — so annotated, not rewritten); the gates line gains `make lint-scripts`, the E501-0-whole-tree truth, and the 15-test no-backend e2e.
- **API_CLI_Usage_Guide.md**: the P59+P60 addendum per the convention — no API-surface change (both sprints are test-tree/tooling/docs); the one consumer-visible truth recorded: the CI e2e set now runs the mobile-nav contract on every push.

### P60-T5: the .env.example zero-drift re-verify

Backend `.env.example`: 18 keys — exactly the 13 `config()` reads in `config/settings/*.py` + the 5 documented optionals (`DJANGO_SETTINGS_MODULE`, `CORS_ALLOWED_ORIGINS`, `RATELIMIT_ENABLE`, `DEBUG_TOOLBAR`, `CELERY_ALWAYS_EAGER` — each read by base.py/production.py or documented as the toggle it is). Web `.env.example`: `NEXT_PUBLIC_API_URL` (the one key `next.config.ts`/`api-client.ts` read). No drift; both committed and unchanged this sprint (no new env vars introduced by P59/P60).

## 2. The P60 gate (measured on the remediated tree)

pytest **1199P/0F/5S** · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** · ruff production **1** (the registered N818) / tests **0 E501** · vitest **786/786** (94 files) · tsc **0** · eslint 0 · **the no-backend CI-shape run: 15 passed / 38 skipped with the backend process STOPPED** · e2e:full **53/53** · rls_smoke **13/13** · mobile-nav **17/17** + the translate probe PASS · `make substrate-reset` RESET OK (the canonical 12/0/aged 1417.00) · 8 screenshots (432-439) · the .env.example zero-drift re-verify.

## 3. The screenshots

8 captures on the reset canonical substrate (`docs/screenshots/432-439_*_session140.png`): the credit-note canonical substrate, the invoices canonical set, the GST F5 computed, the aged-AR netted, the trial balance, the dashboard canonical mirror, the banking truthful-empty, and the open mobile nav (375px) — each with its truth markers verified in-pixel before capture.

## 4. What P60 deliberately did not do (the carry-forward)

- **N818** (`LedgerSGException` → the `Error`-suffix rename, 18 usages) — the standing rename-churn deferral; ruff production's single remaining finding.
- **The scripts/ non-mechanical remainder** (E501×27, S603/S606 subprocess shapes — intentional in dev tooling, S108/S110/SIM105/F541/E702) — registered.
- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the standing schema/product decisions.
- **The audit-log RLS `WITH CHECK (TRUE)` surface** — a DDL change, registered.
- The standing P21–P59 carry-forward register otherwise unchanged.

## 5. Confidence labels

- The tsc regression: **proven by execution** (TS2578 on the pulled tree, pre-fix; exit 0 post-fix).
- The E501 closure: **proven by the ruff count** (0 across both trees) + the pytest suite (the XML fixtures' schema gates).
- The CI-shape no-backend proof: **proven by execution** (the backend-stopped run, 15P/38S).
- The docs counts: **re-measured this session** (vitest 786/94, e2e 53, mypy 859, the no-backend 15/38 — no number inherited from a prior sprint's claim).
