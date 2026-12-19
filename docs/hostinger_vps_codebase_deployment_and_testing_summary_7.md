Local HEAD is now d0564123 (P256), one wave past what these docs cover. Reading both summaries in full plus the canonical SKILL procedure.
+1 thought, 2 reads
Now the canonical SKILL — checking its structure and the operational appendices (wipe/refresh/restart runbooks) that the summaries compress.
−23 commands, 12 thoughts, 1 read
$ cd /home/project/Ledger-SG && grep -n '^#\{1,3\} ' docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -140
(73 earlier lines)
1909:# ---------------------------------------------------------------- pid utils
1961:# ------------------------------------------------------------------ checks
2028:# ------------------------------------------------------------------ starts
2326:# start detached (survives SSH logout; single-instance flocked)
2330:# observe / operate
2351:### A.13 Refreshing to a newer upstream in place (the P214 pass, 2026-12-14)
2410:### A.14 The P215 refresh instance (2026-12-14) — patches dropped
$ cd /home/project/Ledger-SG && grep -n '^#\{1,3\} ' docs/hostinger_vps_codebase_deployment_and_testing_status.md | head -60; echo "=== CR doc ==="; grep -n '^#\{1,3\} ' docs/changes_merge_request_with_justifications.md | head -40
(68 earlier lines)
391:# set — socket-dir host (any PG reachable over a Unix socket):
398:## Explicitly NOT proposed for merge
418:## Post-merge VPS follow-through (for the record)
427:# ALLOWED_HOSTS already set in the VPS .env — CR-1 makes it effective
428:# under the development profile with no code change there.
436:## Evidence index
Thought: 1.5s
Now let me read the key operational sections of the SKILL: §0.1-0.2 (identity, quirks), §2 recon, §11 battery, §12 cleanup, §13 survival ops, A.9 restart, A.13 refresh, and the lessons. Also read the status doc §1-§10 briefly. Let me read chunks.
Note SKILL line 560 mentions "4456 passed + this 1 = 4457/4457" — the SKILL has been updated to P256? Let me check. Local HEAD is P256 (4457 backend). The SKILL doc might already be updated for P256 by session 518. Let me check git log for docs and read the SKILL sections.
→Explored: 1 read
$ cd /home/project/Ledger-SG && sed -n '510,660p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(144 earlier lines)

#### What it supervises, and how

