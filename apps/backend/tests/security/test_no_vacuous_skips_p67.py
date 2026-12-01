"""P67/SEC — the no-vacuous-skips standing gate.

The P67 finding (proven live): the suite's LAST remaining skip — the
registered H-08 deferral — was a VACUOUS test: a function whose entire
body was a docstring plus a single unconditional ``pytest.skip(...)``
call. Zero assertions, zero conditionals — even with the skip removed,
nothing would have been tested. The premise of the deferral ("send
invoicenow returns fabricated success until wired to TransmissionService")
had been false since P5/C-2 wired the real transmission pipeline the same
day the deferral was registered; the test simply never followed.

The P66 gate (``test_no_dead_skips_p66.py``) bans the unconditional
``@pytest.mark.skip`` DECORATOR and tolerates the runtime
``pytest.skip(...)`` shape — but nothing in that walk distinguishes a
LEGITIMATE conditional runtime skip (the p16 data-dependent shape: an
``if`` guard, assertions after it) from a test whose body is ONLY the
skip. This gate pins that distinction: a test that can never assert
anything is dead weight whether or not it carries a "reason".

The sanctioned shapes stay available: ``pytest.mark.skipif`` (the
conditional decorator), and the runtime ``pytest.skip(...)`` called
inside a conditional or in a body that also carries assertions (the
data-dependent and registered-deferral shapes).

RED on the base tree: 1 finding (tests/integration/test_invoice_
operations.py — ``test_invoicenow_queuing``). GREEN: 0.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

# The tests tree root (this file lives two levels below it).
TESTS_ROOT = Path(__file__).resolve().parents[1]


def _vacuous_skip_bodies(tree: ast.AST) -> list[int]:
    """Return source lines of test functions whose body is a docstring
    plus a sole unconditional ``pytest.skip(...)`` call — a test that
    cannot assert anything (dead weight presenting as coverage).
    """
    findings: list[int] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if not node.name.startswith("test"):
            continue
        body = list(node.body)
        # strip a leading docstring (a bare string constant expression)
        if (
            body
            and isinstance(body[0], ast.Expr)
            and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)
        ):
            body = body[1:]
        if len(body) != 1 or not isinstance(body[0], ast.Expr):
            continue
        call = body[0].value
        if not isinstance(call, ast.Call):
            continue
        func = call.func
        # Match pytest.skip / skip — the dotted-name walk tolerates both
        # the module-qualified call and the directly-imported name.
        parts: list[str] = []
        cursor = func
        while isinstance(cursor, ast.Attribute):
            parts.append(cursor.attr)
            cursor = cursor.value
        if isinstance(cursor, ast.Name):
            parts.append(cursor.id)
        parts.reverse()
        name = ".".join(parts)
        if name.endswith(("pytest.skip", "skip")):
            findings.append(node.lineno)
    return findings


def test_no_vacuous_skips_in_the_tests_tree() -> None:
    """No test function may be a docstring + a sole pytest.skip call."""
    offenders: list[str] = []
    for module_path in sorted(TESTS_ROOT.rglob("*.py")):
        source = module_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(module_path))
        for lineno in _vacuous_skip_bodies(tree):
            offenders.append(f"{module_path.relative_to(TESTS_ROOT)}:{lineno}")
    assert not offenders, (
        "Vacuous skip-only test bodies found (tests that can never "
        "assert anything, presenting as coverage): "
        f"{offenders}. Write the body to its documented contract, or "
        "make the skip conditional on a live condition."
    )


@pytest.mark.parametrize(
    "sanctioned_shape",
    [
        # skipif — the conditional decorator (the P66-sanctioned shape)
        "import pytest\n@pytest.mark.skipif(not redis_up(), reason='x')\ndef test_a(): pass\n",
        # a conditional runtime skip with assertions after the guard
        # (the p16 data-dependent shape)
        (
            "def test_b():\n"
            "    import pytest\n"
            "    if org_row is None:\n"
            "        pytest.skip('no fixture data')\n"
            "    assert updated.description == 'org-owned edit'\n"
        ),
        # an unconditional runtime skip in a body that ALSO carries
        # assertions before it (the registered-deferral-with-contract
        # shape: the setup ran, the contract was partially pinned)
        (
            "def test_c():\n"
            "    import pytest\n"
            "    assert endpoint_exists()\n"
            "    pytest.skip('registered deferral')\n"
        ),
        # a plain test with assertions — never a candidate
        "def test_d():\n    assert 1 + 1 == 2\n",
    ],
)
def test_the_gate_tolerates_the_sanctioned_shapes(sanctioned_shape: str) -> None:
    """skipif / conditional+asserting bodies must never be flagged."""
    tree = ast.parse(sanctioned_shape)
    assert _vacuous_skip_bodies(tree) == []


def test_the_gate_flags_the_vacuous_shape() -> None:
    """The docstring + sole unconditional skip is exactly what the gate
    exists to catch — the H-08 shape (the import lives at module level;
    the FUNCTION body is the docstring plus the skip call alone)."""
    source = (
        "import pytest\n"
        "def test_e():\n"
        "    '''Deferred: the feature is a stub.'''\n"
        "    pytest.skip('H-08 deferred')\n"
    )
    tree = ast.parse(source)
    # The finding records the function's def line (line 2 here).
    assert _vacuous_skip_bodies(tree) == [2]
