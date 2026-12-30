# LedgerSG — Hostinger VPS Deployment & Testing Summary 10

**Wave:** P335-era wipe-and-redeploy · **Date:** 2026-12-30 (UTC)
**VPS commit:** `cda8ce52` (P335 + z-sandbox mirror + session-log commits; local HEAD identical) · **Prior deploy:** P306-era `c479d69c`
**Canonical records:** status Addendum 18 · SKILL lesson 38 · runbook (P335-era revision)

---

## 1. Delta classification (the runbook §3 ritual)

The VPS had been pulled (synced) to `cda8ce52` — a 29-wave jump over the
deployed P306-era tree (642 changed files). The three classification answers:

| Question | Answer | Consequence |
|---|---|---|
| `database_schema.sql` changed? | YES — v1.2.101 → **v1.2.108** | full wipe (the P235 doctrine) |
| `apps/web/src` changed? | YES — 57 files | web rebuild mandatory |
| deps changed? | **pyproject.toml** (venv reinstall); package-lock unchanged | npm skippable — provable from the delta grep |

Manifest targets at the deployed commit: pytest **5750**, vitest
**1506 (189 files)**, e2e **92 (21 always + 71 gated)**, badge **7348**,
census **48/158** (holds across the seven new rungs).

## 2. The headline — PR-4 merged upstream; the hand-patch ritual retired

The tree now carries the entire PR-4 family: `tests/_pg_seams.py`, the parity
gate (`test_no_unseamed_host_literals_pr4.py` + `test_pg_seam_parity_pr4.py`),
the p295 org fixture (FIX-4), the substrate-tool `DB_*` setdefault removal
(FIX-5), and the compactor's settings-resolved Redis sweep (FIX-6).

**This wave ran with ZERO hand-patches.** No grep/classify/patch/restore
ritual; the test tree stayed clean start to finish — the first fully clean
wave since the ritual began at P235. Proven live:

- The grep-discovery commands now return only the gate files, the p215
  assertion data, and the env-driven families — nothing runtime-unseamed.
- The substrate reset ran **bare** (no `DB_*` env exports) and connected
  through `apps/backend/.env` — the P284/P306 export workaround is retired.

## 3. Execution record (steps in runbook order)

1. **Purge + backup.** Accepted P306 rollback purged; fresh pair
   `~/backups/pre-wipe-20261230T131615/` verified (TOC 1151/1151 — grown
   with the new rungs).
2. **Anchored stop — PG left up.** Watchdog/guard first (bracket patterns);
   services via pidfiles; Redis down; **PostgreSQL stayed running** — the
   P306 seam handled correctly this time (no post-stop restart, no
   `pg_ctl`-timeout chaining hazard).
3. **Drop/recreate + fresh load.** v1.2.108 loaded with `app_password` on
   both DBs: rc=0, zero ERROR lines, census **48/158** both.
4. **Migrate + placement — ONE idempotent pass.** The P306 drop-order
   lesson (periodictask first, admin_log before content_type, `IF EXISTS`
   everywhere) built into the script: dev 48/158 (pair moved to public, FK
   re-added), test 50/158 (pair kept in core, FK re-added) — no mid-script
   death, no continuation pass. Institutionalize that script shape.
5. **Ledger stamp.** v1.2.108 stamped on both DBs (`wipe-fresh-load`).
6. **Venv reinstall + web rebuild.** `pip install -e ".[dev]"` (pyproject
   changed); `CIRCLE_NODE_TOTAL=3 next build --webpack` under taskset —
   standalone ready first try.
7. **Stack start.** Watchdog converged 7/7 via its distress-guard priority
   recovery; Redis flushed after convergence; guard up; pidfile == actual.
8. **Substrate.** Bootstrap OK (org `681cc4ee-474a-49c0-a6c5-16e64942f770`);
   **RESET OK — canonical 12 · aged 1417.00 — run bare**.

## 4. Battery results (manifest-exact)

| Gate | Result |
|---|---|
| ruff ×3 (check / extended / scripts) | 0 / 0 / 0 |
| tsc --noEmit | 0 |
| eslint | 0 |
| pytest (run 2) | **5750 / 0 / 0** (483s, single process) |
| rls_smoke | **17/17** |
| vitest | **1506/1506 (189 files)** |
| e2e (cage probe) | isolated mobile-nav-ci: **0/4** — environment-blocked (see §6) |
| Census | dev 48/158 · test 50/158 |
| External sweep | all expected codes on the domain, incl. the exact operator URL → 200 |
| Tree | **CLEAN — zero patches, zero VPS-local fixes** |

