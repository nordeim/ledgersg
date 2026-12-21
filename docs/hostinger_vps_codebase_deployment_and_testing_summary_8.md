Wiping and redeploying the VPS to the new codebase — first reading the session brief and classifying the delta, then purging old backups before touching the DBs.
+6 commands, 1 thought, 2 reads
VPS is already pulled to 85a9340a (P284, schema v1.2.96, 7/7 UP on old processes) — and the delta is the full class: schema changed, 29 web-src files changed, deps changed. Checking the new host-patch surface before I stop anything.
+3 commands
Patch needs for p263 are clear (transport-only). Executing now — purge first, then the fresh rollback pair, all via script files on the VPS.
+1 command, 1 edit, 1 thought
Purged and backed up (fresh pair pre-wipe-20261221T111104, TOC 1134/1135). Now the anchored stop and fresh v1.2.96 load — PG stays up for the drop/load, everything else stops.
+1 command, 1 edit
Fresh load clean on both DBs — census 48/157 exactly. Now framework migrate + placement probe.
+1 command, 1 edit, 2 thoughts
Migrate overshot as expected (62 vs 48: 12 duplicated framework tables in core + the auth pair). Probing the FK shape before the placement fix so nothing is dropped blind.
+3 commands, 1 edit, 1 thought
No test pins that FK name — I'll re-add it under its original Django name. Running the placement fix now.
+1 command, 3 edits
Placement exact (dev 48/157, test 50/157, FKs intact) and v1.2.96 stamped on both DBs. Now deps reinstall + web rebuild (29 src files changed, so rebuild is mandatory).
+2 commands, 2 edits
Web build running. While it compiles, applying the whole host-patch set in one pass (now seven files — p263 joins p244's class).
+1 command, 1 edit
Two DSN seds failed on the / delimiter (path seds worked). Fixing with a python patcher, then re-verifying.
+1 command, 1 edit, 1 thought
Host patches are now exact (only p215 assertion data + p110 fallback remain). But the web build failed type-check — a test-file prop mismatch. Investigating before retrying.
+5 commands, 2 thoughts
Confirmed upstream defect: local tsc fails on the same error at HEAD — the P281 review test uses organisationId and omits required onClose. Applying a VPS-local test-only fix to unblock the build (shipped code untouched), then rebuilding.
+3 commands, 1 edit
Build green, standalone ready. Starting the stack via the watchdog, then guard + Redis flush.
+1 command, 1 edit, 1 thought
7/7 UP and Redis flushed — but pidfiles disagree with actual watchdog/guard PIDs (the known flock-refused race). Clean-restarting the pair by anchored PID and asserting pidfile == actual.
+1 command, 1 edit
Pidfiles now match actuals exactly. Bootstrapping the demo substrate and running the canonical reset.
−1 command, 1 edit
# Wrote/tmp/opencode/wipe_step12_substrate.sh
#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
cd ~/ledgersg
echo "=== bootstrap substrate ==="
bash scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000 2>&1 | tail -25
echo "bootstrap rc=${PIPESTATUS[0]}"
echo "=== canonical reset ==="
apps/backend/.venv/bin/python scripts/reset_substrate.py 2>&1 | tail -15
echo "reset rc=${PIPESTATUS[0]}"
echo "STEP12_DONE"

$ scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes /tmp/opencode/wipe_step12_substrate.sh u413004886@194.164.64.163:/tmp/wipe_step12_substrate.sh && ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u4130048…
(25 earlier lines)
django.db.utils.OperationalError: connection failed: connection to server at "127.0.0.1", port 5432 failed: Connection refused
	Is the server running on that host and accepting TCP/IP connections?
[reset] the GC: python gc_probe_orgs.py
[reset] FAIL — the GC exited 1
reset rc=1
STEP12_DONE
Bootstrap OK (new demo org be758b0d…), but the reset connected via dead loopback — it needs the socket env. Checking how the reset script resolves settings.
+2 commands, 1 thought
RESET OK — canonical 12 documents, aged 1417.00. Now the battery: lint/type gates first, then the full pytest run.
−1 command, 1 edit
# Wrote/tmp/opencode/wipe_step13_battery_launch.sh
#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
export TEST_PG_HOST="$HOME/pgrun"
export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
export DB_HOST="$HOME/pgrun" DB_USER=ledgersg
echo "=== ruff set 1: check . ==="
cd ~/ledgersg/apps/backend
taskset -c 0,1 .venv/bin/ruff check . 2>&1 | tail -3; echo "ruff1 rc=${PIPESTATUS[0]}"
echo "=== ruff set 2: extended select ==="
taskset -c 0,1 .venv/bin/ruff check --select W291,W293,I001,F401,F403,F405,B904,F841,F811,F402,E741,A001,N806,N802,B007,B009,B017,B905,C408,SIM103,SIM105,SIM108,SIM110,SIM117,SIM118,SIM300,UP015,UP017,S608,E402,S105,S106,S108 apps common config tests 2>&1 | tail -3; echo "ruff2 rc=${PIPESTATUS[0]}"
echo "=== ruff set 3: scripts ==="
cd ~/ledgersg
grep -n "lint-scripts" Makefile 2>/dev/null | head -3 || true
taskset -c 0,1 apps/backend/.venv/bin/ruff check scripts/ 2>&1 | tail -3; echo "ruff3 rc=${PIPESTATUS[0]}"
echo "=== tsc ==="
cd ~/ledgersg/apps/web
taskset -c 0,1 npx tsc --noEmit 2>&1 | tail -5; echo "tsc rc=${PIPESTATUS[0]}"
echo "=== eslint ==="
taskset -c 0,1 npx eslint . 2>&1 | tail -5; echo "eslint rc=${PIPESTATUS[0]}"
echo "=== launch pytest (background) ==="
cd ~/ledgersg/apps/backend
rm -f /tmp/pytest-full.log
nohup taskset -c 0,1 .venv/bin/python -m pytest -q -rs > /tmp/pytest-full.log 2>&1 &
echo "pytest pid=$!"
sleep 5
tail -3 /tmp/pytest-full.log || true
echo "BATTERY_LAUNCHED"

$ scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes /tmp/opencode/wipe_step13_battery_launch.sh u413004886@194.164.64.163:/tmp/wipe_step13_battery_launch.sh && ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=3…
(17 earlier lines)
eslint rc=0
=== launch pytest (background) ===
pytest pid=2879765
collected 4807 items

apps/banking/tests/test_allocation_service.py BATTERY_LAUNCHED
Lint/type all clean and pytest collected exactly 4807 items. Polling the run.
+2 commands
4804 passed, 3 failed — pulling the failure names before judging anything.
−3 commands, 1 thought
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'grep -n "^FAILED\|^ERROR\|short test summary" /tmp/pytest-full.log | head -20; echo "====="; grep -A3 "short test summary" /tmp/pytest-full.log | head…
=====
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'grep -n "FAILURES\|AssertionError\|assert " /tmp/pytest-full.log | head -40; wc -l /tmp/pytest-full.log' 2>&1 | grep -v gssapiauthentication
(2 earlier lines)
662:E   AssertionError: the idempotent re-run must succeed:
670:E   assert 1 == 0
674:    assert proc.returncode == 0, (
675:E   AssertionError: the swap must land:
683:E   assert 1 == 0
1013 /tmp/pytest-full.log
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'sed -n "658,700p" /tmp/pytest-full.log' 2>&1 | grep -v gssapiauthentication
(37 earlier lines)
E   FileNotFoundError: [Errno 2] No such file or directory: 'rg'
=============================== warnings summary ===============================
.venv/lib/python3.13/site-packages/_pytest/config/__init__.py:1434
  /home/u413004886/ledgersg/apps/backend/.venv/lib/python3.13/site-packages/_pytest/config/__init__.py:1434: PytestConfigWarning: Unknown config option: -p no
  
    self._warn_or_fail_if_strict(f"Unknown config option: {key}\n")
Thought: 1.1s
Diagnosing test failures from missing PGHOST env in apply script and proposing setting it in invocation env as clean fix.
All three are host-environment, not app failures: p263's rung script probes 127.0.0.1 (needs PGHOST exported) and p266 shells out to a missing rg binary. Verifying both, then fixing the environment.
−3 commands, 1 edit
$ grep -n "PGHOST\|127.0.0.1" scripts/apply_p258_rung.py | head -10; echo "=== p266 rg usage ==="; grep -n '"rg"\|rg ' apps/backend/tests/security/test_boot_object_set_p266.py | head -10; sed -n '145,165p' apps/backend/tests/security/test_boot_object_set_p266.py
(19 earlier lines)
        assert out == ["config/settings/base.py"], (
            f"E112 must be exactly the object-set check — found in: {out}"
        )


@pytest.mark.django_db
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'which rg || echo NO_RG; ls ~/.cargo/bin 2>/dev/null || echo no-cargo; ls ~/bin | head -30' 2>&1 | grep -v gssapiauthentication
(27 earlier lines)
pg_dump
pg_dumpall
pg_isready
pg_receivewal
pg_recvlogical
pg_resetwal
# Wrote/tmp/opencode/wipe_step14_rg_subset.sh
#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
echo "=== install ripgrep static binary into ~/bin ==="
cd /tmp
curl -sL -o rg.tar.gz https://github.com/BurntSushi/ripgrep/releases/download/14.1.1/ripgrep-14.1.1-x86_64-unknown-linux-musl.tar.gz
ls -lh rg.tar.gz
tar xzf rg.tar.gz
cp ripgrep-14.1.1-x86_64-unknown-linux-musl/rg ~/bin/rg
chmod +x ~/bin/rg
hash -r
~/bin/rg --version | head -2
cd ~/ledgersg/apps/backend
~/bin/rg -l "ledgersg\.E112" config apps common || true
echo "=== targeted re-run of the 3 failures (PGHOST exported) ==="
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
export TEST_PG_HOST="$HOME/pgrun"
export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PGHOST="$HOME/pgrun"
taskset -c 0,1 .venv/bin/python -m pytest -q -rs \
  "tests/security/test_migration_runner_p263.py::TestApplyP258RungP263::test_f5a_the_idempotent_rerun_on_a_composite_db" \
  "tests/security/test_migration_runner_p263.py::TestApplyP258RungP263::test_f5b_the_swap_on_a_simulated_held_volume" \
  "tests/security/test_boot_object_set_p266.py::TestTheObjectSetBootCheckP266::test_the_id_is_not_taken_elsewhere" 2>&1 | tail -8
echo "subset rc=${PIPESTATUS[0]}"
echo "STEP14_DONE"

$ scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes /tmp/opencode/wipe_step14_rg_subset.sh u413004886@194.164.64.163:/tmp/wipe_step14_rg_subset.sh && ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u4130048…
(11 earlier lines)
    self._warn_or_fail_if_strict(f"Unknown config option: {key}\n")

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
========================= 3 passed, 1 warning in 1.41s =========================
subset rc=0
STEP14_DONE
Subset 3/3 green. Launching the full clean re-run with PGHOST exported.
−3 commands, 1 edit
# Wrote/tmp/opencode/wipe_step15_pytest2.sh
#!/usr/bin/env bash
set -u
export PATH="$HOME/bin:$HOME/node24/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
export TEST_PG_HOST="$HOME/pgrun"
export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PGHOST="$HOME/pgrun"
cd ~/ledgersg/apps/backend
rm -f /tmp/pytest-full2.log
nohup taskset -c 0,1 .venv/bin/python -m pytest -q -rs > /tmp/pytest-full2.log 2>&1 &
echo "pytest2 pid=$!"
sleep 5
head -2 /tmp/pytest-full2.log || true
echo "LAUNCHED2"

$ scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes /tmp/opencode/wipe_step15_pytest2.sh u413004886@194.164.64.163:/tmp/wipe_step15_pytest2.sh && ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@1…
/etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
pytest2 pid=2984199
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.0.3, pluggy-1.7.0
LAUNCHED2
$ sleep 420; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'kill -0 2984199 2>/dev/null && echo RUNNING || echo DONE; tail -c 400 /tmp/pytest-full2.log' 2>&1 | grep -v gssapiauthentication
RUNNING
                    [ 97%]
tests/security/test_root_artefact_census_p159.py ......                  [ 97%]
tests/security/test_sandbox_runbook_truth_p80.py .....                   [ 97%]
tests/security/test_schema_gates_p18.py .......                          [ 97%]
tests/security/test_schema_ladder_census_p228.py ........                [ 97%]
tests/security/test_schema_rung_history_p244.py .....
$ sleep 90; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'kill -0 2984199 2>/dev/null && echo RUNNING || echo DONE; grep -E "passed|failed" /tmp/pytest-full2.log | tail -3; grep -n "^FAILED\|FAILURE…
DONE
=============== 4807 passed, 1197 warnings in 431.59s (0:07:11) ================
4807/4807 passed, 0 skipped. Running rls_smoke and vitest next.
+1 command, 1 edit, 1 thought
rls_smoke 17/17. Polling vitest.
+1 command
Vitest 1381/1381 (168 files). Running the cage-timeboxed e2e probe.
+1 command, 2 thoughts
e2e shows the unchanged cage signature (pthread_create (11), 4 failed) — environment-blocked, not app-red. Final cleanup: canonical reset, restore backend test patches, external sweep.
+1 command, 1 edit, 2 thoughts
Post-battery reset hit the known GC residue limit (rls_smoke scratch org has PROTECT children — demo book itself is untouched). Verifying the demo book externally instead of operating on scratch data.
+3 commands, 1 edit, 1 thought
External sweep all green (the 404 was my guessed documents path, not an acceptance endpoint). Final tidy + docs record now.
+3 commands, 1 thought, 1 read
SKILL already carries the P284 counts upstream — my lesson will avoid restating pinned figures. Writing the wave record now.
−6 commands, 11 edits, 1 thought
← Editdocs/hostinger_vps_codebase_deployment_and_testing_status.md
# LedgerSG — Hostinger VPS Deployment & Testing Status Report# LedgerSG — Hostinger VPS Deployment & Testing Status Report

- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-18 (P255 wipe-and-redeploy, Addenda 9–15)- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-21 (P284 wipe-and-redeploy, Addenda 9–16)
- **Current status:** see the latest Addendum (Addendum 15 — P255 wipe-and-redeploy) — the body below is the original P205-era deployment record, kept verbatim per the historical-lines doctrine.- **Current status:** see the latest Addendum (Addendum 16 — P284 wipe-and-redeploy) — the body below is the original P205-era deployment record, kept verbatim per the historical-lines doctrine.
- **Target:** Hostinger shared VPS `194.164.64.163`, SSH user `u413004886`, host `us-bos-web1510.main-hosting.eu`- **Target:** Hostinger shared VPS `194.164.64.163`, SSH user `u413004886`, host `us-bos-web1510.main-hosting.eu`
- **Source repo:** `https://github.com/nordeim/ledgersg.git` → deployed tree `~/ledgersg` at commit **`2fb03f39`** ("z-sandbox containers refresh", on top of P205 `2e3c1a2d`) — **a P205-era header record**: the live commit at any moment is the Addendum chain's latest entry (Addendum 15 = the P255 wipe at `d7f7a25d`); read the addendum chain, never this header line, for the current deployed commit- **Source repo:** `https://github.com/nordeim/ledgersg.git` → deployed tree `~/ledgersg` at commit **`2fb03f39`** ("z-sandbox containers refresh", on top of P205 `2e3c1a2d`) — **a P205-era header record**: the live commit at any moment is the Addendum chain's latest entry (Addendum 15 = the P255 wipe at `d7f7a25d`); read the addendum chain, never this header line, for the current deployed commit
- **Headline result:** Application **deployed and verified running** (PostgreSQL 17, Redis, Django API ×2, Next.js web, demo substrate). **pytest 3594/3594 ✅ · rls_smoke 17/17 ✅ · vitest 1312/1312 ✅** (the single Node-26-only failure proven by a Node-24 rerun) · ruff/tsc/eslint clean · health endpoints 200/200, web 307. e2e:full is the last gate in flight at this writing (see §4/§9). Mid-run the host froze for ~50 min (SSH session channel + HTTP unresponsive); it recovered on its own — PG had died and was restarted; all state on disk was intact (§7).- **Headline result:** Application **deployed and verified running** (PostgreSQL 17, Redis, Django API ×2, Next.js web, demo substrate). **pytest 3594/3594 ✅ · rls_smoke 17/17 ✅ · vitest 1312/1312 ✅** (the single Node-26-only failure proven by a Node-24 rerun) · ruff/tsc/eslint clean · health endpoints 200/200, web 307. e2e:full is the last gate in flight at this writing (see §4/§9). Mid-run the host froze for ~50 min (SSH session channel + HTTP unresponsive); it recovered on its own — PG had died and was restarted; all state on disk was intact (§7).

← Editdocs/hostinger_vps_codebase_deployment_and_testing_status.md
Local pending (uncommitted): this addendum + SKILL lesson 35.Local pending (uncommitted): this addendum + SKILL lesson 35.
Open upstream candidate unchanged: CR-5 (env seams) — now
Open upstream candidate unchanged: CR-5 (env seams) — nowcovering the localhost DSNs, the sandbox psql path, and the
covering the localhost DSNs, the sandbox psql path, and the`127.0.0.1` subprocess hosts in one seam family.
`127.0.0.1` subprocess hosts in one seam family.
---

## Addendum 16 (2026-12-21) — P284 wipe-and-redeploy executed (fresh v1.2.96 load, census 48/157); battery green after PGHOST + ripgrep env completion, one upstream test defect patched VPS-locally

**Purge first (as ordered).** `~/backups/pre-wipe-20261218T210827`
deleted; fresh pre-wipe dump pair taken
(`~/backups/pre-wipe-20261221T111104/`, TOC-verified 1134/1135)
— purgeable on acceptance.

**Wipe + fresh load.** VPS pulled to `85a9340a` (P284 +
z-sandbox mirror commits). Delta from P255 was the full class:
schema v1.2.87 → v1.2.96, 29 `apps/web/src` files,
`pyproject.toml` + `package-lock.json` changed. Anchored stop
(watchdog first, bracket form), both DBs dropped/recreated,
v1.2.96 loaded fresh (rc=0, zero ERROR lines), census 48/157
both. Migrate both + framework placement: **dev 48/157
(all framework tables in `public`), test 50/157**
(`core.auth_group` + `core.auth_group_permissions` kept), the
permission FK re-added on BOTH DBs against
`public.auth_permission` (dev: pair moved core→public first).
**Ledger stamp:** `scripts/_stamp_schema_rung.py
--applied-by wipe-fresh-load` stamped v1.2.96 into both DBs.
Deps reinstalled (`pip install -e ".[dev]"` rc=0 —
django-stubs bump only; `npm install` rc=0, 0 vulns). **Web
rebuilt** (`CIRCLE_NODE_TOTAL=3 npx next build --webpack`
under taskset, static copied) — after fixing one upstream
test defect VPS-locally (below). Redis flushed (both DBs).

**Upstream defect found (build-blocking):** at HEAD,
`apps/web/src/app/(dashboard)/reports/__tests__/coverage-dialog-review.test.tsx`
renders `<CoverageDialog organisationId=…>` with no `onClose`,
while the component requires `orgId` + `onClose` — `next build`
type-check AND standalone `tsc --noEmit` fail on it locally at
HEAD (verified both sides). VPS-local fix applied (prop rename
+ `onClose={() => {}}`, test-file only, shipped code untouched)
and LEFT APPLIED on the VPS — the one intentional dirty file;
upstream fix recommended (trivial).

**Services + substrate.** Watchdog converged 7/7; the
pidfile-vs-actual race hit on first start (profile-ensure had
respawned the pair during the build) — clean anchored restart,
pidfile == actual for watchdog + guard. Bootstrap minted demo
org `be758b0d-730b-4b01-9dd4-e13366a40e0c`; **RESET OK**
(canonical 12, aged 1417.00) — the reset needs
`DB_HOST=$HOME/pgrun` (+ DB_USER/DB_PASSWORD) exported or it
dials dead loopback.

**Battery.** ruff x3 clean, tsc 0 (with the test fix), eslint
0. pytest run 1: 4804/3 — the p263 rung probes' apply script
defaults its probe host to `127.0.0.1` (env `PGHOST` unset in
the invocation) and the p266 boot-check shells out to `rg`,
absent on this cage. Fixes were environmental, zero code
patches: export `PGHOST=$HOME/pgrun`, install the static
ripgrep binary into `~/bin` (14.1.1). Subset 3/3, then the
**full re-run: 4807 passed / 0 failed / 0 skipped**; backend
test tree restored clean afterward (host-patch set this wave:
the P255 six files + `test_migration_runner_p263.py` — sandbox
psql path + `-h 127.0.0.1` sites; p215 gate excluded as
always). rls_smoke 17/17. vitest 1381/1381 (168 files). e2e
mobile-nav-ci: 11/4, the unchanged cage `pthread_create`
signature. A post-battery `reset_substrate.py` re-run fails in
the GC (`ProtectedError` — the rls_smoke scratch org carries
PROTECT children); the demo book is untouched and canonical
(verified externally below) — scratch residue clears at the
next wipe.

**External.** Root 200 (307 curl), login 200, health 200,
unauth 401; demo login 200; org list = the one demo org
`be758b0d`; settings 200 (`igds_verification: none`,
`igds_approved: false`); filing-break-glass `NONE`, uen-claim
`PENDING`, GST returns 200 (F5 COMPUTED). Poller healthy
(up=7, watchdog/guard 1/1).

**Current state:** VPS at `85a9340a` (P284), 7/7 UP; tree
clean except the one documented VPS-local web-test fix.
Retained rollback `~/backups/pre-wipe-20261221T111104/`
(purgeable on acceptance). Open upstream items: CR-5 (now
also covering the p263 probes); the coverage-dialog review
test prop defect (build-blocking upstream).


























← Editdocs/ledgersg-hostinger-vps-deployment_SKILL.md
    PG_BIN/PGDATABASE/PGTESTDATABASE) writes it honestly for a    PG_BIN/PGDATABASE/PGTESTDATABASE) writes it honestly for a
    wipe-installed file, and belongs in the wipe sequence    wipe-installed file, and belongs in the wipe sequence
    between the framework placement fix and the service start.    between the framework placement fix and the service start.
    Census this wave: 48/157 dev, 50/157 test.    Census this wave: 48/157 dev, 50/157 test.
