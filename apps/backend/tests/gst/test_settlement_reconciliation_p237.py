"""P237 / Leg C (M05's audit-recommended minimum — the settlement
reconciliation floor; the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P237.md``).

The pre-fix posture (LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06):

- ``pay_return`` validates state (FILED/AMENDED only), one-shot
  (``paid_at IS NULL``), positivity, and the non-future date — but
  never reconciles the tendered amount to the FILED liability: the
  reports' executed case recorded a S$0.01 payment against a
  S$81.00 Box 8 as one-shot settled evidence (audit, payable, and
  cash records diverge without an explicit exception state).

The fix this wave (the reports' own floor — "At minimum reject
mismatches pending that redesign"): the liability is the FILED
``box8_net_gst`` (== Box 18 above DRAFT, the DB CHECK identity the
UI payment dialog itself presents as the default amount); a
positive-liability return accepts EXACTLY that amount (the
full-settlement record the one-shot seam models); a tendered
mismatch answers the TYPED ``settlement_amount_mismatch`` carrying
both numbers; a zero-liability or refund-position (negative Box 8)
FILED row answers the TYPED ``nothing_payable`` (no payment
evidence applies — the refund flows IRAS-side). The append-only
allocation ledger (partial/over/refund states, idempotency keys,
controlled corrections) stays REGISTERED — its own schema-rung
wave.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _filed_f5(test_organisation: Organisation, box8: str) -> GSTReturn:
    """A FILED F5 for Jan 2026 at the given net-GST liability (the
    derived-box CHECKs hold: box8 == box6-box7, box18 == box8)."""
    box8d = Decimal(box8)
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=box8d,
        box8_net_gst=box8d,
        box18_net_gst_copy=box8d,
        box20_total_tax=box8d,
    )


def _pay(row: GSTReturn, amount: str, actor: AppUser) -> GSTReturn:
    return GSTReturnService.pay_return(
        org_id=row.org_id,
        return_id=row.id,
        actor_id=actor.id,
        payment_date=date(2026, 2, 15),
        payment_amount=Decimal(amount),
        payment_reference="GIRO-P237",
    )


class TestTheReconciliationFloorP237:
    def test_c1_the_mismatched_amount_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """THE RED row (the reports' executed case, the S$900 shape):
        a S$0.01 tender against a S$900.00 filed liability → the
        TYPED ``settlement_amount_mismatch`` carrying both numbers —
        never a one-shot 'settled' record on a nominal amount."""
        row = _filed_f5(test_organisation, "900.00")
        with pytest.raises(ValidationError) as raised:
            _pay(row, "0.01", test_user)
        assert raised.value.code == "settlement_amount_mismatch"
        message = str(raised.value)
        assert "900.00" in message, "the filed liability rides the refusal"
        assert "0.01" in message, "the tendered amount rides the refusal"
        row.refresh_from_db()
        assert row.paid_at is None, "the mismatched payment never lands"

    def test_c2_the_exact_liability_payment_records(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The full-settlement record: the exact Box 8 amount files
        the three stamps (the corpus's own shape — box8=900.00/pay
        900.00, the UI dialog's default amount)."""
        row = _filed_f5(test_organisation, "900.00")
        paid = _pay(row, "900.00", test_user)
        assert paid.paid_at is not None
        assert paid.payment_amount == Decimal("900.0000")

    def test_c3_a_zero_liability_row_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A zero-net-GST FILED row owes nothing — payment evidence
        does not apply (the TYPED ``nothing_payable``)."""
        row = _filed_f5(test_organisation, "0.00")
        with pytest.raises(ValidationError) as raised:
            _pay(row, "0.01", test_user)
        assert raised.value.code == "nothing_payable"
        row.refresh_from_db()
        assert row.paid_at is None

    def test_c4_a_refund_position_row_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A negative-net-GST (refund position) FILED row: IRAS owes
        the operator — a payment record is evidence of money paid TO
        IRAS and never applies (the TYPED ``nothing_payable``; the
        refund flows IRAS-side)."""
        row = _filed_f5(test_organisation, "-81.00")
        with pytest.raises(ValidationError) as raised:
            _pay(row, "0.01", test_user)
        assert raised.value.code == "nothing_payable"

    def test_c5_the_one_shot_gate_still_governs_after_a_full_payment(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The standing one-shot doctrine is unchanged: after the
        exact-liability payment records, a second payment (even the
        same amount) is the one-shot refusal — never a silent
        overwrite."""
        row = _filed_f5(test_organisation, "900.00")
        _pay(row, "900.00", test_user)
        with pytest.raises(ValidationError) as raised:
            _pay(row, "900.00", test_user)
        assert "one payment per return" in str(raised.value).lower()

    def test_c6_the_positive_amount_gate_precedes_the_reconciliation(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A non-positive tender on a positive-liability row keeps
        the standing positivity refusal (the pre-existing gate's own
        copy — the reconciliation never sees a non-positive amount)."""
        row = _filed_f5(test_organisation, "900.00")
        with pytest.raises(ValidationError) as raised:
            _pay(row, "0", test_user)
        assert getattr(raised.value, "code", None) != "settlement_amount_mismatch"
        assert "positive" in str(raised.value).lower()
