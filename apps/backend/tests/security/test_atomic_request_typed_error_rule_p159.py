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
"""
from __future__ import annotations

from pathlib import Path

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

    def test_a_synthetic_violation_fails_the_walk(self, tmp_path):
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

    def test_the_marker_is_the_escape_hatch(self, tmp_path):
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

    def test_the_wrapped_shape_never_trips(self, tmp_path):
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
