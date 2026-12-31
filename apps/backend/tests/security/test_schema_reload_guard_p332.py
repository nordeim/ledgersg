"""P332 / Wave A — the schema file's populated-database guard (the
2026-12-29 audit report 4's S-4, validated at source; the P330
incident's own class, closed mechanically).

``database_schema.sql`` opens with ``DROP SCHEMA … CASCADE`` ×7: a bare
``psql -f database_schema.sql`` against a database that already carries
the LedgerSG schemas DESTROYS its data — the header says "freshly
created database", the dev-sandbox skill says "wipes ALL data", and
the author of the P330 incident still did the equivalent by hand. The
guard: before the DROP block the load probes ``pg_tables`` and REFUSES
a populated database (ON_ERROR_STOP aborts the load) unless the
operator passes ``-v ledgersg_force_reload=1``. Every documented load
path (setup, the docker initdb, the drill's scratch volumes, the
section re-grants via ``sed``) is unaffected: a fresh database has no
LedgerSG schemas, and a sed-extracted §16/§17 section never executes
the file head.
"""

from __future__ import annotations

import pathlib
import subprocess

from tests._pg_seams import (
    owner_env,
    owner_user,
    pg_test_host,
    pg_test_port,
    require_psql,
)

REPO = pathlib.Path(__file__).resolve().parents[4]
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"
SCRATCH = "ledgersg_p332_guard_scratch"

_sentinel_sql = (
    "SELECT count(*) FROM core.schema_rung_history "
    "WHERE applied_by = 'p332-sentinel'"
)


def _text() -> str:
    return SCHEMA.read_text(encoding="utf-8")


class TestTheGuardText:
    def test_a1_the_guard_precedes_the_drop_block(self) -> None:
        """The ORDER pin: the populated-database probe and its refusal
        sit ABOVE the first DROP SCHEMA — a guard below the DROP is a
        eulogy."""
        text = _text()
        probe_at = text.find("AS ledger_schema_populated \\gset")
        assert probe_at > 0, "the populated-database probe must exist"
        flag_at = text.find("\\if :{?ledgersg_force_reload}")
        assert flag_at > probe_at, "the deliberate-reload override must exist"
        drop_at = text.find("DROP SCHEMA IF EXISTS audit     CASCADE;")
        assert drop_at > flag_at, (
            "the guard (probe + override) must precede the DROP block"
        )

    def test_a2_the_refusal_names_the_override(self) -> None:
        text = _text()
        refusal = text[text.find("LEDGERSG: REFUSED") :]
        assert "ledgersg_force_reload=1" in refusal[:400], (
            "the refusal copy must tell the operator the exact override"
        )


# P339/A1: the live drill no longer keys on an exported PGPASSWORD — the
# owner credential it hands psql is the SUITE's own (the seam), and
# require_psql() skips loudly where no psql exists. (The pre-P339 skipif
# read PGPASSWORD as the OWNER's password while the documented recipe
# exports the APP role's — 1 of the 20 baseline rows.)
class TestTheGuardLive:
    def _psql(
        self, db: str, *args: str, extra_env: dict[str, str] | None = None
    ) -> subprocess.CompletedProcess[str]:
        env = owner_env()
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            [
                require_psql("psql"),
                "-v", "ON_ERROR_STOP=1",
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

    def test_a3_a_bare_reload_over_a_populated_database_is_refused(
        self,
    ) -> None:
        """THE row, a real PostgreSQL rehearsal on a scratch database
        (never the live pair): a fresh load lands; a sentinel row is
        planted; a SECOND bare load must abort BEFORE the DROP block —
        the sentinel and the schemas survive; the flagged load then
        reloads deliberately (the sentinel is gone — the operator asked
        for it)."""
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
                "applied_by) VALUES ('0.0.1', 'ab', 'p332-sentinel')",
            )
            assert planted.returncode == 0, planted.stderr[-400:]

            bare = self._psql(SCRATCH, "-f", str(SCHEMA))
            assert bare.returncode != 0, (
                "a bare reload over a populated database must ABORT"
            )
            assert "LEDGERSG: REFUSED" in bare.stdout + bare.stderr
            survivor = self._psql(SCRATCH, "-tAc", _sentinel_sql)
            assert survivor.stdout.strip() == "1", (
                "the sentinel row must survive the refused load — the "
                "DROP block ran anyway"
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

            forced = self._psql(
                SCRATCH,
                "-v", "ledgersg_force_reload=1",
                "-f", str(SCHEMA),
            )
            assert forced.returncode == 0, forced.stderr[-600:]
            assert "reloading OVER a populated database" in forced.stdout
            gone = self._psql(SCRATCH, "-tAc", _sentinel_sql)
            assert gone.stdout.strip() == "0", (
                "the flagged reload is deliberate — it wipes, as asked"
            )
        finally:
            # the scratch name ONLY — never the live pair
            self._psql("postgres", "-c", f"DROP DATABASE IF EXISTS {SCRATCH}")
