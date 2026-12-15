"""
P194 (report 2's M-08) — ONE central step-up sensitivity registry, and
the five ungated comparably-sensitive operations join the gated family.

The audit's finding (Reasoned): TOTP deactivation requires password +
fresh step-up, but passkey removal requires only password;
organisation deactivation, GST registration/deregistration, GST
settings changes and bank-detail changes have NO step-up call at all —
a stolen privileged access token can alter organisation/GST/banking
configuration without a fresh factor.

The fix's shape (the audit's own recommendation): ``STEP_UP_SCOPES`` is
the ONE central sensitivity policy (``require_step_up`` validates
membership — an unregistered scope is a fail-closed programming error,
drift can never silently ungat a seam); the five new gates ride the
same three-tier doctrine every standing gate rides:

  * an MFA-ENABLED actor needs the fresh session-lineage-bound window
    (the typed 403 ``mfa_step_up_required`` carrying the scope);
  * a factor-less UNPRIVILEGED actor passes (the P150 opt-in tier);
  * a factor-less PRIVILEGED actor passes only within the 14-day
    enrolment window (the P150 countdown — the same grandfather the
    standing gates ride; the fresh-substrate bootstrap and the
    scripts/e2e users are all within it by design).

The GST-settings gate is CONDITIONAL: only a PATCH touching the
GST-critical subset (gst_registered / gst_reg_number / gst_reg_date /
gst_scheme / gst_filing_frequency) demands the window — a profile-only
PATCH stays ungated (proportionality).
"""

from __future__ import annotations

import base64
import json
import uuid
from typing import TYPE_CHECKING

import pytest
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser
from apps.core.services import webauthn_service
from apps.core.services.auth_service import generate_tokens

if TYPE_CHECKING:
    from apps.core.models import Organisation

pytestmark = pytest.mark.django_db

_OLD_PW = "testpassword123"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"
PASSKEY_REMOVE = "/api/v1/auth/webauthn/{credential_id}/"
ORG_DETAIL = "/api/v1/{org_id}/"
GST_TOGGLE = "/api/v1/{org_id}/gst/"
ORG_SETTINGS = "/api/v1/{org_id}/settings/"
BANK_ACCOUNT = "/api/v1/{org_id}/banking/bank-accounts/{account_id}/"

# the standing scopes + the P194 five — the central registry's census
STANDING_SCOPES = {
    "filing",
    "gst_amend",
    "gst_payment",
    "payments",
    "exports",
    "role_grants",
    "mfa_deactivate",
}
P194_SCOPES = {
    "passkey_removal",
    "org_deactivation",
    "gst_registration",
    "gst_settings",
    "bank_details",
}


def _enroll_passkey(user: AppUser):
    """Register a live passkey through the service seam; returns the
    bound software authenticator (the P178 helper's own shape)."""
    from tests.security.software_authenticator import (
        SoftwareAuthenticator,
        b64url_decode,
    )

    authenticator = SoftwareAuthenticator(
        rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes
    )
    begin = webauthn_service.begin_registration(user, _OLD_PW)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    webauthn_service.finish_registration(
        user, authenticator.registration_response(challenge), _OLD_PW
    )
    return authenticator


def _sid_of(tokens: dict) -> str:
    """The P149 session-lineage sid off the minted access token."""
    payload_b64 = tokens["access"].split(".")[1]
    payload = json.loads(base64.urlsafe_b64decode(payload_b64 + "=="))
    sid = payload.get("sid")
    assert isinstance(sid, str), "generate_tokens mints the lineage sid"
    return sid


def _sid_client(user: AppUser) -> tuple[APIClient, str, str]:
    """A client whose token carries the sid lineage + the password
    (the passkey removal's re-auth) + the sid itself."""
    tokens = generate_tokens(user)
    sid = _sid_of(tokens)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client, sid, _OLD_PW


def _open_step_up_window(
    user: AppUser, authenticator, sid: str, scope: str | None = None
) -> None:
    """The webauthn step-up ceremony (the passkey is the actor's
    factor) bound to the CALLER's sid lineage. P218: the window is
    stamped for the seam's OWN scope (the whole-registry stamping — a
    window covers only its own scope)."""
    from tests.security.software_authenticator import b64url_decode

    begin = webauthn_service.begin_step_up(user)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.assertion_response(challenge, sign_count=1)
    webauthn_service.finish_assertion(payload, sid=sid, scope=scope)


