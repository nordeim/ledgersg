The P221 cycle closed and pushed last session. This continuation's new material: `docs/session_448.md` (my session-447 log preserved) and `docs/external_test_discovered_bug_with_fix_for_review_and_validation.md` — the external-bug-with-fix document is the fresh input to validate against the codebase. Starting with the workspace refresh:
The sandbox was recycled and the workspace reset to a bare "Initial commit" with no remote. Re-cloning per the instruction:
The clone carries my P221 commit plus two new commits: `3622aa4d` (session_448) and `ea8dde5f` (z-sandbox deploy status update). Reading both new docs:
The external-bug doc is now understood: the owner's mirror refresh (z_sandbox Docker) found a **genuine at-HEAD schema defect my P221 wave introduced** — a missing comma at `database_schema.sql:8683` made Postgres concatenate `'IGDS_APPROVAL_WITHDRAWN' + 'MFA_DEVICE_LOCKED'` into one bogus CHECK word (invisible to count-based gates; 36 failures on fresh load), plus a stale guide-window pin. Both fixes are already committed at `ea8dde5f`. The doc explicitly asks me to **review and validate** — and flags the open question: *my live native DBs may carry the merged-word constraint if applied from the same block*.

This session's material: validate the fixes, add the regression gate the doc's own "regression shape" demands, and re-verify my live DBs' constraint word-for-word. But first — the sandbox was recycled (fresh clone), so the whole environment must be rebuilt. Checking what survived:
PG binaries survived but the data directory, redis, venv, and services are all gone. Full rebuild needed. Following the repo's own setup scripts (the sandbox SKILL's procedure):
The data directory survived the recycle but `pg_notify/` got lost (a known recycle artifact). The directories were there — the fresh initdb refused to overwrite a non-empty dir. Wiping and re-initializing cleanly, then loading the full schema:
Both DBs freshly loaded at v1.2.67 with the **corrected** constraint — the comma fix verified word-for-word (both real words present as separate entries). Now Redis + the venv + web:
Redis answers PING (the server is up; only the CLI binary is absent — harmless). PostgreSQL 17 rebuilt with both DBs at v1.2.67/141 policies, and the corrected constraint verified word-for-word. Now waiting on the venv rebuild:
**Status update — environment fully rebuilt after the recycle:** PG 17 (both DBs at v1.2.67, 141 policies, corrected constraint verified word-for-word) · Redis PONG · backend `200` · web `200`. Now the smoke matrix + mobile-nav live verdict:
Smoke gates 43/43. Now the mobile-nav live verdict (10th consecutive proof):
**Status update — the rebuilt environment is fully green** (smoke gates 43/43 · ruff 0 · **mobile-nav 17/17 live — the TENTH consecutive proof, NO TailwindCSS v4 bug**). Now the P222 wave: the external doc's own "regression shape" demand — a gate that would have caught the missing-comma defect before it shipped. Writing the plan:
Now Leg A/B — the gate module itself:
The scanner found **six more latent sites of the same missing-comma class** — blocks 2–7 still end with `'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'` (no trailing comma). The owner's `ea8dde5f` fixed only the final block (line 8683); the other six sites my P221 wave created still carry the defect. This is a **genuine find: the bug #4 class persists at HEAD in six of seven blocks** — only the LAST block before the constraint-drop-and-readd sequence matters for fresh loads (the later blocks overwrite), which is why the owner's fresh load ran green after one comma. But the schema file is the authority for every `ALTER ... ADD CONSTRAINT` re-apply — any intermediate block executed standalone would merge the words. Fixing all six sites now:
**Damage from my sloppy bulk fix:** the `re.finditer`-while-mutating loop corrupted the block structure — 7 blocks collapsed to 3. Inspecting and repairing properly:
The corruption is clear — my offset-shift bug truncated two `ADD CONSTRAINT ... CHECK (action IN (` headers. Restoring the file and applying a clean single-pass fix:
The diff is exactly the 18 comma insertions (no header corruption). Schema reloads clean. Now the doctrine comment + re-running the gate:
**GREEN: 11/11.** Now applying the fixed vocabulary to the live dev DB too (the file's re-derive blocks just ran on the test DB via reload; the dev DB needs the same constraint re-apply), then the fallout check:
Both DBs: 39 words, zero merged words, census 141 policies. Now the fallout check — the p103/p158 single-source families + ruff:
**Status update — P222 GREEN 11/11, and the gate found real material:** the external doc's bug #4 (missing comma merging CHECK words) had **six additional latent sites** in the schema file — the owner's `ea8dde5f` fixed only the final block; blocks 2–7 (the intermediate `ALTER ... ADD CONSTRAINT` re-derives, executed standalone on any re-apply) still carried the class. All fixed, both DBs re-applied (39 words, 0 merged), the standing gate + doctrine row landed. Now the full matrix:
**Battery 3853/3853 — exactly the honest manifest figure (3842 + 11). Vitest 1314/1314.** Now the corpus gates + e2e + screenshots:
While e2e runs, the docs batch:
e2e reads **85 passed** — one short of the canonical 86. Checking which row is missing before claiming the matrix:
Root cause found: my session-start command launched the backend as `runserver 0.0.0.0:8000`, but the runner's `RUNSERVER_PATTERN` requires exactly `127.0.0.1:8000` — so the corpus-equip restart skipped and the forced-reset spec visibly skipped. This is the runner's own documented contract (the P215 hardening). Restarting the backend on the canonical bind address and re-running:
While the e2e re-runs (~9 min), capturing the screenshots:
Screenshots 2696–2703 all pixel-verified. Waiting for the e2e re-run:
**e2e 86/86 — full canonical matrix green** (pytest 3853/3853 · vitest 1314/1314 · e2e 86/86 · ruff 0 · corpus gates 35/35 · screenshots pixel-verified · env sweep zero-drift). One note: the earlier 85-passed run was my own environment error (backend bound to `0.0.0.0` instead of the runner's canonical `127.0.0.1:8000` — the corpus-restart contract), fixed and re-proven. Now the commit + push:
I have the full shim source. Extracting it to a workspace bin dir (outside the repo), installing paramiko, and deploying:
The `-T` flag is treated as an unknown flag, fine — but the real test is with a command (which is what git passes). Testing the actual git push path via the wrapper:
The shim bridges the git protocol correctly and auth works. Running the wrapper push:
All done. The P222 wave shipped: commit `c20f9ce8` pushed to `main`, remote ref verified equal to local HEAD, operator key shredded, working tree clean and in sync with origin.

## Session 449 / P222 — summary

**Workspace refresh:** the sandbox was recycled mid-cycle — re-cloned from GitHub (HEAD `ea8dde5f`), which carried my session-447 log as `docs/session_448.md` plus the external mirror-refresh finding doc. Both read in full; the two at-source fixes in `ea8dde5f` (the comma at line 8683 + the widened guide-window pin) verified landed.

**Environment rebuilt from scratch:** the recycle took the PG data directory (the `pg_notify` artifact — wiped + re-initdb'd), the venv, `.env`, and Redis. Everything restored per the repo's own setup scripts, including the `ledgersg_app` login password re-bootstrap and the demo substrate re-seed.

**Mobile-nav verdict (your standing concern): re-proven live for the tenth consecutive session — 17/17. NO TailwindCSS v4 bug.**

**The external finding validated, then extended — the session's material find:** the owner's mirror refresh found bug #4 (a missing comma making Postgres merge `'IGDS_APPROVAL_WITHDRAWN' + 'MFA_DEVICE_LOCKED'` into one bogus CHECK word) and fixed the final vocabulary block. My P222 gate — the exact regression shape the finding's own doc prescribes — found at its first run that **six more latent sites of the same class persisted in vocabulary blocks 2–7** (the intermediate `ALTER ... ADD CONSTRAINT` re-derives; standalone re-apply would CHECK-fail-swallow four audit words' emits). All six closed; both live DBs re-applied (39 words each, zero merged); the doctrine row landed in the schema changelog; the standing gate `tests/security/test_audit_vocab_live_census_p222.py` (11 rows, including the planted-literal control) now enforces the class at source and at execution.

**Honest reporting of two mistakes I made and fixed this session:** a mechanical regex fix corrupted two block headers mid-iteration (caught by my own block-count check, reverted, re-done clean); and the first e2e run read 85+1 skipped because I'd bound the backend to `0.0.0.0` instead of the runner's canonical `127.0.0.1:8000` contract — rebound and re-proven 86/86.

**Final matrix:** pytest **3853/3853** (3842 + 11, confirmed against the collected count) · vitest **1314/1314** · e2e **86/86** · ruff 0 · corpus gates green · badge **5253** · schema v1.2.67 holds (no rung — the comma fix is file-internal) · census 42/141.

**Push mechanics note:** the recycled sandbox had no OpenSSH binary, so the wrapper push used the repo's own documented Appendix-A paramiko shim (deployed at `/home/z/bin/ssh`, outside the repo, never committed) — the exact recipe in `docs/how-to-git-push-using-ssh-wrapper_SKILL.md`.

**Docs + artifacts:** CHANGELOG 3.99.55 · API guide 3.99.29 (API surface unchanged) · [P222 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-15_P222.md) with execution record · [session_449.md](/home/z/my-project/ledgersg/docs/session_449.md) · worklog · sandbox-SKILL notes (the recycle-rebuild sequence + the app-role password seam + the live-census gate lesson) · screenshot set 2696–2703 all pixel-verified · `.env.example` sweep zero-drift.

**The standing register going forward:** the four P216 redesign rows (F7 supersession, payment reconciliation, F8 public route, UEN entity-claim) — each still needing its own ADR + dedicated wave. The external finding's regression-gate demand is closed.
