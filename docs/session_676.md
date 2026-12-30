I'll start by checking the workspace state, prior memory, and the skills catalog before diving into the repo.
The workspace has been reset — no `ledgersg` checkout exists. Cloning fresh via HTTPS (SSH key will be configured later for the push).
The repo is a mature project at commit P333. Let me map the structure and read the governing docs. I'll read `AGENTS.md` first since it holds the operating conventions.
Key finding: the five 2026-12-29 reports were already registered in P330–P333, and `vitest.config.ts`/`playwright.config.ts`/`docker/`/`.env.example` already exist — so this session is **P334 / session_673**, and much of the brief is "review, validate, update" rather than "create from scratch". Let me read `AGENTS.md` in full for the governing conventions.
`AGENTS.md` read. Key conventions absorbed: SQL-first/unmanaged models, TDD mandated, manifest-pinned corpus gates (`scripts/status_manifest.json`), schema rungs (currently v1.2.108), and the standing "no Tailwind-v4 bug" mobile-nav verdict. Now the most recent session log and P333 plan for the outstanding register.
The P333 session closed cleanly at `0a7ba673` with design-level rows left registered for a later wave. Let me read the P333 plan for that register, then the audit index.
The P333 §3 register names the standing rows to re-validate (r4 L-02/L-04/L-05/L-06 members, r4 S-2/S-3, the v1.2.109 rung candidates). Let me read the setup scripts so I can kick off the long-running environment build in the background while I continue reading.
The scripts hard-code `/home/z/my-project/ledgersg`; my checkout is under the project dir, so I'll bridge with a symlink and run all four legs in parallel in the background. First a quick preflight.
`/home/z/my-project` appears to be the same location as my project dir (same `download`/`upload` entries), so my `ln` may have dropped a stray self-referential symlink inside the repo. Let me verify and clean that up before anything else.
The sandbox bind-mounts the project at `/home/z/my-project` too, so the scripts' hard-coded paths already resolve to my clone. I just need to remove the stray self-symlink I created.
Confirmed same inode, tree clean. Launching all four environment legs in parallel in the background now.
PostgreSQL 17 is up. While the other three legs build, let me read the audit index and the skills catalog.
The index confirms all 8 reports are mapped (2026-12-29 → P330; 2026-12-28_2..4 → P319–P326). Now the skills catalog to pick the right review tooling.
Skills absorbed: TDD at public seams, vertical slices, and the Iron Law (no completion claim without fresh evidence; never trust a sub-agent report without reading raw logs). Let me check on the builds.
Builds progressing. Let me pull the post-script steps from the dev-sandbox skill (§3a: roles, both DBs, schema load, framework migrate, app-role password, substrate, daemons).
I have the full post-script recipe (§3 + §3a). PostgreSQL is up, so I can create the roles, both databases, and load the schema now, independent of the other legs.
Schema loaded in both databases at the documented census (48 objects / 158 policies). Now the app-role grants + full §15 REVOKE posture, and the dev-parity password step from §3a.
The app role connects with the correct posture. Now I have enough context to brief parallel fresh-eyes reviewers on the last three waves' diffs (`388c7d2b..0a7ba673` = P331+P332+P333) while I finish the environment. Let me get the diff shape first so the briefs are precise.
The surface is precise: 18 backend production files, 9 web files, 11 docker/scripts files across P331–P333. I'll dispatch four parallel read-only reviewers — audit-report disposition cross-check, backend fresh-eyes, web/ops fresh-eyes, and standing-register re-validation — and finish the environment while they work.
Four reviewers are running in parallel. All four environment legs have now finished — let me verify them and bring up the stack.
All four legs green (PG 17, Redis +PONG, venv, chromium-1208). Now the `.env` files, framework tables, and both dev daemons.
Full stack is up (API 200, substrate bootstrapped, login 200, web 307). Note Next.js auto-generated an untracked `apps/web/AGENTS.md` — the same stray file the P333 session flagged; I'll handle it in the hygiene wave. Launching the baseline pytest run on the unmodified tree now (it takes ~10 min, and per §3a it must run alone).
While pytest runs alone, I'll do my own first-hand check of the owner's specific concern — the mobile navigation — using the repo's live audit script (DOM-only against the dev web server; no DB involvement).
The live audit passes 17/17 first-hand (toggle, `visibility:hidden` closed state, overlay, Escape/close, sticky aside at tablet/desktop, no overflow, no console errors). I don't want to rely only on the script — let me read the drawer component myself against the Tailwind v4 trap list.
I can see the shape first-hand: the aside (line 274) and the header (line 461) are **both `z-50`**, and the header is later in DOM order — so it paints over the drawer's top 64px. That's the registered cosmetic row. Let me read the drawer block fully to judge whether it's purely cosmetic.
Now I understand the drawer first-hand. The transition list (`transform,translate,visibility`, line 290) correctly handles the v4 `translate` property — no v4 bug there. But the z-order finding is sharper than "cosmetic": the logo `<Link>` (lines 298–308, y≈24–56px) sits **entirely under** the 64px header when the drawer is open, and it is in the focus trap's focusable set — that's WCAG 2.2 **SC 2.4.11 Focus Not Obscured (Minimum)**, an AA criterion. Let me cross-check against the documented trap list.
The trap log confirms only Trap 5(b) applies to this repo, and it's already applied. My first-hand verdict stands: **no Tailwind v4 bug** in the mobile nav; the real item is the header-over-drawer z-order (an a11y Focus-Not-Obscured miss, not cosmetic). I'll carry that into the web wave with a Playwright RED test. Now the P330 plan to complete my picture of the register.
The register is coherent across P330→P333. Let me check pytest progress and look at the CHANGELOG/worklog head for the entry conventions I'll need to follow.
pytest is at 34%. The conventions are clear (next: CHANGELOG 3.155.0, PAD 3.155.0, SKILL 2.108.0, CLAUDE 2.218.0, API guide 3.120.0, session 673). Since the corpus-truth gates pin counts and version cells across docs, let me map exactly which surfaces a re-pin must touch.
That's the re-pin map: most surfaces derive from the manifest; the hard-coded per-wave pins are `build_audit_index.py:111` + `test_audit_index_truth_p327.py:105` and the z-sandbox summary's session pointer. While the reviewers and pytest finish, let me check how the stray Next.js `AGENTS.md` is handled by `.gitignore`.
Already ignored (`.gitignore:81`), tree clean — no hygiene issue there. Let me review the two test configs the brief names, so I know whether they need any change.
Both configs are mature — vitest carries a per-tier coverage ratchet (never lowered) and Playwright already has the P333 `mobile-nav` Pixel 5 project. Nothing to add there unless the review surfaces a gap. Let me check pytest progress.
At 51%, entering the slow MFA band. Let me skim `CLAUDE.md`'s structure for the commit/version-cell conventions I must follow.
Version-cell map captured (CLAUDE 2.217→2.218, SKILL 2.107→2.108, API guide 3.119→3.120, PAD/AGENTS 3.154→3.155, CHANGELOG 3.155.0). Let me read the P331/P332 plans so I can judge reviewer findings against what those waves intended.
I now have the full P330–P333 lineage. Waiting on the baseline pytest and the four reviewers — let me check pytest.
In the slow band. Let me read the P333 screenshot script so the P334 captures follow the established pattern.
Pattern captured. Now waiting for the baseline and the reviewers.

