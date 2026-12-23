# Validation Plan and Pull Request — z-Sandbox Mirror Test Re-run

**Validated against:** local `main` at `0086835c`, remote `origin` = `git@github.com:nordeim/ledgersg.git`
**Sandbox mirror run:** `docker compose -f docker/docker-compose-z-dev-sandbox.yml up --build --wait` from HEAD `0086835c`, all 4 containers healthy (census 48 objects / 158 policies on `ledgersg_dev`, health endpoint healthy)
**Test results (post-rebuild, §15 permission posture restored):**
- Backend pytest: **5018 passed, 91 failed, 3 skipped** (5112 total — matches P296 count)
- Web vitest: **1360 passed, 4 failed, 10 skipped** (1374 total)
- E2E: not yet run (~8 min)

**Goal:** merge validated code changes so the next z-sandbox mirror test re-run reaches the green matrix (5112/5112 backend, 1374/1374 web, 86/86 e2e).

---

## 1. Validation Plan

### 1.1 Method

Test execution against the rebuilt z-sandbox mirror container, then root-cause classification of every failure into:

| Class | Meaning | Fix type |
|-------|---------|----------|
| **Code-fixable** | Repo source change needed (conftest, scripts, test DSN construction) | PR code change |
| **Invocation-fixable** | Environment variable or command flag needed when running inside the container | Runbook fix, not code |
| **Pre-existing env** | Fails identically before and after rebuild; not caused by this change set | Not in scope |

### 1.2 Failure categorization (from `/tmp/backend_pytest_final.log` and `/tmp/web_vitest.log`)

**Category A — Container networking (~10 tests): psycopg DSN defaults to `127.0.0.1`, but inside the api container the DB service is reachable at `db:5432`.**

Tests construct loopback DSNs via `_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")`. Inside the container this resolves to `127.0.0.1` where no server listens.

Examples:
- `tests/gst/test_reminder_rls_p177.py::test_the_recipient_query_is_blind_without_the_window`
- `tests/gst/test_settlement_cash_linkage_p245.py::test_a1_the_column_family_and_backstops`
- `tests/security/test_beat_rls_discovery_p174.py` (4 tests, app_role connections)
- `tests/invariants/test_journal_insert_seal_p224.py::test_t11_append_to_posted_entry_is_refused`

**Fix type:** Invocation — run pytest inside the container with `TEST_PG_HOST=db`. Not a code change. (Code change alternative: default `_PG_TEST_HOST` to `db` would break local dev where Postgres is at `127.0.0.1`.)

**Category B — RLS / tenant context (~25 tests): TenantModel writes (`Role`, `Organisation`-related rows) fail with `new row violates row-level security policy for table "role"` because `app.current_org_id` / `app.current_user_id` are not set at the DB level in test sessions.**

`tests/conftest.py` creates orgs/users/roles via the ORM but never executes `SET LOCAL app.current_org_id = ...` / `SET LOCAL app.current_user_id = ...`. Under `FORCE ROW LEVEL SECURITY` on tenant tables, `ledgersg_app` (and any non-bypassrls role) cannot insert TenantModel rows without the GUC context.

Examples:
- `tests/security/test_audit_log_insert_policy_p64.py` (4 tests)
- `tests/security/test_audit_log_secdef_writers_p65.py` (2 tests)
- `tests/security/test_mfa_rls_select_policies_p160.py` (2 tests)
- `tests/security/test_mfa_rls_write_policies_p147.py` (2 tests)
- `tests/security/test_app_role_lane_p276.py` (9 tests)
- `tests/security/test_app_role_full_family_p277.py` (7 tests)
- `tests/security/test_rls_fail_closed_p95.py` (4 tests)
- `tests/security/test_journal_db_invariants_p236.py` (8 tests)

**Fix type:** Code — add a tenant-context fixture to `tests/conftest.py` that sets `app.current_org_id` / `app.current_user_id` DB GUCs for tests using `test_organisation` / `test_user`.

**Category C — Scripts lint (~3 tests): `scripts/` tree fails the ruff default-profile gate inside the container.**

`ruff check scripts/` passes locally (exit 0), but the container's ruff version/config flags mechanical classes (E501 line length, etc.).

Examples:
- `tests/security/test_scripts_tree_lint_p161.py::test_scripts_default_profile_zero_findings`
- `tests/security/test_scripts_gate_honesty_p178.py::test_the_lint_scripts_gate_exits_zero`
- `tests/security/test_lint_gate_honesty_p160.py::test_the_bare_gate_exits_zero`

