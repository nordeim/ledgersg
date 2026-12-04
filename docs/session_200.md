# Session 200 — the P90 sprint log

**The brief:** the standing sprint template, continued (the corpus now
includes session_199 — the P89 transcript the user committed at
`2a4f07f0`). The P90 register inherited from P89: the SECURITY DEFINER
read functions + the standing F-13 remainder.

**The environment (the SURVIVING-DATA recovery path — the sprint's own
live find):** the recycle wiped the repo tree, the venv, node_modules
and the Redis build, but the PG data directory survived HALF-ALIVE (the
P39 class: the empty housekeeping subdirs lost). The first start died
on `pg_notify`, then (dirs recreated) the end-of-recovery checkpoint
died on `pg_logical/snapshots` — the standard set recreated
(`pg_notify pg_serial pg_snapshots pg_stat_tmp pg_replslot pg_tblspc
pg_twophase` + `pg_logical/snapshots` + `pg_logical/mappings` +
`pg_commit_ts` + the `pg_multixact` pair) and WAL recovery finished on
its own: BOTH databases intact (`ledgersg_dev` 45 tables / 103 policies
— the full P89 state with the Django framework tables;
`test_ledgersg_dev` 39 tables; both roles) — zero data loss, no schema
reload. The stack rebuilt per DEPLOYMENT §2-§11 (Redis 7.2.5 from
source +PONG, the venv, node_modules, chromium-1208 after
`npm install` resolved 1.58.2 — the cached 1200 was the classic trap
the runbook already names). This non-destructive recovery is now the
runbook's own §9 row — the gap this session closed in its setup
doctrine.

**The audit (the full-sprint sweep, BEFORE any change):** the complete
P89 baseline reproduced on the fresh clone — pytest **1405 ×2** (91s +
74s) · vitest **845/845 (101 files)** · e2e:full **63/63 (4.7m)** · tsc
0 · eslint **0E/4W** · ruff **3** · mypy **596/823** · p83 probe **9/9**
· env sweep **zero drift** — no live defect. The register re-verified
honest (the fifth consecutive sprint): every `audit.event_log`
reference is an `.emit` writer; no endpoint reads the audit log. The
sweep's own four finds (all test/scaffold/docs — ZERO product code):
the e2e row-scoping defect class, the dead vars, the scaffold ruff
drift, and DEPLOYMENT §9's stale count.

**The plan:** `docs/REMEDIATION_PLAN_2026-12-04_P90.md` — written and
validated against the live tree BEFORE execution (every finding
line-referenced; the serializer's `email` field verified for the fix).

**The execution (TDD RED-first):** T1 — the decoy invitation seeded
via the API into the demo org, the spec run standalone: RED with the
P89 session's EXACT observed failure (`strict mode violation …
resolved to 2 elements` — deterministic at last); the fix scoped every
row assertion to the row carrying the test's own email +
`find((i) => i.email === email)`; GREEN with the decoy STILL PRESENT
(3/3 — cruft-insensitivity live), then the decoy AND a RED-run
leftover withdrawn (the substrate self-cleaning doctrine), then 3/3
clean. T2 — the dead vars removed (incl. the `ownerToken` cascade);
eslint 0/0 + tsc 0 + members.spec 4/4 live. T3 — `ruff --fix` on the
scaffold pair; tree-wide 0; the POST-change pytest ×2 proves inertness.
T4 — the docs batch (DEPLOYMENT §9's 845/101 + the §16 P90 entry; the
runbook's two new §9 rows; CLAUDE 2.88.0; AGENTS P90; the README P90
milestone; the API guide 3.24.0 addendum — the honest no-API-change
statement + the row-scoping convention; both posters; worklog; the
`.env.example` sweep re-verification).

**The gate (POST-change, all green):** pytest **1405P/0F/0S ×2** ·
vitest **845/845** · tsc 0 · **eslint 0/0 (4W → 0)** · **ruff 0
tree-wide (3 → 0)** · mypy **596/823** · e2e:full **63/63 (6.1m)** ·
mobile-nav **17/17** + translate (the TWENTY-SEVENTH consecutive
sprint, no TailwindCSS v4 bug) · the corpus gate 4/4 — **the manifest
does NOT move** (the P84 doctrine's exact no-change case: no
suite-count change anywhere) · p83 **9/9** · env sweep **zero drift** ·
npm audit 0 + pip-audit 0 · **8 screenshots (704-711)** pixel-verified
via the canonical pair (the compactor first; no suite overlapped the
capture — the P89 lesson honored).

**The push:** the full change set (2 e2e specs + 2 scaffold files +
the docs batch + the plan/report/this log + the screenshots) committed
to `main` and pushed via the SSH wrapper per the repo's own skill —
no new branch, per the standing instruction.

**The P91 register (handed forward):** the SECURITY DEFINER read
functions (still honestly unmotivated — the fifth consecutive
re-verification) + the standing F-13 remainder (lfs/archive/submodule
— the third-rail class).
