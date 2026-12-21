def edit(path, pairs):
    s = open(path).read()
    for old, new, label in pairs:
        assert s.count(old) == 1, (label, s.count(old))
        s = s.replace(old, new, 1)
        print("OK", label)
    open(path, "w").write(s)

edit("/home/project/Ledger-SG/docs/ledgersg-hostinger-vps-deployment_SKILL.md", [(
"""    fresh load before the battery ran.

---""",
"""    fresh load before the battery ran.
34. **The P242 instance adds three refinements.** (a) The census
    MOVED this wave (42/141 -> 45/150, the P240/P241 tables), so
    the fresh-load verify must read the manifest's CURRENT pair,
    not the prior wave's — dev 45/150, test 47/150 after the
    auth-pair placement. (b) Web `src/` changed (login page),
    so the standalone WAS rebuilt this instance
    (`CIRCLE_NODE_TOTAL=3 npx next build --webpack` + static
    copy) — check the delta's file list before assuming the
    P235 no-rebuild shape. (c) The localhost-DSN host patch now
    spans FOUR files (the P236 invariants file joined P224/226/227,
    5 sites) — and lives at `tests/security/` for the P236 file,
    not `tests/invariants/`; a wrong-path sed silently no-ops
    and the suite reads 4285/7 before anyone notices. Grep the
    tree for `host=localhost` under `tests/` at patch time,
    never trust the remembered file list. The P242 fresh-boot
    catch upstream (a rung block riding above the table it
    indexes) is the mirror lesson: a fresh `ON_ERROR_STOP`
    load is the only proof a schema file boots clean — this
    host's wipe path exercises it every refresh.

---""", "lesson 34")])

edit("/home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md", [
("- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-16 (P235 wipe-and-redeploy, Addenda 9–13)",
 "- **Date:** 2026-12-13 (UTC) · **Last refreshed:** 2026-12-17 (P242 wipe-and-redeploy, Addenda 9–14)", "hdr date"),
("see the latest Addendum (Addendum 13 — P235 wipe-and-redeploy)",
 "see the latest Addendum (Addendum 14 — P242 wipe-and-redeploy)", "hdr ptr"),
])

rp = "/home/project/Ledger-SG/docs/hostinger_vps_codebase_deployment_and_testing_status.md"
r = open(rp).read()
assert "## Addendum 14" not in r
r = r.rstrip() + """

---

## Addendum 14 (2026-12-17) — P242 wipe-and-redeploy executed (fresh v1.2.81 load, census 45/150); battery green

**Purge first (as ordered).** `~/backups/pre-wipe-20261216T210413`
deleted; one fresh pre-wipe dump pair taken as rollback
(`~/backups/pre-wipe-20261217T174232/`, TOC-verified 999/1000
lines) — purgeable on acceptance. Caches left intact (same
reasoning as Addendum 13).

**Wipe + fresh load.** VPS tree at `b6a59f9e` (the local-only
`8de90f8a` mirror refresh on top is docs-only). Services
stopped anchored (bracket-safe pgrep), both DBs dropped/
recreated, `database_schema.sql` v1.2.81 loaded fresh (rc=0 —
the P242 dependency-order fix holds on a true fresh boot),
census 45/150 on both. `manage.py migrate` on both DBs +
framework placement fix (test keeps the auth pair in `core`):
**dev 45/150, test 47/150**, the CASCADE-dropped
`auth_group_permissions -> permission` FK re-added on test.
Redis flushed (both DBs, via the venv client — no redis-cli
binary exists in the built tree). No Python deps reinstall
(pyproject unchanged). **Web rebuilt this instance** — the
delta touched `apps/web/src` (the login page; vitest 1314 ->
1316): `rm -rf .next/standalone`, `CIRCLE_NODE_TOTAL=3 npx
next build --webpack` under taskset (rc=0), static copied in.

**Services + substrate.** Watchdog converged 7/7 unaided;
guard restored, pidfile == actual. Bootstrap minted demo org
`7c3b9a7b-...`; `reset_substrate.py` printed **RESET OK**
(canonical 12, aged 1417.00, probe set 0).

**Battery.** ruff x3 clean, tsc 0, eslint 0. pytest first run
4285/7 — the seven P236 journal-invariant probes still carried
literal `host=localhost` DSNs (the file lives at
`tests/security/test_journal_db_invariants_p236.py`; the
first sed aimed at `tests/invariants/` and silently no-oped).
Correctly patched (4 files, 5 sites), subset 11/11, full
re-run **4292 passed / 0 failed / 0 skipped**; tree restored
clean. rls_smoke 17/17. vitest 1316/1316 (161 files). e2e
mobile-nav-ci timeboxed: 11/4 — the unchanged cage signature.

**External.** Root 307, login 200, health 200, unauth 401;
demo login 200; org list shows `7c3b9a7b`; settings GET 200;
**filing-break-glass GET 200 `record_status: NONE`** (the
P241 surface live); **uen-claim GET 200 `PENDING`** (the P240
surface live — the bootstrap org creation claimed its
reservation); GST returns 200. Poller healthy throughout.

**Current state:** VPS clean at `b6a59f9e` (P242), 7/7 UP.
Local pending (uncommitted): this addendum + SKILL lesson 34.
The CR-5 candidate (TEST_PG_HOST seam through the five
localhost DSN sites) remains the one open upstream item from
the P235 instance — now spanning four files.
"""
open(rp, "w").write(r)
print("status updated; lines:", r.count(chr(10)))
