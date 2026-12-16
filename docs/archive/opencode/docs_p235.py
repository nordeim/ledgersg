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
