"""P97 — the CSV import dedupe: the reference-based identity + the
duplicates report (audit H-03's remainder).

The bounds existed (the 5 MB cap + the 10,000-row ceiling — P19/X-M2)
but the audit's dedupe contract stayed open. The pre-P97 shape deduped
on (account, date, amount, DESCRIPTION) — free text that varies between
exports of the same statement — and skipped duplicates SILENTLY (no
report). The fix (T3): the identity is (account, date, amount,
REFERENCE) — the bank's own reference is the reliable row identity
(the description fallback stays for reference-less exports) — and
every skipped duplicate is REPORTED, never silently absorbed.
"""

from __future__ import annotations

import io
from typing import TYPE_CHECKING

import pytest

from apps.banking.services.reconciliation_service import ReconciliationService
from tests.conftest import create_test_contact  # noqa: F401 — fixture chain

if TYPE_CHECKING:
    from apps.core.models import Account, Organisation


def _csv(rows: list[str]) -> io.BytesIO:
    """The import reads BYTES (the P16/BE-L4 read-once decode contract)."""
    body = "transaction_date,amount,description,reference\n" + "\n".join(rows) + "\n"
    return io.BytesIO(body.encode())


def _bank_account(test_organisation, test_accounts):
    from apps.core.models import BankAccount

    return BankAccount.objects.create(
        org=test_organisation,
        account_name="Test Bank",
        account_number="1234-5678-9",
        bank_name="Test Bank",
        currency="SGD",
        gl_account=test_accounts["1200"],
        paynow_type=None,
        is_active=True,
    )


class TestImportDedupe:
    @pytest.mark.django_db
    def test_reimporting_the_same_file_creates_nothing_and_reports(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        account = _bank_account(test_organisation, test_accounts)
        service = ReconciliationService()
        rows = [
            "2024-06-01,100.00,Salary credit,SAL-001",
            "2024-06-02,-50.00,Coffee shop,PAY-77",
        ]
        first = service.import_csv(test_organisation.id, account.id, _csv(rows), user_id=None)
        assert first["imported"] == 2

        second = service.import_csv(test_organisation.id, account.id, _csv(rows), user_id=None)
        assert second["imported"] == 0, "the re-import must create nothing"
        assert second["duplicates"], (
            f"the re-import must REPORT the skipped rows, never silently absorb them — got {second}"
        )

    @pytest.mark.django_db
    def test_the_reference_is_the_identity(self, test_organisation, test_accounts) -> None:
        """Two same-day same-amount same-description rows with DIFFERENT
        references are DISTINCT transactions (the pre-P97 description
        key wrongly deduped them)."""
        account = _bank_account(test_organisation, test_accounts)
        service = ReconciliationService()
        rows = [
            "2024-06-01,100.00,Transfer,REF-A",
            "2024-06-01,100.00,Transfer,REF-B",
        ]
        result = service.import_csv(test_organisation.id, account.id, _csv(rows), user_id=None)
        assert result["imported"] == 2, (
            "distinct references must both import — the bank's reference is "
            f"the row identity (got {result})"
        )

    @pytest.mark.django_db
    def test_the_same_reference_is_a_duplicate_even_with_a_new_description(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """The bank re-exports the same transaction with an edited
        narrative — the reference still identifies it (the pre-P97
        description key wrongly imported it twice)."""
        account = _bank_account(test_organisation, test_accounts)
        service = ReconciliationService()
        service.import_csv(
            test_organisation.id,
            account.id,
            _csv(["2024-06-01,100.00,Salary credit,SAL-001"]),
            user_id=None,
        )
        result = service.import_csv(
            test_organisation.id,
            account.id,
            _csv(["2024-06-01,100.00,Salary credit (edited),SAL-001"]),
            user_id=None,
        )
        assert result["imported"] == 0
        assert result["duplicates"], "the duplicate must be reported"

    @pytest.mark.django_db
    def test_a_referenceless_row_falls_back_to_the_description(
        self, test_organisation: Organisation, test_accounts: dict[str, Account]
    ) -> None:
        """Exports without references keep the P-precedent fallback
        (date+amount+description) — same row re-imported is a duplicate."""
        account = _bank_account(test_organisation, test_accounts)
        service = ReconciliationService()
        rows = ["2024-06-01,100.00,Salary credit,"]
        service.import_csv(test_organisation.id, account.id, _csv(rows), user_id=None)
        result = service.import_csv(test_organisation.id, account.id, _csv(rows), user_id=None)
        assert result["imported"] == 0
        assert result["duplicates"]
