"""P149 / Leg A — the payment rung (audit 1's M-10 / audit report _3's
F-13, the registered completion of the P148 product call).

The P148 drop removed the honest-stub family ("a route that can
never succeed is a lie in the API contract") and its removal pin said
the payment rung's tests RETURN with the real implementation. This is
that rung: the payment columns ship (``gst.return`` gains ``paid_at``,
``payment_amount``, ``payment_reference`` — schema v1.2.38,
column-only), the service restores at the dropped path under the
``file_return`` template (``select_for_update`` + the typed gates +
the step-up seam), the route family returns, and this arrival suite
replaces ``tests/gst/test_pay_stub_dropped_p148.py`` (removed — its
contract is fulfilled).
"""

import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, TotpDevice
from apps.gst.services import GSTReturnService
from common.exceptions import MfaStepUpRequired, ValidationError

pytestmark = pytest.mark.django_db


@pytest.fixture
def filed_return(test_organisation) -> GSTReturn:
    """A FILED F5 return for Jan 2026 (direct ORM — the filing path is
    not under test here; the period row is the substrate). The box
    figures satisfy the derived-box CHECKs."""
    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="FILED",
        box1_std_rated_supplies=Decimal("10000.0000"),
        box4_total_supplies=Decimal("10000.0000"),
        box6_output_tax=Decimal("900.0000"),
        box8_net_gst=Decimal("900.0000"),
        box18_net_gst_copy=Decimal("900.0000"),
        box20_total_tax=Decimal("900.0000"),
    )


def _pay(gst_return, amount="900.00", reference="GIRO-2026-01", when=None):
    return GSTReturnService.pay_return(
        org_id=gst_return.org_id,
        return_id=gst_return.id,
        actor_id=gst_return.org.users_first_of_type("OWNER")
        if hasattr(gst_return.org, "users_first_of_type")
        else None,
        payment_date=when or date(2026, 2, 15),
        payment_amount=Decimal(amount),
        payment_reference=reference,
    )


class TestThePaymentRungP149:
    def test_the_filed_return_payment_records(self, filed_return, test_user):
        """The happy path: the payment evidence lands on the FILED row —
        the three stamps the statutory record was missing."""
        row = GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            payment_date=date(2026, 2, 15),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-2026-01",
        )
        row.refresh_from_db()
        assert row.paid_at is not None, "the settlement stamp lands"
        assert row.payment_amount == Decimal("900.0000")
        assert row.payment_reference == "GIRO-2026-01"
        assert row.status == "FILED", "the payment never mutates the lifecycle"

    def test_only_a_filed_return_is_payable(self, test_organisation) -> None:
        """A COMPUTED return refuses (the payment is evidence against
        the FILED statutory record — compute → review → file → pay)."""
        computed = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="COMPUTED",
            box1_std_rated_supplies=Decimal("10000.0000"),
            box4_total_supplies=Decimal("10000.0000"),
            box6_output_tax=Decimal("900.0000"),
            box8_net_gst=Decimal("900.0000"),
            box18_net_gst_copy=Decimal("900.0000"),
            box20_total_tax=Decimal("900.0000"),
        )
        with pytest.raises(ValidationError, match="FILED"):
            _pay(computed)
        computed.refresh_from_db()
        assert computed.paid_at is None

    def test_the_payment_is_one_shot(self, filed_return, test_user):
        """A second payment refuses (the typed 409 shape — the amendment
        path is the remedy, never a silent overwrite)."""
        GSTReturnService.pay_return(
            org_id=filed_return.org_id,
            return_id=filed_return.id,
            actor_id=test_user.id,
            payment_date=date(2026, 2, 15),
            payment_amount=Decimal("900.00"),
            payment_reference="GIRO-2026-01",
        )
        with pytest.raises(ValidationError, match="already"):
            _pay(filed_return, reference="GIRO-2026-01-B")
        filed_return.refresh_from_db()
        assert filed_return.payment_reference == "GIRO-2026-01", (
            "the first payment's evidence stands"
        )

    def test_the_amount_must_be_positive(self, filed_return):
        """A zero/negative amount refuses at ENTRY (the serializer's own
        gate is the consumer's; the service's is the seam's)."""
        with pytest.raises(ValidationError, match="positive"):
            _pay(filed_return, amount="0.00")

    def test_the_step_up_gate_rides_the_seam(
        self, filed_return, test_user
    ):
        """The MFA-enabled actor needs the fresh window before the
        payment evidence lands (the GitHub-sudo pattern, scope
        'gst_payment')."""
        TotpDevice.objects.create(
            user=test_user, secret="seed", confirmed_at=timezone.now()
        )
        with pytest.raises(MfaStepUpRequired):
            GSTReturnService.pay_return(
                org_id=filed_return.org_id,
                return_id=filed_return.id,
                actor_id=test_user.id,
                payment_date=date(2026, 2, 15),
                payment_amount=Decimal("900.00"),
                payment_reference="GIRO-2026-01",
            )
        filed_return.refresh_from_db()
        assert filed_return.paid_at is None, "the gate precedes the write"


class TestTheRouteFamilyRestoredP149:
    """The P148 removal pin's replacement: the family is BACK with the
    real semantics (source pins)."""

    def test_the_url_and_view_and_serializer_are_back(self) -> None:
        urls = (Path("apps/gst/urls.py")).read_text(encoding="utf-8")
        assert "returns/<uuid:return_id>/pay/" in urls, "the dropped path returns"
        views = (Path("apps/gst/views.py")).read_text(encoding="utf-8")
        assert "class GSTReturnPayView" in views
        serializers = (Path("apps/gst/serializers.py")).read_text(encoding="utf-8")
        assert "class GSTReturnPaymentSerializer" in serializers
        service = (
            Path("apps/gst/services/return_service.py")
        ).read_text(encoding="utf-8")
        assert "def pay_return" in service
        # the conditional write + the gates ride the service body
        body = re.search(
            r"def pay_return.*?(?=\n    @staticmethod|\n\ndef |\Z)",
            service, re.S,
        ).group(0)
        assert "select_for_update" in body, "the row-lock template"
        assert "paid_at IS NULL" in body, "the lost-update-safe conditional write"
        assert 'scope="gst_payment"' in body, "the step-up seam"

    def test_the_model_and_detail_surface_the_payment(self) -> None:
        model = (Path("apps/core/models/gst_return.py")).read_text(encoding="utf-8")
        for field in ("paid_at", "payment_amount", "payment_reference"):
            assert field in model, f"{field} on the model"
        detail = (Path("apps/gst/serializers.py")).read_text(encoding="utf-8")
        assert "paid_at" in detail, "the detail serializer exposes the settlement"
