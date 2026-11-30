I'll continue with the comprehensive task brief for the ledgersg repository. Let me set up my task plan and begin executing.
Clone done (`bedb0758`); `session_131` is the user's capture of my P56 delivery — nothing new to act on. This cycle is **P57 (session 132)** on a fully-reset host. Now the rebuild — reading the PG setup script first:
The script is idempotent — it re-extracts the binaries (the `root/` dir was wiped) and restarts against the surviving data dir. Running it:
A stale `postmaster.pid` from the recycle. Removing it and restarting:
The data dir was damaged mid-run (runtime subdirs deleted while postgres ran). Let me assess what's missing:
The critical four (base, global, pg_wal, pg_xact) all survived — only the emptyable runtime dirs were lost. Recreating them and starting:
The server is coming up (WAL replay). Checking status:
One more missing dir — `pg_logical/mappings`:
PG recovered cleanly (WAL replay complete). Verifying the databases survived:
Databases and roles survived. Checking the actual schema:
The tables survived (my earlier query used a wrong name). Counting the substrate:
The app tables live in a non-public schema. Checking:
The app uses schema-qualified tables. Counting the substrate:
The substrate survived (25 users, 25 orgs, 21 documents, 9 payments — the pre-recycle drift; the canonical state restores via `make substrate-reset`). Now Redis + the venv + node_modules in parallel:
Redis was wiped with the recycle — installing it, then the venv + node_modules in parallel:
No sudo — using the same rootless apt-download pattern as PG:
The documented rootless Redis path. Executing it, plus the backend venv and web node_modules in parallel:
Redis PONG ✓. Now the venv and node_modules in parallel:
While those run, the docs review (the user's checklist) — verifying the current-truth headers against the clone:
The docs' headers are consistent (CLAUDE 2.57.0, the P56 story). The venv build failed — checking:
The backend installs via pyproject. Re-running correctly:
node_modules ✓. Checking Playwright browsers (the home cache was likely wiped):
Venv ✓, browsers ✓. Verifying the venv imports and the browser launch:
The browser build mismatches (1200 vs 1208). Installing:
Chromium ✓. Now the stack startup per §8:
Starting the daemonised stack (the §8/:8001 convention with the schema's placeholder):
:8000 healthy ✓. The :8001 chain was still in its sleep — checking:
The full stack is up (:8000, :8001 as `ledgersg_app`, :3000). Resetting the substrate to canonical:
The fresh-host rebuild is complete and the substrate is canonical. Starting the baselines:
While the baselines run — the audit. The leading P57 candidate's exact registration (the P44 loading-window race):
The P44 race is registered as "not humanly reachable — no action". The mypy gate (the ruff batch's registered precondition) is the strategic candidate. Let me check the mechanical-lint scope first:
The Makefile already has a `typecheck` mypy target — checking its state:
**mypy 1.19.1 is installed and configured (strict, the django+drf plugins) with a `make typecheck` target — but the register keeps deferring "the mypy-gate conversation".** The audit's measurement: what does it actually output?
**The measured mypy baseline: 1894 errors in 122 files** — the number the register's "mypy-gate conversation" has been deferring. Let me measure the distribution to find the natural slices:
Backend baseline 0 ✓ (1199P). The distribution shows real signal — 14 `name-defined` errors could be genuine bugs. Checking those first:
Mostly plugin artifacts — but two `bool not callable` and a `str + int` deserve a look:
Typed-dict inference artifacts, not live defects — the register's stance is confirmed: the mypy mass is annotation debt. **The P57: the mypy gate established** (the register's standing "CI hardening" line + the ruff batch's precondition). Measuring the production-only scope (tests excluded, per the repo's two-tree convention):
**The production-only baseline: 898 errors in 79 files** (banking 166 · invoicing 154 · core 137 · gst 99 · journal 74 · peppol 68 · coa 59 · reporting 37 · config ~36 · common 15). The P57 is clear. Checking the vitest baseline:
Both unit baselines green. Running the e2e baseline alone while writing the P57 plan:
Now the ratchet script (the P57 gate):
S1 passes at the pin. Now the RED-proof (S2) — the injected regression must flip the gate:
**RED-proof complete** — the injected error flipped the gate to FAIL (+2), and the cleanup restored the pass. Now the config/ slice — the exact full list:
Running `config` alone pulls the whole apps tree via imports — the right measure is the full scoped run's config-prefixed findings. Extracting them:
37 findings across 5 classes. Let me read the three annotatable files:
The three files are clear. Writing the slice — first the mypy config (the module overrides + the documented settings-contract suppression):
Now the annotations — urls.py:
Now ratelimits.py and celery.py:
898 → 865, but 5 config findings remain:
Two fix classes: the celery untyped-decorator (no stubs) and my wrong return type (the views return `JsonResponse`, not DRF's `Response`):
The urls fix landed; the pyproject edit hit a path issue. Redoing with absolute paths:
860 — config/ cleared. Verifying + re-pinning the baseline, and checking the e2e baseline:
All green: config/ at 0, baseline re-pinned 898 → 860, e2e baseline 49/49. Now the Makefile target and the probe:
Now the P57 probe (the standing 3-scenario gate):
The ratchet's file list truncates at 20 (sorted — `common/` lands after all `apps/`). Raising the report cap:
**PROBE PASS — 3/3.** The mypy gate is real. Now the CI step and the pytest re-proof:
Now the pytest re-proof (the annotations are signature-only):
1199P ✓ — the runtime re-proof. Now the ruff gates + the remaining fast gates:
The lint-mechanical 127 is just PATH (needs the venv). The format drift on my 3 files needs a look:
The mechanical gate now fails — my change introduced a finding. Checking:
The import-order auto-fixed and the mechanical gate passes. Verifying the diff and re-running mypy:
The diff is minimal. Re-running mypy after the format fixes, then the remaining matrix:
Probe 3/3, RLS 13/13. The browser gates alone now:
The P56 gate re-passes on the rebuilt stack. The standing probes now:
**The p53 probe FAILED** — the compacted state's aged shows 1635 (un-netted) instead of 1417. The `cnOk: true` but the mirror wrong. Investigating the live state:
The aged report is right (1417) but the **dashboard** shows 2528.80. Let me look at the dashboard's computation:
The p47's SGT/UTC window comment is the lead. Let me read the probe's mint and the failing assertion:
The failure was at the mirror check *before* any mint — a pre-existing doc the aged excludes but the dashboard includes. Reading the dashboard's query:
The dashboard uses `timezone.localdate()` (SGT) for the netting map while the aged uses `as_at` (UTC-today). Let me inspect the actual components in the shell:
The service computes 1417 correctly when run directly — so the probe read a **cached** dashboard. Let me see the cache key/TTL:
The view is a thin pass-through. Let me see the p47's actual dashboard read + mirror assertion:
The probe prints its numbers — let me reproduce on the current canonical state and capture the full trace:
Deterministic on the canonical state. My direct call bypassed the cache — checking `get_dashboard_data`'s cache block:
The dashboard's 5-minute cache is one piece — but the aged report ALSO read 1635 (un-netted) at the p53 moment. Let me read `_netting_map`'s conditions:
`issue_date__lte=as_at` — the netting conditions. Let me settle the cache question directly — inspect Redis's dashboard key:
No cache entries — the endpoint computes fresh. Let me read the live endpoint + find the CN's date column:
**The live endpoints agree at 1417.00.** The failure is state-shaped. Let me read the p55's S1 to see exactly when it fails:
The drift-step p47 reads the state the earlier probes left. Checking the CN's linkage in the current state:
The state is fully canonical and the endpoints agree — yet the p47-in-p55 deterministically reads 2528.80. Checking whether the p47's `results[0]` org differs from my curl's org:
The demo user has one org; the p52's scratch orgs (346 docs) survived the p54 GC. Running the p47 alone on the current clean state — empirical:
The p47 passes alone. Re-running the p55 on the now-clean state:
The p55 passes end-to-end on the clean state — the earlier failures were mid-sequence drift-state artifacts. Let me verify determinism: the p53 standalone, then the full serial order:
**Deterministic!** The serial order breaks the p53 (its compacted state's aged = 1635, un-netted) — but standalone it passes. Checking the CN's linkage in the current post-compaction state:
The DB is canonical yet the p53 read 1635 — **the aged report must be cached too**. Checking:
No cache in the aged. Reading the p53's verification code — how it computes "outstanding":
The compactor already invalidates the dashboard cache. Let me read the p53's mirror assertion exactly:
The p53's log has the detail line — which surface disagreed:
**The dashboard shows the drift-era cached value (2528.80) while the aged is correct** — the compactor's cache invalidation missed. Reading it:
The invalidation path looks right — so the question is whether the compactor's process sees the **same cache universe** as the server. Checking `COMPACTOR_ENV` and the CACHES default:
**ROOT CAUSE FOUND**: the CACHES default is `redis://localhost:6379/1` but the dev stack's :8000 runs with `REDIS_URL=.../0` — and the p53's `COMPACTOR_ENV` passes no REDIS_URL, so **the compactor invalidates DB 1 while the server caches in DB 0 — a cross-universe no-op**. The p53's drift-measurement write (TTL 300s) then survives into its verification read. Let me verify the key format empirically:
**PROVEN** — the server's entries live in db 0 (`:1:dashboard:{org}`, TTL 143s) while the compactor's universe (db 1) is empty. **The previous sessions' p53 passes were timing luck, not correctness** — the fresh-empty-Redis host exposed a real cross-universe invalidation no-op. This is the sprint's second finding (E2E-P57-M2). Implementing the fix — the compactor sweeps both dev universes:
The fix is in. Re-running the deterministic serial sequence — the p53 must now pass on the drifted state:
**The p53 is GREEN — the mirror holds (1,417.00 ✓)** — the cross-universe sweep works. But the p46 failed this round — checking:
The p46's failure is about marker reuse after the compaction deleted the old markers. Let me read its logic:
The p46-after-compaction failure is the **expected interaction** (the compaction deletes the markers; the self-healing re-creates them — the p53's own S2 proves that flow). The p46's no-growth contract needs a marker-carrying substrate — its established position is after the e2e. The markers now exist (this run's journey just re-created them). Completing the sequence:
**The full sequence is GREEN.** The sprint now has two findings (the mypy gate + the cross-universe cache fix). Updating the plan with the M2, then the remaining matrix:
The script died before writing (the plan says 862, the actual is 860). Redoing the patch with corrected numbers:
The plan's updated. Running the vitest + coverage re-runs, and preparing the capture scripts meanwhile:
Vitest 783/783 + coverage green. Now the e2e:full ALONE (the substrate-reset first — riding the compactor fix):
**e2e 49/49 ✓.** Now the remaining gates (build, CSP, audit) and the captures:
**Full matrix complete.** The captures (408-415):
All pixel-verified. The `.env.example` note + the docs truth pass:
Now the docs patcher (CLAUDE, AGENTS, README, SKILL, PAD, ci.yml, DEPLOYMENT, API guide):
Now the AGENTS E2E bullet, the worklog, and the session-132 log:
Now the P57 report:
Pre-commit verification — the intended file set:
Exact intended set (32 files). The three commits:
Three commits, tree clean. The push via the SSH wrapper:
paramiko was lost with the host. Using ssh-keygen for the fingerprint instead:
The wrapper works (the shim + the remote check ✓). Re-materializing for the real push:
The auth pre-flight failed — checking the shim and the ssh availability:
The shim is paramiko-backed and paramiko is gone with the host. Installing it:
paramiko installed. Re-materializing and pushing:
**Push verified** — remote @ `f7def8e7` == HEAD, fingerprint matching. Shredding the key and writing the post-push raw logs:
**P57 sprint (session 132) delivered and pushed to `main`** — remote verified at `6debb431` == local HEAD, tree clean, all keys shredded.

## What was done this cycle

**Workspace & environment — the FULLY-RESET path (the first complete loss since P49):** the recycle took the clone, the venv, node_modules, Redis and the PG binaries — but the PG **data directory survived** and was **repaired**: 12 emptyable runtime subdirectories recreated (the rug-pull deleted them while postgres ran), the stale `postmaster.pid` removed, the WAL replay clean — **the databases, the roles and the demo substrate survived intact**, restored to the canonical 12/0/1417.00. Redis reinstalled rootless per DEPLOYMENT §5, the venv + node_modules + chromium-1208 rebuilt, the stack up, and every baseline gate reproduced exactly (1199P · 783/783 · 49/49 e2e · 17/17 · 13/13 · ruff 148/73). This repair is now a documented sub-path in DEPLOYMENT §3.

**The audit found two defects, both closed:**
- **BE-P57-M1 — the mypy gate, the register's 20-sprint standing precondition closed with a real artifact.** The tooling existed all along (mypy 1.19.1, strict, the django/drf plugins, the Makefile's own `typecheck` target) but was never run to a policy: **measured 1894 errors / 122 files** (full tree), **898 / 79 files** on the production scope. The gate: `scripts/mypy_ratchet.py` (the shrink-only pin — exit 0 at ≤ baseline, exit 1 naming the growth) + `make lint-mypy` + a new CI step; the **first slice: config/ annotation-clean** (with the three documented pyproject suppressions), **the pin 898 → 860**. The standing probe runs 3/3 — its S2 **proves the gate's teeth by execution** (an injected type error flips it to FAIL; a gate that cannot fail is not a gate). The ruff semantic batch is now unblocked.
- **E2E-P57-M2 — the compactor's dashboard-cache invalidation was a cross-universe no-op, found mid-sprint.** The CACHES default is Redis db 1 while the dev stack's runserver convention runs db 0; the compactor's spawn env carried no REDIS_URL — the delete landed where the server never reads, so the p53's post-compaction mirror read a stale drift-era entry (deterministic on the fresh-empty-Redis host, 3 reproductions — **the recovered hosts' earlier passes were TTL timing luck**). Fixed by the compactor's raw sweep of the `:1:dashboard:{org}` key in **both** universes; the exact failing sequence now green end-to-end.

**The verdicts you asked for:**
- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — 17/17 (the 82nd/83rd settlements, on the rebuilt stack) + the `translate` probe PASS.
- **Vitest + Playwright: in place and current, no changes required this sprint** (the sprint is backend-gate-side; 783 specs / 93 files + 49 e2e, all green).
- **`.env.example`: zero drift** — the P57 surfaces read only the same DB_*/REDIS_URL the dev stack always did; the note is in the commit.

**Full matrix on the remediated tree:** 1199P · 783/783 + the coverage ratchet · 49/49 e2e ALONE · tsc 0 · eslint 0E/0W · `make lint-mechanical` 0 · **`make lint-mypy` 0 at 860** · ruff 148/73 · rls 13/13 · CSP 5/5 · npm audit 0 · the P46–P57 probes all PASS.

## Key deliverables (all pushed)

- [REMEDIATION_PLAN_2026-11-30_P57.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-30_P57.md) + [REPORT](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-30_P57_REPORT.md) · [session_132 log](/home/z/my-project/ledgersg/docs/session_132.md) (+ raw logs 133/134) · [worklog.md](/home/z/my-project/ledgersg/worklog.md)
- [the mypy ratchet](/home/z/my-project/ledgersg/scripts/mypy_ratchet.py) + [the P57 probe](/home/z/my-project/ledgersg/scripts/p57-probe-mypy-gate.py) + [the compactor fix](/home/z/my-project/ledgersg/scripts/compact_demo_substrate.py)
- Screenshots 408–415 in `docs/screenshots/` — pixel-verified on the reset canonical state
- [DEPLOYMENT.md](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) updated (the P57 note + the new PG-repair block); [API_CLI_Usage_Guide.md](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) validated live with the P57 Addendum (zero API surface changes — no version bump); README/CLAUDE 2.58.0/AGENTS/SKILL 2.44.0/PAD 3.47.0/ci.yml (the mypy CI step) rolled forward.

4 commits on `main` (the gate+fix → the screenshots → the docs → the session logs), pushed via the SSH wrapper — one fresh-host gap surfaced and closed on the way (the paramiko-backed shim needed paramiko reinstalled). The wrapper verified the remote ref each time; the operator key was shredded (3-pass overwrite) after each use.

**Suggested next:** the ruff UP batch (now unblocked — sprint-by-sprint under the mypy ratchet), INFO-48-1, INFO-48-2, or the tests/-tree E501×73.
