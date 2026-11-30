# LedgerSG — Remediation Plan P63: The Gates That Never Ran in CI + The Installer's Partial-Survival Hole

**Date:** 2026-11-30 (session 146)
**Prior:** `docs/REMEDIATION_PLAN_2026-11-30_P62.md` (executed through `bc7e00f1` + the user's `93b35980` session-log commit)
**Audit scope:** the P62 artifacts themselves + the standing deferred register + the standing mobile-nav re-check — executed on the FIFTH recycle (a SHALLOWER class: only the repo was taken; the PG data dir + root + the deb cache SURVIVED — the §3 data-dir repair path + a re-extraction restored the stack without any initdb, and the schema/roles/substrate survived intact).
**Baseline reproduced before any change (every P62 number exact):** backend **1199P/0F/5S** (via `make test` — the P62 fix holding naturally against `test_ledgersg_dev`) · the p62 probe **5/5** · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** + the no-mypy FAIL-loud proof · ruff production **0** · ruff tests E501 0 · vitest **786/786 (94 files)** · tsc 0 · eslint 0 · **e2e:full 53/53** · **the no-backend CI shape 15P/38S with BOTH backends stopped** · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** · `make substrate-reset` **RESET OK** (canonical 12 documents · 0 payments · probe set 0 · aged 1417.00).

---

## 1. The findings (all validated against the codebase this session)

### P63-M1 (Medium — the headline): the P62 gate that never runs in CI — the probe is born, referenced, and executed nowhere

`scripts/p62-probe-test-db-contract.py` — the P62-C1 gate ("the standing probe", per DEPLOYMENT §7 and the P62 report's own gate line) — **is executed by no CI job**. ci.yml's `backend-tests` job runs lint-mechanical → lint-scripts → lint-mypy → schema init → pytest (steps verified by inspection this session); the probe appears in ci.yml only as a VERSION-COMMENT (line 16) and in DEPLOYMENT §7 as a local command. This is the exact P59 defect class ("the mobile-nav contract that never ran in CI" — a gate that exists, is referenced as standing, and gates nothing on every push): a future regression of `config/settings/testing.py`'s env-only `DB_NAME` read or of `pytest.ini`'s `addopts` guard would pass every CI run — the probe that exists to catch exactly that would never execute.

Also found while re-auditing the probe itself (the most recent scripts/ code): a dead double-set in `resolve_test_name` — the env dict sets `DJANGO_SETTINGS_MODULE=config.settings.development` (line 86) and immediately overwrites it with `config.settings.testing` (line 90). Harmless at runtime, but it reads as if the development settings were part of the probe's subject — and the probe is about to join CI, where a reader's first question is "which settings does this pin?".

**The fix (T1):** a new `backend-tests` step after "Install Backend Dependencies" (the probe needs only Django importable + the repo tree — no database, no schema) executing the probe exactly as it runs locally: `working-directory: ./apps/backend`, `python ../../scripts/p62-probe-test-db-contract.py`. Plus the dead line cleaned (set `config.settings.testing` directly in the dict; the explicit comment becomes the rationale inline). The step's cost: ~2s (two settings-resolution subprocesses + three file reads).

**The probe (TDD):** `scripts/p63-probe-gate-wiring.py` — S2 asserts, through a REAL YAML parse of ci.yml (not a grep), that some `backend-tests` step's `run` executes the p62 probe (RED pre-fix: no step does); S1 the YAML parses at all (a control, green both sides); S3/S4 cover T2 below.

### P63-M2 (Medium): `docs/setup_pg_z.sh`'s extraction-skip guard checks only the binary — a partially-survived root/ fails confusingly at server start (proven live this session)

The fifth recycle left `pg/root` **partially survived**: `usr/lib/postgresql/17/bin/initdb` present, `usr/share/postgresql/17/timezonesets` gone. The script's idempotence guard:

```bash
if [ ! -x "${PG_ROOT}/usr/lib/postgresql/${PG_MAJOR}/bin/initdb" ]; then
  # apt-get download ... + dpkg-deb -x
fi
```

skips the re-extraction (initdb exists), then `pg_ctl start` dies:

```
FATAL:  could not open directory ".../usr/share/postgresql/17/timezonesets":
        No such file or directory
HINT:  This may indicate an incomplete PostgreSQL installation...
```

(proven by execution, session 146, 16:06:52 — before the manual re-extraction recovered it). The hint even points at "an incomplete PostgreSQL installation" without saying what to do; DEPLOYMENT §3's troubleshooting documents the DATA-dir empty-subdir loss (the P39 repair path — which this session ALSO walked, successfully: `pg_notify` missing after the WAL-recovered boot) but not the ROOT-dir partial loss.

**The fix (T2):** the guard requires BOTH sides — the binary AND the share sentinel (`usr/share/postgresql/${PG_MAJOR}/timezonesets` — the exact directory whose loss produced this session's FATAL; re-extraction is idempotent `dpkg-deb -x` over the tree, so a re-run costs nothing and repairs any partial state). Plus DEPLOYMENT §3's troubleshooting gains the partial-root recovery note (re-run the script — the fixed guard re-extracts; then the documented data-dir repair if that shape follows).

**The proofs:** RED — this session's live FATAL (logged in `pg/log/postgres.log`, the exact failure the guard must catch). GREEN — the staged simulation: stop the server, move `timezonesets` aside, run `bash docs/setup_pg_z.sh` → the fixed guard re-extracts → the server starts → health check green → the sentinel's absence never reaches `postgres`. S3 of the p63 probe asserts the guard text requires the share side (RED pre-fix, GREEN post-fix).

### P63-M3 (Low): the standing register — unchanged, not this sprint's

INFO-48-1 (the persisted-recognition-state schema addition), INFO-48-2 (the currency-allocation model), the audit-log RLS `WITH CHECK (TRUE)` surface — the migration-weight decisions, registered and carried again.

## 2. What this plan deliberately does NOT do

- **No production source changes** — the runtime diff is one CI workflow step, one version-comment bump in the same workflow, the setup script's one-condition guard, the probe's dead-line cleanup, the new probe, and docs.
- **No schema changes**; **no frontend changes**; **no Makefile changes**.
- **No re-engineering of the probe's S-scenarios** — the p62 probe stays byte-stable except the one dead line (it already holds 5/5; its contract is pinned by the P62 report).

## 3. The TDD contract per task

- **T1:** RED = the p63 probe's S2 (no `backend-tests` step runs the p62 probe — verified by YAML parse). GREEN = S2 green, the probe re-run 5/5 **in the CI shape** (`cd apps/backend && .venv/bin/python ../../scripts/p62-probe-test-db-contract.py` — the exact working-directory form the new step uses), YAML re-validated, and the p62 suite contract unchanged (1199P/0F/5S via `make test`).
- **T2:** RED = the live FATAL (this session's log) + the p63 probe's S3/S4 (the guard lacks the share side; §3 lacks the note). GREEN = the staged simulation (timezonesets moved aside → `bash docs/setup_pg_z.sh` → re-extraction → "[pg] ready" → health) + S3/S4 green.
- **The gate (post-change):** the full matrix re-measured on the remediated tree (§4 below).

## 4. The gate (post-change, the full matrix)

pytest **1199P/0F/5S** · the p62 probe **5/5** (CI shape) · the p63 probe **4/4** (NEW) · `make lint-mechanical` 0 · `make lint-scripts` 0 (the new probe joins the gated classes at 0) · `make lint-mypy` **859/859** + the no-mypy FAIL-loud · ruff production 0 · ruff tests E501 0 · vitest **786/786 (94 files)** · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15P/38S** with the backend stopped · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** · `make substrate-reset` **RESET OK** (canonical 12/0/1417.00) · the screenshots (456-463) · the `.env.example` zero-drift sweep (backend 18 keys; web 2 live variables).

## 5. The deliverables

The plan (this file) · the P63 report · the session-146 log · the worklog entry · the wiring probe (`scripts/p63-probe-gate-wiring.py`) · the ci.yml step + version bump (1.2.5) · the setup-script guard + DEPLOYMENT §3 note · the corpus truth pass (README/CLAUDE/AGENTS/SKILL/PAD/API guide) · the screenshots · the commits + the SSH-wrapper push to main (`--remote git@github.com:nordeim/ledgersg.git`).
