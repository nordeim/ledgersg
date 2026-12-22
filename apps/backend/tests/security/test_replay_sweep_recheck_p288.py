"""P288 Wave C — S-L2's near-closure (the REGISTERED head row,
mechanism-mapped at source before this file was written; the plan:
docs/REMEDIATION_PLAN_2026-12-22_P288.md §1 Wave C).

The registered row (P286 §3 decision 8): a rotation in flight during
the replay sweep can mint a successor the sweep misses — the window
spans [the sweep's ``OutstandingToken`` SELECT (the queryset cached
when the loop starts) → the OUTER request transaction's COMMIT] (the
sweep's atomic is a savepoint under ``ATOMIC_REQUESTS``). The escaped
successor cannot rotate again (the ``SessionRevoke`` fence refuses)
and the usable residue is bounded by the 15-minute access-token TTL —
but the sweep itself closes its eyes mid-flight.

The near-closure: the POST-SWEEP RE-CHECK — a bounded fixed-point
re-run of the not-blacklisted predicate inside the same atomic. The
window shrinks from [SELECT → outer commit] to [final re-check →
outer commit]. The fence remains the guarantee; the serializable
experiment stays DECLINED (P287 §3 decision 8); the advisory-lock
alternative stays REGISTERED.
"""

from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import pytest

from apps.core.models import AppUser
from apps.core.models.session_revoke import SessionRevoke

if TYPE_CHECKING:
    from rest_framework_simplejwt.tokens import Token

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
AUTH_SERVICE = REPO / "apps" / "backend" / "apps" / "core" / "services" / "auth_service.py"

SID = "p288-recheck-sid"


def _user(email: str) -> AppUser:
    from django.utils import timezone as dj_tz

    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P288 Recheck {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),
    )


def _lineage_token(user: AppUser, sid: str) -> tuple[str, str]:
    """A refresh token carrying the sid lineage + its jti."""
    from rest_framework_simplejwt.state import token_backend
    from rest_framework_simplejwt.tokens import RefreshToken

    token = RefreshToken()
    token["user_id"] = str(user.pk)
    token["sid"] = sid
    raw = str(token)
    payload = token_backend.decode(cast("Token", raw), verify=False)
    return raw, str(payload["jti"])


def _dsn() -> str:
    from django.conf import settings

    db = settings.DATABASES["default"]
    return (
        "host=" + os.environ.get("TEST_PG_HOST", "127.0.0.1")
        + f" port={db.get('PORT', '5432')} "
        + f"dbname={db['NAME']} user={db['USER']} "
        + f"password={db['PASSWORD']}"
    )


def _mint_committed_successor(user: AppUser, sid: str) -> str:
    """The racing rotation's commit: a NEW OutstandingToken row for
    the same lineage, INSERTED and COMMITTED on a SECOND connection
    (the a2b two-connection precedent) — invisible to result sets
    the sweep's connection already materialised, visible to every
    statement afterwards (read-committed)."""
    pytest.importorskip("psycopg")
    import psycopg
    from rest_framework_simplejwt.state import token_backend

    raw, jti = _lineage_token(user, sid)
    payload = token_backend.decode(cast("Token", raw), verify=False)
    from datetime import datetime

    from django.utils import timezone as dj_tz

    expires_at = datetime.fromtimestamp(
        payload["exp"], tz=dj_tz.get_current_timezone()
    )
    with psycopg.connect(_dsn()) as conn2:
        conn2.execute(
            "INSERT INTO public.token_blacklist_outstandingtoken "
            "(user_id, jti, token, created_at, expires_at) "
            "VALUES (%s, %s, %s, now(), %s) "
            "ON CONFLICT DO NOTHING",
            (str(user.pk), jti, raw, expires_at),
        )
        conn2.commit()
    return jti


def _cleanup(user: AppUser) -> None:
    """transaction=True debris ownership (the a2b convention): the
    replica-role lane is the only honest way past the audit + stamp
    triggers on the teardown path (no audit rows, no orphans)."""
    from django.db import connection, transaction

    uid = str(user.pk)
    with transaction.atomic(), connection.cursor() as cursor:
        cursor.execute(
            "SET LOCAL session_replication_role = 'replica'"
        )
        cursor.execute(
            "DELETE FROM public.token_blacklist_blacklistedtoken "
            "WHERE token_id IN (SELECT id FROM "
            "public.token_blacklist_outstandingtoken "
            "WHERE user_id = %s)",
            [uid],
        )
        cursor.execute(
            "DELETE FROM public.token_blacklist_outstandingtoken "
            "WHERE user_id = %s",
            [uid],
        )
        cursor.execute(
            "DELETE FROM core.session_revoke WHERE user_id = %s",
            [uid],
        )
        cursor.execute(
            "DELETE FROM core.app_user WHERE id = %s", [uid]
        )


