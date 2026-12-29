"""P130 / audit-1 F-01: the tax-point filed-period TYPED warning (RED-first).

The audit's finding: when allocating a payment to a sales invoice moves
the supply's tax point back into a FILED/AMENDED return's period, the
invoice's supply and output tax then appear in NO filable return — and
the ONLY signal is a ``logging.warning``: the API response and the UI
carry nothing.

The contract this file pins (the audit's own remedy, option (1)):
- **the typed warning object in the allocation response** — the
  returned payment carries ``tax_point_warnings`` with the move's
  disclosure (code, document, the moved-to date, the filed period);
- **the ``audit.event_log`` row** — the crossing writes an UPDATE row
  on the document (the P108 logging.warning stays — the beat-log
  doctrine: log, don't block);
- **the endpoint response carries the warnings array** (additive —
  the envelope's consumers ignore unknown keys);
- **the inertness pins** — an open-period move (or a later payment)
  carries NO warning and writes NO audit row (the current behavior).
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


def _allocate(fx, payment, document, amount, acknowledge=True):
    from apps.banking.services import PaymentService

    # P134 in-step contract update (the P133 §4 deliberate product
    # call): the crossing now requires the explicit acknowledgement —
    # the P130 surfaces (the warning, the audit row, the move) are
    # pinned on the ACKNOWLEDGED retry; the refusal world is the P134
    # suite's own (test_filed_period_ack_p134.py). The default True
    # keeps every P130 body reading as the P130 world.
    return PaymentService.allocate(
        org_id=fx["org"].id,
        payment_id=payment.id,
        allocations=[{"document_id": str(document.id), "allocated_amount": amount}],
        acknowledge_filed_period=acknowledge,
    )


def _filed_jan_return(org):
    """A FILED F5 covering January 2024 (the P111 convention's box
    figures — satisfying the FILED-status derived-box CHECKs).

    NOTE the ORDER the tests use: the payment is RECEIVED first (its
    deposit entry posts inside the then-open January period), the
    return is filed SECOND — the realistic sequence (the lock guards
    BACK-DATED postings only; the pre-filed rows stand)."""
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
    """The P108 payment substrate inlined + the crossing world: an
    approved SALES invoice issued 2024-02-10 whose deposit payment lands
    on 2024-01-05 — inside a FILED January return. An OPEN fiscal
    period covers today so the deposit-clearing entry posts there (the
    clearing-date convention: today, falling back to the payment date
    only when today has no open period — the fallback would hit the
    filed period's lock)."""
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
    # an open period covering TODAY — the clearing entry's own date
    # convention (timezone.localdate()); the fallback would be the
    # payment date inside the FILED January period.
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
        account_name="P130 Crossing Bank",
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
        document_number=f"INV-P130-{uuid.uuid4().hex[:6]}",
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
# 1. the RED rows — the typed warning object + the audit row
# ---------------------------------------------------------------------------


class TestTheTaxPointFiledPeriodWarning:
    def test_the_allocation_carries_the_typed_warning(self, filed_crossing_fixture):
        """THE audit row: a pre-invoice payment landing inside a FILED
        return — the allocate return carries the typed warning object
        (currently: the payment instance carries NOTHING — the
        logging.warning is the only signal)."""
        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])  # filed AFTER the deposit posted
        result = _allocate(fx, payment, fx["invoice"], Decimal("109.00"))

        warnings = getattr(result, "tax_point_warnings", None)
        assert warnings, "the allocate result must carry the typed warning"
        assert len(warnings) == 1, warnings
        w = warnings[0]
        assert w["code"] == "tax_point_crosses_filed_return", w
        assert w["document_id"] == str(fx["invoice"].id), w
        assert w["document_number"] == fx["invoice"].document_number, w
        assert w["tax_point_moved_to"] == "2024-01-05", w
        filed = w["filed_period"]
        assert filed["period_start"] == "2024-01-01", w
        assert filed["period_end"] == "2024-01-31", w
        assert filed["status"] == "FILED", w

    def test_the_crossing_writes_the_audit_row(self, filed_crossing_fixture):
        """The audit's own ask: "write an audit.event_log row" — the
        crossing emission on the document (currently: ZERO rows — the
        logging-only gap)."""
        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        before = AuditEventLog.objects.count()
        _allocate(fx, payment, fx["invoice"], Decimal("109.00"))

        rows = AuditEventLog.objects.filter(
            entity_schema="banking",
            entity_table="payment",
            entity_id=payment.id,
            action="UPDATE",
            new_data__operation="TAX_POINT_MOVE_INTO_FILED_PERIOD",
        )
        assert rows.count() == 1, (
            f"the crossing must write exactly one payment audit row "
            f"(before={before}, found={rows.count()})"
        )
        nd = rows.first().new_data
        assert nd["document_id"] == str(fx["invoice"].id), nd
        assert nd["tax_point_moved_to"] == "2024-01-05", nd
        assert nd["filed_period"]["period_start"] == "2024-01-01", nd

    def test_the_move_itself_still_happens(self, filed_crossing_fixture):
        """The P108 doctrine pin, P134-anchored: the acknowledged move
        NEVER blocks (a statutory timing nuance must not block cash
        settlement — the acknowledgement makes the operator's F7 duty
        explicit; it does NOT re-introduce a silent move) — the tax
        point still lands at the payment date."""
        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        _allocate(fx, payment, fx["invoice"], Decimal("109.00"))

        fx["invoice"].refresh_from_db()
        assert fx["invoice"].tax_point_date == date(2024, 1, 5)


