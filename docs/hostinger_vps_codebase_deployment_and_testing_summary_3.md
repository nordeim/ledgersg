P222→P235 refresh with a full wipe-and-redeploy requested. First I'll purge the old VPS backups, then inspect the new schema delta (session_476.md) to choose ladder-upgrade vs. full reload, redeploy, and re-run the battery.
−2 commands, 1 thought, 1 read, 1 tool
→Skill "ledgersg-hostinger-vps-deployment"
→Explored: 1 read
$ git log --oneline -20; echo ---; git status --short; echo ---; cat scripts/status_manifest.json; echo ---; head -120 CHANGELOG.md
(159 earlier lines)
  contracts ride unchanged (the r3/r4 controls).
- **The create-f8 race catch narrows to the DDL's own violation
  (the P219 doctrine).** The P233 catch was a BARE
  `except IntegrityError` → re-read → return winner; a NON-unique
  violation on the insert (a CHECK/NOT-NULL/FK class) coinciding
  with a concurrently-committed F8 would answer a WRONG 201 "race
  won", masking a genuine failure. The catch now matches
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'echo "== VPS HEAD =="; cd ~/ledgersg && git log -1 --oneline; git status --short | head -20; echo "== backups =="; du -sh ~/backups/* 2>/dev/null; ls -la ~/backups/ 2>/dev…
(59 earlier lines)
-rw-r--r--  1 u413004886 o1010546989   1929 Dec 13 13:55 .profile
-rw-r--r--  1 u413004886 o1010546989   1192 Dec 13 09:44 .profile.bak-20261213
-rw-r--r--  1 u413004886 o1010546989   1131 Dec 13 13:55 .profile.bak-20261213-watchdog
drwxr-xr-x  2 u413004886 o1010546989   4096 Dec 13 22:20 __pycache__
drwxr-xr-x  4 u413004886 o1010546989   4096 Dec 13 12:46 redis
-rw-r--r--  1 u413004886 o1010546989     33 Dec 13 07:40 .redis_pass
Thought: 1.0s
Inventorying existing backups and stray files before deleting older backups to free storage, then reviewing schema migration rungs from v1.
Local and VPS are both at aafd0774 (P235, schema v1.2.76, pytest 4117). Backups are just two pre-refresh-* dirs (2.5 MB). Purging them now per your instruction, then I'll map the v1.2.67→v1.2.76 delta to decide the wipe path.
−7 commands, 6 thoughts
$ ls scripts/apply_p*_rung.py 2>/dev/null; echo ---; ls scripts/ | grep -i -E "rung|bump" | head -30; echo ---; git diff --stat 8610a37f..HEAD -- apps/backend/pyproject.toml apps/web/package.json apps/web/package-lock.json apps/backend/uv.lock 2>/dev/null | tail -5; echo…
(55 earlier lines)
9238:-- v1.2.70 (2026-12-16) — the P227 fresh-eyes-audit rung (this
9260:--   (c) the v1.2.68 rung block's seal_line_insert + trigger DDL
9283:-- v1.2.69 (2026-12-16) — the P226 P224-doctrine-completion rung (the
9457:-- transaction's start), and the v1.2.69 rung above REWROTE the same
9469:-- v1.2.67 (2026-12-15) — the P221 IGDS evidence rung (report 3 A3-M05 /
9503:-- v1.2.67 (2026-12-15) — the P221 IGDS evidence-model rung (report 3
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'echo "== backup-like inventory =="; find ~/backups -type f | head -20; find ~ -maxdepth 2 -name "*.bak*" -o -maxdepth 2 -name "rung*.sql" -o -maxdepth 2 -name "*.dump" 2>/…
(21 earlier lines)
apps/backend/apps/coa/views.py
apps/backend/apps/core/authentication.py
apps/backend/apps/core/models/app_user.py
apps/backend/apps/core/models/audit_event_log.py
...(backend delta files):
31
Thought: 1.6s
Assessing a full wipe and redeploy versus partial laddering due to missing script versions and truncated diff output.
Thought: 1.3s
Proceeding with purging older database backups and extracts while retaining caches and taking a fresh pre-wipe dump.
$ git diff --stat 8610a37f..HEAD -- apps/web/src apps/web/package.json | tail -3; echo ---; git show --stat aafd0774 | head -15; echo ---; git show --stat 9ee38665 | head -15; echo ---; git diff --name-only 8610a37f..HEAD | wc -l; git diff --name-only 8610a37f..HEAD -- a…
(25 earlier lines)
---
431
apps/web/.env.example
apps/web/e2e/passkey.spec.ts
apps/web/e2e/passwordless.spec.ts
apps/web/scripts/p223_screenshots.mjs
$ grep -n "A\.13\|A\.14" docs/ledgersg-hostinger-vps-deployment_SKILL.md | head; echo ===; awk '/^### A\.13/,/^### A\.15/' docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -120
(99 earlier lines)
full guide), `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`
(the normal-sandbox twin of this skill), and
`codebase_deployment_and_testing_status.md` (the executed run's
report). If this host's quirks ever change (loopback restored,
gcc installed), delete the corresponding workaround — and this
skill's §0 — rather than carrying them forward unexamined.
Thought: 1.3s
Evaluating a safe database wipe and redeploy for a demo substrate with a pre-wipe backup.
Thought: 179ms
Refining the wipe plan by separating cache cleanup risks from backup storage impact.
$ grep -c "auth_group" apps/backend/database_schema.sql; grep -n "CREATE TABLE.*auth_group\|auth_group (" apps/backend/database_schema.sql | head -3; echo ---; ls scripts/ | grep -i -E "bootstrap|reset_substrate|compact" ; echo ---; grep -n "substrate-reset" Makefile; ec…
(26 earlier lines)
958:**§4b The role-password bootstrap seam (P172 — the step the plain load
1120:documented seeder (idempotent — safe on every bootstrap):
1199:interpreter that carries pip's bootstrap (`/path/to/pip-carrying-python -m
1423:bootstrapped with a demo user, organisation, contact and posted accounting
1427:email, a random password, and a unique org UEN — bootstraps the §9
1455:# The runner does all of it (mint -> bootstrap -> suite -> teardown):
$ grep -n "ruff" docs/DEPLOYMENT.md | head -8; grep -rn "lint-scripts\|ruff check" Makefile | head -8; echo ---; grep -n "mobile-nav" Makefile; sed -n '1,60p' Makefile
(33 earlier lines)

substrate-reset:
	$(PYTHON) scripts/reset_substrate.py

substrate-reset-full:
	$(PYTHON) scripts/reset_substrate.py --full
$ grep -rn "auth_group" scripts/ .github/workflows/ docs/DEPLOYMENT.md 2>/dev/null | head -10; echo ---; grep -rn "run-syncdb\|migrate" .github/workflows/ci.yml 2>/dev/null | head -15; echo ---; grep -n "MIGRATION_MODULES" apps/backend/config/settings/testing.py apps/bac…
(14 earlier lines)
public.django_session
public.auth_permission
public.django_content_type
core.auth_group_permissions
public.django_celery_beat_solarschedule
0
Thought: 538ms
Analyzing Django migration behavior and schema differences between dev and test databases.
Thought: 128ms
Comparing schema load versus migrate paths and planning wipe-redeploy steps for dev and test DBs.
Framework tables come from manage.py migrate (CI §9 sequence) — that's the test-DB recipe. Executing now: step 1 — purge the old backups (the two pre-refresh-* dirs + my leftover rung extracts), then a fresh pre-wipe dump as the rollback point.
−2 commands, 2 thoughts
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'rm -rf ~/backups/pre-refresh-20261214T084338 ~/backups/pre-refresh-20261215T110129 ~/rung66.sql ~/rung67.sql ~/rung67_fix.sql; echo "purged. remaining:"; ls -la ~/backups/…
/etc/ssh/ssh_config line 53: Unsupported option "gssapiauthentication"
purged. remaining:
total 8
drwxr-xr-x  2 u413004886 o1010546989 4096 Dec 16 21:04 .
drwxr-xr-x 24 u413004886 apache      4096 Dec 16 21:04 ..
4.0K	/home/u413004886/backups
/dev/sda4        21T   11T   11T  52% /home/u413004886
$ sed -n '770,810p' docs/DEPLOYMENT.md; echo ===; grep -n "lint" apps/backend/Makefile | head -15
(50 earlier lines)
56:lint-mechanical:
60:# L-batch survived precisely because NOTHING linted scripts/ (INFO-P58-1:
63:# selector as lint-mechanical, scoped to ../../scripts (the repo's
68:lint-scripts:
89:lint-mypy:
97:lint-mypy-tests:
148:check: lint format-check typecheck test
Thought: 1.8s
Reviewing ruff lint targets and Makefile lines to plan backup, service stop, and database wipe sequence.
Thought: 1.4s
Sequencing pidfile-based service stops, port checks, and Redis flush before database drop and schema reload.
Old backups purged (~/backups empty). Now the fresh pre-wipe dump + anchored service stop, then the DB wipe/reload.
+3 commands, 1 thought
That loop killed its own shell (self-matching cmdline — the exact trap recorded in lesson 26). Checking state with a bracket-safe pattern:
+1 command
Watchdog gone, both DBs recreated empty. Loading the v1.2.76 schema fresh into both:
−1 command, 2 thoughts
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; for DB in ledgersg_dev test_ledgersg_dev; do echo "== $DB =="; $PGB/psql -h ~/pgrun -U ledgersg -d $DB -v ON_ERROR_STOP=1 -f ~/ledgersg…
(8 earlier lines)
rc=0
ALTER TABLE
ALTER TABLE
ALTER TABLE
objects=42
policies=141
Thought: 840ms
Analyzing Django migration differences between test and dev databases regarding public schema table counts and search_path settings.
Thought: 445ms
Investigating why dev database lacks core.auth_group despite public framework tables and search_path configuration.
Both DBs at census 42/141 on fresh v1.2.76. Before the framework migrate, checking which settings put tables in public (the prior dev state) vs core (the prior test state):
−2 commands, 1 thought
$ sed -n '160,220p' apps/backend/config/settings/base.py; echo ===TESTING===; cat apps/backend/config/settings/testing.py | head -60
(114 earlier lines)
# mutating base's dicts in place (the P10 crash class).
#
# P62/BE-C1: DB_NAME reads the ENVIRONMENT ONLY (os.environ.get), never
# decouple — decouple's AutoConfig walks up from config/settings/ and stops
# at the FIRST .env, and the documented dev apps/backend/.env carries
# DB_NAME=ledgersg_dev, which silently retargeted the suite (and pytest's
# no-flag default test-DB creation) at the DEV database: a bare `pytest`
Thought: 28ms
Analyzing Django DATABASES search_path behavior and migration routing to diagnose schema placement differences between DEV and TEST environments.
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg/apps/backend; export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PATH="$HOME/bin:$PATH"; DJANGO_SETTINGS_MODULE=config.settings.testing taskset -c 0,1 .venv/bin/p…
(5 earlier lines)
objects=56
core.auth_group
core.auth_group_permissions
core.django_session
public.django_migrations
public.django_session
Test census overshot to 56 (framework tables landed in core, prior state was 44 with only the auth pair there). Checking the custom DB router/backend for the intended placement:
+2 commands, 3 thoughts
The backend hardcodes a core-first search_path, so migrate lands framework tables in core. The prior state (census 44 test / 42 dev) had them in public — I'll move them there, keeping only the auth pair in core on test:
−3 commands, 1 thought
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; echo "== core-resident tables on test (non-schema) =="; $PGB/psql -h ~/pgrun -U ledgersg -d test_ledgersg_dev -tAc "SELECT tablename FR…
(15 earlier lines)
token_blacklist_outstandingtoken
totp_device
totp_recovery_code
user_organisation
webauthn_challenge
webauthn_credential
Thought: 3ms
Comparing core schema tables against domain schemas to identify and relocate framework tables to public while handling duplicates.
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; $PGB/psql -h ~/pgrun -U ledgersg -d test_ledgersg_dev -tAc "SELECT schemaname||'\''.'\''||tablename FROM pg_tables WHERE schemaname IN …
(8 earlier lines)
core.django_celery_beat_periodictasks
core.django_celery_beat_solarschedule
core.django_content_type
core.django_session
core.token_blacklist_blacklistedtoken
core.token_blacklist_outstandingtoken
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; for T in auth_permission django_admin_log django_celery_beat_clockedschedule django_celery_beat_crontabschedule django_celery_beat_inte…
(9 earlier lines)
dropped core.django_session (public copy exists)
dropped core.token_blacklist_blacklistedtoken (public copy exists)
dropped core.token_blacklist_outstandingtoken (public copy exists)
objects=44
policies=125
public_fw=13
Census 44 restored (the 125 was my typo — '.invoicing literal). Verifying policies + the auth FKs after the CASCADE drops:
−2 commands, 1 thought
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; $PGB/psql -h ~/pgrun -U ledgersg -d test_ledgersg_dev -tAc "SELECT '\''policies='\''||count(*) FROM pg_policies WHERE schemaname IN ('\…
policies=141
core.auth_group_permissions -> core.auth_group
Thought: 631ms
Analyzing a missing database foreign key constraint and its impact on Django ORM queries and test behavior.
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; $PGB/psql -h ~/pgrun -U ledgersg -d test_ledgersg_dev -tAc "SELECT conname FROM pg_constraint WHERE contype='\''f'\'' AND conrelid='\''…
token_blacklist_blacklistedtoken_token_id_fkey
ALTER TABLE
core.auth_group_permissions -> auth_permission : auth_group_pe_permission_id_fk_auth_permission_id
core.auth_group_permissions -> core.auth_group : auth_group_permissions_group_id_b120cbf9_fk_auth_group_id
Test DB faithful at 44/141. Now dev DB: migrate + move all framework intruders to public (census back to 42):
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg/apps/backend; export PATH="$HOME/bin:$PATH"; DJANGO_SETTINGS_MODULE=config.settings.development taskset -c 0,1 .venv/bin/python manage.py migrate --noinput 2…
(13 earlier lines)
dropped core.django_celery_beat_clockedschedule (public exists)
dropped core.django_session (public exists)
dropped core.token_blacklist_outstandingtoken (public exists)
dropped core.token_blacklist_blacklistedtoken (public exists)
objects=42
policies=141
Dev census 42/141 restored. Flushing stale Redis caches and pulling the exact service-start commands from SKILL A.9:
−3 commands
$ awk '/^### A\.9/,/^### A\.10/' docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -80; echo ===; grep -n "daemonize" docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -20
(95 earlier lines)
759:   `daemonize web rc=0` 12:09:09 → healthy by +50s poll, new pid
852:  backends + web via `daemonize.py`. Verify **in-box**:
977:    "next dev"`-class patterns can kill your *daemonized* servers
1003:    `daemonize.py` writes the pidfile pre-exec; a flock-*refused*
1230:  --requirepass "$(cat ~/.redis_pass)" --daemonize yes --dir ~/redis/data \
1322:    --requirepass "$PW" --daemonize yes --dir ~/redis/data --save '' --appendonly no \
$ sed -n '700,745p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(39 earlier lines)
| `<svc>: DOWN xN (…)` | Nth consecutive failed check (logged at 1, then every 6th) |
| `<svc>: RESTARTING (failures=3, backoff_level=K)` | threshold met — stop+start executing |
| `stopping pid …` / `SIGKILL sent` | pidfile stop in progress / grace expired |
| `daemonize <svc>: rc=0` | fresh instance launched |
| `<svc>: next restart eligible in Ns` | backoff armed if it stays down |
| `<svc>: recovered` | UP again after failures (note: after a *watchdog* restart the counter was reset, so recovery shows via heartbeat/`--status`, not this line) |
| `host distress suspected (N services down, tick K) — deferring restarts (M ticks left)` | freeze guard engaged (bounded: 4 ticks) |
$ grep -n "guard" ~/ledgersg_watchdog.py 2>/dev/null | head -3; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PW=$(cat ~/.redis_pass); ~/redis/root/usr/bin/redis-cli -p 16379 -a "$PW" --no-auth-warning FLUSHALL; mkdir -…
(6 earlier lines)
backend8001: down (ConnectionRefusedError: [Errno 111] Connection refused)
web: down (ConnectionRefusedError: [Errno 111] Connection refused)
bridge-web: down (ConnectionRefusedError: [Errno 111] Connection refused)
bridge-api: down (ConnectionRefusedError: [Errno 111] Connection refused)
677460 bash -c PW=$(cat ~/.redis_pass); ~/redis/root/usr/bin/redis-cli -p 16379 
677466 python3 /home/u413004886/ledgersg_watchdog.py
Watchdog is converging (expected distress-defer window). Waiting for convergence:
−1 command
$ sleep 150; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'python3 ~/ledgersg_watchdog.py --status; echo ---; pgrep -af "ledgersg_watchdog[.]py" | cut -c1-75; echo ---; tail -n 6 ~/logs/watchdog.log' 2>&1 | grep -v "Uns…
(11 earlier lines)
[2026-12-16T21:07:45] web: RESTARTING (failures=7, backoff_level=0)
[2026-12-16T21:07:45] daemonize web: rc=0 
[2026-12-16T21:07:45] web: next restart eligible in 60s if still down
[2026-12-16T21:07:45] bridge-web: RESTARTING (failures=7, backoff_level=0)
[2026-12-16T21:07:45] daemonize bridge-web: rc=0 
[2026-12-16T21:07:45] bridge-web: next restart eligible in 60s if still down
7/7 UP on the wiped/reloaded stack. The guard layer (--guard) is missing though — checking how it was originally launched:
−2 commands
$ grep -n "guard" docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -25
(18 earlier lines)
2156:    the spawn exit harmlessly). The guard is itself started via
2157:    daemonize.py (name watchdog-guard, log ~/logs/watchdog-guard.log)
2162:    log(f"guard start (pid={os.getpid()}) — watching {HEARTBEAT}")
2169:            log(f"guard: watchdog heartbeat stale ({age:.0f}s) — spawning watchdog")
2174:            log(f"guard: spawn rc={rc} {out[:120]}")
2179:    log("guard stopping")
2186:    ap.add_argument("--guard", action="store_true", help="run the meta-watchdog loop")
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" /usr/bin/bash -lc "exec python3 ~/ledgersg_watchdog.py --guard"; sleep 8; pgrep -a…
(7 earlier lines)
[substrate] step 3b — bank account OK (50d7f203-20f8-4311-a48f-5942c1816e4f, created)
[substrate] step 4a — invoice OK (91e3c940-0c77-4dfa-bd3b-861083a28a23, created)
[substrate] step 4b — credit note OK (1135558c-32a9-472a-84ea-766e0877c891, APPROVED)
[substrate] step 4c — pagination fodder OK (ledger lines: 36, approved invoices: 11)
[substrate] step 5 — F5 return OK
[substrate] complete — the first e2e:full run has its data.
Bootstrap complete on fresh v1.2.76 (new demo org 8dc6239a…). Running the substrate reset/verification gate:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg; export DB_HOST="$HOME/pgrun" DB_USER=ledgersg DB_PORT=5432 PATH="$HOME/bin:$PATH"; taskset -c 0,1 apps/backend/.venv/bin/python scripts/reset_substrate.py 2…
(8 earlier lines)
[compactor] deleted: 0 documents (+lines), 0 payments (+allocations), 0 bank transactions, 0 stray bank accounts, 0 stray contacts, 0 journal entries (+lines)
[compactor] canonical state: 12 documents (CN-00001, INV-00001, INV-00002, INV-00003, INV-00004, INV-00005, INV-00006, INV-00007, INV-00008, INV-00009, INV-00010, INV-00011) · 0 payments · 0 bank transactions · 1 bank account(s) · 1 contact(s) · 12 journal entries
[reset] the GC: python gc_probe_orgs.py
[reset] the compactor: python compact_demo_substrate.py
RESET OK — canonical 12 documents · 0 payments · 0 bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0 users / 0 orgs · audit orphan(s) 0 · aged 1417.00
reset rc=0
RESET OK — canonical substrate exact on the fresh DB. Redeploy done; battery starts with the lint/type gates (checking the ×3 ruff selectors first):
−2 commands
$ sed -n '53,100p' apps/backend/Makefile
(41 earlier lines)
# [P183] -> 4647/325; the birth pin lands at the measured post-slice
# count — the fixture-typed annotator's first shrink). The pin lives in
# scripts/.mypy_tests_baseline (repo root); the count may NEVER grow.
lint-mypy-tests:
	python3 ../../scripts/mypy_ratchet.py --tests

# Database
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"; cd ~/ledgersg/apps/backend; echo "--- ruff full (backend tree) ---"; taskset -c 0,1 .venv/bin/python -m ruff ch…
(4 earlier lines)
--- ruff scripts ---
All checks passed!
--- tsc ---
tsc rc=0
--- eslint ---
eslint done rc=0
Lint/type gates clean. Full pytest (4117 expected, including the in-suite mypy-ratchet row):
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg/apps/backend; rm -rf .pytest_cache; export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1" TEST_PG_HOST="$HOME/pgrun" PGBIN_PSQL="$HOME…
(1 earlier line)
tion refused
E   	Is the server running on that host and accepting TCP/IP connections?
================== 7 failed, 4110 passed in 443.28s (0:07:23) ==================
--- lastfailed ---
['tests/invariants/test_journal_insert_seal_p224.py::TestTheFourProbesP224::test_t11_append_to_posted_entry_is_refused', 'tests/security/test_journal_year_tenancy_seal_p226.py::TestTheLineageSealProbesP226::test_n4_interleaved_append_is_refused', 'tests/security/test_journal_year_tenancy_seal_p226.py::TestTheLineageSealProbesP226::test_n5_future_posted_at_append_is_refused', 'tests/security/test_journal_year_tenancy_seal_p226.py::TestTheControlsP226::test_control_the_legacy_sentinel_is_never_appendable', 'tests/security/test_posting_txid_immutability_p227.py::TestPostingTxidImmutabilityP227::test_the_re_stamp_is_refused', 'tests/security/test_posting_txid_immutability_p227.py::TestPostingTxidImmutabilityP227::test_a_noop_update_passes', 'tests/security/test_posting_txid_immutability_p227.py::TestPostingTxidImmutabilityP227::test_the_guard_list_survives_on_the_orm_path']
4110/4117 — the 7 failures are the new journal-seal probe tests connecting to dead loopback 127.0.0.1:5432. Checking their connection seam:
−1 command, 2 thoughts
$ grep -n "localhost\|127\.0\.0\.1\|PGHOST\|getenv\|environ" apps/backend/tests/invariants/test_journal_insert_seal_p224.py apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py apps/backend/tests/security/test_posting_txid_immutability_p227.py | head -25
apps/backend/tests/invariants/test_journal_insert_seal_p224.py:214:        "host=localhost port=5432 dbname=test_ledgersg_dev "
apps/backend/tests/invariants/test_journal_insert_seal_p224.py:251:            "host=localhost port=5432 dbname=test_ledgersg_dev "
apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py:75:    "host=localhost port=5432 dbname=test_ledgersg_dev "
apps/backend/tests/security/test_posting_txid_immutability_p227.py:37:    "host=localhost port=5432 dbname=test_ledgersg_dev "
Thought: 1.3s
Evaluating DSN host override options and checking environment variable and filesystem write constraints.
Thought: 82ms
Choosing a VPS-local sed patch for DSN host over env overrides and documenting the tree change.
Hardcoded host=localhost DSNs in the three new probe files. Checking the helper shape before deciding the fix:
−1 command, 1 thought
$ sed -n '205,260p' apps/backend/tests/invariants/test_journal_insert_seal_p224.py; echo ===; sed -n '65,85p' apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py
(72 earlier lines)
def _committed_substrate(marker: str) -> dict[str, str]:
    """Connection 1: a committed org + FY pair + periods + accounts +
    an app_user — everything the probes need, torn down by the caller.

    The org carries TWO fiscal years (FY2024 Jan-Dec + FY2025) and TWO
    periods (Jan-2024 in FY2024 + Jan-2026 in FY2025 — the N2 pairing
Thought: 91ms
Applying the existing TEST_PG_HOST env seam to three files and using a VPS-local unix socket path as a temporary patch.
The literal DSNs missed the P215 TEST_PG_HOST seam (CR-3 precedent). Applying the VPS-local socket patch to the 3 files, re-running the 7 + full suite, then restoring the tree clean:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg; grep -c "host=localhost" apps/backend/tests/invariants/test_journal_insert_seal_p224.py apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py a…
(4 earlier lines)
 apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py | 2 +-
 apps/backend/tests/security/test_posting_txid_immutability_p227.py | 2 +-
 3 files changed, 4 insertions(+), 4 deletions(-)
tests/security/test_posting_txid_immutability_p227.py ...                [100%]

============================== 7 passed in 0.36s ===============================
7/7 green under the socket patch. Full suite re-run for the honest count, then tree restore:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg/apps/backend; rm -rf .pytest_cache; export TEST_REDIS_URL="redis://:$(cat ~/.redis_pass)@194.164.64.163:16379/1" TEST_PG_HOST="$HOME/pgrun" PGBIN_PSQL="$HOME…
tests/test_xml_hardening_p14.py .....                                    [100%]

======================= 4117 passed in 411.05s (0:06:51) =======================
--- lastfailed ---
none (clean)
tree restored:
(empty=clean)
4117/4117 clean, tree restored. rls_smoke + vitest next:
−2 commands
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"; cd ~/ledgersg; echo "--- rls_smoke ---"; apps/backend/.venv/bin/python scripts/rls_smoke.py --base http://194.1…
(3 earlier lines)
17/17 steps green as ledgersg_app
--- vitest ---
 Test Files  160 passed (160)
      Tests  1314 passed (1314)
   Start at  21:25:14
   Duration  230.94s (transform 3.39s, setup 14.20s, import 24.97s, tests 100.23s, environment 72.03s)
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'export PATH="$HOME/bin:$PATH"; cd ~/ledgersg/apps/web; timeout 300 env PLAYWRIGHT_BASE_URL=http://194.164.64.163:3000 taskset -c 0,1 npx playwright test e2e/mobile-nav-ci.…
(2 earlier lines)
  4 failed
    [chromium] › e2e/mobile-nav-ci.spec.ts:180:7 › Mobile navigation — the CI contract (P59/FE-P59-M1, no backend) › the drawer toggle opens/closes and the closed aside is visibility-hidden at 375 
    [chromium] › e2e/mobile-nav-ci.spec.ts:232:7 › Mobile navigation — the CI contract (P59/FE-P59-M1, no backend) › P23/FE-M1: the drawer slide transitions the standalone `translate` property (the compiled v4 contract) 
    [chromium] › e2e/mobile-nav-ci.spec.ts:272:7 › Mobile navigation — the CI contract (P59/FE-P59-M1, no backend) › Escape closes the open drawer (P12/A-1) 
    [chromium] › e2e/mobile-nav-ci.spec.ts:292:7 › Mobile navigation — the CI contract (P59/FE-P59-M1, no backend) › the desktop band: toggle hidden, aside sticky and visible at 1280 (P13) 
e2e rc=0
Same cage e2e signature (11/4, environment-blocked). External verification through the domain:
+1 command
Heredoc got mangled — writing the probe as a file instead:
−3 commands, 2 edits
# Wrote/tmp/opencode/probe_p235.py
import json, urllib.request, urllib.error
BASE = "https://velvety-olivedrab-narwhal-24.hostingersite.com"
def call(path, method="GET", token=None, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body else None,
        headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")
for label, path in [("root", "/"), ("login page", "/login"), ("health", "/api/v1/health/"), ("unauth orgs", "/api/v1/organisations/")]:
    code, _ = call(path)
    print(f"{label}: {code}")
code, body = call("/api/v1/auth/login/", method="POST", body={"email": "demo@ledgersg.sg", "password": "demo1234pass"})
print("demo login POST:", code)
token = json.loads(body)["tokens"]["access"]
code, body = call("/api/v1/organisations/", token=token)
rows = json.loads(body)
rows = rows.get("results", rows if isinstance(rows, list) else [])
print("orgs list:", code, "| orgs:", [(o.get("name"), o.get("id", "")[:8]) for o in rows])
oid = rows[0]["id"]
code, body = call(f"/api/v1/{oid}/settings/", token=token)
d = json.loads(body); d = d.get("data", d)
print("settings GET:", code, "| igds_verification:", d.get("igds_verification"), "| igds_approved:", d.get("igds_approved"))
code, body = call(f"/api/v1/{oid}/gst-returns/", token=token)
print("gst-returns list:", code)

$ python3 /tmp/opencode/probe_p235.py
root: 200
login page: 200
health: 200
unauth orgs: 401
demo login POST: 200
orgs list: 200 | orgs: [('Ledger Demo Pte Ltd', '8dc6239a')]
settings GET: 200 | igds_verification: none | igds_approved: False
gst-returns list: 404
$ grep -rn "returns" apps/backend/apps/gst/urls.py 2>/dev/null | head -8; grep -rn "gst-return\|gst_return" API_CLI_Usage_Guide.md | head -5
(5 earlier lines)
 convention), body `{"value": "5000.00", "reason": "one incidental let of a storage unit, not a separate business (para 9.1)"}`. The operator SELF-ASSESSES the conditions (para 9: a predominantly-taxable business, not a separate business, ≤ 4 occurrences, minimal resources — the reason carries the facts; para 9.3: no Comptroller approval within the conditions) and the declared value leaves the apportionment DENOMINATOR (the formula's N2/N3 — never the numerator) in both reg-35 branches. The 200 envelope carries the recompute instruction + the full return detail (the reason rides the row's notes; the `trg_audit_gst_return` DB trigger lands the evidence row). Typed refusals: **`return_filed_immutable`** (a FILED/AMENDED statutory record — the declaration must precede the filing) and **`incidental_exceeds_exempt`** (the value exceeds the period's NON-reg-33 exempt pool — Box 3 − the reg-33 figure; note N2: regulation 33 exempt supplies are never deductible, and a zero pool means there is nothing to deduct). `"value": "0"` clears the declaration (the idempotent undo). A declared value moves the ratio only after the recompute — `POST /gst/returns/{id}/?force=true` (the message says so).
# Wrote/tmp/opencode/probe_p235b.py
import json, urllib.request, urllib.error
BASE = "https://velvety-olivedrab-narwhal-24.hostingersite.com"
OID = "8dc6239a-e2c0-461f-8765-1ff43407a403"
def call(path, token=None):
    req = urllib.request.Request(BASE + path, headers={"Authorization": f"Bearer {token}"} if token else {})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, r.read().decode(errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")
login = urllib.request.Request(BASE + "/api/v1/auth/login/", method="POST",
    data=json.dumps({"email": "demo@ledgersg.sg", "password": "demo1234pass"}).encode(),
    headers={"Content-Type": "application/json"})
with urllib.request.urlopen(login, timeout=25) as r:
    token = json.loads(r.read().decode())["tokens"]["access"]
code, body = call(f"/api/v1/{OID}/gst/returns/", token)
d = json.loads(body)
rows = d.get("results", d.get("data", d))
n = len(rows) if isinstance(rows, list) else "?"
print("gst returns list:", code, "| rows:", n)
if isinstance(rows, list) and rows:
    r0 = rows[0]
    print("first return keys sample:", {k: r0.get(k) for k in ("id", "status", "period_type", "return_type") if k in r0})

$ python3 /tmp/opencode/probe_p235b.py; curl -s -o /dev/null -w "final root %{http_code} | " https://velvety-olivedrab-narwhal-24.hostingersite.com/; curl -s -o /dev/null -w "health %{http_code}\n" https://velvety-olivedrab-narwhal-24.hostingersite.com/api/v1/health/; ta…
gst returns list: 200 | rows: 1
first return keys sample: {'id': '502e44c5-39fa-4840-ab71-0c3b2dd43b6a', 'status': 'COMPUTED', 'return_type': 'F5'}
final root 307 | health 200
[2026-12-17T05:26:05] poll: up=7 down=[] heartbeat_age=0s watchdog_procs=1 guard_procs=1 domain_health=200/True
[2026-12-17T05:28:04] poll: up=7 down=[] heartbeat_age=15s watchdog_procs=1 guard_procs=1 domain_health=200/True
All green externally. Docs step — first checking whether my P222 lesson 32/Addendum 12 survived the user's pull, and the SKILL's pinned rows:
+1 command
Lesson 32/Addendum 12 survived upstream; pinned rows already at 4117. Adding lesson 33 + Addendum 13:
−2 commands, 1 edit
$ sed -n '1,10p' docs/hostinger_vps_codebase_deployment_and_testing_status.md; grep -n "can over-match\." docs/ledgersg-hostinger-vps-deployment_SKILL.md; sed -n '1045,1075p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(36 earlier lines)
`export PATH="$HOME/bin:$PATH"`. Versions are the validated ones;
match minors (PG contrib must match the server minor).

### A.1 PostgreSQL 17 RPMs + contrib, extracted rootlessly (rpmfile)

PGDG EL9 RPMs use a zstd payload — `rpm2cpio` doesn't exist here and
# Wrote/tmp/opencode/docs_p235.py
def edit(path, pairs):
    s = open(path).read()
    for old, new, label in pairs:
        assert s.count(old) == 1, (label, s.count(old))
        s = s.replace(old, new, 1)
        print("OK", label)
    open(path, "w").write(s)

edit("/home/project/Ledger-SG/docs/ledgersg-hostinger-vps-deployment_SKILL.md", [(
"""    can over-match.

---""",
"""    can over-match.
33. **The wipe-and-redeploy instance (P235, 2026-12-16): fresh load
    beats ladder extraction when the operator orders a wipe.**
    The P222 -> P235 delta spans nine schema rungs (v1.2.68 to
    v1.2.76) with rung scripts for only six of them; the operator
    ordered a wipe, so both databases were dropped, recreated,
    and loaded fresh from `database_schema.sql` (42/141 both),
    then `manage.py migrate` laid the framework tables — which
    landed in `core` under the backend's core-first search_path,
    overshooting the census to 56 on the test DB. The prior
    state (44 test / 42 dev) keeps framework tables in `public`
    except the `auth_group` pair in `core` on the test DB;
    moving the intruders (`ALTER TABLE ... SET SCHEMA public`,
    or dropping the core copy where migrate had already made a
    public twin) restored both censuses exactly — with one
    residue: CASCADE-dropping `core.auth_permission` took the
    `auth_group_permissions -> permission` FK with it; re-added
    by hand on the test DB. Three further traps, all in the same
    pass: (a) a `pgrep -f ledgersg_watchdog.py` loop killed its
    own shell (the pattern matches the `bash -c` cmdline) — use
    the bracket form `ledgersg_watchdog[.]py`; (b) the P224/226/227
    journal-seal probe tests hardcode `host=localhost` DSNs
    (4 sites) — dead loopback here; a VPS-local sed to the
    socket dir made them pass 7/7, tree restored after, and the
    permanent fix is a CR-5 candidate (the `TEST_PG_HOST` seam
    CR-3 established); (c) the substrate bootstrap mints a NEW
    demo-org UUID on a wiped DB — discover it via the orgs list,
    never hardcode the prior id. Bootstrap + `reset_substrate.py`
    re-proved the canonical book (RESET OK, aged 1417.00) on the
    fresh load before the battery ran.

---""", "lesson 33")])

edit("/home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md", [
("- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-15 (P222 refresh, Addenda 9–12)",
 "- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-16 (P235 wipe-and-redeploy, Addenda 9–13)", "hdr date"),
("see the latest Addendum (Addendum 12 — P222 refresh executed)",
 "see the latest Addendum (Addendum 13 — P235 wipe-and-redeploy)", "hdr ptr"),
])

rp = "/home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md"
r = open(rp).read()
assert "## Addendum 13" not in r
r = r.rstrip() + """

---

## Addendum 13 (2026-12-16) — P235 wipe-and-redeploy executed (fresh v1.2.76 load, both DBs); battery green with one documented host patch

**Purge first (as ordered).** The two pre-refresh backup dirs
(`~/backups/pre-refresh-20261214T084338`, `...20261215T110129`)
and the home-root rung extracts (`rung66.sql`, `rung67.sql`,
`rung67_fix.sql`) were deleted before anything else. One fresh
pre-wipe dump pair was then taken as the rollback point:
`~/backups/pre-wipe-20261216T210413/` (TOC-verified 961/982
lines) — purgeable once this addendum is accepted. Caches
(`~/.cache`, `~/.npm`) were left intact: they hold the Playwright
browsers and package caches a reinstall would have to re-fetch.

**Wipe + fresh load (operator-ordered; supersedes the A.13
ladder for this instance).** The P222 -> P235 delta spans nine
schema rungs (v1.2.68-v1.2.76) with rung scripts for only six;
the operator ordered a wipe, and the demo substrate is
recreatable by bootstrap, so: watchdog/guard/backends/web/
bridges stopped anchored, both databases dropped and recreated,
`database_schema.sql` (v1.2.76) loaded fresh into both
(census 42/141 each, rc=0), `manage.py migrate` laid the
framework tables — in `core` under the backend's core-first
search_path (test census overshot to 56). The intruders were
moved to `public` (`SET SCHEMA` / core-copy drop where migrate
had made a public twin), keeping only the `auth_group` pair in
`core` on the test DB: censuses restored exactly (dev 42/141,
test 44/141), the one CASCADE-dropped FK
(`auth_group_permissions -> permission`) re-added. No deps
reinstall (pyproject/package.json unchanged across the delta);
no web rebuild (web `src/` untouched since P222 — the running
standalone build restarted onto the same code).

**Services + substrate.** Watchdog first (clean pair restart,
pidfile == actual), converged 7/7 unaided; guard restored via
its daemonize line. Bootstrap minted a fresh canonical demo
org (`8dc6239a-...` — the pre-wipe id is gone; discover by
list). `reset_substrate.py` printed **RESET OK** (12 documents,
0 payments, aged 1417.00, probe set 0, audit orphans 0).

**Battery.** ruff x3 trees clean, tsc 0, eslint 0. First pytest
run: 4110 passed / 7 failed — the seven P224/P226/P227
journal-seal probe tests hardcode `host=localhost` DSNs (4
sites; dead loopback in the cage). A VPS-local sed to the
socket dir (`host=/home/u413004886/pgrun`) made the 7/7 pass
and the full re-run read **4117 passed / 0 failed / 0 skipped**;
the three files were then restored (`git checkout`) — the tree
is clean at `aafd0774`. The permanent fix is a CR-5 candidate:
thread `TEST_PG_HOST` (the CR-3 seam) through those DSNs.
rls_smoke 17/17. vitest 1314/1314 (160 files). e2e
mobile-nav-ci timeboxed: 11 passed / 4 failed — the identical
cage `pthread_create` signature as P205/P214/P222
(environment-blocked; web source untouched).

**External.** Root 307, login page 200, health 200,
unauthenticated 401; demo login 200; org list shows the new
canonical org; settings GET 200 (`igds_verification: "none"` —
the P223 semantics on an unapproved org, evidence keys
present); GST returns list 200 (the bootstrap F5, COMPUTED).
The workstation poller ticked healthy throughout on the new
stack (`watchdog_procs=1 guard_procs=1`).

**Current state:** VPS clean at `aafd0774` (P235), 7/7 UP.
Local pending (uncommitted): this addendum + SKILL lesson 33.
SKILL lesson 33 records the instance's traps (framework-table
placement, the self-matching pgrep, the localhost DSNs, the
fresh demo-org id) for the next refresh.
"""
open(rp, "w").write(r)
print("status updated; lines:", r.count(chr(10)))

$ python3 /tmp/opencode/docs_p235.py && cp docs/ledgersg-hostinger-vps-deployment_SKILL.md ~/.agents/skills/hostinger-vps-deployment/SKILL.md && cp docs/hostinger_vps_codebase_deployment_and_testing_status.md ~/.agents/skills/hostinger-vps-deployment/hostinger_vps_codeba…
(10 earlier lines)
pre-wipe-20261216T210413
UP postgresql UP redis UP backend8000 UP backend8001 UP web UP bridge-web UP bridge-api 
--- local ---
 M docs/hostinger_vps_codebase_deployment_and_testing_status.md
 M docs/ledgersg-hostinger-vps-deployment_SKILL.md
root 307 | health 504
Final health check returned a transient 504 — investigating before delivery:
−1 command
$ for i in 1 2 3; do curl -s -o /dev/null -w "health try$i %{http_code} | " https://velvety-olivedrab-narwhal-24.hostingersite.com/api/v1/health/; sleep 5; done; echo; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'pytho…
(6 earlier lines)
UP   bridge-web     HTTP/1.1 308 Permanent Redirect
UP   bridge-api     HTTP/1.1 200 OK
[2026-12-16T21:07:45] web: next restart eligible in 60s if still down
[2026-12-16T21:07:45] bridge-web: RESTARTING (failures=7, backoff_level=0)
[2026-12-16T21:07:45] daemonize bridge-web: rc=0 
[2026-12-16T21:07:45] bridge-web: next restart eligible in 60s if still down
P235 wipe-and-redeploy complete — old backups purged, fresh v1.2.76 load, battery green
Purge first (as ordered)
Deleted both pre-refresh backup dirs (pre-refresh-20261214…, …20261215…) and my home-root rung extracts. ~/backups held only 2.5 MB total — the real storage sits in ~/.cache (820 MB, Playwright browsers) and node_modules, which I left intact so nothing needs re-fetching. One fresh pre-wipe dump (~/backups/pre-wipe-20261216T210413/, TOC-verified) remains as the rollback point — purgeable now that this is verified.
Wipe + redeploy
- Services stopped anchored; both DBs dropped/recreated; database_schema.sql v1.2.76 loaded fresh into both (rc=0). Census 42/141 per DB before framework tables.
- manage.py migrate laid framework tables in core (core-first search_path → test census overshot to 56); moved them to public keeping only the auth_group pair in core on test → dev 42/141, test 44/141 exactly as before, one CASCADE-dropped FK re-added.
- No deps reinstall, no web rebuild — pyproject/package.json and web src/ are unchanged since P222; the standalone web restarted onto the same build.
- Watchdog pair clean-restarted (pidfile == actual), converged 7/7 unaided; bootstrap minted a fresh demo org (8dc6239a…); RESET OK — canonical 12 docs, aged 1417.00, probe set 0.
Battery
Gate	Result
ruff ×3 trees · tsc · eslint	clean
pytest	4117/4117, 0 skipped — after a documented host patch (below)
rls_smoke	17/17
vitest	1314/1314 (160 files)
e2e mobile-nav-ci	11 passed / 4 failed — identical cage pthread_create signature as P205/P214/P222
⚠️ One finding: the first run read 4110/7 — the new P224/P226/P227 journal-seal probes hardcode host=localhost DSNs (dead loopback in the cage). A VPS-local sed to the socket dir made them 7/7 and the full suite 4117 clean; the files were then restored — tree clean at aafd0774. The permanent fix is a CR-5 candidate (thread the TEST_PG_HOST seam CR-3 established through those 4 DSNs).
External (public domain)
Root 307 · login 200 · health 200 (one transient 504 during sync, then 200×3) · unauth 401 · demo login 200 · settings GET 200 (igds_verification: "none" — correct P223 semantics on an unapproved org) · GST returns 200. Poller ticking healthy on the new stack.
Docs
Status Addendum 13 + SKILL lesson 33 written locally and hash-synced to the VPS home copies. Local uncommitted: those two files only, ready for your commit.
