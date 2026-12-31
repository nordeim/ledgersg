"""P159 / audit 1's L-10 — the ATOMIC_REQUESTS typed-error commit rule.

The audit's finding (verified at source): ``ATOMIC_REQUESTS=True``
(config/settings/base.py:173) opens ONE transaction per request; the custom
exception handler (common/exceptions.py) returns a NORMAL ``Response`` for
every handled ``LedgerSGException`` — DRF's ``set_rollback()`` never fires on
the typed refusals, so the request transaction COMMITS on every typed domain
error. That is INTENTIONAL for the lockout counters (the failed-attempt
stamp must survive the 401), but a service that WRITES and then raises a
typed refusal OUTSIDE its own ``transaction.atomic()`` leaves the caller's
partial state committed behind the refusal.

The audit's own fix text is the spec: "Document the rule in the
service-layer guidelines; lint for writes preceding raises outside
``atomic()``."

This suite pins BOTH halves:

1. THE RULE IS DOCUMENTED — the service-layer guidelines (AGENTS.md §2,
   the PAD) carry the commit rule, and DEPLOYMENT.md §12.7's classification
   table (the P132 precedent surface) carries the commit-rule row.

2. THE LINT GATE — ``scripts/atomic_error_lint_p159.py`` walks every
   service function in ``apps/*/services/``, finds every ``raise`` of a
   ``LedgerSGException`` subclass, and flags a DB-write call executed at
   the SAME ``atomic()`` depth before the raise without the
   ``# atomic-commit-intent:`` marker (the documented escape hatch for the
   intentional commits the rule exists FOR — the lockout counters).
   The gate proves itself: a synthetic violation FAILS the walk; the live
   tree passes.

3. THE ASSIGNED WRITE SHAPES (P336/D2, LINT-01) — ``_is_write_call`` used
   to accept a bare expression statement ONLY (``row.save()``), so a write
   bound to a name — ``row = Model.objects.create(...)``, the tuple-target
   ``obj, _ = Model.objects.get_or_create(...)``, the annotated
   ``row: Invoice = Model.objects.create(...)`` and the walrus
   ``if (row := Model.objects.create(...)):`` — bypassed the rule
   completely: a service wrote, then raised a typed refusal, and the
   caller's partial state committed behind the refusal with the gate
   silent. The shape itself is now pinned (the three assigned shapes +
   the walrus are findings at depth 0; never inside their own
   ``transaction.atomic()``; the intent marker covers them like any
   other write).

4. THE RETURNED AND COMPREHENDED WRITE SHAPES (P338/C3, the P337
   audit's probe) — the walk equally missed ``return
   Model.objects.create(...)`` (a Return whose VALUE is the write call)
   and writes inside comprehensions (``[X.objects.create(...) for _ in
   y]`` — the statement's value is a ListComp, not a Call). Both are
   findings at depth 0 under the same WRITE_METHODS set, never findings
   inside their own ``transaction.atomic()``.
"""
from __future__ import annotations

import ast
import importlib.util
from pathlib import Path
from typing import Any

import pytest

REPO = Path(__file__).resolve().parents[4]
AGENTS = REPO / "AGENTS.md"
PAD = REPO / "Project_Architecture_Document.md"
DEPLOYMENT = REPO / "docs" / "DEPLOYMENT.md"
LINT_SCRIPT = REPO / "scripts" / "atomic_error_lint_p159.py"


# ---------------------------------------------------------------------------
# 1. the rule is documented (the guidelines half)
# ---------------------------------------------------------------------------


