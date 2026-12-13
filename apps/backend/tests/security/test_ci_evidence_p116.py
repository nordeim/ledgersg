"""P116 — the CI test-evidence artifact (audit 2's M-07
"logs-attached" leg).

Re-validated 2026-12-07 against the P115 tree BEFORE this file
was written. The audit's recommendation: "Fail-closed runner;
P104 contained ``test`` path in CI with logs attached to
releases." The leg-by-leg state:

1. FAIL-CLOSED — already true: the backend job runs pytest as a
   plain step, zero ``continue-on-error`` in the file, no
   ``|| true``. PINNED here (the vacuous-PASS drift-breaker: a
   ``continue-on-error`` sneaking into a test job would silently
   reopen the class the audit found).
2. CONTAINED TEST PATH — already true (the P104 batch: the
   SQL-first schema build + ``--no-migrations --reuse-db`` job).
   Pinned alongside leg 1.
3. LOGS ATTACHED — THE REAL GAP this sprint closes: the backend
   job ended at ``echo "✅ Backend tests completed"`` with NO log
   artifact, while the playwright/bandit jobs already upload
   theirs (``if: always()`` + ``actions/upload-artifact@v4``).
   A red run's traceback lived only in the console scrollback; a
   green run left no downloadable proof of the count.

The contract this file pins:

- **The backend job's pytest step** emits ``--junitxml`` (the
  machine-readable count record) AND tees the console (the human
  traceback record), under ``set -o pipefail`` so a red run still
  fails the step — the artifact must never swallow the exit code.
- **The artifact upload step** exists with ``if: always()`` —
  red runs attach evidence too (the whole point: release-time
  confidence must be provable, not asserted).
- **The frontend twin**: the vitest job carries the same
  junit/artifact contract.
- **Zero ``continue-on-error``** in the workflow (leg 1's pin).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]
CI = REPO_ROOT / ".github" / "workflows" / "ci.yml"


@pytest.fixture(scope="module")
def ci_text() -> str:
    """The workflow text (module-scoped: read once)."""
    return CI.read_text()


# ---------------------------------------------------------------------------
# 1. the backend job's evidence-emitting pytest step
# ---------------------------------------------------------------------------


class TestBackendJobEmitsEvidence:
    def test_pytest_step_writes_junitxml(self, ci_text: str) -> None:
        """The machine-readable record: --junitxml (GitHub
        summarizes the suite count/failures/skips natively — the
        release-evidence format)."""
        assert "--junitxml=pytest-report.xml" in ci_text, (
            "the backend job's pytest step must emit "
            "--junitxml=pytest-report.xml (the P116 evidence artifact)"
        )

    def test_pytest_step_tees_the_console(self, ci_text: str) -> None:
        """The human record: the full console (tracebacks
        included) preserved to a file, not only the ephemeral
        runner scrollback."""
        assert "tee pytest-console.log" in ci_text, (
            "the backend job's pytest step must tee the console to "
            "pytest-console.log (the P116 human-readable artifact)"
        )

    def test_pipefail_guards_the_tee(self, ci_text: str) -> None:
        """THE FAIL-CLOSED GUARD: under a bare pipe, tee's exit
        code (0) would mask pytest's failure. ``set -o pipefail``
        must precede the tee so a red suite still fails the step —
        the artifact must never swallow the exit code."""
        # the pipefail directive must exist in the same run block
        # as the tee'd pytest (the backend job's shell)
        assert "set -o pipefail" in ci_text, (
            "the tee'd pytest step needs `set -o pipefail` — without "
            "it the artifact swallows a red run's exit code (the "
            "fail-closed leg must stay fail-closed)"
        )
        # and it must come BEFORE the pytest line in the file
        assert ci_text.index("set -o pipefail") < ci_text.index(
            "tee pytest-console.log"
        ), "pipefail must precede the tee'd pytest invocation"

    def test_the_artifact_upload_step_exists_and_always_runs(self, ci_text: str) -> None:
        """The upload: ``if: always()`` — red runs attach evidence
        too. This is the audit's exact ask ("logs attached to
        releases") and the playwright/bandit precedent already in
        the file."""
        # find the backend-test-report upload block
        m = re.search(
            r"name: backend-test-report\s*\n\s*path: ([^\n]+)", ci_text
        )
        assert m, (
            "the backend job must upload the backend-test-report "
            "artifact (pytest-report.xml + pytest-console.log)"
        )
        # the always() guard: search backwards from the artifact
        # block for its if: condition
        block_start = ci_text.index("backend-test-report")
        preceding = ci_text[:block_start]
        assert "if: always()" in preceding[-400:], (
            "the backend-test-report upload must carry if: always() — "
            "a red run is exactly the run whose evidence matters"
        )
        # both artifacts in the path
        paths = m.group(1)
        assert "pytest-report.xml" in paths and "pytest-console.log" in paths, (
            f"the artifact must carry BOTH records, got: {paths}"
        )


# ---------------------------------------------------------------------------
# 2. the fail-closed pin (the vacuous-PASS drift-breaker)
# ---------------------------------------------------------------------------


class TestTheFailClosedPosture:
    def test_zero_continue_on_error_in_the_workflow(self, ci_text: str) -> None:
        """Leg 1's pin: no test job may opt out of its own
        failure. A ``continue-on-error`` on a test step is the
        vacuous-PASS shape the audit found in the skills runner —
        the repo's CI must stay fail-closed."""
        # the only sanctioned shape would be a commented-out line
        active = [
            line
            for line in ci_text.splitlines()
            if "continue-on-error" in line and not line.strip().startswith("#")
        ]
        assert not active, (
            f"continue-on-error found in test jobs: {active} — the "
            "fail-closed posture is the M-07 leg 1 contract"
        )

    def test_no_pipe_true_on_the_test_invocations(self, ci_text: str) -> None:
        """The other vacuous-PASS shape: a test invocation
        disjoined with ``|| true`` (the bandit advisory keeps its
        own documented one; the TEST steps must not)."""
        for m in re.finditer(r"(pytest|vitest run|playwright test)[^\n]*", ci_text):
            line = m.group(0)
            if line.strip().startswith("#") or line.strip().startswith("echo"):
                continue
            assert "|| true" not in line, (
                f"a test invocation is disjoined with || true: {line!r} — "
                "that is the vacuous-PASS shape (M-07)"
            )


