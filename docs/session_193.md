I'll continue the task workflow. The repo iteration has now advanced to **P85 (sessions 190/191)**. Let me set up my task plan and begin.
Workspace survived intact — repo at `e4203fd7` (my P85 commit), backend healthy, web up, Redis PONG. Now pulling the user's new commit (expecting `session_191.md` per the established log-commit pattern):
Pulled — the user's `c54bbb86` added `docs/session_191.md` (the P85 transcript, the established pattern). Reviewing it now:
`session_191.md` is the user's P85 transcript — the log-commit pattern confirmed. Current state: **P85 pushed at `e4203fd7`** + the user's `c54bbb86`. Per the deferred register, this sprint is **P86 — the BCRS per-line UI affordance (F-12) + the Quick Start/archive/LFS/skills-submodule hygiene (F-11/13)**. Verifying the register's exact wording and launching the baseline matrix:
F-11 appears **already fixed** — the Quick Start now sequences role/DB creation before the schema load, uses SUPERUSER, and links DEPLOYMENT §3–§4 + the sandbox skill. Verifying the other two findings' live state:
**Progress update — the P86 audit is complete.** Baseline: pytest **1333/1333** · mobile-nav **17/17 + translate PASS** (TWENTY-THIRD consecutive sprint verdict) · mypy 630/823 · probe 9/9 — no live defect. The F-register audit:
- **F-11 (Quick Start)**: **already fixed** — the README sequences role/DB creation before the schema load and links the runbook; the audit's fix landed in an earlier sprint.
- **F-12 (BCRS UI)**: **LIVE** — the data plumbing is complete (schema default, `calculateLineGST`, the row's memo deps) but there is **zero toggle UI** in the form or row.
- **F-13 (repo hygiene)**: **LIVE** — `docker/` holds 13 HuggingFace dockerfile variants, 97 root `.md`, 639 screenshots, 122 session scripts.

Writing the P86 plan now:
Plan saved. Now T1 RED-first — reading the row's full render to place the toggle correctly:
Now writing the RED test batch — the toggle's accessibility contract + the exemption behavior + the form carry-through:
**T1 RED confirmed — 4/4 new tests fail** (no checkbox exists). Now the GREEN side: the toggle in the row. Placing it in the tax-code column as a compact checkbox under the select:
**8/8 GREEN** — all 4 prior tests still pass + the 4 new toggle tests. Now the e2e spec (the audit's own prescription — a real invoice with a BCRS line, asserting the round-trip):
Now writing the BCRS e2e spec — following the established pattern (login → form → live compute → the toggle's exemption + the round-trip contract without writing financial rows):
**Baseline vitest 795/795 + tsc 0 + eslint 0 confirmed** — the full matrix reproduced. The e2e failure is my nav path: the `invoices` link nav doesn't land on `/invoices$` (the URL pattern in the established spec uses different selectors). Let me check how invoices.spec.ts actually navigates:
**3/3 e2e GREEN** — the toggle works end-to-end against the live stack: accessible render, the statutory exemption (109.00 → 100.00), reversibility, and keyboard operation. Now T2 — the docker/ prune (grep-zero-references first, the P69 precedent):
**Progress update — T1/T2 executed.** The docker prune removed the 13 zero-referenced HuggingFace dockerfile variants (kept the real 5: Dockerfile, entrypoint.sh, run_tests.sh, HF_docker_config.md, TROUBLESHOOT_HF_Space.md) and 112 old per-session capture scripts are gone (kept the last two sprint pairs as templates). Now the canonical arg-driven capture script for T3:
The regex left `$0`/`$1` artifacts — my replacer emitted `${NUM(0)}` but the greedy match broke. Fixing those broken interpolations directly:
My preamble insertion dropped the original header's `require` block — the destructured `chromium` import got cut. Restoring it:
**The canonical script works — 8/8 captures done (640-647, session 192), DOM truths verified, md5s byte-identical to the 190 set** (the surfaces unchanged). Now pixel-verify, then the full gate matrix:
**All 8 pixel-verified via the canonical script.** Now the full gate matrix — e2e:full (53 + 3 new = 56) in the background, vitest + tsc + eslint after the row change, mobile-nav + translate + mypy + probes in the foreground:
**mobile-nav 17/17 + translate PASS — the TWENTY-THIRD consecutive sprint, NO TailwindCSS v4 bug** (post-change). mypy 630 holds, probe 9/9. Now vitest + tsc + eslint on the changed web tree:
**e2e:full 56/56** (53 + the 3 new BCRS specs). Now the corpus bump (manifest + six surfaces, same commit) and the docs batch. The counts move: web 795→799, e2e 53→56, badge 2181→2188:
**Corpus gate 4/4** — manifest + all six surfaces aligned. Now the remaining docs batch (the governing headers, API guide, DEPLOYMENT, posters, sandbox skill) + full backend suite ×2 + `.env.example` sweep:
While the suite runs, the docs batch — the four governing headers first:
**Full backend suite ×2: 1333 passed both runs** (no backend byte — the inertness proof). Now the posters, the sandbox-setup skill, and the sprint documents:
Now the sandbox-setup skill (the user's standing ask — this session's experience: the survived-host again, the canonical capture convention):
Now the P86 report, session_192.md, and the worklog entry:
158-file change set staged (the toggle + tests + e2e spec, 129 deletions = docker variants + old capture scripts, 8 screenshots, the plan/report/session docs, the docs batch). Committing to main:
Committed as `1dcd18f0`. Now the push via the SSH wrapper — key, dry-run, real push:
All done. The P86 sprint is complete, pushed, and verified.

## Summary

**Workspace refresh:** pulled the user's `session_191.md` commit (`c54bbb86` — my P85 transcript, their established log-commit pattern). Environment survived intact a third consecutive session — PG 17 with data, Redis, venv, node_modules, chromium, both dev servers up.

**Baseline reproduced before any change (the doctrine's detector):** pytest **1333/1333** · vitest 795/795 · tsc/eslint 0 · mypy 630/823 · mobile-nav 17/17 + translate PASS · p83 probe 9/9 — no live defect this session.

**Mobile navigation / TailwindCSS v4 (your standing ask):** `mobile-nav-audit.js` **17/17 PASS** and the translate probe **PASS on the first run** — re-proven again POST-change. Verdict: **TWENTY-THIRD consecutive sprint, NO TailwindCSS v4 bug.**

**P86 remediation (audit report 2's F-12 + F-13's safe subset, TDD RED-first):**
- **F-11 verified already-fixed** — the README Quick Start now sequences role/DB creation before the schema load (an earlier sprint's fix; this session records the verification).
- **F-12 closed — the BCRS per-line toggle** (`invoice-line-row.tsx`): an accessible checkbox + label + GST-exempt hint; checking it drives the GST engine's *existing* statutory exemption live (109.00 → 100.00, reversible). The flag was previously only reachable by API clients. 4 vitest tests RED-first (795→799) + a 3-spec e2e file against the live stack incl. the keyboard Space-toggle (e2e 53→56).
- **F-13 safe subset**: docker/'s 13 zero-referenced HuggingFace dockerfile variants deleted (grep-first; the real 5 kept); 112 per-session capture scripts consolidated into one **canonical arg-driven pair** — proven live by this sprint's own 640-647 captures. The git-lfs/archive-branch/submodule items registered as the standing remainder with the third-rail rationale (a history rewrite on a live public main).

**Post-change gate (all executed):** pytest **1333 ×2** (no backend byte — inertness) · vitest 799/799 · tsc/eslint 0 · mypy 630/823 · **e2e:full 56/56** · mobile-nav 17/17 + translate · corpus-truth gate 4/4 (manifest + six surfaces: 1333 · 799 · 56 = 15+41 · badge 2188 — the gate itself caught the PAD row my first edit pass missed) · `.env.example` sweep zero-drift.

**Delivered (committed `1dcd18f0`, pushed to main, remote-verified, key shredded):** [P86 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-03_P86.md) + [report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-03_P86_REPORT.md) + [session_192.md](/home/z/my-project/ledgersg/docs/session_192.md) + [worklog.md](/home/z/my-project/ledgersg/worklog.md); 8 screenshots `640-647` (DOM-truth asserted, pixel-verified via the canonical script); `.env.example` in the commit; CLAUDE 2.84.0, SKILL 2.68.0, PAD 3.73.0, AGENTS P86 status, API guide 3.20.0 (+P86 addendum), DEPLOYMENT §16 (incl. the canonical capture convention), both posters (the qw4 BCRS line flipped to **SHIPPED P86**), and the sandbox-setup skill updated with the canonical-capture doctrine.

**Deferred (per the register):** P87+ — the SECURITY DEFINER read functions (the SQL sprint), the invite/revoke endpoints (the product feature), and the standing F-13 remainder (the third-rail class).
