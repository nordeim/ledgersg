"""P196 / audit report 1's L-1-r1 — the calm, enumeration-blind register.

The 2026-12-12 independent audit (report 1, L-1): "Register returns
``{"email": ["Email already registered."]}`` for an existing address;
tokens are issued immediately with ``email_verified:false``." The
recommended fix named the shape: "Return a uniform 201/202 and email
the owner; require verified email before org creation/sensitive
seams."

The finding validated at source (this cycle's own read):
``RegisterSerializer.validate_email`` raised the field-scoped "Email
already registered." (the enumeration oracle — the audit's live S1.3),
the service's own second check raised the same, and ``register_view``
minted the full P194 token envelope at 201 — the register seam was the
LAST state-disclosing auth surface (the password-reset request and
the verify-email request are already always-calm; the passwordless
begin is already state-blind since P142/M-04).

The P196 minute (docs/REMEDIATION_PLAN_2026-12-12_P196.md §1.2):

- **The calm register**: the SAME 201 body for a fresh email (the
  account IS created, unverified, the P101 verification email still
  mints calmly) and a taken email (NOT created, NOTHING mutated, no
  probe notices — the P142 state-blind precedent: the passwordless
  begin does not notify probed owners either);
- **The token mint RETIRES from register** — the response carries no
  ``user``, no ``tokens``, no session cookie; the login ceremony (the
  password proof) is the only browser mint site (the P194 envelope
  stands at login/refresh/webauthn-login);
- the residual register→login chain oracle is documented honestly
  (inherent without the verified-email gate; bounded by the register
  rate limit + the account-creation trail; the full closure is the
  verified-email org-creation gate, forward-registered with the
  outbox wave).

The 8 rows: 2 calm-pair (the taken + the fresh) · 1 enumeration-blind
pair · 1 no-mint · 2 P101 contract (the verification email behind the
calm body, both directions) · 1 shape-layer control · 1 service
branch.
"""

from __future__ import annotations

import uuid

import pytest
from django.core import mail
from rest_framework import status

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

REGISTER_URL = "/api/v1/auth/register/"

NEW_PW = "P196-Calm-Register-Pass"

# the calm body — ONE shape for both outcomes (the enumeration-blind
# contract's own text; the register never confirms WHICH outcome)
CALM_MESSAGE = (
    # P197 in-step re-aim: the calm body names the verify step (the
    # register→verify→login journey the gates opened).
    "Registration received. If this address is new, an account is "
    "ready — verify the link we emailed you, then sign in."
)


def _payload(email: str) -> dict:
    return {"email": email, "password": NEW_PW, "full_name": "P196 Calm Probe"}


class TestTheCalmRegister:
    def test_a_taken_email_answers_the_calm_201_and_mutates_nothing(
        self, api_client, test_user
    ) -> None:
        """The audit's own probe: registering an EXISTING email. The
        calm contract: 201 with the uniform body (RED at base: the
        400 field error — the enumeration oracle), NO account created,
        and the victim's row UNCHANGED — password hash and verification
        state byte-identical (the probe must never mutate the victim)."""
        before_hash = test_user.password
        before_verified = test_user.email_verified_at
        before_count = AppUser.objects.count()

        response = api_client.post(REGISTER_URL, _payload(test_user.email), format="json")

        assert response.status_code == status.HTTP_201_CREATED, response.data
        assert response.data == {"message": CALM_MESSAGE}, response.data
        assert AppUser.objects.count() == before_count, "no account may be created"

        test_user.refresh_from_db()
        assert test_user.password == before_hash, "the probe must not re-hash the victim"
        assert test_user.email_verified_at == before_verified

    def test_a_fresh_email_creates_the_account_behind_the_same_body(
        self, api_client
    ) -> None:
        """The legitimate flow: a NEW email answers the SAME 201 body
        and the account IS created (unverified — the P101 soft-flag
        contract; the operator signs in with the credentials they just
        chose)."""
        email = f"calm-{uuid.uuid4().hex[:8]}@example.com"

        response = api_client.post(REGISTER_URL, _payload(email), format="json")

        assert response.status_code == status.HTTP_201_CREATED, response.data
        assert response.data == {"message": CALM_MESSAGE}, response.data
        user = AppUser.objects.get(email=email)
        assert user.full_name == "P196 Calm Probe"
        assert user.email_verified_at is None, "the soft-flag contract: unverified"
        assert user.check_password(NEW_PW), "the chosen password is the account's"

    def test_the_pair_is_enumeration_blind(self, api_client, test_user) -> None:
        """The oracle dies at the seam: the taken and the fresh
        responses are BYTE-IDENTICAL — same status, same body, no
        ``user``, no ``tokens``, and no session cookie minted in either
        direction."""
        fresh_email = f"calm-{uuid.uuid4().hex[:8]}@example.com"
        taken = api_client.post(REGISTER_URL, _payload(test_user.email), format="json")
        fresh = api_client.post(REGISTER_URL, _payload(fresh_email), format="json")

        assert taken.status_code == fresh.status_code == status.HTTP_201_CREATED
        assert taken.data == fresh.data, "the bodies must be indistinguishable"
        assert set(taken.data.keys()) == {"message"}
        for response in (taken, fresh):
            assert "tokens" not in response.data
            assert "user" not in response.data
            assert not [c for c in response.cookies.values() if c.value], (
                "the register must never mint a session cookie (the login "
                "ceremony owns the mint)"
            )

    def test_no_tokens_mint_at_register(self, api_client) -> None:
        """The P194 envelope's register mint-site RETIRES: the browser
        channel and the explicit API-client header BOTH answer the calm
        body — no token pair in either channel (RED at base: the P194
        split minted at register)."""
        email = f"calm-{uuid.uuid4().hex[:8]}@example.com"

        browser = api_client.post(REGISTER_URL, _payload(email), format="json")
        assert browser.status_code == status.HTTP_201_CREATED
        assert "tokens" not in browser.data

        email2 = f"calm-{uuid.uuid4().hex[:8]}@example.com"
        api_channel = api_client.post(
            REGISTER_URL, _payload(email2), format="json", **{"X-LedgerSG-API-Client": "v1"}
        )
        assert api_channel.status_code == status.HTTP_201_CREATED
        assert "tokens" not in api_channel.data