| Service | Health check (path that works in-cage) | Stop guard (pidfile + cmdline token) | Restart action |
|---------|----------------------------------------|--------------------------------------|----------------|
| `postgresql` | `psql -h ~/pgrun … SELECT 1` over the Unix socket | `pg_ctl status` (server-managed) | `pg_ctl start`; if running-but-wedged, `pg_ctl -m fast -w restart` |
| `redis` | RESP `AUTH`+`PING` → `+PONG` on `PubIP:16379` | `~/redis/redis.pid`, token `redis-server` | kill, relaunch with `~/.redis_pass` |
Thought: 2.1s
The SKILL has been updated to P256 (4457). Good. Note: the SKILL says pytest 4457, vitest 1343 (161 files) — while P255 summaries say vitest 1343 (165 files). Hmm, "vitest 1343 (161 files)" vs 165 files. The AGENTS.md header says vitest 1343 (165 files). SKILL line 517 says 161 files. Minor inconsistency. Let me check.
Also SKILL says "schema 42 objects / 141 policies" in the end-state paragraph (line 32) — stale vs 48/157. Let me check whether the SKILL has been updated for census. Line 32-33 says "schema 42 objects / 141 policies on the dev DB". That's a stale figure. But there's a gate test_unpinned_surface_truth_p213.py that pins figures. Hmm, but maybe those are pinned only in certain rows. Let me grep for census figures in SKILL.
Let me continue reading key sections: §13 rest, §14 lessons, A.9, A.13. And check the "wipe" appendix — the SKILL seems to only have A.13 (refresh in place) and A.14 (P215 instance). The wipe sequence (P235+) may be documented in the status addenda 13-15 rather than the SKILL appendix. That's a gap worth flagging: the canonical current procedure (wipe) lives only in status addenda + lesson 33-35, not as a first-class SKILL appendix.
Let me grep.
$ cd /home/project/Ledger-SG && grep -n "42 objects\|141 policies\|48 objects\|157 policies\|48/157\|42/141\|45/150\|census" docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -40
(9 earlier lines)
1093:34. **The P242 instance adds three refinements.** (a) The census
1094:    MOVED this wave (42/141 -> 47/151, the P240/P241 tables), so
1132:    Census this wave: 48/157 dev, 50/157 test.
2365:3. **Probe rung markers per DB before applying anything.** The census
2366:   (42/141) does not move across the P207+ rungs, so an object count
2378:5. **Verify after**: markers present on both DBs, census unchanged,
$ cd /home/project/Ledger-SG && sed -n '2351,2452p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(89 earlier lines)
**End of skill.** Companion documents: `docs/DEPLOYMENT.md` (canonical
full guide), `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`
(the normal-sandbox twin of this skill), and
`codebase_deployment_and_testing_status.md` (the executed run's
report). If this host's quirks ever change (loopback restored,
gcc installed), delete the corresponding workaround — and this
skill's §0 — rather than carrying them forward unexamined.
Thought: 1.9s
Now I have a good picture. Let me check a few more things:
1. The SKILL's end-state line 32 says 42/141 (stale) but lessons 33-35 record 45/150 → 48/157. There's a gate test_unpinned_surface_truth_p213.py — maybe it pins only specific rows. Worth verifying whether SKILL §0/end-state is stale-but-pinned or genuinely stale. Let me check the gate.
2. Check lesson 33-35 full text to distill.
3. Check A.9 restart script.
4. Check status doc §8 hardening notes and the latest addendum 15.
5. Check whether the wipe sequence exists anywhere in SKILL as a first-class section (it doesn't seem to — only lesson 33-35 + status addenda 13-15). That's a key distillation finding.
Let me read the lessons 33-35 and A.9, plus check the gate file.
$ cd /home/project/Ledger-SG && sed -n '1000,1140p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(134 earlier lines)
---

## Appendix A — Third-party binary installation scripts (validated)

All snippets assume `$HOME` = the cage home and
`export PATH="$HOME/bin:$PATH"`. Versions are the validated ones;
match minors (PG contrib must match the server minor).
$ cd /home/project/Ledger-SG && sed -n '1379,1425p' docs/ledgersg-hostinger-vps-deployment_SKILL.md; echo "=== gate ==="; ls apps/backend/tests/security/ | grep -i p213; grep -n "SKILL\|42/141\|4457\|1343" apps/backend/tests/security/test_unpinned_surface_truth_p213.py 2…
(45 earlier lines)

**Added 2026-12-13 (follow-up pass).** The domain's HTTPS endpoint is
=== gate ===
test_unpinned_surface_truth_p213.py
24:  (``docs/ledgersg-hostinger-vps-deployment_SKILL.md``):** the
73:HOSTINGER = REPO / "docs" / "ledgersg-hostinger-vps-deployment_SKILL.md"
Thought: 1.0s
Let me check what the p213 gate pins in the SKILL, to see whether the 42/141 line and 4457/1343 are pinned (and thus truthful in the gate's eyes) or stale.
Also note A.9's restart script uses npm run dev (dev mode) for web, while production standalone is used. That's a discrepancy worth flagging — A.9 is the survival script but the running web is standalone (per decisions + watchdog). Let me check the watchdog section's web start command.
Let me read the p213 gate quickly and the watchdog's start actions for web.
$ cd /home/project/Ledger-SG && sed -n '1,140p' apps/backend/tests/security/test_unpinned_surface_truth_p213.py
(133 earlier lines)


def _django_pin() -> str:
    text = PYPROJECT.read_text()
    match = re.search(r'"django==(\d+\.\d+\.\d+)"', text)
    assert match is not None, "the pyproject's django pin is unparseable"
    return match.group(1)
$ cd /home/project/Ledger-SG && sed -n '2028,2120p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(86 earlier lines)
    Service("backend8000", lambda: check_api(8000), restart_backend8000),
    Service("backend8001", lambda: check_api(8001), restart_backend8001),
    Service("web", check_web, restart_web),
    Service("bridge-web",
            lambda: check_bridge(f"{PGRUN}/web.sock", f"{PUBIP}:3000", "/login"),
            restart_bridge_web),
    Service("bridge-api",
Thought: 1.6s
Good — the p213 gate pins the SKILL's end-state block Django version and the manifest figures (backend/web_unit/e2e), but not the census figures (42/141). So the SKILL's "42 objects / 141 policies" in the end-state block and in lesson 28/A.13 step 3 is stale relative to the live 48/157 — the gate doesn't cover census. That's a real finding for my review.
Let me verify: p213 test 6 pins "the Hostinger skill's figure rows (the end-state block + the §11 manifest row + the p110 arithmetic) == the manifest's backend/web_unit/e2e figures". The end-state block includes pytest 4457, vitest 1343. It doesn't pin the census. So line 32 "schema 42 objects / 141 policies" is stale-but-ungated.
Let me confirm the live manifest and schema version, and census, to be precise in my distillation.
Also check scripts/status_manifest.json.
$ cd /home/project/Ledger-SG && cat scripts/status_manifest.json; echo "=== schema version ==="; head -5 apps/backend/database_schema.sql | grep -i version; echo "=== pyproject django ==="; grep -n 'django==' apps/backend/pyproject.toml | head -3
(10 earlier lines)
  "wave": "P256",
  "session_log": "session_518"
}=== schema version ===
=== pyproject django ===
24:"django==6.0.11",
70:    "pytest-django==4.12.0",
$ cd /home/project/Ledger-SG && sed -n '640,760p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(114 earlier lines)
   12:03:43 → `DOWN x1` ticks → `RESTARTING` 12:04:16 →
   health 200 by the +40s poll, new pid 3411825. Unaided.
2. **Wedged-process restart**: `SIGSTOP` web (pid 3080068,
   cmdline `next-server (v16.4.6)`) at 12:07:45 → timeouts →
   `RESTARTING` 12:08:59 → SIGTERM grace → SIGKILL →
   `daemonize web rc=0` 12:09:09 → healthy by +50s poll, new pid
   3495092 (bridge-web, whose upstream was frozen, restarted in
Thought: 4.2s
I now have a solid grasp. Let me also read the status doc's §3 host quirks and §8 hardening, plus the header. And check the "watchdog guard" section and the poller section briefly. Also check A.12's constants and the guard.
Actually I have enough for distillation. But "meticulously review" — I should verify a few things that appear inconsistent:
1. SKILL end-state: "schema 42 objects / 141 policies" — stale (live 48/157). Ungated by p213.
2. SKILL §11 manifest row: "pytest 4457 · vitest 1343 (161 files) · e2e 86". Live: vitest 1343 (165 files per AGENTS.md and P255 addendum). So "161 files" may be stale. Let me check vitest file count claims.
3. SKILL line 32 says "42 objects/141 policies" while lessons 33-35 say 48/157 — internal contradiction.
4. SKILL intro says "refreshed in place to P214 ... then P215" — doesn't mention P235/P242/P255 wipe waves (they're only in lessons). The status doc addenda 13-15 carry them.
5. A.9's restart script starts web via npm run dev -- --webpack (dev server) whereas production/domain serving is standalone; and watchdog starts standalone. So A.9 is inconsistent with the current production shape. Worth flagging as a documentation defect — a manual A.9 fallback would launch a dev server instead of the standalone build, and could conflict with the watchdog's standalone (two Next instances → .next cache corruption per §0.3). That's a real operational hazard.
6. A.9 sets DB_PASSWORD=CHANGE_ME_IN_PRODUCTION for 8001 — placeholder, actual password differs (ledgersg_app password). Possibly the same? The status/skill mention ledgersg_app password from dev sandbox skill. If it's literally "CHANGE_ME_IN_PRODUCTION" then fine. Let me check .env / docs for the app password. Search SKILL for "CHANGE_ME".
Let me check these.
7. e2e count 86 vs "11/4 mobile-nav-ci" — consistent as environment-blocked.
8. The user's local HEAD is P256 (4457) while VPS is at d7f7a25d (P255, 4434). So a refresh to P256 is due: delta P256 = backend code only? Let's check what changed between d7f7a25d and HEAD. That's useful for the distillation ("next refresh shape"). Let me diff stat.
Let me run these checks.
$ cd /home/project/Ledger-SG && grep -n "CHANGE_ME\|ledgersg_app" docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -20; echo "=== 161 vs 165 ==="; grep -n "161 files\|165 files" docs/ledgersg-hostinger-vps-deployment_SKILL.md docs/hostinger_vps_codebase_deployment_…
(13 earlier lines)
1835:  backend8001  Django runserver (role ledgersg_app)  [rls_smoke]
2074:              "export DB_USER=ledgersg_app DB_PASSWORD=CHANGE_ME_IN_PRODUCTION "
=== 161 vs 165 ===
docs/ledgersg-hostinger-vps-deployment_SKILL.md:521:(161 files) · e2e **86** · rls_smoke **17/17**.
docs/hostinger_vps_codebase_deployment_and_testing_status.md:938:clean. rls_smoke 17/17. vitest 1316/1316 (161 files). e2e
docs/hostinger_vps_codebase_deployment_and_testing_status.md:988:(165 files). e2e mobile-nav-ci: 11/4, the unchanged cage
$ cd /home/project/Ledger-SG && echo "=== P255 -> HEAD (P256) delta ==="; git diff --stat d7f7a25d..HEAD 2>/dev/null | tail -25; echo "=== web src? ==="; git diff --name-only d7f7a25d..HEAD 2>/dev/null | grep -c '^apps/web/src/'; echo "=== schema? ==="; git diff --name-o…
(25 earlier lines)
 54 files changed, 5638 insertions(+), 517 deletions(-)
=== web src? ===
0
=== schema? ===
0
=== pyproject/lock? ===
Thought: 1.5s
Important: P255→P256 delta touches NO web src, NO schema, NO deps — only backend code + docs + tests. So the next refresh (P256) is a no-DB-rung, no-web-rebuild, no-deps refresh... but the operator doctrine for the recent waves has been "wipe" each time. Under wipe doctrine, the wipe still happens (fresh load v1.2.87, census 48/157), but web rebuild is NOT needed for P256, and Python deps unchanged.
Wait — but did the SKILL get updated in the P256 commit (docs/ledgersg-hostinger-vps-deployment_SKILL.md 27 lines changed)? Yes. Let me see what changed there in P256 — that may be the lesson 36 or census correction. Let me check git diff for SKILL in that range.
Also check status doc diff (52 lines) — maybe Addendum 16. Let me look.
$ cd /home/project/Ledger-SG && git diff d7f7a25d..HEAD -- docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -80
(51 earlier lines)
+    _stamp_schema_rung.py` (env: PGHOST/PGUSER/PGPASSWORD/
+    PG_BIN/PGDATABASE/PGTESTDATABASE) writes it honestly for a
+    wipe-installed file, and belongs in the wipe sequence
+    between the framework placement fix and the service start.
+    Census this wave: 48/157 dev, 50/157 test.
 
 ---
$ cd /home/project/Ledger-SG && git diff d7f7a25d..HEAD -- docs/hostinger_vps_codebase_deployment_and_testing_status.md | head -90
(59 earlier lines)
+200. Poller healthy throughout.
+
+**Current state:** VPS clean at `d7f7a25d` (P255), 7/7 UP.
+Local pending (uncommitted): this addendum + SKILL lesson 35.
+Open upstream candidate unchanged: CR-5 (env seams) — now
+covering the localhost DSNs, the sandbox psql path, and the
+`127.0.0.1` subprocess hosts in one seam family.
Thought: 3.9s
So P256 updated the SKILL's pytest figures (via p213 gate requirement) but did NOT update the census (42/141) nor vitest "161 files", and did not add a P256 refresh addendum (the status doc's latest is Addendum 15 = P255). So:
- VPS is at P255 (d7f7a25d); local HEAD is P256 (d0564123). P256 delta: backend code + tests + docs only — no schema, no web src, no deps. So a refresh to P256 needs: backends restart (new code) OR a wipe (if operator orders). No web rebuild, no DB rung (schema holds v1.2.87, census holds 48/157).
- SKILL's "42 objects / 141 policies" is stale (live 48/157) — ungated. Also lesson 28 says "Test-DB census 44 ≠ dev-DB 42" — stale but historical (lessons are historical by doctrine). A.13 step 3 also says census (42/141) doesn't move — stale for current tree. The end-state block line 32 is the "current" surface and it's wrong. That's a genuine finding.
- SKILL §11 says vitest 1343 (161 files), while P255 measured 165 files. Is 161 stale? P242 had 161 files; P255 had 165 files. So yes — 161 is stale (P255 = 165). But the p213 gate pins only figures, not file counts. Let me verify the actual test file count locally: ls apps/web/src/**/*.test.*. Let me count.
- A.9 restart script starts web with npm run dev -- --webpack — inconsistent with production standalone. This is a real operational hazard: the manual fallback would start a dev server on :3000, and if watchdog later also starts standalone, two Next instances share .next → corruption (§0.3). Also the domain proxy points at :3000 which would then be served by dev (slow, recompiling, high CPU). Worth flagging.
Let me count vitest files locally and also check the e2e count (86 specs? 15 always + 71 gated).
Also let me verify the status doc's original body is P205-era (stale by doctrine) — yes.
Let me now also read the guard/poller section (A.12 tail + §5 poller) briefly and the "lessons" headings to distill categories. And §8 hardening notes.
I have enough for a thorough distillation. But let me confirm a few numbers:
- vitest file count.
- pytest count local = 4457 (manifest).
- census live 48/157 — can I verify? No DB access here maybe. Trust manifest.
Let me count web test files.
$ cd /home/project/Ledger-SG/apps/web && ls src/**/*.test.* 2>/dev/null | wc -l; find src -name '*.test.*' | wc -l; find e2e -name '*.spec.ts' | wc -l; echo "--- e2e gated count (files referencing E2E_API_URL) ---"; grep -rl "E2E_API_URL" e2e | wc -l
17
165
26
--- e2e gated count (files referencing E2E_API_URL) ---
25
$ cd /home/project/Ledger-SG && sed -n '868,1000p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(126 earlier lines)
    fails while the FUNCTION succeeds. Anchor extraction on the
    closing quote / dollar-tag, and verify with `obj_description`
    + marker queries, not exit codes alone (A.13).
25. **Restoring a `.bak` host file wholesale over a pulled tree.**
    The pre-pull copy reverts upstream's version-pin bumps (and
    fails the security/doc gates) along with your one transport
    line. Always `diff` the `.bak` against HEAD first and merge
Thought: 1.3s
Now I have a very complete picture. Let me also read the poller/guard section (§13 continues after the watchdog table — the guard) and §15 public domain architecture briefly, to make the distillation accurate. And the status doc §3 host quirks / §8 hardening.
Actually, I have enough from the summaries + SKILL sections. Let me quickly read the guard + poller part (lines ~760-868) and §15.1-15.5 to nail the public-serving layer.
$ cd /home/project/Ledger-SG && sed -n '760,870p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(104 earlier lines)
  honest statuses, patches list, security notes, resume commands),
  and scp a copy back to the workstation repo. State external
  reachability exactly as measured (in-box vs workstation).

### 13.1 Production hardening (deferred, deliberate)

This deployment is the repo's verified **dev-path** serving. Before
$ cd /home/project/Ledger-SG && sed -n '1423,1530p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(101 earlier lines)
  `type:"nodejs"` apps through the Hostinger connector — but that
  needs the connector's OAuth sign-in + the full skill folder
  (run-log/connect/steps), none of which exist in this SSH-only
  environment, and it would not expose our Django backend anyway.
  The PHP proxy achieves the same public URL with only in-cage parts.

### A.10 Unix-socket bridge (~/unixbridge.py)
Thought: 9.6s
I now have a comprehensive understanding. The user asks: "meticulously review ... to understand the vps environment and familiarize the process/procedure to deploy to the vps, distill/condense the information of the vps and the steps and procedure for deploying the codebase for 'nordeim/ledgersg' which is sync to local folder /home/project/Ledger-SG".
So the deliverable: a distilled/condensed reference of (a) the VPS environment and (b) the deploy/refresh procedure. They didn't explicitly ask to write a file, but "distill/condense" suggests producing a condensed artifact. Given my agent instructions (Phase 1 ANALYZE, Phase 2 PLAN, Phase 3 VALIDATE), and the harness note about asking questions one at a time... The user's request is essentially "review and distill". I should deliver the distillation in the response, and optionally offer to write it to a file.
Hmm. The instruction says "When a decision or clarification genuinely needs the user's input... use the question tool". Do I need clarification? The request is clear enough: distill/condense the VPS info + deployment steps. The main ambiguity is whether they want a new file created (e.g., docs/hostinger_vps_distilled_runbook.md) or just the answer in chat. I could just deliver in chat (it's a review/distillation task), and offer to persist. Given "proceed on best judgment" in the doc context, but that's the VPS task instruction, not this one.
I think the best approach: deliver a tight, high-signal distillation in the response — the environment card, the current state, the wipe procedure as an ordered runbook with exact commands/values, the battery, the gotchas that bite every wave, and the discrepancies I found (P255 vs P256, stale SKILL census, A.9 dev-vs-standalone hazard, vitest file count). Then offer to write it to a file.
But wait — should I actually verify things on the VPS? The user says "review ... to understand the vps environment and familiarize the process/procedure". Not asking me to deploy. So no SSH needed. But it might be valuable to confirm live state (VPS at d7f7a25d, 7/7 up). The user didn't ask. I'll avoid connecting unless needed — though a quick read-only status check would strengthen the review. Hmm, "proceed on best judgment without blocking" is from the VPS deployment task requirements embedded in the doc, which is context. The actual user request is review + distill. I'll not SSH (avoid side effects, and it's not required). Actually, verifying liveness is cheap and read-only and would validate the docs' claims. But it may take time / the host may be slow. The user asked to "understand the vps environment and familiarize the process" — reading is enough. I'll skip SSH and note that live verification is the first step of the runbook.
Let me also double-check a couple of facts for accuracy in my distillation:
1. The exact wipe sequence commands. The summaries have them truncated. Let me reconstruct from the docs: status addendum 13/14/15 + lesson 33-35 + SKILL. I want to give a precise, executable ordered runbook with the real paths and env vars. Key steps:
0. SSH: ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 u413004886@194.164.64.163
1. Recon: cd ~/ledgersg && git log --oneline -3 && git status --short; delta shape: git diff --stat <prev>..HEAD, check apps/web/src, database_schema.sql, pyproject/package-lock.
2. Purge old backups: rm -rf ~/backups/pre-wipe-<older>; keep one fresh.
3. Fresh pre-wipe dump: pg_dump -Fc both DBs to ~/backups/pre-wipe-$TS/; verify pg_restore -l.
4. Anchored stop: pgrep -f "ledgersg_watchdog[.]py" (bracket), kill watchdog+guard, kill services; kill web/bridge.
5. Drop/create both DBs.
6. Fresh load: psql -h ~/pgrun -U ledgersg -d DB -v ON_ERROR_STOP=1 -f ~/ledgersg/apps/backend/database_schema.sql with --set=app_password=...? Wait — the load in the summary didn't show --set. The SKILL §4 says load with --set=app_password=CHANGE_ME_IN_PRODUCTION. Hmm, the summary line 13 shows -f ~/ledgersg/apps/backend/data… truncated. Presumably includes --set. I should include it since the schema needs app_password. Let me check database_schema.sql for the variable.
Let me grep for app_password in schema.
 7. Verify census: objects/policies 48/157 both.
 8. Migrate both (development settings for dev, testing for test): manage.py migrate --noinput.
 9. Framework placement fix: move intruder tables to public; keep auth_group + auth_group_permissions in core on test; dev = 48/157, test = 50/157; re-add FK.
10. Ledger stamp: scripts/_stamp_schema_rung.py --applied-by wipe-fresh-load with env PGHOST/PGUSER/PGPASSWORD/PG_BIN/PGDATABASE/PGTESTDATABASE.
11. Web rebuild iff apps/web/src changed: rm -rf .next/standalone; CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack; cp -r .next/static .next/standalone/.next/.
12. Redis flush (venv client, dbs 0+1).
13. Start watchdog, converge 7/7; start guard; assert pidfile == actual.
14. Bootstrap substrate: scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000.
15. reset_substrate.py → RESET OK.
16. Battery: ruff ×3, tsc, eslint; host-patch set (6 files) applied whole; pytest; rls_smoke; vitest; e2e mobile-nav-ci.
17. Restore tree git checkout -- apps/backend/tests/.
18. External sweep: root 307, login 200, health 200, unauth 401, demo login, settings, break-glass, uen-claim, GST returns; poller log.
19. Docs: status addendum + SKILL lesson; hash-sync to VPS + installed skill.
20. Exact host-patch set (6 files):
- tests/invariants/test_journal_insert_seal_p224.py (2 sites)
- tests/security/test_journal_year_tenancy_seal_p226.py (1)
- tests/security/test_posting_txid_immutability_p227.py (1)
- tests/security/test_journal_db_invariants_p236.py (1)
- tests/security/test_schema_rung_history_p244.py (path + -h 127.0.0.1, 10 sites)
- tests/gst/test_settlement_cash_linkage_p245.py (host=127.0.0.1)
Exclude: tests/security/test_host_adaptation_env_seams_p215.py (assertion data), test_docker_backend_stack_p110.py (env-driven).
21. Test invocation env:
TEST_REDIS_URL=redis://:<pass>@194.164.64.163:16379/1
TEST_PG_HOST=/home/u413004886/pgrun
PGBIN_PSQL=$HOME/pgsql/usr/pgsql-17/bin/psql
DB_HOST/DB_USER for p110.
Let me verify the schema's app_password variable and the DB names, plus check reset_substrate.py and bootstrap script names exist.
Also verify scripts/_stamp_schema_rung.py env var names.
Let me run a few greps.
$ cd /home/project/Ledger-SG && grep -n "app_password" apps/backend/database_schema.sql | head -5; echo "=== stamp script env ==="; grep -n "environ\|PG_BIN\|PGDATABASE\|PGTESTDATABASE\|applied-by\|argparse" scripts/_stamp_schema_rung.py | head -20; echo "=== scripts exi…
(20 earlier lines)
bootstrap_demo_substrate_session40.sh
compact_demo_substrate.py
daemonize.py
gc_probe_orgs.py
reset_substrate.py
rls_smoke.py
$ cd /home/project/Ledger-SG && grep -n "DJANGO_SETTINGS_MODULE\|DB_NAME" apps/backend/config/settings/testing.py | head -10; echo "=== .env.example backend ==="; ls apps/backend/.env* 2>/dev/null; grep -rn "DB_HOST\|DB_USER\|DB_PASSWORD" apps/backend/.env.example 2>/dev…
(7 earlier lines)
apps/backend/.env.example
25:# Database (the credentials DB_USER/DB_PASSWORD/DB_HOST/DB_PORT are also
27:# DB_PASSWORD; no credential is committed.
35:DB_USER=ledgersg
36:DB_PASSWORD=ledgersg_secret_to_change
37:DB_HOST=localhost
Thought: 1.9s
Good. I now have precise details. One more check: the framework placement fix details (which tables are intruders, which FK). From lesson 33: migrate lands framework tables in core under core-first search_path; move intruders to public; test DB keeps only auth_group + auth_group_permissions in core → dev = census, test = census+2; re-add FK auth_group_permissions_permission_id_fk_auth_permission_id (summaries give auth_group_pe_permission_id_fk_auth_permission_id — typo in one place). Let me get the exact FK name from the docs/summary: "re-add auth_group_pe_permission_id_fk_auth_permission_id on test" (summary) and "auth_group_permissions -> permission FK". The real Django FK name would be auth_group_permissions_permission_id_.... I'll refer to it generically as "the auth_group_permissions→auth_permission FK" to avoid propagating a possibly-typo'd name, or check the schema/DB. Let me grep the repo for that FK name.
Also, check whether the placement fix script exists (maybe in /tmp only). The summary shows an inline fixup() shell function. I'll describe it as a function rather than a script.
Let me grep for auth_group_permissions FK.
$ cd /home/project/Ledger-SG && grep -rn "auth_group_permissions" apps/backend/database_schema.sql | head -5; grep -rn "auth_group_permissions" docs/*.md | head -8
(2 earlier lines)
itest Node 24 only. P214 counts: pytest 3764, vitest 1314 (160 files), e2e 86, badge 5164, schema v1.2.65 census dev 42/141 test 44/141 (extra core.auth_group/auth_group_permissions).
docs/hostinger_vps_codebase_deployment_and_testing_summary_2.md:94:- Test invocations: pytest single-process taskset -c 0,1 .venv/bin/python -m pytest -q -rs with TEST_REDIS_URL=redis://:***@194.164.64.163:16379/1 + TEST_PG_HOST=/home/u413004886/pgrun + PGBIN_PSQL/DB_HOST/DB_USER for zero-skip; rls_smoke from repo root against :8001; vitest Node 24 only. P222 counts: pytest 3853, vitest 1314 (160 files), e2e 86, badge 5253, schema v1.2.67 census dev 42/141 test 44/141 (extra core.auth_group/auth_group_permissions).
docs/hostinger_vps_codebase_deployment_and_testing_summary_3.md:87:core.auth_group_permissions
docs/hostinger_vps_codebase_deployment_and_testing_summary_3.md:152:core.auth_group_permissions
docs/hostinger_vps_codebase_deployment_and_testing_summary_3.md:190:core.auth_group_permissions -> core.auth_group
docs/hostinger_vps_codebase_deployment_and_testing_summary_3.md:196:core.auth_group_permissions -> auth_permission : auth_group_pe_permission_id_fk_auth_permission_id
$ cd /home/project/Ledger-SG && sed -n '240,310p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(63 earlier lines)
(thirteen RLS tests connect with exactly that password). The §1
fresh-load path `DROP … CASCADE`s the seven schemas — only ever run
it against empty/disposable DBs (both of ours were brand new).

## 5. Phase 3 — Redis 7.2.5 via zig cc, on :16379 with auth

```bash
Thought: 54.0s
Now I have everything. Note the SKILL's §4 says "Expected on the validated tree: objects=42, policies=141" — stale again. And §4 says "never manage.py migrate" but the wipe sequence DOES run migrate (for framework tables). That's a contradiction in the SKILL worth flagging: §4's "never manage.py migrate" is the canonical SQL-first doctrine, but the wipe sequence runs manage.py migrate --noinput to lay framework tables (django_, auth_, token_blacklist_*). The doctrine means "never migrate domain tables", but as written it conflicts with the wipe runbook. That's a documentation defect.
Let me verify: does the wipe actually run migrate? Yes — "manage.py migrate --noinput both (testing settings for test DB, development for dev)" in summary. And lesson 33 says "then manage.py migrate laid the framework tables". So §4's absolute prohibition is misleading.
Also §4's census expectation (42/141) is stale.
Now let me think about what else to check for a meticulous review:
- Does the SKILL mention the wipe procedure as a first-class step? No. Only lessons 33-35 + status addenda. The current operator doctrine is "wipe each refresh", so the primary procedure lives in the status addenda, not the SKILL's procedure sections (§2-§12 describe the original bare-metal install, not the refresh/wipe path). A.13 is the in-place ladder refresh, which is superseded for the current doctrine. That's the biggest structural finding: the SKILL's "procedure in order" is the initial install; the recurring procedure (wipe) is scattered.
- The summaries 5 and 6 are essentially transcripts of the P255 session with truncations. Summary 6 is the same final report + the structured "Objective/Requirements/Decisions/Work State" block. So the distill should be from the structured block + SKILL + status.
- Numbers to pin: P255: schema v1.2.87, census 48/157 dev / 50/157 test, pytest 4434, vitest 1343 (165 files), rls 17/17, e2e mobile-nav-ci 11/4, badge 5863. P256 (local HEAD): backend 4457, vitest 1343, e2e 86, badge 5886, schema HOLDS v1.2.87, census HOLDS 48/157. VPS at d7f7a25d (P255).
- Deployment envs: NEXT_PUBLIC_API_URL=https://velvety-olivedrab-narwhal-24.hostingersite.com, etc.
- Watchdog constants and layers.
- Public domain proxy architecture.
- Security posture / hardening deferred.
- Known limitations: e2e blocked, no in-cage scheduler, CR-5 open.
Let me also double check the "7/7" services list and the guard. And the poller path/cron.
I think I'm ready. But before writing the final answer, should I write a distilled file? The user said "distill/condense the information ... for deploying the codebase". I think producing the distillation in chat is the deliverable; offering to persist it as a doc is a natural next step. Given the agent instructions require a plan/validate checkpoint before writing code, but this is a documentation/distillation task, I can deliver directly. However, creating a file is a concrete action they might want. I'll ask at the end via question tool? The harness says use question tool when a decision genuinely needs input. Persisting a file is a real fork: chat-only vs new doc. But I can also just deliver in chat and offer. The instruction "Do not ask unnecessary questions that you can resolve from the codebase or context." I think chat delivery + a clear offer is fine. But the question tool is encouraged at end of turn for next-step choices.
Hmm — the user's phrasing "distill/condense the information of the vps and the steps and procedure for deploying" could imply they want a condensed artifact they can use. I'll deliver a thorough condensed runbook in the response (that IS the distillation), plus flag the discrepancies, and ask whether to persist it as docs/hostinger_vps_deployment_runbook_distilled.md (one question, options).
Let me now compose. It needs to be high-signal, well-structured, not bloated. Sections:
 1. What the two docs are (relationship: 5 = P255 session transcript; 6 = same session's structured state block) — and that both describe P255, while local HEAD is P256.
 2. The VPS in one card (identity, access, host quirks, service topology, paths).
 3. Current state (P255 on VPS vs P256 local; delta shape).
 4. The recurring procedure — wipe-and-redeploy runbook (ordered, with exact commands/values), including the host-patch set and the ledger stamp.
 5. Battery + acceptance gates.
 6. External verification.
 7. Keep-alive stack.
 8. Public serving layer.
 9. Hard-won rules (the ones that cost runs): whole patch set, bracket pgrep, no tree-wide sed, census pair, new demo org id, restore tree, interrupted runs, A.9 vs standalone.
10. Review findings (discrepancies/stale surfaces) — this is the "meticulous review" value-add.
11. Next action for P256.
Let me be careful about exact commands. I'll present them as a runbook with placeholders and the real values. I should mark what is verbatim-validated vs reconstructed.
Key exact values:
- SSH: ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 u413004886@194.164.64.163
- PUBIP 194.164.64.163
- HOME /home/u413004886
- PG bin ~/pgsql/usr/pgsql-17/bin; socket ~/pgrun; DBs ledgersg_dev, test_ledgersg_dev; superuser ledgersg/ledgersg_secret_to_change; app role ledgersg_app/CHANGE_ME_IN_PRODUCTION
- Redis ~/redis/root/usr/bin/redis-server, :16379, pass ~/.redis_pass
- Node ~/node24 (v24.24.0)
- repo ~/ledgersg
- logs /tmp/backend.log, /tmp/backend-8001.log, /tmp/web.log, /tmp/bridge-*.log; watchdog ~/logs/watchdog.log; heartbeat ~/watchdog.heartbeat
- daemonize scripts/daemonize.py
- domain docroot ~/domains/velvety-olivedrab-narwhal-24.hostingersite.com/public_html
- backups ~/backups/pre-wipe-<ts>
- cron /etc/cron.d/pete-jobs */2
- poller log ~/.local/state/ledgersg-poller/poller.log
Battery commands:
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg/apps/backend
taskset -c 0,1 .venv/bin/ruff check .
taskset -c 0,1 .venv/bin/ruff check --select ... apps common config tests
cd ~/ledgersg/apps/web
taskset -c 0,1 npx tsc --noEmit
taskset -c 0,1 npx eslint .
pytest:
cd ~/ledgersg/apps/backend
nohup taskset -c 0,1 .venv/bin/python -m pytest -q -rs > /tmp/pytest-full.log 2>&1 &
with env TEST_REDIS_URL, TEST_PG_HOST, PGBIN_PSQL, DB_HOST, DB_USER, DB_NAME? For zero skip, the p110 test needs env; and the host patches.
rls_smoke:
cd ~/ledgersg
apps/backend/.venv/bin/python scripts/rls_smoke.py --base http://194.164.64.163:8001 --backend-log /tmp/backend-8001.log
vitest:
cd ~/ledgersg/apps/web && taskset -c 0,1 npm test
e2e:
PLAYWRIGHT_BASE_URL=http://194.164.64.163:3000 taskset -c 0,1 npx playwright test e2e/mobile-nav-ci.spec.ts
Host patch set (whole, one pass):
cd ~/ledgersg
sed -i "s/host=localhost/host=\/home\/u413004886\/pgrun/g" $(grep -rln "host=localhost" apps/backend/tests/)
F244=apps/backend/tests/security/test_schema_rung_history_p244.py
F245=apps/backend/tests/gst/test_settlement_cash_linkage_p245.py
sed -i "s|/home/z/my-project/pg/root/usr/lib/postgresql/17/bin|$HOME/pgsql/usr/pgsql-17/bin|g" $F244
sed -i 's/"-h", "127.0.0.1"/"-h", "'"$HOME"'\/pgrun"/g' $F244
sed -i "s/host=127\.0\.0\.1/host=\/home\/u413004886\/pgrun/g" $F244 $F245
# then: git checkout -- apps/backend/tests/ after the battery
Careful: p244 has 10 sites of -h 127.0.0.1. The exact sed form used is unknown (truncated), so I'll present it as "patch p244's sandbox psql path + its -h 127.0.0.1 subprocess hosts" without pretending to have the exact sed. I'll note the discovery greps.
Stamp:
cd ~/ledgersg
env PGHOST="$HOME/pgrun" PGUSER=ledgersg PGPASSWORD=ledgersg_secret_to_change \
  PG_BIN="$HOME/pgsql/usr/pgsql-17/bin" \
  PGDATABASE=ledgersg_dev PGTESTDATABASE=test_ledgersg_dev \
  .venv/bin/python scripts/_stamp_schema_rung.py --applied-by wipe-fresh-load
Note the script uses -h PGHOST, -U PGUSER, DB names; PGPASSWORD passed. It stamps both DBs. Good.
Web rebuild:
cd ~/ledgersg/apps/web
rm -rf .next/standalone
CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack
cp -r .next/static .next/standalone/.next/
Redis flush: venv redis client, dbs 0+1.
Services: watchdog start + guard:
python3 ~/ledgersg/scripts/daemonize.py watchdog ~/logs/watchdog.log "$HOME" /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py'
python3 ~/ledgersg_watchdog.py --status
python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" /usr/bin/bash -lc 'exec python3 ~/ledgersg_watchdog.py --guard'
Bootstrap:
cd ~/ledgersg
scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000
.venv? no — apps/backend/.venv/bin/python scripts/reset_substrate.py
External probe script: /tmp/opencode/probe_p242.py (ephemeral) — I'd note to regenerate.
Now, findings/discrepancies (the meticulous review):
F1. SKILL's "current" figures are partially stale despite the p213 gate:
- End-state block (line 32): "schema 42 objects / 141 policies" — live 48/157. p213 pins only Django + manifest test figures, not census. So the block is internally contradicted by lesson 35 (48/157).
- §4 expected census "objects=42, policies=141" — stale.
- A.13 step 3 "(42/141)" — stale.
- §11 "vitest 1343 (161 files)" — P255 measured 165 files (P242 was 161). Local count: 165 test files. So stale.
→ Recommend: make census/file-count gated or derive from manifest; at minimum update to 48/157 and 165.
F2. §4's "never manage.py migrate" vs the wipe runbook's required manage.py migrate --noinput (framework tables). The doctrine is about domain tables; as written it's a trap for a new agent following §4 literally during a wipe.
F3. A.9 (the survival script) starts web with npm run dev -- --webpack, but the deployed/production shape is standalone (node .next/standalone/server.js, watchdog's restart_web). Running A.9 while the watchdog is alive can produce two Next instances sharing .next (the documented corruption mode, §0.3/lesson 9), and the domain would serve a dev server. Recommend A.9 be updated to the standalone command (or explicitly labeled "initial/dev-path only").
F4. The current recurring procedure (wipe) is not a first-class SKILL section/appendix. §2-§12 are the initial install; A.13 is the superseded in-place ladder; the wipe sequence lives in status Addenda 13-15 + lessons 33-35. For a "replicate this" SKILL, the most-used path should be an appendix (A.15 "wipe-and-redeploy"), with the stamp + placement fix + patch set inline.
F5. Status doc header still says "Source repo ... at commit 2fb03f39" and headline pytest 3594 — by the historical-lines doctrine the body is P205-era, but the header's "Source repo/deployed tree at commit" line is a current field that is stale (VPS is d7f7a25d). The "Last refreshed" line is current; the commit line isn't. Recommend the commit line move into the addendum chain or be marked historical.
F6. Local HEAD P256 (4457) vs VPS P255 (4434). P256 delta: backend code + tests + docs only; no schema, no web src, no deps. So the next refresh is the cheapest class: pull, restart both backends (or wipe if ordered), no web rebuild, no rung. But the recent operator doctrine has been "wipe each refresh"; if wipe is ordered, the stamp is still needed and the census stays 48/157.
Wait — is P256 schema still v1.2.87? Manifest says "The schema HOLDS v1.2.87; the census HOLDS 48/157". Yes.
F7. The two summary docs are duplicates in part (summary 6 = the final report + structured block; summary 5 = the transcript). They both stop at P255. Also summary_6 is untracked in git (per git status), while summary_5 was added in P256's commit. Minor.
F8. Backup hygiene: the P255 rollback dump pre-wipe-20261218T210827 is still on the VPS and marked purgeable; next wave's step 1 should purge it.
F9. The e2e count discrepancy: 86 total (15 always + 71 gated) but only mobile-nav-ci runs in-cage; fine.
F10. Potential risk: the host-patch sed s/host=localhost/.../g is tree-wide over apps/backend/tests/ — this includes the p215 gate file? The p215 gate carries host=127.0.0.1, not host=localhost, so the localhost sed is safe; the 127.0.0.1 sed must be scoped to p244/p245. The summary says exactly that. Good — but note that a future test could add host=localhost to the p215 gate as assertion data and the tree-wide sed would break it; the safer form is an explicit file list from the grep, reviewed before sed. Actually the sed uses $(grep -rln ...), which is the grep list — and the p215 file would be included if it ever contains host=localhost. So the discipline should be: review the grep list, exclude p215 (and any assertion-data file) explicitly. The current docs say "exclude p215 from the 127.0.0.1 sed" but don't say "review the localhost list". Worth a note.
F11. Security: dev-path serving in production (runserver, DEBUG?, default dev passwords, Redis password in ~/.redis_pass). §13.1 lists the hardening. The status doc's §8 has notes. Fine — flag as deliberate/deferred.
Now, should I verify the live VPS? The user asked to "understand the vps environment". A live read-only check would confirm 7/7 and d7f7a25d. It's low risk (read-only commands). But it requires SSH from this sandbox; the key path /home/pete/.ssh/... may exist. If it fails, no harm. Hmm — but the session may not have network access to the VPS, and a failed attempt wastes time. The docs are the source. I'll skip and note "verify liveness first" as runbook step 0.
Actually, let me reconsider: the user says "meticulously review ... to understand the vps environment and familiarize the process/procedure". This is a reading/comprehension task. Deliverable = distillation. No SSH needed. Good.
Now, length/format. The user wants condensed but complete. I'll aim for a dense but readable doc with tables and an ordered runbook. Avoid excessive prose. Use exact paths.
I should be careful not to overstate: mark reconstructed items.
Let me also mention the "two docs' relationship" up front so they know what I read.
One more: the "sync to local folder /home/project/Ledger-SG" — the repo is the same tree on both sides; the VPS tree is ~/ledgersg pulled from GitHub; local is the workstation clone at /home/project/Ledger-SG. The flow is: local commit → push → VPS git pull → wipe/redeploy. Docs are hash-synced manually (cp) between local docs/ and VPS home copies + installed skill ~/.agents/skills/hostinger-vps-deployment/SKILL.md. I should state that.
Also note: the agent never commits/pushes; the user does. VPS git status must be clean before patches (patches are transient, restored after).
Let me write the response now. Structure:
What I read / relationship
1. The box (table)
2. Topology & paths (table)
3. Host quirks → forced decisions (table)
4. Current state & delta (P255 vs P256)
5. The deploy procedure — two classes: (A) first-time install (summary), (B) recurring wipe-and-redeploy (the current doctrine, ordered runbook)
6. Battery & acceptance
7. Keep-alive
8. Public serving
9. Rules that cost runs (the discipline list)
10. Review findings (stale/contradictory surfaces + risks)
11. Next move for P256
Then a question about persisting the distillation.
Let me draft carefully with exact values.
For the wipe runbook, order:
 0. Preflight (local): confirm HEAD, push if needed; confirm VPS pull target.
 1. SSH + recon: cd ~/ledgersg && git log --oneline -3 && git status --short; delta shape: git diff --stat <old>..<new>; classify: schema? web src? deps?
 2. Purge older backups.
 3. Fresh dump pair + TOC verify.
 4. Anchored stop (watchdog, guard, services) — bracket pgrep.
 5. Drop/create both DBs.
 6. Fresh schema load with --set=app_password=CHANGE_ME_IN_PRODUCTION, ON_ERROR_STOP, both DBs; verify census pair.
 7. manage.py migrate --noinput both (dev settings for dev, testing for test).
 8. Framework placement fix → dev = census, test = census+2; re-add FK on test.
 9. Ledger stamp both DBs.
10. Web rebuild iff src changed; static copy.
11. Redis flush dbs 0+1.
12. Start watchdog → converge 7/7; start guard; assert pidfile==actual.
13. Bootstrap substrate (hairpin URL) → new demo org id.
14. reset_substrate.py → RESET OK.
15. Battery: ruff×3/tsc/eslint → host patches (whole set) → pytest → rls_smoke → vitest → e2e mobile-nav-ci → restore tree.
16. External sweep + poller log.
17. Docs: status addendum + SKILL lesson; sync to VPS + installed skill; leave rollback dump purgeable.
I'll include the commands inline compactly.
For the "battery" I'll show the env block and the four gates.
Let me also include the acceptance thresholds: pytest = manifest backend count (4457 at P256 / 4434 at P255), 0 skipped; vitest 1343; rls 17/17; census dev = schema census, test = +2; RESET OK exact numbers (12 docs, 0 payments, 0 bank txns, 1 bank acct, 4 contacts, 0 probes, 0 audit orphans, aged 1417.00); e2e 11/4 expected.
Important nuance: the census pair must be read from the manifest/current schema, not remembered (lesson 34).
Now findings. Let me be precise with line references:
- SKILL line 32 "42 objects / 141 policies"
- SKILL line 521 "(161 files)"
- SKILL line 298 "Expected on the validated tree: objects=42, policies=141"
- SKILL line 293 "never manage.py migrate" (line 291-ish: "schema file is the source of truth — never makemigrations, never manage.py migrate")
- A.9 line ~1405 npm run dev -- --webpack
- status header line 6 "deployed tree ~/ledgersg at commit 2fb03f39"
Let me verify line numbers for §4's "never manage.py migrate". From the sed output: "Roles, databases, schema (schema file is the source of truth — never makemigrations, never manage.py migrate):" — that's around line 289. Good enough; I'll cite section not line.
Also: SKILL intro says refreshed to P214/P215, doesn't mention the wipe waves P235/P242/P255 — lessons do. That's a currency issue in the intro.
I'll present findings with severity (High/Med/Low) and a one-line fix.
Let me now also double-check the vitest file count claim: find src -name '*.test.*' | wc -l = 165. The SKILL says 161. So stale confirmed. Good.
And e2e: 26 spec files, 25 referencing E2E_API_URL — but the count "86 tests (15 always + 71 gated)" is tests, not files. Fine.
One more check: is docs/hostinger_vps_codebase_deployment_and_testing_summary_5.md committed at P256? git status showed summary_6 untracked; summary_5 was in the P256 diff stat (324 lines). Yes.
Now write. I'll keep it organized and dense. I'll avoid claiming I ran anything on the VPS.
For the question at the end: offer to persist as a condensed runbook file (and/or update the SKILL's stale surfaces). Options:
1. Write docs/hostinger_vps_deployment_runbook.md (condensed, current) — recommended.
2. Patch the SKILL's stale/contradictory surfaces (census, file count, §4 migrate note, A.9 standalone).
3. Both.
4. Neither (chat only).
The question tool requires options with labels/descriptions. I'll ask one question with multiple: false.
Actually the user might just want the answer. I'll deliver the distillation fully in the response, then ask the single follow-up about persisting. That respects "don't block" while offering the next step.
Let me write the final answer. Keep it under ~2500 words if possible; it's a lot of content. I'll use tables and terse bullets.
Draft:
What the two files are
- summary_5 = P255 session transcript (truncated tool log) + the wipe narrative.
- summary_6 = the same session's structured end-state block (Objective/Requirements/Decisions/Work State/Next Move) — the better source.
- Both describe P255 (d7f7a25d). Neither covers P256, which is now local HEAD (d0564123).
- Canonical sources they point at: status doc (Addenda 1–15), SKILL (lessons 1–35, A.1–A.14), CR doc (CR-1..CR-4 merged; CR-5 open).
1. The box
Table: host, kernel, access, userland, privilege, scheduler, disk, /tmp, load, failure modes.
2. Topology
Table: component | path/port | notes.
3. Quirks → forced decisions
Table of 5 + consequences.
4. Current state
P255 VPS vs P256 local; delta shape; what the next refresh needs.
5. Procedure
A. First install (one-time) — compressed list of phases 0-10 with appendices.
B. Recurring wipe-and-redeploy — the runbook (the thing you'll actually use).
6. Battery
7. Keep-alive
8. Public serving
9. Discipline rules
10. Review findings
11. Next move
I need to be careful with the "first install" compression — the SKILL has 10 phases. I'll give a one-table summary with the appendix pointer for each, since the recurring path is what matters.
Let me write it.
One correction: the SKILL end-state says "schema 42 objects/141 policies" — but the p213 gate's docstring says the gate pins "the Hostinger skill's figure rows (the end-state block + the §11 manifest row + the p110 arithmetic) == the manifest's backend/web_unit/e2e figures". So it pins test counts, not census. Correct.
Also: does the p213 gate pin the Django row? Yes ("the Hostinger skill's Django rows == the pyproject's django==X pin"). So Django 6.0.11 is pinned and current.
Let me also note: the SKILL's §11 says "Manifest for the validated tree: pytest 4457 · vitest 1343 (161 files) · e2e 86 · rls_smoke 17/17" — the p213 gate likely regex-matches the numbers; the "(161 files)" isn't pinned. Fine.
Write it now.
Also mention the docs sync mechanism: cp docs/... ~/.agents/skills/hostinger-vps-deployment/SKILL.md + VPS home copies; hashes matched.
And the "never print .env secrets" rule.
I'll include the exact external sweep endpoints:
- GET / → 307
- GET /login → 200
- GET /api/v1/health/ → 200
- GET /api/v1/organisations/ unauth → 401
- POST /api/v1/auth/login/ demo@ledgersg.sg/demo1234pass → 200
- GET /api/v1/{org}/settings/ → 200 (igds_verification none)
- GET /api/v1/{org}/filing-break-glass/ → 200 NONE
- GET /api/v1/{org}/uen-claim/ → 200 PENDING
- GET /api/v1/{org}/gst/returns/ → 200
Good.
Now the final answer.
I read both summaries in full, then traced every claim back to the canonical sources they point at: docs/hostinger_vps_codebase_deployment_and_testing_status.md (Addenda 1–15), docs/ledgersg-hostinger-vps-deployment_SKILL.md (lessons 1–35, Appendices A.1–A.14), and docs/changes_merge_request_with_justifications.md. Here is the distilled picture, plus what the review turned up.
0. What the two files actually are
File	Content	Coverage
summary_5.md	The P255 session transcript (truncated tool log) + the wipe narrative	P255 only
summary_6.md	The same session's structured end-state block (Objective / Requirements / Decisions / Work State / Next Move)	P255 only
summary_6 is the higher-signal of the two — it is the machine-generated state block. Both stop at P255 (d7f7a25d). Your local tree is now P256 (d0564123, backend 4457) — see §4.
1. The box
Item	Value
Host	us-bos-web1510.main-hosting.eu, kernel 5.14.0-687.66.2.el9_8.x86_64 (RHEL9 / CloudLinux, CageFS user virtualisation) — no /etc/os-release
Access	ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 u413004886@194.164.64.163
Privilege	No root, no sudo, no systemd, no cron/at inside the cage
Public IP	194.164.64.163 (called $PUBIP throughout)
Home	/home/u413004886
Disk	Effectively unbounded (21T host volume); pressure manifests as CPU/thread starvation, not disk-full
Load	25–35 continuously from other tenants; 64 CPUs visible
/tmp	noexec, wiped on workstation reboot; build in $HOME
Stability	Periodic mass-kills (~hourly in bad windows) and multi-minute freezes; disk state always survives
The five quirks that force the architecture
Quirk	Consequence
Loopback TCP is dead — bind succeeds, connect always ECONNREFUSED (even process→own listener)	PG via Unix socket ~/pgrun; HTTP services bind 0.0.0.0, clients use the public-IP hairpin
Port 6379 is deny-listed	Redis on :16379 with requirepass (~/.redis_pass)
Inbound internet → non-standard ports is firewalled	Only path out is the Hostinger domain on 80/443 via the PHP proxy
No gcc/cc/clang (g++ exists but breaks Redis Lua)	Redis built with zig cc, make -j1, MALLOC=libc
64 CPUs but thread creation is rationed	taskset -c 0,1 on every heavyweight tool (next, ruff, pytest, vitest, playwright) — this one habit prevents most "mystery" failures
2. Topology and canonical paths
Component	Path / port	Notes
Repo (VPS)	~/ledgersg	git clone of github.com/nordeim/ledgersg.git; must be clean before patching
PG 17 cluster	~/pgdata :5432, socket ~/pgrun	Binaries ~/pgsql/usr/pgsql-17/bin; superuser ledgersg / ledgersg_secret_to_change; app role ledgersg_app / CHANGE_ME_IN_PRODUCTION
DBs	ledgersg_dev, test_ledgersg_dev	Same schema load; test DB carries +2 framework tables
Redis 7.2.5	~/redis/root/usr/bin/redis-server, :16379	Password ~/.redis_pass (600); no redis-cli binary — flush via the venv redis client
Node	~/node24 (v24.24.0, npm 11.21.3) via ~/bin	Node 26 breaks one vitest file — stay on 24
API	:8000 (role ledgersg), :8001 (role ledgersg_app, for rls_smoke)	runserver --noreload under daemonize.py
Web	:3000 standalone (node .next/standalone/server.js)	Behind the PHP domain proxy
Bridges	~/unixbridge.py → ~/pgrun/web.sock, ~/pgrun/api.sock	Load-bearing: if they die the domain 502s
Logs	/tmp/backend.log, /tmp/backend-8001.log, /tmp/web.log, /tmp/bridge-*.log, ~/logs/watchdog.log	pidfiles /tmp/daemon-*.pid
Backups	~/backups/pre-wipe-<ts>/	One fresh pg_dump -Fc pair per wave, purgeable on acceptance
Domain	~/domains/velvety-olivedrab-narwhal-24.hostingersite.com/public_html/	index.php + .htaccess; placeholder preserved as default.php.hostinger-placeholder.bak
Watchdog	~/ledgersg_watchdog.py (+ --guard), heartbeat ~/watchdog.heartbeat	Started via scripts/daemonize.py
Poller (workstation)	docs/hostinger-vps-watchdog-monitor.py via /etc/cron.d/pete-jobs */2	Log ~/.local/state/ledgersg-poller/poller.log
3. Current state and the P255 → P256 delta
 	VPS	Local /home/project/Ledger-SG
Commit	d7f7a25d (P255)	d0564123 (P256)
pytest	4434	4457
vitest	1343 (165 files)	1343
e2e	86 (15 always + 71 gated)	86
Badge	5863	5886
Schema / census	v1.2.87 · 48/157 dev, 50/157 test	holds v1.2.87 / 48/157
P256 delta shape (verified locally): backend code + tests + docs only — 0 web src/ files, 0 schema changes, 0 dependency changes. So the next refresh is the cheapest class: pull, restart both backends (or wipe if ordered), no web rebuild, no rung, no pip install. If the operator orders a wipe anyway, the stamp and placement fix still apply, and the census stays 48/157.
4. The procedure
4a. First-time install (one-time, already done — for reference)
Phase 0 recon → 1 pull → 2 PG17 rootless → 3 Redis via zig → 4 Node 24 → 5 .env → 6 host patches → 7 installs → 8 services + substrate → 9 battery → 10 cleanup. Each phase has a validated installer in SKILL Appendices A.1–A.8. Key invariants: recon the loopback probe first; write scripts to a file and scp them (never inline into ssh '…' — quote mangling ate a pytest launch); long jobs via nohup + log polling.
4b. Recurring wipe-and-redeploy (the current operator doctrine)
This is the path you will actually use. Order matters — several steps exist only because a prior wave failed without them.
SSH="ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 u413004886@194.164.64.163"
 1. Recon + delta shape. cd ~/ledgersg && git log --oneline -3 && git status --short (must be clean). Classify the delta: schema changed? apps/web/src changed? pyproject.toml/package-lock.json changed? Those three answers decide steps 10–11.
 2. Purge older backups first (operator requirement — frees space): rm -rf ~/backups/pre-wipe-<older>.
 3. Take ONE fresh rollback pair: pg_dump -Fc both DBs into ~/backups/pre-wipe-$(date -u +%Y%m%dT%H%M%S)/, verify each with pg_restore -l (expect ~1072/1073 TOC lines).
 4. Anchored stop. Kill watchdog + guard + services by anchored match: pgrep -f "ledgersg_watchdog[.]py" — bracket form only; the bare pattern matches your own bash -c cmdline and kills your shell.
 5. Drop/recreate both DBs (DROP DATABASE / CREATE DATABASE, owner ledgersg).
 6. Fresh schema load, both DBs, with the app-role bootstrap seam:
psql -h ~/pgrun -U ledgersg -d <db> -v ON_ERROR_STOP=1 --set=app_password=CHANGE_ME_IN_PRODUCTION -f ~/ledgersg/apps/backend/database_schema.sql
Verify the census pair from the manifest, not memory (currently 48/157 both). A full ON_ERROR_STOP load is the only proof the schema file boots clean — this path catches upstream dependency-order bugs every wave.
 7. Framework tables: manage.py migrate --noinput on both (development settings for dev, testing settings for test). This lays django_*, auth_*, token_blacklist_*.
 8. Framework placement fix — migrate lands them in core under the core-first search_path, overshooting the census. Move intruders to public (drop the core copy where a public twin exists). Target: dev = schema census (48/157), test = census + 2 (50/157), with only core.auth_group + core.auth_group_permissions remaining in core on test. CASCADE-dropping core.auth_permission takes the auth_group_permissions → auth_permission FK with it — re-add it on test.
 9. Ledger stamp (P255+ step).
env PGHOST="$HOME/pgrun" PGUSER=ledgersg PGPASSWORD=ledgersg_secret_to_change PG_BIN="$HOME/pgsql/usr/pgsql-17/bin" PGDATABASE=ledgersg_dev PGTESTDATABASE=test_ledgersg_dev .venv/bin/python scripts/_stamp_schema_rung.py --applied-by wipe-fresh-load
The P244 a3 gate demands an apply-path row for the header version; a fresh load only seeds the fresh-boot sentinel. The stamp is honest — this wipe did install the file.
10. Web rebuild only if apps/web/src changed (P255: yes, 26 files; P256: no):
rm -rf .next/standalone && CIRCLE_NODE_TOTAL=3 taskset -c 0,1 npx next build --webpack && cp -r .next/static .next/standalone/.next/
--webpack is mandatory (Turbopack's CSS worker dies here); CIRCLE_NODE_TOTAL=3 caps Next's worker farm.
11. Redis flush dbs 0 and 1 via the venv client (no redis-cli exists).
12. Services: start watchdog via daemonize.py, wait for --status 7/7 UP, then start the guard and assert pidfile PID == actual PID (the flock-refused respawn race).
13. Substrate: scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000 (hairpin, never loopback). It mints a new demo-org UUID each wipe — discover it from the orgs list, never hardcode.
14. Canonical reset: apps/backend/.venv/bin/python scripts/reset_substrate.py → expect exactly RESET OK — canonical 12 documents · 0 payments · 0 bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0 users / 0 orgs · audit orphan(s) 0 · aged 1417.00.
15. Battery (§5).
16. External sweep (§6).
17. Docs: status addendum + SKILL lesson; hash-sync to the VPS home copies and ~/.agents/skills/hostinger-vps-deployment/SKILL.md. Leave the rollback dump purgeable.
5. The battery (order matters)
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
export TEST_PG_HOST="$HOME/pgrun"
Gate	Command (abridged)	Acceptance
Lint/type	ruff check . ×3 sets; npx tsc --noEmit; npx eslint . — all taskset -c 0,1	all clean
Host patches	apply the whole 6-file set in one pass (§below), then run	—
pytest	taskset -c 0,1 .venv/bin/python -m pytest -q -rs (never -n/xdist)	= manifest backend count (4457 at P256), 0 skipped
rls_smoke	from repo root: scripts/rls_smoke.py --base http://194.164.64.163:8001 --backend-log /tmp/backend-8001.log	17/17
vitest	taskset -c 0,1 npm test (Node 24)	1343/1343
e2e	PLAYWRIGHT_BASE_URL=http://194.164.64.163:3000 … playwright test e2e/mobile-nav-ci.spec.ts	11 pass / 4 fail is the expected cage signature
Tree	git checkout -- apps/backend/tests/ after the run	clean
Host-patch set (six files — the localhost-DSN class, three spellings):
File	Sites	Patch
tests/invariants/test_journal_insert_seal_p224.py	2	host=localhost → host=/home/u413004886/pgrun
tests/security/test_journal_year_tenancy_seal_p226.py	1	same
tests/security/test_posting_txid_immutability_p227.py	1	same
tests/security/test_journal_db_invariants_p236.py	1	same
tests/security/test_schema_rung_history_p244.py	~10	sandbox psql path /home/z/my-project/pg/root/usr/lib/postgresql/17/bin → $HOME/pgsql/usr/pgsql-17/bin; -h 127.0.0.1 → socket dir
tests/gst/test_settlement_cash_linkage_p245.py	1	host=127.0.0.1 → socket
Exclude: tests/security/test_host_adaptation_env_seams_p215.py (its host=127.0.0.1 is assertion data — a tree-wide sed breaks it) and tests/security/test_docker_backend_stack_p110.py (already env-driven via PGBIN_PSQL/DB_HOST).
6. External sweep (from the workstation, via the domain)
/ → 307 · /login → 200 · /api/v1/health/ → 200 · /api/v1/organisations/ unauth → 401 · demo login (demo@ledgersg.sg / demo1234pass) → 200 · /api/v1/{org}/settings/ → 200 (igds_verification: none) · filing-break-glass → 200 NONE · uen-claim → 200 PENDING · gst/returns/ → 200. Then tail -1 ~/.local/state/ledgersg-poller/poller.log (expect up=7 down=[] … watchdog_procs=1 guard_procs=1).
Canonical-host rule: everything same-origin https://velvety-olivedrab-narwhal-24.hostingersite.com (page + /api/v1); never mix localhost/IP forms — the SameSite refresh cookie breaks.
7. Keep-alive (four independent layers)
1. Watchdog (~/ledgersg_watchdog.py): 15s tick, restart after 3 consecutive fails, backoff min(60·2^n, 300). Bounded distress guard: defer 4 ticks on ≥4 simultaneous failures, then priority recovery one-per-tick (postgresql → redis → bridge-api → backend8000 → backend8001 → bridge-web → web). Unbounded deferral caused a real outage.
2. Guard (--guard): revives the watchdog when its heartbeat ages >75s.
3. ~/.profile ensure: on SSH login, revives watchdog+guard if absent and heartbeat >120s.
4. Workstation poller (/etc/cron.d/pete-jobs, */2): independent failure domain; staleness checked before the all-UP early return; tier-1 profile revival, tier-2 anchored spawn/pidfile repair, ≥4-poll streak escalation with 10-min cooldown.
Hard limit: nothing inside the cage revives a dead watchdog; if the workstation is off and the guard+profile both fail, recovery waits for the next SSH login or manual A.9.
8. Public serving
browser → hcdn edge → LiteSpeed (.htaccess front controller) → public_html/index.php → Unix socket (~/pgrun/api.sock | web.sock) → ~/unixbridge.py → TCP hairpin → Django :8000 | Next :3000.
Measured failures that forced this: .htaccess [P] degrades to a 302 to the firewalled port; PHP-context TCP is ECONNREFUSED even on the hairpin that works from shell. PHP Authorization forwarding works; multipart is rebuilt from $_FILES/$_POST. Every proxied response carries x-ledgerproxy: php-unix-socket.
9. Rules that have each cost at least one run
- Apply the whole host-patch set in one pass, then run. Run 2 at P255 restored run 1's patches and re-failed 14 rows.
- Never sed host=127.0.0.1 tree-wide — the P215 gate carries it as assertion data.
- Bracket pgrep (ledgersg_watchdog[.]py); the bare form kills your own shell.
- Census pair from the manifest, not the prior wave (it moved 42/141 → 45/150 → 47/151 → 48/157 across waves).
- New demo-org UUID every wipe — discover it, never reuse the old id.
- Restore the tree after the battery; the next run's patches must not inherit a half-patched tree.
- A killed suite leaves committed rows — clean test-DB strays (FK order: allocations before documents) before trusting the next verdict.
- Write scripts to files, scp them; never inline into ssh '…'.
10. Review findings (things the two summaries do not tell you)
#	Finding	Severity	Fix
F1	SKILL's "current" census is stale: end-state block and §4 say 42 objects / 141 policies; live is 48/157 (lesson 35 itself says 48/157). The p213 gate pins Django + manifest test counts, not census — so it stays green while wrong.	Med	Update to 48/157, or derive from the manifest/DB like p198.
F2	SKILL §11 says vitest "1343 (161 files)"; P255 measured 165 files (161 was P242). Local count confirms 165.	Low	Update the file count.
F3	SKILL §4 says "never manage.py migrate" — but the wipe runbook requires manage.py migrate --noinput for framework tables. As written, a new agent following §4 literally breaks the wipe.	High	Scope the prohibition to domain tables; name the framework-table exception.
F4	A.9 (the survival script) starts web with npm run dev -- --webpack, while the deployed shape is standalone and the watchdog starts standalone. Running A.9 with the watchdog alive can create two Next instances sharing .next (the documented corruption mode) and serves a dev server on the domain.	High	Change A.9 to the standalone command, or label it "initial/dev-path only".
F5	The recurring wipe procedure is not a first-class SKILL section. §2–§12 are the initial install; A.13 is the now-superseded in-place ladder. The wipe lives only in status Addenda 13–15 + lessons 33–35.	Med	Add A.15 "wipe-and-redeploy" as the primary recurring runbook (stamp, placement fix, patch set inline).
F6	Status header still names the deployed commit as 2fb03f39 (P205-era) and headline pytest 3594. The "Last refreshed" line is current; the commit line is a current field that is stale.	Low	Move the commit into the addendum chain or mark it historical.
F7	Docs and code are one wave apart. VPS P255 vs local P256; P256 has no schema/web/dep delta, so the next refresh is a no-rebuild class — but the recent operator doctrine is "wipe every refresh".	Info	Decide wipe vs restart-only before starting (see §11).
F8	Rollback dump pre-wipe-20261218T210827 is still on the VPS and marked purgeable.	Low	Step 2 of the next wave.
F9	Security posture is deliberately dev-path: runserver, dev passwords, Redis password on disk. SKILL §13.1 lists the hardening; not a defect, but should not be mistaken for production-ready.	Info	Execute §13.1 before any real credential.
11. Next move
The VPS is one wave behind local. Because P256 touches no schema, no apps/web/src, no dependencies, you have two valid paths:
- Cheap: git pull on the VPS → restart both backends (load new code) → re-run pytest only. No DB work, no web rebuild.
- Wipe (if ordered): full §4b sequence — the census stays 48/157, the stamp is still required, the web rebuild is skipped this wave.
Either way, purge pre-wipe-20261218T210827 first and take a fresh rollback pair.
# Questions
I have the distilled runbook in this response. Do you want me to persist it and/or fix the doc defects I found?
Write a condensed runbook doc (Recommended)
Compaction· 135.0K in · 2.2K out
Objective
- Meticulously review docs/hostinger_vps_codebase_deployment_and_testing_summary_5.md and _6.md to understand the Hostinger VPS environment, then distill/condense the VPS facts and the deployment procedure for nordeim/ledgersg (local sync at /home/project/Ledger-SG).
Requirements
- User asked for a distilled/condensed artifact covering (a) the VPS environment and (b) the steps/procedure to deploy the codebase — not a verbatim restatement.
- Review must be meticulous: read the real files on disk, not only the pasted excerpts.
- No file output path/format was specified by the user; distillation deliverable not yet produced.
Decisions
- Read canonical sources (docs/ledgersg-hostinger-vps-deployment_SKILL.md, docs/hostinger_vps_codebase_deployment_and_testing_status.md, docs/changes_merge_request_with_justifications.md) rather than trusting the two summaries alone, since the summaries reference them as authoritative.
- Distinguished stale vs current: the summaries document P255; local repo HEAD is already P256 (d0564123), so any distilled procedure must be forward-applicable, not pinned to P255 numbers.
Work State
Completed
- Read both summaries in full (324 and 140 lines) — summary_5 is the P255 execution transcript; summary_6 is the structured state doc (Objective/Requirements/Decisions/Work State/Blocked/Next Move/Relevant Files/Important Context).
- Read canonical status report (1000 lines) and SKILL (2452 lines) heading maps; enumerated Addenda 1–15 and SKILL sections §0–§15 plus Appendices A.1–A.14.
- Read CR doc heading map: CR-1…CR-4 merged upstream at P215; CR-5 (host-DSN/sandbox-path seams) still open and only recorded in SKILL lesson 35 + status Addendum 15.
- Confirmed local git state: HEAD d0564123 ("P256 (session 518)… backend 4434 → 4457, badge 5886"), with docs/hostinger_vps_codebase_deployment_and_testing_summary_6.md, docs/archive/*, ss4.1 untracked.
Active
- Synthesizing the condensed VPS + deployment distillation; not yet written to a file or presented.
Blocked
- (none)
Next Move
1. Produce the distilled artifact: VPS environment facts (cage quirks, socket-only PG, Redis :16379, Node 24, task pinning) + the canonical wipe-and-redeploy sequence + battery + external verification.
2. Include the host-patch discipline (six-file set, apply whole in one pass, exclude test_host_adaptation_env_seams_p215.py) and the _stamp_schema_rung.py step.
3. Flag P255→P256 drift (pytest 4434 → 4457, badge 5863 → 5886) so the procedure is not applied with stale expected counts.
4. Ask the user where to write the distillation if a file is wanted.
Relevant Files
- docs/hostinger_vps_codebase_deployment_and_testing_summary_6.md: structured state of the P255 wave (decisions, work state, blocked, next move, host quirks, wipe sequence).
- docs/hostinger_vps_codebase_deployment_and_testing_summary_5.md: verbatim P255 execution transcript (commands, failures, patch runs 1–3).
- docs/ledgersg-hostinger-vps-deployment_SKILL.md: canonical procedure — §0 environment, §2–§12 phases, §13 survival, Appendices A.1–A.14 (A.9 restart, A.12 watchdog, A.13 refresh, A.14 patch-drop).
- docs/hostinger_vps_codebase_deployment_and_testing_status.md: canonical status report, Addenda 1–15 (latest = Addendum 15, P255).
- docs/changes_merge_request_with_justifications.md: CR-1…CR-4 (merged P215) with snippets; CR-5 absent.
- docs/hostinger-vps-watchdog-monitor.py: workstation cron poller (canonical, hardened tiers).
- scripts/_stamp_schema_rung.py: ledger stamp writer, new mandatory wipe step (env PGHOST/PGUSER/PGPASSWORD/PG_BIN/PGDATABASE/PGTESTDATABASE).
- apps/backend/tests/security/test_host_adaptation_env_seams_p215.py: seam gate; its host=127.0.0.1 strings are assertion data — must be excluded from sed patches.
- API_CLI_Usage_Guide.md: API contract used for auth/Viewer verification journeys.
- /etc/cron.d/pete-jobs: sudo-installed cron.d entry (*/2 * * * * pete /opt/venv/bin/python3 /home/project/Ledger-SG/docs/hostinger-vps-watchdog-monitor.py).
Important Context
- SSH: ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163; proceed on best judgment without blocking.
- Host quirks: loopback TCP dead (Unix sockets or public-IP hairpin 194.164.64.163); port 6379 blocked → Redis :16379 + requirepass ~/.redis_pass; no gcc (zig cc only); 64 visible CPUs → wrap heavy work in taskset -c 0,1; /tmp noexec; periodic mass-kills and cage restarts.
- PG: dedicated cluster ~/pgdata, socket dir ~/pgrun, binaries ~/pgsql/usr/pgsql-17/bin; DBs ledgersg_dev + test_ledgersg_dev.
- Canonical wipe sequence: purge older ~/backups/pre-* → fresh pg_dump -Fc pair (TOC-verify) → anchored stop (bracket pgrep ledgersg_watchdog[.]py, never bare) → DROP/CREATE both DBs → fresh psql -v ON_ERROR_STOP=1 -f database_schema.sql → migrate both → framework placement fix (dev = schema census, test = census+2) + re-add auth_group_pe_permission_id_fk_auth_permission_id → _stamp_schema_rung.py both DBs → web rebuild iff apps/web/src changed (CIRCLE_NODE_TOTAL=3 npx next build --webpack, copy .next/static into standalone) → Redis flush (venv client, dbs 0+1) → watchdog converge 7/7 → guard (pidfile==actual) → bootstrap substrate → reset_substrate.py RESET OK → battery → external sweep.
- Battery: ruff ×3 / tsc / eslint clean; pytest single-process taskset -c 0,1 .venv/bin/python -m pytest -q -rs with TEST_REDIS_URL/TEST_PG_HOST/PGBIN_PSQL/DB_HOST/DB_USER; rls_smoke 17/17 from repo root vs :8001; vitest Node 24 only.
- Host-patch set (six files): host=localhost→socket in p224 (2), p226 (1), p227 (1), p236 (1); p244 sandbox psql path /home/z/my-project/pg/root/usr/lib/postgresql/17/bin + -h 127.0.0.1 (10 sites); host=127.0.0.1 in p244/p245. Grep-discover each refresh; apply whole set in one pass; restore with git checkout -- apps/backend/tests/.
- e2e permanently blocked in cage: Chromium pthread_create: Resource temporarily unavailable; best mobile-nav-ci 11 passed / 4 failed — recorded as environment-blocked, not app-red (86/86 pass on canonical sandbox).
- Public domain: https://velvety-olivedrab-narwhal-24.hostingersite.com via PHP front-controller + ~/unixbridge.py (~/pgrun/api.sock→Django :8000, ~/pgrun/web.sock→Next :3000); same-origin rule — never mix localhost/IP forms.
- Services: postgresql, redis, backend8000, backend8001, web, bridge-web, bridge-api (7/7); logs /tmp/backend.log, /tmp/backend-8001.log, /tmp/web.log, /tmp/bridge-*.log; pidfiles /tmp/daemon-*.pid.
- VPS state: clean at d7f7a25d (P255), 7/7 UP; retained rollback ~/backups/pre-wipe-20261218T210827/ (purgeable on acceptance).
- Local uncommitted per summary docs: SKILL lesson 35 + status Addendum 15 — but current git status shows those as committed/tracked and instead only summary_6 + archive files untracked; verify before acting.
- Demo substrate: user demo@ledgersg.sg/demo1234pass; demo org UUID changes every wipe (P255 prefix 9e551477), discover via orgs list — count by org id, not name.
- Open upstream candidate CR-5: env seams for the three spellings of the host-path class (localhost DSNs, sandbox psql path, 127.0.0.1 subprocess/DSN hosts) — needs TEST_PG_HOST-style upstream fix.
+18 commands, 12 thoughts, 4 reads
I have everything I need from the canonical sources. Writing the condensed runbook now.
+4 commands, 5 edits, 5 thoughts
Created the condensed runbook at docs/hostinger_vps_deployment_runbook.md (650 lines, untracked — not committed).
What it covers
- §0 Manifest truth — read scripts/status_manifest.json at the deployed commit; P255 (VPS) vs P256 (local HEAD) figures, with the P256 delta shape (backend/tests/docs only → no web rebuild, no schema/rung).
- §1 Environment card — host/access, the five cage quirks (dead loopback, blocked 6379, firewalled non-standard ports, no gcc, thread rationing), topology/paths, ports, roles, DBs, .env keys, logs/pidfiles.
- §2 Keep-alive — four layers (watchdog → guard → profile ensure → workstation poller), exact start/verify commands, supervised 7-service set, and the documented hard limit.
- §3 Path choice — delta-classification commands mapping to restart-only vs wipe.
- §4 Recurring wipe-and-redeploy — 15 ordered steps with copy-paste blocks: purge old backups → fresh verified pg_dump -Fc pair → bracket-safe anchored stop → drop/create DBs → fresh ON_ERROR_STOP load with --set=app_password → migrate both DBs → framework placement fix + test FK re-add → _stamp_schema_rung.py --applied-by wipe-fresh-load → conditional web rebuild (skip at P256) → Redis flush → watchdog/guard 7/7 + pidfile check → bootstrap + RESET OK → battery → external sweep → docs sync.
- §5 Battery — lint/type ×3, single-process pytest (manifest count, 0 skipped), rls_smoke 17/17, Node 24 vitest, and the honest cage e2e signature (11/4, environment-blocked).
- §6 Host-patch set — six-file table for the CR-5 family, grep-discovery commands, apply-whole-once rule, the p215 assertion-data exclusion, restore step.
- §7–§10 — domain proxy path, troubleshooting symptom→fix map, pre/during/post checklist, and the deliberate dev-path security posture.
- §11 Canonical-source caveats — the eight stale/contradictory spots in SKILL/status (42/141 census, 161 files, the migrate contradiction, A.9 dev-web command, stale status commit line, wipe not being a first-class SKILL appendix, e2e reporting, open CR-5).
Verification done while writing
- Re-confirmed the exact host-patch files/sites at local HEAD (p224 ×2, p226 ×1, p227 ×1, p236 ×1, p244 sandbox path + 127.0.0.1 hosts, p245 DSN; p215 excluded; p110 env-driven).
- Confirmed manifest contents and current local HEAD counts (backend 4457, vitest 1343, e2e 86, badge 5886).
- Confirmed §4 step 8 placement details and the test FK name against summary_6.md.
The file is ready for review; I left the canonical SKILL/status docs untouched.
