"""P134 / audit-1 F-01 option (2): the filed-period BLOCKING semantics
(RED-first).

The P130 sprint shipped option (1) whole — the typed warning envelope +
the audit row + the web toast. The audit's own "better" fix (option 2):
"when the target period is locked, keep the tax point in the earliest
open period and record the earlier receipt date separately, **or
require an explicit ``acknowledge_filed_period=true``**."

P134's design call (the P133 §4 register's deliberate product call,
executed): the ACKNOWLEDGEMENT branch, not the earliest-open-period
rewrite — the earlier-of rule is the IRAS statutory rule (the tax point
FOLLOWS the payment; re-dating it to the open period would misstate the
supply date), so the block makes the operator's F7-remedy duty explicit
instead of silently re-dating the supply.

The contract this file pins:
- **the typed 409 refusal** — the unacknowledged crossing allocation
  raises ``TaxPointFiledPeriodAckRequired`` (code
  ``tax_point_filed_period_ack_required``; the details carry the SAME
  disclosure the P130 warning carries: document, moved-to date, the
  filed period) and the endpoint renders the 409 envelope;
- **the rollback pin** — the refused allocation lands NO row and moves
  NO tax point (the transaction rolls back);
- **the acknowledged path** — the flag rides the retry: the move lands,
  the typed warning envelope rides the response, and the audit row
  carries the ``acknowledged: true`` marker (the trail distinguishes
  the acknowledged move from a silent one);
- **both entry surfaces** — the bulk-allocate endpoint carries the
  typed gate; the create-with-allocations path turned out ALREADY
  sealed (the statutory period lock refuses the whole create when the
  payment date sits inside a FILED period — the crossing's own window;
  see TestTheCreatePathTheStatutoryLock's docstring for the full
  anatomy); the flag's create-path plumbing stays as defense-in-depth
  so the service contract is total;
- **the additive contract** — the no-crossing world never requires the
  flag.
"""

from __future__ import annotations

import calendar
import uuid
from datetime import date
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework import status as http_status

from apps.core.models import AuditEventLog, BankAccount, DocumentSequence, InvoiceDocument
from tests.conftest import create_test_contact, mint_refresh

pytestmark = pytest.mark.django_db


def _auth(api_client, user):

    refresh = mint_refresh(user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client


def _receive(fx, payment_date, amount):
    from apps.banking.services import PaymentService

    payload = {
        "contact_id": str(fx["contact"].id),
        "bank_account_id": str(fx["bank"].id),
        "payment_date": payment_date.isoformat(),
        "amount": str(amount),
        "currency": "SGD",
        "exchange_rate": "1.000000",
        "payment_method": "BANK_TRANSFER",
    }
    return PaymentService.create_received(
        org_id=fx["org"].id, data=payload, user_id=fx["user"].id
    )


def _allocate(fx, payment, document, amount, acknowledge=False):
    from apps.banking.services import PaymentService

    return PaymentService.allocate(
        org_id=fx["org"].id,
        payment_id=payment.id,
        allocations=[{"document_id": str(document.id), "allocated_amount": amount}],
        acknowledge_filed_period=acknowledge,
    )


def _filed_jan_return(org):
    from apps.core.models import GSTReturn

    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 28),
        status="FILED",
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=Decimal("900.0000"),
        box8_net_gst=Decimal("900.0000"),
        box18_net_gst_copy=Decimal("900.0000"),
        box20_total_tax=Decimal("900.0000"),
    )


