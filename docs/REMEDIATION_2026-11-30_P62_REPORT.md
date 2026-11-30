# LedgerSG — Remediation Report P62: The Bare-Pytest Dev-DB Destruction — The .env DB_NAME Leak Closed + The Guard Moved Where The Footgun Fires

**Date executed:** 2026-11-30 (session 144) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-11-30_P62.md` · **Base:** `f2b9a308` (the user's session-log commit over the P61 pushes)
**Sandbox path:** the FOURTH and deepest full-recycle fresh-host path (the repo, venv, node_modules, Redis AND the PG data dir + binaries + deb cache all gone; only the Playwright browser cache survived — the §3 install-from-scratch path walked end-to-end)

---

## 1. The executed fixes (all TDD, RED-first)

### P62-C1 (Critical — the headline, proven by execution TWICE this session): bare `pytest` destroys the DEV database on any host with `apps/backend/.env` present

The incident (the session's own first pytest invocation, executed before the flags discipline kicked in):

```
$ cd apps/backend && .venv/bin/python -m pytest        # bare — no flags
====== 7 failed, 189 passed, 5 skipped, 1022 errors ======
$ psql ... ledgersg_dev -c "\dt core.*"
  core.django_migrations          # the dev DB: 30 tables -> 2
  core.django_content_type
