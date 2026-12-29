"""P324 / Wave C — the org detail PATCH's unknown-field gate (the
2026-12-28 audit report 5's M-3, validated at source this session).

The pre-fix posture (confirmed at source on the P323 tree):
``PATCH /api/v1/{org}/`` with ``gst_filing_frequency`` or
``gst_dereg_date`` answered **200** — the fields are absent from
``OrganisationUpdateSerializer``, DRF's default silently drops
undeclared keys, and the caller believes the deregistration/monthly
filing was recorded (r5's live exhibit: both fields dropped, both
PATCHes 200). The settings PATCH closed this exact class at P223
(the typed 400 ``unknown_settings_key`` shape); the org DETAIL PATCH
is the remaining member of the family.

The fix (docs/REMEDIATION_PLAN_2026-12-29_P324.md §1 Wave C): the
P223 gate on the detail serializer — an unknown top-level key is the
typed 400 naming the unsupported fields; the declared-field set IS
the allowlist. The org model carries no filing-frequency/dereg-date
write surface through this endpoint (the settings/registration
surfaces own those).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from rest_framework import status

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


def _auth(client: APIClient, user: AppUser) -> None:
    from tests.conftest import get_auth_token

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {get_auth_token(user)}")


class TestOrgPatchUnknownFieldGateP324:
    def test_c1_the_filing_frequency_field_is_refused(
        self, api_client: APIClient, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """r5's own exhibit field: ``gst_filing_frequency`` is the
        typed 400 naming the unsupported field — never the silent
        200 drop (the user believed monthly filing was recorded)."""
        _auth(api_client, test_user)
        url = f"/api/v1/{test_organisation.id}/"
        response = api_client.patch(
            url, {"gst_filing_frequency": "MONTHLY"}, format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"the unsupported field must be the typed 400 — got "
            f"{response.status_code}: {response.data}"
        )
        assert "gst_filing_frequency" in str(response.data)

    def test_c2_the_dereg_date_field_is_refused(
        self, api_client: APIClient, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """r5's second exhibit field: ``gst_dereg_date`` — the same
        typed refusal (the user believed the deregistration date was
        recorded; the org's own surface never wrote it)."""
        _auth(api_client, test_user)
        url = f"/api/v1/{test_organisation.id}/"
        response = api_client.patch(
            url, {"gst_dereg_date": "2027-06-30"}, format="json"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"got {response.status_code}: {response.data}"
        )
        assert "gst_dereg_date" in str(response.data)
        test_organisation.refresh_from_db()
        assert test_organisation.gst_dereg_date is None, (
            "nothing was written (the whole payload is refused)"
        )

    def test_c3_the_whole_payload_is_refused_never_partially_applied(
        self, api_client: APIClient, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The P223 whole-payload doctrine: a mixed payload (one
        declared field + one undeclared) refuses ENTIRELY — the
        declared field never partially lands."""
        _auth(api_client, test_user)
        url = f"/api/v1/{test_organisation.id}/"
        name_before = test_organisation.name
        response = api_client.patch(
            url,
            {"name": "Should Not Land", "random_drift_key": 1},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"got {response.status_code}: {response.data}"
        )
        test_organisation.refresh_from_db()
        assert test_organisation.name == name_before, (
            "nothing was written — never a partial apply"
        )

    def test_c4_the_declared_field_control_still_lands(
        self, api_client: APIClient, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control row: a payload of only declared fields still
        200s and lands (the gate never breaks the honest lane)."""
        _auth(api_client, test_user)
        url = f"/api/v1/{test_organisation.id}/"
        response = api_client.patch(
            url, {"name": "P324 Gate Control"}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, (
            f"the declared-field lane must stay green: {response.data}"
        )
        test_organisation.refresh_from_db()
        assert test_organisation.name == "P324 Gate Control"