@pytest.fixture
def filed_crossing_fixture(
    test_organisation, test_user, test_accounts, test_fiscal_period
):
    """The P130 crossing substrate (the same world: an approved SALES
    invoice issued 2024-02-10, its deposit payment landing 2024-01-05
    inside a FILED January return)."""
    from apps.core.models import FiscalPeriod

    org = test_organisation
    for doc_type, prefix in [
        ("SALES_INVOICE", "INV-"),
        ("SALES_CREDIT_NOTE", "CN-"),
        ("PAYMENT_RECEIVED", "PAY-"),
        ("PAYMENT_MADE", "PAYM-"),
    ]:
        DocumentSequence.objects.get_or_create(
            org=org, document_type=doc_type, defaults={"prefix": prefix, "next_number": 1}
        )
    fy = test_fiscal_period.fiscal_year
    FiscalPeriod.objects.create(
        org=org, fiscal_year=fy, label="February 2024", period_number=2,
        start_date=date(2024, 2, 1), end_date=date(2024, 2, 29), is_open=True,
    )
    FiscalPeriod.objects.create(
        org=org, fiscal_year=fy, label="March 2024", period_number=3,
        start_date=date(2024, 3, 1), end_date=date(2024, 3, 31), is_open=True,
    )
    _today = timezone.localdate()
    FiscalPeriod.objects.create(
        org=org, fiscal_year=fy, label=f"Today {_today.year}",
        period_number=4,
        start_date=_today.replace(day=1),
        # P324/M-4 (r5): the month-end form — a day-28 period end
        # fails on the 29th-31st (today falls outside the period).
        end_date=_today.replace(
            day=calendar.monthrange(_today.year, _today.month)[1]
        ),
        is_open=True,
    )
    bank = BankAccount.objects.create(
        org=org,
        gl_account=test_accounts["1200"],
        account_name="P134 Ack Bank",
        bank_name="Test Bank",
        account_number=f"001-{uuid.uuid4().int % 100000:05d}",
        currency="SGD",
        paynow_type=None,
        is_active=True,
    )
    contact = create_test_contact(org, is_customer=True)
    invoice = InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        contact=contact,
        document_number=f"INV-P134-{uuid.uuid4().hex[:6]}",
        issue_date=date(2024, 2, 10),
        due_date=date(2024, 3, 10),
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        amount_paid=Decimal("0.0000"),
    )
    return {
        "org": org,
        "user": test_user,
        "accounts": test_accounts,
        "bank": bank,
        "contact": contact,
        "invoice": invoice,
    }


# ---------------------------------------------------------------------------
# 1. the refusal — the typed 409 + the rollback pin
# ---------------------------------------------------------------------------


class TestTheUnacknowledgedRefusal:
    def test_the_service_raises_the_typed_refusal(self, filed_crossing_fixture):
        """RED: the unacknowledged crossing raises
        TaxPointFiledPeriodAckRequired — NOT the silent move."""
        from common.exceptions import TaxPointFiledPeriodAckRequired

        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        with pytest.raises(TaxPointFiledPeriodAckRequired) as excinfo:
            _allocate(fx, payment, fx["invoice"], Decimal("109.00"))
        details = excinfo.value.details
        assert excinfo.value.code == "tax_point_filed_period_ack_required"
        assert details["document_number"] == fx["invoice"].document_number, details
        assert details["tax_point_moved_to"] == "2024-01-05", details
        assert details["filed_period"]["status"] == "FILED", details
        assert details["filed_period"]["period_start"] == "2024-01-01", details

    def test_the_refused_allocation_lands_nothing(self, filed_crossing_fixture):
        """RED: the rollback pin — no allocation row, no document
        recompute, no tax-point move (the transaction rolls back whole)."""
        from apps.core.models import PaymentAllocation

        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        from common.exceptions import TaxPointFiledPeriodAckRequired

        with pytest.raises(TaxPointFiledPeriodAckRequired):
            _allocate(fx, payment, fx["invoice"], Decimal("109.00"))

        assert not PaymentAllocation.objects.filter(payment=payment).exists(), (
            "the refused allocation must land NO row"
        )
        fx["invoice"].refresh_from_db()
        assert fx["invoice"].tax_point_date is None, (
            "the refused allocation must move NO tax point"
        )
        assert fx["invoice"].amount_paid == Decimal("0.0000")

    def test_the_endpoint_renders_the_typed_409(
        self, api_client, filed_crossing_fixture
    ):
        """RED: the POST /allocate/ envelope is the 409 refusal with the
        disclosure in details (the refusal IS the disclosure)."""
        fx = filed_crossing_fixture
        _auth(api_client, fx["user"])
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        url = f"/api/v1/{fx['org'].id}/banking/payments/{payment.id}/allocate/"
        response = api_client.post(
            url,
            {
                "allocations": [
                    {
                        "document_id": str(fx["invoice"].id),
                        "allocated_amount": "109.00",
                    }
                ]
            },
            format="json",
        )
        assert response.status_code == http_status.HTTP_409_CONFLICT, (
            response.data
        )
        body = response.json() if hasattr(response, "json") else response.data
        if isinstance(body, (bytes, str)):
            import json as _json

            body = _json.loads(body)
        error = body.get("error", {})
        assert error.get("code") == "tax_point_filed_period_ack_required", body
        details = error.get("details", {})
        assert details.get("document_number") == fx["invoice"].document_number, body
        assert details.get("tax_point_moved_to") == "2024-01-05", body
        assert details.get("filed_period", {}).get("status") == "FILED", body


# ---------------------------------------------------------------------------
# 2. the acknowledged path — the move + the warning + the audit marker
# ---------------------------------------------------------------------------


