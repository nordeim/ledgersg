"""P242 — the RB2 fix (the standing register's Y18 row, re-validated
live and closed: ``docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md``
§2 / ``docs/REMEDIATION_PLAN_2026-12-17_P242.md``).

The pre-fix posture (the audit's live probe — a scratch user's
pre-flag access token answered 200 at ``GET /api/v1/auth/me/`` after
the flag pair stamped): the P194 doctrine deliberately documented the
residual — "the already-minted short access token lives out its life"
— and P229/P230 then landed the ``access_revoked_before`` cutoff for
the SIX security-lifecycle events (the TOTP arm/disarm, the passkey
arm/remove, the password change, the email-token reset). The breach
flag IS the seventh event of the same class: a corpus-hit user's
credential is PRESUMED COMPROMISED (NIST 800-63B §5.1.1.2 — the
service's own docstring), yet the flag seam never fed the cutoff —
so every OTHER device's pre-flag access token rode its TTL (15 min
prod / 60 min dev).

The fix (ADR-P242): ``_alert_user`` stamps the cutoff in the SAME
atomic ``save(update_fields=[...])`` (the P179 fail-closed ordering
untouched — the stamps land FIRST). The placement semantics hold BY
CONSTRUCTION: ``login_user`` runs ``screen_login`` BEFORE
``generate_tokens`` — the discovery login's fresh mint post-dates the
stamp's second and SURVIVES (the P137 availability doctrine), while
the daily sweep's flag (no login in flight) kills every outstanding
pre-flag token at the next request.
"""

from __future__ import annotations

import hashlib
import time
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from django.test import override_settings
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser
from apps.core.services import auth_service
from apps.core.services import breach_screening_service as bss
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from pathlib import Path

    from rest_framework.response import Response

pytestmark = pytest.mark.django_db

ME = "/api/v1/auth/me/"
PW = "p242-y18-fixture-pass"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P242 {email}", is_active=True,
        email_verified_at=timezone.now(),
    )
    user.set_password(PW)
    user.save()
    return user


def _corpus(tmp_path: Path, email: str) -> str:
    """The P179 fixture convention: a one-digest corpus file (the
    sha256-of-trimmed-lowercased-email HIBP export shape)."""
    digest = hashlib.sha256(
        email.strip().lower().encode("utf-8")
    ).hexdigest()
    path = tmp_path / "email.txt"
    path.write_text(digest + "\n", encoding="utf-8")
    return str(path)


