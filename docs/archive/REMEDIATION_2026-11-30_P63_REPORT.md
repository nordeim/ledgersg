# LedgerSG — Remediation Report P63: The Gates That Never Ran in CI + The Installer's Partial-Survival Hole

**Date executed:** 2026-11-30 (session 146) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-11-30_P63.md` · **Base:** `93b35980` (the user's session-log commit over the P62 pushes)
**Sandbox path:** the FIFTH recycle — a SHALLOWER class: only the repo (and its venv/node_modules) was taken; the PG data dir + root + the deb cache SURVIVED (the §3 data-dir repair `pg_notify` shape + the fixed script's re-extraction restored the stack without any initdb; the schema, roles and substrate survived intact)

---

## 1. The executed fixes (all TDD, RED-first)

### P63-M1 (Medium — the headline): the P62 gate that never ran in CI — wired, then pinned

`scripts/p62-probe-test-db-contract.py` — the P62-C1 "standing probe" (the test-DB contract: the `.env` `DB_NAME` leak closed + the `pytest.ini` addopts guard) — was referenced by ci.yml's **version comment** (line 16) and DEPLOYMENT §7, but executed by **no CI job** (verified by a real YAML walk: 8 `backend-tests` steps, none run it). The exact P59 defect class a second time: a gate that exists, is documented as standing, and gates nothing on any push — a future regression of the env-only `DB_NAME` read or of the addopts guard would pass every CI run.

**The fix (both layers):**
- **T1a:** the `backend-tests` job gains a step after "Install Backend Dependencies" — `working-directory: ./apps/backend`, `python ../../scripts/p62-probe-test-db-contract.py` (the exact local shape; the probe needs no database — its S1 stages its own `.env`, its S2 verifies this job's own `DB_NAME` env-var contract). ci.yml version **1.2.5**, YAML re-validated.
- **T1b:** the probe's dead double-set cleaned (`resolve_test_name` set `config.settings.development` then immediately overwrote it with `config.settings.testing` — the dict now sets the testing module directly, with the rationale inline). The probe's contract is otherwise byte-stable (5/5 before and after).

**The proofs:** RED — the wiring probe's S2 (no step runs the p62 probe) + S1 the YAML-parse control green. GREEN — S2 green ("9 steps — the probe runs"), the YAML re-validated, and the p62 probe re-executed **in the exact CI shape** (`cd apps/backend && .venv/bin/python ../../scripts/p62-probe-test-db-contract.py`) → **5/5**.

### P63-M2 (Medium): `docs/setup_pg_z.sh`'s extraction-skip guard saw only the binary — the partial-root hole closed (proven live)

The fifth recycle kept `usr/lib/postgresql/17/bin/initdb` but dropped `usr/share/postgresql/17/timezonesets` — the script's guard (`if [ ! -x .../bin/initdb ]`) skipped the idempotent re-extraction, and `pg_ctl start` died:

```
FATAL:  could not open directory ".../pg/root/usr/share/postgresql/17/timezonesets":
        No such file or directory
HINT:  This may indicate an incomplete PostgreSQL installation...
```

(proven by execution, session 146, 16:06:52 — recovered manually before the fix, then fixed for good). DEPLOYMENT §3's troubleshooting documented the DATA-dir empty-subdir loss (the P39 path — which this session also walked, successfully, right after the WAL-recovered boot) but not the ROOT-side partial shape.

**The fix:** the guard requires **BOTH sides** — the initdb binary AND the share sentinel (`usr/share/postgresql/${PG_MAJOR}/timezonesets`, the exact directory whose loss produced the FATAL); re-extraction over a healthy tree costs nothing (idempotent `dpkg-deb -x`). Plus DEPLOYMENT §3 gains the partial-root recovery note (re-run the script — the fixed guard re-extracts; then the P39 mkdir repair if the data-dir shape follows — both shapes walked live this session, back-to-back).

**The proofs:** RED — this session's live FATAL (in `pg/log/postgres.log`) + the wiring probe's S3/S4. GREEN — the staged simulation: the sentinel moved aside → `bash docs/setup_pg_z.sh` → the fixed guard re-extracts → "[pg] ready" → the full stop/start cycle green on the repaired tree → both databases intact (the simulation's first pass hit its own path bug — an `export A=… B=$A` statement expands `$A` before setting it, so the stop never ran; the proof completed with a second, explicit pass).

## 2. The P63 gate (measured on the remediated tree, every number executed)

pytest **1199P/0F/5S** (via `make test` — against `test_ledgersg_dev`, the P62 contract holding) · the p62 probe **5/5** (in the CI shape) · **the p63 probe 4/4** (NEW — the wiring gate) · `make lint-mechanical` 0 · `make lint-scripts` 0 (the new probe joins the gated classes at 0) · `make lint-mypy` **859/859** + the no-mypy FAIL-loud proof · ruff production **0** · ruff tests E501 **0** · vitest **786/786 (94 files)** green at the coverage ratchet · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15 passed / 38 skipped with BOTH backends stopped** · rls_smoke **13/13 as `ledgersg_app`** (:8001 per §12.3) · **mobile-nav 17/17 + the translate probe PASS** (the standing concern: working as expected, NO TailwindCSS v4 bug — re-proven twice this session) · `make substrate-reset` **RESET OK** (canonical 12 documents · 0 payments · probe set 0 · aged 1417.00) · 8 screenshots (456-463) DOM-truth asserted + pixel-verified · the `.env.example` zero-drift sweep (backend 18 keys; web 2 live variables).

## 3. The screenshots

8 captures on the reset canonical substrate (`docs/screenshots/456-463_*_session146.png`): the standing set — the credit-note canonical substrate, the invoices canonical set, the GST F5 computed, the aged-AR netted at 1,417.00, the trial balance, the dashboard canonical mirror, the banking truthful-empty, and the open mobile nav (375px) — each with its truth markers verified in-DOM before capture and the pixel content verified (sizes 1280×800 / 375×667, non-blank).

## 4. What P63 deliberately did not do (the carry-forward)

- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the migration-weight decisions, registered and carried.
- The audit-log RLS `WITH CHECK (TRUE)` surface — a DDL change, registered.
- The standing P21–P62 carry-forward register otherwise unchanged.

## 5. Confidence labels

- The CI-wiring gap and its fix: **proven by execution** (the YAML walk RED → the step present GREEN; the p62 probe 5/5 in the exact CI invocation shape).
- The installer hole: **proven by execution** (the live FATAL this session + the staged simulation: sentinel aside → re-extract → ready → stop/start cycle green).
- The CI-green claim for the new step: **reasoned with direct evidence** — the step's command is the locally-executed probe invocation (5/5, twice), the runner python gains Django + PyYAML from the same install step the local venv mirrors (PyYAML via `pre_commit`'s dev extra, proven by `pip show`), and the probe's S1 stages its own `.env` so the no-`.env` CI tree is the probe's own designed path. The hosted workflow itself cannot run in this sandbox (no GitHub runner) — the local CI-shape execution is the strongest available proof.
- The mobile-nav verdict: **proven live** (17/17 + translate PASS, twice — the baseline and the remediated tree).
