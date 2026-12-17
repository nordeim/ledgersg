"""P236 / Leg A — the tax-code PATCH strictness gate (V5).

The 2026-12-17 audit reports' serializer seam (report 3's LSG14-M01,
Verified live + source; report 4's LSG15-M10; report 1's LSG11-L02
``name`` leg), validated at source this session: the P226 write-once
guard adjudicates only what the serializer FORWARDS —
``TaxCodeUpdateSerializer`` declares ``name/rate/description/
is_active`` alone, so a PATCH carrying any other statutory field
(``f5_supply_box``, ``f5_tax_box``, ``effective_from``, …) answers
200 with the field silently dropped and ``updated_at`` bumped (the
exact silent-ignore class the P223 idiom exists to kill). The
``code`` string itself is not in ``STATUTORY_FIELDS`` either.

The fix (B3): the serializer DECLARES the statutory family (the
read-only pass-through into ``validated_data``) so the service
seam's P226 guard adjudicates each with the typed 400
``statutory_field_immutable``; ``code`` joins ``STATUTORY_FIELDS``;
``update_tax_code`` skips the ``save()`` when every applied update
is a no-op (no ``updated_at`` bump on nothing).

The rows: t3a (the dropped statutory field — RED) · t3b (``code`` —
RED) · t3c (the no-op save skip — RED) · t3d (the editable family
control) · t3e (the P226 rate row stays green).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from apps.core.models import AppUser, Organisation, TaxCode

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

_URL_FMT = "/api/v1/{org}/gst/tax-codes/{code}/"


def _org_tax_code(test_organisation: Organisation) -> TaxCode:
    """The org's own (non-system) SR shadow row — the audit's own
    target (the P226 convention)."""
    tc = TaxCode.objects.filter(
        org_id=test_organisation.id, code="SR"
    ).first()
    assert tc is not None, "the fixture must seed the org's SR row"
    return tc


def _auth(api_client: APIClient, user: AppUser) -> None:
    from tests.conftest import get_auth_token

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {get_auth_token(user)}")


class TestTaxCodePatchStrictnessP236:
    def test_t3a_dropped_statutory_field_is_the_typed_400(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The audit's residual: PATCH ``{"f5_supply_box": 4}`` (a
        statutory field the serializer never modeled) must answer the
        typed 400 — RED on the unfixed tree: 200 with the field
        silently dropped."""
        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        original_box = tc.f5_supply_box
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"f5_supply_box": 4 if original_box != 4 else 5},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"a statutory field PATCH must 400, got {response.status_code}: "
            f"{getattr(response, 'data', None)}"
        )
        assert "statutory" in str(getattr(response, "data", "")), (
            "the refusal must be the typed statutory_field_immutable family"
        )
        tc.refresh_from_db()
        assert tc.f5_supply_box == original_box, "the value never moved"

    def test_t3b_code_change_is_the_typed_400(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """``code`` joins the statutory family — a PATCH renaming the
        code string must refuse (RED on the unfixed tree: silently
        dropped)."""
        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"code": "SR-REBRANDED"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"a code change must 400, got {response.status_code}: "
            f"{getattr(response, 'data', None)}"
        )
        tc.refresh_from_db()
        assert tc.code == "SR", "the code string never moved"

    def test_t3c_noop_patch_skips_the_save(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """A no-op PATCH (the identical name) must not bump
        ``updated_at`` — RED on the unfixed tree: the save fires on
        nothing."""
        from django.db.models import F

        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        before = (
            TaxCode.objects.filter(id=tc.id)
            .annotate(stamp=F("updated_at"))
            .values_list("stamp", flat=True)
            .first()
        )
        import time

        time.sleep(0.02)
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"name": tc.name},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, getattr(
            response, "data", None
        )
        after = (
            TaxCode.objects.filter(id=tc.id)
            .annotate(stamp=F("updated_at"))
            .values_list("stamp", flat=True)
            .first()
        )
        assert after == before, (
            "a no-op PATCH must skip the save — updated_at never bumps "
            "on nothing (the LSG15-M10 timestamp-write finding)"
        )

    def test_t3d_editable_family_still_edits(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The editable-family control: a genuine description change
        still lands (200, the value re-read)."""
        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"description": "Standard rate — P236 t3d control"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, getattr(
            response, "data", None
        )
        tc.refresh_from_db()
        assert tc.description == "Standard rate — P236 t3d control"

    def test_t3e_p226_rate_row_stays_green(
        self,
        api_client: APIClient,
        test_organisation: Organisation,
        test_user: AppUser,
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The P226 contract rides unchanged: a rate VALUE change is
        still the typed 400 statutory_field_immutable."""
        _auth(api_client, test_user)
        tc = _org_tax_code(test_organisation)
        response = api_client.patch(
            _URL_FMT.format(org=test_organisation.id, code=tc.id),
            {"rate": "0.0500"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "statutory" in str(getattr(response, "data", ""))