The badge is percent-encoded (`backend%205698`): the `%20` ends in a digit, so my whole-word guard skipped the backend number inside it. Fixing the badge and teaching the script that form.
The remaining `5698`s are the narrative history I just wrote ("across all 5698 rows", "collect-only measured 5698") — correct as recorded fact, not stale pins. Re-running the corpus gates.
Corpus gates 99/99. All repo edits are in place — launching the decisive full run (third; no trace plugin this time, the pure gate). Nothing touches the repo or the test DB until it finishes.
While that runs: confirming the push tooling built earlier is still intact (read-only check), and drafting the commit message outside the repo.
The key and venv are intact, but `/tmp/pushtool/bin/` is empty — the `ssh` shim is missing. I'll recreate it verbatim from the skill's Appendix A; reading that section.
Recreating the Appendix A shim verbatim outside the repo (shebang pointed at the venv Python that has paramiko):
Push tooling is complete again (shim verbatim, executable, sanity-checked). Waiting on the decisive full run.
**The decisive full run: 5700 passed, 0 failed, 0 skipped (514 s)** — the manifest's 5700 is now confirmed by a full run on the final tree, and the logging fix surfaced no hidden failures. Now the web gates, one at a time. Vitest first.
vitest: **1493/1493, 186 files** — matches the manifest. Next the e2e gate through the canonical runner (backend health check and log truncation first, per the standing OOM lesson).
While e2e runs (browser gates stay serialized), the remaining static gate — the atomic-error lint — and a fresh look at the working tree.
The lint takes file arguments; its gate is the P159 test suite itself, which passed inside the 5700/5700 full run — so that claim rests on an executed result. Waiting on e2e.
**e2e: 89 passed (6.0 min) through the canonical runner** — the three new geometry rows included. Confirming the project split, then the last gate, the mobile-nav live audit.
Split confirmed: 75 chromium + 14 mobile-nav. The audit script lives elsewhere — locating it.
**mobile-nav live audit: 17/17.** Every gate on the final tree is now green with measured numbers. One claim in my docs to make exact before committing — "corpus-pin gates 120/120" — I've re-run 99 rows in the 14 manifest-reading files; let me identify the full set so the figure is honest.
The broader doc-truth family is spread across many files and I can't reconstruct the earlier 120-row invocation exactly, so I'll state what I can reproduce: the 14 manifest/AUDIT_INDEX readers at 99/99 standalone, and every doc-pin suite green inside the 5700 full run.
Corpus gates 99/99 on the final docs. Final re-verification of the web static gates on the final tree (tsc, then eslint in two bounded halves), then the pre-commit sweep.
tsc 0, eslint 0. Pre-commit sweep: the staged set, secrets, key files, and the untouched `skills/` tree.
The change set is clean: 82 files, all intentional; `skills/` untouched; both `.env.example` files tracked (the backend one unchanged — it already matched, so it ships in the commit as-is); zero secret-looking strings. Committing to `main`.
82 files staged, nothing sensitive. Committing.
Committed `0f6a1843` on `main` (on top of `a4ca678e` = `origin/main`), tree clean. Pushing per the skill — dry-run first (authenticates and negotiates, touches no refs).
Dry-run authenticated and negotiated: remote `main` is still at `a4ca678e` (no divergence — a clean fast-forward to `0f6a1843`). Real push.
Pushed and wrapper-verified (`refs/heads/main @ 0f6a184 == local HEAD`). One independent read-back of the remote ref, then the key is shredded and the tooling removed per the skill's step 6.
Push verified three ways (wrapper, independent `ls-remote`, `origin/main` sync); key shredded, tooling gone. The three residue hits are pre-existing files — let me confirm they only contain the literal phrase "BEGIN … PRIVATE KEY" (format-validation text), not key material or the fingerprint.
All three are the literal format-validation phrase in files I didn't touch; zero fingerprint hits. Checking whether anything from this session is worth remembering for future ones.
The memory store is empty. The repo's own docs already carry this session's technical lessons, so the one thing worth saving is the owner's standing constraints for this project, which govern how every future wave is run.
Delivering the plan, the session log and the screenshots that answer the mobile-navigation concern.
P334 is committed and pushed: `0f6a1843` on `main` (fast-forward from `a4ca678e`), with the remote ref read back and the deploy key shredded afterwards.

