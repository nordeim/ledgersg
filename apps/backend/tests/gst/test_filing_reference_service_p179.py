"""P179 / Leg K (audit report 1's AUD-10 — the service layer accepts a
blank ``filing_reference``):

P176 made the reference required at the API serializer; the service
still ran ``iras_confirmation = filing_reference or ""`` — a
CLI/Celery/shell caller passing ``""`` (or whitespace) bypassed the
evidence rule and filed a statutory record with an empty myTax
acknowledgement.

The fix (the auditors' "enforce non-empty at the service boundary"):
a PROVIDED-but-blank reference refuses typed at the service seam. The
``None`` default stays the P176 registered doctrine's internal-caller
contract ("internal callers and the test corpus construct filings
directly; the API boundary is the operator-facing contract") — a blank
string is never legitimate; the null default is the corpus's own
shape, and the API view's serializer never passes it.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


def _computed_return(org) -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 6, 1),
        period_end=date(2024, 6, 30),
        filing_due_date=date(2024, 6, 30) + timedelta(days=30),
        status="COMPUTED",
        computed_at=timezone.now(),
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )


class TestTheFilingReferenceBoundaryP179:
    def test_an_empty_reference_is_refused_typed(self, test_organisation, test_user) -> None:
        """RED at base: a PROVIDED empty string never lands in the
        statutory record's iras_confirmation."""
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError) as err:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
                filing_reference="",
            )
        assert "filing_reference" in str(err.value), "the field is named"
        ret.refresh_from_db()
        assert ret.status == "COMPUTED", "the gate precedes the write"

    def test_a_whitespace_reference_is_refused_typed(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The whitespace-only shape of the same hole."""
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError):
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
                filing_reference="   ",
            )

    def test_a_real_reference_files(self, test_organisation, test_user) -> None:
        """The honest guard: the compliant path (a real myTax
        acknowledgement) still files."""
        ret = _computed_return(test_organisation)
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
            filing_reference="ACK-2026-06-12345",
        )
        assert filed.status == "FILED"
        assert filed.iras_confirmation == "ACK-2026-06-12345"