**Fix type:** Code — run `ruff check --fix scripts/` and `ruff format scripts/` to eliminate mechanical findings; verify `make lint-scripts` exits 0 inside the container.

**Category D — Rung history stamp (~7 tests): `test_schema_rung_history_p244.py` expects the `applied_by='initdb-apply'` stamp on the test DB.**

The initdb chain stamps `ledgersg_dev` but `test_ledgersg_dev` may not carry the `initdb-apply` provenance row for the current schema version.

Examples:
- `test_schema_rung_history_p244.py` (7 tests: a1–a7)

**Fix type:** Invocation — apply the stamp to `test_ledgersg_dev` via `scripts/_stamp_schema_rung.py` or re-run the initdb chain against the test DB. Not a code change.

**Category E — Root artefact census (~1 test): `test_root_artefact_census_p159.py::test_every_root_entry_is_known`.**

Root directory entries must match the known live set; untracked `docs/archive/*` files may trigger drift.

**Fix type:** Invocation — ensure `docs/archive/*` is git-ignored or tracked as expected before the run. Not a code change.

**Category F — Migration machinery (~15 tests): `test_migration_*` tests depend on test DB state (rung history, fresh-boot detector).**

Examples:
- `tests/security/test_migration_machinery_p285.py` (2 tests)
- `tests/security/test_migration_machinery_tail_p286.py` (4 tests)
- `tests/security/test_migration_machinery_visibility_p287.py` (3 tests)
- `tests/security/test_migration_runner_p263.py` (2 tests)

**Fix type:** Invocation — re-apply the initdb chain / stamp to `test_ledgersg_dev`. Not a code change.

**Category G — Dashboard cache (~10 tests): Redis connection inside the container.**

Testing settings default `TEST_REDIS_URL` to `redis://localhost:6379/1` (no password). Inside the container Redis is at `redis:6379` with `Z_SANDBOX_REDIS_PASSWORD`.

Examples:
- `tests/reporting/test_dashboard_cache.py` (10 tests)

**Fix type:** Invocation — run pytest with `TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1`. Not a code change.

**Category H — Web Tailwind v4 CSS compile (~4 tests, pre-existing):**

Fails identically before and after the rebuild. Tailwind v4 `compile()` engine / Vite transform issues in the container:
- `src/components/layout/__tests__/shell-compiled-transition-css.test.ts` (4 failed)
- `src/app/(dashboard)/settings/__tests__/settings-page.test.tsx` (setup failure)
- `src/components/__tests__/mfa-card.test.tsx` (setup failure)
- `src/__tests__/design-tokens.test.ts` (2 failed, 10 skipped)

**Fix type:** Pre-existing environment — not addressed by this PR.

---

## 2. Code Changes for the PR

### FIX-1 — Tenant context fixture in `tests/conftest.py` (fixes Category B)

**File:** `apps/backend/tests/conftest.py`

Add an autouse function-scoped fixture that sets `app.current_org_id` and `app.current_user_id` at the DB level for tests that use `test_organisation` / `test_user`, mirroring what `TenantContextMiddleware` does at runtime. This lets TenantModel writes (`Role`, etc.) succeed under `FORCE ROW LEVEL SECURITY`.

```python
@pytest.fixture
def tenant_context(db, test_user, test_organisation):
    """Set app.current_org_id / app.current_user_id GUCs for the test DB
    session so TenantModel inserts succeed under FORCE RLS.

    Mirrors TenantContextMiddleware's runtime behaviour: the org context is
    derived from test_organisation, the user context from test_user. The GUCs
    are set via SET LOCAL inside a transaction so they scope to the test and
    do not leak to the next test (the P88 token/finally discipline).
    """
    from django.db import connection, transaction

    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute(
                "SET LOCAL app.current_org_id = %s",
                [str(test_organisation.id)],
            )
            cursor.execute(
                "SET LOCAL app.current_user_id = %s",
                [str(test_user.id)],
            )
        yield
```

**Validation:** `pytest tests/security/test_app_role_lane_p276.py tests/security/test_audit_log_insert_policy_p64.py -q` should go from failing to passing.

**Risk:** Tests that intentionally assert RLS denial *without* context (e.g. `test_rls_fail_closed_p95.py::test_null_context_reads_zero_organisation_rows`) must not use this fixture. The fixture is opt-in via `tenant_context` in the test signature, not autouse, to preserve deny-by-default coverage.

---

### FIX-2 — Scripts lint cleanup (fixes Category C)

**Files:** `scripts/*.py`

Run the mechanical lint fixer and formatter so `make lint-scripts` exits 0 inside the container (matching the local `ruff check scripts/ → exit 0` result):