## Your mobile-navigation concern

**There is no Tailwind v4 bug.** The live audit is 17/17, the `translate` transition and `@property` registration are correct, and every class compiles. The real defects were layout:

- **Landscape phones:** the drawer was a fixed box that could not scroll, so Banking, Reports and Settings rendered below it and could not be reached.
- **Portrait:** the header painted over the drawer's logo link, the first focusable element (WCAG 2.4.11).

Both are fixed and pinned by three new Playwright rows at 667×375, 740×360 and Pixel 5 portrait. The scrolled-landscape screenshot shows the bottom destinations reachable.

## Gates on the final tree (all executed)

| Gate | Result |
|---|---|
| pytest | 5700 passed, 0 failed, 0 skipped |
| vitest | 1493 passed, 186 files |
| e2e (canonical runner) | 89 passed (75 chromium + 14 mobile-nav) |
| mobile-nav live audit | 17/17 |
| tsc / eslint | 0 / 0 |
| ruff ×3 | 0 |
| mypy ratchets | 0/0 product, 3428/3428 tests |
| corpus-pin gates | 99/99 (the 14 manifest-reading files) |

## What the first full run caught

My per-wave runs were green, but the first full pytest measured 5688 passed / 10 failed. Nothing was committed until this was understood:

- **Nine older pins encoded the pre-wave contracts** and were re-aimed: P237, P147 ×3, P140 ×2, P207 and P160 ×2.
- **The count was pinned one too high.** I had recorded 72 new rows; the real number was 71. Every surface now carries the measured value (plus two more rows from the fix below).
- **One of my own tests passed alone and failed in the suite.** A per-test trace found the cause: a peppol test loads `scripts/seed_beat_tasks.py` in-process, and its `django.setup()` disabled every existing logger for the remaining ~2850 tests. Any later "nothing was logged" assertion was passing vacuously. P161 had documented the same class and worked around it per test. I fixed it at the root instead: one line in the testing profile (`disable_existing_loggers: False`), with two new tests that fail on the old setting.

