I'll start by setting up a comprehensive task plan, then clone the repository and proceed through each phase.
Repo cloned. This is a mature project (P90 remediation passes complete). Let me check doc sizes, then read the core docs.
I have the full session-200/201 picture: P90 is complete and pushed (`eb50bfda` HEAD). My session is the **P91 sprint** following the standing template. Now reading the governing docs.
Let me check environment state and kick off setup while continuing to read docs.
Fresh environment — full stack build needed. Let me read the sandbox runbook for the setup doctrine first.
Setup doctrine loaded. Let me update the plan and kick off the environment build.
PG 17 is up. Now kicking off the three long installs in parallel as background jobs.
While installs run, setting up roles, databases, and the SQL-First schema.
Schema loaded: **31 tables / 103 policies** in both DBs (post-P89 v1.2.5 state). Note: the runbook §0/§3 comments still say "30 tables / 99 policies" — a potential docs-truth finding for P91. Applying the app-role grants now.
npm done. Installing the matching chromium and checking the schema header + DEPLOYMENT §4 counts.
Schema file has §20 (v1.2.5) but its header box still says "Version: 1.2.4" — another docs-truth finding candidate. Now reading the Tailwind v4 report and skills catalog.
venv done. Reading the skills catalog now.
Let me locate the specific skills the user pointed to (tdd, code-review, e2e-testing-lessons, nextjs16-tailwind4, tailwind-patterns, agent-browser).
Redis almost linked. Reading AGENTS.md status block meanwhile.
While Redis links, reading the worklog head and the ssh wrapper skill.
Redis PONG. Now the .env files, Django migrate, and dev servers.
Backend up (401 expected pre-bootstrap). Starting web server and bootstrapping the canonical substrate.
Full stack up (backend 200, web 307, substrate complete). Kicking off baseline suites in parallel.
While suites run, executing the static gates.
Static gates green (tsc 0, eslint 0/0, ruff 0, mypy 596/823, env sweep zero-drift). Running mobile-nav audit + translate probe.
pytest run 1 done, but the **translate probe FAILED** — a potential real finding. Checking pytest result and reading the probe script.
pytest run 1: **1405 passed** ✓. The translate-probe FAIL was likely the mid-flight sampling racing the concurrent suite (the runbook's documented shape) — its open/escape contracts were all correct. Re-running it sequentially once vitest finishes.
vitest still running. Reading the code-review and tailwind-patterns skills meanwhile.
While vitest runs, auditing the P89 backend surfaces.
Status update: environment fully built (PG 17 + Redis + both dev servers + substrate), baseline mostly reproduced — pytest **1405 ✓**, tsc/eslint/ruff/mypy/env-sweep all green, mobile-nav **17/17**. vitest is still running; the translate probe failed once mid-flight while suites ran (documented race shape — will re-run sequentially). Continuing the audit while vitest finishes.
P89 N+1 fixes verified at the seams. Continuing audit — checking DEPLOYMENT §4's current-state schema counts, the email template, and invitation env wiring.
vitest **845/845 (101 files)** ✓. Now verifying the exact table/view/policy counts (DEPLOYMENT §4 says "30 tables + 1 view" — need precision).
Count nuance detected (31 pre-pytest vs 38+1 post-pytest on test DB). Measuring precisely to pin the truth before writing any docs fix.
The counts need a precise listing to pin truth. Listing table names on both DBs.
Truth pinned: fresh load = **30 product tables + 1 view** (§4's claim ✓), but policies are now **103** post-P89 (§17b +4). Checking DEPLOYMENT §4's policy claims and the runbook's stale "99".
**Finding confirmed**: DEPLOYMENT §4's prose says the count is **31** post-P89, but its own verify comment still says `# 30` — an internal contradiction. Also checking §15b/§15c table placement (§4 claims they live in `public`).
Framework tables live in `public` per the schema file (§4's claim ✓ — runtime-created copies in `core` are a separate mechanism). My audit findings so far are docs-truth items (F-A: DEPLOYMENT §4 `# 30` comment vs prose "31"; F-B/C: runbook "30/99" vs live 31/103; F-D: schema header "1.2.4" vs v1.2.5). Now re-running the translate probe sequentially, then the e2e baseline.
Translate probe **PASS** on sequential re-run (mid-flight 7) — the earlier fail was the documented suite-race, not a product bug. Mobile nav confirmed clean: **17/17 + translate — 28th consecutive sprint, no TailwindCSS v4 bug**. Starting the e2e baseline.
Wrong config path — re-running the e2e baseline properly from apps/web with the repo's own script.
While e2e runs, auditing the frontend surfaces — the mobile nav component first.
Manifest and badge consistent. Auditing the newest product code — the register page's claim journey and members hooks.
Register form clean. Verifying the P90 row-scoping fixes are present on this clone and checking e2e progress.
Mobile-nav taxonomy covered by the implementation. Running remaining audits (npm/pip audits, p83 probe) while e2e finishes.
p83 probe **9/9 PASS**, npm audit 0, pip-audit 0. Checking whether an existing version-gate test covers the schema header (would explain the 1.2.4 drift).
**Major find**: the P65 version-gate test still pins `"Version:    1.2.4"` while P89 moved the schema to v1.2.5 (changelog + banner) — **the version-gate move never happened at P89**, so the ladder (DEPLOYMENT §13 keys off it) reads v1.2.4. Verifying the full picture.
**Second gap**: DEPLOYMENT §13's upgrade ladder stops at v1.2.4 — the v1.2.4 → §20 (v1.2.5) step was never added at P89. Production hosts have no documented upgrade path. Verifying the static counts the new gate will derive, and pytest run 2.
pytest run 2: **1405 ✓** (×2 complete). Policy count is generated by DO-block loops (not statically greppable), so the new gate will derive tables statically and read policies live via `pg_policies`. Checking e2e progress and the §17b/§20 policy block shape.
e2e at 39/63 (mobile-nav specs green). The audit is complete. Verifying exact strings I'll gate, then writing the P91 plan.
Writing the validated P91 remediation plan.
**e2e:full baseline: 63/63 (5.5m)** ✓ — the complete P90 gate matrix is reproduced on the rebuilt host. Now executing **T1 RED-first**: rewriting the stale version-gate pin.
Now the T1 RED proof — running the rewritten test against the current tree:
**T1 RED confirmed** — the derived gate names the disagreement exactly. Applying the header fix for GREEN.
**T1 GREEN — 7/7.** Now writing the T2 gate file (RED-first).
Path bug (parents[1] → tests/, need parents[2] → backend/). Fixing.
**T2 RED confirmed — all 4 fail naming the drift.** Applying the GREEN doc fixes.
Now the runbook fixes (§0 convention 6 + §3 comments):
The two DB-backed tests need the `django_db` mark — adding it.
**T2 GREEN — 11/11.** Now T3: extending the runbook's sequential-probe row with the translate probe.
T3 done. Now T4 — the corpus manifest bump (backend 1405→1409, badge 2313→2317). Checking the gate's pinned surfaces first.
Manifest bumped. Updating the six pinned surfaces (README ×4, PAD, DEPLOYMENT §7 — CLAUDE's row only names web/e2e, unchanged).
All TDD tasks GREEN. Starting POST-change pytest (background) while running the static gates on the new files.
ruff 0 tree-wide, mypy ratchet holds. Now the T5 docs batch — DEPLOYMENT §16 P91 entry first.
**POST-change pytest run 1: 1409 ✓**. Writing the DEPLOYMENT §16 P91 entry (after the P90 entry).
DEPLOYMENT §16 done. Now the CLAUDE.md header (2.89.0, P91 status, P90 demoted).
CLAUDE.md done. Now the AGENTS.md P91 status block (top insertion).
Now the README P91 milestone row.
Now the API guide header + P91 addendum.
Now the two posters' count surfaces.
Posters done. Updating the runbook §8 readiness numbers to the P91 truth, then the worklog.
All 20 truth gates green. Writing the worklog P91 entry and session_202.
session_202 written. Now T7 — POST-change pytest ×2 + vitest, then captures (never overlapping suites).
While suites run, executing the remaining static gates.
POST-change pytest ×2: **1409 both runs ✓**. Waiting for vitest.
vitest **845/845 POST-change ✓**. Now T6 — substrate compactor first, then the canonical capture pair (712-719).
Captures landed as **720-727** (formula: 640+(202−192)×8=720) — my docs say 712-719, the same arithmetic slip the P89 session made. Fixing all references.
All screenshots verified. Starting POST-change e2e:full, writing the P91 report meanwhile.
**POST-change e2e:full: 63/63 ✓.** Running the final probes sequentially (no suites running now).
All probes green. Final matrix complete. Updating todos, then committing and pushing.
All clean. Committing to main with the repo's conventional-commit style.
Committed as `642a34e0`. Now the push: paramiko + the ssh shim (outside the repo) + the wrapper.
Dry-run green (`eb50bfda..642a34e0` staged, remote untouched). Executing the real push.
Pushed and remote-verified (`642a34e`). Shredding the operator key and shim, then final HTTPS verification.
Everything is verified. Final todo update and summary.
The **P91 sprint is complete** — committed as `642a34e0` to `main` and pushed to `git@github.com:nordeim/ledgersg.git`, remote ref verified via keyless HTTPS (`642a34e0 == local HEAD`), the SSH key shredded and the shim removed, tree clean.

## What this session did

**Environment (full-wipe rebuild, per the repo's own doctrine)** — the sandbox came back empty; rebuilt every layer from DEPLOYMENT §2–§11: PG 17 via `docs/setup_pg_z.sh`, roles + both databases + the SQL-First schema (measured live: 31 objects / 103 policies), Redis 7.2.5 from source, the venv, node_modules, chromium-1208, both dev servers, the canonical demo substrate. The complete P90 baseline was reproduced before any change: pytest 1405×2 · vitest 845/845 · e2e:full 63/63 · tsc/eslint/ruff 0 · mypy 596/823 · p83 9/9 · env sweep zero-drift.

**The audit found a genuine product-truth defect five sprints walked past: the broken schema-version ladder.** P89 stamped the schema changelog/banner v1.2.5 but never moved the P65 version-gate pin — the header box still said 1.2.4, the gate test *asserted 1.2.4 itself* (green while the ladder was broken), and DEPLOYMENT §13's upgrade ladder stopped at v1.2.4, leaving production hosts with no documented path to the P89 `email_invitation` table.

**The remediation (TDD RED-first, per the [P91 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-04_P91.md))**:
- **T1**: the version-gate test rewritten to *derive* the expected header version from the file's own changelog (drift made structurally impossible); RED proven, header fixed to **1.2.5**, GREEN 7/7 — no SQL bytes changed.
- **T2**: new standing gate `test_no_schema_doc_drift_p91.py` (4 tests, RED-first) pinning DEPLOYMENT §4's verify comment (31), §13's ladder row, and the sandbox runbook's stale 30-tables/99-policies pair to the measured **31 objects / 103 policies**.
- **T3**: the runbook's sequential-probe row extended with the translate probe (observed live: FAIL under a concurrent suite, PASS sequential — the documented race, one unnamed probe).
- **T4**: the corpus manifest moved (first movement since P89): backend **1405 → 1409**, badge **2313 → 2317**, six surfaces in the same commit.

**Mobile navigation (your standing focus)** — **17/17 + translate PASS, the 28th consecutive sprint with no TailwindCSS v4 bug**, verified on the rebuilt host plus the e2e mobile-nav specs and the `nextjs16-tailwind4` failure-taxonomy walk over `shell.tsx`. The vitest (845) and Playwright (63) suites are configured and green; no manufactured frontend tests were added — the sprint's findings live in the backend/docs trees (stated honestly in the plan).

**Docs** — [P91 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-04_P91_REPORT.md), DEPLOYMENT (§4/§13/§16), the sandbox runbook (§0/§3/§8/§9), CLAUDE 2.89.0, AGENTS P91 block, README P91 milestone, API guide 3.25.0 + addendum, both posters, [worklog](/home/z/my-project/ledgersg/worklog.md), session_202, `.env.example` re-verified zero-drift, and 8 pixel-verified screenshots (720–727) in `docs/screenshots/`.

The P92 register (SECURITY DEFINER read functions — still honestly unmotivated; F-13 third-rail remainder) is handed forward in all governing docs.
