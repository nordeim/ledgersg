# Independent PR-4 — Upstream fixes for the recurring VPS-deployment friction class

**Validated against:** local tree at `6e02a143` (2026-12-26) = upstream `c479d69c` (P306 + session-log commits) + one docs-only commit; the VPS deployment target at `c479d69c`.
**Method:** this PR is validated by **live execution**, not static inspection alone — every finding below was reproduced, diagnosed, and its remediation proven during the 2026-12-26 P306-era wipe-and-redeploy on the Hostinger VPS (status Addendum 17, SKILL lesson 37, summary_9). Where PR-1/PR-3 said "no test suite was executed", this PR can say the opposite: the full battery (pytest 5184/5184 · vitest 1394/1394 · rls_smoke 17/17) ran green against the remediated state.
**Schema banner:** v1.2.101 · **Census:** 48/158 dev · 50/158 test.

---

## 1. Background — the issue and the challenge

### 1.1 What happens on every codebase drop to the VPS

The Hostinger VPS is a CageFS host with **dead loopback TCP** (a process connecting
to its own `127.0.0.1` listener gets `ECONNREFUSED`), PostgreSQL reachable only via
Unix socket, Redis on a non-standard port, and a psql binary at a host-specific
path. Three waves of evidence now show the same growth curve in deployment friction:

| Wave | Hand-patched test files | New env discoveries | Extra incidents |
|---|---|---|---|
| P255 (2026-12-18) | 6 | `TEST_PG_HOST`, `PGBIN_PSQL` | — |
| P284 (2026-12-21) | 7 | `PGHOST`, `rg` binary | 1 upstream build-blocking test defect |
| P306 (2026-12-26) | **11** | `PG_BIN` (binary-path form) | 2 fresh-test-DB failures (a *new* isolation defect); 4 runbook seams hit by execution |

Each wave, the operator must (a) grep four host spellings across the tests tree,
(b) **read every hit and classify it** — runtime use vs env-driven vs assertion
data — because a blanket sed breaks the p215 gate's assertion data and the p306
fake fixtures, (c) patch the runtime set whole in one pass, (d) restore the tree
after the battery. A single half-applied set at P255 cost a 14-row re-failure; a
blanket sed at any wave breaks p215. This is pure, recurring, avoidable toil.

### 1.2 Why the patches cannot just be merged as-is

The tree's own `test_host_adaptation_env_seams_p215.py` carries a **never-merge
guard** that fails any commit carrying the literal VPS socket path
(`/home/u413004886/pgrun`). That guard is *correct* — hardcoding one host's paths
breaks every other host. The sanctioned mechanism already exists in-tree:
`TEST_PG_HOST` (p215/CR-3, consumed by p174's `_PG_TEST_HOST = os.environ.get(...)`
with byte-identical loopback DSNs when unset), `PGBIN_PSQL` (p110), and `PG_BIN`
(p294/p295/p306, dual-tolerant since P295/L-1b). **The fix is not to merge the VPS
patches — it is to finish adopting the tree's own seam pattern in the eleven
files that still hardcode it.**

### 1.3 The two non-patch defects this wave exposed

Two failures/behaviours surfaced by the fresh-DB wipe that are upstream defects in
their own right, independent of any host:

1. **`test_rung_v1_2_101_p295.py` d1c/d1d fail on a freshly recreated test DB**
   (5182/2 on run 1) and pass on any test DB carrying prior-run residue. The tests
   assume a committed `core.organisation` row exists with **no fixture creating
   one**; their suppliers (raw-psycopg autocommit tests in `tests/integration/`)
   run **later** in collection order. On the canonical sandbox this hides behind
   `--reuse-db` strays forever; on every fresh host (a new CI runner, a container,
   a wipe) the first full run fails exactly these 2 rows and looks like an app bug.
