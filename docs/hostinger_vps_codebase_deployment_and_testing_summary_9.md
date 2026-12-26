# LedgerSG — Hostinger VPS Deployment & Testing Summary 9

**Wave:** P306-era wipe-and-redeploy · **Date:** 2026-12-26 (UTC)
**VPS commit:** `c479d69c` (P306 + session-log commits; local HEAD `6e02a143`
adds only a docs commit) · **Prior deploy:** P284 `85a9340a`
**Canonical records:** status Addendum 17 · SKILL lesson 37 · runbook §0/§3/§4/§5/§6

---

## 1. Delta classification (the runbook §3 ritual)

The VPS had already been pulled (synced) to `c479d69c`. The three
classification questions over `85a9340a..HEAD` (477 files):

| Question | Answer | Consequence |
|---|---|---|
| `database_schema.sql` changed? | YES — v1.2.96 → **v1.2.101** | full wipe (the P235 doctrine) |
| `apps/web/src` changed? | YES — 14 files | web rebuild mandatory |
| deps changed? | `package-lock.json` only | npm reinstall; pyproject unchanged → venv reinstall skipped (first wave provable from the grep) |

Manifest targets read at the deployed commit: pytest **5184**, vitest
**1394 (169 files)**, e2e 86, badge **6664**, census **48/158**.

## 2. Execution record (steps in runbook order)

1. **Purge + backup.** Accepted P284 rollback set purged; fresh pair
   `~/backups/pre-wipe-20261226T003913/` verified (TOC 1148/1148).
2. **Anchored stop.** Watchdog/guard first (bracket patterns); services via
   pidfiles; PG + Redis stopped. Residual check: `all stopped`.
3. **Drop/recreate + fresh load.** PG restarted before the drop (the step-4/
   step-5 seam). v1.2.101 loaded with `app_password` on both DBs: rc=0,
   zero ERROR lines, census 48/158 both.
4. **Migrate + placement.** Framework migrate on both (overshoot 62
   expected); placement fix → dev 48/158 (pair moved to `public`, FK
   re-added against `public.auth_permission`), test 50/158 (pair kept in
   `core`, FK re-added under the Django name). **New lesson:** the celery
   drop order (`periodictask` first — it FKs all four schedule tables);
   the first pass died mid-script and an idempotent continuation pass
   finished it.
5. **Ledger stamp.** `_stamp_schema_rung.py --applied-by wipe-fresh-load`
   → v1.2.101 stamped on both DBs (the P306 dual-tolerant stamper accepted
   the binary-path `PG_BIN` cleanly).
6. **Web rebuild.** `npm install` + `CIRCLE_NODE_TOTAL=3 next build
   --webpack` under taskset → standalone ready. **No VPS-local test fix
   needed** — the P284-era build-blocking upstream defect
   (coverage-dialog `organisationId`/`onClose`) is FIXED upstream.
7. **Stack start.** Watchdog first (7/7 converged via its bounded
   distress-guard recovery), Redis flush AFTER convergence (the
   flush-first ordering seam), guard second, pidfile == actual asserted.
8. **Substrate.** Bootstrap OK (new demo org `55a5fd16-86f6-4b4b-aab1-0f5a03f48762`);
   `RESET OK — canonical 12 · aged 1417.00` (socket env exported).
9. **Battery.** Host patches applied whole (11 files, classified), env
   completions exported (`PGHOST` + `PG_BIN` + `PGBIN_PSQL` +
   `TEST_REDIS_URL` + `TEST_PG_HOST` + `rg` in `~/bin`).
10. **Cleanup + external sweep + docs sync.**

## 3. Battery results (manifest-exact)

| Gate | Result |
|---|---|
| ruff `check .` | 0 |
| ruff extended select | 0 |
| tsc --noEmit | 0 |
| eslint | 0 |
| pytest (run 2) | **5184 passed / 0 failed / 0 skipped** (488s, single process) |
| rls_smoke | **17/17** |
| vitest | **1394/1394 (169 files)** |
| e2e mobile-nav-ci | 11 passed / 4 failed — environment-blocked (NEW error surface: `browserType.launch: … has been closed`, zero pthread lines) |
| Census | dev 48/158 · test 50/158 |
| External sweep | all expected codes on the domain, incl. `/login/?redirect=%2Fdashboard%2F` → 200 |

## 4. The wave's live find — upstream test-isolation defect (NEW)

`tests/security/test_rung_v1_2_101_p295.py` d1c/d1d fail on a FRESHLY
recreated test DB with exactly 2 rows:

- Both tests run `SELECT id FROM core.organisation LIMIT 1` and expect a
  committed org — **no fixture creates one**.
