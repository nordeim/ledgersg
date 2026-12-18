"""P243 — the ADR-1 family (the token_version epoch): the five
2026-12-18 external audit reports' same-second + refresh-race rows
(``_18_1#M01/M02``, ``_18_2#M01/M02``, ``_18_3#M01``,
``_18_5#M01/M02`` — ``docs/Independent_Code_Review_Audit_Report_2026-12-18_{1,2,3,5}.md``).

The pre-fix posture (validated at source against the current tree):
``_pre_cutoff`` floors the stamp to whole seconds and refuses only
``minted_at < cutoff_second`` — a pre-event token minted in the
event's OWN wall-clock second survives every one of the seven
security-lifecycle events (the P242 module sleeps 1.1s AROUND the
boundary, so the residual was never covered); and
``_mint_time_cutoff``'s unlocked re-read leaves the refresh
mint-span race (its own docstring registers the linearisation
deferral — a security event committing between the re-read and the
successor mint resurrects the lineage).

The fix (ADR-P243 §ADR-1): the monotonic per-user epoch —
``core.app_user.token_version`` (schema rung v1.2.82, census-HOLD),
bumped atomically at the seven-event seam, stamped into every mint
as the ``tv`` claim, exact-matched at the resource layer (a MISSING
``tv`` reads as 0 — the pre-rung token back-compat: existing tokens
keep working, the first event kills them). The discovery login
survives BY CONSTRUCTION (``login_user`` runs ``screen_login``
BEFORE ``generate_tokens`` — the mint re-reads the post-bump epoch),
and the refresh rotation mints under ``select_for_update`` with the
event seam reordered to the SAME lock order (app_user first) — the
reverse-order deadlock the unlocked design feared is closed by
construction.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any
from uuid import uuid4

import jwt
import pytest
from django.test import override_settings
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser
from apps.core.services import auth_service
from apps.core.services import breach_screening_service as bss
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
ME = "/api/v1/auth/me/"
PW = "p243-epoch-fixture-pass"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P243 {email}", is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    return user


def _corpus(tmp_path: Path, email: str) -> str:
    """The P179 fixture convention: a one-digest corpus file."""
    import hashlib

    digest = hashlib.sha256(
        email.strip().lower().encode("utf-8")
    ).hexdigest()
    path = tmp_path / "email.txt"
    path.write_text(digest + "\n", encoding="utf-8")
    return str(path)


def _call_me(token: str) -> Any:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client.get(ME)


def _decode(token: str) -> dict[str, Any]:
    """Decode the unverified payload (the test's own minted token)."""
    return jwt.decode(token, options={"verify_signature": False})


class TestTheEpochSchemaP243:
    def test_a1_the_schema_file_carries_the_epoch_rung(self) -> None:
        """The §P243 block + the banner pair (top AND end — the V7
        lesson) read v1.2.82, and the rung names the epoch column."""
        schema = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "token_version" in schema, (
            "the v1.2.82 rung must carry the epoch column"
        )
        assert schema.count("v1.2.82") >= 2, (
            "the banner pair (top AND end) must read v1.2.82"
        )
        assert "ADD COLUMN IF NOT EXISTS token_version" in schema, (
            "the idempotent column-rung shape (the P242 precedent)"
        )

    def test_a1b_the_live_test_db_carries_the_epoch_column(self) -> None:
        """The live test DB mirrors the schema file (the rung applied)."""
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT attname FROM pg_attribute "
                "WHERE attrelid = 'core.app_user'::regclass "
                "AND attname = 'token_version' AND NOT attisdropped;"
            )
            row = cursor.fetchone()
        assert row is not None, (
            "core.app_user.token_version must exist on the live DB"
        )