class TestTheRuleIsDocumented:
    def test_the_pad_service_layer_section_carries_the_commit_rule(self) -> None:
        """AGENTS.md §2 (Service Layer Supremacy) — the service pattern row
        names the ATOMIC_REQUESTS commit rule and the atomic() obligation."""
        text = AGENTS.read_text()
        section = text.split("### 2. Service Layer Supremacy", 1)[1]
        section = section.split("### 3.", 1)[0]
        assert "ATOMIC_REQUESTS" in section, (
            "the PAD's Service Layer Supremacy section must document the "
            "ATOMIC_REQUESTS typed-error commit rule (audit 1's L-10): a "
            "handled LedgerSGException COMMITS the request transaction, so "
            "a write-then-raise pair must sit inside its own "
            "transaction.atomic()"
        )
        assert "transaction.atomic()" in section, (
            "the rule's remedy (the service wraps the write+raise pair in "
            "its own transaction.atomic()) must be stated in the guideline"
        )
        assert "lockout" in section, (
            "the documented exception class (the lockout counters — the "
            "intentional commits the rule exists FOR) must be named"
        )

    def test_the_second_pad_copy_carries_the_same_rule(self) -> None:
        """Project_Architecture_Document.md is the second copy of the PAD —
        the two-file doctrine (the I-01 lesson: one-file-only patches are
        exactly how the drift class starts)."""
        text = PAD.read_text()
        section = text.split("### 2. Service Layer Supremacy", 1)[1]
        section = section.split("### 3.", 1)[0]
        assert "ATOMIC_REQUESTS" in section

    def test_the_deployment_classification_table_carries_the_row(self) -> None:
        """DEPLOYMENT.md §12.7 — the audit emit classification table gains
        the commit-rule row (the register's own precedent surface)."""
        text = DEPLOYMENT.read_text()
        assert "ATOMIC_REQUESTS" in text, (
            "docs/DEPLOYMENT.md must document the ATOMIC_REQUESTS "
            "typed-error commit rule (audit 1's L-10 names §12.7-class "
            "surfaces as the precedent)"
        )
        # the rule must sit in the §12.7 region (the classification table)
        region = text.split("### 12.7", 1)[1].split("### 12.8", 1)[0]
        assert "commit" in region and "typed" in region.lower(), (
            "the §12.7 row must state the commit semantics: the typed "
            "refusals commit the request transaction"
        )


# ---------------------------------------------------------------------------
# 2. the lint gate (the regression half)
# ---------------------------------------------------------------------------


class TestTheLintGateExists:
    def test_the_script_exists(self) -> None:
        assert LINT_SCRIPT.exists(), (
            "scripts/atomic_error_lint_p159.py must exist — the L-10 lint "
            "(writes preceding raises outside atomic()) is the audit's own "
            "named fix"
        )

    def test_the_live_tree_is_clean(self) -> None:
        """The real gate: the walk over apps/*/services/ finds ZERO
        violations (the tree's write-then-raise sites all sit inside their
        own atomic() blocks or carry the intent marker)."""
        import subprocess
        import sys

        proc = subprocess.run(
            [sys.executable, str(LINT_SCRIPT), "--check"],
            capture_output=True,
            text=True,
            cwd=REPO,
        )
        assert proc.returncode == 0, (
            "the atomic-error lint must pass on the live tree — violations:\n"
            f"{proc.stdout[-3000:]}"
        )

    def test_a_synthetic_violation_fails_the_walk(self, tmp_path: Path) -> None:
        """The gate proves itself RED: a service function that writes then
        raises outside atomic() is flagged (the lint must be able to fail,
        or it gates nothing)."""
        import subprocess
        import sys

        bad = tmp_path / "test_service.py"
        bad.write_text(
            "from common.exceptions import ValidationError\n"
            "\n"
            "\n"
            "def suspicious(db_write, row):\n"
            "    row.save()\n"
            "    raise ValidationError('typed refusal', code='x')\n"
        )
        proc = subprocess.run(
            [sys.executable, str(LINT_SCRIPT), "--check", str(bad)],
            capture_output=True,
            text=True,
            cwd=REPO,
        )
        assert proc.returncode != 0, (
            "the synthetic write-then-raise-outside-atomic() fixture must "
            "FAIL the lint — a gate that cannot fail gates nothing:\n"
            f"{proc.stdout}"
        )
        assert "suspicious" in proc.stdout, (
            "the violation report must name the offending function"
        )

    def test_the_marker_is_the_escape_hatch(self, tmp_path: Path) -> None:
        """The documented escape hatch: the inline ``# atomic-commit-intent:``
        marker marks the intentional commits (the lockout-counter class the
        audit names) and the walk passes them."""
        import subprocess
        import sys

        marked = tmp_path / "intent_service.py"
        marked.write_text(
            "from common.exceptions import ValidationError\n"
            "\n"
            "\n"
            "def intentional(db_write, row):\n"
            "    row.save()  # atomic-commit-intent: the lockout stamp survives the 401\n"
            "    raise ValidationError('locked out', code='x')\n"
        )
        proc = subprocess.run(
            [sys.executable, str(LINT_SCRIPT), "--check", str(marked)],
            capture_output=True,
            text=True,
            cwd=REPO,
        )
        assert proc.returncode == 0, (
            "the # atomic-commit-intent: marker is the documented escape "
            "hatch for the intentional commits — the walk must pass it:\n"
            f"{proc.stdout}"
        )

    def test_the_wrapped_shape_never_trips(self, tmp_path: Path) -> None:
        """The doctrine's own remedy: the write+raise pair inside its own
        transaction.atomic() is the CORRECT shape — never a finding."""
        import subprocess
        import sys

        good = tmp_path / "wrapped_service.py"
        good.write_text(
            "from django.db import transaction\n"
            "from common.exceptions import ValidationError\n"
            "\n"
            "\n"
            "def correct(row):\n"
            "    with transaction.atomic():\n"
            "        row.save()\n"
            "        raise ValidationError('rolled back with the write', code='x')\n"
        )
        proc = subprocess.run(
            [sys.executable, str(LINT_SCRIPT), "--check", str(good)],
            capture_output=True,
            text=True,
            cwd=REPO,
        )
        assert proc.returncode == 0, (
            "the wrapped write+raise pair is the doctrine's own remedy — "
            "never a finding:\n"
            f"{proc.stdout}"
        )


