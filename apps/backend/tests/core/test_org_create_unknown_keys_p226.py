"""P226 (LSG10-L04, the 2026-12-16 report 2) — the org-create
unknown-key gate: ``POST /organisations/`` must not silently drop
unsupported payload keys.

The finding (report 2 reproduced it LIVE: ``gst_filing_frequency:
"MONTHLY"`` + ``gst_scheme`` were accepted with 201, then dropped —
the org defaulted to QUARTERLY and a later monthly F5 create was
refused): ``OrganisationCreateSerializer`` (a plain DRF Serializer)
ignores undeclared keys by design — the exact class P223 closed for
the settings PATCH (the typed ``unknown_policy_key`` 400), left open
on the create path.

The fix: the create serializer rejects unknown payload keys with the
typed 400 naming the key + the remedy (the org-settings PATCH surface
for ``gst_filing_frequency``; the scheme registry for the rest) — the
P223 class, create path.

The rows: the unknown key refuses (RED: 201-then-dropped) · the known
keys still create · the error names the key.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from rest_framework import status

from apps.core.models import AppUser, Organisation

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

_URL = "/api/v1/organisations/"


# P235: the typed shape (the tests-tree mypy slice)
def _payload(**extra: Any) -> dict[str, Any]:
    base = {
        "name": "P226 Create Org",
        "entity_type": "PRIVATE_LIMITED",
    }
    base.update(extra)
    return base


class TestOrgCreateUnknownKeysP226:
    def test_gst_filing_frequency_on_create_is_the_typed_400(
        self,
        api_client: APIClient,
        test_user: AppUser,
    ) -> None:
        """The audit's own repro: ``gst_filing_frequency`` accepted at
        create, dropped, org defaulted QUARTERLY. The create must
        refuse the unknown key instead of silently ignoring it. (RED
        on the unfixed tree: 201 with the key dropped.)"""
        api_client.force_authenticate(user=test_user)
        response = api_client.post(
            _URL,
            _payload(gst_filing_frequency="MONTHLY"),
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"an unknown create key must 400, got {response.status_code}: "
            f"{getattr(response, 'data', None)}"
        )
        body = str(getattr(response, "data", ""))
        assert "gst_filing_frequency" in body, (
            "the refusal must name the unknown key"
        )
        # and nothing was created
        assert not Organisation.objects.filter(name="P226 Create Org").exists()

    def test_gst_scheme_on_create_is_the_typed_400(
        self,
        api_client: APIClient,
        test_user: AppUser,
    ) -> None:
        """The second dropped key from the audit's repro."""
        api_client.force_authenticate(user=test_user)
        response = api_client.post(
            _URL,
            _payload(gst_scheme="STANDARD"),
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_the_known_keys_still_create(
        self,
        api_client: APIClient,
        test_user: AppUser,
    ) -> None:
        """The regression guard: every DECLARED field still creates —
        the unknown-key gate must not reject the legitimate surface."""
        api_client.force_authenticate(user=test_user)
        response = api_client.post(
            _URL,
            _payload(
                legal_name="P226 Create Org Pte Ltd",
                gst_registered=False,
                fy_start_month=1,
                base_currency="SGD",
            ),
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED, (
            f"the known-key create must pass, got {response.status_code}: "
            f"{getattr(response, 'data', None)}"
        )