def _access(user: AppUser) -> str:
    """A minted access token standing in for a pre-flag session (the
    other device's live token)."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token)


def _call_me(token: str) -> Response:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client.get(ME)


def _assert_revoked_401(response: Response) -> None:
    """The P229 typed-401 contract: the re-login remedy text (the
    custom handler envelope or the plain SimpleJWT shape)."""
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    body = response.data
    text = str(body.get("detail") or body.get("error", {}).get("message", ""))
    assert "sign in again" in text.lower(), f"unexpected 401 body: {body!r}"


# ---------------------------------------------------------------------------
# Leg B — the seventh lifecycle event
# ---------------------------------------------------------------------------


class TestTheBreachFlagCutoffP242:
    def test_b1_the_flag_write_stamps_the_cutoff(self, tmp_path: Path) -> None:
        """The stamp row: ``screen_login`` on a corpus-hit user stamps
        ``access_revoked_before`` in the SAME atomic write as the flag
        pair (the P179 fail-closed ordering — the stamps land first).
        The column's birth default is the 1970 epoch (the P229
        "no cutoff" sentinel — every real iat post-dates it), so the
        assertion names a REAL stamp: at-or-after the call's clock."""
        user = _user("p242-b1@ledgersg.example.sg")
        corpus = _corpus(tmp_path, user.email)
        before_call = timezone.now()
        with override_settings(BREACH_EMAIL_CORPUS_FILE=corpus):
            assert user.breach_alerted_at is None
            bss.screen_login(user)
        user.refresh_from_db()
        assert user.breach_alerted_at is not None, (
            "the P137 trio fired (the pre-fix behavior)"
        )
        assert user.password_reset_required_at is not None
        assert user.access_revoked_before is not None
        assert user.access_revoked_before >= before_call, (
            "the seventh lifecycle event stamps a REAL cutoff — not "
            "the 1970 birth default (the pre-fix posture the audit "
            "probed: the epoch sentinel rides, the token survives)"
        )

    def test_b2_the_pre_flag_token_is_refused_at_the_resource_layer(
        self, tmp_path: Path
    ) -> None:
        """The refusal row (the audit's live probe, made a gate): a
        pre-flag access token answers the typed 401 ``access_revoked``
        — the other device's session dies at its NEXT request, not at
        TTL expiry."""
        user = _user("p242-b2@ledgersg.example.sg")
        token = _access(user)
        # the P229 same-second boundary: a REAL other-device session
        # was minted before the flag's second (the house sleep clears
        # the boundary — the P229 e-row convention)
        time.sleep(1.1)
        corpus = _corpus(tmp_path, user.email)
        with override_settings(BREACH_EMAIL_CORPUS_FILE=corpus):
            bss.screen_login(user)
        _assert_revoked_401(_call_me(token))

    def test_b3_the_discovery_login_survives_by_construction(
        self, tmp_path: Path
    ) -> None:
        """The honest control (the P137/P141/P143 journey): the
        corpus-hit user's FIRST login answers with working tokens —
        ``login_user`` screens BEFORE the mint, so the fresh token's
        iat post-dates the stamp's second. The in-flight login is
        never broken (the availability doctrine)."""
        user = _user("p242-b3@ledgersg.example.sg")
        corpus = _corpus(tmp_path, user.email)
        with override_settings(BREACH_EMAIL_CORPUS_FILE=corpus):
            logged_in, tokens = auth_service.login_user(
                user.email, PW
            )  # the discovery login
        user.refresh_from_db()
        assert logged_in.id == user.id
        assert user.breach_alerted_at is not None, "the trio fired"
        assert user.access_revoked_before is not None
        # the discovery mint SURVIVES: its iat post-dates the stamp's
        # second (the fresh token answers 200 — the journey preserved)
        fresh = str(tokens["access"])
        assert _call_me(fresh).status_code == status.HTTP_200_OK
        # the NEXT login answers the P141 typed refusal (the flag stands)
        with pytest.raises(ValidationError) as raised:
            auth_service.login_user(user.email, PW)
        assert raised.value.code == "password_reset_required"

    def test_b4_the_once_stamp_dedup_never_restamps_the_cutoff(
        self, tmp_path: Path
    ) -> None:
        """The dedup control: the second screen returns before
        ``_alert_user`` (the once-stamp doctrine) — the cutoff never
        re-stamps (a re-stamp could kill a post-mint discovery
        session)."""
        user = _user("p242-b4@ledgersg.example.sg")
        corpus = _corpus(tmp_path, user.email)
        before_call = timezone.now()
        with override_settings(BREACH_EMAIL_CORPUS_FILE=corpus):
            bss.screen_login(user)
            user.refresh_from_db()
            first_cutoff = user.access_revoked_before
            assert first_cutoff is not None
            assert first_cutoff >= before_call, (
                "a REAL stamp (the 1970 birth default is the no-cutoff "
                "sentinel, never the seventh event's stamp)"
            )
            bss.screen_login(user)  # the dedup path
        user.refresh_from_db()
        assert user.access_revoked_before == first_cutoff

    def test_b5_the_daily_sweep_stamps_the_cutoff_too(
        self, tmp_path: Path
    ) -> None:
        """The sweep row: ``sweep_corpus`` flags a corpus-hit user with
        no login in flight — the trio + the cutoff land together, and
        every outstanding pre-flag token dies at its next request."""
        user = _user("p242-b5@ledgersg.example.sg")
        token = _access(user)  # the pre-sweep session
        time.sleep(1.1)  # clear the mint's second (the P229 convention)
        corpus = _corpus(tmp_path, user.email)
        with override_settings(BREACH_EMAIL_CORPUS_FILE=corpus):
            counts = bss.sweep_corpus()
        assert counts["alerted"] >= 1, "the sweep alerted the probe user"
        user.refresh_from_db()
        assert user.breach_alerted_at is not None
        assert user.access_revoked_before is not None
        _assert_revoked_401(_call_me(token))


# ---------------------------------------------------------------------------
# the controls (the P141/P229 floors)
# ---------------------------------------------------------------------------


class TestTheFloorsStayGreenP242:
    def test_z_the_retire_password_flow_reopens_the_user(
        self, tmp_path: Path
    ) -> None:
        """The retire-password control: the password change (itself
        one of the six P229 cutoff events) clears the forced-reset
        flag, and the fresh login rides the fresh mint — the P141
        remedy journey unchanged."""
        user = _user("p242-z@ledgersg.example.sg")
        corpus = _corpus(tmp_path, user.email)
        with override_settings(BREACH_EMAIL_CORPUS_FILE=corpus):
            bss.screen_login(user)  # the flag lands
            with pytest.raises(ValidationError) as raised:
                auth_service.login_user(user.email, PW)
            assert raised.value.code == "password_reset_required"
        auth_service.change_password(user, PW, "P242-retired-pass-9!")
        user.refresh_from_db()
        assert user.password_reset_required_at is None, (
            "the old-password-proven change clears the escalation"
        )
        new_user, tokens = auth_service.login_user(
            user.email, "P242-retired-pass-9!"
        )
        assert new_user.id == user.id
        assert "access" in tokens
        fresh_token = str(tokens["access"])
        assert (
            _call_me(fresh_token).status_code == status.HTTP_200_OK
        ), "the fresh mint rides the post-change second"
