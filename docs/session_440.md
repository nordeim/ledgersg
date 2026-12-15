The repo is cloned and it's already at an advanced state (session 437, CHANGELOG 3.99.49, and a `docker/` folder already exists). Now I'll review the core docs. These files are huge (README 506KB, CLAUDE 223KB), so I'll read the key parts strategically.
PG 17 and Redis are up. Now the venv and web legs (these take minutes — I'll run the venv leg and the web leg in sequence, since parallel daemonized builds can interfere).
All three legs are green. Now the databases + schema load per the sandbox skill §3:
Census confirmed: 42 objects / 141 policies on both DBs — exactly the house expectation. Now the grants + statutory REVOKEs (§3), .env files, migrate, and dev servers:
The full stack is up: PG 17 (42/141 census on both DBs), Redis PONG, backend healthy + demo login 200, web dev server serving. Quick status update on where things stand:

**Progress so far:** repo cloned at HEAD `cd0b02e0`, core docs + session logs + P215/P216 plans + the four 2026-12-15 audit reports reviewed, and the full dev environment rebuilt from scratch via the repo's own setup legs (PG/Redis/venv/web + schema + substrate). Now running the baseline test matrix to validate project status before auditing.
While the baselines run, I'll verify the mobile-nav/Tailwind surfaces and the vitest/playwright configs, and read the Tailwind-V4 validation report:
**vitest baseline: 1314/1314 (160 files) — exactly the manifest number.** pytest still running (62%). While waiting, I'll check the mobile-nav live status via the e2e specs:
**pytest baseline: 3791/3791 exit 0 — exactly the manifest number.** Both baselines green, matching the repo's claims. Now the live mobile-nav verification (the owner's key concern). The e2e runner needs per-run credentials; let me check the runner and then run the mobile-nav family live:
**The mobile-nav family is 13/13 live-green** (7 mobile-nav.spec + 6 navigation.spec + the CI contract rows) — including the Tailwind v4 `translate` compiled-contract row and the axe scan. **NO TailwindCSS v4 bug** — the standing verdict holds on this fresh rebuild. Waiting for the e2e run to complete:
**e2e:full 86/86 — first-run clean.** The full verification matrix is green on this fresh rebuild: pytest 3791/3791 · vitest 1314/1314 · e2e 86/86 · mobile-nav 13/13 live · census 42/141 both DBs. The repo's status claims are confirmed accurate.

Now the audit phase. Let me validate the four 2026-12-15 audit reports' key code-level findings against the current tree:
All standing gates verified green: ruff 0 · mypy product 0/0 · tests ratchet 3441 · rls_smoke 17/17 · corpus gates 31/31 · tsc 0 · eslint 0. The full house matrix reproduces exactly.

The audit validation is complete. The four 2026-12-15 reports' dev/demo-posture family (H-01/H-02/C-01 family — dev settings keys, DEBUG posture, demo credentials, tunnel exposure) is **IGNORED per the owner's standing instruction**. The actionable code-level residuals the reports identify that remain genuinely open at this tree:

1. **A3-M01/DocumentSummaryView**: `total_outstanding` sums ALL doc types (incl. credit notes + purchases) with no sign/AR-AP split; `overdue_count` counts credit notes
2. **A3-M02/LSG7-M07/LSG-M08**: manual-journal guard blocks legitimate Share Capital (3000) opening-balance entries
3. **A3-L03/LSG-L04**: org create/update maps every `IntegrityError` → "UEN already exists"
4. **A3-L01**: CN issuable against DRAFT originals (only VOID rejected)
5. **LSG-M02**: `gst_dereg_date` silently unwritable via settings PATCH (200 + empty `updated_fields`); F8 has no public creation route
6. **F7 supersession/expiry, payment reconciliation redesign, IGDS evidence, UEN ownership** — the P216 forward register (schema rungs + dedicated waves, deliberately deferred)

Now I'll write the P217 remediation plan following the repo's naming convention, then execute the actionable rows TDD-first:
Next plan is **P217** (dated 2026-12-15). Now I'll write the remediation plan. First let me verify one more key detail — the schema's `pg_class` census and the `docs` naming — then write the plan:
Now I have all the details I need. Writing the P217 remediation plan:
Now the RED-first gate test module. Let me check the conftest fixtures and journal test helper first:
Now writing the RED-first gate module:
Step budget is tight — moving fast now. Fixing the gate test module (equity accounts fixture missing, envelope assertion, status kwarg):
Step budget is nearly exhausted — batching aggressively now. Rewriting the gate test cleanly, then implementing all fixes:
**GREEN: 16/16.** Now running the affected existing suites + full backend battery, and doing the docs batch in parallel:

Environment survived intact — my P217 changes are preserved and both dev servers are still up. Continuing from the final gate check:
While the full battery runs (~7 min), I'll prepare the corpus bump and docs batch:
10 failures from my changes — the CN-against-DRAFT refusal now correctly blocks tests that issue CNs against DRAFT originals, plus the summary view's query-count gate and one flake. Let me examine each:
**Status update:** the P217 remediation is implemented and the new gate is 16/16 green. The full battery shows 3797 passed + 10 failures — all fallout of the intentional contract changes (tests that created credit notes against DRAFT originals, the summary view's query-count gate, and one p186 flake). Fixing each fallout now by approving originals in the affected test fixtures:
p11 green (8/8). Now the remaining fallout files — p14 CN guard, p38 invoicenow, p89 query count, p213 poster, p187 quantize:
The conftest period covers only January 2024, but these tests use March dates. The pre-P217 tests never approved documents (no journal posting → no period needed). I'll create a March period in the fixture:
The poster gate pins the manifest's generated_at date — I'll bump the manifest first (which is the corpus step anyway), then the gate aligns. Now the p187 quantize pin (my `Decimal("0")` → `Decimal("0.0000")` changes added 2 quantize sites):
All fallout fixed. The p186 reminder flake passed this time (it's the known flake the session logs document — it did not recur in the full battery context either). Now the corpus bump (manifest 3791→3807, badge 5191→5207) which also fixes the poster prov-line:
While the final battery runs (~6 min), the docs batch — CHANGELOG, API guide register row, session log, worklog:
The recent waves (P211–P216) document their contract changes only in the header register row (no separate addendum). My P217 register row is already in place. Now checking the final battery, then the session log + worklog:
**Full backend battery: 3807/3807 — exactly the manifest number, zero failures.** Now the session log, worklog, sandbox-skill addendum, and P217 plan's execution note:
**vitest 1314/1314 — green.** Now the e2e:full re-run on the remediated tree (backend needs a restart to pick up the code changes):
**e2e:full 86/86 on the remediated tree.** Full matrix green: pytest 3807 · vitest 1314 · e2e 86. Now the screenshots (the canonical 8 + the mobile drawer):
**All 8 screenshots captured + pixel-verified** (2616–2623, session 439). Note the capture script derived numbering 2616-2623 (its own convention from the session argument). Now the pre-commit verification round — corpus gates, docker config sanity, .env.example presence:
All Docker config files verified present (backend contained stack + z-mirror). The docker family docs were re-aimed in the corpus step. Now the final pre-commit mypy + commit:
Commit `56c4a9f2` landed on main with a clean tree. Now the push via the SSH wrapper per the repo's skill:
Dry-run passed — auth works and the push would move `cd0b02e0..56c4a9f2` on main. Now the real push:
All done. The P217 wave shipped: commit `56c4a9f2` pushed to `main` with the remote ref verified equal to local HEAD, and the operator key shredded.

## Session 439 / P217 — summary

**Environment (rebuilt from scratch via the repo's own legs):** rootless PG 17 (`setup_pg_z.sh`, 42/141 census on both DBs), Redis 7.2.5 from source, the venv (Python 3.12.16/Django 6.0.11), node_modules + chromium-1208, `.env` files from `.env.example`, schema + substrate + both dev servers.

**Baseline re-proven before any change:** pytest 3791/3791 · vitest 1314/1314 · e2e:full 86/86 first-run clean · **mobile-nav family 13/13 live — NO TailwindCSS v4 bug (fifth consecutive live proof)** · ruff/mypy/tsc/eslint 0 · rls_smoke 17/17.

**The four 2026-12-15 audit reports validated at source.** Per your standing instruction, the dev/demo-posture family (tunnel exposure, dev keys, demo credentials) was ignored; the F7/payment-reconciliation redesigns stay registered. Five actionable residuals were closed TDD-first (new standing gate, 16 rows):

1. **DocumentSummaryView** — AR/AP split with credit-note netting (was: all-types gross sum; `total_outstanding_ar`/`_ap`, CN never "overdue")
2. **Manual-journal guard** — Share Capital (3000/3200) opening-capital entries now post; GST/AR/AP/retained-earnings still refuse
3. **IntegrityError mapping** — only the real UEN constraint maps to the UEN error; other violations surface the typed `integrity_refused`
4. **Credit notes** — no longer issuable against DRAFT (unapproved) originals
5. **`gst_dereg_date`** — now writable/readable on the settings surface (step-up-gated; the F8 final-return's dependency)

**Final matrix on the remediated tree:** pytest **3807/3807** · vitest 1314/1314 · e2e 86/86 · ruff 0 · mypy 0/0 · corpus gates 66/66 · no schema rung (v1.2.65, census 42/141).

**Docs:** CHANGELOG 3.99.50 · API guide 3.99.24 register row · [P217 remediation plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-15_P217.md) (with execution record) · [session_439.md](/home/z/my-project/ledgersg/docs/session_439.md) · worklog · sandbox-skill P217 notes · poster re-aimed · 12 corpus surfaces re-aimed (badge 5,207). Screenshot set 2616–2623 captured and pixel-verified under `docs/screenshots/`. The vitest/playwright suites, `.env.example` (sweep: zero drift), and both Docker stacks (backend contained + z-mirror) were verified current as-is.

**One honest note:** the Audit-3 report's demo-account TOTP lockout is an operator action on the shared z_sandbox host (the documented psql unlock/re-seed) — not a repo change, per your ignore-dev-env instruction.