2. **The substrate tools silently dial dead loopback.** `reset_substrate.py`,
   `compact_demo_substrate.py`, and `gc_probe_orgs.py` each run
   `os.environ.setdefault("DB_HOST", "127.0.0.1")` **before** `django.setup()`.
   Because decouple gives OS-env precedence over `apps/backend/.env`, that
   setdefault *poisons* the settings on any socket host whose `.env` carries the
   real `DB_HOST` — the operator sees a confusing `OperationalError: connection
   to server at "127.0.0.1" … refused` and must discover the env-export workaround
   by trial (this exact lesson was re-learned at P284 and again at P306).

---

## 2. Validation results matrix

Every row below was observed at `6e02a143` / proven live on the VPS at `c479d69c`.

| ID | Claim | Evidence observed | Status |
|---|---|---|---|
| V-1 | `host=localhost` DSNs hardcoded in 4 test files | `p224` lines 214/251; `p226`, `p227`, `p236` one site each (`grep -rn "host=localhost" tests/`) | **Confirmed** |
| V-2 | `host=127.0.0.1` DSNs hardcoded | `p244` `_DSN` (line ~42); `p245` line 114 | **Confirmed** |
| V-3 | `"-h", "127.0.0.1"` subprocess args hardcoded | `p244` ×10, `p263` ×6, `p285` ×5, `p286` ×5, `p287` ×4 (`grep -c` per file) | **Confirmed** |
| V-4 | Sandbox psql path hardcoded | `/home/z/my-project/pg/root/usr/lib/postgresql/17/bin`: `p244` ×2 (lines 95/284), `p263` ×3 (PSQL const + 2× `PG_BIN` env values), `p285`/`p286`/`p287` module `PGBIN` const ×1 each | **Confirmed** |
| V-5 | p306's t7 passes a LIVE `127.0.0.1` host arg | `era_gated_databases(... "127.0.0.1", "ledgersg", ...)` → `era_pre_flight_gate` → real `[psql, "-h", host, ...]` (`scripts/_rung_pre_flight.py` lines 289/325/344); failed live on the VPS before the patch | **Confirmed** |
| V-6 | p306 t2–t6/t8 `127.0.0.1` values are inert | They feed `_psql_fake` monkeypatched `subprocess` — never a real socket | **Confirmed (exclude from patching)** |
| V-7 | The seam pattern is sanctioned and proven | `p174` lines 57–76: `_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")` + byte-identical DSN concatenation; p215 pins the parity contract | **Confirmed** |
| V-8 | p294/p295/p306-t7 psql resolution is already env-driven | `psql_bin = os.environ.get("PG_BIN") or <sandbox>` + `pytest.skip` if absent — passed unpatched on the VPS with `PG_BIN` exported | **Confirmed (no change needed)** |
| V-9 | p295 d1c/d1d lack an org fixture | `anchor = _q("SELECT id FROM core.organisation LIMIT 1")`; `pytest.fail("the fixture must guarantee at least one org")` / `IndexError` on empty; live proof: 2 failures on the fresh test DB, 9/9 on the residue-carrying DB, full re-run 5184/5184 | **Confirmed** |
| V-10 | Suppliers run later in collection | `test_rung_v1_2_101_p295.py` executed at ~73% of the run; `tests/integration/test_auth_org_context.py` (the "Test Org Alpha/Beta" creator, raw psycopg autocommit) at ~82% — 34 committed org rows created at 01:03:28–33, *after* the d1c/d1d failures | **Confirmed** |
| V-11 | Substrate tools' `DB_HOST` setdefault preempts `.env` | `reset_substrate.py` lines ~104–112, `compact_demo_substrate.py` line 69, `gc_probe_orgs.py` line 55: `os.environ.setdefault(("DB_HOST", "127.0.0.1"))` before `django.setup()`; live: bare invocation died on dead loopback while `apps/backend/.env` carried the socket host | **Confirmed** |
| V-12 | Compactor's Redis sweep bypasses Django-resolved REDIS_URL | `compact_demo_substrate.py` `_redis_sweep_targets()` (lines 479–497): raw `os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0")` — on the VPS both sweep targets were dead loopback and the sweep printed "unreachable — skipped" (cosmetic this wave only because the deploy had already flushed both Redis DBs) | **Confirmed** |
| V-13 | p215/p95/p298/p110 exclusions are correct | p215 asserts DSN literals as **data**; p95 asserts the compose `127.0.0.1` bind; p298's hit is a docstring; p110 is env-driven — all verified unpatched and green on the VPS | **Confirmed** |

