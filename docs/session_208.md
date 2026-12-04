# Session 208 — the P94 sprint log

**The brief:** the standing sprint template + the improvement brief over
the P93 Docker surfaces (`docker-compose.yml`, the initdb bootstrap, the
orchestrator, the health check — PostgreSQL + dev databases + Redis +
backend API, frontend excluded, agent-facing). The corpus now includes
session_207 — the P93 transcript the user committed after the push. The
P95 register inherited from P93: the SECURITY DEFINER read functions +
the standing F-13 remainder + the live Docker build-and-boot proof.

**The environment (the SURVIVING-STACK re-entry):** the stack came back
alive — PG 17, Redis, both dev servers, both databases at the full P93
state. `git pull` brought session_207 and the sprint began at the P93
HEAD. Every P93 baseline number reproduced BEFORE any change: pytest
**1418 ×2** · vitest **845/845 (101 files)** · tsc 0 · eslint **0/0** ·
ruff **0 tree-wide** · mypy **596/823** · mobile-nav **17/17** · the env
sweep **zero drift** · the p83 probe **9/9** — no live product defect.

**The audit (BEFORE any change):** the four P93 Docker surfaces
re-audited against the repo's own configuration. **The findings:** the
compose shipped HALF the documented celery serving pair (the worker
only, while `CELERY_BEAT_SCHEDULER` pins the DatabaseScheduler at
base.py:295 and DEPLOYMENT §10 documents worker + beat); the api/celery
env blocks were line-identical duplicates; no restart policy on any
service; the orchestrator taught three workflows it could not command
(the down -v footgun, the psql path, hardcoded smoke credentials). The
ninth register sweep honest: no endpoint reads audit.event_log.

**The plan:** `docs/REMEDIATION_PLAN_2026-12-04_P94.md` — written and
validated against the live tree BEFORE execution (the RED preconditions
verified: no beat service, no anchor, no restart lines, no reinit/db,
no SMOKE_EMAIL, no initdb guard).

**The execution (TDD RED-first):** T1 — the NEW standing gate
`test_docker_backend_stack_p94.py` (5 tests): **RED 5/5** → the fixes
(the compose's beat service + the x-backend-env anchor + restart
policies ×5; the health check's beat sweep + the five-service self-test
fixtures; the orchestrator v2.1.0's reinit/db/env-driven smoke
credentials; the initdb guard + echoes; the P93 gate's living-contract
constant) → **GREEN: P94 5/5 AND P93 5/5** (197 in the security tree).
Three gate-side iterations on the way (the `[ ! -f` needle, the
version-pattern generalization, the ruff import/E501/F541 fixes) — each
fixed and re-proven live (self-test PASS; daemonless exit 2; help
renders v2.1.0). T2 — the corpus manifest MOVES: backend 1418 →
**1423**, badge 2326 → **2331** — the plan's 2328 figure was an
arithmetic slip (1423+845+63 = 2331); the corpus gate caught it
immediately (the README intro line + the PAD row carried the slip until
the manifest's own computation corrected it — the doctrine works). T3 —
the docs batch (DEPLOYMENT's route block five-service update + §16's
P94 entry; the runbook §8 post-P94; CLAUDE 2.92.0; AGENTS P94; README's
Docker rows + the P94 milestone; the API guide 3.28.0 + addendum; both
posters; worklog; session_208; the `.env.example` sweep re-verification
— zero drift).

**The gate (POST-change, all green):** pytest **1423P/0F/0S ×2** ·
vitest **845/845 (101 files)** · tsc 0 · eslint 0/0 · ruff 0 tree-wide ·
mypy **596/823** · e2e:full **63/63** · mobile-nav **17/17** +
translate re-proven POST-change (the THIRTY-FIRST consecutive sprint,
no TailwindCSS v4 bug) · the corpus gate 4/4 · the P94 gate 5/5 · the
P93 gate 5/5 · the brief gate 4/4 · the schema-doc gate 4/4 · the
runbook truth gate 5/5 · the p83 probe 9/9 · the env sweep zero drift ·
npm audit 0 + pip-audit 0 · **8 screenshots (768-775)** pixel-verified
via the canonical pair (the substrate compactor first; no suite
overlapped the capture).

**The push:** the full change set (the P94 gate + the compose/health-
check/orchestrator/initdb improvements + the P93 living-contract line +
the manifest + the docs batch + the plan/report/this log + the
screenshots) committed to `main` and pushed via the SSH wrapper per the
repo's own skill — no new branch, per the standing instruction.

**The P95 register (handed forward):** the SECURITY DEFINER read
functions (still honestly unmotivated — the ninth consecutive
re-verification) + the standing F-13 remainder (lfs/archive/submodule
— the third-rail class) + the live Docker build-and-boot proof on a
daemon-equipped host.
