"""P226 (LSG10-M01, the 2026-12-16 report 2) — the tax-code statutory
write-once gate: a tenant user must not be able to re-aim a statutory
GST rate or F5 box mapping in place.

The finding (report 2 reproduced it LIVE on the public mirror: on the
scratch org's non-system SR row, ``PATCH {"rate": "0.0500"}`` returned
200 with the rate silently re-aimed 9% -> 5% while the description
still read 9%): ``TaxCodeService.update_tax_code``'s ``setattr`` loop
accepts any model-shaped key, and the update serializer declares
``rate``. A rate edit in place retroactively changes every future
computation that resolves the code — and silently disagrees with every
FILED return computed under the old rate. IRAS rates change by
effective-dated rows (the system SR trio 9/8/7%), never by mutation.

The fix (the audit's write-once shape): ``update_tax_code`` refuses
VALUE-CHANGES to the statutory family (``rate``, ``f5_supply_box``,
``f5_purchase_box``, ``f5_tax_box``, ``is_gst_charged``,
``effective_from``, ``effective_to``, ``is_input``, ``is_output``) on
org-owned rows with the typed ``statutory_field_immutable`` 400; a
no-op resubmission of the identical value stays legal (idempotent
client re-submissions); ``name``/``description``/``is_active`` remain
editable. The service-level guard (not just the serializer) closes the
mass-assignment seam for any future caller.

The rows: the rate change refuses (RED) · the no-op resubmit passes ·
the box-mapping service guard refuses · the editable family still
edits · the p17 out-of-range contract stays green (the range gate
fires FIRST).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from apps.core.models import AppUser, Organisation, TaxCode
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

_URL_FMT = "/api/v1/{org}/gst/tax-codes/{code}/"


def _org_tax_code(test_organisation: Organisation) -> TaxCode:
    """The org's own (non-system) SR shadow row — the audit's own
    target."""
    tc = TaxCode.objects.filter(
        org_id=test_organisation.id, code="SR"
    ).first()
    assert tc is not None, "the fixture must seed the org's SR row"
    return tc


def _auth(api_client: APIClient, user: AppUser) -> None:
    """The JWT bearer shape (the p17 convention — the tenant middleware
    resolves org_role from the authenticated request, which
    force_authenticate's bare user does not carry)."""
    from tests.conftest import get_auth_token

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {get_auth_token(user)}")


class TestStatutoryImmutabilityP226:
    def test_rate_value_change_is_the_typed_400(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The audit's own repro: PATCH rate 0.09 -> 0.05 on the org's
        SR row must refuse. (RED on the unfixed tree: 200.)"""
        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"rate": "0.0500"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"a statutory rate change must 400, got {response.status_code}: "
            f"{getattr(response, 'data', None)}"
        )
        assert "statutory" in str(getattr(response, "data", "")), (
            "the refusal must name the statutory family"
        )
        tc.refresh_from_db()
        assert tc.rate == Decimal("0.0900"), "the stored rate must be untouched"

    def test_rate_noop_resubmit_passes(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """An idempotent PATCH resubmitting the IDENTICAL rate is not a
        change — it must stay legal (client re-submission safety)."""
        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"rate": "0.0900"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, (
            f"the no-op resubmit must pass, got {response.status_code}: "
            f"{getattr(response, 'data', None)}"
        )

    def test_service_level_box_guard_refuses(
        self,
        test_organisation: Organisation,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The service seam (the mass-assignment hole any future
        serializer change would re-open): a value-change to the F5 box
        mapping through ``update_tax_code`` itself refuses — the
        serializer never declares these keys, the service must never
        accept them either."""
        from apps.gst.services import TaxCodeService

        tc = _org_tax_code(test_organisation)
        with pytest.raises(ValidationError) as exc_info:
            TaxCodeService.update_tax_code(
                test_organisation.id, tc.id, f5_supply_box=3
            )
        assert "statutory" in str(exc_info.value).lower()
        tc.refresh_from_db()
        assert tc.f5_supply_box == 1, "the box mapping must be untouched"

    def test_non_statutory_fields_still_edit(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The non-statutory family (name/description/is_active) stays
        editable — the write-once rule is scoped to the statutory
        fields only."""
        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"description": "Standard-Rated Supply (9% IRAS)"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, (
            f"description must stay editable, got {response.status_code}"
        )
        tc.refresh_from_db()
        assert tc.description == "Standard-Rated Supply (9% IRAS)"

    def test_out_of_range_rate_still_400s_first(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The P17/BE-M6 contract: the 0..1 range gate fires (the
        serializer's own validation) — the write-once guard must not
        mask it."""
        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"rate": "9"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        tc.refresh_from_db()
        assert tc.rate == Decimal("0.0900")
