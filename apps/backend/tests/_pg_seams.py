"""The P215/CR-3 seam family, completed (PR-4/FIX-1 — P307/Wave A).

The test-invocation-only knobs for hosts where PostgreSQL is reached
off loopback (the Unix-socket CageFS class the Hostinger VPS
documents) or where psql lives at a non-PATH location:

- TEST_PG_HOST  — the DSN/host segment (P215's own knob; P174's
  ``_PG_TEST_HOST`` is this seam's first consumer). Unset: the
  caller's historical default rides ``fallback`` (the byte-identical
  parity doctrine — the canonical sandbox's suite is green with
  ZERO env exports, exactly as before the seam).
- PGBIN_PSQL    — the psql BINARY path (P110's knob).
- PG_BIN        — the apply-family knob, dual-tolerant since
  P295/L-1b (a file → use it; a directory → PG_BIN/psql).

Never hardcode a host-specific path in a test file: the p215
never-merge guard fails the commit.

Collected harmlessly under ``python_files = tests/**/*.py`` (zero
test functions — the tests/check_docker_health.py precedent);
consumed by the eleven seam'd files of PR-4/FIX-2.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

# The existing sandbox default — NOT a new host literal (the p215
# never-merge guard's own scope preserved; the historical value the
# p244/p263/p285/p286/p287 family carried before the seam).
SANDBOX_PGBIN_DEFAULT = "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin"


def pg_test_port(fallback: str = "5432") -> str:
    """The DSN port segment (P312/D2 — the port seam the P311 plan
    registered): the same empty-knob doctrine as pg_test_host — an
    exported EMPTY value is a misconfiguration, never a silent
    retarget; unset answers the caller's historical default."""
    value = os.environ.get("TEST_PG_PORT")
    if value is None or not value.strip():
        return fallback
    return value


def pg_test_host(fallback: str = "127.0.0.1") -> str:
    """The DSN host segment. Unset → the caller's historical default.

    An exported EMPTY/whitespace value is a misconfiguration, never
    a silent libpq socket-dir retarget (P308/Wave C — the audit's
    F-8): it normalizes to the fallback exactly like an unset knob.
    A genuinely exported host still wins — the knob's contract
    unchanged for every useful value.
    """
    value = os.environ.get("TEST_PG_HOST")
    if value is None or not value.strip():
        return fallback
    return value


def owner_user() -> str:
    """The database role the SUITE connects as (P339/A1).

    The owner credential a test hands to a subprocess (psql, the rung
    stamper, an applier) is whatever pytest-django itself connects
    with — ``settings.DATABASES["default"]`` — never whatever the
    shell exported under ``PGPASSWORD``. The documented recipe's
    ``PGPASSWORD`` names the app role's password; nine drill families
    read it as the OWNER's, and on a sandbox built per the skill's §3
    that mismatch failed 20 rows of a complete run.
    """
    from django.conf import settings

    return str(settings.DATABASES["default"]["USER"])


def owner_password() -> str:
    """The suite's own database password (see ``owner_user``).

    Honours ``DB_PASSWORD`` in the environment — the CI contract — and
    otherwise the ``.env`` / profile default, exactly like the suite's
    connection.
    """
    from django.conf import settings

    return str(settings.DATABASES["default"]["PASSWORD"])


def owner_env() -> dict[str, str]:
    """``os.environ`` with ``PGPASSWORD`` pinned to the suite's own
    credential — the env to hand a subprocess that authenticates as
    the owner role."""
    env = dict(os.environ)
    env["PGPASSWORD"] = owner_password()
    return env


def psql_binary(fallback: str | None = None) -> str | None:
    """Resolve the psql binary; None only when nothing is found.

    The precedence order (the PR-4 matrix): PGBIN_PSQL first
    (P110's knob), then PG_BIN (the P295/L-1b dual tolerance: a
    file → verbatim; a directory → its psql child), then the PATH
    lookup, then the caller's fallback.
    """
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
    """The p294/p295 shape: resolve or skip loudly (never silently).

    ``default`` is the historical sandbox bin dir (or binary) — the
    resolution walks the knobs first and only falls back to it. A
    file-shaped default passes verbatim (the dual tolerance the
    psql_binary lane carries — P308/Wave C: a file must never gain
    a phantom ``/psql`` child).
    """
    default_path = Path(default)
    candidate = (
        str(default_path)
        if default_path.is_file()
        else str(default_path / "psql")
    )
    psql = psql_binary(candidate)
    if psql is None or not Path(psql).exists():
        import pytest

        pytest.skip(f"no psql found: set PGBIN_PSQL or PG_BIN ({psql})")
    return psql
