# Session 206 — the P93 sprint log

**The brief:** the standing sprint template + the NEW containerization
brief (improve/enhance the Docker backend deployment: compose,
Dockerfile, the docker script, the health check — PostgreSQL + dev
databases + Redis + the API, frontend excluded, agent-facing). The
corpus now includes session_205 — the P92 transcript the user committed
after the push. The P93 register inherited from P92: the SECURITY
DEFINER read functions + the standing F-13 remainder.

**The environment (the SURVIVING-STACK re-entry):** the stack came back
alive again — PG 17, Redis, both dev servers, both databases at the
full P92 state. `git pull` brought session_205 and the sprint began at
the P92 HEAD. Every P92 baseline number reproduced BEFORE any change:
pytest **1413 ×2** (92.56s + 105.43s) · vitest **exit 0** (845 expected;
the tail cut the count line — the POST-change run captured it in full)
· e2e:full **63/63 (4.7m)** · tsc 0 · eslint **0/0** · ruff **0
tree-wide** · mypy **596/823** · mobile-nav **17/17** — no live product
defect.

**The audit (BEFORE any change):** the four Docker surfaces read in
full against the repo's own contracts — the runbook §3 role model, the
schema §15 app-roles + the FORCE-RLS loop, `config/settings/testing.py`'s
environment-read DB_NAME, celery's reality (config/celery.py + the
pinned dependency), the health endpoint's shape, every doc surface
naming Docker. **The findings:** the compose provisioned ONE database
(test_ledgersg_dev had nowhere to live — the P62 doctrine broken on the
container path); the health check was a 29-line single-service stub
dying without a daemon; the "docker" script was a bare-metal
/opt/venv/nohup PID manager that never invoked docker; the docs left
the route unusable (AGENTS/CLAUDE with ZERO docker-compose mentions).
**No Docker daemon in the sandbox** — the P11 honesty, updated: the
verification is the standing static/stack gate + bash -n + the
self-test; the live build-and-boot proof is registered. The register
re-verified honest (the eighth sweep): no endpoint reads
audit.event_log.

**The plan:** `docs/REMEDIATION_PLAN_2026-12-04_P93.md` — written and
validated against the live tree BEFORE execution (the RED
preconditions verified: no docker-initdb/, no .dockerignore, no
`docker compose` in the script, no --self-test, no exit-2 path).

**The execution (TDD RED-first):** T1 — the NEW standing gate
`test_docker_backend_stack_p93.py` (5 tests): RED 4/5 (the compose's
service-set/env contract already passed) → the fixes (the compose's
02-test-db.sh mount; the NEW docker-initdb/02-test-db.sh; the NEW
.dockerignore; the health-check rewrite with the 0/1/2 exit contract +
the --self-test; the orchestrator rewrite to v2.0.0) → GREEN 5/5 (192
in the security tree). Three gate iterations on the way (the
HEALTHCHECK line-span, the daemonless-skip shape, the case-label/
provenance-comment matching) — each fixed in the gate or the file with
the behavior verified live (self-test PASS; daemonless exit 2 on both
the health check and the script; help renders). T2 — the corpus
manifest MOVES: backend 1413 → **1418**, badge 2321 → **2326**, the six
surfaces in the same commit. T3 — the docs batch (DEPLOYMENT's Docker
route expanded to the full walkthrough + §16's P93 entry; the runbook's
§8 post-P93 + the §9 daemonless-Docker row; CLAUDE 2.91.0 with THE
CONTAINER PATH; AGENTS P93; README's Docker section rewritten with the
contained path first; the API guide 3.27.0 + addendum; both posters;
worklog; session_206; the `.env.example` sweep re-verification — zero
drift).

**The gate (POST-change, all green):** pytest **1418P/0F/0S ×2** ·
vitest **845/845 (101 files)** · tsc 0 · eslint 0/0 · ruff 0 tree-wide ·
mypy **596/823** · e2e:full **63/63** · mobile-nav **17/17** +
translate re-proven POST-change (the THIRTIETH consecutive sprint, no
TailwindCSS v4 bug) · the corpus gate 4/4 · the stack gate 5/5 · the
brief gate 4/4 · the schema-doc gate 4/4 · the runbook truth gate 5/5 ·
the p83 probe 9/9 · the env sweep zero drift · npm audit 0 +
pip-audit 0 · **8 screenshots (752-759)** pixel-verified via the
canonical pair (the substrate compactor first; no suite overlapped the
capture).

**The push:** the full change set (the stack gate + the compose mount +
the initdb bootstrap + the .dockerignore + the health-check rewrite +
the orchestrator rewrite + the manifest + the docs batch + the plan/
report/this log + the screenshots) committed to `main` and pushed via
the SSH wrapper per the repo's own skill — no new branch, per the
standing instruction.

**The P94 register (handed forward):** the SECURITY DEFINER read
functions (still honestly unmotivated — the eighth consecutive
re-verification) + the standing F-13 remainder (lfs/archive/submodule
— the third-rail class) + the live Docker build-and-boot proof on a
daemon-equipped host.
