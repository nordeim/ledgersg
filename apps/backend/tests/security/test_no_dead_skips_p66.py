"""P66/SEC — the no-dead-skips standing gate.

The P66 finding (proven live): four tests carried hard
``@pytest.mark.skip(reason=...)`` markers and NEVER executed anywhere —
three rate-limit security tests (Redis was UP and is the testing cache
backend itself) and one stale-skipped contract test (its documented
dependency had been retired in P0/A-3). Two of the three were
never-runnable as written (a nonexistent fixture, a nonexistent URL, a
pre-constraint-era payload, and the DRF import-time class-attribute
binding that ``override_settings(REST_FRAMEWORK=...)`` cannot rebind).

A hard skip presents as coverage while pinning nothing. This gate pins
the CLASS: no test in this tree may carry an unconditional
``pytest.mark.skip`` again. The sanctioned shapes stay available:
``pytest.mark.skipif`` (the conditional, e.g. the Redis-reachability
probe) and the runtime ``pytest.skip(...)`` call with a reason (the
data-dependent and the registered-deferral shapes).

RED on the base tree: 4 findings (tests/security/test_rate_limiting.py
lines 208, 230, 255 + tests/test_api_contract_standardization.py line
44). GREEN: 0.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

# The tests tree root (this file lives two levels below it).
TESTS_ROOT = Path(__file__).resolve().parents[1]


def _hard_skip_decorators(tree: ast.AST, module: Path) -> list[int]:
    """Return source lines of unconditional pytest.mark.skip decorators."""
    findings: list[int] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for deco in node.decorator_list:
            if not isinstance(deco, ast.Call):
                continue
            func = deco.func
            # Match pytest.mark.skip / mark.skip — the dotted-name walk
            # tolerates both the aliased import and the bare form.
            parts: list[str] = []
            cursor = func
            while isinstance(cursor, ast.Attribute):
                parts.append(cursor.attr)
                cursor = cursor.value
            if isinstance(cursor, ast.Name):
                parts.append(cursor.id)
            parts.reverse()
            name = ".".join(parts)
            if name.endswith(("pytest.mark.skip", "mark.skip")):
                findings.append(node.lineno)
    return findings


def test_no_unconditional_skips_in_the_tests_tree() -> None:
    """No hard @pytest.mark.skip may live anywhere under tests/."""
    offenders: list[str] = []
    for module_path in sorted(TESTS_ROOT.rglob("*.py")):
        source = module_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(module_path))
        for lineno in _hard_skip_decorators(tree, module_path):
            offenders.append(f"{module_path.relative_to(TESTS_ROOT)}:{lineno}")
    assert not offenders, (
        "Unconditional @pytest.mark.skip found (dead tests present as "
        f"coverage but never execute): {offenders}. Convert to "
        "pytest.mark.skipif (the conditional shape) or a runtime "
        "pytest.skip(...) with a reason."
    )


@pytest.mark.parametrize(
    "sanctioned_shape",
    [
        "import pytest\n@pytest.mark.skipif(not redis_up(), reason='x')\ndef test_a(): pass\n",
        (
            "import pytest\n@pytest.mark.skipif(WIN, reason='x')\n"
            "class TestB:\n    def test_b(self): pass\n"
        ),
        "def test_c():\n    import pytest\n    pytest.skip('no fixture data')\n",
        "import pytest\n@pytest.mark.parametrize('x', [1])\ndef test_d(x): pass\n",
    ],
)
def test_the_gate_tolerates_the_sanctioned_shapes(sanctioned_shape: str) -> None:
    """skipif / runtime skip / parametrize must never be flagged."""
    tree = ast.parse(sanctioned_shape)
    assert _hard_skip_decorators(tree, Path("probe.py")) == []


def test_the_gate_flags_the_dead_shape() -> None:
    """The unconditional marker is exactly what the gate exists to catch."""
    source = "import pytest\n@pytest.mark.skip(reason='x')\ndef test_e(): pass\n"
    tree = ast.parse(source)
    # The finding records the decorated function's line (line 3 here).
    assert _hard_skip_decorators(tree, Path("probe.py")) == [3]