- Their suppliers are raw-psycopg **autocommit** tests
  (`tests/integration/test_auth_org_context.py` — "Test Org Alpha/Beta",
  `test_concurrency_contracts_p17.py` — "P17 RLS probe") that commit
  orgs OUTSIDE Django's rolled-back test transactions — and they run
  **LATER** in collection (~82% vs the p295 file's ~73%).
- On the canonical sandbox the tests pass only via `--reuse-db` strays
  from prior runs. On the VPS's freshly recreated test DB, run 1 =
  5182/2; the subset re-run on the now-residue-carrying DB = **9/9 in
  0.1s**; the full re-run = **5184/5184**.
- **Upstream fix recommendation:** an autouse/inline org fixture in that
  one file (the test's own failure message — "the fixture must guarantee
  at least one org" — names the missing fixture). Until then: a fresh-DB
  first run failing exactly these 2 is the defect's signature; subset +
  full re-run is the honest completion.

## 5. Pitfalls closed this wave (how to avoid them next time)

1. **PG down before the drop:** the runbook's literal step-4 stops
   PostgreSQL, but step 5 needs it. Restart PG first (or keep it up
   through the stop). Symptom if missed: `could not connect to server …
   .s.PGSQL.5432`.
2. **`pg_ctl -w start` vs client timeouts:** under host load the wait
   loop can outlive an ssh command timeout; the start completes
   server-side but `&&`-chained follow-ups silently never ran. Never
   chain after a start; probe `pg_isready` instead. (Cost this wave:
   one 300s timeout + a state probe to recover.)
3. **Flush-before-start:** after a full stop, a literal step-11
   Redis-flush-first dies on `ConnectionRefused` and — under `set -e` —
   aborts BEFORE the watchdog starts anything. Start → converge → flush.
4. **Placement drop order:** `django_celery_beat_periodictask` FKs the
   four schedule tables (drop it first); `django_admin_log` before
   `django_content_type`. Keep the script idempotent (`IF EXISTS`) so a
   continuation pass works.
5. **`python3` only in `~/bin`:** non-login remote invocations without
   `export PATH="$HOME/bin:..."` fail with `python3: command not found`
   (there is no system python on this cage). Every script exports PATH
   first — every ad-hoc command must too.
6. **Blanket sed vs fixture data:** `test_era_pre_flight_p306.py`
   carries `"127.0.0.1"` in two roles — LIVE host args (t7) and
   monkeypatched-inert fixtures (t2–t6/t8). Patch only the live site,
   anchored on the `("127.0.0.1","ledgersg")` positional pair.
7. **Compactor's Redis sweep:** `compact_demo_substrate.py` dials
   `127.0.0.1:6379` for its dual-universe sweep and prints
   "unreachable — skipped" — cosmetic on this host, not a reset failure.
8. **Workstation cron daemon absence:** `/etc/cron.d/pete-jobs` exists
   but no cron process runs in the current workstation environment —
   the layer-4 poller only ticks when invoked manually. Check
   `ps aux | grep cron` after reboots.

## 6. Patterns reaffirmed (the wave's anti-pattern register)

- **Purge first, backup second, stop third** — the operator rule held
  (old rollback purged before the fresh pair was taken).
- **Grep-discover the patch set every wave** — it grew from 7 to 11
  files; the four-spelling grep + per-site classification (runtime /
  env-driven / assertion-data) remains the only reliable method.
- **Apply patches whole, one pass; restore after the battery**
  (`git checkout -- apps/backend/tests/`) — the tree ended CLEAN.
- **Never inline multi-line scripts in `ssh '…'`** — every step ran as
  an scp'd script file; zero quote-mangling incidents this wave.
- **`taskset -c 0,1` on every heavyweight tool** — held (build, pytest,
  vitest, ruff, tsc, eslint, playwright).
- **Single-process pytest** (no `-n`) — held; 5184 collected exactly.
- **Same-origin external sweep** — every domain request driven from
  `https://velvety-olivedrab-narwhal-24.hostingersite.com`.
- **Post-battery reset GC refusal on rls_smoke scratch residue** —
  unchanged known state (ProtectedError; the demo book verified
  canonical by DB count + external journey; residue clears at next wipe).

## 7. Open register (carry-forward)

- **CR-5** (upstream env seams) — now covering an 11-file patch family
  across three spellings (localhost DSNs, sandbox psql path,
  `127.0.0.1` subprocess hosts) plus the p306-t7 live-arg class.
- **p295 d1c/d1d org-fixture isolation defect** (NEW this wave) —
  upstream fix recommended.
- **e2e in cage** — permanently environment-blocked; the signature may
  present as either pthread death or browser-launch death.
- **Workstation cron daemon** absent — manual poller invocations only.

---

*End of Summary 9. Canonical records: status Addendum 17, SKILL lesson 37,
runbook (P306-era revision).*
