"""P295/Wave E — the logout route's own identity gate (the register's
standing row, re-validated at HEAD af5ad4ea;
``docs/REMEDIATION_PLAN_2026-12-23_P295.md`` §1 Wave E).

The registered finding (P293's Info-7, present since P291, fail-loud):
``logout_view`` presents the refresh token to ``logout_user`` with NO
check that the token belongs to ``request.user`` — the fence write
takes ``user_id`` from the refresh PAYLOAD while the RLS GUC
``app.current_user_id`` is set from the ACCESS-TOKEN caller. A
cross-user presentation (an authenticated user presenting ANOTHER
user's refresh token) hits the
``WITH CHECK (user_id = core.current_user_id())`` RLS policy and
answers an unhandled 500 — fail-loud, never fail-silent, but a 500 on
a statutory auth route is the wrong loud (dev/test run superuser-blind
to it — the same blindness class as P285's R5-H-04; zero tests covered
the cross-user shape).

The gate: ``logout_user`` gains the keyword-only ``caller_id`` — both
sides canonicalize through the existing ``_canonical_uuid``; a
mismatch answers the TYPED ValidationError (the refresh route's own
401 mapping family) BEFORE the blacklist AND before the fence write —
a foreign-credential presentation takes NO side effects (a possessor
must not DoS the victim's lineage; the refusal itself is the report).
``caller_id=None`` (the default) keeps the standalone-service shape.
"""

from __future__ import annotations

import uuid as uuid_module
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import pytest
from django.utils import timezone
from rest_framework import status

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser

pytestmark = pytest.mark.django_db

LOGOUT = "/api/v1/auth/logout/"
PW = "p295-identity-gate-pass"
API_CLIENT_HEADERS = {"X-LedgerSG-API-Client": "v1"}


