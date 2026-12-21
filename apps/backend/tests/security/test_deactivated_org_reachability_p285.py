"""P285 Waves C2 + C3 — the deactivated organisation's reach and the
default demotion (report 5's M-04; reports 4 F-M01 / 6 M05;
``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1).

C2 (the reach): a deactivated organisation (``is_active=False``) used
to stay fully reachable — the P263 list filter hid it from the LIST,
but every org-scoped mutation (the module routes at
``/api/v1/{org_id}/...``) and the default-org claim kept working.
The fix is the middleware seam (the one chokepoint every org-scoped
route passes through): a MUTATION on an inactive org refuses with the
typed ``organisation_inactive`` 403; reads stay reachable (the audit
trail); the login token's default-org claim never embeds an inactive
org.

C3 (the demotion): every organisation creation used to mint another
``is_default=True`` membership — a user with two orgs held TWO
default rows and the unordered claim read picked arbitrarily. The
fix: ``_assign_owner_role`` demotes the user's prior default
memberships inside the same transaction (one default, always — the
NEWEST organisation's).
"""

from __future__ import annotations

import base64
import json
import uuid
from typing import Any

import pytest

from apps.core.models import AppUser, Organisation, UserOrganisation

pytestmark = pytest.mark.django_db


def _owner(email: str) -> AppUser:
    from django.utils import timezone as dj_tz

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P285 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),  # P197: the verified gate
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _create_org(user: AppUser, name: str, uen: str) -> Organisation:
    from datetime import date

    from apps.core.services import organisation_service

    return organisation_service.create_organisation(
        user=user,
        name=name,
        legal_name=f"{name} Pte Ltd",
        uen=uen,
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"M{uen[:8]}",
        gst_reg_date=date(2026, 1, 1),
        fy_start_month=1,
    )


def _token_claims(raw_token: str) -> dict[str, Any]:
    import typing

    payload = raw_token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    return typing.cast(
        "dict[str, Any]",
        json.loads(base64.urlsafe_b64decode(payload)),
    )


class TestTheDeactivatedOrganisationReach:
    def test_c2a_a_core_mutation_refuses_typed(
        self, api_client: Any, test_user: AppUser,
        test_organisation: Organisation,
    ) -> None:
        """The core family: PATCH on a deactivated org's detail — the
        pre-P285 shape let every settings mutation through on a
        retired org."""
        from django.utils import timezone as dj_tz

        test_organisation.is_active = False
        test_organisation.save(update_fields=["is_active", "updated_at"])

        from apps.core.services.auth_service import generate_tokens

        tokens = generate_tokens(test_user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )
        response = api_client.patch(
            f"/api/v1/{test_organisation.id}/",
            {"name": "Renamed After Death"},
            format="json",
        )
        assert response.status_code == 403, response.content
        code = (
            response.json().get("error", {}).get("code")
            if hasattr(response, "json")
            else None
        )
        assert code == "organisation_inactive", (
            f"the typed refusal must name the inactive org (got {code!r})"
        )
        test_organisation.refresh_from_db()
        assert test_organisation.name == "Test Organisation", (
            "the mutation must not land on a deactivated org"
        )
        _ = dj_tz.now()  # the timestamp import stays exercised

    def test_c2b_a_module_mutation_refuses_typed(
        self, api_client: Any, test_user: AppUser,
        test_organisation: Organisation,
    ) -> None:
        """The module family: a GST registration POST at the
        ``/api/v1/{org_id}/gst/`` route — the middleware seam covers
        every module route, not only the core ones."""
        test_organisation.is_active = False
        test_organisation.save(update_fields=["is_active", "updated_at"])

        from apps.core.services.auth_service import generate_tokens

        tokens = generate_tokens(test_user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )
        response = api_client.post(
            f"/api/v1/{test_organisation.id}/gst/",
            {
                "gst_reg_number": "M99999999K",
                "gst_reg_date": "2026-01-01",
            },
            format="json",
        )
        assert response.status_code == 403, response.content
        code = (
            response.json().get("error", {}).get("code")
            if hasattr(response, "json")
            else None
        )
        assert code == "organisation_inactive", (
            f"the typed refusal must name the inactive org (got {code!r})"
        )
        test_organisation.refresh_from_db()
        assert test_organisation.gst_reg_number != "M99999999K", (
            "the mutation must not land on a deactivated org"
        )

    def test_c2c_reads_stay_reachable(
        self, api_client: Any, test_user: AppUser,
        test_organisation: Organisation,
    ) -> None:
        """The audit trail stays reachable: a GET on the deactivated
        org's detail answers 200 — the refusal is mutations-only."""
        test_organisation.is_active = False
        test_organisation.save(update_fields=["is_active", "updated_at"])

        from apps.core.services.auth_service import generate_tokens

        tokens = generate_tokens(test_user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )
        response = api_client.get(
            f"/api/v1/{test_organisation.id}/", format="json"
        )
        assert response.status_code == 200, response.content

    def test_c2d_the_default_org_claim_never_embeds_an_inactive_org(
        self, test_user: AppUser
    ) -> None:
        """The claim arm: the login token's default-org claim skips a
        deactivated default org (no inactive org is ever embedded; a
        user whose every org is retired mints a token with NO
        default-org claim at all)."""
        org = _create_org(
            test_user, "Claim Co", f"2026C2D{uuid.uuid4().hex[:4].upper()}"
        )
        assert UserOrganisation.objects.filter(
            user=test_user, org=org, is_default=True
        ).exists(), "the created org is the user's default"
        org.is_active = False
        org.save(update_fields=["is_active", "updated_at"])

        from apps.core.services.auth_service import generate_tokens

        tokens = generate_tokens(test_user)
        claims = _token_claims(tokens["refresh"])
        assert claims.get("default_org_id") != str(org.id), (
            "P285 C2d RED: the claim embeds the deactivated default org"
        )


