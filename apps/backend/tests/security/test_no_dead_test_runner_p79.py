"""P79/SEC — the no-dead-test-runner standing gate (the runner surface).

The P79 finding (proven live by the session's own execution): the
scaffold-era ``common/test_runner.py``'s ``SchemaTestRunner`` — wired by
``TEST_RUNNER`` in ``config/settings/testing.py`` and documented in
AGENTS.md as a working "Alternative" to pytest — had ZERO live consumers
(pytest, the repo's only documented runner, never instantiates it:
``tests/conftest.py``'s session-scoped ``django_db_setup`` fixture is
``pass``) and was BROKEN BY CONSTRUCTION: its ``setup_databases`` created
the schemas and loaded ``database_schema.sql``, THEN called ``super()``,
which tries to re-create the same test database — on a §4-pre-initialised
host that is the ``DuplicateDatabase`` destroy prompt (``EOFError`` under
CI / no stdin), and a "yes" at the prompt DROPS the pre-initialised
database and re-creates it EMPTY after the runner's own load (the load
then the drop — the ordering wrong by construction). The executed RED:
``DJANGO_SETTINGS_MODULE=config.settings.testing python manage.py test
tests.security.test_rls_transaction_isolation`` exits 1 on the prompt.

The P71 dead-code class (scaffold-era pretense that PRESENTS as schema
behavior while the real mechanism lives elsewhere — there it was the
migrations machinery, here the runner), missed by the P71 sweep. This
gate pins the closure: a LOCAL module may not subclass Django's test
runners, and no settings module may assign ``TEST_RUNNER`` — the
single-runner posture (pytest + the §4-pre-initialised DB) cannot
silently regress.

(The register's exact items are listed — by name, with the deletion
evidence — in ``docs/REMEDIATION_PLAN_2026-12-02_P79.md`` §1 and the
P79 report; the RED is re-derivable from the git history: the gate's
own walk against the pre-deletion tree flags both items.)
"""

from __future__ import annotations

import ast
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[2]

# The Django test-runner base classes (django.test.runner and the
# django.test.utils legacy alias surface) — the subclass seam this gate
# closes. Kept as names, not imports: the bases are the contract.
RUNNER_BASE_NAMES = {
    "DiscoverRunner",
    "RemoteTestRunner",
    "BaseTestRunner",
    "CachingTestRunner",
}

# The settings modules under audit (the whole tier, not just testing.py).
SETTINGS_GLOB = "config/settings/*.py"

# The P71 walk's exclusion shape: not source.
SKIP_DIR_TOKENS = (".venv", "__pycache__", "node_modules", ".git")


def _local_python_files() -> list[Path]:
    """Every LOCAL .py file under the backend tree (no third-party)."""
    out: list[Path] = []
    for path in BACKEND_ROOT.rglob("*.py"):
        if any(token in path.parts for token in SKIP_DIR_TOKENS):
            continue
        out.append(path)
    return out


def _runner_subclasses(files: list[Path]) -> list[str]:
    """AST walk: every class whose BASES include a Django runner name."""
    findings: list[str] = []
    for path in files:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:  # pragma: no cover — a broken file fails elsewhere
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.ClassDef):
                continue
            for base in node.bases:
                name = getattr(base, "id", None) or getattr(base, "attr", None)
                if name in RUNNER_BASE_NAMES:
                    findings.append(f"{path.relative_to(BACKEND_ROOT)}:{node.lineno} "
                                    f"class {node.name}({name})")
    return findings


def _test_runner_assignments() -> list[str]:
    """Every settings module that assigns TEST_RUNNER."""
    findings: list[str] = []
    for path in sorted((BACKEND_ROOT / "config" / "settings").glob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:  # pragma: no cover
            continue
        for node in ast.walk(tree):
            if (isinstance(node, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == "TEST_RUNNER"
                            for t in node.targets)):
                findings.append(f"{path.relative_to(BACKEND_ROOT)}:{node.lineno} "
                                "TEST_RUNNER assignment")
    return findings


def test_no_local_module_subclasses_a_django_test_runner() -> None:
    """The dead-runner class stays deleted (the P79 closure).

    A LOCAL module subclassing DiscoverRunner/RemoteTestRunner/&c is the
    scaffold-era second-runner pattern: pytest is the repo's single
    documented runner (DEPLOYMENT §7), and every historical instance of
    this shape was dead-by-construction (the pre-P79 SchemaTestRunner's
    load-then-recreate ordering could never run a real DB test).
    """
    findings = _runner_subclasses(_local_python_files())
    assert not findings, (
        "P79 regression — a LOCAL module subclasses a Django test runner "
        "(the dead-runner class; pytest is the repo's single runner): "
        + "; ".join(findings)
    )


def test_no_settings_module_assigns_test_runner() -> None:
    """The TEST_RUNNER wiring stays deleted with the runner itself.

    The key is the settings half of the pattern: assigning it re-registers
    a custom runner for `manage.py test` (a path DEPLOYMENT §7 already
    disclaims) while pytest — the real runner — never reads it.
    """
    findings = _test_runner_assignments()
    assert not findings, (
        "P79 regression — a settings module assigns TEST_RUNNER (the "
        "dead-runner wiring; `manage.py test` is not this repo's runner): "
        + "; ".join(findings)
    )