def _user(email: str) -> AppUser:
    from apps.core.models import AppUser

    user = AppUser.objects.create(
        email=email,
        full_name=f"P295 {email}",
        is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    return user


def _mint_refresh(
    owner: AppUser, *, sid: str = "p295-sid", user_id: Any = None
) -> str:
    """A signature-valid refresh token for OWNER (or an explicit
    override user_id claim — the falsy/non-canonical twin class)."""
    from rest_framework_simplejwt.state import token_backend
    from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

    jti = uuid_module.uuid4().hex
    token = str(token_backend.encode({
        "token_type": "refresh",
        "exp": int(datetime(2030, 1, 1, tzinfo=UTC).timestamp()),
        "iat": int(datetime(2026, 1, 1, tzinfo=UTC).timestamp()),
        "jti": jti,
        "sid": sid,
        "user_id": str(owner.id) if user_id is None else user_id,
    }))
    OutstandingToken.objects.create(
        user=owner, jti=jti, token=token,
        expires_at=datetime(2030, 1, 1, tzinfo=UTC),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    return token


def _fence_rows(user: AppUser, sid: str) -> int:
    from apps.core.models import SessionRevoke

    return SessionRevoke.objects.filter(
        user_id=user.id, sid=sid
    ).count()


def _blacklisted(token: str) -> bool:
    """Whether the presented refresh token's jti carries a Blacklisted
    row (the logout's blacklist half)."""
    from rest_framework_simplejwt.state import token_backend
    from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken

    payload = token_backend.decode(token, verify=False)  # type: ignore[arg-type]
    return BlacklistedToken.objects.filter(
        token__jti=payload["jti"]
    ).exists()


class TestTheLogoutIdentityGateP295:
    """E1/E3: the cross-user shape answers the typed refusal — never
    the RLS 500, never a side effect on the victim's lineage."""

    def test_e1_a_foreign_token_answers_the_typed_refusal(
        self, test_user: AppUser
    ) -> None:
        """The registered shape: caller A presents user B's refresh
        token. Pre-P295 the fence write (user_id=B) under A's RLS GUC
        answered the unhandled RLS 500; the gate refuses TYPED before
        any write — no fence row, no blacklist (a possessor must not
        DoS the victim's lineage)."""
        from apps.core.services.auth_service import logout_user
        from common.exceptions import ValidationError

        caller = test_user
        owner = _user("p295-owner@ledgersg.sg")
        token = _mint_refresh(owner, sid="p295-e1-sid")

        with pytest.raises(ValidationError) as exc_info:
            logout_user(token, caller_id=caller.id)

        assert exc_info.value.code == "refresh_not_owned", (
            f"the typed refusal's own code (got {exc_info.value.code!r})"
        )
        # NO side effects: the fence row never landed for the owner
        assert _fence_rows(owner, "p295-e1-sid") == 0, (
            "a foreign presentation must not write the victim's fence row"
        )
        assert not _blacklisted(token), (
            "a foreign presentation must not blacklist the victim's "
            "token (the DoS vector the gate closes)"
        )

    def test_e1b_the_view_maps_the_refusal_to_401(
        self, api_client: APIClient
    ) -> None:
        """E2: the view passes caller_id and maps the typed refusal to
        the 401 envelope (the refresh view's own shape)."""
        caller = _user("p295-view-caller@ledgersg.sg")
        owner = _user("p295-view-owner@ledgersg.sg")
        token = _mint_refresh(owner, sid="p295-e1b-sid")

        api_client.force_authenticate(user=caller)
        resp = api_client.post(
            LOGOUT,
            {"refresh": token},
            format="json",
            headers=API_CLIENT_HEADERS,
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED, (
            f"the cross-user logout answers 401 (got "
            f"{resp.status_code}: {resp.content[:300]!r})"
        )
        body = resp.json()
        assert body["error"]["code"] == "refresh_not_owned", body
        assert _fence_rows(owner, "p295-e1b-sid") == 0
        assert not _blacklisted(token)

    def test_e1c_the_lawful_same_user_logout_still_lands(
        self, test_user: AppUser
    ) -> None:
        """The control: the gate never weakens a lawful logout — the
        owner's own presentation still blacklists + fences (200's
        service half)."""
        from apps.core.services.auth_service import logout_user

        owner = test_user
        token = _mint_refresh(owner, sid="p295-e1c-sid")
        logout_user(token, caller_id=owner.id)

        assert _fence_rows(owner, "p295-e1c-sid") == 1, (
            "the lawful fence row lands"
        )
        assert _blacklisted(token), "the lawful blacklist runs"

    def test_e1d_the_standalone_service_shape_holds(
        self, test_user: AppUser
    ) -> None:
        """The control: caller_id=None (the direct test/admin callers)
        keeps the pre-gate behavior — the service stays
        standalone-drivable."""
        from apps.core.services.auth_service import logout_user

        owner = test_user
        token = _mint_refresh(owner, sid="p295-e1d-sid")
        logout_user(token)  # no caller gate

        assert _fence_rows(owner, "p295-e1d-sid") == 1
        assert _blacklisted(token)

    def test_e1e_a_non_canonical_claim_twin_answers_the_typed_refusal(
        self, test_user: AppUser
    ) -> None:
        """The twin: a signature-valid token with a non-canonical
        user_id claim (the empty string) under a REAL caller — the
        canonicalization refuses it typed (never the 500, never the
        P293-era fence-read class)."""
        from apps.core.services.auth_service import logout_user
        from common.exceptions import ValidationError

        caller = test_user
        owner = _user("p295-twin-owner@ledgersg.sg")
        token = _mint_refresh(owner, sid="p295-e1e-sid", user_id="")

        with pytest.raises(ValidationError) as exc_info:
            logout_user(token, caller_id=caller.id)
        assert exc_info.value.code == "refresh_not_owned", (
            f"the non-canonical twin answers the gate's typed refusal "
            f"(got {exc_info.value.code!r})"
        )
        assert _fence_rows(owner, "p295-e1e-sid") == 0
        assert not _blacklisted(token)