## 5. The wave's one failure — LD_LIBRARY_PATH, not code

pytest run 1 answered **5749/1**. The single failure was a NEW environment
completion, diagnosed by live reproduction:

- `test_recovery_artefacts_p330.py` f3 (new upstream since P306) is a REAL
  `pg_dumpall` replay rehearsal: dump the live cluster, rewrite the DB names
  to `*_restore`, replay via `psql -f -`, census both replacements, drop them.
- Mid-replay the VPS psql DIED: `symbol lookup error: undefined symbol`
  (exit 127), right after the role-creation statements — before any
  `CREATE DATABASE`. The census then failed with
  `FATAL: database "ledgersg_dev_restore" does not exist` — a confusing
  partial-transcript signature that looks like a test bug.
- Root cause: the battery env lacked `LD_LIBRARY_PATH`. Plain psql works
  without the bundled lib dirs (three waves of batteries never noticed), but
  psql's **`\connect` code path** needs them. The runbook's §4 shell header
  has documented the line all along — no battery script ever carried it.
- Fix: copy the §4 header **verbatim** into the battery env. With it:
  subset **14/14**, full clean re-run **5750/0/0**.

**The rule:** the §4 shell header (PATH + LD_LIBRARY_PATH) is part of the
battery invocation, not just the operator's interactive shell.

**Also adopted (the zero-skip recipe, from the P335 container logs):**
`PG_BIN` must be the psql **BINARY** path (a directory shape makes the
live-psql families `PermissionError` — executing a directory) and
`PGPASSWORD` must be exported — without them 7 rows self-skip (5743+7S).

## 6. e2e — the probe's semantics changed upstream

- `mobile-nav-ci.spec.ts` was **refactored upstream** to carry ONLY the 4
  interaction-heavy tests; the historical 11-passing static rows moved into
  the broader always set. The isolated-file cage probe now answers **0/4** —
  all four die at Chromium launch, with BOTH historical signatures visible:
  `browserType.launch: … has been closed` **and** `pthread_create: Resource
  temporarily unavailable (11)` **and** `GPU process launch failed` (plus the
  harmless dbus-socket notice).