class TestTheLockoutIntentIsMarked:
    def test_the_auth_lockout_sites_carry_the_marker(self) -> None:
        """The audit's own named intent: the lockout counters in
        auth_service (the failed-attempt stamps that MUST survive the 401)
        carry the intent marker — the marker documents the intentional
        commit at the site the rule exists FOR."""
        source = (REPO / "apps" / "backend" / "apps" / "core" / "services"
                  / "auth_service.py").read_text()
        assert "atomic-commit-intent" in source, (
            "auth_service's lockout writes must carry the "
            "# atomic-commit-intent: marker — the documented exception class "
            "the audit itself names ('intentional for lockout counters')"
        )


# ---------------------------------------------------------------------------
# 3. the assigned write shapes (P336/D2, LINT-01)
# ---------------------------------------------------------------------------


def _load_lint() -> Any:
    """The lint module loaded from its path (the P335 idiom — the script is
    a repo-level tool, never an importable package)."""
    spec = importlib.util.spec_from_file_location("atomic_lint_p159", LINT_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod: Any = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _lint_body(tmp_path: Path, body: str) -> list[str]:
    """Lint a synthetic service module carrying ``body`` as its sole
    function's statements (the typed raise + the Django transaction import
    are in place)."""
    module = tmp_path / "assigned_service.py"
    module.write_text(
        "from django.db import transaction\n"
        "from common.exceptions import ValidationError\n"
        "\n"
        "\n"
        "def service():\n" + body,
        encoding="utf-8",
    )
    findings: list[str] = _load_lint().check_file(module)
    return findings


def _flagged(findings: list[str]) -> bool:
    return any(
        "`service`" in line and "write precedes the typed raise" in line for line in findings
    )


class TestTheAssignedWriteShapesAreWrites:
    """P336/D2: a write bound to a name is a write — the three assigned
    shapes and the walrus are flagged exactly like the bare ``row.save()``
    statement always was."""

    def test_d2a_an_assigned_create_preceding_a_typed_raise_is_a_finding(
        self, tmp_path: Path
    ) -> None:
        """``row = Invoice.objects.create(...)`` then ``raise`` — the
        pre-P336 matcher saw no ``ast.Expr`` and stayed silent."""
        findings = _lint_body(
            tmp_path,
            "    row = Invoice.objects.create(org_id=1)\n"
            "    raise ValidationError('dup', code='x')\n",
        )
        assert _flagged(findings) and ".create()" in " ".join(findings), findings

    def test_d2b_a_tuple_assigned_get_or_create_is_a_finding(self, tmp_path: Path) -> None:
        """``obj, _ = Model.objects.get_or_create(...)`` — the tuple target
        hides the write call one node deeper than the plain Assign."""
        findings = _lint_body(
            tmp_path,
            "    obj, _ = Invoice.objects.get_or_create(org_id=1)\n"
            "    raise ValidationError('dup', code='x')\n",
        )
        assert _flagged(findings) and ".get_or_create()" in " ".join(findings), findings

    def test_d2c_an_annotated_assignment_is_a_finding(self, tmp_path: Path) -> None:
        """``row: Invoice = Invoice.objects.create(...)`` — the
        ``ast.AnnAssign`` shape."""
        findings = _lint_body(
            tmp_path,
            "    row: Invoice = Invoice.objects.create(org_id=1)\n"
            "    raise ValidationError('dup', code='x')\n",
        )
        assert _flagged(findings) and ".create()" in " ".join(findings), findings

    def test_d2d_a_walrus_write_is_a_finding(self, tmp_path: Path) -> None:
        """``if (row := Invoice.objects.create(...)):`` then a raise in the
        arm — the ``ast.NamedExpr`` write lives in the ``if`` test, never
        a statement of its own."""
        findings = _lint_body(
            tmp_path,
            "    if (row := Invoice.objects.create(org_id=1)).pk:\n"
            "        raise ValidationError('dup', code='x')\n",
        )
        assert _flagged(findings) and ".create()" in " ".join(findings), findings

    def test_d2e_an_assigned_update_and_delete_are_findings_too(self, tmp_path: Path) -> None:
        """The same WRITE_METHODS set governs the assigned shapes — an
        assigned ``.update()`` and an assigned ``.save()`` are writes."""
        for call in (
            "n = Invoice.objects.filter(pk=1).update(status='X')",
            "saved = row.save()",
        ):
            findings = _lint_body(
                tmp_path,
                f"    {call}\n    raise ValidationError('dup', code='x')\n",
            )
            assert _flagged(findings), (call, findings)

    def test_d2f_the_assigned_shapes_are_safe_inside_their_own_atomic(
        self, tmp_path: Path
    ) -> None:
        """The doctrine's remedy covers the assigned shapes unchanged: the
        write+raise pair inside its own ``transaction.atomic()`` is never
        a finding."""
        findings = _lint_body(
            tmp_path,
            "    with transaction.atomic():\n"
            "        row = Invoice.objects.create(org_id=1)\n"
            "        obj, _ = Invoice.objects.get_or_create(org_id=1)\n"
            "        raise ValidationError('rolled back with the writes', code='x')\n",
        )
        assert findings == [], findings

    def test_d2g_a_walrus_write_inside_a_nested_atomic_is_not_the_outer_write(
        self, tmp_path: Path
    ) -> None:
        """The depth walk still governs: a walrus write that sits INSIDE a
        deeper ``with transaction.atomic():`` (the statement owning the
        ``with`` is itself at depth 0) must never be read as a depth-0
        write of the outer statement."""
        findings = _lint_body(
            tmp_path,
            "    with transaction.atomic():\n"
            "        if (row := Invoice.objects.create(org_id=1)).pk:\n"
            "            raise ValidationError('inside', code='x')\n"
            "    raise ValidationError('after the inner atomic', code='x')\n",
        )
        assert findings == [], findings

    def test_d2h_the_intent_marker_covers_the_assigned_shapes(self, tmp_path: Path) -> None:
        """The documented escape hatch is shape-agnostic: the marked
        assigned write passes."""
        findings = _lint_body(
            tmp_path,
            "    row = Invoice.objects.create(org_id=1)  "
            "# atomic-commit-intent: the attempt row survives the refusal\n"
            "    raise ValidationError('refused', code='x')\n",
        )
        assert findings == [], findings

    def test_d2i_a_non_write_assignment_is_never_a_finding(self, tmp_path: Path) -> None:
        """A read bound to a name (a queryset, a ``get``) is not a write —
        the extension must not turn every assignment into a finding."""
        findings = _lint_body(
            tmp_path,
            "    rows = Invoice.objects.filter(org_id=1)\n"
            "    row: Invoice = Invoice.objects.get(pk=1)\n"
            "    raise ValidationError('refused', code='x')\n",
        )
        assert findings == [], findings

    @pytest.mark.parametrize(
        ("snippet", "expected"),
        [
            ("row.save()", "save"),
            ("Model.objects.create(org_id=1)", "create"),
            ("row = Model.objects.create(org_id=1)", "create"),
            ("obj, _ = Model.objects.get_or_create(org_id=1)", "get_or_create"),
            ("row: Invoice = Model.objects.create(org_id=1)", "create"),
            ("(row := Model.objects.update(id=1, a=2))", "update"),
            ("return Model.objects.create(org_id=1)", "create"),
            ("row: Invoice", None),
            ("rows = Model.objects.filter(org_id=1)", None),
            ("row = Model(org_id=1)", None),
            ("row.save_fields = 1", None),
        ],
    )
    def test_d2j_is_write_call_recognises_each_shape(
        self, snippet: str, expected: str | None
    ) -> None:
        """The unit: ``_is_write_call`` answers the method name for every
        write shape and None for every non-write, whatever the node kind."""
        lint = _load_lint()
        parsed = ast.parse(snippet).body[0]
        assert isinstance(parsed, ast.stmt)
        node: ast.AST = parsed
        if isinstance(parsed, ast.Expr) and isinstance(parsed.value, ast.NamedExpr):
            node = parsed.value  # the walrus is never a statement of its own
        assert lint._is_write_call(node) == expected, snippet


class TestTheReturnAndComprehensionWritesAreWrites:
    """P338 (the register's C3 — the P337 audit's probe): the walk missed
    two shapes. (a) ``return Model.objects.create(...)`` — a Return whose
    VALUE is the write call: no ``ast.Expr``/Assign/AnnAssign/NamedExpr
    node, so the write was invisible and the partial state committed
    behind the refusal. (b) a write inside a COMPREHENSION —
    ``[X.objects.create(...) for _ in y]`` — the statement's value is a
    ListComp, not a Call, and the own-expression walk only ever looked
    for walrus nodes inside it. Both are findings at depth 0, the same
    WRITE_METHODS set governing them; both inside their own
    ``transaction.atomic()`` are the doctrine's remedy, never findings."""

    def test_c3a_a_returned_create_preceding_a_typed_raise_is_a_finding(
        self, tmp_path: Path
    ) -> None:
        """``return Invoice.objects.create(...)`` in the early-exit arm,
        then the typed refusal at depth 0 — the returned write bypassed
        the pre-P338 matcher completely."""
        findings = _lint_body(
            tmp_path,
            "    if ready:\n"
            "        return Invoice.objects.create(org_id=1)\n"
            "    raise ValidationError('dup', code='x')\n",
        )
        assert _flagged(findings) and ".create()" in " ".join(findings), findings

    def test_c3b_a_comprehension_write_preceding_a_typed_raise_is_a_finding(
        self, tmp_path: Path
    ) -> None:
        """``rows = [Invoice.objects.create(...) for i in range(3)]`` — the
        write calls ride the ListComp's element expression, never a Call
        the statement-shape matcher could see."""
        findings = _lint_body(
            tmp_path,
            "    rows = [Invoice.objects.create(org_id=i) for i in range(3)]\n"
            "    raise ValidationError('dup', code='x')\n",
        )
        assert _flagged(findings) and ".create()" in " ".join(findings), findings

    def test_c3c_a_bare_comprehension_write_is_a_finding_too(
        self, tmp_path: Path
    ) -> None:
        """The bare statement form — ``[row.save() for row in rows]`` as an
        expression statement of its own."""
        findings = _lint_body(
            tmp_path,
            "    [row.save() for row in rows]\n"
            "    raise ValidationError('dup', code='x')\n",
        )
        assert _flagged(findings) and ".save()" in " ".join(findings), findings

    def test_c3d_both_shapes_inside_their_own_atomic_are_never_findings(
        self, tmp_path: Path
    ) -> None:
        """The doctrine's remedy covers the new shapes unchanged: the
        writes inside their own ``transaction.atomic()`` are never read as
        depth-0 predecessors of a later raise."""
        findings = _lint_body(
            tmp_path,
            "    with transaction.atomic():\n"
            "        if ready:\n"
            "            return Invoice.objects.create(org_id=1)\n"
            "        rows = [Invoice.objects.create(org_id=i) for i in range(3)]\n"
            "    raise ValidationError('after the atomic', code='x')\n",
        )
        assert findings == [], findings

    def test_c3e_the_intent_marker_covers_the_new_shapes(
        self, tmp_path: Path
    ) -> None:
        """The documented escape hatch is shape-agnostic: the marked
        returned write and the marked comprehension write both pass."""
        findings = _lint_body(
            tmp_path,
            "    if ready:\n"
            "        return Invoice.objects.create(org_id=1)  "
            "# atomic-commit-intent: the row survives the refusal\n"
            "    rows = [Invoice.objects.create(org_id=i) for i in range(3)]  "
            "# atomic-commit-intent: the batch rows survive the refusal\n"
            "    raise ValidationError('refused', code='x')\n",
        )
        assert findings == [], findings

    def test_c3f_a_read_comprehension_is_never_a_finding(self, tmp_path: Path) -> None:
        """The extension must not turn every comprehension into a finding:
        a read comprehension (a filter, a get) is not a write."""
        findings = _lint_body(
            tmp_path,
            "    rows = [r for r in Invoice.objects.filter(org_id=1)]\n"
            "    raise ValidationError('refused', code='x')\n",
        )
        assert findings == [], findings