# ---------------------------------------------------------------------------
# 3. the frontend twin (the vitest job's evidence contract)
# ---------------------------------------------------------------------------


class TestFrontendJobEmitsEvidence:
    def test_vitest_step_writes_junit(self, ci_text: str) -> None:
        """The twin: the vitest job emits the same machine-
        readable record (the junit reporter) so the frontend
        count is provable from the artifact record too."""
        assert "vitst" not in ci_text.replace("vitest", "")  # typo guard
        m = re.search(r"vitest[^\n]*--reporter=junit[^\n]*", ci_text) or re.search(
            r"--reporter=junit[^\n]*vitest[^\n]*", ci_text
        )
        assert m, (
            "the frontend job's vitest step must emit the junit "
            "report (--reporter=junit --outputFile=vitest-report.xml — "
            "the P116 frontend twin)"
        )

    def test_the_frontend_artifact_upload_exists(self, ci_text: str) -> None:
        """And uploads it under the same always() contract."""
        m = re.search(r"name: frontend-test-report\s*\n\s*path: ([^\n]+)", ci_text)
        assert m, (
            "the frontend job must upload the frontend-test-report "
            "artifact (vitest-report.xml)"
        )
        assert "vitest-report.xml" in m.group(1)
        block_start = ci_text.index("frontend-test-report")
        preceding = ci_text[:block_start]
        assert "if: always()" in preceding[-400:], (
            "the frontend-test-report upload must carry if: always()"
        )