class TestTheVerificationContract:
    def test_the_fresh_registration_still_mints_the_verification_email(
        self, api_client
    ) -> None:
        """The P101/A14 contract stands BEHIND the calm body: the fresh
        registration mints the single-use verification email (the
        delivery channel is the test outbox) — the calm register never
        idles the verification loop."""
        email = f"calm-{uuid.uuid4().hex[:8]}@example.com"
        mail.outbox.clear()

        response = api_client.post(REGISTER_URL, _payload(email), format="json")
        assert response.status_code == status.HTTP_201_CREATED

        to_addrs = [m.to for m in mail.outbox]
        assert any(email in to for to in to_addrs), (
            "the registration must still deliver the verification email"
        )

    def test_the_taken_email_mints_nothing(self, api_client, test_user) -> None:
        """The silent no-op control: a taken email sends NO email (no
        probe notices — the P142 state-blind precedent) and the outbox
        is empty for it."""
        mail.outbox.clear()

        response = api_client.post(REGISTER_URL, _payload(test_user.email), format="json")
        assert response.status_code == status.HTTP_201_CREATED

        assert len(mail.outbox) == 0, "the probe must never trigger a delivery"


class TestTheShapeLayer:
    def test_shape_errors_stay_the_field_400(self, api_client) -> None:
        """The control: the shape layer (missing fields, a malformed
        email, a weak password) still answers the DRF field 400 —
        UNIFORM for every address (a malformed probe learns nothing;
        a legitimate mistake still sees its field)."""
        missing = api_client.post(REGISTER_URL, {}, format="json")
        assert missing.status_code == status.HTTP_400_BAD_REQUEST

        bad_email = api_client.post(
            REGISTER_URL,
            {"email": "not-an-email", "password": NEW_PW, "full_name": "X"},
            format="json",
        )
        assert bad_email.status_code == status.HTTP_400_BAD_REQUEST
        assert "email" in bad_email.data["error"]["details"][  # P209 in-step
            "field_errors"
        ]

        weak_pw = api_client.post(
            REGISTER_URL,
            {
                "email": f"calm-{uuid.uuid4().hex[:8]}@example.com",
                "password": "short",
                "full_name": "X",
            },
            format="json",
        )
        assert weak_pw.status_code == status.HTTP_400_BAD_REQUEST
        assert "password" in weak_pw.data["error"]["details"][  # P209 in-step
            "field_errors"
        ]


class TestTheServiceBranch:
    def test_register_user_returns_none_for_a_taken_email(self, test_user) -> None:
        """The service branch: a taken email is the silent no-op
        (``None``) — never a raise (RED at base: the ValidationError
        the view mapped to the 400 field error)."""
        from apps.core.services import auth_service

        result = auth_service.register_user(
            email=test_user.email, password=NEW_PW, full_name="P196 Probe"
        )
        assert result is None

    def test_register_user_creates_for_a_fresh_email(self) -> None:
        from apps.core.services import auth_service

        email = f"calm-{uuid.uuid4().hex[:8]}@example.com"
        result = auth_service.register_user(
            email=email, password=NEW_PW, full_name="P196 Fresh"
        )
        assert result is not None
        assert result.email == email
