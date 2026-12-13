I'll start by setting up my workspace and understanding this large task. Let me create a TODO plan first, then begin.
Repo cloned successfully. Now let me review the core documentation files.
The repo has existing `docker/` folder and screenshots. The core docs are huge (README ~491KB, CLAUDE.md ~223KB). Let me dispatch parallel exploration agents to digest the massive documentation while I explore the codebase structure directly.
Excellent — I now have deep understanding of the project. Let me mark progress and start environment setup. First, reading the setup scripts.
I have the full setup picture. Let me check the current sandbox state and start environment setup.
Sandbox has Python 3.12 and Node 24 but no PG/Redis/services — full setup needed. Launching all setup legs in parallel as background jobs with done-markers (per the repo skill's P98 pattern):
While the environment legs install, let me audit the codebase. First the Tailwind v4 validation report and mobile nav components:
This is the key document — the Tailwind v4 trap log documents the mobile nav issue history. Let me now examine the mobile nav implementation directly:
The shell.tsx already implements the P23/FE-M1 Tailwind v4 fix (`transition-[transform,translate,visibility]`). Let me check setup progress and audit the backend audit findings:
PostgreSQL is ready. Let me set up roles, databases, and load the schema now:
Census verified: 42 objects / 141 policies. Applying app-role grants and statutory REVOKEs per the P199 doctrine:
Databases ready. While other legs install, let me audit the key findings from the reports against the actual code. Starting with `return_service.py`:
Confirmed R8-M2 (payment_date discarded). Checking R8-H3 (MFA policy RLS) and R9-M1 (journal serializers):
Venv and web done. Redis still building. Setting up .env files while waiting:
All environment legs complete (PG, Redis PONG, venv, web). Starting backend dev server and framework migrate:
Backend healthy, login 401 as expected on fresh DB. Bootstrapping demo substrate and starting web server:
Both dev servers up. Running the baseline test matrix in background (pytest first):
While pytest runs, let me validate the remaining audit findings:
Mobile nav specs verified (17 tests). Let me review the P205 remediation plan structure to mirror its format for my plan:
While pytest continues, let me review the Docker configs I need to improve (apps/backend + docker/):
Baseline shows 28 failures in the RLS family (the `ledgersg_app` role tests). Let me diagnose:
Password fixed (the schema §15 psql-variable `app_password` wasn't set on plain `-f` load). Re-running the failed family:
While the full baseline re-runs, let me examine the IGDS blessing test that Leg A must replace:
Found the repr leak. Let me check baseline progress and then write the remediation plan:
Full pytest baseline: **3594/3594 passed** — matches the documented P205 matrix exactly. Launching vitest baseline and writing the remediation plan:
Plan saved. Now executing with TDD — Leg A first. Let me check the vitest baseline and the existing test structure:
Writing Leg A RED tests:
RED measured (2F/3P). Applying the GREEN fix — replacing the escape hatch with the typed refusal:
Now replacing the blessing test with the refusal row in the P201 test file:
Leg A GREEN (9/9). Now Leg B — payment evidence pair. Checking the existing p149 test:
Writing Leg B RED tests:
RED measured (4F). Checking the `paid_at` field type before the fix:
Applying Leg B GREEN — persisting the declared payment date:
Now the detail serializer fix:
Timezone round-trip issue. Checking the settings:
The DB connection returns UTC instants — the test must assert the LOCAL date (the org-timezone convention the audit names). Fixing the test:
Two fixes needed — import dj_tz, and declare the `payment` SerializerMethodField:
Now declare the `payment` SerializerMethodField on the detail serializer:
Two test refinements — the DB-trigger clock skew and the documented "quiet triple" shape:
Leg B GREEN (17/17). Now Leg C — checking the overlap trigger's exception class:
Writing Leg C RED tests:
RED measured (1F/2P). Applying the GREEN fix — narrowing the swallow:
Leg C GREEN (3/3). Now Leg D — journal source_type guard. Checking the view:
RED measured (2F/1P). Applying the serializer fix:
Leg D GREEN (20/20). Now Leg E — UEN blank normalisation:
RED measured (1F/2P). Applying the fix:
Leg E GREEN. Adding the same normalisation to the update path:
Now Leg F — the rider pair. Writing RED tests:
RED confirmed for the route string. Applying both rider fixes:
Now the repr leak fix:
All six legs GREEN. Running the full backend matrix to catch any cross-family breakage:
The schema column is nullable but the model mirror isn't — aligning the model mirror:
Mypy product ratchet OK. Running the tests ratchet while pytest finishes:
My new tests added 9 untyped rows to the mypy tests pin. Annotating them:
Both mypy ratchets green — the 3441 pin HOLDS. Checking the full pytest run:
The p19 test reveals the exact-duplicate race surfaces via the TRIGGER (23514), not the UNIQUE. Refining the catch — exact-window F5 siblings stay the idempotent skip:
Now the p99 module — the other failing test that blessed the escape hatch:
Updating the p99 test — the box19/21 filing needs an IGDS-approved org (the honest statutory context) plus a refusal row:
All families green (31/31). Launching the full post-change matrix again:
While pytest runs, checking the vitest baseline result and running the web gates:
Web baseline verified (1312/1312, tsc 0, eslint clean). Running the mobile-nav e2e suite — the user's particular concern:
The backend-gated mobile-nav spec failed — checking the creds/env requirements:
The canonical invocation is `npm run test:e2e:full` (the runner mints per-run creds). Per the repo's §0.9 doctrine (never run probes while suites run), I'll wait for pytest first:
Lint gate clean. Now running the canonical e2e:full suite via the repo's own runner:
While e2e runs (~6-9 min), verifying `.env.example` zero-drift:
`.env.example` verified zero-drift. Now checking the corpus bump mechanism:
While e2e runs, updating the API guide. Finding the relevant sections:
Updating the API guide — header version first:
API guide updated. Checking e2e progress:
While e2e continues, writing the CHANGELOG entry:
While e2e runs, let me verify the exact test counts for the corpus bump:
Counts confirmed: pytest 3615 = 3594 + 21 (badge 5013). Writing the corpus bump script:
While e2e finishes, updating DEPLOYMENT.md:
e2e at 58/86, zero failures. Running the corpus bump:
All surfaces bumped. Now updating the document heads (AGENTS/CLAUDE/PAD version headers):
Updating the sandbox SKILL with the §15 password lesson:
**e2e:full 86/86 PASSED** — including mobile-nav 17/17 (the standing Tailwind v4 verdict re-proven). Launching the final full pytest and capturing screenshots in parallel:
All 9 screenshots captured. Verifying they're valid (non-blank):
The mobile nav drawer is verified open and visually distinct. Now checking the backend Docker four-piece for count pins needing the P206 update:
While the final pytest runs, updating the docker/ family docs with the P206 addendum:
Updating worklog.md with the session 413 entry:
Corpus gate green. Launching the definitive final full pytest and running the docker four-piece gates in parallel:
Docker gates 36/36 green. Reviewing `check_docker_health.py` for any needed P206 alignment:
While final pytest runs, checking the complete change set:
Verifying DEPLOYMENT.md §4 documents the schema-load password caveat (the fresh-host trap I hit):
DEPLOYMENT §4b already documents the trap — updating its test-count signature (22→28 rows, the family grew):
**DEFINITIVE FINAL MATRIX: pytest 3615/3615 — ZERO failures.** All gates green. Now preparing the git commit and push via the SSH wrapper:
Now committing all changes to main:
Commit `24b179ad` created. Now pushing via the SSH wrapper:
No ssh binary or paramiko. Checking the shim instructions (Appendix A):
paramiko installed. Creating the ssh shim outside the repo:
Dry-run verified (fast-forward `b86e5ca3..24b179ad`). Executing the real push:
The P206 wave is complete and pushed to `main` at commit `24b179ad` (remote ref verified via the SSH wrapper; key shredded after use).

## Session 413 / P206 — what was done

**Environment (fresh sandbox, rebuilt per the repo's own skill):** rootless PostgreSQL 17 via `docs/setup_pg_z.sh` + both DBs + schema (census 42 objects / 141 policies verified on both), Redis 7.2.5 from source, the backend venv, web node_modules + chromium-1208, both dev servers, demo substrate. One live lesson captured into the docs: a plain `psql -f` schema load leaves `ledgersg_app` passwordless → the first baseline's exact-28-RLS-failure signature, now documented with its one-line remedy.

**Audit validation:** all four 2026-12-13 reports were read in full and cross-checked against the codebase (the §0a ledger in the plan). The dev/demo-tunnel findings were ignored per your instruction; the code-level findings were triaged.

**Remediation executed TDD-first** (every RED measured before its fix) — [REMEDIATION_PLAN_2026-12-14_P206.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-14_P206.md):
- **IGDS file-seam refusal** — the three-audit-corroborated leak: a non-IGDS org can no longer file IGDS-only Boxes 19/21 into its immutable receipt; the typed `igds_section_requires_approval` error the docs always claimed now actually exists; blessing tests replaced with refusal tests.
- **Payment evidence pair** — `payment_date` is now persisted (was discarded for `now()`); the return DETAIL read now carries the `payment` block.
- **Period-creation swallow narrowed** — constraint refusals surface typed instead of a silent `201 Created 0 periods`.
- **Journal create surface is MANUAL-only** (source_type forge closed); **blank UEN stores NULL** (second UEN-less org registers); two rider fixes (the real `request-f7` route; no Python-repr in error text).

**Mobile nav / Tailwind v4 (your particular ask):** verified working — the 17-test mobile-nav family ran green inside the canonical `e2e:full`, the P23/FE-M1 `translate` fix is intact in `shell.tsx`, and screenshots 2319/2320 show the drawer closed and open at 375px. **No TailwindCSS v4 bug at this tree** — the standing verdict re-proven.

**Final matrix:** pytest **3615/3615** (+21) · vitest **1312/1312** · e2e **86/86** · ruff ×2 0 · mypy 0/0 + tests pin 3441 held · tsc/eslint 0 · `.env.example` zero-drift verified · corpus badge 4,→**5,013**. vitest/playwright configs verified intact and canonical. Backend Docker four-piece gates green (census pins hold — no schema rung). All ten status surfaces bumped, docs batch landed (CHANGELOG 3.99.39, API guide 3.99.13, DEPLOYMENT, poster, sandbox SKILL, docker/ addenda, worklog), and 9 screenshots saved under `docs/screenshots/`.

The forward register (P207 candidates — the MFA RLS resolver, `igds_approved` write surface, four-eyes filing seam, envelope unification, etc.) is registered in the plan's §2. Suggested next step: point the next session at R8-H3 (the org-policy MFA RLS fail-open) — it's the highest-severity remaining finding and needs its own schema-rung wave.