def _assert_step_up_refusal(response, scope: str) -> None:
    assert response.status_code == status.HTTP_403_FORBIDDEN, response.data
    assert response.data["error"]["code"] == "mfa_step_up_required"
    assert response.data["error"]["details"]["scope"] == scope


def _bank_account_row(org, user_id):
    from apps.core.models import Account, BankAccount

    gl = Account.objects.create(
        org=org,
        code="1100",
        name="P194 Gate GL Account",
        account_type="ASSET",
        is_active=True,
        is_bank=True,
    )
    return BankAccount.objects.create(
        id=uuid.uuid4(),
        org=org,
        account_name="P194 Gate Account",
        account_number="123-456-789",
        bank_name="Test Bank",
        currency="SGD",
        gl_account=gl,
        is_active=True,
    )


# ---------------------------------------------------------------------------
# 1. the central registry
# ---------------------------------------------------------------------------


class TestTheCentralRegistryP194:
    def test_the_registry_lists_every_gated_scope(self) -> None:
        from apps.core.services.mfa_service import STEP_UP_SCOPES

        assert STANDING_SCOPES.issubset(STEP_UP_SCOPES), (
            "the standing census must hold (the registry is additive)"
        )
        assert P194_SCOPES.issubset(STEP_UP_SCOPES), (
            "the P194 five must ride the central registry"
        )

    def test_an_unregistered_scope_fails_closed(self, test_user) -> None:
        """Drift can never silently ungat a seam: an unknown scope is a
        LOUD programming error, never a silent pass."""
        from apps.core.services.mfa_service import require_step_up

        with pytest.raises(ValueError, match="unregistered step-up scope"):
            require_step_up(test_user.id, scope="never-registered")

    def test_the_gates_family_source_parity(self) -> None:
        """The audit's own parity ask: passkey removal joins the
        password + step-up family TOTP deactivation rides (the
        source-level row — both removal services carry the gate)."""
        from pathlib import Path

        webauthn = Path(webauthn_service.__file__).read_text(encoding="utf-8")
        assert 'scope="passkey_removal"' in webauthn, (
            "remove_credential's step-up gate (the TOTP disarm's parity)"
        )


# ---------------------------------------------------------------------------
# 2. passkey removal (the parity head — the audit's own named seam)
# ---------------------------------------------------------------------------