$ curl -X POST :8000/api/v1/auth/register/  →  500 internal_error
```

The three cooperating seams: **(1) the leak** — `config/settings/testing.py` read `DB_NAME` through decouple, whose `AutoConfig` walks up from `config/settings/` and stops at the FIRST `.env`; the documented dev setup (`cp .env.example .env`) carries `DB_NAME=ledgersg_dev`, so BOTH `NAME` and `TEST.NAME` resolved to the DEV database (proven live: `{'NAME': 'ledgersg_dev', 'TEST': {'NAME': 'ledgersg_dev', ...}}`). **(2) the drop** — pytest-django's default (no `--reuse-db`) is `create_test_db` on `TEST.NAME`: DROP DATABASE ledgersg_dev, recreated empty (unmanaged models + `MIGRATE = False` recreate nothing). **(3) the migration run** — without `--no-migrations`, pytest-django migrated the fresh empty DB: `django_migrations` + `django_content_type` into the `core` schema and nothing else.

The same leak (seam 1 alone) means the local suite had silently run against **ledgersg_dev** for 60+ sessions — green only because the dev DB carries the same schema — while DEPLOYMENT §4/§7, AGENTS.md §6 and the `.env.example` comment all said `test_ledgersg_dev` (the CI truth, locally false the whole time).

**The fix (both layers, root cause + guard):**
- **T1 (the root cause):** `config/settings/testing.py` reads `DB_NAME` from the **environment only** (`os.environ.get("DB_NAME", "test_ledgersg_dev")`) for BOTH `NAME` and `TEST.NAME` — decouple still honors env vars first for the credentials (unchanged), and the CI env-var contract (`DB_NAME: test_ledgersg_dev` in ci.yml) is honored byte-identically; what stops is the `.env` FILE walk retargeting the suite.
- **T2 (the guard where the footgun fires):** `pytest.ini` `addopts` gains `--reuse-db --no-migrations` — a bare `pytest` is byte-equivalent to `make test`; the flags in the Makefile and ci.yml stay (explicit, harmless duplication); the fresh-DB path after a schema change is the explicit `pytest --create-db` (documented in the ini comment).

**The proofs:** RED — the probe's S1 resolved `TEST.NAME=ledgersg_dev` with the documented `.env` present + S3 found no addopts guard (plus the incident itself, twice executed: the wiped dev DB, the 1022-error suite, the 500ing auth endpoints, the substrate bootstrap's "FAIL: no token"). GREEN — the probe **5/5**; the suite green against `test_ledgersg_dev` via `make test` with NO env vars (**1199P/0F/5S** — the documented contract, now true locally and in CI); and the purpose-proof by execution: a BARE targeted `pytest tests/integration/test_document_summary.py` (no flags) passes 5/5 and leaves `ledgersg_dev` **untouched** (38 tables + the substrate documents before = after).

### P62-M2 (Medium): DEPLOYMENT §6's venv prerequisite — the fresh-host gap hit live

`python3 -m venv .venv` failed on this bare host: *"The virtual environment was not created successfully because ensurepip is not available … apt install python3.13-venv"*. Rootless hosts cannot `apt install`. The verified workarounds (both exercised this session): create the venv from any interpreter that carries pip's bootstrap (this sandbox's `/home/z/.venv/bin/python3 -m venv .venv` → Python 3.12.16, above the project's `requires-python = ">=3.12"` floor) or `uv venv`. DEPLOYMENT §6 now documents the failure, the apt path, and both rootless workarounds.

### P62-M3 (Medium — the truth pass): the corpus' local-suite story made true everywhere

DEPLOYMENT §4/§7, the backend `.env.example`'s DB_NAME note (the leak itself described as intended behavior pre-P62), the root `.env.example` (the P62 re-verification entry; the P58–P61 entries were verified in their reports but never logged — noted, the convention resumes), AGENTS.md §6's invocation guidance, ci.yml's version line (1.2.4), README (the Overall line P0–P62 + the P62 sprint section), CLAUDE.md (2.60.0 + the status line), ledgersg_SKILL.md (the project_state), the PAD (3.49.0 + the P62 note), and the API guide's P62 addendum (no API-surface change — the runtime diff is the test-only settings block + pytest.ini + the probe + docs; every documented `pytest` example keeps working unchanged).

## 2. The P62 gate (measured on the remediated tree, every number executed)

pytest **1199P/0F/5S** (via `make test`, no env vars — against `test_ledgersg_dev`, the documented contract now true locally and in CI) · the p62 probe **5/5** · `make lint-mechanical` 0 · `make lint-scripts` 0 (the new probe joins the gated classes at 0) · `make lint-mypy` **859/859** (unchanged — the testing.py edit is typing-neutral) + the no-mypy FAIL-loud proof (exit 1, stderr surfaced) · ruff production **0** · ruff tests E501 **0** · vitest **786/786 (94 files)** green at the coverage ratchet · tsc 0 · eslint 0 · `npm run build:server` green + **prod-CSP 5/5** · e2e:full **53/53** · the no-backend CI shape **15 passed / 38 skipped with BOTH backends stopped** · rls_smoke **13/13 as `ledgersg_app`** (:8001 per §12.3) · **mobile-nav 17/17 + the translate probe PASS** · `make substrate-reset` **RESET OK** (canonical 12 documents · 0 payments · probe set 0 · aged 1417.00) · 8 screenshots (448-455), DOM-truth asserted per surface + pixel-verified · the `.env.example` zero-drift sweep (backend 18 keys = the 17 `config()` reads + the multi-line `CORS_ALLOWED_ORIGINS`; web 2 live variables).

## 3. The screenshots

8 captures on the reset canonical substrate (`docs/screenshots/448-455_*_session144.png`): the credit-note canonical substrate, the invoices canonical set, the GST F5 computed, the aged-AR netted at 1,417.00, the trial balance, the dashboard canonical mirror, the banking truthful-empty, and the open mobile nav (375px) — each with its truth markers verified in-DOM before capture and the pixel content verified (sizes 1280×800 / 375×667, non-blank).

## 4. What P62 deliberately did not do (the carry-forward)

- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the standing schema/product decisions (their own migration-weight sprint).
- The audit-log RLS `WITH CHECK (TRUE)` surface — a DDL change, registered.
- The standing P21–P61 carry-forward register otherwise unchanged.

## 5. Confidence labels

- The dev-DB destruction and its fix: **proven by execution** (the incident twice; the probe RED → 5/5 GREEN; the bare targeted run leaving the dev DB untouched; the suite green against `test_ledgersg_dev` with no env vars).
- The CI contract preservation: **proven by inspection + execution** (ci.yml sets `DB_NAME: test_ledgersg_dev` in the environment — the env-only read honors it identically; the probe's S2 control).
- The venv prerequisite finding: **proven by execution** (the failure and the workaround both exercised on this host).
- The mobile-nav verdict: **proven live** (17/17 + translate PASS + the compiled-CSS companion in the 786/786 run + the CI-shape 15P/38S with the backend stopped + e2e:full 53/53).