class TestTheAcknowledgedPath:
    def test_the_acknowledged_allocation_lands_the_move_and_warning(
        self, filed_crossing_fixture
    ):
        """RED: the flag rides the retry — the allocation lands, the
        typed warning envelope rides the result (the P130 surface), and
        the audit row carries the acknowledged marker."""
        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        result = _allocate(
            fx, payment, fx["invoice"], Decimal("109.00"), acknowledge=True
        )

        warnings = getattr(result, "tax_point_warnings", None)
        assert warnings and warnings[0]["code"] == "tax_point_crosses_filed_return"
        fx["invoice"].refresh_from_db()
        assert fx["invoice"].tax_point_date == date(2024, 1, 5)

    def test_the_acknowledged_audit_row_carries_the_marker(
        self, filed_crossing_fixture
    ):
        """RED: the audit row's new_data carries ``acknowledged: true``
        (the trail distinguishes the acknowledged move from a silent
        one — the operator explicitly confirmed the F7 duty)."""
        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        _allocate(fx, payment, fx["invoice"], Decimal("109.00"), acknowledge=True)

        rows = AuditEventLog.objects.filter(
            entity_schema="banking",
            entity_table="payment",
            entity_id=payment.id,
            new_data__operation="TAX_POINT_MOVE_INTO_FILED_PERIOD",
        )
        assert rows.count() == 1, "the acknowledged crossing writes the audit row"
        nd = rows.first().new_data
        assert nd.get("acknowledged") is True, nd

    def test_the_acknowledged_endpoint_round_trip(
        self, api_client, filed_crossing_fixture
    ):
        """RED: the endpoint accepts the flag and answers 200 with the
        warnings envelope."""
        fx = filed_crossing_fixture
        _auth(api_client, fx["user"])
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        url = f"/api/v1/{fx['org'].id}/banking/payments/{payment.id}/allocate/"
        response = api_client.post(
            url,
            {
                "acknowledge_filed_period": True,
                "allocations": [
                    {
                        "document_id": str(fx["invoice"].id),
                        "allocated_amount": "109.00",
                    }
                ],
            },
            format="json",
        )
        assert response.status_code == http_status.HTTP_200_OK, response.data
        body = response.json() if hasattr(response, "json") else response.data
        if isinstance(body, (bytes, str)):
            import json as _json

            body = _json.loads(body)
        assert body.get("warnings"), body


# ---------------------------------------------------------------------------
# 3. the create-with-allocations path — the statutory-lock discovery
# ---------------------------------------------------------------------------


