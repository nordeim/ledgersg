I'll start executing this comprehensive task. Let me first set up my TODO plan and check the workspace state.
Workspace survived at P93 HEAD with all services up. Pulling the latest.
session_207 confirmed as the P93 transcript — this is the **P94 sprint**, with the brief: improve/update the P93 Docker surfaces (compose, initdb, script, health check). Kicking off the baseline.
Static gates all green. Now the P94 audit — checking the beat question and re-reading the surfaces for genuine improvement targets.
Beat is real (`CELERY_BEAT_SCHEDULER = DatabaseScheduler` configured, the pinned scheduler), the env blocks are duplicated (api/celery — a third copy would arrive with beat), and no restart policies exist. The P94 improvement set is clear. Writing the plan.
Plan saved. Now the P94 gate (RED-first):
**RED 5/5 proven**; baseline pytest **1418** + vitest **845/845** reproduced. Applying GREEN — the compose restructure first (anchor + restart policies + beat):
Compose restructured. Now the health check gains beat:
Now the orchestrator: reinit + db + env-driven smoke credentials + header 2.1.0:
Now the initdb guard and the P93 gate's living-contract line:
8/10 — two gate-side asserts need the living-contract treatment (the `[ ! -f` needle and the version bump 2.0.0 → 2.1.0). Fixing the gates:
The heredoc replaces silently no-opped — fixing with direct edits instead:
The `&&` chain short-circuited (ruff exited 1) — the heredoc never ran. Using direct edits:
**T1 GREEN — 197 in the security tree** (5 new), self-test five-service PASS, v2.1.0 help renders, daemonless exit 2. Now T2 — the manifest bump + six surfaces:
The badge arithmetic: 1423 + 845 + 63 = **2331** (my plan's 2328 was a mental-math error — the manifest computes it correctly). Fixing the three surfaces:
T2 GREEN (22 gates). Now T3 — the docs batch, starting with CLAUDE 2.92.0 and AGENTS:
Now the worklog P94 entry and session_208:
Static gates green POST-change. Writing the P94 report while the suites run.
POST-change pytest run 1: **1423 ✓**. Waiting for run 2 + vitest.
POST-change pytest ×2 **1423 ✓**, vitest **845/845 ✓**. Capture window — compactor first, then 760-767:
The capture script derived **768-775** (the formula: 640 + (208−192)×8 = 768 — my 760-767 was another arithmetic slip, and the script's derived numbering is canonical). Correcting every doc that carries the wrong range:
All docs corrected; the files on disk are 768-775. Translate probe + POST-change e2e:full:
Translate **PASS** ✓ (the 31st consecutive sprint), e2e at 18/63. Waiting for completion.
**POST-change e2e:full 63/63 ✓**. Final audits, then commit + push.
Committed `c512c92f`. Now the push — shim + key + dry-run first:
The **P94 sprint is complete** — committed as `c512c92f` to `main` and pushed to `git@github.com:nordeim/ledgersg.git`, remote ref verified via keyless HTTPS (`c512c92f == local HEAD`), the SSH key shredded, the shim removed, tree clean.

## What this session did

**Environment (surviving-stack re-entry)** — the stack came back up intact (PG 17, Redis, both dev servers, both DBs at the full P93 state); the `git pull` brought `session_207.md`. Every P93 baseline number was reproduced before any change: **pytest 1418 ×2 · vitest 845/845 · tsc/eslint/ruff 0 · mypy 596/823 · p83 9/9 · env sweep zero-drift · mobile-nav 17/17** — no live product defect.

**The audit (the improvement brief over the P93 Docker surfaces): the contained stack was half-configured.** The compose shipped HALF the documented celery serving pair (worker only, while `CELERY_BEAT_SCHEDULER` pins the DatabaseScheduler and DEPLOYMENT §10 documents worker + beat); the api/celery env blocks were line-identical duplicates; no restart policy on any service; the orchestrator taught three workflows it could not command.

**The remediation (TDD RED-first — the new gate RED 5/5 → GREEN, per the [P94 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-04_P94.md))**:
- **The serving pair completed**: the compose gains the **beat** service (the DatabaseScheduler inherited, never overridden — the gate forbids a `--scheduler` override; depends on db healthy).
- **The env defined once**: the `x-backend-env` YAML anchor replaces the duplicated blocks — pinned statically (no literal credential lines in the service blocks) AND proven to resolve (the parsed env carries the full contract for api/celery/beat).
- **Restart policies**: `restart: unless-stopped` on all five services.
- **The orchestrator v2.1.0**: `reinit` (the down -v footgun made deliberate), `db [database]` (the psql exec the docs teach), and `SMOKE_EMAIL`/`SMOKE_PASSWORD` env-overridable smoke credentials.
- **The initdb guard**: a missing schema mount fails fast with a clear message; the both-database landing echoes into `docker compose logs db`.
- **The standing gates**: `test_docker_backend_stack_p94.py` (5 tests) + the P93 gate's living-contract constant — **197 green** in the security tree; self-test PASS (five-service), daemonless exit 2, help v2.1.0 all verified live.
- **The corpus manifest moved**: backend **1418 → 1423**, badge **2326 → 2331**. The plan's 2328 badge figure was an arithmetic slip — the manifest's own computation is authoritative and the corpus gate caught every surface carrying it: **the P84 doctrine proven live**.

**Mobile navigation** — **17/17 + translate PASS, the 31st consecutive sprint with no TailwindCSS v4 bug**. The vitest (845/845) and Playwright (63/63) suites remain configured and green; no manufactured frontend tests (the honest statement is in the plan/report).

**Docs** — [P94 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-04_P94_REPORT.md), DEPLOYMENT (the five-service route walkthrough + §16 P94 entry), the runbook §8 post-P94, CLAUDE 2.92.0, AGENTS P94 block, README (five-service Docker walkthrough + the P94 milestone), API guide 3.28.0 + addendum, both posters (1423/2331/94), [worklog](/home/z/my-project/ledgersg/worklog.md), session_208, `.env.example` re-verified zero-drift, and 8 pixel-verified screenshots (768–775 — the script-derived numbering; my plan's 760-767 was the same arithmetic-slip class, corrected in all 8 docs) in `docs/screenshots/`.

**Final gate (all POST-change, all green)**: pytest 1423P/0F/0S ×2 · vitest 845/845 · e2e:full 63/63 · tsc 0 · eslint 0/0 · ruff 0 · mypy 596/823 · mobile-nav 17/17 · P94/P93/corpus/brief/schema-doc/runbook gates · p83 9/9 · npm audit 0 · pip-audit 0. The P95 register (SECURITY DEFINER read functions — 9th sweep; F-13 third-rail; **the live Docker build-and-boot proof against the five-service stack on a daemon-equipped host**) is handed forward in all governing docs.