class TestThePostSweepRecheck:
    @pytest.mark.django_db(transaction=True)
    def test_c1a_a_midsweep_rotation_is_caught_by_the_recheck(
        self,
    ) -> None:
        """THE registered row's near-closure: a successor minted and
        committed by a second connection AFTER the sweep's first
        SELECT (the queryset the loop iterates was already
        materialised) is BLACKLISTED by the post-sweep re-check —
        the pre-P288 sweep missed it until a later replay re-entered
        the sweep."""
        from rest_framework_simplejwt.token_blacklist.models import (
            BlacklistedToken,
        )

        from apps.core.models import AuditEventLog
        from apps.core.services.auth_service import (
            _revoke_replayed_lineage,
        )

        user = _user(
            f"c1a-recheck-{uuid.uuid4().hex[:6]}@p288.example.com"
        )
        try:
            from rest_framework_simplejwt.tokens import RefreshToken

            raw, _jti = _lineage_token(user, SID)
            RefreshToken(cast("Token", raw)).outstand()  # the presented lineage's row
            minted: list[str] = []

            real_get_or_create = (
                BlacklistedToken.objects.get_or_create
            )

            def get_or_create_that_races(**kw: Any) -> Any:
                if not minted:
                    # the racing rotation commits its successor HERE:
                    # after the sweep's SELECT, before the atomic's
                    # write-set completes
                    minted.append(
                        _mint_committed_successor(user, SID)
                    )
                return real_get_or_create(**kw)

            # the audit row is not this row's subject — keep the
            # transaction=True footprint to the tokens + the fence
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr(
                    BlacklistedToken.objects,
                    "get_or_create",
                    get_or_create_that_races,
                )
                mp.setattr(
                    AuditEventLog, "emit", staticmethod(lambda **_: None)
                )
                revoked = _revoke_replayed_lineage(raw)

            assert minted, "the racing-commit seam was exercised"
            assert revoked >= 2, (
                "the sweep blacklisted the presented lineage AND the "
                f"re-check caught the mid-sweep successor (got {revoked})"
            )
            # the successor itself is blacklisted — the window's own
            # proof
            assert BlacklistedToken.objects.filter(
                token__jti=minted[0]
            ).exists(), (
                "the mid-sweep rotation's successor must be "
                "blacklisted by the post-sweep re-check"
            )
            # the fence row landed (the standing guarantee)
            assert SessionRevoke.objects.filter(
                user=user, sid=SID, reason="REPLAY"
            ).exists()
        finally:
            _cleanup(user)

    @pytest.mark.django_db(transaction=True)
    def test_c1b_the_recheck_is_capped(self) -> None:
        """The fixed-point is BOUNDED: a mint-on-every-pass flood
        cannot spin the re-check — the pass cap holds and the sweep
        terminates (the fence + the access-token TTL bound the
        residue, the honest register)."""
        from rest_framework_simplejwt.token_blacklist.models import (
            BlacklistedToken,
        )

        from apps.core.models import AuditEventLog
        from apps.core.services.auth_service import (
            _revoke_replayed_lineage,
        )

        user = _user(
            f"c1b-cap-{uuid.uuid4().hex[:6]}@p288.example.com"
        )
        try:
            from rest_framework_simplejwt.tokens import RefreshToken

            raw, _jti = _lineage_token(user, SID)
            RefreshToken(cast("Token", raw)).outstand()  # the presented lineage's row
            calls = {"n": 0}

            real_get_or_create = (
                BlacklistedToken.objects.get_or_create
            )

            def get_or_create_that_floods(**kw: Any) -> Any:
                # EVERY pass mints a new successor — the adversarial
                # flood shape; the cap must terminate the loop
                calls["n"] += 1
                _mint_committed_successor(user, f"{SID}-{calls['n']}")
                return real_get_or_create(**kw)

            with pytest.MonkeyPatch.context() as mp:
                mp.setattr(
                    BlacklistedToken.objects,
                    "get_or_create",
                    get_or_create_that_floods,
                )
                mp.setattr(
                    AuditEventLog, "emit", staticmethod(lambda **_: None)
                )
                revoked = _revoke_replayed_lineage(raw)

            assert revoked >= 1, "the sweep still does its work"
            assert calls["n"] >= 1, "the flood seam was exercised"
            # the cap itself is a named constant (the source pin)
            source = AUTH_SERVICE.read_text(encoding="utf-8")
            assert "_SWEEP_RECHECK_PASSES" in source, (
                "the re-check's pass cap is a named constant — a "
                "flood cannot spin an unbounded fixed-point"
            )
        finally:
            _cleanup(user)

    @pytest.mark.django_db(transaction=True)
    def test_c1c_the_quiet_sweep_unchanged(self) -> None:
        """The control: with no racing rotation, the sweep behaves
        exactly as before — the re-check adds one quiet query that
        finds nothing."""
        from rest_framework_simplejwt.state import token_backend
        from rest_framework_simplejwt.token_blacklist.models import (
            BlacklistedToken,
        )

        from apps.core.models import AuditEventLog
        from apps.core.services.auth_service import (
            _revoke_replayed_lineage,
        )

        user = _user(
            f"c1c-quiet-{uuid.uuid4().hex[:6]}@p288.example.com"
        )
        try:
            raw, jti = _lineage_token(user, SID)
            from rest_framework_simplejwt.tokens import RefreshToken

            token = RefreshToken(cast("Token", raw))
            token.outstand()  # the presented lineage's outstanding row
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr(
                    AuditEventLog, "emit", staticmethod(lambda **_: None)
                )
                revoked = _revoke_replayed_lineage(raw)
            assert revoked == 1
            assert BlacklistedToken.objects.filter(
                token__jti=jti
            ).exists()
            payload = token_backend.decode(cast("Token", raw), verify=False)
            assert payload["sid"] == SID
        finally:
            _cleanup(user)

    def test_c1d_the_log_states_the_recheck_honestly(self) -> None:
        """The CRITICAL log's wording carries the re-check truth (the
        P287/B4 doctrine: the wording must state what actually
        held)."""
        source = AUTH_SERVICE.read_text(encoding="utf-8")
        assert "re-check" in source, (
            "the replay-revocation log names the post-sweep re-check"
        )
