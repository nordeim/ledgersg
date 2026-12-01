The repo exists. Let me refresh it with git pull.
The workspace is refreshed (fast-forward to `cd3f854d`, P67 complete + session_155 added). Let me set up the task plan and start reading the core documents.
AGENTS.md 顶部区域确认了 P67 已完成（零跳过测试套件，1236 个通过）。让我先读完 `CLAUDE.md`，然后继续处理其余的核心文档。
Core docs are understood. Now the P67 cycle status docs:
Now the worklog.md latest entry (P67):
P67 is fully understood. This session is P68 / session_156. Now let me check the environment state (what survived the recycle) — Mark task 2/3 progress.
Environment mostly survived: PG (binaries+data), venv, node_modules, and servers on :8000/:3000 are alive. Let me verify details — PG running state, Redis location, and :8001.
Full-survival recycle confirmed: PG up, Redis alive (from Nov30), :8001 → 200, :3000 → 307. Let me check :8000 and Redis PONG:
Redis PONG. Now reset the substrate to canonical and reproduce the P67 baseline (the standing convention — every P67 number exactly BEFORE any change):
Substrate is canonical. Now reproduce the P67 baseline matrix. Let me locate the gate commands:
All gates located. Reproducing the P67 baseline — starting with the mobile-nav standing concern:
Mobile-nav 17/17 PASS (fifth consecutive sprint, no Tailwind v4 bug). Now the translate probe + rls_smoke:
rls_smoke 13/13. Now the p62/p63 probes + lint gates:
All lint gates green. Now the full backend suite (expecting 1236P/0S):
Backend exact: **1236P/0S**. Now the web gates:
Vitest 786/786 (94 files) — exact. Now e2e:full (needs the E2E_DEMO_* trio per DEPLOYMENT §9):
e2e:full 53/53 — exact. Now build:server + prod-CSP 5/5:
prod-CSP 5/5. Now the coverage ratchet + the no-backend CI shape (requires stopping both backends):
CI-shape 15P/38S — exact. **Full P67 baseline reproduced.** Now re-daemonise the backends:
The app-role password differs. Let me reset it as the PG superuser and re-daemonise:
Both backends re-daemonised (8000: 200 dev role; 8001: 200 app role, rls_smoke 13/13). **The full P67 baseline is reproduced exactly.** Now the Mode C audit — first the repo's skills catalog:
Now the Mode C audit. Let me investigate the standing register's suggested-next items — INFO-48-1/48-2 and the e2e marker-reuse follow-ups:
The :8000 backend died (the re-daemonised job got reaped). The convention mentions a "double-fork daemonizer" — let me find it:
:8000 re-daemonised via double-fork (pid 6091). Now run the p46 marker-reuse probe:
Marker-reuse probe PASS. Now re-daemonise :8001 properly via the double-fork daemonizer with app-role env:
Both backends stable. Now hunting for fresh findings — first the recent P67 test-layer changes, then a systematic sweep:
P67's test-layer work is verified solid. Now the fresh hunt — the natural continuation: **the same dead/vacuous-skip classes on the FRONTEND suites (vitest + playwright)**. Let me probe:
All e2e skips are the sanctioned conditional shape. Now the vacuous-shape probe over the web suites — an AST walk for test bodies with zero assertions:
Web suites are clean of vacuous shapes. Now let me check the schema-file drift noted in session_155 (live policy vs database_schema.sql — the SQL-First source of truth):
No drift on audit.event_log — the live DB matches the §19 end state. But that session note suggests a systematic check: does the whole live DB match the shipped schema file? Let me load the schema into a scratch DB and diff all policies:
Only 4 policies in total? That's suspicious — every tenant table should carry RLS policies. Let me inspect:
All 99 RLS policies identical. Now the full object-surface diff (pg_dump schema-only, both DBs):
Only the random pg_dump restrict token differs — the schema surface is IDENTICAL (the SQL-First contract holds). Cleaning up and continuing the hunt:
CI wiring is solid — the P67 gate rides the backend-tests step automatically. Now validating the vitest + playwright configs (the user's standing ask):
Both test suites validated present + CI-wired (no gap). Now let me find the exact "e2e marker-reuse follow-ups" register:
The marker-reuse follow-ups are closed (probe PASS). Let me hunt in the user's standing validation surface — the API guide against the live API:
The API guide is addendum-stacked and stable. Let me hunt for dead/orphaned frontend source files (an unaudited surface):
The probe has a bug — `ast.parse` fails on TSX files and `continue`s before the text scan. Let me fix it:
8 unreachable files. Let me verify each — are they referenced anywhere (including tests, configs, dynamic imports)?
Key findings from the reference graph: `invoice-form` is dynamically imported (my regex missed it → its subtree is reachable), and `proxy.ts` is the Next.js 16 middleware convention (not an orphan). But **match-suggestions.tsx is only imported by its own test**. Let me verify:
Confirmed — **match-suggestions.tsx is dead production code** (only its test imports it). Let me trace its history and the backend counterpart:
The component landed 2026-03-06 (pre-remediation scaffold era) and was **never wired** — no consumer, no backend endpoint. Let me check whether its sibling components from that commit are wired (to size the finding):
Only match-suggestions is truly dead. Let me hunt the next "suite health" class — tautological assertions (the natural continuation: P66 dead skips → P67 vacuous skips → P68 can't-fail assertions):
Clean again — the suite's health classes are exhausted. Let me live-validate the API guide's curl examples (the standing ask) and run the .env zero-drift sweep:
The API guide is addendum-stacked and last live-validated in P57. Let me run the live re-validation walk now (login → orgs → documents → aged → dashboard):
API surface is byte-stable end-to-end. Let me run a backend service-layer dead-function sweep (P32 closed 3 dead seams — a re-walk may find more):
8 candidates — let me verify each for string-dispatch false positives (model validators, serializer references):
All 8 are genuine dead service-layer code (zero references anywhere). Let me check docs references and their landing era, then look at the remaining candidates (the whole picture):
The P0 audit itself registered this dead-code class (L-06) but only "de-phantomed" — never deleted. Let me size the full finding:
`Money` is test-only production code and `py-moneyed` is a declared-but-never-imported dependency — exactly the P0 audit's L-06 finding, still standing. Let me verify the inclusive-GST path really doesn't need the dead helper:
The live GST paths use `calculate_line_gst`/`calculate_document_gst` — the inclusive variant is dead. Let me check for a lockfile before planning the dependency removal, and size the Money class:
No lockfile — the pyproject edit is self-contained. Let me run the symmetric check on the web's package.json dependencies (the py-moneyed class on the npm side):
Most are conventional false-positives — but `next-themes` looks genuinely unused. Let me verify:
**`next-themes` is dead too** — the npm sibling of py-moneyed. The finding set is now coherent. Let me check the last details — docs references and the Money test count:
The audit's finding set is complete. Now the standing sweeps — .env.example zero-drift and DEPLOYMENT §7 numbers:
The finding set is solid. Let me check the final mechanics — pytest collection scope and the match-suggestions test count:
The audit is complete with a coherent, register-backed finding set. Now writing the P68 remediation plan (following the P67 plan structure):
Plan saved. Now T1 RED — the backend standing gate. Let me first study the P67 gate's self-test pattern to mirror the convention:
Now writing the P68 backend gate (T1 RED-first), following the P66/P67 convention:
The gate has leftover clutter in `_service_modules` and a wrong REPO_ROOT. Let me fix it cleanly:
RED for the right reason — but only 6 of 8 flagged (2 masked by token mentions elsewhere). Let me check where:
The gate's own self-test fixtures mask the real dead names — the self-contamination class. Fix with synthetic names:
**RED for exactly the right reason — all 8 flagged, self-tests 8/8 green.** Now T2 — the deletions. Let me read each dead method's exact span:
Now `get_f5_json` in return_service.py and the two tax_code_service methods:
`ruff format` touched unrelated regions — not surgical. Let me revert and redo only the deletions:
Pure deletions now (153 removed, 0 added). Just the now-unused `Any` import to fix:
Now the three private transmission helpers:
The attributes are used directly at real call sites — only the accessors are dead. Deleting them (lines 510-521):
Now the Money class + its tests, and the py-moneyed dependency:
All Money-class tests removed; the live money() function tests stay. Now py-moneyed:
`manage.py check` clean (only the pre-existing documented W001). Now the full suite with the deletions + new gate:
12 failures — let me diagnose:
The RLS tests connect as `ledgersg_app` with a specific password — I changed it earlier when re-daemonising. Let me find the expected password:
The tests rely on the documented dev default password. My re-daemonisation changed it — let me restore the documented default:
**1238 passed / 0 failed / 0 skipped** — GREEN. (1236 − 7 Money tests + 9 gate tests = 1238.) Now the lint gates + mypy ratchet on the changed tree:
The deletions shrank mypy 859→849. Re-pin DOWNWARD per the ratchet convention:
Backend T2 complete. Now T3 RED — the web orphan-graph gate:
**RED for exactly the right reason** — `match-suggestions.tsx` flagged, self-tests green. Now T4 — the deletions:
783/783 (786 − 6 + 3 gate tests). Now the coverage ratchet + build:
The coverage ratchet caught a real consequence: match-suggestions WAS test-covered (unrendered but exercised) — its deletion shrank the app tier's measured surface below the floor. Let me get the exact measured values:
Exactly 2 tiers off by the deleted dead file's covered lines. Re-pinning at floor(measured) — the P65 convention tracking the shrunken surface:
Coverage gate GREEN at the re-pinned floor. Now build:server + prod-CSP + e2e both modes:
e2e:full 53/53. Now the no-backend CI shape:
Both backends back. Now the standing probes on the remediated tree:
1238P twice. Vitest twice + npm audit:
All gates green. Completing the matrix — ruff production + tests E501:
Now the screenshots — using the session_154 capture script as the template:
Creating the session_156 capture script (screenshots 496–503):
All 8 captured with DOM truths. Now the pixel verification (the standing convention):
All pixel-verified. Now the docs batch — starting with the .env.example zero-drift sweep:
Zero drift confirmed (16 decouple reads + 2 framework keys = the 18-key template). Appending the P68 entry:
Now DEPLOYMENT.md §7 count + §16 revision entry:
Now updating DEPLOYMENT.md — §7's expected count + §16's P68 revision entry:
DEPLOYMENT.md updated. Now the API guide P68 addendum (prepended to the addendum stack):
Now the corpus truth pass — README badge (2075 = 1236+786+53 → **2074 = 1238+783+53**):
The Test Suite Breakdown section carries stale P4-era counts (1199/779/48, "2,026 tests") — the P6x passes updated the badge but left this table. Part of the P68 truth pass — updating honestly to the live measured numbers:
Now the status rows + the P68 milestone section:
Now the P68 milestone section in README:
README done. Now the corpus headers — CLAUDE.md first:
Now AGENTS.md — the status header prepend:
AGENTS.md done. Now ledgersg_SKILL.md + PAD:
Now the P68 report:
Now the session_156 log:
Now the worklog.md entry (prepended):
All docs done. Now the final verification — full changed-file set + one last full-suite run:
Final tree verified. Now the commits — following the P67 4-commit convention:
Tree clean, 3 commits on main. Now the SSH-wrapper push — reading the runbook first:
The paramiko shim exists at `/home/z/my-project/bin/ssh` but isn't on PATH. Fixing:
Dry-run green (fast-forward `cd3f854d..a516e27a`). Now the real push:
Push verified (remote == local HEAD `a516e27a`, main branch only), operator key shredded. Copying deliverables to download/:
All tasks complete. Final state verified — here's the wrap-up:

## P68 Remediation Sprint — Complete ✅

**Pushed to `main` at `a516e27a`** (remote verified == local HEAD via the SSH wrapper; operator key shredded after use; no new branches — 3 commits to main). The environment survived almost fully this recycle (repo, PG, Redis, venv, node_modules, :3000 web server; only the two backends were re-daemonised), and every P67 baseline number was reproduced exactly **before** any change (pytest 1236P/0S · vitest 786/786 · e2e 53/53 · mypy 859/859 · mobile-nav 17/17 + translate PASS · RESET OK 12/0/1417.00).

### What this audit found and closed
**The dead seam — the P0 audit's L-06 register ("Delete; one money type only"), standing for 47 sprints, on BOTH stacks**, every item proven dead by the session's own live reference sweeps: 8 zero-reference service-layer methods (`calculate_tax_inclusive_gst`, `validate_gst_precision`, `get_f5_json` — the L-06 item itself, `validate_tax_code_for_invoice`, `get_current_gst_rate`, + 3 private `TransmissionService._get_*` helpers), the test-only `Money` class, the never-imported `py-moneyed` and `next-themes` dependencies, and the never-rendered `match-suggestions.tsx` component. Two new standing gates pin the class RED-first: the backend whole-tree reference walk (RED 8 → GREEN 0) and the web import-graph reachability gate (RED 1 → GREEN 0). The suite moves **1236P/0S → 1238P/0S** (two runs); vitest 786 → 783; the mypy ratchet re-pinned DOWNWARD 859 → 849.

### Your standing concerns
**Mobile navigation: working as expected, no TailwindCSS v4 bug — the fifth consecutive sprint of live proof** (17/17 audit incl. the v4 space-y trap check, translate probe PASS, e2e 53/53). Vitest/Playwright suites: validated present and CI-wired. A new audit dimension this session: the schema-vs-live drift check — all 99 RLS policies and the full pg_dump surface **byte-identical** against a fresh schema load (the SQL-First contract holds). The stale P4-era README Test Suite Breakdown was also brought to the live numbers (badge now **2074 = 1238 + 783 + 53**).

**Deliverables** (committed under `docs/`): [P68 plan](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-01_P68.md) · [P68 report](/home/z/my-project/download/REMEDIATION_2026-12-01_P68_REPORT.md) · [session-156 log](/home/z/my-project/download/session_156.md) — screenshots 496–503 in `docs/screenshots/`, updated worklog/DEPLOYMENT/API-guide/.env.example/corpus, all pushed.

Suggested next: INFO-48-1/48-2 (the migration-weight product decisions) or the outdated-package register (Django 6.0.10 → 6.1.3) as its own decision.