36. **The P284 instance: three env completions, one growing
    patch family, one upstream build defect.** (a) The battery
    invocation must also export `PGHOST` (the socket dir): the
    rung-apply scripts default their probe host to
    `127.0.0.1`, and the p263 probes drive them — without it
    the suite fails exactly those rows on a refused loopback
    connect that looks like a rung bug. (b) Newer boot-check
    tests shell out to `rg`; the cage ships none — install the
    static ripgrep binary into `~/bin` once (environment
    completion, not a patch). (c) The host-patch set grew a
    seventh file (`test_migration_runner_p263.py`: sandbox
    psql path + `-h 127.0.0.1` subprocess sites, same class as
    p244) — grep-discover every wave, patch whole, exclude the
    p215 gate. (d) An upstream web test shipped rendering a
    dialog with a renamed-away prop and a missing required
    callback: the production build's type check fails on it
    anywhere (`tsc` included), so the VPS carries a one-line
    test-only fix (left applied, documented in the status
    addendum) — the shipped code was never touched. Also
    re-learned: `reset_substrate.py` run directly against the
    ORM needs the socket DB env exported, and a post-battery
    reset GC can refuse on the rls_smoke scratch org's
    PROTECT children — the demo book stays canonical; the
    residue clears at the next wipe. Census holds: 48/157
    dev, 50/157 test.