class TestTheDefaultDemotion:
    def test_c3a_exactly_one_default_membership_the_newest_org(
        self, test_user: AppUser
    ) -> None:
        """The data invariant: two organisations, exactly ONE
        ``is_default=True`` membership — the NEWEST organisation's
        (the pre-P285 shape minted a second default row on every
        creation)."""
        first = _create_org(
            test_user, "First Co", f"2026C3A{uuid.uuid4().hex[:4].upper()}"
        )
        defaults_after_first = UserOrganisation.objects.filter(
            user=test_user, is_default=True
        )
        assert defaults_after_first.count() == 1
        _row = defaults_after_first.first()
        assert _row is not None
        assert _row.org_id == first.id

        second = _create_org(
            test_user, "Second Co", f"2026C3B{uuid.uuid4().hex[:4].upper()}"
        )
        defaults_after_second = UserOrganisation.objects.filter(
            user=test_user, is_default=True
        )
        assert defaults_after_second.count() == 1, (
            f"P285 C3a RED: two organisations left "
            f"{defaults_after_second.count()} default memberships — "
            "one default, always (the prior rows must demote)"
        )
        _row2 = defaults_after_second.first()
        assert _row2 is not None
        assert _row2.org_id == second.id

    def test_c3b_the_claim_is_deterministic_the_newest_default(
        self, test_user: AppUser
    ) -> None:
        """The claim arm: after the second organisation, the minted
        token's default-org claim names the SECOND org (the newest
        default) — deterministically, never an arbitrary row."""
        first = _create_org(
            test_user, "Claim First", f"2026C3C{uuid.uuid4().hex[:4].upper()}"
        )
        second = _create_org(
            test_user, "Claim Second", f"2026C3D{uuid.uuid4().hex[:4].upper()}"
        )
        assert first.id != second.id

        from apps.core.services.auth_service import generate_tokens

        tokens = generate_tokens(test_user)
        claims = _token_claims(tokens["refresh"])
        assert claims.get("default_org_id") == str(second.id), (
            "P285 C3b RED: the claim read picked arbitrarily between "
            "the two default rows (the newest default must win)"
        )
        assert claims.get("default_org_name") == "Claim Second"
