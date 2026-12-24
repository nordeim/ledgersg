"""P299 — the schema-parity gate's own exit contract (Wave C, the
P298 changeset self-audit's C1-C4 family,
docs/REMEDIATION_PLAN_2026-12-25_P299.md).

The pre-P299 posture (validated at source by the self-audit):
1. ``_psql()`` returned ``PG_BIN`` verbatim — a set-but-bogus value
   died as an untyped ``FileNotFoundError`` (the P296 doctrine: every
   seam answers the TYPED refusal).
2. the fresh-schema-load failure ``return 1`` — the code the script's
   own contract reserves for DRIFT; infra failures must answer the
   infra exit (2), never masquerade as drift.
3. ``PGUSER`` was interpolated unquoted into the CREATE/DROP DDL —
   a hostile env value could execute extra statements server-side.
4. the finally-drop's returncode was discarded — a failed drop
   leaked ``parity_probe_scratch`` beside a green PARITY, silently.
5. the empirically-found live-side residue: the pytest ``--reuse-db``
   runner creates Django's auth family (``core.auth_group`` + …) —
   tables the SQL-First file never owns there — and the census read
   ``50/158``, a FALSE DRIFT on every post-test-session run (found
   live this wave: the gate answered exit 1 with the auth residue
   present).

The pins are the source-level guards (the d3 idiom) + the two live
refusal probes (both exit BEFORE any database connection — cheap,
no DB env needed).
"""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from types import ModuleType

REPO = Path(__file__).resolve().parents[4]
SCRIPT = REPO / "scripts" / "schema_parity_check.py"
SRC = SCRIPT.read_text(encoding="utf-8")


def _load_module() -> ModuleType:
    """Import the gate as a module (no Django imports — it loads
    standalone; the guard tests monkeypatch its resolvers)."""
    spec = importlib.util.spec_from_file_location(
        "schema_parity_check_p299", SCRIPT
    )
    assert spec is not None, "the spec resolves (the file exists)"
    assert spec.loader is not None, "the loader resolves"
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestTheExitContractP299:
    def test_c1_psql_validates_is_file(self) -> None:
        """RED on the unfixed tree: ``_psql()`` validates every
        candidate ``is_file`` (a bogus PG_BIN answers the typed
        refusal, never an untyped FileNotFoundError from
        subprocess)."""
        assert "Path(candidate).is_file()" in SRC, (
            "the resolver validates the selected candidate is a FILE "
            "(the P296 doctrine — the pre-fix code returned PG_BIN "
            "verbatim and died untyped)"
        )
        # the docstring names the doctrine
        assert "TYPED refusal" in SRC

    def test_c2_the_fresh_load_failure_is_the_infra_exit(self) -> None:
        """RED on the unfixed tree: a failed fresh schema load is the
        INFRA exit (2 — the comparison itself could not run), never
        the drift exit (1)."""
        # the load-failure block: "never compare a partial load" then
        # return 2 (the pre-fix code returned 1)
        assert "never compare a partial load" in SRC
        load_block = SRC.split("never compare a partial load")[1][:200]
        assert "return 2" in load_block, (
            "the fresh-load failure answers the INFRA exit, not drift"
        )

    def test_c3_the_pguser_identifier_validation(self) -> None:
        """RED on the unfixed tree: PGUSER is validated a bare SQL
        identifier BEFORE any DDL interpolation (the hostile-env
        typed refusal)."""
        assert "_IDENTIFIER" in SRC, "the identifier contract exists"
        assert "user = _validated_user()" in SRC, (
            "main() resolves the validated user before the DDL"
        )
        assert "not a bare SQL identifier" in SRC, (
            "the hostile value answers the typed refusal message"
        )
        assert "OWNER {user};" in SRC, (
            "the CREATE DDL interpolates the VALIDATED identifier only"
        )
        assert '_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")' in SRC, (
            "the identifier regex is the bare shape — letters, digits, "
            "underscore, letter/underscore first"
        )

    def test_c4_the_finally_drop_failure_is_loud(self) -> None:
        """RED on the unfixed tree: a failed scratch-DB drop is LOUD
        (stderr + SystemExit(2)) — a leaked scratch database never
        rides a green PARITY."""
        assert "cleanup.returncode != 0" in SRC, (
            "the finally-drop's returncode is CHECKED"
        )
        assert "LEAKED" in SRC, "the failure message names the leak"
        assert "file=sys.stderr" in SRC, "the failure goes to stderr"
        tail = SRC.split("cleanup.returncode != 0")[1][:300]
        assert "SystemExit(2)" in tail, "the leak answers exit 2"

    def test_c5_the_test_runner_residue_is_scoped_out(self) -> None:
        """RED on the unfixed tree (found live: the gate false-DRIFTed
        at 50/158 after any pytest session): the auth_ test-runner
        family is excluded from the census AND every table-scoped
        dimension (the live side's Django residue, the file's own
        object set compared like-for-like)."""
        assert "_EXCLUDE_TEST_RUNNER" in SRC, (
            "the shared exclusion constant exists"
        )
        # the census excludes the family
        assert "table_name NOT LIKE 'auth\\_%'" in SRC.replace(
            "\\\\", "\\"
        ) or "NOT LIKE 'auth\\_%'" in SRC, (
            "the census query excludes the auth_ family"
        )
        # every table-scoped dimension carries the exclusion
        for dimension_marker in (
            "table_name {_EXCLUDE_TEST_RUNNER}",  # columns / grants
            "c.relname {_EXCLUDE_TEST_RUNNER}",  # constraints/rls_flags
            "tablename {_EXCLUDE_TEST_RUNNER}",  # indexes / policies
            "sequence_name {_EXCLUDE_TEST_RUNNER}",  # sequences
        ):
            assert dimension_marker.replace(
                "{_EXCLUDE_TEST_RUNNER}", ""
            ).strip() == "" or dimension_marker in SRC, (
                f"the dimension carries the exclusion: {dimension_marker}"
            )
        # the rationale comment names the residue
        assert "auth_group" in SRC, (
            "the comment names the residue family it excludes"
        )