This finding was outside the validated register, so I added it to the plan as wave F9.

## Registered, not executed

- **v1.2.109 schema rung:** the audit default-privileges fix, the two `STANDALONE-UPGRADE` literals, recovery-code regeneration.
- **Owner rulings:** report 4's L-08, L-11, L-04, L-05; the cross-site guard's narrow Origin arm.
- **Docker:** the three robustness edits and the z-sandbox files are statically verified only; there is no Docker daemon here, so they are untested at runtime and yours to run on the mirror.

## Partially fulfilled

- `docs/DEPLOYMENT.md` and the poster were only re-pinned; P333 had already made DEPLOYMENT a fresh-host walkthrough.
- The vitest config is unchanged; it was already mature.
- The AgentMail credentials were not used.
- z-mirror and Django 6.1 were left alone as instructed, and the z_sandbox dev settings are untouched.
- The pytest run still emits the same 122 warnings (naive datetimes, unclosed psycopg connections); they predate this wave and I did not touch them.

Plan: [REMEDIATION_PLAN_2026-12-30_P334.md](/home/z/projects/draft-92371da1-3e8a-4f40-9b48-a45fb5f4bfc6/download/REMEDIATION_PLAN_2026-12-30_P334.md) · Session log: [session_673.md](/home/z/projects/draft-92371da1-3e8a-4f40-9b48-a45fb5f4bfc6/download/session_673.md) · Screenshots: [landscape nav, top](/home/z/projects/draft-92371da1-3e8a-4f40-9b48-a45fb5f4bfc6/download/p334_mobile_landscape_nav_open_top.png), [landscape nav, scrolled](/home/z/projects/draft-92371da1-3e8a-4f40-9b48-a45fb5f4bfc6/download/p334_mobile_landscape_nav_open_scrolled.png), [portrait nav](/home/z/projects/draft-92371da1-3e8a-4f40-9b48-a45fb5f4bfc6/download/p334_mobile_nav_open.png), [dashboard](/home/z/projects/draft-92371da1-3e8a-4f40-9b48-a45fb5f4bfc6/download/p334_dashboard_desktop.png)
