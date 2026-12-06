The continuation message arrived with the standing P108 task template.
The previous session (239) verified the P108 sprint on the pushed tree and
pushed its log (`cb071aa2`). First step as always: refresh the workspace.
`git fetch` failed oddly and `git rev-parse HEAD` showed `0545d3c Initial
commit` — the CWD had walked up to a scaffold repo at
`/home/z/my-project`. The diagnosis: **the sandbox was reset with the
full-tree-wipe shape** — `/home/z/my-project/ledgersg` existed but was
EMPTY (the repo, the venv, node_modules, both `.env` files: all gone),
while `pg/` (binaries + data), `bin/` (the paramiko ssh shim), `upload/`
and `~/.cache/ms-playwright` (chromium 1200) survived. Per the user's
standing instruction, re-cloning:
The clone landed at `15babcff` — the remote was exactly one log-commit
ahead of `cb071aa2`: the commit appends the session-239 narrative to
`docs/session_238.md` (50 lines). P108 remains complete and pushed; this
session is the environment-recovery + re-verification pass. The docs
review (the task template's step): the plan, session_237/238/239, the
worklog head (the P108 entry), README badge 2802 (backend 1807 · web 916
· e2e 79), the AGENTS/CLAUDE P108 status entries, the PAD, and
`ledgersg_SKILL.md` (2.71.0) — all consistent with the tree. Now the
environment rebuild, PG first (its data survived but damaged):
`pg_ctl start` died: `could not open directory "pg_notify"` — the P39
half-alive data dir (the recycle's snapshot drops EMPTY directories).
Recreating the ten missing top-level subdirs moved the failure to the
end-of-recovery checkpoint: `could not open directory
"pg_logical/snapshots"`. The nested empty dirs were dropped too:
pg_logical/snapshots, pg_logical/mappings and pg_wal/archive_status.
After recreating the full set (with the stale postmaster.pid removed and
700 perms), PG 17.12 started clean — WAL recovery finished on its own.
The §1 survey doctrine pays again: **both live databases fully intact**
— `ledgersg_dev` and `test_ledgersg_dev` at v1.2.16
(`invoicing.document.tax_point_date` probed, 117 policies each). No
destructive re-init needed. The repair set included three dirs the
skill's P90 row did not name (pg_dynshmem, pg_stat, pg_wal/archive_status)
— the row gets amended below. Next: Redis (its build was wiped too):
Redis 7.2.5 rebuilt from source per the skill's §4 (download, make
-j, cp to /home/z/redis/root/usr/bin, daemonize). One live lesson: the
first `cp` of the 16MB binary produced a 0-byte file (it raced the
build's final LINK — the "binary built" probe was too eager); re-copying
after the build fully finished gave a working server: **PING +PONG**.
Then the deps: backend `pip install -e ".[dev]"` (venv from scratch),
web `npm install` (0 vulnerabilities), and
`npx playwright install chromium` — the surviving cache held 1200 but
@playwright/test 1.58.2 needs **1208** (the skill's documented mismatch);
both downloaded. The backend `.env` re-created per §0/§6 (verbatim
`.env.example`, DB_HOST 127.0.0.1). Starting the stack:
Backend up via the canonical `scripts/daemonize.py` double-fork — but
the FIRST attempt used an ad-hoc log path, and the first e2e:full run
paid the P99 lesson live: **72/79**, six email-token specs dead on
`ENOENT: /tmp/backend.log` (the specs' `E2E_BACKEND_LOG` default — the
console EmailBackend writes the delivered emails to the daemon's stdout
log, and mine was elsewhere) plus one knock-on members-spec strict-mode
failure (the un-cleaned invitation state). Restarting the backend with
the canonical path fixed all seven at once:
**e2e:full 79/79** (4.8m) — the exact P99 troubleshooting row, reproduced
and confirmed on a fresh host. The rest of the matrix:
Backend **1807 × 2** (48.92s / 48.00s — the double-run convention, bare
pytest from apps/backend) · corpus gate **4/4** · Docker static gates
**35/35** · vitest **916/916** (113 files, 157.79s). Then the mobile-nav
probe — which failed with a waitForURL timeout. The diagnosis:
the demo account was **locked** (5 failed attempts, "Try again in 9
minutes"). The e2e suite's own negative-login specs push
`demo@ledgersg.sg` up the P101 counter during every full run, and the
runner resets the lockout state only at the START of a run — so a CLEAN
79/79 run can END with the demo account already locked. The unlock (the
P104 console's own recourse, dev-sandbox form):
SQL UPDATE failed_login_attempts=0, locked_until=NULL as the superuser
over the socket. Then the probe:
**PROBE PASS 17/17 — the 48TH consecutive TailwindCSS v4 verdict: NO
BUG** (the 375px drawer walk + tablet/desktop sticky + the v4 space-y
trap scan). Now rls_smoke — the :8001 app-role server via the same
daemonize pattern:
rls_smoke **13/13** as `ledgersg_app` (register → org → contact →
invoice → approve → payment receive/allocate → F5 compute, every step
2xx under RLS). Server killed after. The screenshots 983–989 confirmed
present in the clone. The recovery surfaced two findings worth keeping,
both now written into the sandbox skill's §9 troubleshooting table (the
template's "update the skill to match your experience" ask):
the PG-repair row gains the three newly-observed dropped dirs
(pg_dynshmem, pg_stat, pg_wal/archive_status — plus the pg_multixact
pair kept from P90), and a NEW row records the post-e2e demo lockout
(the probe-after-e2e failure shape + the SQL unlock). Corpus gate
re-run green after the edits. Now the commit + push.

## Final Status Report — Environment Recovered, P108 Matrix Green Again

**What happened:** the sandbox recycled with the full-tree-wipe shape —
the repo (with venv, node_modules, `.env`) was gone; `pg/` survived with
damaged-but-recoverable data. This session re-cloned
(`15babcff` — the remote had only the session-239 log append beyond my
last push), repaired PG non-destructively, rebuilt Redis 7.2.5 from
source, reinstalled both dep trees, re-downloaded chromium 1208, and
re-ran the ENTIRE verification matrix live. No P108 work remained — the
sprint was already complete and pushed; everything here is recovery +
re-verification + two new troubleshooting rows.

**Verification matrix (fresh sandbox, fresh clone) — all green:**

| Gate | Result |
|---|---|
| Backend pytest (double run) | **1807 × 2** (48.92s / 48.00s) |
| Corpus drift gate / Docker static | **4/4** / **35/35** |
| Web vitest | **916/916** (113 files) |
| e2e:full | **79/79** (4.8m — after the canonical `/tmp/backend.log` fix) |
| Mobile-nav probe | **17/17 — 48th consecutive verdict: NO TailwindCSS v4 bug** |
| rls_smoke (`ledgersg_app`) | **13/13** |
| DB schema | **v1.2.16** on BOTH DBs, 117 policies each — survived the recycle intact |
| Stack | PG 17.12 (recovered) · Redis 7.2.5 (rebuilt) · backend :8000 (canonical daemonize) · web :3000 |

**The honest recount (three live finds, all root-caused):** (1) the
first e2e run lost 7 tests to the ad-hoc backend log path — the exact
P99 row, `ENOENT /tmp/backend.log`; fixed by the canonical daemonize
path. (2) The demo account ended a clean 79/79 run P101-locked (the
negative-login specs' counter, reset only at run START) — the probe
timed out on login; fixed by the SQL operator unlock. (3) The PG
data-dir repair needed three dirs beyond the documented P90 set
(`pg_dynshmem`, `pg_stat`, `pg_wal/archive_status`). All three are now
recorded in the sandbox skill's §9 table — the durable output of this
session.

**Git:** one docs commit on `main` — the two skill-table rows +
`docs/session_240.md` — pushed via the SSH wrapper with the operator
key (never committed; shredded after the wrapper's own remote-ref
verification). Key artifacts:
[session_240](/home/z/my-project/ledgersg/docs/session_240.md) ·
[the skill](/home/z/my-project/ledgersg/docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md) ·
[P108 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P108.md) ·
[worklog](/home/z/my-project/ledgersg/worklog.md).

**Forward register (for P109, unchanged):** M-02 apportionment
attribution table + the TX-RE split · the pure pre-invoice-deposit GST
documents · M-08 prescribed periods / F7 / F8 / IGDS · PINT-SG artefact
vendoring + the live AP round-trip · the broad-except narrowing batch
(44 sites) · the date-line sweep · the L-6 hermetic suite.
