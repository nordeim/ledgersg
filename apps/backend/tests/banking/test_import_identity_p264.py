"""P264 Wave D (A09 + N-04) — the bank import identity (the PR-2/PR-3
validated family, PR-2's RUNG-3 design over PR-1's FIX-9).

The validated bugs (this sandbox at ``200d8aca``):

1. ``import_csv`` parsed and STORED ``external_id`` but the dedupe
   filter never used it (reference-else-description) — the bank's
   own strongest identity was collected then ignored (N-04).
2. The dedupe was SELECT-then-INSERT with no DB-level backstop — a
   concurrent import of the same statement could double-insert (A09).

The fix: the identity precedence ``external_id > reference >
description`` (two separate namespaces, never COALESCE'd into one
expression — a bank reference must not collide with another bank's
external identifier), plus the v1.2.88 rung's two partial unique
indexes (org_id included) + the per-row ``IntegrityError`` branch
reporting the duplicate in ``duplicates[]`` (never a silent skip,
never an aborted file).
"""

from __future__ import annotations

import io
from typing import Any

import pytest

from apps.banking.services.reconciliation_service import ReconciliationService
from tests.conftest import create_test_contact  # noqa: F401 — fixture chain

pytestmark = pytest.mark.django_db


def _csv(
    rows: list[str],
    header: str = (
        "transaction_date,amount,description,reference,external_id"
    ),
) -> io.BytesIO:
    body = header + "\n" + "\n".join(rows) + "\n"
    return io.BytesIO(body.encode())


def _bank_account(test_organisation: Any, test_accounts: Any) -> Any:
    from apps.core.models import BankAccount

    return BankAccount.objects.create(
        org=test_organisation,
        account_name="P264 Import Bank",
        account_number="264-7712-0",
        bank_name="P264 Bank",
        currency="SGD",
        gl_account=test_accounts["1200"],
        paynow_type=None,
        is_active=True,
    )


class TestImportIdentityP264:
    def test_external_id_dedupes_when_reference_differs(
        self, test_organisation: Any, test_user: Any, test_accounts: Any
    ) -> None:
        """N-04 RED: the same external_id re-exported with an edited
        reference is the SAME transaction — the pre-P264 filter read
        the reference (different) and double-imported."""
        bank = _bank_account(test_organisation, test_accounts)
        first = ReconciliationService.import_csv(
            test_organisation.id,
            bank.id,
            _csv(["2026-11-21,100.00,Bill pay,REF-A,TXN-P264-1"]),
            test_user.id,
        )
        assert first["imported"] == 1

        second = ReconciliationService.import_csv(
            test_organisation.id,
            bank.id,
            _csv(["2026-11-21,100.00,Bill pay,REF-B,TXN-P264-1"]),
            test_user.id,
        )
        assert second["imported"] == 0, (
            "the external_id is the strongest identity — a re-export "
            "with an edited reference is a duplicate"
        )
        assert second["duplicates"], "the duplicate is REPORTED, never silent"

    def test_reference_identity_still_dedupes_without_external_id(
        self, test_organisation: Any, test_user: Any, test_accounts: Any
    ) -> None:
        """The P97 contract stands: the reference is the identity for
        reference-bearing exports without an external_id."""
        bank = _bank_account(test_organisation, test_accounts)
        first = ReconciliationService.import_csv(
            test_organisation.id,
            bank.id,
            _csv(["2026-11-21,100.00,Bill pay,REF-P264-X,"]),
            test_user.id,
        )
        assert first["imported"] == 1
        second = ReconciliationService.import_csv(
            test_organisation.id,
            bank.id,
            _csv(["2026-11-21,100.00,Edited narrative,REF-P264-X,"]),
            test_user.id,
        )
        assert second["imported"] == 0
        assert second["duplicates"]

    def test_the_namespaces_never_collide(
        self, test_organisation: Any, test_user: Any, test_accounts: Any
    ) -> None:
        """PR-2's own correction of PR-1: external_id and reference are
        TWO namespaces — an external_id equal to another row's
        reference is NOT a duplicate (COALESCE would have fused them).
        """
        bank = _bank_account(test_organisation, test_accounts)
        result = ReconciliationService.import_csv(
            test_organisation.id,
            bank.id,
            _csv([
                "2026-11-21,100.00,First,SHARED-ID,",
                "2026-11-21,100.00,Second,,SHARED-ID",
            ]),
            test_user.id,
        )
        assert result["imported"] == 2, (
            "the reference namespace and the external_id namespace stay "
            "separate — two distinct transactions"
        )

    def test_legitimate_identical_rows_without_identity_both_import(
        self, test_organisation: Any, test_user: Any, test_accounts: Any
    ) -> None:
        """Two identical S$5 same-day charges with NO identity — the
        SAME narrative dedupes (the P97 description-fallback contract,
        pinned by test_import_dedupe_p97); two DISTINCT narratives are
        two legitimate transactions (the partial indexes' WHERE clauses
        leave identity-less rows out by design)."""
        bank = _bank_account(test_organisation, test_accounts)
        result = ReconciliationService.import_csv(
            test_organisation.id,
            bank.id,
            _csv([
                "2026-11-21,5.00,Coffee counter 1,,",
                "2026-11-21,5.00,Coffee counter 2,,",
            ]),
            test_user.id,
        )
        assert result["imported"] == 2

    def test_the_race_window_reports_the_duplicate(
        self, test_organisation: Any, test_user: Any, test_accounts: Any, monkeypatch: Any
    ) -> None:
        """A09's IntegrityError branch: the dedupe filter misses (the
        TOCTOU race window — simulated by the filter returning nothing)
        and the rung's unique index adjudicates: the row is REPORTED in
        duplicates[], never an aborted file."""
        from apps.core.models import BankTransaction

        bank = _bank_account(test_organisation, test_accounts)
        first = ReconciliationService.import_csv(
            test_organisation.id,
            bank.id,
            _csv(["2026-11-21,100.00,Bill pay,REF-C,TXN-P264-2"]),
            test_user.id,
        )
        assert first["imported"] == 1

        class _RaceWindowQS:
            def first(self) -> None:  # the simulated TOCTOU window
                return None

        monkeypatch.setattr(
            BankTransaction.objects, "filter", lambda *a, **k: _RaceWindowQS()
        )
        second = ReconciliationService.import_csv(
            test_organisation.id,
            bank.id,
            _csv(["2026-11-21,100.00,Bill pay,REF-C,TXN-P264-2"]),
            test_user.id,
        )
        assert second["imported"] == 0
        assert any("duplicate" in d for d in second["duplicates"]), (
            "A09 RED: the race loser must land in duplicates[] (the "
            "pre-P264 shape either double-imported or aborted the file)"
        )
        assert second["skipped"] >= 1
