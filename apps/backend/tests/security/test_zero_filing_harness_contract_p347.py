"""P347 (the P346 harness-truth lesson, propagated to the sibling):
``apps/web/audit_zero_filing.py`` fails loud.

Observed live this wave against the mirror: the harness exited 0 on a
run with failures, and a run without the demo credentials crashed with
a raw ``KeyError: 'E2E_DEMO_EMAIL'``. The P346 live-harness contract
(the fail-loud exit, the typed missing-credential guard) is now pinned
for the zero-filing harness too (the house source-gate idiom — the
harness runs against a remote service and cannot be executed here).
"""

from __future__ import annotations

from pathlib import Path

import pytest

HARNESS = Path(__file__).resolve().parents[3] / "web" / "audit_zero_filing.py"


@pytest.fixture(scope="module")
def source() -> str:
    return HARNESS.read_text(encoding="utf-8")


class TestZeroFilingHarnessContractP347:
    def test_failures_exit_non_zero(self, source: str) -> None:
        assert "import sys" in source
        assert 'sys.exit(1 if any(not item["passed"] for item in results) else 0)' in source

    def test_missing_credentials_fail_typed_not_keyerror(self, source: str) -> None:
        assert "if not DEMO_EMAIL or not DEMO_PASSWORD:" in source
        assert "E2E_DEMO_EMAIL and E2E_DEMO_PASSWORD (the demo credential pair)" in source
        assert "sys.exit(2)" in source

    def test_the_bare_environ_lookup_is_gone(self, source: str) -> None:
        assert 'os.environ["E2E_DEMO_EMAIL"]' not in source
        assert 'os.environ["E2E_DEMO_PASSWORD"]' not in source