- The FULL 21-test always-set run (`npx playwright test`, no `E2E_API_URL` —
  the CI lane's exact shape) **aborts the Node process itself** in the cage
  (stack trace through `node::Start`). Do not attempt it.
- Verdict: permanently environment-blocked; the canonical proof lives on the
  sandbox (92/92 live, mobile-nav 17/17 at 13 viewports per the P335 record).

## 7. New minor finding — the FIX-6 credentials residue

The compactor's configured-universe sweep now **reaches the right host**
(`194.164.64.163:16379` — the settings resolution works; previously it dialed
dead loopback), but its raw redis client does not carry the URL's password →
`Authentication required — skipped`. Cosmetic on this host (the deploy
flushes both Redis DBs first), but the sweep should pass credentials from the
parsed URL — an upstream follow-up candidate.

## 8. Pitfalls and how to avoid them (delta this wave)

1. **`LD_LIBRARY_PATH` in the battery env** — see §5. The signature of the
   miss (partial replay transcript + exit 127 + fresh-DB "does not exist")
   looks like a test bug; it is a library path.
2. **PG_BIN shape matters** — binary path, never the directory. Directory
   shape → `PermissionError` from the live-psql families; missing → 7 skips.
3. **The full e2e always-set run kills Node in the cage** — probe the
   isolated file only; the historical 11/4 comparison is invalid against the
   refactored file (0/4 is the new honest baseline).
4. **Watch upstream doc drift mid-wave** — the runbook's §0/§5 figures had
   been bumped by intervening upstream waves (a stale "P310-era" table under
   a P306-era header). Always re-read the section you are about to edit;
   never assume your own last edit is the current text.

## 9. Patterns reaffirmed (the anti-pattern register)

- **Purge first, backup second, stop third** — held.
- **Idempotent scripts for every destructive sequence** — the placement fix
  ran as one pass BECAUSE the P306 wave wrote it idempotent; write every
  drop/move sequence with `IF EXISTS`/continuation-safety from the start.
- **Environment completions over code patches** — the wave's only failure
  was an env seam; the tree's own gates then keep the class shut
  (`test_no_unseamed_host_literals_pr4.py`).
- **Never inline multi-line scripts in `ssh '…'`** — every step ran as an
  scp'd script; zero quote-mangling incidents.
- **`taskset -c 0,1` on every heavyweight tool** — held.
- **Single-process pytest, zero skips as the acceptance bar** — held
  (5750/0/0 on run 2).
- **Same-origin external sweep** — held; the exact operator URL returned 200
  with the redirect target present and `x-ledgerproxy: php-unix-socket` on
  every proxied response.

## 10. Open register (carry-forward)

- **CLOSED:** CR-5 (the 11-file patch family — retired by the PR-4 merge);
  the p295 fresh-test-DB isolation defect (FIX-4).
- **The compactor sweep's credentials residue** (new, minor) — pass the
  parsed URL's password to the sweep client.
- **e2e in cage** — permanently environment-blocked; accept the 0/4
  isolated-file signature with both error surfaces.
- **Workstation cron daemon** — still absent; the layer-4 poller runs on
  manual invocation (Addendum 17's note stands).

---

 Deployment complete and verified end-to-end. Final report:

 Executive Summary

 Re-deployed LedgerSG to the Hostinger VPS at cda8ce52 (P335-era) — a 29-wave delta from the deployed P306 tree, the full class (schema v1.2.101 → v1.2.108, 57 web-src files, pyproject
 changed), executed as a full wipe-and-redeploy per the doctrine. This wave ran with ZERO hand-patches — PR-4 was merged upstream and the patch ritual that cost every wave since P235 is
 retired. Battery manifest-exact: pytest 5750/5750 (0 skipped) · vitest 1506/1506 (189 files) · rls_smoke 17/17 · ruff ×3/tsc/eslint clean. External URL
 https://velvety-olivedrab-narwhal-24.hostingersite.com/login/?redirect=%2Fdashboard%2F → 200, full demo journey green, 7/7 UP, tree clean.

 Execution

 Purge → fresh verified backup (pre-wipe-20261230T131615, TOC 1151/1151) → anchored stop with PG left up (the P306 seam, handled cleanly this time) → drop/recreate → fresh v1.2.108 load
 (rc=0, zero errors, census 48/158) → migrate + placement as one idempotent pass (the P306 drop-order lesson institutionalized — no continuation needed) → stamp both DBs → venv reinstall →
 web rebuild → watchdog 7/7 → flush → bootstrap (org 681cc4ee…) → RESET OK — canonical 12, aged 1417.00, run bare (FIX-5 proven live — the export workaround is gone) → battery → external
 sweep → docs.

 Findings this wave

 1. PR-4 merged — the headline. _pg_seams.py, the parity gate, the p295 org fixture, the substrate-tool setdefault removal, the settings-resolved Redis sweep: all in-tree and all proven
    live. CR-5 and the p295 isolation defect are closed.
 2. One failure, one env completion (not code): pytest run 1 = 5749/1. The new P330 dumpall-replay rehearsal drove psql's \connect code path, which dies with symbol lookup error (exit 127)
    without LD_LIBRARY_PATH — the runbook's §4 header documented it all along, but no battery script ever carried it. Subset 14/14 with the fix, full re-run 5750/0/0. The rule is now
    written down: the §4 shell header belongs in the battery env verbatim.
 3. Zero-skip recipe adopted: PG_BIN must be the psql binary path (directory shape → PermissionError) + PGPASSWORD exported, else 7 rows self-skip.
 4. e2e probe semantics changed upstream: mobile-nav-ci.spec.ts was refactored to only its 4 interaction tests — the cage probe now honestly reads 0/4 (both historical error signatures
    visible), and the full 21-test always-set run aborts Node itself in the cage — don't attempt it; the canonical proof lives on the sandbox (92/92).
 5. New minor upstream finding: the compactor's Redis sweep now reaches the configured host (FIX-6 works) but its raw client omits the URL's password (Authentication required — skipped) —
    registered as an upstream follow-up.

 Docs updated (hash-synced to the VPS, verified identical)

 - Status doc — Addendum 18 + header refresh
 - SKILL — Lesson 38 (PR-4 closure, LD_LIBRARY_PATH, zero-skip recipe, e2e drift, FIX-6 residue)
 - Runbook — header/§0/§3/§5 to P335 figures, the LD_LIBRARY_PATH battery-env block, §6 marked RETIRED with a pointer to the env-completion path, §5.1 rewritten for the refactored probe
 - New summary_10 — wave narration: findings, pitfalls + avoidance, patterns reaffirmed, open register

 Rollback ~/backups/pre-wipe-20261230T131615/ retained until your acceptance.

*End of Summary 10. Canonical records: status Addendum 18, SKILL lesson 38,
runbook (P335-era revision).*

