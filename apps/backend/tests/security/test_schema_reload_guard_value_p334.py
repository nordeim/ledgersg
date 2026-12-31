"""P334 / Wave A — the P332 reload guard's value check (the P331–P333
diff under fresh eyes; the data-loss class).

The P332 guard tests whether ``ledgersg_force_reload`` is DEFINED
(``\\if :{?ledgersg_force_reload}``) and never its VALUE — so an
operator (or a compose default shaped ``${LEDGERSG_FORCE_RELOAD:-0}``)
who sets the flag to "off" gets the ``DROP SCHEMA … CASCADE`` reload
the guard exists to prevent. The fix nests the value check: the force
branch runs only for a truthy value (``1`` / ``true`` / ``yes`` /
``on``); ``0`` / ``false`` fall to the refusal, exactly like a bare
load. Measured RED on the P333 tree with the psql 17 probe: the force
branch was taken for ``=1``, ``=0`` AND ``=false``.
"""

from __future__ import annotations

import pathlib
import subprocess

import pytest

from tests._pg_seams import (
    owner_env,
    owner_user,
    pg_test_host,
    pg_test_port,
    require_psql,
)

REPO = pathlib.Path(__file__).resolve().parents[4]
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
SCRATCH = "ledgersg_p334_guard_scratch"

_sentinel_sql = (
    "SELECT count(*) FROM core.schema_rung_history "
    "WHERE applied_by = 'p334-sentinel'"
)


def _text() -> str:
    return SCHEMA.read_text(encoding="utf-8")


class TestTheGuardNeststheValue:
    def test_a1_the_defined_check_wraps_a_value_check(self) -> None:
        """The guard's force branch is reached only through a nested
        ``\\if :ledgersg_force_reload`` — the defined-only probe alone
        takes ``0`` and ``false`` as "force"."""
        text = _text()
        defined_at = text.find("\\if :{?ledgersg_force_reload}")
        assert defined_at > 0, "the defined-check must precede"
        block = text[defined_at : defined_at + 600]
        value_at = block.find("\\if :ledgersg_force_reload")
        assert value_at > 0, (
            "the force branch must sit behind a nested VALUE check "
            "(\\if :ledgersg_force_reload) — a defined-only check treats "
            "'=0' and '=false' as the deliberate reload"
        )
        echo_at = block.find("reloading OVER a populated database")
        assert 0 < value_at < echo_at, (
            "the force echo must sit INSIDE the nested value check"
        )


# P339/A1: the live drill no longer keys on an exported PGPASSWORD — the
# owner credential it hands psql is the SUITE's own (the seam), and
# require_psql() skips loudly where no psql exists. (The pre-P339 skipif
# read PGPASSWORD as the OWNER's password while the documented recipe
# exports the APP role's — 5 of the 20 baseline rows.)
class TestTheGuardValueLive:
    def _psql(
        self, db: str, *args: str, stop: bool = True
    ) -> subprocess.CompletedProcess[str]:
        env = owner_env()
        # P335/A1: ``stop=False`` is the README load shape — NO
        # ON_ERROR_STOP on the command line. The P334 helper hard-coded
        # the flag and so never exercised the schema file's own
        # ``\\set ON_ERROR_STOP on`` header (line 69), the thing that
        # actually makes the refusal self-enforcing.
        stop_args = ("-v", "ON_ERROR_STOP=1") if stop else ()
        return subprocess.run(
            [
                require_psql("psql"),
                *stop_args,
                "-h", pg_test_host(),
                "-p", pg_test_port(),
                "-U", owner_user(),
                "-d", db,
                *args,
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=600,
        )

    @pytest.mark.parametrize("caller_stop", [True, False])
    @pytest.mark.parametrize("falsy", ["0", "false"])
    def test_a2_a_falsy_flag_is_refused_like_a_bare_load(
        self, falsy: str, caller_stop: bool
    ) -> None:
        """A real PostgreSQL rehearsal on a scratch database (never the
        live pair): a fresh load lands, a sentinel is planted, and a
        reload flagged ``=0`` / ``=false`` must ABORT before the DROP
        block — the sentinel and the schemas survive — whether or not
        the caller passes ON_ERROR_STOP (the file's own header carries
        it; the README's documented load command does not).
        """
        admin = self._psql(
            "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"
        )
        assert admin.returncode == 0, admin.stderr
        admin = self._psql(
            "postgres", "-c", f"CREATE DATABASE {SCRATCH} OWNER ledgersg"
        )
        assert admin.returncode == 0, admin.stderr
        try:
            first = self._psql(SCRATCH, "-f", str(SCHEMA))
            assert first.returncode == 0, first.stderr[-600:]
            planted = self._psql(
                SCRATCH,
                "-c",
                "INSERT INTO core.schema_rung_history (version, checksum, "
                "applied_by) VALUES ('0.0.1', 'ab', 'p334-sentinel')",
            )
            assert planted.returncode == 0, planted.stderr[-400:]

            flagged = self._psql(
                SCRATCH,
                "-v", f"ledgersg_force_reload={falsy}",
                "-f", str(SCHEMA),
                stop=caller_stop,
            )
            assert flagged.returncode != 0, (
                f"ledgersg_force_reload={falsy} must ABORT — it is not "
                "the deliberate reload"
            )
            assert "LEDGERSG: REFUSED" in flagged.stdout + flagged.stderr
            assert "reloading OVER a populated database" not in (
                flagged.stdout + flagged.stderr
            ), "the force echo must never print for a falsy flag"
            survivor = self._psql(SCRATCH, "-tAc", _sentinel_sql)
            assert survivor.stdout.strip() == "1", (
                "the sentinel row must survive a falsy-flagged load — "
                "the DROP block ran anyway"
            )
            schemas = self._psql(
                SCRATCH,
                "-tAc",
                "SELECT count(*) FROM pg_tables "
                "WHERE schemaname IN ('core','gst','audit')",
            )
            assert int(schemas.stdout.strip() or "0") > 10, (
                "the LedgerSG schemas must survive the refused load"
            )
        finally:
            # the scratch name ONLY — never the live pair
            self._psql("postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}")

    def test_a3_the_truthy_flag_still_reloads_deliberately(self) -> None:
        """The positive control: ``=1`` keeps the P332 contract — the
        reload runs and wipes, as asked (the sentinel is gone)."""
        admin = self._psql(
            "postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}"
        )
        assert admin.returncode == 0, admin.stderr
        admin = self._psql(
            "postgres", "-c", f"CREATE DATABASE {SCRATCH} OWNER ledgersg"
        )
        assert admin.returncode == 0, admin.stderr
        try:
            first = self._psql(SCRATCH, "-f", str(SCHEMA))
            assert first.returncode == 0, first.stderr[-600:]
            planted = self._psql(
                SCRATCH,
                "-c",
                "INSERT INTO core.schema_rung_history (version, checksum, "
                "applied_by) VALUES ('0.0.1', 'ab', 'p334-sentinel')",
            )
            assert planted.returncode == 0, planted.stderr[-400:]
            forced = self._psql(
                SCRATCH,
                "-v", "ledgersg_force_reload=1",
                "-f", str(SCHEMA),
            )
            assert forced.returncode == 0, forced.stderr[-600:]
            assert "reloading OVER a populated database" in forced.stdout
            gone = self._psql(SCRATCH, "-tAc", _sentinel_sql)
            assert gone.stdout.strip() == "0"
        finally:
            self._psql("postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}")