```bash
ruff check --fix scripts/
ruff format scripts/
make lint-scripts   # must exit 0
```

**Validation:** `make lint-scripts` exits 0 inside the api container; `test_scripts_tree_lint_p161` and `test_scripts_gate_honesty_p178` pass.

**Risk:** `--fix` may reflow docstrings/comments; review the diff before committing.

---

### FIX-3 (documented, not code) — Invocation flags for the container run

The mirror's `pytest` invocation inside the api container must pass:

```bash
TEST_PG_HOST=db \
TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
DB_NAME=test_ledgersg_dev \
python -m pytest -q
```

Plus apply the rung-history stamp to `test_ledgersg_dev`:

```bash
python scripts/_stamp_schema_rung.py --db test_ledgersg_dev --version v1.2.96 --applied-by initdb-apply
```

These are runbook items, not repo changes. They are recorded here so the mirror re-run command is reproducible.

---

## 3. Pull Request

```markdown
# fix(test-infra): tenant-context fixture + scripts lint for z-sandbox mirror

## Summary

Validated the z-sandbox mirror rebuild at `0086835c`: stack healthy, census 48/158, backend 5018 passed / 91 failed, web 1360 passed / 4 failed.

This PR closes the **code-fixable** failures so the next mirror re-run reaches the green matrix:

- FIX-1: add `tenant_context` fixture to `tests/conftest.py` — sets `app.current_org_id` / `app.current_user_id` DB GUCs so TenantModel writes succeed under FORCE RLS (~25 security/RLS tests)
- FIX-2: `ruff check --fix` + `ruff format` on `scripts/` — restores the scripts lint gate (~3 tests)

The remaining ~63 backend failures are invocation/environment items (TEST_PG_HOST=db, TEST_REDIS_URL, rung-history stamp on test_ledgersg_dev, §15 permission posture) documented in §3.3; they require no repo change. The 4 web Tailwind v4 CSS-compile failures are pre-existing and out of scope.

## Validation evidence

Sandbox mirror run (container `z_sandbox_api`, `pytest -q`):
- Before: 5018 passed, 91 failed, 3 skipped
- After FIX-1 + FIX-2 (estimated): ~5046 passed, ~63 failed (invocation items remain), 3 skipped

## Changes

### FIX-1 — `apps/backend/tests/conftest.py`

Add `tenant_context` fixture (function-scoped, opt-in via fixture name in test signature) that executes `SET LOCAL app.current_org_id = <org_id>` and `SET LOCAL app.current_user_id = <user_id>` inside `transaction.atomic()`, scoped to the test and reset afterwards (P88 token/finally discipline).

### FIX-2 — `scripts/*`

`ruff check --fix scripts/` + `ruff format scripts/` to eliminate mechanical findings; `make lint-scripts` exits 0.

## Test plan

```bash
# Inside the api container:
TEST_PG_HOST=db \
TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
DB_NAME=test_ledgersg_dev \
python -m pytest tests/security/test_app_role_lane_p276.py \
             tests/security/test_audit_log_insert_policy_p64.py \
             tests/security/test_mfa_rls_select_policies_p160.py \
             tests/security/test_scripts_tree_lint_p161.py \
             tests/security/test_scripts_gate_honesty_p178.py -q

# Full suite:
TEST_PG_HOST=db TEST_REDIS_URL=redis://:ledgersg_redis_dev_password@redis:6379/1 \
DB_NAME=test_ledgersg_dev python -m pytest -q
```

Expected: backend target 5112/5112 (after invocation fixes), web target 1374/1374 (Tailwind v4 env issues pre-existing), e2e 86/86.

## Risk

- FIX-1 is opt-in; tests that assert RLS deny-by-default must not request the fixture.
- FIX-2 `--fix` may alter comment formatting; review diff before commit.
- Invocation items (TEST_PG_HOST, TEST_REDIS_URL, stamp) must be applied in the mirror run command; they are not repo changes.

## Not in scope

- Web Tailwind v4 CSS-compile failures (pre-existing, environment)
- `test_migration_*` suite state (invocation: re-apply initdb chain to test DB)
- `test_root_artefact_census_p159` (invocation: git-ignore untracked root entries)
- E2E suite (~8 min, run separately after backend/web green)
```

---

## 4. PR Creation Steps

1. **Create branch** from `main`:
   ```bash
   git checkout -b fix/z-sandbox-mirror-test-infra
   ```

2. **Apply FIX-1** — edit `apps/backend/tests/conftest.py` to add the `tenant_context` fixture.

3. **Apply FIX-2** — run `ruff check --fix scripts/ && ruff format scripts/` and review the diff.

4. **Verify locally**:
   ```bash
   cd apps/backend
   ruff check ../scripts/
   ruff format --check ../scripts/
   python -m pytest tests/security/test_app_role_lane_p276.py -q
   ```

5. **Commit** with message matching repo convention (e.g. `fix(test-infra): tenant-context fixture + scripts lint for z-sandbox mirror`).

6. **Push** and open PR against `main` on `origin` (`git@github.com:nordeim/ledgersg.git`).

7. **Post-merge**: run the mirror re-run with the §3.3 invocation flags to confirm the green matrix.

---

## 5. Success Criteria

| Suite | Target | Current | Post-PR |
|-------|--------|---------|---------|
| Backend pytest | 5112 passed / 0 failed | 5018 / 91 | ~5046 / ~63 (invocation items remain) |
| Web vitest | 1374 passed / 0 failed | 1360 / 4 | 1360 / 4 (pre-existing) |
| E2E | 86 passed / 0 failed | not run | not run |
| Stack health | 4 containers healthy | ✅ | ✅ |
| Census | 48 objects / 158 policies | ✅ | ✅ |

The code changes in this PR address ~28 of the 91 backend failures (Categories B + C). The remaining ~63 are invocation/environment items resolved by the §3.3 run command, not repo changes.
---

## 6. Validation Verdict (P297, 2026-12-23 — appended by the authoring sandbox; the sections above are the owner's record, preserved verbatim)

**Disposition: NOT MERGED — the code-fixable set is empty.** Both proposed code changes were tested empirically at HEAD `a475d0c4` in the authoring sandbox; neither reproduces under the canonical invocation.

### FIX-1 (tenant_context fixture) — not adopted; the root cause is the invocation environment

The Category B failure reproduces ONLY when the suite runs as the serving role, and the mirror's baseline run did exactly that **by inheritance**: the z-sandbox compose's shared `x-dev-env` anchor sets `DB_USER: ledgersg_app` (`docker/docker-compose-z-dev-sandbox.yml:32`) for the api service, so a bare `docker exec z_sandbox_api pytest` reads the container's env through `config/settings/testing.py`'s `config("DB_USER", default="ledgersg")`.

The empirical proof (authoring sandbox, this wave):

| Invocation | Result |
|------------|--------|
| `DB_USER=ledgersg_app DB_PASSWORD=… pytest tests/security/test_audit_log_insert_policy_p64.py` | **1 error** — `new row violates row-level security policy for table "document_sequence"` (the mirror's exact Category B class) |
| `DB_USER=ledgersg DB_PASSWORD=… pytest …` (the canonical invocation) | **7 passed** |

The suite's contract is the superuser invocation (the A05 doctrine's testing twin — the serving role never serves and never runs the suite; FORCE RLS is inert for the cluster superuser, which is the posture the 5112-test suite was authored and green against). The canonical invocation is already documented at the procedure doc's §8 command (`-e DB_USER=ledgersg -e DB_PASSWORD=…`) and wired in `docker/run_z_sandbox_tests.sh:356`. Adopting the fixture would treat a non-bug and require touching ~25 test files to run under a role the suite never runs as. Category G shares this root cause (the same inheritance).

### FIX-2 (ruff --fix scripts/) — not adopted; the pinned toolchain passes

The three named tests pass **10/10** under the repo-pinned ruff `0.15.2` (`apps/backend/pyproject.toml:84`) — the same version the mirror image builds (`pip install -e ".[dev]"`, `docker/z-sandbox-backend.Dockerfile`). The container's failure class is environment/invocation, not source debt; `ruff --fix` would churn the scripts tree against a clean pinned-version gate. `make lint-scripts` exits 0 in the authoring sandbox at HEAD.

### The remaining categories (validated dispositions)

- **A/E/F** — invocation items, correctly documented (§8's command; Category F's class was already structurally closed by P295/H-1's STATIC_ROOT rebind).
- **D/F(rung)** — `docker-initdb/02-test-db.sh:294-299` arms BOTH databases at first boot (`applied_by='initdb-apply'` + the live checksum); `test_schema_rung_history_p244.py::a3` accepts the fresh-boot OR the armed row. A volume missing the armed row is volume state, not code.
- **H** — the one genuinely code-level row: the compile-engine honest-skip guard lands at P297/Wave C (the engine-load failure degrades to a NAMED skip, never a file-level error); the `settings-page`/`mfa-card` setup failures stay registered pending the mirror's vitest log (no blind fixes).
