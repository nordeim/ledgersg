"""
Integration tests for GST Calculation.

Tests IRAS-compliant GST calculations including BCRS exemption.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from rest_framework import status

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, FiscalPeriod, Organisation, TaxCode


@pytest.mark.django_db
def test_gst_standard_rated_calculation(auth_client, test_organisation, test_tax_codes) -> None:
    """Test standard-rated (9%) GST calculation."""
    url = f"/api/v1/{test_organisation.id}/gst/calculate/"

    response = auth_client.post(
        url,
        {
            # P251 in-step: the strict calculate serializer (the
            # LSG18-L02 remainder) refuses unknown body-field NAMES —
            # org_id is the URL kwarg, never a body key.
            "amount": "100.00",
            "rate": "0.09",
            "is_bcrs_deposit": False,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["net_amount"] == "100.00"
    assert response.data["gst_amount"] == "9.00"  # 9% of 100
    assert response.data["total_amount"] == "109.00"
    assert response.data["is_bcrs_exempt"] is False


@pytest.mark.django_db
def test_gst_zero_rated_calculation(auth_client, test_organisation, test_tax_codes) -> None:
    """Test zero-rated (0%) GST calculation."""
    url = f"/api/v1/{test_organisation.id}/gst/calculate/"

    response = auth_client.post(
        url,
        {
            # P251 in-step: the strict calculate serializer (the
            # LSG18-L02 remainder) refuses unknown body-field NAMES —
            # org_id is the URL kwarg, never a body key.
            "amount": "1000.00",
            "rate": "0.00",
            "is_bcrs_deposit": False,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["net_amount"] == "1000.00"
    assert response.data["gst_amount"] == "0.00"
    assert response.data["total_amount"] == "1000.00"


@pytest.mark.django_db
def test_gst_bcrs_exemption(auth_client, test_organisation, test_tax_codes) -> None:
    """Test BCRS deposit GST exemption (Singapore-specific)."""
    url = f"/api/v1/{test_organisation.id}/gst/calculate/"

    # Even with 9% rate, BCRS should have 0 GST
    response = auth_client.post(
        url,
        {
            # P251 in-step: the strict calculate serializer (the
            # LSG18-L02 remainder) refuses unknown body-field NAMES —
            # org_id is the URL kwarg, never a body key.
            "amount": "0.10",  # BCRS deposit amount
            "rate": "0.09",
            "is_bcrs_deposit": True,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["net_amount"] == "0.10"
    assert response.data["gst_amount"] == "0.00"  # No GST on BCRS
    assert response.data["is_bcrs_exempt"] is True


@pytest.mark.django_db
def test_gst_document_calculation(auth_client, test_organisation, test_tax_codes) -> None:
    """Test multi-line document GST calculation."""
    url = f"/api/v1/{test_organisation.id}/gst/calculate/document/"

    response = auth_client.post(
        url,
        {
            "lines": [
                {"amount": "100.00", "rate": "0.09", "is_bcrs_deposit": False},
                {"amount": "50.00", "rate": "0.09", "is_bcrs_deposit": False},
                {
                    "amount": "0.10",
                    "rate": "0.09",
                    "is_bcrs_deposit": True,  # BCRS exempt
                },
            ],
            "default_rate": "0.09",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    # Verify summary
    summary = response.data["summary"]
    assert summary["total_net"] == "150.10"  # 100 + 50 + 0.10
    assert summary["total_gst"] == "13.50"  # (100 + 50) * 0.09
    assert summary["total_amount"] == "163.60"  # 150.10 + 13.50
    assert summary["bcrs_exempt_total"] == "0.10"
    assert summary["taxable_amount"] == "150.00"  # Excluding BCRS


@pytest.mark.django_db
def test_gst_precision_rounding(auth_client, test_organisation, test_tax_codes) -> None:
    """Test GST rounding to 2 decimal places (IRAS standard)."""
    url = f"/api/v1/{test_organisation.id}/gst/calculate/"

    # Amount that produces fractional GST
    response = auth_client.post(
        url,
        {
            # P251 in-step: the strict calculate serializer (the
            # LSG18-L02 remainder) refuses unknown body-field NAMES —
            # org_id is the URL kwarg, never a body key.
            "amount": "33.33",  # GST = 2.9997, should round to 3.00
            "rate": "0.09",
            "is_bcrs_deposit": False,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    # Should round to 2 decimal places
    gst = Decimal(response.data["gst_amount"])
    assert gst == Decimal("3.00")


@pytest.mark.django_db
def test_gst_tax_code_info(auth_client, test_organisation) -> None:
    """Test getting IRAS tax code information."""
    url = f"/api/v1/{test_organisation.id}/gst/tax-codes/iras-info/"

    response = auth_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    # P21/BE-M6: the unified list envelope — `results` carries the IRAS
    # tax-code map.
    assert "results" in response.data

    # Should have SR code info
    codes = response.data["results"]
    assert "SR" in codes
    assert codes["SR"]["rate"] == "0.09"
    assert codes["SR"]["box_mapping"] == "box1"


@pytest.mark.django_db
def test_gst_iras_compliance_validation(auth_client, test_organisation) -> None:
    """Test IRAS compliance validation."""
    from apps.gst.services import GSTCalculationService

    # Test IRAS example calculations
    test_cases = [
        # (amount, rate, expected_gst)
        (Decimal("100.00"), Decimal("0.09"), Decimal("9.00")),
        (Decimal("50.00"), Decimal("0.09"), Decimal("4.50")),
        (Decimal("10.00"), Decimal("0.09"), Decimal("0.90")),
    ]

    for amount, rate, expected_gst in test_cases:
        result = GSTCalculationService.calculate_line_gst(
            amount=amount, rate=rate, is_bcrs_deposit=False
        )

        assert result["gst_amount"] == expected_gst, (
            f"GST for {amount} @ {rate} should be {expected_gst}, got {result['gst_amount']}"
        )


@pytest.mark.django_db
def test_gst_f5_generation(
    auth_client: APIClient,
    test_organisation: Organisation,
    test_fiscal_period: FiscalPeriod,
    test_accounts: dict[str, Account],
    test_tax_codes: dict[str, TaxCode],
) -> None:
    """Test F5 form generation."""
    from apps.core.models import GSTReturn

    # Create a GST return period - using correct field names per model
    gst_return = GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=test_fiscal_period.start_date,
        period_end=test_fiscal_period.end_date,
        filing_due_date=test_fiscal_period.end_date,
        status="DRAFT",
    )

    # Generate F5
    url = f"/api/v1/{test_organisation.id}/gst/returns/{gst_return.id}/"
    response = auth_client.post(url, {}, format="json")

    # Should succeed (even if empty, no invoices yet)
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_201_CREATED]


@pytest.mark.django_db
def test_gst_create_return_periods(auth_client, test_organisation) -> None:
    """Test creating GST return periods."""
    # P193 in-step re-aim: the org's own frequency is THE pattern — the
    # MONTHLY body must match a MONTHLY org (the binding's contract)
    test_organisation.gst_filing_frequency = "monthly"
    test_organisation.save(update_fields=["gst_filing_frequency"])
    url = f"/api/v1/{test_organisation.id}/gst/returns/"

    response = auth_client.post(
        url,
        {"filing_frequency": "MONTHLY", "start_date": "2024-01-01", "periods": 3},
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["count"] == 3


@pytest.mark.django_db
def test_gst_deadlines(auth_client, test_organisation, test_fiscal_period) -> None:
    """Test upcoming GST filing deadlines."""
    from apps.core.models import GSTReturn

    # Create a return with upcoming deadline - using correct field names
    GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=test_fiscal_period.start_date,
        period_end=test_fiscal_period.end_date,
        filing_due_date=test_fiscal_period.end_date,
        status="DRAFT",
    )

    url = f"/api/v1/{test_organisation.id}/gst/returns/deadlines/"
    response = auth_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    # P11/M-1: the repo's list envelope ({results, count}) — the old "data"
    # key left the frontend banner permanently blank (the hook reads results).
    assert "results" in response.data


# ---------------------------------------------------------------------------
# P13/B-2: the per-line rounding quantum. IRAS mandates cent-level rounding
# ("GST is calculated per line and rounded to 2 decimal places"). The old
# quantum expression Decimal(f"0.{('0'*rounding)}1") built 0.001 for
# rounding=2 — one decimal place too fine — so sub-cent bases persisted
# mil-level GST amounts (100.05 × 0.09 → 9.005 instead of 9.00).
# ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_gst_subcent_base_rounds_to_cents(auth_client, test_organisation, test_tax_codes) -> None:
    """
    RED for P13/B-2: a sub-cent GST base must round to 2 decimal places,
    not 3. 100.05 × 0.09 = 9.0045 → IRAS half-up at cents → 9.00.
    """
    url = f"/api/v1/{test_organisation.id}/gst/calculate/"

    response = auth_client.post(
        url,
        {
            # P251 in-step: the strict calculate serializer (the
            # LSG18-L02 remainder) refuses unknown body-field NAMES —
            # org_id is the URL kwarg, never a body key.
            "amount": "100.05",
            "rate": "0.09",
            "is_bcrs_deposit": False,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["gst_amount"] == "9.00", (
        "Sub-cent GST bases must round to cents (IRAS 2dp); "
        f"got {response.data['gst_amount']} — the quantum is one decimal too fine."
    )
    assert response.data["total_amount"] == "109.05"


@pytest.mark.django_db
def test_gst_half_cent_rounds_half_up_to_cents(auth_client, test_organisation, test_tax_codes):
    """
    RED for P13/B-2 (companion): a exact half-cent rounds HALF-UP at the
    CENT level — 100.06 × 0.09 = 9.0054 → 9.01, never 9.005 (mil-level).
    """
    url = f"/api/v1/{test_organisation.id}/gst/calculate/"

    response = auth_client.post(
        url,
        {
            # P251 in-step: the strict calculate serializer (the
            # LSG18-L02 remainder) refuses unknown body-field NAMES —
            # org_id is the URL kwarg, never a body key.
            "amount": "100.06",
            "rate": "0.09",
            "is_bcrs_deposit": False,
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.data["gst_amount"] == "9.01", (
        f"Expected 9.01 (9.0054 half-up at cents); got {response.data['gst_amount']}"
    )
