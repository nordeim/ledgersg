"""P346 (the 2026-01-02_1 independent report, Section 4): the live API
harness's coverage contract.

``apps/web/audit_live_api.py`` is the live-audit harness executed against
the public mirror every wave. Its two coverage checks failed on every run
since they were written, for harness reasons rather than product ones:

- the coverage row's status key has been ``submission_status`` since the
  ledger landed (P249); the harness read ``status`` — a key the row never
  carried — so the check could never match;
- the reverse-charge check expected an ``OUT_OF_SCOPE`` row from a purchase
  document that MIXES taxed lines with an RC line, which the P330 doctrine
  deliberately classifies ``MIXED_REVIEW_REQUIRED`` (only a PURE RC document
  carries the statutory exclusion);
- the BCRS coverage assertion was gated on account 2510 existing and was
  skipped silently when it did not;
- the script exited 0 with failures.

This gate pins the harness's own contract (the house source-gate idiom —
the harness runs against a remote service and cannot be executed here).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

HARNESS = Path(__file__).resolve().parents[3] / "web" / "audit_live_api.py"


@pytest.fixture(scope="module")
def source() -> str:
    return HARNESS.read_text(encoding="utf-8")


class TestLiveHarnessContractP346:
    def test_coverage_status_is_read_under_the_serializers_key(self, source: str) -> None:
        assert 'row.get("submission_status")' in source
        assert 'row.get("status")' not in source, (
            "the coverage row has never carried a `status` key (P249 serializer)"
        )

    def test_the_reverse_charge_check_targets_a_pure_rc_document(self, source: str) -> None:
        # a dedicated pure-RC purchase (the only shape the P330 doctrine
        # classifies OUT_OF_SCOPE) — never the mixed TX/TX-RE/RS document
        assert re.search(r'f"AUDIT-\{RUN\}-RC"', source), (
            "the harness needs a pure reverse-charge purchase document"
        )

    def test_a_missing_bcrs_deposit_account_is_a_loud_failure(self, source: str) -> None:
        assert "BCRS deposit account 2510" in source, (
            "the BCRS coverage leg must record a visible failure when 2510 is absent"
        )

    def test_the_harness_exits_non_zero_on_failure(self, source: str) -> None:
        assert re.search(r"sys\.exit\(", source)

    def test_the_period_label_names_the_scenario_not_a_month(self, source: str) -> None:
        assert "create January F5 period" not in source