class TestTheCreatePathTheStatutoryLock:
    """The P134 §0 premise ("the CREATE path can move a tax point into a
    filed period — a bypass hole") is FALSE at today's tree, and this
    suite pins WHY as the contract: the payment's creation entry posts
    at entry_date = payment_date (payment_service.py::
    _create_payment_journal_entry), and JournalService.create_entry
    refuses EVERY entry dated inside a FILED/AMENDED period (the
    assert_not_gst_locked first line of defence). The crossing target IS
    the payment date and the crossing helper's window predicate is
    IDENTICAL to the lock's — any world where the crossing would fire
    on the CREATE path is a world where the creation already refused.
    The CREATE path's block is the statutory lock itself (the earlier,
    STRONGER gate): the whole create rolls back — no orphaned payment
    (the P16/BE-M4 atomicity holds through the refusal).

    The acknowledge flag does NOT bypass the statutory lock — the
    acknowledgement is the F7-duty confirmation for the BULK-allocate
    crossing on a PRE-EXISTING payment (created while the period was
    open, return filed after — the P130 sequence), not a back-dating
    license for new postings into locked periods. The flag's
    create-path plumbing (create_*_with_allocations reads it and
    passes it through to allocate) is defense-in-depth: the service
    contract stays TOTAL — any future call path that CAN reach a
    crossing gets the same typed gate."""

    def _create_payload(self, fx, payment_date, amount, acknowledge=None):
        payload = {
            "contact_id": str(fx["contact"].id),
            "bank_account_id": str(fx["bank"].id),
            "payment_date": payment_date.isoformat(),
            "amount": str(amount),
            "currency": "SGD",
            "exchange_rate": "1.000000",
            "payment_method": "BANK_TRANSFER",
            "allocations": [
                {
                    "document_id": str(fx["invoice"].id),
                    "allocated_amount": str(amount),
                }
            ],
        }
        if acknowledge is not None:
            payload["acknowledge_filed_period"] = acknowledge
        return payload

    def test_the_crossing_world_create_refuses_whole_no_orphan(
        self, filed_crossing_fixture
    ):
        """The filed-world create refuses WHOLE — the statutory period
        lock (the earlier, stronger gate) rolls the payment + its entry
        + the allocation leg back together: no orphaned payment (the
        P16/BE-M4 atomicity held through the refusal)."""
        from apps.banking.services import PaymentService
        from apps.core.models import Payment
        from common.exceptions import ValidationError as LedgerSGValidationError

        fx = filed_crossing_fixture
        _filed_jan_return(fx["org"])
        with pytest.raises(LedgerSGValidationError) as excinfo:
            PaymentService.create_received_with_allocations(
                org_id=fx["org"].id,
                data=self._create_payload(fx, date(2024, 1, 5), Decimal("109.00")),
                user_id=fx["user"].id,
            )
        assert "GST-locked" in str(excinfo.value.message), excinfo.value.message
        assert not Payment.objects.filter(
            org=fx["org"], contact=fx["contact"]
        ).exists(), "the refused create must leave NO orphaned payment"

    def test_the_acknowledged_flag_does_not_bypass_the_statutory_lock(
        self, filed_crossing_fixture
    ):
        """The acknowledgement is the F7-duty confirmation for the
        bulk-allocate crossing on a pre-existing payment — NOT a
        back-dating license: the acknowledged create into a locked
        period refuses exactly the same."""
        from apps.banking.services import PaymentService
        from apps.core.models import Payment
        from common.exceptions import ValidationError as LedgerSGValidationError

        fx = filed_crossing_fixture
        _filed_jan_return(fx["org"])
        with pytest.raises(LedgerSGValidationError):
            PaymentService.create_received_with_allocations(
                org_id=fx["org"].id,
                data=self._create_payload(
                    fx, date(2024, 1, 5), Decimal("109.00"), acknowledge=True
                ),
                user_id=fx["user"].id,
            )
        assert not Payment.objects.filter(
            org=fx["org"], contact=fx["contact"]
        ).exists(), "the acknowledged create into a locked period lands nothing"

    def test_the_receive_endpoint_renders_the_lock_refusal(
        self, api_client, filed_crossing_fixture
    ):
        """The POST /payments/receive/ endpoint renders the statutory
        refusal through the typed envelope (400 validation_error, the
        GST-lock message) — the wire-visible half of the same doctrine."""
        fx = filed_crossing_fixture
        _auth(api_client, fx["user"])
        _filed_jan_return(fx["org"])
        url = f"/api/v1/{fx['org'].id}/banking/payments/receive/"
        response = api_client.post(
            url, self._create_payload(fx, date(2024, 1, 5), Decimal("109.00")),
            format="json",
        )
        assert response.status_code == http_status.HTTP_400_BAD_REQUEST, response.data
        body = response.json() if hasattr(response, "json") else response.data
        if isinstance(body, (bytes, str)):
            import json as _json

            body = _json.loads(body)
        error = body.get("error", {})
        assert error.get("code") == "validation_error", body
        assert "GST-locked" in error.get("message", ""), body


# ---------------------------------------------------------------------------
# 4. the additive contract — the no-crossing world
# ---------------------------------------------------------------------------


class TestTheAdditiveContract:
    def test_the_no_crossing_world_never_requires_the_flag(
        self, filed_crossing_fixture
    ):
        """The additive contract: without a crossing the flag is never
        required (the current behavior byte-identical)."""
        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 3, 1), Decimal("109.00"))
        result = _allocate(fx, payment, fx["invoice"], Decimal("109.00"))
        assert not getattr(result, "tax_point_warnings", None)

    def test_the_serializers_accept_the_optional_flag(
        self, filed_crossing_fixture
    ):
        """The three wire surfaces carry the optional boolean —
        BulkAllocationSerializer + PaymentReceiveSerializer (the make
        twin shares the field by construction)."""
        from apps.banking.serializers.allocation import BulkAllocationSerializer
        from apps.banking.serializers.payment import PaymentReceiveSerializer

        fx = filed_crossing_fixture
        bulk = BulkAllocationSerializer(
            data={
                "payment_id": str(uuid.uuid4()),  # existence checked at validate
                "allocations": [],
            },
            context={"org_id": str(fx["org"].id)},
        )
        # the field exists on the class (the wire contract's presence)
        assert "acknowledge_filed_period" in bulk.fields, (
            "BulkAllocationSerializer must carry the optional flag"
        )
        receive = PaymentReceiveSerializer(context={"org_id": str(fx["org"].id)})
        assert "acknowledge_filed_period" in receive.fields, (
            "PaymentReceiveSerializer must carry the optional flag"
        )