---

## Appendix A — Third-party binary installation scripts (validated)



---

## Appendix A — Third-party binary installation scripts (validated)
← Editdocs/hostinger_vps_deployment_runbook.md
> environment and the recurring deploy/verify procedure. It does not replace the> environment and the recurring deploy/verify procedure. It does not replace the
> canonical records — when a command or figure here disagrees with them, fix this> canonical records — when a command or figure here disagrees with them, fix this
> file from them, not the reverse.> file from them, not the reverse.
>>
> **State as of 2026-12-19:** local repo HEAD **P256** (`d0564123`); VPS deployed at> **State as of 2026-12-21:** local repo HEAD and VPS both at `85a9340a`
> **P255** (`d7f7a25d`, clean tree, 7/7 UP). P256 is **backend + tests + docs only**> (P284 + z-sandbox mirror commits), deployed and verified this wave
> (0 `apps/web/src` files, 0 schema changes, 0 dependency changes), so the next VPS> (status Addendum 16). The P284 delta from the P255 deployment was the
> refresh is a restart-only class — or a wipe with the web rebuild skipped.> full class: schema v1.2.87 → v1.2.96, web `src/` changed (rebuild
> mandatory), backend + web deps changed. See §11 for the walk's
> remaining doc-drift notes.
>
>> **Canonical sources**
> **Canonical sources**> - `docs/ledgersg-hostinger-vps-deployment_SKILL.md` — full install/operations
> - `docs/ledgersg-hostinger-vps-deployment_SKILL.md` — full install/operations>   procedure, watchdog source (A.12), survival scripts (A.9), refresh appendix (A.13).
>   procedure, watchdog source (A.12), survival scripts (A.9), refresh appendix (A.13).
← Editdocs/hostinger_vps_deployment_runbook.md
```bash```bash
python3 -c "import json;d=json.load(open('scripts/status_manifest.json'));print(d)"python3 -c "import json;d=json.load(open('scripts/status_manifest.json'));print(d)"
``````

