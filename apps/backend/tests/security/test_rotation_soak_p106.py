"""P106 — the rotation soak (audit 2's H-06: keep-open-for-soak).

The P105 sprint fixed the rotation gap at the source (the canonical
``outstand()`` step) with RED-first pins. Audit 2's H-06 asks the soak
class before the finding closes: "rotation-storm + revoke-during-
rotation concurrency tests; assert bulk-revoke kills N successors."

This module is the compact soak (functional sequences, deterministic —
the threaded storm harness is the follow-on if the sequences ever
flake):

- a CHAIN of rotations (the storm's sequential form): every successor
  is tracked, every predecessor is blacklisted, the bulk revoke kills
  the whole chain — the password-change promise holds for a session
  that rotated N times, not just once;
- revoke-during-rotation: revoking an OUTSTANDING predecessor by jti
  while its successor stays live is calm and precise (the successor
  survives, the revoked row is gone from the surface).
"""

from __future__ import annotations

import base64
import json
import uuid

import pytest

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


def _user(email: str) -> AppUser:
    from django.utils import timezone as dj_tz  # P197 in-step: the refresh gate

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P106 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),  # P197 in-step: the refresh gate
    )

    user.set_password("testpassword123")
    user.save()
    return user


def _jti_of(raw_refresh: str) -> str:
    payload = raw_refresh.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    return json.loads(base64.urlsafe_b64decode(payload))["jti"]


def _rotate_chain(user, rounds: int) -> list[str]:
    """Sequential rotation: round 1 consumes the login-minted token."""
    from apps.core.services.auth_service import refresh_access_token

    raw = str(_login_refresh(user))
    chain = [raw]
    for _ in range(rounds):
        rotated = refresh_access_token(raw)
        raw = rotated["refresh"]
        chain.append(raw)
    return chain


def _login_refresh(user):
    from rest_framework_simplejwt.tokens import RefreshToken

    return RefreshToken.for_user(user)


class TestRotationChainSoak:
    def test_every_successor_in_a_rotation_chain_is_tracked(self) -> None:
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

        user = _user("soak_chain@example.com")

        chain = _rotate_chain(user, rounds=3)

        jtis = [_jti_of(raw) for raw in chain]
        tracked = set(OutstandingToken.objects.filter(user=user).values_list("jti", flat=True))
        for jti in jtis:
            assert jti in tracked, (
                f"a rotated successor escaped the outstanding list ({jti}) — "
                "the P105 outstand() step must hold for every hop of a chain"
            )

    def test_bulk_revoke_kills_the_whole_rotation_chain(self) -> None:
        from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

        from apps.core.services.auth_service import _blacklist_all_user_tokens

        user = _user("soak_revoke@example.com")

        chain = _rotate_chain(user, rounds=3)
        jtis = [_jti_of(raw) for raw in chain]

        revoked = _blacklist_all_user_tokens(user)

        # the rotation path itself blacklists each consumed predecessor
        # (P105), so the outstanding set at bulk-revoke time is the LIVE
        # successor alone — the count proves the pass ran; the loop below
        # is the actual soak assertion (NOTHING survives).
        assert revoked >= 1, "the bulk revoke must have revoked the live successor"
        for jti in jtis:
            alive = (
                OutstandingToken.objects.filter(user=user, jti=jti)
                .exclude(blacklistedtoken__isnull=False)
                .exists()
            )
            assert not alive, f"a rotated session survived the password-change bulk revoke ({jti})"

    def test_the_live_rotated_chain_is_invisible_after_revoke(self) -> None:
        from apps.core.services.auth_service import _blacklist_all_user_tokens, list_sessions

        user = _user("soak_list@example.com")

        chain = _rotate_chain(user, rounds=2)
        live_jti = _jti_of(chain[-1])

        _blacklist_all_user_tokens(user)

        sessions = list_sessions(user, current_jti=live_jti)
        assert sessions == [], (
            "after a credential change NO rotated session may remain visible — "
            "the false-recovery-assurance posture audit 2 flagged"
        )


class TestRevokeDuringRotation:
    def test_revoking_an_outstanding_predecessor_spares_the_successor(self) -> None:
        from apps.core.services.auth_service import (
            list_sessions,
            refresh_access_token,
            revoke_session,
        )

        user = _user("soak_mid@example.com")

        r1 = str(_login_refresh(user))
        rotated = refresh_access_token(r1)
        r2 = rotated["refresh"]

        # the operator revokes the PREDECESSOR while the successor is live
        revoke_session(user, _jti_of(r1))

        sessions = list_sessions(user, current_jti=_jti_of(r2))
        jtis = [s["jti"] for s in sessions]
        assert _jti_of(r2) in jtis, "the live successor survives the predecessor's revoke"
        assert _jti_of(r1) not in jtis, "the revoked row leaves the surface"
        assert [s for s in sessions if s["is_current"]][0]["jti"] == _jti_of(r2)
