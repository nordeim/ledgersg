"""P96 — the resolve_rate(code, date) seam (audit A10 + report 2's H-01).

The 2026-12-05 audits found the historical-rate hole at THREE sites:

- ``gst/views.py``'s calculate endpoint resolves NOTHING — the serializer
  defaults ``default_rate`` to 0.09 and every line without an explicit
  rate silently gets TODAY's 9%, for any date the caller cares to name
  (a back-dated 2023 preview lies at 9%).
- the credit-note cap estimator reads whatever rate row the client's
  ``tax_code_id`` carries, with no ``is_effective`` check (the stale-row
  estimate).
- no single ``(code, date) -> rate`` seam exists — the SQL side has one
  (``gst.calculate``, effective-window ORDER BY effective_from DESC);
  the Python side has three hand-rolled truths.

The fix (T1): ``TaxCodeService.resolve_rate(org_id, tax_code_id, on_date)``
mirrors the SQL semantics and FAILS CLOSED; the calculate view accepts
``issue_date`` + per-line ``tax_code_id`` and resolves server-side; a
client-sent rate that disagrees with the resolved rate is a 400.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import TaxCode
from apps.gst.services.tax_code_service import TaxCodeService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation


def _seed_historical_sr_row(org) -> TaxCode:
    """The 2023 8% SR row (the GST transition: 7%→8% 1 Jan 2023, 8%→9%
    1 Jan 2024) — the org fixture seeds only the 9% row (effective
    2024-01-01, open-ended)."""
    return TaxCode.objects.create(
        org=org,
        code="SR",
        name="Standard-Rated (8%)",
        description="Standard-Rated Supply (historical 8%)",
        rate=Decimal("0.08"),
        is_gst_charged=True,
        is_input=True,
        is_output=True,
        is_claimable=True,
        f5_supply_box=1,
        f5_tax_box=6,
        is_active=True,
        effective_from=date(2023, 1, 1),
        effective_to=date(2023, 12, 31),
    )


class TestResolveRateSeam:
    """The seam itself — ONE resolver, the dated row, fail closed.

    The id names the ROW (mirroring ``add_line``'s id-based effectivity
    guard — the same contract the line stamping enforces): the row must
    be in force on the date. A back-dated document names the DATED row
    (the effective-on-date listing the UI serves)."""

    @pytest.mark.django_db
    def test_resolves_the_rate_in_force_on_the_date(self, test_organisation, test_tax_codes):
        historical = _seed_historical_sr_row(test_organisation)
        # a 2023 document names the dated row -> the historical 8% rate
        assert TaxCodeService.resolve_rate(
            test_organisation.id, historical.id, date(2023, 6, 1)
        ) == Decimal("0.08"), "a 2023 document naming the dated row resolves 8%"
        # a 2024 document names the seeded open row -> 9%
        assert TaxCodeService.resolve_rate(
            test_organisation.id, test_tax_codes["SR"].id, date(2024, 6, 1)
        ) == Decimal("0.09"), "a 2024 document naming the open row resolves 9%"

    @pytest.mark.django_db
    def test_rejects_a_code_not_in_force_on_the_date(self, test_organisation, test_tax_codes):
        """A code whose effective window does not cover the date FAILS
        CLOSED — never a fallback rate, never a silent default."""
        historical = _seed_historical_sr_row(test_organisation)
        with pytest.raises(ValidationError) as excinfo:
            TaxCodeService.resolve_rate(test_organisation.id, historical.id, date(2024, 6, 1))
        # the error names the code and the date (the operator can act)
        assert "SR" in str(excinfo.value)
        assert "2024-06-01" in str(excinfo.value)


class TestCalculateViewResolvesServerSide:
    """The gst calculate endpoint: the dated resolution replaces the
    silent 9% default for code-carrying lines."""

    @pytest.mark.django_db
    def test_a_code_carrying_line_resolves_its_dated_rate(
        self,
        test_organisation: Organisation,
        test_tax_codes: dict[str, TaxCode],
        test_user: AppUser,
    ) -> None:
        historical = _seed_historical_sr_row(test_organisation)
        client = APIClient()
        refresh = RefreshToken.for_user(test_user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")

        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/calculate/document/",
            {
                "issue_date": "2023-06-01",
                "lines": [
                    # NO explicit rate; the caller names the DATED row (the
                    # effective-on-date listing) — today this silently
                    # defaults the rate to 9%
                    {"amount": "1000.00", "tax_code_id": str(historical.id)}
                ],
            },
            format="json",
        )
        assert response.status_code == 200, response.content
        total_gst = Decimal(str(response.data["summary"]["total_gst"]))
        assert total_gst == Decimal("80.00"), (
            f"a 2023 issue date naming the dated row must resolve the 8% "
            f"rate — got {total_gst} (the silent-9% default is the A10 "
            f"finding)"
        )

    @pytest.mark.django_db
    def test_a_client_rate_that_disagrees_with_the_resolved_rate_is_rejected(
        self,
        test_organisation: Organisation,
        test_tax_codes: dict[str, TaxCode],
        test_user: AppUser,
    ) -> None:
        _seed_historical_sr_row(test_organisation)
        client = APIClient()
        refresh = RefreshToken.for_user(test_user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")

        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/calculate/document/",
            {
                "issue_date": "2024-06-01",
                "lines": [
                    # the client asserts 8%; the row in force on 2024-06-01
                    # says 9% — a mismatched snapshot must never be
                    # accepted silently (the rate_mismatch path, distinct
                    # from the ineffective-code rejection)
                    {
                        "amount": "1000.00",
                        "rate": "0.08",
                        "tax_code_id": str(test_tax_codes["SR"].id),
                    }
                ],
            },
            format="json",
        )
        assert response.status_code == 400, (
            f"a client rate that disagrees with the dated resolution must "
            f"fail closed — got {response.status_code} {response.content}"
        )

    @pytest.mark.django_db
    def test_an_ineffective_code_on_the_date_is_rejected(
        self,
        test_organisation: Organisation,
        test_tax_codes: dict[str, TaxCode],
        test_user: AppUser,
    ) -> None:
        historical = _seed_historical_sr_row(test_organisation)
        client = APIClient()
        refresh = RefreshToken.for_user(test_user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")

        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/calculate/document/",
            {
                "issue_date": "2024-06-01",
                "lines": [
                    # the 2023-only row on a 2024 date — no rate in force
                    {"amount": "1000.00", "tax_code_id": str(historical.id)}
                ],
            },
            format="json",
        )
        assert response.status_code == 400, (
            f"a code not in force on the issue date must fail closed — got "
            f"{response.status_code} {response.content}"
        )

    @pytest.mark.django_db
    def test_a_rateless_codeless_line_keeps_the_default_rate_contract(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The pure-arithmetic preview contract — P155/L-06 re-pin:
        the silent 9% default died with audit 1's remedy, so the
        preview is OPT-IN: the caller names default_rate explicitly
        (no UI caller sends codes today; the explicit default is the
        honest statement of the same arithmetic)."""
        client = APIClient()
        refresh = RefreshToken.for_user(test_user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")

        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/calculate/document/",
            {"lines": [{"amount": "1000.00"}], "default_rate": "0.09"},
            format="json",
        )
        assert response.status_code == 200, response.content
        assert Decimal(str(response.data["summary"]["total_gst"])) == Decimal("90.00")