# ---------------------------------------------------------------------------
# 2. the inertness pins — the open-period + later-payment truths
# ---------------------------------------------------------------------------


class TestTheWarningInertness:
    def test_open_period_move_carries_no_warning_no_audit_row(
        self, filed_crossing_fixture
    ):
        """The same move inside an OPEN period (no FILED return): no
        warning, no audit row (the current behavior preserved)."""
        fx = filed_crossing_fixture
        # the payment lands in the OPEN February period, before the
        # invoice's own issue date late February
        fx["invoice"].issue_date = date(2024, 2, 25)
        fx["invoice"].save()
        payment = _receive(fx, date(2024, 2, 10), Decimal("109.00"))
        result = _allocate(fx, payment, fx["invoice"], Decimal("109.00"))

        assert not getattr(result, "tax_point_warnings", None), (
            "an open-period move carries no warning"
        )
        assert not AuditEventLog.objects.filter(
            entity_table="payment",
            new_data__operation="TAX_POINT_MOVE_INTO_FILED_PERIOD",
        ).exists(), "an open-period move writes no audit row"

    def test_a_later_payment_never_warns(self, filed_crossing_fixture):
        """The post-invoice payment (the normal order): no move, no
        warning — the F-01 seam is inert."""
        fx = filed_crossing_fixture
        payment = _receive(fx, date(2024, 3, 1), Decimal("109.00"))
        result = _allocate(fx, payment, fx["invoice"], Decimal("109.00"))

        assert not getattr(result, "tax_point_warnings", None)
        assert not AuditEventLog.objects.filter(
            entity_table="payment",
            new_data__operation="TAX_POINT_MOVE_INTO_FILED_PERIOD",
        ).exists()


# ---------------------------------------------------------------------------
# 3. the endpoint leg — the response envelope
# ---------------------------------------------------------------------------


class TestTheAllocateEndpointWarning:
    def test_the_endpoint_response_carries_the_warnings_array(
        self, api_client, filed_crossing_fixture
    ):
        """The audit's remedy: "Return a typed warning object in the
        allocation response" — the POST /payments/{id}/allocate/
        envelope gains the additive ``warnings`` key (currently: the
        envelope carries only the serialized payment)."""

        fx = filed_crossing_fixture
        _auth(api_client, fx["user"])
        payment = _receive(fx, date(2024, 1, 5), Decimal("109.00"))
        _filed_jan_return(fx["org"])
        url = f"/api/v1/{fx['org'].id}/banking/payments/{payment.id}/allocate/"
        response = api_client.post(
            url,
            {
                # P134 in-step contract update: the crossing retry
                # carries the acknowledgement (the refusal world is
                # the P134 suite's own).
                "acknowledge_filed_period": True,
                "allocations": [
                    {
                        "document_id": str(fx["invoice"].id),
                        "allocated_amount": "109.00",
                    }
                ]
            },
            format="json",
        )
        assert response.status_code == http_status.HTTP_200_OK, response.data
        body = response.json() if hasattr(response, "json") else response.data
        if isinstance(body, (bytes, str)):
            import json as _json

            body = _json.loads(body)
        warnings = body.get("warnings")
        assert warnings, f"the endpoint envelope must carry warnings: {body}"
        assert warnings[0]["code"] == "tax_point_crosses_filed_return", warnings
        assert warnings[0]["tax_point_moved_to"] == "2024-01-05", warnings

    def test_the_no_warning_response_carries_no_warnings_key(
        self, api_client, filed_crossing_fixture
    ):
        """The additive shape: no crossing → no warnings key (the
        envelope stays byte-compatible for the no-warning consumers)."""
        from apps.banking.services import PaymentService  # noqa: F401 — the module check

        fx = filed_crossing_fixture
        _auth(api_client, fx["user"])
        payment = _receive(fx, date(2024, 3, 1), Decimal("109.00"))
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
        assert response.status_code == http_status.HTTP_200_OK, response.data
        body = response.json() if hasattr(response, "json") else response.data
        if isinstance(body, (bytes, str)):
            import json as _json

            body = _json.loads(body)
        assert not body.get("warnings"), body
