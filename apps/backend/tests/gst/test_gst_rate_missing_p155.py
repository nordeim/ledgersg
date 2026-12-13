"""P155 / Leg B — the silent-default hard-fail (audit 1's L-06).

The problem (validated at source at ``ac594185``): the historical-rate
half of L-06 closed at P131 (the effective-dated bands), but the
silent-fallback half stayed live at THREE sites — the service seam
(``calculation_service.py``: the ``DEFAULT_GST_RATE = 0.09`` constant,
the ``default_rate: Decimal = DEFAULT_GST_RATE`` parameter and the
``line.get("rate", default_rate)`` lookup — a line dict with no
``rate`` key silently inherits 9%), the serializer
(``DocumentGSTCalculationSerializer.default_rate`` carries DRF's
``default=Decimal("0.09")`` — the ACTUAL injector at the API surface;
the view's ``data.get("default_rate", "0.09")`` literal is dead code
behind it) and the zero-caller convenience ``calculate_gst_summary``.
The audit's remedy: "remove the silent default" — the B-3/H-04
doctrine a wrong rate is worse than an error, already followed by the
single-line calculate endpoint's fail-closed unknown-code 404.

The fix (NO schema rung):

- ``default_rate: Decimal | None = None`` — the silent default dies;
  a rate-less line with NO opt-in default raises the typed
  ``gst_rate_missing`` naming the offending line, the remedy in the
  message (the P154 claim-gate refusal class);
- an EXPLICIT ``default_rate`` keeps working — the pure-arithmetic
  preview contract becomes OPT-IN rather than silent;
- per-line explicit rates — including ``"rate": 0`` (zero-rated) —
  unchanged;
- the code-resolving path (a line naming ``tax_code_id`` gets its
  server-side resolved rate injected BEFORE the service call) is
  untouched — a resolved line is never rate-less;
- ``DEFAULT_GST_RATE`` the constant RETIRES (nothing may reference it
  — pinned below); ``calculate_gst_summary`` takes an explicit rate.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.gst.services import GSTCalculationService, calculate_gst_summary
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation, TaxCode


class TestTheServiceGate:
    """The pure-arithmetic seam — no DB, no HTTP: the typed refusal,
    the opt-in contract, and the two regression pins (explicit per-line
    rates and the zero-rated zero)."""

    def test_a_rateless_line_with_no_default_is_refused(self) -> None:
        with pytest.raises(ValidationError) as excinfo:
            GSTCalculationService.calculate_document_gst(
                [{"id": "line-1", "amount": "100.00"}]
            )
        assert excinfo.value.code == "gst_rate_missing", "the typed code"
        # the refusal names the offending line and carries the remedy
        assert "line-1" in excinfo.value.message
        assert "default_rate" in excinfo.value.message

    def test_the_refusal_names_the_line_position_when_no_id(self) -> None:
        with pytest.raises(ValidationError) as excinfo:
            GSTCalculationService.calculate_document_gst([{"amount": "100.00"}])
        assert excinfo.value.code == "gst_rate_missing"
        assert "line 1" in excinfo.value.message

    def test_an_explicit_default_rate_is_the_opt_in_contract(self) -> None:
        """The documented pure-arithmetic-preview contract SURVIVES —
        now opt-in: the caller names the rate, the service never
        invents one."""
        result = GSTCalculationService.calculate_document_gst(
            [{"id": "l1", "amount": "100.00"}], default_rate=Decimal("0.09")
        )
        assert Decimal(result["summary"]["total_gst"]) == Decimal("9.00")

    def test_per_line_explicit_rates_pass_with_no_default(self) -> None:
        result = GSTCalculationService.calculate_document_gst(
            [
                {"amount": "100.00", "rate": "0.09"},
                {"amount": "200.00", "rate": "0.00"},
            ]
        )
        assert Decimal(result["summary"]["total_gst"]) == Decimal("9.00")

    def test_a_zero_rate_line_is_zero_rated_not_missing(self) -> None:
        """The distinction the silent default blurred: ``"rate": 0`` is
        an EXPLICIT zero-rated supply, not a missing rate — it must
        keep passing when the gate is armed."""
        result = GSTCalculationService.calculate_document_gst(
            [{"amount": "100.00", "rate": "0"}]
        )
        assert Decimal(result["summary"]["total_gst"]) == Decimal("0.00")

    def test_the_silent_default_constant_is_retired(self) -> None:
        assert not hasattr(GSTCalculationService, "DEFAULT_GST_RATE"), (
            "audit 1's L-06 remedy: the silent-default constant must not "
            "exist — nothing may reference a silent 9%"
        )

    def test_the_convenience_summary_requires_an_explicit_rate(self) -> None:
        """``calculate_gst_summary`` had no callers and the constant as
        its own default — the rate is now an explicit argument."""
        with pytest.raises(TypeError):
            calculate_gst_summary(Decimal("100.00"))


@pytest.mark.django_db
class TestTheEndpointShape:
    """The API surface: the serializer's DRF ``default=0.09`` dies with
    the service seam — an absent default_rate passes through as None
    and the typed refusal surfaces as the 400 body."""

    def _client(self, test_user) -> APIClient:
        client = APIClient()
        refresh = RefreshToken.for_user(test_user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
        return client

    def test_a_codeless_rateless_payload_is_refused_with_the_typed_code(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        client = self._client(test_user)
        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/calculate/document/",
            {"lines": [{"id": "l1", "amount": "1000.00"}]},
            format="json",
        )
        assert response.status_code == 400, response.content
        assert response.data["error"]["code"] == "gst_rate_missing"
        assert "l1" in response.data["error"]["message"]
        assert "default_rate" in response.data["error"]["message"]

    def test_an_explicit_endpoint_default_keeps_the_preview_contract(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        client = self._client(test_user)
        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/calculate/document/",
            {"lines": [{"amount": "1000.00"}], "default_rate": "0.09"},
            format="json",
        )
        assert response.status_code == 200, response.content
        assert Decimal(str(response.data["summary"]["total_gst"])) == Decimal("90.00")

    def test_a_code_resolved_line_needs_no_explicit_rate(
        self,
        test_organisation: Organisation,
        test_tax_codes: dict[str, TaxCode],
        test_user: AppUser,
    ) -> None:
        """The P96/A10 server-side resolution is UNCHANGED: a line that
        names its ``tax_code_id`` gets the dated row's rate injected
        before the service call — the gate never fires on a resolved
        line."""
        client = self._client(test_user)
        response = client.post(
            f"/api/v1/{test_organisation.id}/gst/calculate/document/",
            {
                "lines": [
                    {"amount": "1000.00", "tax_code_id": str(test_tax_codes["SR"].id)}
                ]
            },
            format="json",
        )
        assert response.status_code == 200, response.content
        # the seeded open SR row is 9% — resolved, not defaulted
        assert Decimal(str(response.data["summary"]["total_gst"])) == Decimal("90.00")
