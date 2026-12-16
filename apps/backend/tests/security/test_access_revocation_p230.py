"""P230 — the seam-completion wave (the P229 follow-on, session 465).

The finding (this session's fresh-eyes audit of the P229 changes,
confirmed at source): the P229 resource-layer cutoff guards ONLY the
auth namespace — TWELVE view modules (101 view classes) override
``authentication_classes = [JWTAuthentication]`` with STOCK SimpleJWT
(signature+expiry, no cutoff check), so a pre-cutoff access token
still authenticates on every business surface (invoices, banking,
journals, GST, COA, Peppol, reports, PDPA, orgs, members, fiscal,
the audit log) until its TTL. And the refresh rotation never
consults the cutoff: a rotation straddling the security event (the
presented token passes the blacklist check before the sweep's
SELECT, the successor is outstood after it) escapes blacklisting
entirely — the successor's access tokens carry ``iat > cutoff`` and
pass every check.

The P230 fix (this file's contract — RED first, then GREEN):

- **(B1) The class unification:** the 12 modules repoint to the
  project's ``CORSJWTAuthentication`` (the settings default — the
  per-view stock import was the drift; the OPTIONS-skip contract is
  identical to the auth namespace every e2e test exercises).
- **(B2) The refresh-rotation cutoff:** ``refresh_access_token``
  refuses a refresh token whose ``iat`` names a second strictly
  before the row's cutoff (the SAME floored STRICT-``<`` semantics
  as the access side; the straddle race shrinks to the sub-second
  residual).
- **(B3) The webauthn atomic tails** (rows c1-c2 pin the six-event
  family: the passkey arm/remove stamp the cutoff through the same
  seam — the "four events" wording in the living docs understated).
- **(B5) The iat coercion guard** (row d1): a signed token with a
  non-numeric ``iat`` answers the typed 401, never a 500.

Rows a1-a12 (the per-module refusals) + b1 (the refresh refusal) +
d1 (the garbage-iat guard) are RED on the unfixed tree; a13/b2 are
the honest-living controls; c1/c2 pin the six-event family (GREEN —
the stamping itself landed in P229).
"""

from __future__ import annotations

import time
from datetime import UTC, datetime
from typing import TYPE_CHECKING, cast
from uuid import uuid4

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.core.services import webauthn_service

if TYPE_CHECKING:
    from rest_framework.response import Response

    from tests.security.software_authenticator import SoftwareAuthenticator

pytestmark = pytest.mark.django_db

PW = "p230-seam-fixture-pass"
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)

# The twelve business modules (rows a1-a12): one org-scoped GET per
# module — the endpoint only matters as a representative of the
# module's view family (the authentication class is module-wide).
BUSINESS_ENDPOINTS = [
    ("a1_coa", "accounts/"),
    ("a2_banking", "banking/bank-accounts/"),
    ("a3_journal", "journal-entries/entries/"),
    ("a4_peppol", "peppol/transmission-log/"),
    ("a5_gst", "gst/tax-codes/"),
    ("a6_invoicing", "invoicing/contacts/"),
    ("a7_reporting", "reports/dashboard/metrics/"),
    ("a8_audit_log", "audit-log/"),
    ("a9_pdpa", "pdpa/subject-access/"),
    ("a10_organisations", ""),
    ("a11_members", "members/"),
    ("a12_fiscal", "fiscal-periods/"),
]


