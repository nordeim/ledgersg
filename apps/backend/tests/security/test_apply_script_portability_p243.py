"""P243 — the ADR-13 family (the apply-script portability): the five
2026-12-18 external audit reports' M08 rows (``_18_1#M08``,
``_18_2#M08``, ``_18_3#M08``, ``_18_5#M09`` —
``docs/Independent_Code_Review_Audit_Report_2026-12-18_{1,2,3,5}.md``).

The pre-fix posture (validated at source): every rung-apply script
(``scripts/apply_p236_rung.py`` … ``apply_p242_rung.py``) hardcodes
an author-specific ``psql`` binary path, the loopback host, the two
database names, and a static development password — an operator on
any other host must edit the script; no ``schema_migrations`` ledger
records which rungs a held volume carries (the ledger itself stays
REGISTERED — a new core object moves the census; this wave lands the
portability).

The fix (ADR-P243 §ADR-13): the env-parameterized runner —
``PG_BIN`` (the sandbox default, then ``shutil.which``), ``PGHOST``,
the ``PGDATABASE``/``PGTESTDATABASE`` pair, and the password through
the process environment (never a literal). Default-parity contract
(the P215 doctrine): env unset → byte-identical behavior; env set →
honoured. The new ``scripts/apply_p243_rung.py`` carries the shape
and the canonical census query (the ``_18_3#L03`` divergence note —
the apply family and the docker runner standardize on the
``information_schema`` shape).
"""

from __future__ import annotations

import os
import stat
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SCRIPT = REPO / "scripts" / "apply_p243_rung.py"


class TestTheApplyScriptPortabilityP243:
    def test_l1_the_runner_exists_and_reads_env(self) -> None:
        """The shape row: the P243 runner parameterizes the binary,
        the host, and the database pair through the environment with
        the sandbox defaults preserved (the P215 default-parity
        doctrine)."""
        source = SCRIPT.read_text(encoding="utf-8")
        assert "PG_BIN" in source and "PGHOST" in source, (
            "the binary and host must be env-parameterized"
        )
        assert "shutil.which" in source, (
            "the PATH fallback (any host's own psql)"
        )
        assert 'os.environ.get("PGDATABASE"' in source or (
            'os.environ.get("PGDATABASE"' in source
        ), "the database pair must be env-parameterized"

    def test_l1b_no_password_literal_in_the_runner(self) -> None:
        """The credential row: the runner never carries a password
        literal — the environment (PGPASSWORD) is the only source."""
        source = SCRIPT.read_text(encoding="utf-8")
        assert "ledgersg_secret_to_change" not in source, (
            "no development password literal in the runner"
        )
        assert "PGPASSWORD" in source, (
            "the password rides the process environment"
        )

    def test_l2_the_env_honour_default_parity(self) -> None:
        """The default-parity row (the P215 doctrine): with the env
        unset the resolved values are the sandbox defaults
        (byte-identical behavior); with the env set they are
        honoured."""
        source = SCRIPT.read_text(encoding="utf-8")
        assert '"ledgersg_dev"' in source and (
            '"test_ledgersg_dev"' in source
        ), "the default DB pair stays the documented defaults"
        # the env-honour is a subprocess proof (the P215 shape)
        import subprocess

        probe = (
            "import runpy, sys, os\n"
            "sys.argv = ['apply_p243_rung.py', '--resolve-only']\n"
            f"runpy.run_path(r'{SCRIPT}', run_name='__main__')\n"
        )
        env = dict(os.environ)
        env["PG_BIN"] = "/opt/other/psql"
        env["PGTESTDATABASE"] = "other_test_db"
        result = subprocess.run(
            ["python3", "-c", probe],
            capture_output=True, text=True, env=env, timeout=60,
        )
        assert "/opt/other/psql" in result.stdout, (
            "PG_BIN must be honoured — the portability contract"
        )
        assert "other_test_db" in result.stdout, (
            "PGTESTDATABASE must be honoured"
        )
