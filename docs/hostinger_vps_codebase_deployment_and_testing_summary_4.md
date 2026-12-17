Same wipe-and-redeploy for P242 (schema v1.2.81, census now 45/150). Starting with the delta check — especially whether web src/ changed this time (would force a rebuild):
−2 commands, 2 thoughts
$ git log --oneline -8; echo ---; git status --short | grep -v "^??"; echo ---; tail -n 30 docs/session_499.md; echo ---; git diff --stat aafd0774..HEAD -- apps/web/src apps/web/package.json apps/backend/pyproject.toml | tail -4; echo "--- files changed total:"; git diff…
(49 earlier lines)
--- localhost DSNs still literal?
4
apps/backend/tests/invariants/test_journal_insert_seal_p224.py
apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py
apps/backend/tests/security/test_journal_db_invariants_p236.py
apps/backend/tests/security/test_posting_txid_immutability_p227.py
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg && git log -1 --oneline; git status --short | head -5; echo "== backups =="; du -sh ~/backups/* 2>/dev/null; ls ~/backups/; echo "== services =="; python3 ~/…
(13 earlier lines)
ERROR:  argument of AND must be type boolean, not type text
LINE 1: ...st','journal','invoicing','banking','audit')) AND relkind IN...
                                                             ^
ERROR:  argument of AND must be type boolean, not type text
LINE 1: ...st','journal','invoicing','banking','audit')) AND relkind IN...
                                                             ^
Thought: 1.5s
Verifying commit ancestry and code parity, then confirming web rebuild is needed due to login page changes.
Thought: 76ms
Expanding the sed patch set to four files and switching Redis flush to the venv client.
Delta mapped: web src/ changed (login page → rebuild required), deps unchanged, census target now 45/150, and a fourth file carries literal host=localhost DSNs. Executing: purge old backup → fresh dump → anchored stop → wipe/reload → rebuild → converge:
−2 commands
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'rm -rf ~/backups/pre-wipe-20261216T210413; echo "purged. backups now:"; ls -la ~/backups/; PGB="$HOME/pgsql/usr/pgsql-17/bin"; TS=$(date -u +%Y%m%dT%H%M%S); BK=~/backups/p…
(4 earlier lines)
backup: /home/u413004886/backups/pre-wipe-20261217T174232
999
1000
(empty=no dep delta vs VPS tree)
apps/web/.next/standalone/server.js
standalone exists
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'for f in watchdog watchdog-guard backend backend8001 web bridge-api bridge-web; do P=$(cat /tmp/daemon-$f.pid 2>/dev/null); [ -n "$P" ] && kill $P 2>/dev/null && echo "kil…
(10 earlier lines)
DROP DATABASE
CREATE DATABASE
DROP DATABASE
CREATE DATABASE
ledgersg_dev
test_ledgersg_dev
All down, DBs recreated. Fresh v1.2.81 load into both:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; for DB in ledgersg_dev test_ledgersg_dev; do echo "== $DB =="; $PGB/psql -h ~/pgrun -U ledgersg -d $DB -v ON_ERROR_STOP=1 -f ~/ledgersg…
(2 earlier lines)
45
150
== test_ledgersg_dev ==
rc=0
45
150
Clean fresh load, 45/150 both. Framework migrate + placement fix (test keeps the auth pair in core → 47, dev all-public → 45):
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg/apps/backend; export DB_HOST="$HOME/pgrun" DB_USER=ledgersg PATH="$HOME/bin:$PATH"; DJANGO_SETTINGS_MODULE=config.settings.testing taskset -c 0,1 .venv/bin/p…
(28 earlier lines)
ledgersg_dev dropped core.django_celery_beat_crontabschedule
ledgersg_dev dropped core.django_session
ledgersg_dev dropped core.token_blacklist_outstandingtoken
ledgersg_dev dropped core.token_blacklist_blacklistedtoken
ledgersg_dev objects=45/150/
test_ledgersg_dev objects=47/150/
Censuses exact (dev 45/150, test 47/150). Re-adding the dropped FK, then the web rebuild for the changed login page:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'PGB="$HOME/pgsql/usr/pgsql-17/bin"; $PGB/psql -h ~/pgrun -U ledgersg -d test_ledgersg_dev -c "ALTER TABLE core.auth_group_permissions ADD CONSTRAINT auth_group_pe_permissi…
(5 earlier lines)
ƒ Proxy (Middleware)

ƒ  (Dynamic)  server-rendered on demand

.next/standalone/server.js
static copied; standalone ready
Web rebuilt. Flushing Redis, starting the watchdog to converge all services:
−2 commands
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg/apps/backend && .venv/bin/python -c "import redis; pw=open(\"/home/u413004886/.redis_pass\").read().strip(); [redis.Redis(host=\"194.164.64.163\", port=16379…
redis flushed
watchdog rc=0
2026-12-17T17:44:02
postgresql: up
redis: up
$ sleep 170; ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'python3 ~/ledgersg_watchdog.py --status; python3 ~/ledgersg/scripts/daemonize.py watchdog-guard ~/logs/watchdog-guard.log "$HOME" /usr/bin/bash -lc "exec python…
(4 earlier lines)
UP   web            HTTP 307
UP   bridge-web     HTTP/1.1 308 Permanent Redirect
UP   bridge-api     HTTP/1.1 200 OK
wd=3219765 guard=3322975
3219765 python3 /home/u413004886/ledgersg_watchdog.py
3322975 python3 /home/u413004886/ledgersg_watchdog.py --guard
7/7 UP, clean watchdog/guard pair. Bootstrap + substrate verification:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg && timeout 600 bash scripts/bootstrap_demo_substrate_session40.sh http://194.164.64.163:8000 2>&1 | tail -n 8; export DB_HOST="$HOME/pgrun" DB_USER=ledgersg …
(6 earlier lines)
[substrate] step 5 — F5 return OK
[substrate] complete — the first e2e:full run has its data.
[compactor] canonical state: 12 documents (CN-00001, INV-00001, INV-00002, INV-00003, INV-00004, INV-00005, INV-00006, INV-00007, INV-00008, INV-00009, INV-00010, INV-00011) · 0 payments · 0 bank transactions · 1 bank account(s) · 1 contact(s) · 12 journal entries
[reset] the GC: python gc_probe_orgs.py
[reset] the compactor: python compact_demo_substrate.py
RESET OK — canonical 12 documents · 0 payments · 0 bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0 users / 0 orgs · audit orphan(s) 0 · aged 1417.00
RESET OK on v1.2.81. Battery — lint/type gates first:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'export PATH="$HOME/bin:$HOME/pgsql/usr/pgsql-17/bin:$PATH"; cd ~/ledgersg/apps/backend; taskset -c 0,1 .venv/bin/python -m ruff check . 2>&1 | tail -1; taskset -c 0,1 .ven…
All checks passed!
All checks passed!
All checks passed!
tsc rc=0
eslint rc=0
Lint clean. Applying the socket patch to the 4 localhost-DSN files and running the full suite (4292 expected):
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg; grep -c "host=localhost" apps/backend/tests/invariants/test_journal_insert_seal_p224.py apps/backend/tests/security/test_journal_year_tenancy_seal_p226.py a…
(7 earlier lines)
.0.0.1", port 5432 failed: Connection refused
E   	Is the server running on that host and accepting TCP/IP connections?
================== 7 failed, 4285 passed in 435.29s (0:07:15) ==================
--- lastfailed ---
['tests/security/test_journal_db_invariants_p236.py::TestTheBalanceBackstopP236::test_b1_one_sided_transaction_pair_refused', 'tests/security/test_journal_db_invariants_p236.py::TestTheBalanceBackstopP236::test_b1c_balanced_fx_pair_commits', 'tests/security/test_journal_db_invariants_p236.py::TestThePeriodWindowBackstopP236::test_b2_out_of_window_date_refused', 'tests/security/test_journal_db_invariants_p236.py::TestThePeriodWindowBackstopP236::test_b2c_in_window_date_passes', 'tests/security/test_journal_db_invariants_p236.py::TestThePostingTxidForceP236::test_b3_forged_txid_coerced', 'tests/security/test_journal_db_invariants_p236.py::TestThePostingTxidForceP236::test_b3c_honest_insert_unaffected', 'tests/security/test_journal_db_invariants_p236.py::TestThePostingTxidForceP236::test_b3d_the_sentinel_is_backfill_only_and_still_sealed']
The 7 failures are all the P236 file (under tests/security/, my sed path missed it). Patching it correctly and re-running those + the full suite:
−1 command
$ ssh -p 65002 -i /home/pete/.ssh/id_ed25519-host-jp890 -o BatchMode=yes u413004886@194.164.64.163 'cd ~/ledgersg; grep -c "host=localhost" apps/backend/tests/security/test_journal_db_invariants_p236.py; sed -i "s/host=localhost/host=\/home\/u413004886\/pgrun/g" apps/bac…
(4 earlier lines)
============================== 11 passed in 0.38s ==============================
tests/test_xml_hardening_p14.py .....                                    [100%]

======================= 4292 passed in 432.30s (0:07:12) =======================
--- restore tree ---
(empty=clean)
4292/4292 clean, tree restored. rls_smoke + vitest:
+2 commands
Same cage e2e signature. External verification including the new P240/P241 read surfaces:
+1 command, 1 edit
Both new surfaces live (break-glass NONE, UEN claim PENDING). Docs — verifying pinned rows, then Addendum 14 + lesson 34:
+2 commands, 1 edit
Anchor missed (lesson 33's tail wording differs upstream). Reading the actual text and re-anchoring:
−2 commands, 1 edit, 1 read
$ grep -n "fresh demo-org id\|before the battery ran" docs/ledgersg-hostinger-vps-deployment_SKILL.md; awk 'NR>=1120 && NR<=1165' docs/ledgersg-hostinger-vps-deployment_SKILL.md | head -50; grep -n "33\. \*\*" docs/ledgersg-hostinger-vps-deployment_SKILL.md
(42 earlier lines)
listen_addresses = '127.0.0.1'
port = 5432
unix_socket_directories = '/home/u413004886/pgrun'
shared_buffers = 128MB
huge_pages = off
1064:33. **The wipe-and-redeploy instance (P235, 2026-12-16): fresh load
$ sed -n '1084,1100p' docs/ledgersg-hostinger-vps-deployment_SKILL.md
(10 earlier lines)
---

## Appendix A — Third-party binary installation scripts (validated)

All snippets assume `$HOME` = the cage home and
`export PATH="$HOME/bin:$PATH"`. Versions are the validated ones;
match minors (PG contrib must match the server minor).
← Edit/tmp/opencode/docs_p242.py
        print("OK", label)        print("OK", label)
    open(path, "w").write(s)    open(path, "w").write(s)

edit("/home/project/Ledger-SG/docs/ledgersg-hostinger-vps-deployment_SKILL.md", [(edit("/home/project/Ledger-SG/docs/ledgersg-hostinger-vps-deployment_SKILL.md", [(
"""    fresh demo-org id. Bootstrap + `reset_substrate.py`"""    fresh load before the battery ran.
    re-proved the canonical book (RESET OK, aged 1417.00) on the
    fresh load before the battery ran.

---""",
"""    fresh demo-org id. Bootstrap + `reset_substrate.py`---""",
    re-proved the canonical book (RESET OK, aged 1417.00) on the"""    fresh load before the battery ran.
    fresh load before the battery ran.
34. **The P242 instance adds three refinements.** (a) The census
    MOVED this wave (42/141 -> 45/150, the P240/P241 tables), so
    the fresh-load verify must read the manifest's CURRENT pair,34. **The P242 instance adds three refinements.** (a) The census
    not the prior wave's — dev 45/150, test 47/150 after the    MOVED this wave (42/141 -> 45/150, the P240/P241 tables), so
    the fresh-load verify must read the manifest's CURRENT pair,
    not the prior wave's — dev 45/150, test 47/150 after the
→Explored: 1 read
Anchor fixed correctly. Running and syncing:
−1 command
$ python3 /tmp/opencode/docs_p242.py && cp docs/ledgersg-hostinger-vps-deployment_SKILL.md ~/.agents/skills/hostinger-vps-deployment/SKILL.md && cp docs/hostinger_vps_codebase_deployment_and_testing_status.md ~/.agents/skills/hostinger-vps-deployment/hostinger_vps_codeba…
(8 earlier lines)
(empty=clean)
UP postgresql UP redis UP backend8000 UP backend8001 UP web UP bridge-web UP bridge-api 
--- local uncommitted ---
 M docs/hostinger_vps_codebase_deployment_and_testing_status.md
 M docs/ledgersg-hostinger-vps-deployment_SKILL.md
root 307 | health 200
P242 wipe-and-redeploy complete — old backup purged, fresh v1.2.81 load, battery green
Purge first (as ordered)
Deleted ~/backups/pre-wipe-20261216T210413; took one fresh pre-wipe dump pair (pre-wipe-20261217T174232/, TOC-verified) as rollback — purgeable on acceptance. Caches left intact (Playwright browsers live there).
Wipe + redeploy (VPS tree b6a59f9e)
- Both DBs dropped/recreated; v1.2.81 loaded fresh (rc=0 — the P242 dependency-order fix holds on a true fresh boot). Census target moved this wave: 45/150 dev, 47/150 test after the framework-table placement fix (auth pair stays in core on test; the CASCADE-dropped FK re-added).
- Redis flushed both DBs; no Python deps reinstall (pyproject unchanged).
- Web rebuilt this time — the delta touched the login page (src/ changed, vitest 1314→1316): next build --webpack under taskset, static copied into the new standalone.
- Watchdog converged 7/7 unaided, guard restored (pidfile == actual); bootstrap minted demo org 7c3b9a7b…; RESET OK (canonical 12, aged 1417.00).
Battery
Gate	Result
ruff ×3 · tsc · eslint	clean
pytest	4292/4292, 0 skipped (after the host patch below)
rls_smoke	17/17
vitest	1316/1316 (161 files)
e2e mobile-nav-ci	11/4 — unchanged cage signature
⚠️ Same class as P235, one new file: the P236 journal-invariant probes also hardcode host=localhost DSNs. My first sed aimed at the wrong directory (tests/invariants/ vs the actual tests/security/) and silently no-oped → 4285/7 on run 1. Correctly patched (4 files, 5 sites): subset 11/11, full run 4292 clean, tree restored clean. CR-5 (the TEST_PG_HOST seam) remains the upstream candidate — now spanning four files.
External (public domain)
Root 307 · login 200 · health 200 · unauth 401 · demo login 200 · settings 200 · filing-break-glass GET 200 (NONE) and uen-claim GET 200 (PENDING) — the P240/P241 surfaces proven live; GST returns 200. Poller healthy throughout.
Docs
Status Addendum 14 + SKILL lesson 34 (census-move, rebuild-required, grep-don't-remember-the-file-list) written and hash-synced to the VPS. Local uncommitted: those two files only.
