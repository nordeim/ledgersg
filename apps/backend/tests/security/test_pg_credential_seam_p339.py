"""P339/A1 — the owner-credential seam (the invocation-environment class).

The complete baseline on a sandbox built EXACTLY per the dev-sandbox
skill's §3 (``ledgersg`` / ``ledgersg_secret_to_change``) measured
**20 failed, 5968 passed** — every red row the same class: the
documented pytest recipe exports ``PGPASSWORD=CHANGE_ME_IN_PRODUCTION``
(the ``ledgersg_app`` role's password), while nine test families and
the rung stamper/applier scripts use that variable as the ``ledgersg``
role's password for ``psql -U ledgersg``. On the P336–P338 sandboxes
the rows were green, which means those sandboxes' ``ledgersg`` role
carried the app-role password (an undocumented drift the suite could
not see). The P62/P215 doctrine closes the class: the owner credential
a test hands to a subprocess is the credential the SUITE ITSELF
connects with — ``settings.DATABASES["default"]`` (which honours
``DB_PASSWORD`` in the environment, the CI contract) — never whatever
the shell happened to export under ``PGPASSWORD``.

This file pins three things:

- the seam helper answers the suite's own credential;
- NO test module reads the owner credential from ``os.environ`` (an
  AST walk — the literal pass-through shapes that produced the 20);
- the live proof: a real drill gate stays green with a DELIBERATELY
  WRONG ``PGPASSWORD`` exported in its environment.
"""

from __future__ import annotations

import ast
import os
import subprocess
import sys
from pathlib import Path

import pytest
from django.conf import settings

import tests._pg_seams as _pg_seams

TESTS_ROOT = Path(__file__).resolve().parents[1]


class TestTheSeamAnswersTheSuiteCredential:
    def test_a1_the_password_is_the_suite_s_own(self) -> None:
        """The helper is a view of ``settings.DATABASES`` — the same
        source pytest-django connects with (the P62 doctrine)."""
        assert _pg_seams.owner_password() == settings.DATABASES["default"]["PASSWORD"]

    def test_a2_the_user_is_the_suite_s_own(self) -> None:
        assert _pg_seams.owner_user() == settings.DATABASES["default"]["USER"]

    def test_a3_owner_env_overrides_whatever_the_shell_exported(self) -> None:
        """The env the seam hands a subprocess carries the suite's
        credential regardless of the inherited ``PGPASSWORD``."""
        saved = os.environ.get("PGPASSWORD")
        os.environ["PGPASSWORD"] = "definitely-not-the-owner-password"
        try:
            env = _pg_seams.owner_env()
        finally:
            if saved is None:
                os.environ.pop("PGPASSWORD", None)
            else:
                os.environ["PGPASSWORD"] = saved
        assert env["PGPASSWORD"] == settings.DATABASES["default"]["PASSWORD"]


def _reads_owner_password_from_environ(tree: ast.AST) -> list[int]:
    """Every READ of the ``PGPASSWORD`` key — ``x["PGPASSWORD"]`` in a
    Load context and ``x.get("PGPASSWORD", …)`` on ANY receiver — the
    two literal shapes the baseline's 20 rows rode (a direct
    ``os.environ[...]`` read, and the ``env = dict(os.environ)`` copy
    then ``env.get(...)`` shape p294 carried). Writes (assignment
    targets) and explicit dict literals ``{"PGPASSWORD": "x"}`` are
    fixture values, not reads of the shell's credential."""
    lines: list[int] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Subscript, ast.Call)):
            continue  # only these two shapes carry the key; both have lineno
        is_subscript_read = (
            isinstance(node, ast.Subscript)
            and isinstance(node.ctx, ast.Load)
            and isinstance(node.slice, ast.Constant)
            and node.slice.value == "PGPASSWORD"
        )
        is_get_call = (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get"
            and bool(node.args)
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value == "PGPASSWORD"
        )
        if is_subscript_read or is_get_call:
            lines.append(node.lineno)
    return lines


class TestNoTestReadsTheOwnerCredentialFromTheEnvironment:
    def test_b1_the_walk_over_the_whole_tests_tree(self) -> None:
        """RED on the P338 tree: seven sites (p285 ``_db_password``,
        p286, p287, p295 ×2, and the three skipif-gated drill files
        p330/p332/p334) read ``PGPASSWORD`` from ``os.environ``."""
        offenders: dict[str, list[int]] = {}
        for path in sorted(TESTS_ROOT.rglob("*.py")):
            if path.name == Path(__file__).name:
                continue  # this pin's own override proof (a3) writes the key
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            found = _reads_owner_password_from_environ(tree)
            if found:
                offenders[str(path.relative_to(TESTS_ROOT))] = found
        assert offenders == {}, (
            "a test reads the owner credential from os.environ — use "
            f"_pg_seams.owner_env()/owner_password(): {offenders}"
        )

    def test_b2_the_walk_sees_both_shapes(self) -> None:
        """The walk's own controls (the P67 self-test shape): both
        literal shapes are flagged, a settings-derived read is not."""
        red = ast.parse(
            "import os\n"
            "a = os.environ['PGPASSWORD']\n"
            "b = os.environ.get('PGPASSWORD', 'x')\n"
        )
        green = ast.parse(
            "import os\n"
            "from django.conf import settings\n"
            "a = settings.DATABASES['default']['PASSWORD']\n"
            "b = os.environ.get('DB_PASSWORD')\n"
        )
        env_copy = ast.parse(
            "import os\nenv = dict(os.environ)\nc = env.get('PGPASSWORD', 'x')\n"
            "env['PGPASSWORD'] = 'fixture'\nd = {'PGPASSWORD': 'x'}\n"
        )
        assert _reads_owner_password_from_environ(red) == [2, 3]
        assert _reads_owner_password_from_environ(env_copy) == [3]
        assert _reads_owner_password_from_environ(green) == []


