我将开始执行这个综合任务。首先创建 TODO 计划，然后刷新工作区。
Environment fully recovered again. Refreshing the repo:
`session_119` is the user's capture of my P53 delivery — nothing new to act on. This cycle is **P54 (session 120)** on a recovered host. Let me update the plan, start the baseline, and measure the register's newest residual (INFO-53-1, the scratch-org GC):
The probe-mint pattern is clear (`p5?-probe-<tag>-<timestamp>@ledgersg.example.sg`). Measuring the accumulation:
**INFO-53-1 is decisively confirmed**: 33 probe users + 33 orgs (67% of all users!), **1234 documents**, 300 JEs, 38 contacts — accumulating forever, with a perfectly self-announcing email signature (`*@ledgersg.example.sg`). Let me check for PROTECT/RESTRICT FKs before designing the GC, and start the e2e baseline:
Backend baseline 0. One FK needs a closer look — `user_organisation.py:34` PROTECT:
Backend 1199P ✓. The FK graph is clear (org-delete via the collector, one trigger to bypass, `role` PROTECT handled by dependency order). Writing the P54 plan while the suites run:
Plan saved. Now the probe (written before the GC — the TDD order):
Executing the RED on the base tree:
**RED EXECUTED** — the GC absent, exit 2. Now the GREEN — the GC:
One FK subtlety to check before running — the audit triggers' events (if they fire on DELETE, the org-delete could hit a deferred-FK conflict at commit):
The audit triggers fire on DELETE too, and the audit table lives elsewhere. Reading `log_change()` and the audit schema:
The audit function logs DELETEs to `audit.event_log` with the org's own id. The empirical test will settle the FK question — checking baselines, then running the GC:
The dry-run is exact. Now the real GC run — the empirical test of the FK question:
`Role.org` is PROTECT (newly revealed) — and `UserOrganisation.role` is PROTECT too, so the order is memberships → roles → orgs. Let me sweep for any other PROTECT FKs:
Vitest 779/779 ✓. The Role model re-declares its org FK as PROTECT — the GC needs the explicit order: memberships → roles → orgs → users:
The finally-block masked the original error. Let me see the full failure:
The CHECK constraint `chk_reversal_consistency` fires on a SET_NULL update during the cascade. Let me read the constraint and find the cross-batch references:
The constraint is clear (`is_reversed=true` must keep `reversed_by_id`), and the e2e baseline completed. The failing SET_NULL came from the org-cascade path — the fix is to pre-delete the JEs explicitly (the P53-compactor pattern, proven to handle reversal pairs):
e2e baseline 48/48 ✓. The GC still fails — let me see the original error:
Let me pinpoint the exact failing statement (line 148):
The mechanism is clear now: in a single batch, the SET_NULL update phase nulls `reversed_by` on `is_reversed=true` rows *before* deleting them. The fix: a two-phase JE delete (the `is_reversed=true` sources first — their partners' nulling is harmless). Checking the field name:
**The GC works** — 33 users + 33 orgs (15,597 cascaded rows) collected, post-state 0/0/0/0. Now the GREEN probe:
A JS bug in my probe — passing a `.match()` result where a string is expected. Fixing:
**PROBE PASS — 2/2 GREEN.** Let me run it a second time to demonstrate the full cycle (S1 should now collect the 2 orgs S2 just minted):
**The cycle proof complete** — the second run measured 2 users/346 docs (S2's fresh mints), collected them, idempotent, demo intact, S2 green again. Now the full matrix:
Fast gates green (tsc 0, ruff 148/73, lint-mech ✓, mobile-nav 17/17 [the seventy-sixth settlement], translate ✓, rls 13/13) — but eslint got OOM-killed by the concurrent suites; I'll re-run it after they finish. Meanwhile, the docs truth pass:
Now the README milestone + the remaining docs in one patch pass:
Now DEPLOYMENT.md and the API guide:
Backend 1199P ✓. Now the worklog entry + the P54 report:
Now the session_120 polished log and the capture/verify scripts:
One comment sub didn't exist — fixing the patch list:
All suites green — but the e2e tail says "42 passed" not 48. Let me verify:
**4 failed in the green run** — a real signal on the GC'd DB. Let me see which specs:
The 4 failures coincide with my own concurrency mistake — I ran the browser-driving gates (mobile-nav, translate) *while* the e2e ran against the same dev server. Re-running e2e:full alone now that everything is idle:
**48/48 on the GC'd DB** — the GC is exonerated; the 4 failures were my concurrency mistake. Now the remaining gates, serially:
All probes re-PASS (p53 re-compacted the e2e's drift to canonical). Now eslint alone, then the heavy gates:
**Full matrix complete.** Now the final substrate state (GC + compactor) and the captures:
All 8 captured on the canonical state (the final GC collected 9 more mints / 733 docs). Pixel verification:
All pixel-verified. Final pre-commit verification:
Exact intended set (25 files, zero production source). The three commits:
Three commits, tree clean. Now the push via the SSH wrapper:
**Push verified** — remote @ `4e0ec2ee`. Shred the key and write the post-push raw logs:
**P54 sprint (session 120) delivered and pushed to `main`** — remote verified at `bd4f9269` == local HEAD, tree clean, all keys shredded.

## What was done this cycle

**Workspace & environment** — the **recovered-host path** again: the PG data directory *and its processes*, Redis, the venv, node_modules all survived; the full stack (:8000, :8001 as `ledgersg_app`, :3000) answered health checks before any rebuild. `git pull` brought in your `session_119` log. **Every baseline gate reproduced exactly**: 1199P/5S · 779/779 · 48/48 e2e · 17/17 mobile-nav · 13/13 RLS · ruff 148/73 · all probes PASS.

**The audit found one defect, closed by measurement (TDD RED→GREEN):**
- **M1 (INFO-53-1, closed one sprint after its registration) — the probe substrate's accumulation**: the p50/p51/p52 standing-gate probes mint per-run scratch users+orgs to prove their contracts, and the mints accumulated forever — measured on the base tree: **33 probe users + 33 probe orgs (67% of the DB's users), carrying 1234 documents, 300 JEs, 38 contacts**, every one self-signed `p5?-probe-<tag>-<Date.now()>@ledgersg.example.sg` (the same self-announcing signature class as the e2e line descriptions — the P53 lesson applied at the second layer). Fixed with `scripts/gc_probe_orgs.py` — the signature-based, transaction-wrapped, `--dry-run`/`--report`, **idempotent** collection (first run: 33 users + 33 orgs + **15,597 cascaded rows**).

**The GREEN execution surfaced three real DB guards, each now spoken by the GC** (the honest TDD shape):
1. **The PROTECT web** (`ProtectedError: Role.org`): `UserOrganisation.role` and `Role.org` are PROTECT → the order is memberships → roles → orgs → users.
2. **`chk_reversal_consistency`** (an entry with `is_reversed=true` must keep `reversed_by`): the Django collector's SET_NULL phase runs *before* its delete phase, so a single JE batch containing both sides of a reversal pair violates the check mid-flight → the JEs fall in **two phases** (the `is_reversed=true` sources first, then the rest).
3. **The line-immutability trigger** — bypassed surgically inside the atomic block, re-armed before commit (the P53 convention).

**The proof by execution:** the new standing probe **2/2 PASS — run twice**: S1 measures/collects/asserts 0 + idempotence + the demo org's canonical 12 rows intact; S2 re-runs the REAL p52 probe (the biggest scratch-org minter) green on the GC'd DB — and the second run then measured **2 users / 2 orgs / 346 documents** (the first run's fresh mints) and collected them: the **mint → prove → collect cycle pinned**. Plus e2e:full **48/48 on the GC'd DB** (an interim 4-failure run was my own concurrency artifact — I fired the browser-driving gates against :3000 mid-e2e; re-run alone: clean 48/48, the GC exonerated; the lesson recorded).

**The verdicts you asked for:**
- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — 17/17 (the 76th/77th settlements) + the `translate` probe PASS.
- **Vitest + Playwright: in place and current** — 779 specs + 48 e2e through the configs, all green; no config changes required.
- **`.env.example`: zero drift** — the P54 surfaces read only the already-indexed DB vars; the re-verification note included in the commit.

**Full matrix on the remediated tree** (zero production source files in the diff): 1199P · 779/779 · 48/48 · 17/17 · 13/13 · 5/5 · ruff 148/73 · audit 0 · the P46–P54 probes all PASS.

## Key deliverables (all pushed)

- [REMEDIATION_PLAN_2026-11-30_P54.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-30_P54.md) + [REPORT](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-30_P54_REPORT.md) · [session_120 log](/home/z/my-project/ledgersg/docs/session_120.md) (+ raw logs 121/122) · [worklog.md](/home/z/my-project/ledgersg/worklog.md)
- [gc_probe_orgs.py](/home/z/my-project/ledgersg/scripts/gc_probe_orgs.py) + [the p54 probe](/home/z/my-project/ledgersg/scripts/p54-probe-probe-org-gc.js)
- Screenshots 384–391 in `docs/screenshots/` — the standing surfaces on the canonical demo state
- [DEPLOYMENT.md](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) updated (the GC in §9, the compactor's sibling); [API_CLI_Usage_Guide.md](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) validated live with the P54 Addendum (no contract change, no version bump); README/CLAUDE 2.55.0/AGENTS/SKILL 2.41.0/PAD 3.44.0/ci.yml rolled forward.

4 commits on `main` (code → screenshots → docs → session logs), pushed via the SSH wrapper with the `--remote` override; the wrapper verified the remote ref each time, and the operator key was shredded (3-pass overwrite) after each use.