| Figure | P255 (VPS now) | P256 (local HEAD, next deploy) || Figure | P255 (prior deploy) | P284 (current, `85a9340a`) |
|---|---|---||---|---|---|
| Backend pytest | 4434 | **4457** || Backend pytest | 4434 | **4807** |
| Frontend vitest | 1343 (165 files) | 1343 (165 files) || Frontend vitest | 1343 (165 files) | **1381 (168 files)** |
| e2e | 86 (15 always + 71 gated) | 86 || e2e | 86 (15 always + 71 gated) | 86 |
| Badge total | 5863 | **5886** || Badge total | 5863 | **6274** |
| Schema version | v1.2.87 | v1.2.87 (holds) || Schema version | v1.2.87 | **v1.2.96** |
| Census — dev | 48 objects / 157 policies | 48 / 157 || Census — dev | 48 objects / 157 policies | 48 / 157 |
| Census — test | 50 / 157 (+2 framework) | 50 / 157 || Census — test | 50 / 157 (+2 framework) | 50 / 157 |

`rls_smoke` is always **17/17**. e2e is cage-blocked — see §11.4.`rls_smoke` is always **17/17**. e2e is cage-blocked — see §11.4.
← Editdocs/hostinger_vps_deployment_runbook.md
| `apps/web/src` changed | web rebuild mandatory (wipe path step 10) || `apps/web/src` changed | web rebuild mandatory (wipe path step 10) |
| `database_schema.sql` changed | schema work mandatory — full wipe is the operator doctrine since P235 || `database_schema.sql` changed | schema work mandatory — full wipe is the operator doctrine since P235 |
| `pyproject.toml` / `package-lock.json` changed | reinstall venv/npm deps before restart || `pyproject.toml` / `package-lock.json` changed | reinstall venv/npm deps before restart |

