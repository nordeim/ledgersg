"""P285 Wave C1 — the replay family revocation (report 5's M-05;
``docs/REMEDIATION_PLAN_2026-12-22_P285.md`` §1, §3 decision 3).

The audits' exact exhibit: a replayed (already-blacklisted) refresh
token is REFUSED, but its family SURVIVES — the newest rotated token
still authenticates. The replay of a rotated predecessor proves the
lineage's secrecy is lost (a hostile client retained the
predecessor); the newest successor is not innocent evidence. The fix
(the whole ``sid`` lineage dies, the P251 fence's own vocabulary):

- every outstanding token of the lineage is blacklisted;
- the ``SessionRevoke`` fence row lands (reason ``REPLAY``) — the
  rotation fence and the resource layer refuse every future
  presentation of the lineage;
- a CRITICAL audit row lands (a revocation that cannot be audited
  does not happen);
- then the typed refusal.
"""

from __future__ import annotations

import base64
import json
import uuid
from typing import Any

import pytest

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


def _user(email: str) -> AppUser:
    from django.utils import timezone as dj_tz  # P197 in-step: the refresh gate

    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P285 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),  # P197 in-step: the refresh gate
    )


def _sid_of(raw_refresh: str) -> str:
    payload = raw_refresh.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    import typing

    claims: dict[str, Any] = typing.cast(
        "dict[str, Any]", json.loads(base64.urlsafe_b64decode(payload))
    )
    return str(claims["sid"])


def _lineage_refresh(user: AppUser, sid: str) -> str:
    """A login-shaped refresh token carrying the P149 lineage id —
    the sid is minted once at login and rides every rotation."""
    from rest_framework_simplejwt.tokens import RefreshToken

    token = RefreshToken.for_user(user)
    token["sid"] = sid
    return str(token)


class TestTheReplayFamilyRevocation:
    def test_c1a_the_replay_kills_the_whole_lineage(self) -> None:
        """The behavioral exhibit. Pre-fix: the replayed predecessor
        is refused (the blacklist hit) but the newest rotated token
        STILL rotates — the family survived the replay. Post-fix:
        the replay revokes the whole lineage, so the newest token is
        refused too (at the P251 fence — the cross-artifact design:
        the fence row the revocation wrote is what refuses it)."""
        from apps.core.services.auth_service import refresh_access_token
        from common.exceptions import ValidationError

        user = _user("replay_a@example.com")
        sid = uuid.uuid4().hex
        r1 = _lineage_refresh(user, sid)

        rotated = refresh_access_token(r1)
        r2 = rotated["refresh"]
        assert _sid_of(r2) == sid, "the rotation carries the lineage"

        # the REPLAY — the rotated predecessor comes back
        with pytest.raises(ValidationError):
            refresh_access_token(r1)

        # THE EXHIBIT: the newest rotated token must ALSO be dead now
        # (pre-fix it rotates — the family survived the replay). The
        # refusal may surface at either seam: the sweep blacklists the
        # newest value directly (the constructor's check fires first,
        # the generic revocation text) or the fence refuses the lineage
        # (code refresh_revoked) — both are the family's death.
        with pytest.raises(ValidationError):
            refresh_access_token(r2)

    def test_c1b_the_fence_row_and_the_critical_audit_row(self) -> None:
        """The revocation's own artifacts: the SessionRevoke fence row
        (reason REPLAY) and the CRITICAL audit row. Pre-fix neither
        exists — the replay was refused without any revocation."""
        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import refresh_access_token
        from common.exceptions import ValidationError

        user = _user("replay_b@example.com")
        sid = uuid.uuid4().hex
        r1 = _lineage_refresh(user, sid)
        rotated = refresh_access_token(r1)
        del rotated  # the successor artifact is dead by the replay below

        with pytest.raises(ValidationError):
            refresh_access_token(r1)

        fence = SessionRevoke.objects.filter(user=user, sid=sid).first()
        assert fence is not None, (
            "P285 C1b RED: the replay wrote no fence row — the lineage "
            "stays alive at every seam that consults it"
        )
        assert fence.reason == "REPLAY"

        from apps.core.models import AuditEventLog

        row = (
            AuditEventLog.objects.filter(
                user_id=user.id,
                action="LOGOUT",
                entity_schema="core",
                entity_table="app_user",
            )
            .order_by("-id")
            .first()
        )
        assert row is not None, (
            "P285 C1b RED: the replay revocation left no audit row"
        )
        import typing

        new_data = typing.cast("dict[str, Any]", row.new_data)
        assert new_data["operation"] == "REFRESH_REPLAY_LINEAGE_REVOKED"
        assert new_data["sid"] == sid

    def test_c1c_the_newest_tokens_blacklist_sweep(self) -> None:
        """The sweep arm: every outstanding token of the lineage is
        blacklisted by the replay (the newest successor included) —
        the sessions surface shows the lineage dead, never live."""
        from rest_framework_simplejwt.token_blacklist.models import (
            BlacklistedToken,
            OutstandingToken,
        )

        from apps.core.services.auth_service import (
            list_sessions,
            refresh_access_token,
        )
        from common.exceptions import ValidationError

        user = _user("replay_c@example.com")
        sid = uuid.uuid4().hex
        r1 = _lineage_refresh(user, sid)
        rotated = refresh_access_token(r1)
        r2 = rotated["refresh"]
        # a SECOND rotation deepens the chain: r2 dead, r3 live head
        rotated2 = refresh_access_token(r2)
        _r3 = rotated2["refresh"]  # noqa: F841 — the head is dead post-replay

        with pytest.raises(ValidationError):
            refresh_access_token(r2)  # the replay of the chain's middle

        # the whole lineage's outstanding rows are blacklisted now —
        # r3 (the live head at replay time) included
        lineage_jtis = set()
        for outstanding in OutstandingToken.objects.filter(user=user):
            payload = json.loads(
                base64.urlsafe_b64decode(
                    outstanding.token.split(".")[1]
                    + "=" * (-len(outstanding.token.split(".")[1]) % 4)
                )
            )
            if payload.get("sid") == sid:
                lineage_jtis.add(outstanding.jti)
        assert lineage_jtis, "the lineage minted at least the head"
        blacklisted = set(
            BlacklistedToken.objects.filter(
                token__user=user
            ).values_list("token__jti", flat=True)
        )
        assert lineage_jtis <= blacklisted, (
            "P285 C1c RED: the lineage's outstanding rows survived the "
            "replay (the newest rotated token is still live evidence)"
        )
        # the console honesty arm: the session shows lineage_revoked
        sessions = list_sessions(user, current_jti=None)
        for row in sessions:
            if row["sid"] == sid:
                assert row["lineage_revoked"] is True
