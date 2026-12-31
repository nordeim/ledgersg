"""P157 — the organisation policy surface: the FIRST API consumer of
``core.organisation_setting`` (audit 1's M-12 + the reg-34 rider's
shared surface).

The key-value table (schema §3j, UNIQUE(org_id, setting_key), JSONB
value, its own DB audit trigger at §11a) had ZERO app consumers —
validated in the plan's §0. This suite pins the surface the two legs
ride:

- **GET /api/v1/{org_id}/settings/policies/** — member-readable: the
  list envelope `{results, count}` (the P21 convention), one row per
  stored policy key.
- **PUT /api/v1/{org_id}/settings/policies/{key}/** —
  ``CanManageOrg``-gated (the P7/F-10 settings precedent: management
  mutations are manager-only): the per-key validator registry. An
  unknown key is the typed 400 ``unknown_policy_key``; each known key
  carries its own typed validation (the roles catalogue check, the
  classification vocabulary); the DB audit trigger lands the evidence
  row automatically.
- **The stamping rider on the mfa-policy save**: the response carries
  the stamped-window count (the save-time grandfather — see
  ``test_mfa_policy_p157.py`` for the semantics).
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone as dj_tz

from tests.conftest import mint_refresh

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


def _limited_client(api_client, user):

    refresh = mint_refresh(user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return api_client


def _make_limited_member(org):
    """A plain member (no management flags) — the 403 test's actor."""
    from apps.core.models import AppUser, Role, UserOrganisation

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p157-limited-{uuid.uuid4().hex[:8]}@t.sg",
        full_name="P157 Limited",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    role = Role.objects.create(
        org=org,
        name=f"Limited-{uuid.uuid4().hex[:6]}",
        description="P157 test role",
        can_view_reports=True,
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        invited_at=dj_tz.now(),
        accepted_at=dj_tz.now(),
    )
    return user


def _claims(access_token: str) -> dict:
    import base64
    import json

    payload = access_token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    return json.loads(base64.urlsafe_b64decode(payload))


class TestThePolicyList:
    def url(self, org):
        return f"/api/v1/{org.id}/settings/policies/"

    def test_lists_the_stored_rows_member_readable(self, auth_client, test_organisation) -> None:
        from apps.core.models import OrganisationSetting

        OrganisationSetting.objects.create(
            org=test_organisation,
            setting_key="require_mfa_for_roles",
            setting_value={"roles": ["Owner"]},
            description="P157 list pin",
        )
        response = auth_client.get(self.url(test_organisation))
        assert response.status_code == 200, response.data
        body = response.json()
        assert set(body.keys()) == {"results", "count"}
        assert body["count"] == 1
        row = body["results"][0]
        assert row["setting_key"] == "require_mfa_for_roles"
        assert row["setting_value"] == {"roles": ["Owner"]}
        assert row["updated_at"]

    def test_the_plain_member_reads_the_list(self, api_client, test_organisation) -> None:
        limited = _make_limited_member(test_organisation)
        client = _limited_client(api_client, limited)
        response = client.get(self.url(test_organisation))
        assert response.status_code == 200, response.data