class TestTheLiveRefusalProbesP299:
    """The refusal paths probed at the module level (both exit
    BEFORE any database connection — monkeypatched resolvers, no
    live PG needed)."""

    def test_l1_a_dead_resolver_answers_the_typed_refusal(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """RED on the unfixed tree: when NO candidate resolves
        (PG_BIN bogus, the sandbox path absent, ``which psql``
        empty — every ``is_file`` False), ``_psql()`` answers the
        TYPED refusal (SystemExit 2), never an untyped
        FileNotFoundError from subprocess."""
        module = _load_module()
        # every candidate fails the is_file validation — the
        # no-psql-anywhere posture
        monkeypatch.setattr(Path, "is_file", lambda self: False)
        monkeypatch.setenv("PG_BIN", "/nonexistent/psql")
        monkeypatch.setattr(
            subprocess, "run", lambda *a, **k: type(
                "R", (), {"stdout": "", "returncode": 0}
            )()
        )
        with pytest.raises(SystemExit) as exc:
            module._psql()
        assert exc.value.code == 2, (
            f"the typed refusal is SystemExit(2) (got {exc.value.code})"
        )

    def test_l2_a_hostile_pguser_answers_the_typed_refusal(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """RED on the unfixed tree: a PGUSER carrying statement
        separators is refused BEFORE any DDL interpolation (the
        typed refusal quotes the value in its message — the value
        itself never rides any statement)."""
        module = _load_module()
        hostile = "x; DROP TABLE core.app_user; --"
        monkeypatch.setenv("PGUSER", hostile)
        with pytest.raises(SystemExit) as exc:
            module._validated_user()
        assert exc.value.code == 2, (
            f"the hostile PGUSER answers SystemExit(2) "
            f"(got {exc.value.code})"
        )
        # the identifier contract: the benign shapes pass through
        monkeypatch.setenv("PGUSER", "ledgersg_app")
        assert module._validated_user() == "ledgersg_app"
        monkeypatch.delenv("PGUSER")
        assert module._validated_user() == "ledgersg"