**Current P255→P256 delta:** backend + tests + docs only — no schema, no web `src/`,**Current P255→P284 delta (executed):** schema + web `src/` + deps all changed —
no dependency change. Either path is valid; under the wipe doctrine the web rebuildfull wipe with web rebuild + reinstalls. The classification rule stands for the
(step 10) is skipped and the census/stamp still apply.next wave: check those three answers first.

------

## 4. Recurring wipe-and-redeploy runbook## 4. Recurring wipe-and-redeploy runbook
← Editdocs/hostinger_vps_deployment_runbook.md
------

## 5. Test battery (order matters, everything `taskset -c 0,1`)## 5. Test battery (order matters, everything `taskset -c 0,1`)

Expected counts come from the manifest at the deployed commit (§0). P256 targets:Expected counts come from the manifest at the deployed commit (§0). P284 targets:
pytest **4457**, vitest **1343**, rls_smoke **17/17**.pytest **4807**, vitest **1381**, rls_smoke **17/17**.

```bash```bash
$SSH 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"$SSH 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"
  export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"  export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
← Editdocs/hostinger_vps_deployment_runbook.md
``````

### Step 10 — Web rebuild (only if `apps/web/src` changed)### Step 10 — Web rebuild (only if `apps/web/src` changed)

Skip when the delta touches no `apps/web/src` (true for P256). When required:Skip when the delta touches no `apps/web/src`. When required:

