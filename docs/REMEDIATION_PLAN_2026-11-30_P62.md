# LedgerSG — Remediation Plan P62: The Bare-Pytest Dev-DB Destruction — The .env DB_NAME Leak Into the Testing Settings + The Guard That Lives Only in the Makefile

**Date:** 2026-11-30 (session 144)
**Prior:** `docs/REMEDIATION_PLAN_2026-11-30_P61.md` (executed through `173550ad` + the user's `f2b9a308` session-log commit)
**Audit scope:** the P61 artifacts themselves + the standing deferred register + the standing mobile-nav re-check — executed on the FOURTH (and deepest) full-recycle fresh-host path: this recycle took the repo, venv, node_modules, Redis AND the PG data dir + binaries + deb cache (only the Playwright browser cache survived) — the §3 install-from-scratch path walked end-to-end (setup_pg_z.sh initdb + roles/databases + the schema load into BOTH DBs + Redis 7.0.15 three-deb + venv + npm ci + `npx playwright install chromium`).
**Baseline reproduced before any change (every P61 number exact):** backend **1199P/0F/5S** (the canonical `--reuse-db --no-migrations` flags) · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** + the no-mypy FAIL-loud proof (exit 1, stderr surfaced) · ruff production **0** · ruff tests E501 0 · vitest green at the coverage ratchet · tsc 0 · eslint 0 · **e2e:full 53/53** · **the no-backend CI shape 15P/38S with BOTH backends stopped** · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** · `make substrate-reset-full` **RESET OK** (canonical 12 documents · 0 payments · probe set 0 · aged 1417.00) · the `.env.example` zero-drift sweep (backend 18 keys = the 17 `config()` reads + the multi-line `CORS_ALLOWED_ORIGINS`; web 2 live variables).

---

## 1. The findings (all validated against the codebase this session)

### P62-C1 (Critical — the headline, proven by execution TWICE this session): bare `pytest` destroys the DEV database on any host with `apps/backend/.env` present

Executed, first try of the session (the baseline run before the flags discipline kicked in):

```
$ cd apps/backend && .venv/bin/python -m pytest        # bare — no flags
====== 7 failed, 189 passed, 5 skipped, 1022 errors ======
$ psql ... ledgersg_dev -c "\dt core.*"
  core.django_migrations      # the dev DB: 30 tables -> 2, both Django's
  core.django_content_type
$ curl -X POST :8000/api/v1/auth/register/  →  500 internal_error   # no core.app_user
```

The mechanics (three cooperating seams):

1. **The leak.** `config/settings/testing.py` reads `DB_NAME` through `decouple.config("DB_NAME", default="test_ledgersg_dev")` — and decouple's `AutoConfig` walks up from `config/settings/` and stops at the FIRST `.env`: with the documented dev setup (`cp .env.example .env`, `DB_NAME=ledgersg_dev` in it) the testing settings resolve BOTH `NAME` and `TEST.NAME` to **ledgersg_dev** — the DEV database. Proven live this session:

```
$ .venv/bin/python -c "... DJANGO_SETTINGS_MODULE=config.settings.testing ... print(TEST)"
{'NAME': 'ledgersg_dev', ...}          # not test_ledgersg_dev
```

2. **The drop.** pytest-django's default (no `--reuse-db`) is `create_test_db` on `TEST.NAME`: **DROP DATABASE ledgersg_dev, CREATE it empty**. Unmanaged models + `MIGRATE = False` mean nothing recreates the domain schema.

3. **The migration run.** Without `--no-migrations`, pytest-django migrates the fresh empty DB — writing `django_migrations` + `django_content_type` into the `core` schema and nothing else.

The result: the dev database, the §9 demo substrate, and any uncommitted dev state — destroyed by a single unflagged command. The documented guard is prose ("ALWAYS use these flags" — AGENTS.md §6, DEPLOYMENT §7) plus the `make test` target; the footgun itself — `pytest` bare — fires anyway. Every prior session's suite ALSO silently ran against **ledgersg_dev** (seam 1 alone), which only stayed green because the dev DB carries the same schema — the documented contract ("`test_ledgersg_dev` is what the pytest suite runs against" — DEPLOYMENT §4) has been false locally the whole time.

**The fix (T1+T2, root cause + guard):**

- **T1 (the root cause):** `testing.py` reads `DB_NAME` from the **environment only** (`os.environ.get("DB_NAME", "test_ledgersg_dev")`) for BOTH `NAME` and `TEST.NAME` — decouple still honors env vars first, so the CI contract (`DB_NAME: test_ledgersg_dev` in ci.yml) is unchanged; what stops is the `.env` file walk retargeting the test suite at the dev DB. CI-equivalent evidence the suite is green against `test_ledgersg_dev`: executed this session (`DB_NAME=test_ledgersg_dev pytest --reuse-db --no-migrations` → **1199P/0F/5S**) — the post-fix local shape, pre-proven.
- **T2 (the guard where the footgun is):** `pytest.ini` `addopts` gains `--reuse-db --no-migrations` — bare `pytest` becomes byte-equivalent to `make test`; the flags in the Makefile and ci.yml stay (explicit, harmless duplication). A schema change now needs the explicit `--create-db` (documented in the ini comment).

**The probe (TDD):** `scripts/p62-probe-test-db-contract.py` — S1 the leak (RED pre-fix: `TEST.NAME` resolves `ledgersg_dev` with the documented `.env` present; GREEN: `test_ledgersg_dev`), S2 the env-var override still honored (a control, green both sides), S3 the addopts guard (RED pre-fix: no `--reuse-db/--no-migrations` in addopts; GREEN post-fix), S4 the Makefile/ci.yml canonical flags stay (a control). Plus the executable purpose-proof: a BARE targeted run post-fix (no flags on the command line) leaves `ledgersg_dev` untouched (30 tables + the substrate intact).

### P62-M2 (Medium, proven live this session): DEPLOYMENT §6's venv step fails on a bare host — the ensurepip prerequisite is undocumented

```
$ cd apps/backend && python3 -m venv .venv
The virtual environment was not created successfully because ensurepip is not
available.  On Debian/Ubuntu systems, you need to install the python3-venv
package ... apt install python3.13-venv
```

The fresh-host guide's §6 assumes an interpreter with `ensurepip`. On this host `/usr/bin/python3` lacks it (no `python3-venv` package, and rootless cannot `apt install`). The verified workarounds: use any interpreter that carries pip's bootstrap (this sandbox's `/home/z/.venv/bin/python3 -m venv .venv` — proven this session, Python 3.12.16 ≥ the 3.12 floor), or `uv venv` (uv 0.x present on this host). The doc fix: §6 gains the prerequisite note + the two verified fallbacks (the §3 PG precedent: the guide documents what a bare Debian host actually needs).

### P62-M3 (Medium — the truth pass this incident exposes): the corpus' local-suite story vs the de-facto story

Three documents say the local suite runs against `test_ledgersg_dev` (DEPLOYMENT §4/§7; AGENTS.md §6; the `.env.example` comment "DB_NAME ... also honoured by config/settings/testing.py" — the leak itself, described as intended behavior). Post-T1 the documents become TRUE. The truth batch: DEPLOYMENT §4/§7 (the local suite targets `test_ledgersg_dev` regardless of `apps/backend/.env`; `--create-db` is the fresh-DB path after a schema change), the backend `.env.example` DB_NAME note, AGENTS.md §6's one-liner, and the P62 lessons block. The root `.env.example`'s per-sprint re-verification log stops at P57 (P58–P61 verified but never logged) — the P62 entry restores the convention.

### P62-M4 (Low): the standing register — unchanged, not this sprint's

INFO-48-1 (the persisted-recognition-state schema addition), INFO-48-2 (the currency-allocation model), the audit-log RLS `WITH CHECK (TRUE)` DDL surface — all schema/product decisions needing their own migration-weight sprint. Registered, untouched.

## 2. What this plan deliberately does NOT do

- **No schema changes** (v1.2.2 carries forward); **no production source changes** — the P62 runtime diff is ONE settings block (`config/settings/testing.py`, the test-only module) + `pytest.ini` + the new probe script + docs.
- **No CI workflow logic changes** — ci.yml's pytest command already passes both flags; the version line + banner comment are the only edits.
- **No Makefile changes** — `make test` keeps its explicit flags (now redundant-but-harmless duplication; the target stays self-documenting).
- **No frontend changes of any kind** — the mobile-nav verdict this session is the cleanest yet (17/17 + translate PASS + the compiled-CSS companion + the CI-shape 15P/38S + e2e:full 53/53).

## 3. The TDD contract per task

- **T1:** RED = the probe's S1 (the settings resolve `TEST.NAME=ledgersg_dev` with the documented `.env` present — the exact state proven live this session) + S2/S4 controls green. GREEN = S1 green (env-only read), S2/S4 still green, AND the full suite green against `test_ledgersg_dev` under the canonical flags (**1199P/0F/5S** — the pre-proven shape), AND the dev DB untouched by a BARE targeted pytest run (30 tables + the 12-document substrate intact).
- **T2:** RED = the probe's S3 (no `--reuse-db`/`--no-migrations` in pytest.ini addopts). GREEN = S3 green + a bare targeted `pytest tests/...` invocation reuses the DB (no drop: the dev DB's table count and the substrate unchanged, the test DB's 30 tables unchanged).
- **T3:** every count re-measured from the tree this session; the screenshots on the reset canonical substrate.

## 4. The gate (post-change, the full matrix)

pytest **1199P/0F/5S** (now against `test_ledgersg_dev` — the documented contract, true locally and in CI) · `make lint-mechanical` 0 · `make lint-scripts` 0 (the new probe script joins the gated classes at 0) · `make lint-mypy` **859/859** + the no-mypy FAIL-loud proof · ruff production 0 · ruff tests E501 0 · **the p62 probe 4/4** · vitest green at the coverage ratchet (count re-measured) · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15P/38S** with the backend stopped · rls_smoke **13/13 as `ledgersg_app`** · **mobile-nav 17/17 + the translate probe PASS** · `make substrate-reset` **RESET OK** (canonical 12/0/1417.00) · the screenshots (the new set) · the `.env.example` zero-drift sweep (backend 18 keys; web 2 live variables).

## 5. The deliverables

The plan (this file) · the P62 report · the session-144 log · the worklog entry · the probe (`scripts/p62-probe-test-db-contract.py`) · the docs truth batch (DEPLOYMENT §4/§6/§7, the backend + root `.env.example` notes, README/CLAUDE/AGENTS/PAD/SKILL/ci.yml, the API guide addendum) · the screenshots · the commits + the SSH-wrapper push to main (`--remote git@github.com:nordeim/ledgersg.git`).
