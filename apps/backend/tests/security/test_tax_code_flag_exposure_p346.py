"""P346 (the 2026-01-02_1 independent report's GSTA-09): the tax-code API
serializers expose ``is_reverse_charge`` and ``is_residual_input_tax``.

The columns exist on ``gst.tax_code`` and drive the F5 engine (a reverse-
charge line is a statutory InvoiceNow exclusion and rides the residual
input-tax pool), but neither serializer carried them — a live read of
``GET /api/v1/{org}/gst/tax-codes/`` answered ``null`` for every code, so
no client could identify an RC or residual code from the API. Additive
fields; every existing key is unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from rest_framework import status

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db

FLAGS = ("is_reverse_charge", "is_residual_input_tax")


class TestTaxCodeFlagExposureP346:
    def test_list_rows_carry_both_flags(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        response = auth_client.get(f"/api/v1/{test_organisation.id}/gst/tax-codes/?is_active=true")
        assert response.status_code == status.HTTP_200_OK
        assert "results" in response.data, (response.status_code, list(response.data)[:6])
        rows = {row["code"]: row for row in response.data["results"]}
        for code in ("SR", "RS", "TX-RE"):
            for flag in FLAGS:
                assert flag in rows[code], f"{code} lacks {flag}"
                assert isinstance(rows[code][flag], bool)
        assert rows["RS"]["is_reverse_charge"] is True
        assert rows["SR"]["is_reverse_charge"] is False

    def test_detail_row_carries_both_flags(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        listing = auth_client.get(f"/api/v1/{test_organisation.id}/gst/tax-codes/?is_active=true")
        rs_id = next(row["id"] for row in listing.data["results"] if row["code"] == "RS")
        response = auth_client.get(f"/api/v1/{test_organisation.id}/gst/tax-codes/{rs_id}/")
        assert response.status_code == status.HTTP_200_OK
        for flag in FLAGS:
            assert flag in response.data
        assert response.data["is_reverse_charge"] is True