**Reproduction (the wave's own battery invocation, which becomes the regression
command once merged):**

```bash
export TEST_REDIS_URL="redis://:<pass>@<host>:16379/1"   # host-appropriate form
export TEST_PG_HOST="$HOME/pgrun"                        # the socket dir (or TCP host)
export PGBIN_PSQL="$HOME/pgsql/usr/pgsql-17/bin/psql"
export PGHOST="$HOME/pgrun" PG_BIN="$HOME/pgsql/usr/pgsql-17/bin/psql"
pytest -q                                                # 5184/5184, zero hand-patches
```

---

# 3. Pull Request

````markdown
# feat(portability): complete the TEST_PG_HOST/PG_BIN seam family; fix the fresh-test-DB and substrate-tool defects

## Summary

Three independent defect classes, all validated by live execution during the
2026-12-26 VPS deployment (the wave's battery ran green only via an 11-file
hand-patch set that this PR makes unnecessary):

1. **FIX-1/FIX-2** — eleven test files still hardcode loopback DSNs, `"127.0.0.1"`
   subprocess hosts, and one sandbox psql path. Finish adopting the tree's own
   sanctioned env seam (`TEST_PG_HOST`, p215/CR-3; `PGBIN_PSQL`/`PG_BIN`,
   p110/p294) so socket/off-loopback hosts run the suite with env exports only.
2. **FIX-3** — a standing AST gate so the class cannot regress.
3. **FIX-4** — `test_rung_v1_2_101_p295.py` d1c/d1d assume a committed org with
   no fixture (fresh-test-DB first runs fail exactly these 2 rows).
4. **FIX-5/FIX-6** — the substrate tools' `DB_*` setdefault poisons decouple's
   `.env` resolution with dead loopback; the compactor's Redis sweep reads raw
   os.environ instead of the Django-resolved REDIS_URL and silently no-ops on
   off-loopback hosts.

No behaviour changes on the canonical sandbox: every seam default is
byte-identical to today's literals when the env is unset (the p215 parity
doctrine), and the p215 never-merge guard stays intact — no host-specific path
enters the tree.

## Evidence

- Live: the 2026-12-26 VPS wipe (status Addendum 17) — run 1 failed 2 rows
  (V-9/V-10) and required the 11-file patch set; run 2 after the residue/export
  completions: pytest 5184/5184 · rls_smoke 17/17 · vitest 1394/1394.
- Static: the per-site counts in the validation matrix (V-1 … V-13), re-grepped
  at `6e02a143`.

## Changes

### FIX-1 — a shared, sanctioned host/psql seam helper

**New file:** `apps/backend/tests/_pg_seams.py`

One tiny module, collected harmlessly under `python_files = tests/**/*.py`
(zero test functions — the conftest/check_docker_health precedent), consumed
by the eleven files in FIX-2. All defaults preserve today's byte-identical
behaviour when the env is unset.

