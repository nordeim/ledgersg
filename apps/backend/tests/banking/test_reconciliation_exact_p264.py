"""P264 Wave C (A08) — the reconciliation exactness (the PR-2/PR-3
validated Blocker).

The validated bug (this sandbox at ``200d8aca``):
``reconciliation_service.reconcile`` carried a fixed S$1.00 tolerance
— a bank transaction and a payment differing by any unexplained
amount up to one dollar were BOTH marked reconciled with NO
adjustment journal, leaving the bank ledger and the statement
permanently differing by that residual (the reconciliation itself no
longer ties out). A fixed absolute tolerance is also scale-blind
(50% of a S$2 payment) and currency-blind (JPY carries 0 decimals).

The fix: ``reconcile`` requires the EXACT amount — the refusal points
at ``suggest_matches`` (the tolerant CANDIDATE surface, unchanged)
and the explicit adjustment workflow for bank fees, rounding and FX
differences (REGISTERED — inventing a bank-charges account without
CA sign-off would be worse than the defect, PR-2's own disclosure).
"""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest

from apps.banking.services.reconciliation_service import ReconciliationService
from tests.conftest import create_test_contact  # noqa: F401 — fixture chain

pytestmark = pytest.mark.django_db


def _bank_account(test_organisation: Any, test_accounts: Any) -> Any:
    from apps.core.models import BankAccount

    return BankAccount.objects.create(
        org=test_organisation,
        account_name="P264 Rec Bank",
        account_number="264-8899-1",
        bank_name="P264 Bank",
        currency="SGD",
        gl_account=test_accounts["1200"],
        paynow_type=None,
        is_active=True,
    )


def _payment(
    test_organisation: Any, test_user: Any, bank: Any, contact: Any, amount: str
) -> Any:
    from apps.banking.services import PaymentService
    from apps.core.models import DocumentSequence

    DocumentSequence.objects.get_or_create(
        org=test_organisation,
        document_type="PAYMENT_RECEIVED",
        defaults={"prefix": "PAY-", "next_number": 1},
    )
    return PaymentService.create_received(
        org_id=test_organisation.id,
        data={
            "contact_id": str(contact.id),
            "bank_account_id": str(bank.id),
            "payment_date": date(2024, 1, 20).isoformat(),
            "amount": amount,
            "currency": "SGD",
            "payment_method": "BANK_TRANSFER",
        },
        user_id=test_user.id,
    )


def _txn(
    test_organisation: Any, bank: Any, amount: str, reference: str = "P264-REC-1"
) -> Any:
    from apps.core.models import BankTransaction

    return BankTransaction.objects.create(
        org=test_organisation,
        bank_account=bank,
        transaction_date=date(2024, 1, 21),
        description="P264 reconcile probe",
        reference=reference,
        amount=amount,
        import_source="CSV",
    )


class TestReconcileExactP264:
    def test_one_cent_difference_refuses(
        self, test_organisation: Any, test_user: Any, test_accounts: Any, test_fiscal_period: Any
    ) -> None:
        contact = create_test_contact(test_organisation)
        bank = _bank_account(test_organisation, test_accounts)
        payment = _payment(
            test_organisation, test_user, bank, contact, "999.99"
        )
        txn = _txn(test_organisation, bank, "1000.0000")

        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as exc_info:
            ReconciliationService.reconcile(
                test_organisation.id, txn.id, payment.id, test_user.id
            )
        assert "exact match" in str(exc_info.value), (
            "A08 RED: an unexplained one-cent variance must REFUSE (the "
            "pre-P264 tolerance auto-cleared ≤ S$1.00 with no adjustment "
            "journal — the reconciliation no longer tied out)"
        )
        txn.refresh_from_db()
        payment.refresh_from_db()
        assert txn.is_reconciled is False
        assert payment.is_reconciled is False

    def test_exact_match_reconciles(
        self, test_organisation: Any, test_user: Any, test_accounts: Any, test_fiscal_period: Any
    ) -> None:
        contact = create_test_contact(test_organisation)
        bank = _bank_account(test_organisation, test_accounts)
        payment = _payment(
            test_organisation, test_user, bank, contact, "1000.00"
        )
        txn = _txn(test_organisation, bank, "1000.0000", reference="P264-REC-2")

        result = ReconciliationService.reconcile(
            test_organisation.id, txn.id, payment.id, test_user.id
        )
        assert result.is_reconciled is True
        result.payment.refresh_from_db() if hasattr(result, "payment") else None
        from apps.core.models import Payment

        payment = Payment.objects.get(id=payment.id)
        assert payment.is_reconciled is True

    def test_suggest_matches_keeps_its_tolerance(
        self, test_organisation: Any, test_user: Any, test_accounts: Any, test_fiscal_period: Any
    ) -> None:
        """The tolerant CANDIDATE surface is unchanged — suggest_matches
        still proposes within-tolerance candidates for the operator to
        adjudicate (with the explicit adjustment posting)."""
        contact = create_test_contact(test_organisation)
        bank = _bank_account(test_organisation, test_accounts)
        _payment(
            test_organisation, test_user, bank, contact, "999.50"
        )
        txn = _txn(test_organisation, bank, "1000.0000", reference="P264-REC-3")

        suggestions = ReconciliationService.suggest_matches(
            test_organisation.id, txn.id
        )
        assert suggestions, (
            "suggest_matches stays tolerant (the candidate surface): a "
            "S$0.50 difference is a SUGGESTION, never an auto-reconcile"
        )