class TestTheLiveProof:
    def test_c1_a_drill_gate_stays_green_under_a_wrong_exported_password(
        self,
    ) -> None:
        """The strongest proof: the real reload-guard drill, run in a
        child pytest whose environment exports a WRONG owner password,
        passes — the credential the drill hands psql is the suite's,
        not the shell's. (RED on the P338 tree: ``password
        authentication failed for user "ledgersg"``.)"""
        target = (
            "tests/security/test_schema_reload_guard_p332.py::TestTheGuardLive"
        )
        env = dict(os.environ, PGPASSWORD="definitely-not-the-owner-password")
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                "-p",
                "no:cacheprovider",
                "--no-header",
                "-rf",
                target,
            ],
            cwd=str(TESTS_ROOT.parent),
            env=env,
            capture_output=True,
            text=True,
            timeout=600,
        )
        assert proc.returncode == 0, (
            f"a drill gate depends on the exported PGPASSWORD:\n{proc.stdout[-1200:]}"
        )
        assert "skipped" not in proc.stdout.splitlines()[-1], (
            "the drill must RUN under a wrong exported password, not skip"
        )


@pytest.mark.parametrize(
    ("shape", "expected"),
    [
        ("os.environ['PGPASSWORD']", True),
        ("os.environ.get('PGPASSWORD')", True),
        ("os.environ.get('DB_PASSWORD')", False),
    ],
)
def test_d_the_shapes_parametrised(shape: str, expected: bool) -> None:
    tree = ast.parse(f"import os\nx = {shape}\n")
    assert bool(_reads_owner_password_from_environ(tree)) is expected


def _reads_pg_bin_from_environ(tree: ast.AST) -> list[int]:
    """``os.environ.get("PG_BIN", …)`` — a bare read that assumes the
    BINARY convention; the documented recipe (and the skill's §3d)
    exports the DIRECTORY, which a bare read then executes."""
    lines: list[int] = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get"
            and isinstance(node.func.value, ast.Attribute)
            and node.func.value.attr == "environ"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value == "PG_BIN"
        ):
            lines.append(node.lineno)
    return lines


class TestNoTestReadsPgBinFromTheEnvironment:
    """The sibling shape (the same baseline class, 3 more of the 20):
    p295 f1b/f1c and p306 t7 read ``PG_BIN`` bare and executed the
    recipe's DIRECTORY (``PermissionError``). They now ride the
    dual-tolerant seam (``_pg_seams.psql_binary`` / ``require_psql``)."""

    def test_e1_the_walk_over_the_whole_tests_tree(self) -> None:
        offenders: dict[str, list[int]] = {}
        for path in sorted(TESTS_ROOT.rglob("*.py")):
            if path.name.startswith("_pg_seams") or path.name == Path(__file__).name:
                continue  # the seam IS the sanctioned reader; this pin's e2 proves it
            found = _reads_pg_bin_from_environ(
                ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            )
            if found:
                offenders[str(path.relative_to(TESTS_ROOT))] = found
        assert offenders == {}, (
            "a test reads PG_BIN bare — ride _pg_seams.psql_binary() / "
            f"require_psql(): {offenders}"
        )

    def test_e2_the_seam_is_dual_tolerant(self, tmp_path: Path) -> None:
        """A DIRECTORY export resolves to its psql child; a FILE export
        passes verbatim (the P295/L-1b contract the seam documents)."""
        saved_bin, saved_psql = os.environ.get("PG_BIN"), os.environ.get("PGBIN_PSQL")
        os.environ.pop("PGBIN_PSQL", None)
        try:
            os.environ["PG_BIN"] = str(tmp_path)
            assert _pg_seams.psql_binary("fallback") == str(tmp_path / "psql")
            os.environ["PG_BIN"] = str(tmp_path / "psql")
            assert _pg_seams.psql_binary("fallback") == str(tmp_path / "psql")
        finally:
            os.environ.pop("PGBIN_PSQL", None)
            if saved_psl := saved_psql:
                os.environ["PGBIN_PSQL"] = saved_psl
            if saved_bin is None:
                os.environ.pop("PG_BIN", None)
            else:
                os.environ["PG_BIN"] = saved_bin

    def test_e3_the_live_proof_under_the_recipe_s_directory_export(self) -> None:
        """The real pre-flight wrapper row, run in a child pytest whose
        environment exports PG_BIN as the recipe's DIRECTORY, passes.
        (RED on the P338 tree: ``PermissionError: … /17/bin``.)"""
        target = (
            "tests/security/test_apply_family_alignment_p295.py::"
            "TestTheSharedGateModule::test_f1b_the_wrapper_answers_the_all_ahead_exit_3"
        )
        env = dict(os.environ, PG_BIN=str(Path(_pg_seams.SANDBOX_PGBIN_DEFAULT)))
        proc = subprocess.run(
            [
                sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                "--no-header", "-rf", target,
            ],
            cwd=str(TESTS_ROOT.parent),
            env=env,
            capture_output=True,
            text=True,
            timeout=600,
        )
        assert proc.returncode == 0, (
            f"a pre-flight row depends on PG_BIN naming the BINARY:\n{proc.stdout[-1200:]}"
        )