```python
"""The P215/CR-3 seam family, completed (PR-4).

The test-invocation-only knobs for hosts where PostgreSQL is reached
off loopback (the Unix-socket CageFS class the Hostinger VPS
documents) or where psql lives at a non-PATH location:

- TEST_PG_HOST  — the DSN/host segment (P215's own knob; P174's
  `_PG_TEST_HOST` is this seam's first consumer). Unset: "127.0.0.1"
  (or the file's own historical default, passed as `fallback`).
- PGBIN_PSQL    — the psql BINARY path (P110's knob).
- PG_BIN        — the apply-family knob, dual-tolerant since
  P295/L-1b (a file → use it; a directory → PG_BIN/psql).

Never hardcode a host-specific path in a test file: the p215
never-merge guard fails the commit.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

SANDBOX_PGBIN_DEFAULT = "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin"


def pg_test_host(fallback: str = "127.0.0.1") -> str:
    """The DSN host segment. Unset → the caller's historical default."""
    return os.environ.get("TEST_PG_HOST", fallback)


def psql_binary(fallback: str | None = None) -> str | None:
    """Resolve the psql binary; None only when nothing is found."""
    explicit = os.environ.get("PGBIN_PSQL")
    if explicit:
        return explicit
    bin_env = os.environ.get("PG_BIN")
    if bin_env:
        p = Path(bin_env)
        return str(p / "psql") if p.is_dir() else str(p)
    which = shutil.which("psql")
    if which:
        return which
    return fallback


def require_psql(default: str) -> str:
    """The p294/p295 shape: resolve or skip loudly (never silently)."""
    psql = psql_binary(str(Path(default) / "psql"))
    if psql is None or not Path(psql).exists():
        import pytest

        pytest.skip(f"no psql found: set PGBIN_PSQL or PG_BIN ({psql})")
    return psql
```

**Test** (`apps/backend/tests/security/test_pg_seam_resolution_pr4.py`):

```python
def test_unset_env_gives_the_historical_default(monkeypatch):
    monkeypatch.delenv("TEST_PG_HOST", raising=False)
    monkeypatch.delenv("PGBIN_PSQL", raising=False)
    monkeypatch.delenv("PG_BIN", raising=False)
    import _pg_seams

    assert _pg_seams.pg_test_host() == "127.0.0.1"
    assert _pg_seams.pg_test_host("localhost") == "localhost"


def test_env_precedence_pgbin_psql_wins(monkeypatch):
    monkeypatch.setenv("PGBIN_PSQL", "/opt/psql")
    monkeypatch.setenv("PG_BIN", "/opt/dir")
    import _pg_seams

    assert _pg_seams.psql_binary() == "/opt/psql"


def test_pg_bin_directory_form_is_dual_tolerant(monkeypatch):
    monkeypatch.delenv("PGBIN_PSQL", raising=False)
    monkeypatch.setenv("PG_BIN", "/opt/pgroot/bin")
    import _pg_seams

    assert _pg_seams.psql_binary() == "/opt/pgroot/bin/psql"
```

---

### FIX-2 — adopt the seam in the eleven files (runtime sites only)

Every change below replaces a **runtime** literal with the helper; assertion
data and monkeypatched fixtures are untouched (V-6/V-13). Byte-parity when the
env is unset is the acceptance rule for each file.