class TestPasskeyRemovalGateP194:
    def test_an_mfa_enabled_actor_without_window_is_refused(
        self, test_user: AppUser
    ) -> None:
        _enroll_passkey(test_user)
        client, sid, password = _sid_client(test_user)
        credential_id = _live_credential_id(test_user)

        response = client.delete(
            PASSKEY_REMOVE.format(credential_id=credential_id),
            {"password": password},
            format="json",
        )
        _assert_step_up_refusal(response, "passkey_removal")

    def test_a_fresh_window_passes_the_removal(self, test_user) -> None:
        authenticator = _enroll_passkey(test_user)
        client, sid, password = _sid_client(test_user)
        _open_step_up_window(test_user, authenticator, sid, scope="passkey_removal")
        credential_id = _live_credential_id(test_user)

        response = client.delete(
            PASSKEY_REMOVE.format(credential_id=credential_id),
            {"password": password},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data

    def test_a_factorless_unprivileged_actor_passes(self, db):
        """The P150 opt-in tier: the unprivileged FACTOR-LESS caller is
        never forced (the enrolment doctrine's own tier — the gate
        consults the privileged enrolment and returns; the removal then
        refuses on the unknown credential, never on the window)."""
        user = AppUser.objects.create(
            id=uuid.uuid4(),
            email="p194-unpriv-passkey@t.sg",
            full_name="Unpriv",
            is_active=True,
        )
        user.set_password(_OLD_PW)
        user.save()
        client, sid, password = _sid_client(user)

        response = client.delete(
            PASSKEY_REMOVE.format(credential_id="not-a-real-credential-id"),
            {"password": password},
            format="json",
        )
        assert response.status_code != status.HTTP_403_FORBIDDEN, (
            "the factor-less UNPRIVILEGED tier never meets the step-up "
            "gate (the P150 opt-in contract)"
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.data
        assert response.data["error"]["code"] == "webauthn_credential_unknown"


def _live_credential_id(user: AppUser) -> str:
    from apps.core.models import WebauthnCredential

    row = WebauthnCredential.objects.filter(user=user, revoked_at=None).first()
    assert row is not None, "the fixture enrolled a live passkey"
    return row.credential_id


# ---------------------------------------------------------------------------
# 3. organisation deactivation
# ---------------------------------------------------------------------------


class TestOrgDeactivationGateP194:
    def test_an_mfa_enabled_owner_without_window_is_refused(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)

        response = client.delete(
            ORG_DETAIL.format(org_id=test_organisation.id), format="json"
        )
        _assert_step_up_refusal(response, "org_deactivation")

    def test_a_fresh_window_deactivates(self, test_user, test_organisation) -> None:
        authenticator = _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)
        _open_step_up_window(test_user, authenticator, sid, scope="org_deactivation")

        response = client.delete(
            ORG_DETAIL.format(org_id=test_organisation.id), format="json"
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT, response.data

    def test_a_factorless_owner_within_the_window_passes(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        """The P150 countdown tier (the standing conftest shape: the
        factor-less Owner inside the 14-day grandfather)."""
        response = auth_client.delete(
            ORG_DETAIL.format(org_id=test_organisation.id), format="json"
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT, response.data


# ---------------------------------------------------------------------------
# 4. the GST registration toggle (both directions)
# ---------------------------------------------------------------------------


class TestGstRegistrationGateP194:
    def test_the_registration_without_window_is_refused(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)

        response = client.post(
            GST_TOGGLE.format(org_id=test_organisation.id),
            {"gst_reg_number": "M99999999K", "gst_reg_date": "2026-01-01"},
            format="json",
        )
        _assert_step_up_refusal(response, "gst_registration")

    def test_the_deregistration_without_window_is_refused(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)

        response = client.delete(
            GST_TOGGLE.format(org_id=test_organisation.id), format="json"
        )
        _assert_step_up_refusal(response, "gst_registration")

    def test_a_fresh_window_registers(self, test_user, test_organisation) -> None:
        authenticator = _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)
        _open_step_up_window(test_user, authenticator, sid, scope="gst_registration")

        response = client.post(
            GST_TOGGLE.format(org_id=test_organisation.id),
            {"gst_reg_number": "M99999999K", "gst_reg_date": "2026-01-01"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data


# ---------------------------------------------------------------------------
# 5. the GST-critical settings subset (the CONDITIONAL gate)
# ---------------------------------------------------------------------------


class TestGstSettingsGateP194:
    def test_a_gst_critical_patch_without_window_is_refused(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)

        response = client.patch(
            ORG_SETTINGS.format(org_id=test_organisation.id),
            {"gst_filing_frequency": "monthly"},
            format="json",
        )
        _assert_step_up_refusal(response, "gst_settings")

    def test_a_profile_only_patch_stays_ungated(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        """The proportionality row: a non-GST PATCH never demands the
        window (the audit asks for the tax-critical subset only)."""
        _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)

        response = client.patch(
            ORG_SETTINGS.format(org_id=test_organisation.id),
            {"name": "Renamed P194 Org"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data

    def test_a_fresh_window_patches_the_gst_field(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        authenticator = _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)
        _open_step_up_window(test_user, authenticator, sid, scope="gst_settings")

        response = client.patch(
            ORG_SETTINGS.format(org_id=test_organisation.id),
            {"gst_filing_frequency": "monthly"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data


# ---------------------------------------------------------------------------
# 6. bank-detail changes (the PATCH — the money-routing mutation)
# ---------------------------------------------------------------------------


class TestBankDetailsGateP194:
    def test_a_bank_detail_patch_without_window_is_refused(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)
        account = _bank_account_row(test_organisation, test_user.id)

        response = client.patch(
            BANK_ACCOUNT.format(
                org_id=test_organisation.id, account_id=account.id
            ),
            {"account_name": "Renamed P194 Account"},
            format="json",
        )
        _assert_step_up_refusal(response, "bank_details")

    def test_a_fresh_window_patches_the_bank_detail(
        self, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        authenticator = _enroll_passkey(test_user)
        client, sid, _ = _sid_client(test_user)
        _open_step_up_window(test_user, authenticator, sid, scope="bank_details")
        account = _bank_account_row(test_organisation, test_user.id)

        response = client.patch(
            BANK_ACCOUNT.format(
                org_id=test_organisation.id, account_id=account.id
            ),
            {"account_name": "Renamed P194 Account"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data

    def test_the_factorless_owner_within_the_window_patches(
        self, auth_client: APIClient, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        account = _bank_account_row(test_organisation, test_user.id)

        response = auth_client.patch(
            BANK_ACCOUNT.format(
                org_id=test_organisation.id, account_id=account.id
            ),
            {"account_name": "Owner Renamed"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
