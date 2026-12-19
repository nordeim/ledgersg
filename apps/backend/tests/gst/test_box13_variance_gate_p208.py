"""P208/GST — the Box-13 variance gate + the BCRS deposit guard
(F-06, the 2026-12-13 audit report 1's Low).

The audit's live evidence: a BCRS deposit line (S$200, GST-exempt as
designed) posted to account 4000 (Sales Revenue); the compute raised
the honest warning — "Box 13 diverges from the document-sum basis by
200.00 — pass the REVIEWED transition to attest the figures" — and
the auditor then FILED STRAIGHT FROM COMPUTED with the FILED record
carrying the overstated Box 13. Two defects in one row: the deposit
landed in a P&L account (a BCRS deposit is a liability movement,
never revenue), and the warning that demanded review never gated.

The audit's remedy: "refuse (or force a liability-account default for)
``is_bcrs_deposit`` lines posted to REVENUE-type accounts; require
REVIEWED when ``box13_gl_variance != 0``."

This suite pins:

1. the BCRS deposit line on a REVENUE account REFUSES (the typed
   field error naming the class + the liability remedy);
2. the BCRS deposit line on a liability account passes (the honest
   posting);
3. a plain (non-BCRS) revenue line passes untouched (zero regression
   — the revenue family is the ordinary invoice line);
4. the BCRS line on an OTHER_INCOME account refuses too (the Box-13
   GL basis's own pair — the repo's definition of "revenue-type");
5. the COMPUTED-with-variance filing REFUSES with the typed
   ``box13_variance_review_required``;
6. the REVIEWED-with-variance filing PASSES (the review transition IS
   the attestation the warning always asked for);
7. the zero-variance COMPUTED filing passes (the gate fires only on
   the nonzero variance — the audit's own remedy shape).
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import Account, AppUser, Organisation
    from apps.invoicing.serializers import InvoiceLineCreateSerializer

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _line_serializer(data: dict[str, Any]) -> InvoiceLineCreateSerializer:
    """Run the line serializer's full validation (the P14 surface)."""
    from apps.invoicing.serializers import InvoiceLineCreateSerializer

    serializer = InvoiceLineCreateSerializer(data=data)
    return serializer


def _base_return(
    org: Any, *, status: str, variance: Decimal
) -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 3, 2),
        status=status,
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
        box13_gl_variance=variance,
    )


# ---------------------------------------------------------------------------
# the BCRS deposit guard
# ---------------------------------------------------------------------------


class TestBcrsDepositGuardP208:
    def test_d1_the_bcrs_line_on_revenue_refuses(
        self, test_accounts: dict[str, Account]
    ) -> None:
        """Row 1 (the audit's exact repro): an ``is_bcrs_deposit`` line
        whose account is 4000 Sales Revenue refuses — a BCRS deposit is
        a liability movement, never revenue (the Box-13 overstatement
        class)."""
        serializer = _line_serializer(
            {
                "account_id": str(test_accounts["4000"].id),
                "description": "BCRS deposit",
                "quantity": "1.0000",
                "unit_price": "200.00",
                "tax_code_id": str(uuid.uuid4()),
                "is_bcrs_deposit": True,
            }
        )
        assert not serializer.is_valid(), (
            "the serializer must refuse the deposit-to-revenue line"
        )
        assert "account_id" in serializer.errors, serializer.errors

    def test_d2_the_bcrs_line_on_a_liability_passes(
        self, test_accounts: dict[str, Account]
    ) -> None:
        """Row 2 (the honest posting): an ``is_bcrs_deposit`` line on
        2510 Deposits Received (the liability family) validates."""
        serializer = _line_serializer(
            {
                "account_id": str(test_accounts["2510"].id),
                "description": "BCRS deposit held",
                "quantity": "1.0000",
                "unit_price": "200.00",
                "tax_code_id": str(uuid.uuid4()),
                "is_bcrs_deposit": True,
            }
        )
        assert serializer.is_valid(), serializer.errors

    def test_d3_the_plain_revenue_line_passes(
        self, test_accounts: dict[str, Account]
    ) -> None:
        """Row 3 (zero regression): an ordinary (non-BCRS) revenue
        line validates untouched — the revenue family is the ordinary
        invoice line."""
        serializer = _line_serializer(
            {
                "account_id": str(test_accounts["4000"].id),
                "description": "sales",
                "quantity": "1.0000",
                "unit_price": "200.00",
                "tax_code_id": str(uuid.uuid4()),
                "is_bcrs_deposit": False,
            }
        )
        assert serializer.is_valid(), serializer.errors

    def test_d4_the_bcrs_line_on_other_income_refuses_too(
        self, test_accounts: dict[str, Account]
    ) -> None:
        """Row 4 (the Box-13 basis pair): an ``is_bcrs_deposit`` line
        on 7500 Foreign Exchange Gain (OTHER_INCOME — the repo's own
        Box-13 GL revenue basis includes the pair) refuses
        identically."""
        serializer = _line_serializer(
            {
                "account_id": str(test_accounts["7500"].id),
                "description": "BCRS deposit miscoded",
                "quantity": "1.0000",
                "unit_price": "200.00",
                "tax_code_id": str(uuid.uuid4()),
                "is_bcrs_deposit": True,
            }
        )
        assert not serializer.is_valid(), (
            "the OTHER_INCOME half of the Box-13 basis pair refuses too"
        )


# ---------------------------------------------------------------------------
# the variance gate
# ---------------------------------------------------------------------------


class TestBox13VarianceGateP208:
    def test_d5_the_computed_with_variance_filing_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 5 (the audit's own repro): filing a COMPUTED return
        whose ``box13_gl_variance`` is nonzero REFUSES with the typed
        ``box13_variance_review_required`` — the review transition is
        the attestation the warning always asked for."""
        org = test_organisation
        ret = _base_return(
            org, status="COMPUTED", variance=Decimal("200.00")
        )

        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert excinfo.value.code == "box13_variance_review_required"

    def test_d6_the_reviewed_with_variance_files(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 6 (the attestation path): a REVIEWED return with the
        same nonzero variance still files — the review transition IS
        the human attestation (a different-or-same reviewer per the
        segregation gates' own rules)."""
        org = test_organisation
        ret = _base_return(
            org, status="COMPUTED", variance=Decimal("200.00")
        )
        GSTReturnService.review_return(
            org_id=org.id, return_id=ret.id, reviewed_by_id=test_user.id
        )

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"

    def test_d7_the_zero_variance_computed_files(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 7 (the gate's own bound): a zero-variance COMPUTED
        return still files directly — the gate fires ONLY on the
        nonzero variance (the audit's own remedy shape)."""
        org = test_organisation
        ret = _base_return(org, status="COMPUTED", variance=Decimal("0"))

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"