class TestTheEpochMintP243:
    def test_a2_both_minting_surfaces_stamp_the_tv_claim(self) -> None:
        """The mint row: ``generate_tokens`` stamps the user's CURRENT
        epoch (re-read fresh — the in-memory instance may be stale
        after ``screen_login``'s mid-login bump)."""
        user = _user("p243-a2@ledgersg.example.sg")
        tokens = auth_service.generate_tokens(user)
        payload = _decode(tokens["access"])
        assert "tv" in payload, "the access token must carry the tv claim"
        user.refresh_from_db()
        assert int(payload["tv"]) == user.token_version

    def test_a2b_the_refresh_successor_stamps_the_tv_claim(self) -> None:
        """The rotation mints the successor with the CURRENT epoch
        (the linearised read — ADR-1b)."""
        user = _user("p243-a2b@ledgersg.example.sg")
        minted = auth_service.generate_tokens(user)
        rotated = auth_service.refresh_access_token(minted["refresh"])
        payload = _decode(rotated["access"])
        assert "tv" in payload
        user.refresh_from_db()
        assert int(payload["tv"]) == user.token_version


class TestTheSameSecondBoundaryP243:
    def test_a3_the_no_sleep_same_second_row(self, tmp_path: Path) -> None:
        """The headline row (the five reports' M01): a token minted
        and a security event fired in the SAME wall-clock second — the
        token dies at its next request. The unfixed tree's floored
        strict-``<`` lets it ride (RED); the epoch refuses it outright
        (GREEN, deterministic — the epoch comparison has no second
        granularity at all)."""
        user = _user("p243-a3@ledgersg.example.sg")
        minted = auth_service.generate_tokens(user)
        # The event, fired IMMEDIATELY (no sleep — the boundary the
        # P242 module's sleep(1.1) rows never covered).
        auth_service.change_password(user, PW, "p243-epoch-rotation-pass")
        response = _call_me(minted["access"])
        assert response.status_code == status.HTTP_401_UNAUTHORIZED, (
            "a pre-event token — same-second or otherwise — must die "
            "at the epoch check (the five reports' M01 residual)"
        )

    def test_a4_the_discovery_login_control(self, tmp_path: Path) -> None:
        """The honest control (the P137 availability doctrine): the
        corpus-hit user's FIRST login answers 200 with WORKING tokens
        — ``screen_login`` runs BEFORE ``generate_tokens``, so the
        fresh mint re-reads the post-bump epoch and survives."""
        user = _user("p243-a4@ledgersg.example.sg")
        corpus = _corpus(tmp_path, user.email)
        with override_settings(BREACH_EMAIL_CORPUS_FILE=corpus):
            result = auth_service.login_user(user.email, PW)
        tokens = result[1] if isinstance(result, tuple) else result
        assert "access" in tokens
        response = _call_me(tokens["access"])
        assert response.status_code == status.HTTP_200_OK, (
            "the discovery login's own fresh mint survives the flag's "
            "epoch bump (the b3 honest control, byte-unchanged journey)"
        )
        user.refresh_from_db()
        assert user.breach_alerted_at is not None, (
            "the corpus hit actually fired (the control's own gate)"
        )

    def test_a5_the_legacy_token_back_compat_control(self) -> None:
        """A ``tv``-LESS token (the pre-rung shape — minted directly
        through SimpleJWT) KEEPS the P229 timestamp-cutoff semantics:
        the epoch check applies to ``tv``-carrying tokens only (the
        platform's own mints; the claim cannot be forged without the
        signing key) — a missing claim never widens the pre-rung
        shape's behaviour, and the same-second pre-event survivor the
        cutoff documented is exactly what the epoch (the tv path)
        closes."""
        from rest_framework_simplejwt.tokens import RefreshToken

        user = _user("p243-a5@ledgersg.example.sg")
        legacy = str(RefreshToken.for_user(user).access_token)
        assert "tv" not in _decode(legacy), "the fixture's own shape"
        # the epoch check SKIPS the missing claim: the raw token is
        # governed by the timestamp cutoff alone — the P229 sleep(1.1)
        # convention (the event must land in a LATER second for the
        # floored strict-< comparison; the same-second survivor is the
        # documented residual the tv path closes)
        time.sleep(1.1)
        auth_service.change_password(user, PW, "p243-epoch-rotation-pass")
        assert _call_me(legacy).status_code == status.HTTP_401_UNAUTHORIZED
        # ...but ONLY because change_password ALSO stamps the
        # access_revoked_before cutoff (the P229 path): a tv-LESS
        # token minted AFTER the event (fresh iat, still no tv) works
        fresh_legacy = str(RefreshToken.for_user(user).access_token)
        assert _call_me(fresh_legacy).status_code == status.HTTP_200_OK


