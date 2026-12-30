"""P334 — ``PaymentService.allocate`` is ONE transaction (a
CHARACTERIZATION pin, not a RED→GREEN fix).

The session's first reading of the widened P159 lint's finding here was
wrong in BOTH directions, and the record matters: ``allocate`` carries
``@transaction.atomic()`` on the method (payment_service.py, directly
above ``def allocate``) — a depth the lint's ``with``-block-only walk
never saw, so the lint reported a write-then-raise that the decorator
already rolls back. This row pins that contract at the public seam: a
two-document allocate whose second document trips the P134
filed-period acknowledgement gate lands NO allocation row at all, and
the acknowledged retry lands both. It stays green on the P333 tree and
would turn RED the day the decorator is removed.

Gate note: the lint's decorator recognition is pinned in
tests/security/test_atomic_lint_ledger_resolution_p334.py.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any
from uuid import uuid4

import pytest

from apps.banking.services import PaymentService
from apps.core.models import InvoiceDocument, PaymentAllocation
from common.exceptions import TaxPointFiledPeriodAckRequired
from tests.banking.test_tax_point_warning_p130 import (
    _filed_jan_return,
    _receive,
)
from tests.banking.test_tax_point_warning_p130 import (
    filed_crossing_fixture as filed_crossing_fixture,  # noqa: F401 — the P130 crossing world (registered by name)
)

pytestmark = pytest.mark.django_db


def _january_sibling(fx: dict[str, Any]) -> InvoiceDocument:
    """A second approved invoice ISSUED inside the filed January period
    — its tax point does not move, so it never trips the gate."""
    return InvoiceDocument.objects.create(
        org=fx["org"],
        document_type="SALES_INVOICE",
        contact=fx["contact"],
        document_number=f"INV-P334-{uuid4().hex[:6]}",
        issue_date=date(2024, 1, 3),
        due_date=date(2024, 2, 3),
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        amount_paid=Decimal("0.0000"),
    )


@pytest.mark.usefixtures("filed_crossing_fixture")
class TestAllocateIsOneTransaction:
    def test_a_later_documents_refusal_rolls_back_the_earlier_ones(
        self, request: pytest.FixtureRequest
    ) -> None:
        fx = request.getfixturevalue("filed_crossing_fixture")
        sibling = _january_sibling(fx)
        # one payment, dated inside the FILED January period, covering both
        payment = _receive(fx, date(2024, 1, 5), Decimal("218.00"))  # type: ignore[no-untyped-call]
        _filed_jan_return(fx["org"])  # type: ignore[no-untyped-call]  # the P130 order: filed AFTER the deposit posted

        with pytest.raises(TaxPointFiledPeriodAckRequired):
            PaymentService.allocate(
                org_id=fx["org"].id,
                payment_id=payment.id,
                allocations=[
                    {"document_id": str(sibling.id), "allocated_amount": Decimal("109.00")},
                    {"document_id": str(fx["invoice"].id), "allocated_amount": Decimal("109.00")},
                ],
                acknowledge_filed_period=False,
            )

        assert PaymentAllocation.objects.filter(payment=payment).count() == 0, (
            "the first document's allocation must NOT survive the second "
            "document's refusal — the allocate is one unit"
        )
        for doc in (sibling, fx["invoice"]):
            doc.refresh_from_db()
            assert doc.amount_paid == Decimal("0.0000"), doc.document_number

    def test_the_acknowledged_retry_applies_every_allocation(
        self, request: pytest.FixtureRequest
    ) -> None:
        """The positive control: with the acknowledgement the same
        two-document allocate lands both rows."""
        fx = request.getfixturevalue("filed_crossing_fixture")
        sibling = _january_sibling(fx)
        payment = _receive(fx, date(2024, 1, 5), Decimal("218.00"))  # type: ignore[no-untyped-call]
        _filed_jan_return(fx["org"])  # type: ignore[no-untyped-call]  # filed AFTER the deposit posted
        PaymentService.allocate(
            org_id=fx["org"].id,
            payment_id=payment.id,
            allocations=[
                {"document_id": str(sibling.id), "allocated_amount": Decimal("109.00")},
                {"document_id": str(fx["invoice"].id), "allocated_amount": Decimal("109.00")},
            ],
            acknowledge_filed_period=True,
        )
        assert PaymentAllocation.objects.filter(payment=payment).count() == 2