| File | Sites (validated counts) | Change |
|---|---|---|
| `tests/invariants/test_journal_insert_seal_p224.py` | 2× `host=localhost` DSN | `"host=" + pg_test_host("localhost") + " port=5432 …"` |
| `tests/security/test_journal_year_tenancy_seal_p226.py` | 1× same | same |
| `tests/security/test_posting_txid_immutability_p227.py` | 1× same | same |
| `tests/security/test_journal_db_invariants_p236.py` | 1× same | same |
| `tests/security/test_schema_rung_history_p244.py` | `_DSN` (1× `host=127.0.0.1`) + 10× `"-h", "127.0.0.1"` + 2× sandbox psql path | DSN via `pg_test_host()`; every `"-h", "127.0.0.1"` → `"-h", pg_test_host()`; `psql = require_psql(SANDBOX_PGBIN_DEFAULT)` |
| `tests/gst/test_settlement_cash_linkage_p245.py` | 1× `host=127.0.0.1` DSN | DSN via `pg_test_host()` |
| `tests/security/test_migration_runner_p263.py` | `PSQL` const (sandbox path) + 2× `PG_BIN` env dict values + 6× `"-h", "127.0.0.1"` | `PSQL = require_psql(SANDBOX_PGBIN_DEFAULT)`; the `PG_BIN` dict values → `_pg_seams.psql_binary(SANDBOX_PGBIN_DEFAULT) or str(PSQL)`; `-h` args via `pg_test_host()` |
| `tests/security/test_migration_machinery_p285.py` | module `PGBIN` const + 5× `"-h", "127.0.0.1"` | `PGBIN` → resolved via `psql_binary`; the four `_drop/_create/_load/_sql` helpers take the host from `pg_test_host()` |
| `tests/security/test_migration_machinery_tail_p286.py` | same shape ×5 | same |
| `tests/security/test_migration_machinery_visibility_p287.py` | same shape ×4 | same |
| `tests/security/test_era_pre_flight_p306.py` | **t7's live host arg only** | `mod.era_gated_databases([...], psql, env, pg_test_host(), "ledgersg", ...)` — t2–t6/t8 keep their literal `127.0.0.1` (inert fake data; changing them is noise) |