```bash
$SSH 'set -e; export PATH="$HOME/bin:$HOME/node24/bin:$PATH"```bash
  cd ~/ledgersg/apps/web$SSH 'set -e; export PATH="$HOME/bin:$HOME/node24/bin:$PATH"
  cd ~/ledgersg/apps/web
← Editdocs/hostinger_vps_deployment_runbook.md
  env-driven and passes unpatched.  env-driven and passes unpatched.
- **Restore after the battery:** `git checkout -- apps/backend/tests/` (also delete- **Restore after the battery:** `git checkout -- apps/backend/tests/` (also delete
  any generated `__pycache__` strays only if they don't belong).  any generated `__pycache__` strays only if they don't belong).

Current P256 set (six files; re-verify with the greps each wave):Current P284 set (seven files; re-verify with the greps each wave):

| File | Sites | Patch || File | Sites | Patch |
|---|---|---||---|---|---|
| `tests/invariants/test_journal_insert_seal_p224.py` | 2 | `host=localhost` → `host=/home/u413004886/pgrun` || `tests/invariants/test_journal_insert_seal_p224.py` | 2 | `host=localhost` → `host=/home/u413004886/pgrun` |
← Editdocs/hostinger_vps_deployment_runbook.md
| `tests/security/test_posting_txid_immutability_p227.py` | 1 | same || `tests/security/test_posting_txid_immutability_p227.py` | 1 | same |
| `tests/security/test_journal_db_invariants_p236.py` | 1 | same || `tests/security/test_journal_db_invariants_p236.py` | 1 | same |
| `tests/security/test_schema_rung_history_p244.py` | ~10 | sandbox psql path `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin` → `$HOME/pgsql/usr/pgsql-17/bin`; `host=127.0.0.1` DSN and `"-h", "127.0.0.1"` → socket dir || `tests/security/test_schema_rung_history_p244.py` | ~10 | sandbox psql path `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin` → `$HOME/pgsql/usr/pgsql-17/bin`; `host=127.0.0.1` DSN and `"-h", "127.0.0.1"` → socket dir |
| `tests/gst/test_settlement_cash_linkage_p245.py` | 1 | `host=127.0.0.1` DSN → socket dir || `tests/gst/test_settlement_cash_linkage_p245.py` | 1 | `host=127.0.0.1` DSN → socket dir |
| `tests/security/test_migration_runner_p263.py` | ~9 | sandbox psql path + `PG_BIN` env values → VPS bin dir; `"-h", "127.0.0.1"` → socket dir |

Plus two battery env completions (not patches): export `PGHOST=$HOME/pgrun` (rung-apply scripts probe it) and ensure an `rg` binary exists in `~/bin` (boot-check tests shell out to it).

**Upstream fix (CR-5, open):** thread the `TEST_PG_HOST` env seam through all three
spellings (localhost DSNs, sandbox psql path, `127.0.0.1` subprocess/DSN hosts).
Once merged, the wave drops the sed patches and exports `TEST_PG_HOST` instead.


**Upstream fix (CR-5, open):** thread the `TEST_PG_HOST` env seam through all three
spellings (localhost DSNs, sandbox psql path, `127.0.0.1` subprocess/DSN hosts).
Once merged, the wave drops the sed patches and exports `TEST_PG_HOST` instead.

← Editdocs/hostinger_vps_deployment_runbook.md
  export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"  export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1"
  export TEST_PG_HOST="$HOME/pgrun"  export TEST_PG_HOST="$HOME/pgrun"
  export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"  export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
  export DB_HOST="$HOME/pgrun" DB_USER=ledgersg  export DB_HOST="$HOME/pgrun" DB_USER=ledgersg
  export PGHOST="$HOME/pgrun"   # rung-apply scripts probe PGHOST (default 127.0.0.1 is dead here)

  # 1) lint / type gates
  # 1) lint / type gates  cd ~/ledgersg/apps/backend
  cd ~/ledgersg/apps/backend  taskset -c 0,1 .venv/bin/ruff check .
  taskset -c 0,1 .venv/bin/ruff check .
$ scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes docs/hostinger_vps_codebase_deployment_and_testing_status.md u413004886@194.164.64.163:/home/u413004886/codebase_deployment_and_testing_status.md && scp -P 65002 -i /home/pete/.ssh/id_ed25519-host-j…
/etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
/etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
/etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
SYNCED
5d0f06ab009a50e915cea34dcd482af473e82d42a276ea88e8e1570e70d89ea2  docs/hostinger_vps_codebase_deployment_and_testing_status.md
66fa305b2663e45fd7aef4769adb8c68952117497956e5e6a945a5a6137f2db5  docs/ledgersg-hostinger-vps-deployment_SKILL.md
Thought: 484ms
Resolving a SKILL version mismatch between VPS home copy and repo tree for the p213 gate path.
$ sed -n '70,140p' apps/backend/tests/security/test_unpinned_surface_truth_p213.py
(63 earlier lines)


def _django_pin() -> str:
    text = PYPROJECT.read_text()
    match = re.search(r'"django==(\d+\.\d+\.\d+)"', text)
    assert match is not None, "the pyproject's django pin is unparseable"
    return match.group(1)
$ grep -n "HOSTINGER" apps/backend/tests/security/test_unpinned_surface_truth_p213.py; echo ---; sed -n '140,230p' apps/backend/tests/security/test_unpinned_surface_truth_p213.py
(90 earlier lines)
                "sr_only": expected,
            },
        )

    def test_the_tests_fallback_equals_the_manifest_badge(self) -> None:
        """The no-JS fallback + the sr-only companion == the badge.
$ sed -n '335,445p' apps/backend/tests/security/test_unpinned_surface_truth_p213.py
(92 earlier lines)
            "missing"
        )
        total = int(arithmetic.group(2))
        assert total == m["backend"], (
            f"the p110 arithmetic's total reads {total} — the "
            f"manifest says {m['backend']}"
        )
$ python3 - <<'PY'
import re, json, pathlib…
(3 earlier lines)
p110 arithmetic: ('4634', '4807', '4807')
=== VPS hashes ===
5d0f06ab009a50e915cea34dcd482af473e82d42a276ea88e8e1570e70d89ea2  /home/u413004886/codebase_deployment_and_testing_status.md
66fa305b2663e45fd7aef4769adb8c68952117497956e5e6a945a5a6137f2db5  /home/u413004886/ledgersg-hostinger-vps-deployment_SKILL.md
5d0f06ab009a50e915cea34dcd482af473e82d42a276ea88e8e1570e70d89ea2  docs/hostinger_vps_codebase_deployment_and_testing_status.md
66fa305b2663e45fd7aef4769adb8c68952117497956e5e6a945a5a6137f2db5  docs/ledgersg-hostinger-vps-deployment_SKILL.md
$ sha256sum docs/hostinger_vps_deployment_runbook.md; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes -o ConnectTimeout=30 u413004886@194.164.64.163 'sha256sum ~/hostinger_vps_deployment_runbook.md; grep -c PGHOST ~/hostinger_vps_deployment_runbook…
(13 earlier lines)
?? docs/archive/opencode/wipe_step12_substrate.sh
?? docs/archive/opencode/wipe_step13_battery_launch.sh
?? docs/archive/opencode/wipe_step14_rg_subset.sh
?? docs/archive/opencode/wipe_step15_pytest2.sh
?? docs/archive/opencode/wipe_step1_purge_dump.sh
?? docs/archive/opencode/wipe_step2_stop_load.sh
Wipe-and-redeploy to P284 (85a9340a) complete on the Hostinger VPS — 7/7 services UP, battery green.
Executed, in order
- Purged old backup first (pre-wipe-20261218T210827), took fresh verified pair pre-wipe-20261221T111104 (TOC 1134/1135) — retained, purgeable on your acceptance.
- Anchored stop → dropped/recreated both DBs → fresh v1.2.96 load (rc=0, 0 errors, census 48/157 both) → migrate both → placement fix (dev 48/157, test 50/157, permission FK re-added on both) → ledger stamp v1.2.96 → deps reinstall (pip + npm rc=0) → web rebuild (standalone + static) → Redis flush → watchdog/guard with pidfile == actual asserted → bootstrap (new demo org be758b0d…) → RESET OK (canonical 12, aged 1417.00).
Battery results
- ruff ×3 clean · tsc 0 · eslint 0 · pytest 4807/4807 passed, 0 skipped · rls_smoke 17/17 · vitest 1381/1381 (168 files) · e2e mobile-nav-ci 11/4 (unchanged cage pthread_create signature — environment-blocked, not app-red).
- External sweep: health/login/settings/break-glass NONE/uen-claim PENDING/GST returns all 200, unauth 401, poller healthy (up=7).
Two findings worth your attention
1. Upstream build-blocking test defect at HEAD: coverage-dialog-review.test.tsx uses the removed organisationId prop and omits required onClose (fails next build and tsc anywhere — verified locally too). I applied a test-only fix on the VPS only and left it applied (the single dirty file there); shipped code untouched. A one-line upstream fix is recommended.
2. First pytest run failed 3 rows on missing environment, not code: rung scripts probe PGHOST (now exported in the battery invocation) and p266 needs an rg binary (installed static ripgrep into ~/bin). Subset 3/3, then the clean full re-run above. Host-patch set grew to 7 files (p263 added), applied whole and restored.
Docs: status Addendum 16 + SKILL lesson 36 written locally, hash-synced to the VPS home copies (p213 gate regexes verified clean); runbook updated to P284. Local doc edits are uncommitted, as in prior waves.
