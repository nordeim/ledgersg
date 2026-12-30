"""P334 / Wave F1 — the P159 atomic-error lint resolves its raise names
from the exception LEDGER, not a hand-copied set (the P331–P333 diff
under fresh eyes).

The lint gates "a service that WRITES and then raises a typed refusal
OUTSIDE its own ``transaction.atomic()``" — the ATOMIC_REQUESTS commit
rule. Its ``TYPED_RAISE_NAMES`` was a hand-maintained literal that named
six of the twelve ``LedgerSGException`` subclasses and four names that
exist nowhere. ``DuplicateResource`` was absent, so the P333 A1 defect
itself (``raise DuplicateResource`` after ``GSTReturn.objects.create()``
— a refusal at slot N committed slots 1..N−1) was never lintable.
Measured RED on the P333 tree: a synthetic write-then-``DuplicateResource``
fixture exited 0.

Fix: the set is resolved by AST from ``common/exceptions.py`` — every
transitive ``LedgerSGException`` subclass — so a new typed refusal joins
the gate the moment it joins the ledger.
"""

from __future__ import annotations

import pathlib
import subprocess
import sys

import pytest

REPO = pathlib.Path(__file__).resolve().parents[4]
LINT_SCRIPT = REPO / "scripts" / "atomic_error_lint_p159.py"
LEDGER = REPO / "apps" / "backend" / "common" / "exceptions.py"


def _lint(path: pathlib.Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(LINT_SCRIPT), "--check", str(path)],
        capture_output=True,
        text=True,
        cwd=REPO,
        timeout=120,
    )


class TestTheLintResolvesItsNamesFromTheLedger:
    @pytest.mark.parametrize(
        "exception",
        [
            "DuplicateResource",
            "MfaStepUpRequired",
            "MfaEnrolmentRequired",
            "TaxPointFiledPeriodAckRequired",
            "PermissionDenied",
            "UnauthorizedOrgAccess",
            "RateLimitExceeded",
            "PeppolTransmissionError",
        ],
    )
    def test_f1a_every_ledger_subclass_gates_the_walk(
        self, tmp_path: pathlib.Path, exception: str
    ) -> None:
        """Each subclass the hand-copied set omitted must now FAIL a
        write-then-raise-outside-atomic() fixture."""
        bad = tmp_path / f"test_service_{exception.lower()}.py"
        bad.write_text(
            "from common.exceptions import ValidationError, "
            f"{exception}\n\n\n"
            "def suspicious(db_write, row):\n"
            "    row.save()\n"
            f"    raise {exception}('typed refusal', code='x')\n"
        )
        proc = _lint(bad)
        assert proc.returncode != 0, (
            f"a write-then-{exception} outside atomic() must FAIL the lint "
            f"(the set is resolved from the ledger):\n{proc.stdout}"
        )
        assert "suspicious" in proc.stdout

    def test_f1b_the_resolved_set_is_the_ledger(self) -> None:
        """The lint's names equal every transitive LedgerSGException
        subclass in the ledger — nothing hand-copied, nothing stale."""
        import ast

        sys.path.insert(0, str(REPO / "scripts"))
        import atomic_error_lint_p159 as lint  # type: ignore[import-not-found]  # noqa: PLC0415

        tree = ast.parse(LEDGER.read_text(encoding="utf-8"))
        expected: set[str] = {"LedgerSGException"}
        classes = {
            node.name: [ast.unparse(base) for base in node.bases]
            for node in tree.body
            if isinstance(node, ast.ClassDef)
        }
        changed = True
        while changed:
            changed = False
            for name, bases in classes.items():
                if name not in expected and any(
                    base.split(".")[-1] in expected for base in bases
                ):
                    expected.add(name)
                    changed = True
        assert set(lint.typed_raise_names()) == expected
        assert "DuplicateResource" in expected
        assert len(expected) >= 12

    def test_f1d_a_decorated_method_is_recognized_as_atomic(self, tmp_path: pathlib.Path) -> None:
        """The lint's depth walk sees ``@transaction.atomic()`` on a
        method: the same write-then-raise is CLEAN under the decorator
        and FAILS without it (``PaymentService.allocate`` was reported
        as a violation the moment the raise set was completed — a false
        positive that would have forced a needless re-indent)."""
        decorated = tmp_path / "test_service_decorated.py"
        decorated.write_text(
            "from django.db import transaction\n"
            "from common.exceptions import DuplicateResource\n\n\n"
            "class S:\n"
            "    @transaction.atomic()\n"
            "    def allocate(self, row):\n"
            "        row.save()\n"
            "        raise DuplicateResource('typed refusal', code='x')\n"
        )
        clean = _lint(decorated)
        assert clean.returncode == 0, clean.stdout

        bare = tmp_path / "test_service_bare.py"
        bare.write_text(
            "from common.exceptions import DuplicateResource\n\n\n"
            "class S:\n"
            "    def allocate(self, row):\n"
            "        row.save()\n"
            "        raise DuplicateResource('typed refusal', code='x')\n"
        )
        flagged = _lint(bare)
        assert flagged.returncode != 0 and "allocate" in flagged.stdout

    def test_f1c_the_live_tree_is_still_clean(self) -> None:
        """The widened gate must not manufacture findings: the whole
        service tree stays at zero (the P333 waves wrapped their
        write+raise pairs)."""
        proc = subprocess.run(
            [sys.executable, str(LINT_SCRIPT), "--check"],
            capture_output=True,
            text=True,
            cwd=REPO,
            timeout=300,
        )
        assert proc.returncode == 0, proc.stdout[-2000:]