class TestTheEpochBumpP243:
    def test_a6_the_six_event_seam_bumps_the_epoch(self) -> None:
        """The seam row: ``blacklist_all_user_tokens`` (the six-event
        seam — the TOTP arm/disarm, the passkey arm/remove, the
        password change, the email-token reset all route through it)
        increments the epoch atomically in the SAME UPDATE."""
        user = _user("p243-a6@ledgersg.example.sg")
        user.refresh_from_db()
        before = user.token_version
        auth_service.blacklist_all_user_tokens(user)
        user.refresh_from_db()
        assert user.token_version == before + 1

    def test_a6b_the_breach_flag_bumps_the_epoch(
        self, tmp_path: Path
    ) -> None:
        """The seventh event's own bump (the P242 RB2 seam —
        ``_alert_user`` stamps the flag trio; the epoch rides the
        SAME atomic write)."""
        user = _user("p243-a6b@ledgersg.example.sg")
        corpus = _corpus(tmp_path, user.email)
        with override_settings(BREACH_EMAIL_CORPUS_FILE=corpus):
            bss.screen_login(user)
        user.refresh_from_db()
        assert user.token_version == 1, (
            "the breach flag (the seventh lifecycle event) bumps the "
            "epoch in the same atomic write as the flag pair"
        )


class TestTheRefreshLinearisationP243:
    def test_a7_the_pre_event_refresh_lineage_dies(self) -> None:
        """The rotation consult: a pre-event refresh token is refused
        at the rotation (the P230 gate, now under the row lock) and —
        the new half — a successor minted AFTER the event carries the
        post-event epoch (a stale-epoch successor cannot exist)."""
        user = _user("p243-a7@ledgersg.example.sg")
        minted = auth_service.generate_tokens(user)
        auth_service.change_password(user, PW, "p243-epoch-rotation-pass")
        with pytest.raises(ValidationError):
            auth_service.refresh_access_token(minted["refresh"])
        # the post-event login's fresh lineage works (the control)
        fresh = auth_service.login_user(
            user.email, "p243-epoch-rotation-pass"
        )
        fresh_tokens = fresh[1] if isinstance(fresh, tuple) else fresh
        assert _call_me(fresh_tokens["access"]).status_code == status.HTTP_200_OK

    def test_a8_the_lock_order_source_pin(self) -> None:
        """The deadlock-order-by-construction pin: the event seam
        updates the AppUser row BEFORE sweeping the OutstandingToken
        list — the SAME order the refresh rotation takes under
        ``select_for_update`` (app_user first). The pre-fix order
        (the sweep first, the stamp last) was the reverse-order
        deadlock the unlocked design's own docstring feared."""
        source = Path(auth_service.__file__).read_text(encoding="utf-8")
        fn = source.split("def _blacklist_all_user_tokens", 1)[1]
        body = fn.split("def ", 1)[0]
        user_update_at = body.find("AppUser.objects.filter(pk=user.pk).update")
        sweep_at = body.find("OutstandingToken.objects.filter(user=user)")
        assert user_update_at != -1 and sweep_at != -1, (
            "the seam's two writes must both be present"
        )
        assert user_update_at < sweep_at, (
            "the epoch bump (the app_user row lock) must precede the "
            "OutstandingToken sweep — the shared lock order with the "
            "linearised refresh rotation"
        )
        rotation = source.split("def refresh_access_token", 1)[1]
        rotation_body = rotation.split("\ndef ", 1)[0]
        assert "select_for_update" in rotation_body, (
            "the rotation must mint under the AppUser row lock "
            "(the ADR-1b linearisation)"
        )