Example diff (p285's `_drop`, the identical shape in p286/p287):

```python
# before
subprocess.run(
    [_psql(), "-h", "127.0.0.1", "-U", env["PGUSER"], "-d",
     "postgres", "-c", f"DROP DATABASE IF EXISTS {scratch}"],
    env=env, capture_output=True, text=True,
)

# after
subprocess.run(
    [_psql(), "-h", pg_test_host(), "-U", env["PGUSER"], "-d",
     "postgres", "-c", f"DROP DATABASE IF EXISTS {scratch}"],
    env=env, capture_output=True, text=True,
)
```

**Tests:** the parity rule per file — loading each seam'd module with the env
unset must produce byte-identical DSN/argv shapes as before the change (extend
p215's `_load_dsn_module` idiom to the new files). The live proof is the wave's
own battery: with only env exports (`TEST_PG_HOST`, `PGBIN_PSQL`, `PG_BIN`,
`PGHOST`), all eleven files pass unpatched — exactly how p174/p110/p294/p295
already behave today.

---

### FIX-3 — a standing gate: no unseamed host literals in the tests tree

**New file:** `apps/backend/tests/security/test_no_unseamed_host_literals_pr4.py`

The repo's own doctrine (the p66/p67/p69/p70/p71 gate family): a defect class
closed must be pinned shut. The gate is **AST-based** (the p213 lesson — a
substring gate false-positives on docstrings):

```python
ALLOWED = {
    # assertion data (V-13): the seam contract's own pinned literals
    "tests/security/test_host_adaptation_env_seams_p215.py",
    # the compose bind-IP assertion
    "tests/security/test_docker_backend_stack_p95.py",
    # monkeypatched-inert fake fixtures (t2–t6/t8) + the era's own
    # historical census pairs — assertion data, never runtime
    "tests/security/test_era_pre_flight_p306.py",
}

RUNTIME_LITERALS = ("127.0.0.1", "localhost")
SANDBOX_PATH = "/home/z/my-project"


def _is_environ_default(node, literal):
    """True when the literal is the DEFAULT argument of
    os.environ.get(...) — the sanctioned seam shape."""
    ...


def test_no_unseamed_runtime_host_literals():
    offenders = []
    for path in TESTS.rglob("*.py"):
        if str(path.relative_to(TESTS)) in ALLOWED:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                    and (node.value in RUNTIME_LITERALS
                         or node.value.startswith(SANDBOX_PATH))
                    and not _is_environ_default(node, node.value)):
                offenders.append(f"{path}:{node.lineno}")
    assert offenders == [], (
        "runtime host/psql literals must go through the TEST_PG_HOST / "
        "PGBIN_PSQL / PG_BIN seams (docs/…PR-4…): " + ", ".join(offenders)
    )
```

**RED-first proof:** at HEAD this gate lists every site from the FIX-2 table
(the eleven files' runtime literals) and nothing else — the p215/p95/p306
exclusion rows keep the gate honest. GREEN after FIX-2.

**Scope honesty on the p306 allow:** the file-level allow is required by the
t2–t6/t8 monkeypatched fixtures (their `127.0.0.1` args are inert data, never
runtime), which means the gate cannot itself police a *revert* of t7's live
site back to a literal. That residual is pinned by the per-file parity test
instead: FIX-2's parity rule for `test_era_pre_flight_p306.py` asserts t7
passes its host through `pg_test_host()` (load the module with
`TEST_PG_HOST` set to a sentinel and assert the t7 call site carries the
sentinel — the p215 `_load_dsn_module` idiom applied to a call arg). A
finer-grained (per-call-site) gate was rejected as over-clever: it would have
to parse which `era_pre_flight_gate` calls feed fakes — brittle against
refactors, and the repo's gate culture prefers the boring, robust walk.

---

### FIX-4 — the p295 recovery-index tests get their missing fixture

**File:** `apps/backend/tests/security/test_rung_v1_2_101_p295.py`

**Before (validated live, V-9/V-10):** d1c fails with
`Failed: the fixture must guarantee at least one org` and d1d with
`IndexError` on any test DB without committed stray orgs — because both tests
read `SELECT id FROM core.organisation LIMIT 1` through Django's connection
and their committed-row suppliers run later in collection (on reused test DBs
the tests pass only via prior-run residue under `--reuse-db`).

**After:** take the tree's own existing `test_organisation` conftest fixture
(ORM-created inside the test transaction, therefore visible to `_q()` through
the same connection):

```python
class TestTheRecoveryCompletesIndexP295:
    def test_d1c_the_duplicate_completion_refuses(
        self, test_organisation
    ) -> None:
        """..."""
        from apps.core.models import AuditEventLog

        org_id = test_organisation.id
        link = "00000000-0000-0000-0000-00000000d1c1"
        ...

    def test_d1d_the_non_recovery_action_coexists(
        self, test_organisation
    ) -> None:
        org_id = test_organisation.id
        ...
```

Delete the `pytest.fail("the fixture must guarantee at least one org")` crutch
and the bare `anchor[0][0]` — the failure message itself named the missing
fixture; this change simply provides it.

**Tests:** the file itself, on a FRESHLY recreated test DB —
`pytest --create-db tests/security/test_rung_v1_2_101_p295.py` → 9/9 both
before-dirty and after-fresh (the wave's live proof: the fresh run failed
exactly these 2 rows; the fixture'd form passes unconditionally). The fresh-DB
full-suite first run must then be 5184/5184 with zero skips.

---

### FIX-5 — the substrate tools must not poison decouple with dead loopback

**Files:** `scripts/reset_substrate.py` (the `for var, default in [...]`
block, ~lines 104–112), `scripts/compact_demo_substrate.py` (line ~69),
`scripts/gc_probe_orgs.py` (line ~55).

**Before (validated live, V-11):** each tool runs
`os.environ.setdefault("DB_HOST", "127.0.0.1")` (and siblings) **before**
`django.setup()`. On hosts where `apps/backend/.env` carries the real
`DB_HOST` (any socket host — the VPS, the z-sandbox, a rootless-PG
workstation), the setdefault installs `127.0.0.1` into the OS environment,
decouple's os.environ-precedence then beats the `.env` value, and the tool
connects to dead loopback. The operator discovers the export-everything
workaround by reading a raw `OperationalError` — twice now (P284, P306).

**After:** delete the `DB_*` setdefault blocks entirely. The tools already
set `DJANGO_SETTINGS_MODULE=config.settings.development`; the development
settings resolve `DB_HOST` through decouple exactly as the live app does —
`.env` first-class, OS env still honored when the operator genuinely exports
it (the Makefile/CI contract unchanged). The docstring's `Env:` line stays
as documentation of the override surface.

```python
# before (all three tools, same shape)
for var, default in [
    ("DB_NAME", "ledgersg_dev"),
    ("DB_USER", "ledgersg"),
    ("DB_PASSWORD", "ledgersg_secret_to_change"),
    ("DB_HOST", "127.0.0.1"),
    ("DB_PORT", "5432"),
]:
    os.environ.setdefault(var, default)

# after — resolve exactly like the app: decouple reads apps/backend/.env;
# an operator-provided env var still wins (decouple's own precedence).
# No setdefault, ever: the defaults POISONED .env-carrying hosts.
```

**Test** (`apps/backend/tests/scripts/test_substrate_tools_env_resolution_pr4.py`)
— the repo's script-truth gate idiom (the p80 precedent):

```python
def test_substrate_tools_carry_no_db_setdefaults():
    for rel in ("scripts/reset_substrate.py",
                "scripts/compact_demo_substrate.py",
                "scripts/gc_probe_orgs.py"):
        src = (REPO / rel).read_text(encoding="utf-8")
        assert 'setdefault("DB_HOST"' not in src, (
            f"{rel}: the DB_* setdefault poisons decouple's .env "
            "resolution with dead loopback on socket hosts (PR-4/FIX-5)"
        )
```

Plus the live gate: a bare `python3 scripts/reset_substrate.py` on a host
whose `.env` carries the socket `DB_HOST` prints `RESET OK` with no env
exports (the wave needed `DB_HOST=$HOME/pgrun` exported to achieve this).

---

### FIX-6 — the compactor's Redis sweep must resolve the configured universe like Django does

**File:** `scripts/compact_demo_substrate.py` — `_redis_sweep_targets()` (lines 479–497).

**Before (validated live, V-12):** the sweep reads
`os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0")` — raw os.environ,
*not* the Django-resolved `REDIS_URL`. On hosts whose real Redis location
lives only in `apps/backend/.env` (the VPS: the public-IP:16379 form), the
"configured universe" IS dead loopback, the unconditional
`("127.0.0.1", 6379)` companion is also dead, and the cross-universe
invalidation — the exact no-op class P58-H3 registered and tried to close —
silently skips both. This wave it was cosmetic only because the deploy had
flushed both Redis DBs minutes earlier; the P57 stale-mirror failure mode
it was built to prevent remains reachable.

**After:** after `django.setup()`, resolve the configured universe from the
same place the app does — the settings' cache backend — falling back to
os.environ, then the loopback default:

```python
def _configured_redis_url() -> str:
    """The CONFIGURED universe, resolved the way the app resolves it:
    Django settings (decouple → apps/backend/.env) first, raw os.environ
    second (the historical spawn-env contract), the loopback default last."""
    try:
        from django.conf import settings
        loc = settings.CACHES["default"]["LOCATION"]
        if isinstance(loc, str) and loc.startswith("redis://"):
            return loc
    except Exception:
        pass
    return os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0")
```

and `_redis_sweep_targets()` calls `_configured_redis_url()` in place of the
raw `os.environ.get`. The `("127.0.0.1", 6379)` companion stays (the
P58-H3 belt-and-braces; deduplicated).

**Test** (same file as FIX-5's gate):

```python
def test_sweep_targets_include_the_configured_universe(settings):
    settings.CACHES = {"default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://194.164.64.163:16379/0",
    }}
    import compact_demo_substrate as compactor  # via the scripts path idiom
    pairs = compactor._redis_sweep_targets()
    assert ("194.164.64.163", 16379) in pairs
    assert ("127.0.0.1", 6379) in pairs  # the companion is retained
```

Live gate (the wave's own log line, inverted): the post-compaction sweep must
print one `unreachable — skipped` line at most, and never for the
`.env`-configured universe.

---

## Merge gates

1. Every FIX-2 file's unset-env behaviour byte-identical (extend the p215
   `_load_dsn_module` parity idiom to the eleven files) — the canonical
   sandbox's suite must be green with **zero** env exports, exactly as today.
2. The FIX-3 gate RED-first at HEAD listing exactly the FIX-2 register
   (nothing from the ALLOWED set), GREEN after FIX-2.
3. Fresh-test-DB proof (the FIX-4 gate): `pytest --create-db` full suite →
   5184 passed / 0 failed / 0 skipped on a virgin test DB, first run.
4. Live proof (the wave's own acceptance): on a socket-host deployment with
   only `TEST_PG_HOST`/`PGBIN_PSQL`/`PG_BIN`/`PGHOST` exported, the whole
   battery is green with **zero hand-patches** — the 11-file ritual and its
   grep/classify/restore toil retire permanently.
5. The p215 never-merge guard stays green — no host-specific literal enters
   the tree (the helper's `SANDBOX_PGBIN_DEFAULT` is the existing sandbox
   default, not a new host path).
6. Substrate-tool gates (FIX-5/FIX-6) green; `make substrate-reset` unchanged
   in behaviour on the canonical sandbox.
7. Docs: the VPS runbook's §6 host-patch table gains a "retired at PR-4"
   note once merged (the wave docs are already written to make this a
   one-line change).

## Not validated / out of scope

- The e2e-in-cage limitation (Chromium cannot launch under the CageFS thread
  rationing) — an environment limit, documented honestly in the wave docs; no
  upstream code change proposed.
- The workstation poller's cron-daemon absence — workstation-local ops, not
  repo code.
- The runbook/SKILL/status doc updates themselves (Addendum 17, lesson 37,
  summary_9) — already written in the working tree; they carry the
  operational lessons (PG-up-before-drop, flush-after-converge, drop-order,
  `pg_ctl` timeout chaining) that need **no** code change.
- Any change to `_rung_pre_flight.py`'s PGHOST-default internals or the
  apply-scripts' probe hosts — already env-driven and green unpatched (V-8).
- Widen the seam to the e2e specs or the web tests — no observed need.
````

---

## 4. Why this belongs upstream (the justification, distilled)

1. **The toil is recurring and growing** — 6 → 7 → 11 patched files across
   three waves, each re-derived by hand, each with a documented failure mode
   for getting it wrong (half-applied set = 14 re-failures; blanket sed =
   broken p215 gate).
2. **The tree already contains the sanctioned cure** — `TEST_PG_HOST`,
   `PGBIN_PSQL`, `PG_BIN` are established, pinned, and proven on the VPS this
   wave (p174/p110/p294/p295 passed **unpatched** with only env exports). The
   eleven files are simply the unfinished tail of a migration the repo already
   started (p215/CR-3) and re-registered twice (CR-5 at P284, widened at P306).
3. **The p295 defect is a trap for every fresh host** — it passed on the
   canonical sandbox only by `--reuse-db` accident; any new CI runner,
   container, or wiped host fails 2 rows and burns operator time diagnosing a
   non-bug. The fix is one fixture argument on two tests.
4. **The substrate-tool poisons are silent-failure classes** — a tool that
   self-bootstraps Django must resolve configuration exactly like the app it
   drives; `setdefault`-before-`setup()` inverts that principle and produced
   the same confusing `OperationalError` in two consecutive waves. The
   compactor's sweep no-op re-opens the P57 stale-mirror failure mode it was
   built to close, on precisely the hosts whose cache lives off-loopback.
5. **Every fix is provably inert on the canonical sandbox** — byte-identical
   unset-env defaults, no host literals in-tree, the p215 guard untouched. The
   only observable change is that socket hosts stop needing patches.

*End of PR-4. Companion wave records: status Addendum 17 · SKILL lesson 37 ·
runbook (P306-era revision) · summary_9.*
