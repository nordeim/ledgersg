"""P197 / L-1-r1's costly half — the verified-email ORG-CREATION gate
(the P154 claim-gate shape reused at the tenancy-consuming step).

The P196 forward register (§3): "the verified-email org-creation
gate (L-1-r1's full half) … the P154 claim gate's typed refusal shape
is the seam to reuse". The login gate (Leg C) already refuses the
unverified session — the org-creation gate is the DEFENSE-IN-DEPTH at
the costly step (orgs consume tenancy, seeds, roles): a session that
somehow exists for an unverified creator (a pre-wave access token
inside its 15-minute TTL, a fixture mint) still cannot mint an
organisation.

The typed shape is safe here (unlike the state-blind login gate):
the caller is AUTHENTICATED — the token identified them; there is no
enumeration surface to protect.

The refusal is the P154 message shape verbatim, org-creation
worded: names the verify remedy (POST /auth/verify-email/ re-sends
the single-use link), nothing partial lands (no org row, no CoA
seed, no fiscal year, no role, no membership).

The rows: the typed refusal · the nothing-partial contract · the
verified control · the service-level raise.
"""

from __future__ import annotations

import uuid

import pytest
from rest_framework import status

pytestmark = pytest.mark.django_db

ORGS = "/api/v1/organisations/"


def _auth_client(api_client, *, verified: bool):
    from apps.core.models import AppUser
    from apps.core.services.auth_service import generate_tokens

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"org-gate-{uuid.uuid4().hex[:8]}@example.com",
        full_name="P197 Org Gate",
        is_active=True,
        email_verified_at=__import__("django.utils.timezone", fromlist=["timezone"]).now()
        if verified
        else None,
    )
    user.set_password("p197-org-gate-pass-1")
    user.save()
    tokens = generate_tokens(user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return api_client, user


ORG_BODY = {
    "name": "P197 Gate Org Pte Ltd",
    "uen": "T19GA1234X",
    "entity_type": "PRIVATE_LIMITED",
    "gst_registered": False,
}


class TestTheOrgCreationGate:
    def test_an_unverified_creator_answers_the_typed_refusal(self, api_client) -> None:
        """The gate: POST /organisations/ for an unverified creator →
        the typed 400 email_not_verified naming the verify remedy
        (RED at base: the org is created)."""
        client, _user = _auth_client(api_client, verified=False)
        response = client.post(ORGS, ORG_BODY, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"the unverified creation must refuse — got {response.status_code}"
        )
        body = response.json()
        assert body["error"]["code"] == "email_not_verified"
        assert "verify" in body["error"]["message"].lower()

    def test_nothing_partial_lands(self, api_client) -> None:
        """The refusal is total: no org row, no CoA seed, no fiscal
        year, no role, no membership (the tenancy never half-mints)."""
        from apps.core.models import (
            Account,
            FiscalYear,
            Organisation,
            Role,
            UserOrganisation,
        )

        client, user = _auth_client(api_client, verified=False)
        before_orgs = Organisation.objects.count()
        client.post(ORGS, ORG_BODY, format="json")
        assert Organisation.objects.count() == before_orgs, "no org row"
        assert Account.objects.filter(org__name=ORG_BODY["name"]).count() == 0
        assert FiscalYear.objects.filter(org__name=ORG_BODY["name"]).count() == 0
        assert Role.objects.filter(org__name=ORG_BODY["name"]).count() == 0
        assert UserOrganisation.objects.filter(user=user).count() == 0

    def test_a_verified_creator_is_unchanged(self, api_client) -> None:
        """The control: the verified creator's POST still mints the
        full org (the CoA + fiscal + role + membership seeds)."""
        from apps.core.models import Role, UserOrganisation

        client, user = _auth_client(api_client, verified=True)
        response = client.post(ORGS, ORG_BODY, format="json")
        assert response.status_code == status.HTTP_201_CREATED, response.data
        assert UserOrganisation.objects.filter(user=user).count() == 1
        assert Role.objects.filter(org__name=ORG_BODY["name"], name="Owner").count() == 1

    def test_the_service_raises_the_typed_error_directly(self) -> None:
        """The gate lives in the SERVICE (the P154 placement): the
        direct call raises the typed ValidationError before any seed."""
        from apps.core.models import AppUser
        from apps.core.services import organisation_service
        from common.exceptions import ValidationError

        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email=f"svc-gate-{uuid.uuid4().hex[:8]}@example.com",
            full_name="P197 Svc Gate",
            is_active=True,
        )
        with pytest.raises(ValidationError) as excinfo:
            organisation_service.create_organisation(
                user, name="SVC Gate Org", uen="T19SB5678Y"
            )
        assert excinfo.value.code == "email_not_verified"