def _user_with_org(email: str) -> tuple[AppUser, Organisation]:
    """A user with a full-flags role on a fresh org — the business
    endpoints answer their member-facing GETs (or a permission 403 at
    worst); the row's truth is the AUTHENTICATION verdict, which runs
    before every permission check."""
    user = AppUser.objects.create(
        id=uuid4(),
        email=email,
        full_name=f"P230 {email}",
        is_active=True,
        # the P197 refresh gate refuses unverified lineages — the
        # b2 control must reach the rotation itself
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    org = Organisation.objects.create(
        id=uuid4(),
        name=f"P230 Seam Org {uuid4().hex[:6]}",
        legal_name="P230 Seam Org Pte Ltd",
        uen=f"T230{uuid4().hex[:8].upper()}",
        entity_type="PRIVATE_LIMITED",
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )
    role = Role.objects.create(
        org=org,
        name="P230 Full Member",
        can_manage_org=True,
        can_manage_users=True,
        can_manage_coa=True,
        can_create_invoices=True,
        can_approve_invoices=True,
        can_void_invoices=True,
        can_create_journals=True,
        can_manage_banking=True,
        can_file_gst=True,
        can_view_reports=True,
        can_export_data=True,
        can_view_contact_pii=True,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    return user, org


def _access(user: AppUser) -> str:
    from rest_framework_simplejwt.tokens import RefreshToken

    return str(RefreshToken.for_user(user).access_token)


# P235: the typed shape (the tests-tree mypy slice)
def _assert_revoked_401(response: Response) -> None:
    """The typed 401 contract (the p229 idiom): the envelope carries
    the re-login remedy whichever renderer wrapped it."""
    assert response.status_code == status.HTTP_401_UNAUTHORIZED, (
        f"expected the typed 401, got {response.status_code}: "
        f"{getattr(response, 'data', None)!r}"
    )
    body = response.data
    text = str(body.get("detail") or body.get("error", {}).get("message", ""))
    assert "sign in again" in text.lower(), f"unexpected 401 body: {body!r}"


# P235: the typed shape (the tests-tree mypy slice)
def _call(token: str, path: str) -> Response:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client.get(path)


class TestTheBusinessSurfaceRevocationP230:
    """Rows a1-a12: a pre-cutoff access token is refused on ONE
    endpoint per business module (the stock-class bypass, Y1); row
    a13: the fresh-token control."""

    @pytest.mark.parametrize(
        "row,suffix",
        BUSINESS_ENDPOINTS,
        ids=[row for row, _ in BUSINESS_ENDPOINTS],
    )
    def test_the_pre_cutoff_token_is_refused_per_module(
        self, row: str, suffix: str
    ) -> None:
        user, org = _user_with_org(f"p230-{row}@ledgersg.sg")
        path = f"/api/v1/{org.pk}/{suffix}"
        token = _access(user)
        before = _call(token, path)
        # the pre-stamp call proves the token AUTHENTICATED (a 401
        # would mean the auth layer refused it — never with a fresh
        # token on a healthy class; a 403 is a permission verdict)
        assert before.status_code != status.HTTP_401_UNAUTHORIZED, (
            f"{row}: the fresh token should authenticate, got "
            f"{before.status_code}: {getattr(before, 'data', None)!r}"
        )
        time.sleep(1.1)  # the stamp must land in a LATER second
        user.access_revoked_before = timezone.now()
        user.save(update_fields=["access_revoked_before", "updated_at"])
        _assert_revoked_401(_call(token, path))

    def test_a13_a_fresh_token_on_a_business_endpoint_lives(self) -> None:
        """The honest-living control: a post-cutoff mint passes the
        business surface (the re-login remedy works everywhere)."""
        user, org = _user_with_org("p230-control@ledgersg.sg")
        user.access_revoked_before = timezone.now()
        user.save(update_fields=["access_revoked_before", "updated_at"])
        time.sleep(1.1)  # clear the stamp's second — the mint must live
        token = _access(user)
        response = _call(token, f"/api/v1/{org.pk}/accounts/")
        assert response.status_code != status.HTTP_401_UNAUTHORIZED


class TestTheRefreshRotationCutoffP230:
    """Rows b1-b2: the rotation consults the cutoff (Y2)."""

    def test_b1_a_pre_cutoff_refresh_token_is_refused(self) -> None:
        from rest_framework_simplejwt.tokens import RefreshToken

        from apps.core.services import auth_service
        from common.exceptions import ValidationError

        user, _org = _user_with_org("p230-refresh@ledgersg.sg")
        refresh = RefreshToken.for_user(user)
        time.sleep(1.1)  # the stamp must land in a LATER second
        user.access_revoked_before = timezone.now()
        user.save(update_fields=["access_revoked_before", "updated_at"])
        with pytest.raises(ValidationError) as exc:
            auth_service.refresh_access_token(str(refresh))
        assert exc.value.code == "access_revoked", (
            f"the rotation must refuse with the typed access_revoked, "
            f"got {exc.value.code!r}"
        )

    def test_b2_a_fresh_post_cutoff_lineage_rotates(self) -> None:
        from rest_framework_simplejwt.tokens import RefreshToken

        from apps.core.services import auth_service

        user, _org = _user_with_org("p230-rotate@ledgersg.sg")
        user.access_revoked_before = timezone.now()
        user.save(update_fields=["access_revoked_before", "updated_at"])
        time.sleep(1.1)  # clear the stamp's second — the mint must live
        refresh = RefreshToken.for_user(user)
        rotated = auth_service.refresh_access_token(str(refresh))
        assert rotated["access"], "the fresh lineage rotates cleanly"


class TestTheSixEventFamilyP230:
    """Rows c1-c2: the passkey arm/remove stamp the cutoff through
    the same seam (the six-event family the living docs understate;
    the stamping itself landed with P229 — these rows PIN it)."""

    # P235: the typed shape (the tests-tree mypy slice)
    def _authenticator(self, user: AppUser) -> SoftwareAuthenticator:
        from tests.security.software_authenticator import SoftwareAuthenticator

        return SoftwareAuthenticator(
            rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes
        )

    # P235: the typed shape (the tests-tree mypy slice)
    def _enroll(self, user: AppUser) -> SoftwareAuthenticator:
        from tests.security.software_authenticator import b64url_decode

        authenticator = self._authenticator(user)
        begin = webauthn_service.begin_registration(user, PW)
        options = cast("dict[str, object]", begin["public_key"])
        challenge = b64url_decode(cast("str", options["challenge"]))
        payload = authenticator.registration_response(challenge)
        webauthn_service.finish_registration(user, payload, PW)
        return authenticator

    def test_c1_the_passkey_arm_stamps_the_cutoff(self) -> None:
        user, _org = _user_with_org("p230-pk-arm@ledgersg.sg")
        user.refresh_from_db()
        assert user.access_revoked_before == EPOCH  # the opt-in default
        self._enroll(user)
        user.refresh_from_db()
        assert user.access_revoked_before > EPOCH, (
            "the passkey arm is a security-lifecycle event — the "
            "cutoff must stamp (the six-event family)"
        )

    def test_c2_the_passkey_removal_stamps_the_cutoff(self) -> None:
        from apps.core.models import WebauthnCredential
        from tests.security.software_authenticator import b64url_decode

        user, _org = _user_with_org("p230-pk-rm@ledgersg.sg")
        authenticator = self._enroll(user)
        user.refresh_from_db()
        arm_stamp = user.access_revoked_before
        row = WebauthnCredential.objects.filter(
            user=user, revoked_at=None
        ).first()
        assert row is not None
        time.sleep(1.1)  # the removal's stamp must land in a LATER second
        # the P194 step-up window opens through the passkey itself
        begin = webauthn_service.begin_step_up(user)
        options = cast("dict[str, object]", begin["public_key"])
        challenge = b64url_decode(cast("str", options["challenge"]))
        payload = authenticator.assertion_response(challenge, sign_count=1)
        webauthn_service.finish_assertion(
            payload, sid="p230-removal-sid", scope="passkey_removal"
        )
        webauthn_service.remove_credential(
            user, row.credential_id, PW, sid="p230-removal-sid"
        )
        user.refresh_from_db()
        assert user.access_revoked_before > arm_stamp, (
            "the passkey removal is a security-lifecycle event — the "
            "cutoff must move (the disarm parity)"
        )


class TestTheIatCoercionGuardP230:
    """Row d1: a signed token with a non-numeric iat answers the
    typed 401, never an unhandled 500 (the coercion is ours —
    SimpleJWT's verify() checks only exp/jti/type)."""

    def test_d1_an_out_of_range_iat_claim_is_refused_not_500(self) -> None:
        """The reachable coercion hazard: PyJWT 2.15.1's _validate_iat
        rejects the non-int and the FUTURE iat at decode (the stock
        token_not_valid 401) — but a huge NEGATIVE integer iat passes
        decode AND verify (exp/jti/type only) and reaches OUR
        datetime.fromtimestamp, which raises ValueError/OverflowError
        unhandled on the unfixed tree (the 500). The P230 guard
        answers the typed 401."""
        from rest_framework_simplejwt.tokens import AccessToken

        user, org = _user_with_org("p230-garbage@ledgersg.sg")
        token = AccessToken()
        token.payload["user_id"] = str(user.pk)
        token.payload["iat"] = -(10**20)
        response = _call(str(token), f"/api/v1/{org.pk}/accounts/")
        _assert_revoked_401(response)

    def test_d1b_a_string_iat_claim_is_refused_at_decode(self) -> None:
        """The pin: the non-numeric iat never reaches our coercion —
        PyJWT rejects it at decode with the stock 401 (never a 500;
        the pre-P230 tree was already safe on THIS shape)."""
        from rest_framework_simplejwt.tokens import AccessToken

        user, org = _user_with_org("p230-str-iat@ledgersg.sg")
        token = AccessToken()
        token.payload["user_id"] = str(user.pk)
        token.payload["iat"] = "not-a-timestamp"
        response = _call(str(token), f"/api/v1/{org.pk}/accounts/")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