class TestThePolicyPut:
    def url(self, org, key="require_mfa_for_roles"):
        return f"/api/v1/{org.id}/settings/policies/{key}/"

    def test_the_happy_path_stores_and_stamps(
        self, api_client: APIClient, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        import time

        import pyotp

        from apps.core.models import AppUser, TotpDevice, UserOrganisation
        from apps.core.services import auth_service, mfa_service
        from common.mfa_crypto import seal

        # P336/A2: the policy write is step-up-gated — the writer holds a
        # factor and an ``org_policy`` window on its own lineage; the
        # member whose window the save STAMPS is a second factor-less
        # Owner with no window (the fresh-window case is this row's own
        # shape, unchanged).
        secret = pyotp.random_base32()
        TotpDevice.objects.create(
            user=test_user, secret=seal(secret), confirmed_at=dj_tz.now()
        )
        AppUser.objects.filter(pk=test_user.pk).update(mfa_enrolment_deadline=None)
        owner_role = UserOrganisation.objects.get(
            user=test_user, org=test_organisation
        ).role
        fresh_owner = AppUser.objects.create(
            email=f"p157-fresh-owner-{uuid.uuid4().hex[:6]}@t.sg",
            full_name="P157 fresh Owner",
            is_active=True,
        )
        UserOrganisation.objects.create(
            user=fresh_owner,
            org=test_organisation,
            role=owner_role,
            invited_at=dj_tz.now(),
            accepted_at=dj_tz.now(),
        )
        tokens = auth_service.generate_tokens(test_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        sid = str(_claims(tokens["access"])["sid"])
        next_step = (int(time.time() // 30) + 1) * 30
        mfa_service.step_up(
            test_user, pyotp.TOTP(secret).at(next_step), sid=sid, scope="org_policy"
        )
        response = api_client.put(
            self.url(test_organisation), {"roles": ["Owner"]}, format="json"
        )
        assert response.status_code == 200, response.data
        body = response.json()
        assert body["setting_key"] == "require_mfa_for_roles"
        assert body["setting_value"] == {"roles": ["Owner"]}
        assert body["stamped_enrolment_windows"] == 1, (
            "the factor-less Owner (the window-less member) gets the window"
        )
        fresh_owner.refresh_from_db()
        assert fresh_owner.mfa_enrolment_deadline is not None
        test_user.refresh_from_db()
        assert test_user.mfa_enrolment_deadline is None, (
            "a factor-holding member is never stamped"
        )

    def test_an_active_window_is_never_counted_or_moved(
        self, auth_client: APIClient, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The conftest substrate's ACTIVE window: the save stamps
        nothing (the never-weaken rule) and the date keeps its earlier
        value."""


        earlier = test_user.mfa_enrolment_deadline
        assert earlier is not None and earlier > dj_tz.now()
        response = auth_client.put(
            self.url(test_organisation), {"roles": ["Owner"]}, format="json"
        )
        assert response.status_code == 200, response.data
        body = response.json()
        assert body["stamped_enrolment_windows"] == 0
        test_user.refresh_from_db()
        assert test_user.mfa_enrolment_deadline == earlier

    def test_the_audit_row_lands_via_the_db_trigger(self, auth_client, test_organisation) -> None:
        from apps.core.models import AuditEventLog, OrganisationSetting

        assert not OrganisationSetting.objects.filter(
            org=test_organisation, setting_key="require_mfa_for_roles"
        ).exists()
        auth_client.put(
            self.url(test_organisation), {"roles": ["Owner"]}, format="json"
        )
        assert AuditEventLog.objects.filter(
            entity_table="organisation_setting"
        ).exists(), "the §11a trigger lands the evidence row on the INSERT"

    def test_the_unknown_key_is_the_typed_400(self, auth_client, test_organisation) -> None:
        response = auth_client.put(
            self.url(test_organisation, "not_a_real_key"),
            {"anything": True},
            format="json",
        )
        assert response.status_code == 400, response.data
        assert response.json()["error"]["code"] == "unknown_policy_key"

    def test_the_unknown_role_is_the_typed_400(self, auth_client, test_organisation) -> None:
        response = auth_client.put(
            self.url(test_organisation), {"roles": ["Not A Role"]}, format="json"
        )
        assert response.status_code == 400, response.data
        assert response.json()["error"]["code"] == "unknown_role"
        assert "Not A Role" in response.json()["error"]["message"]

    def test_the_duplicate_role_is_the_typed_400(self, auth_client, test_organisation) -> None:
        response = auth_client.put(
            self.url(test_organisation), {"roles": ["Owner", "Owner"]}, format="json"
        )
        assert response.status_code == 400, response.data
        assert response.json()["error"]["code"] == "duplicate_role"

    def test_the_non_dict_payload_is_the_typed_400(self, auth_client, test_organisation) -> None:
        response = auth_client.put(
            self.url(test_organisation), ["Owner"], format="json"
        )
        assert response.status_code == 400, response.data
        assert response.json()["error"]["code"] == "invalid_policy_value"

    def test_the_knob_off_empty_list_is_accepted(self, auth_client, test_organisation) -> None:
        response = auth_client.put(
            self.url(test_organisation), {"roles": []}, format="json"
        )
        assert response.status_code == 200, response.data
        body = response.json()
        assert body["setting_value"] == {"roles": []}
        assert body["stamped_enrolment_windows"] == 0

    def test_a_plain_member_cannot_put(self, api_client, test_organisation) -> None:
        limited = _make_limited_member(test_organisation)
        client = _limited_client(api_client, limited)
        response = client.put(
            self.url(test_organisation), {"roles": ["Owner"]}, format="json"
        )
        assert response.status_code == 403, response.data

    def test_the_upsert_reuses_the_row_on_resave(self, auth_client, test_organisation) -> None:
        from apps.core.models import OrganisationSetting

        auth_client.put(
            self.url(test_organisation), {"roles": ["Owner"]}, format="json"
        )
        auth_client.put(
            self.url(test_organisation),
            {"roles": ["Owner", "Admin"]},
            format="json",
        )
        assert (
            OrganisationSetting.objects.filter(
                org=test_organisation, setting_key="require_mfa_for_roles"
            ).count()
            == 1
        ), "the UNIQUE(org_id, setting_key) upsert — a re-save never duplicates"
        row = OrganisationSetting.objects.get(
            org=test_organisation, setting_key="require_mfa_for_roles"
        )
        assert row.setting_value["roles"] == ["Owner", "Admin"]


class TestTheClassificationRider:
    """Leg B: the reg-34 org classification rides the same registry."""

    def url(self, org, key="gst_org_classification"):
        return f"/api/v1/{org.id}/settings/policies/{key}/"

    def test_the_happy_path_stores_the_classification(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        response = auth_client.put(
            self.url(test_organisation),
            {"classification": "regulation_34_business"},
            format="json",
        )
        assert response.status_code == 200, response.data
        body = response.json()
        assert body["setting_key"] == "gst_org_classification"
        assert body["setting_value"] == {"classification": "regulation_34_business"}
        assert body["stamped_enrolment_windows"] == 0, (
            "the classification save stamps nothing (the mfa-only rider)"
        )

    def test_the_out_of_vocabulary_value_is_the_typed_400(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        response = auth_client.put(
            self.url(test_organisation),
            {"classification": "bank-ish"},
            format="json",
        )
        assert response.status_code == 400, response.data
        assert response.json()["error"]["code"] == "invalid_classification"

    def test_both_keys_list_together(self, auth_client, test_organisation) -> None:
        auth_client.put(
            self.url(test_organisation), {"classification": "standard"}, format="json"
        )
        auth_client.put(
            f"/api/v1/{test_organisation.id}/settings/policies/require_mfa_for_roles/",
            {"roles": ["Owner"]},
            format="json",
        )
        response = auth_client.get(
            f"/api/v1/{test_organisation.id}/settings/policies/"
        )
        body = response.json()
        assert {row["setting_key"] for row in body["results"]} == {
            "require_mfa_for_roles",
            "gst_org_classification",
        }
