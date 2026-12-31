"""P336 / C6 — recovery-code regeneration (the audit reports' L-02: r4 /
2026-12-30_4; re-validated at source in the P336 plan §0).

The defect: recovery codes could only be minted at enrolment. A user who
burned most of the eight had NO regeneration path short of deactivating
and re-enrolling the whole factor — the recovery-code-usage notice itself
counselled "re-enrolling the factor mints a fresh set".

The contract pinned here:

- ``POST /api/v1/auth/mfa/regenerate-recovery-codes/`` (authenticated,
  rate-limited on the sibling credential-mutation budget);
- the caller must hold a fresh step-up window stamped for the NEW scope
  ``recovery_codes`` (registered in BOTH scope sets — the P218 equality
  pin holds): no window → the typed 403 ``mfa_step_up_required`` naming
  the scope; a window stamped for ANOTHER scope or ANOTHER lineage, or a
  stale one, opens nothing; a TOTP-less caller keeps the ``mfa_not_enabled``
  shape (there is no set to regenerate);
- inside ONE atomic block: every live code is revoked, eight fresh ones
  are minted the ``confirm_enrollment`` way (sha256-stored, raw shown
  ONCE), the audit row lands — the action is the EXISTING
  ``RECOVERY_CODE_USED`` (``audit.append_event``'s auth-shape whitelist
  and the event_log action CHECK carry no ``RECOVERY_CODES_REGENERATED``
  word — verified live; a new word is a schema rung, out of scope), with
  ``regenerated: true`` + the count in ``new_data``;
- a regeneration that cannot be audited does not happen (the P184
  fail-closed shape: the old set stays live when the row cannot land);
- the new codes sign in; EVERY old code is refused; the status surface
  never carries a raw code and its ``recovery_codes_remaining`` stays
  truthful.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING
from unittest import mock

import pyotp
import pytest
from django.utils import timezone as dj_tz
from rest_framework.status import (
    HTTP_200_OK,
    HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED,
    HTTP_403_FORBIDDEN,
    HTTP_429_TOO_MANY_REQUESTS,
)
from rest_framework.test import APIClient

from apps.core.models import AppUser, AuditEventLog, TotpDevice, TotpRecoveryCode
from apps.core.services import mfa_service
from common.exceptions import MfaStepUpRequired, ValidationError

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper
    from rest_framework.response import Response

pytestmark = pytest.mark.django_db

REGENERATE = "/api/v1/auth/mfa/regenerate-recovery-codes/"
MFA_STATUS = "/api/v1/auth/mfa/"
LOGIN = "/api/v1/auth/login/"
_PW = "testpassword123"


# ---------------------------------------------------------------------------
# the helpers
# ---------------------------------------------------------------------------


def _fresh_code(secret: str) -> str:
    """A code from the NEXT timestep — the P149 anti-replay-safe shape (the
    confirm consumed the current step's counter; the ±1 skew admits the
    next one without a sleep)."""
    next_step = (int(dj_tz.now().timestamp() // 30) + 1) * 30
    return str(pyotp.TOTP(secret).at(next_step))


def _enabled_device(user: AppUser) -> tuple[str, list[str]]:
    """Arm + confirm a TOTP device through the service seam — returns the
    secret and the 8 raw enrolment-time recovery codes."""
    secret = mfa_service.begin_enrollment(user, _PW)["secret"]
    response = mfa_service.confirm_enrollment(user, pyotp.TOTP(secret).now(), _PW)
    return secret, list(response["recovery_codes"])


def _sid_of(access_token: str) -> str:
    import base64
    import json

    payload = access_token.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    claims: object = json.loads(base64.urlsafe_b64decode(payload))
    assert isinstance(claims, dict)
    return str(claims["sid"])


def _client_for(user: AppUser) -> tuple[APIClient, str]:
    """An authenticated client minted through the real token seam — the
    session carries the sid the window must be stamped for."""
    from apps.core.services.auth_service import generate_tokens

    tokens = generate_tokens(user)
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client, _sid_of(tokens["access"])


def _open_window(user: AppUser, secret: str, sid: str, scope: str) -> None:
    """The real ceremony, armed for ``scope`` on the caller's lineage."""
    mfa_service.step_up(user, _fresh_code(secret), sid=sid, scope=scope)


def _live_codes(user: AppUser) -> list[TotpRecoveryCode]:
    return list(
        TotpRecoveryCode.objects.filter(user=user, used_at=None, revoked_at=None)
    )


def _login(email: str, code: str) -> Response:
    client = APIClient()
    return client.post(
        LOGIN, {"email": email, "password": _PW, "totp_code": code}, format="json"
    )


def _regeneration_rows(user: AppUser) -> list[AuditEventLog]:
    """The regeneration's own audit rows — the RECOVERY_CODE_USED word with
    the ``regenerated`` marker (a burned-at-login row carries no marker)."""
    return [
        row
        for row in AuditEventLog.objects.filter(
            user_id=user.id, action="RECOVERY_CODE_USED"
        )
        if isinstance(row.new_data, dict) and row.new_data.get("regenerated") is True
    ]


# ---------------------------------------------------------------------------
# 1. the scope registry
# ---------------------------------------------------------------------------


class TestTheScopeRegistry:
    def test_recovery_codes_is_a_registered_stamped_scope(self) -> None:
        """Regenerating the recovery set is a crown-jewel action — the scope
        joins BOTH sets (the P218 equality pin holds; a window opened for
        another scope never covers it)."""
        assert "recovery_codes" in mfa_service.STEP_UP_SCOPES
        assert "recovery_codes" in mfa_service.STEP_UP_STAMPED_SCOPES
        assert mfa_service.STEP_UP_STAMPED_SCOPES == mfa_service.STEP_UP_SCOPES


# ---------------------------------------------------------------------------
# 2. the gate (the step-up window)
# ---------------------------------------------------------------------------


class TestTheStepUpGate:
    def test_without_a_window_the_post_is_the_typed_403(
        self, test_user: AppUser
    ) -> None:
        _enabled_device(test_user)
        client, _sid = _client_for(test_user)
        response = client.post(REGENERATE, {}, format="json")
        assert response.status_code == HTTP_403_FORBIDDEN, response.data
        error = response.data["error"]
        assert error["code"] == "mfa_step_up_required"
        assert error["details"]["scope"] == "recovery_codes", (
            "the refusal names ITS scope — the client renders the ceremony on it"
        )
        assert error["details"]["factor"] == "totp"
        assert error["details"]["ttl_seconds"] == 300
        # nothing is written behind the refusal
        assert len(_live_codes(test_user)) == 8
        assert not _regeneration_rows(test_user)

    def test_a_window_stamped_for_another_scope_does_not_open_it(
        self, test_user: AppUser
    ) -> None:
        secret, _codes = _enabled_device(test_user)
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "filing")
        response = client.post(REGENERATE, {}, format="json")
        assert response.status_code == HTTP_403_FORBIDDEN
        assert response.data["error"]["details"]["scope"] == "recovery_codes"
        assert len(_live_codes(test_user)) == 8, "the standing set is untouched"

    def test_a_window_stamped_for_another_lineage_does_not_open_it(
        self, test_user: AppUser
    ) -> None:
        """The P149 rule: the window is the caller's own session's."""
        secret, _codes = _enabled_device(test_user)
        client, _sid = _client_for(test_user)
        _open_window(test_user, secret, "sid-of-another-session", "recovery_codes")
        response = client.post(REGENERATE, {}, format="json")
        assert response.status_code == HTTP_403_FORBIDDEN
        assert response.data["error"]["details"]["scope"] == "recovery_codes"

    def test_a_stale_window_refuses(self, test_user: AppUser) -> None:
        from datetime import timedelta

        secret, _codes = _enabled_device(test_user)
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "recovery_codes")
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_step_up_at=dj_tz.now() - timedelta(seconds=301)
        )
        response = client.post(REGENERATE, {}, format="json")
        assert response.status_code == HTTP_403_FORBIDDEN
        assert response.data["error"]["code"] == "mfa_step_up_required"

    def test_a_totp_less_caller_keeps_the_not_enabled_shape(
        self, test_user: AppUser
    ) -> None:
        """No TOTP device → no recovery set to regenerate: the typed 400
        (the gate never runs for them — nothing to step up for)."""
        client, _sid = _client_for(test_user)
        response = client.post(REGENERATE, {}, format="json")
        assert response.status_code == HTTP_400_BAD_REQUEST, response.data
        assert response.data["error"]["code"] == "mfa_not_enabled"

    def test_an_unauthenticated_call_is_refused(self) -> None:
        response = APIClient().post(REGENERATE, {}, format="json")
        assert response.status_code == HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# 3. the regeneration (one atomic block: revoke, mint, audit)
# ---------------------------------------------------------------------------


class TestTheRegeneration:
    def test_a_fresh_window_mints_eight_new_codes_and_kills_the_old_set(
        self, test_user: AppUser
    ) -> None:
        secret, old_codes = _enabled_device(test_user)
        # burn one of the enrolment-time codes: seven stand
        assert mfa_service._consume_recovery_code(test_user, old_codes[0]) is True
        assert len(_live_codes(test_user)) == 7
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "recovery_codes")

        response = client.post(REGENERATE, {}, format="json")
        assert response.status_code == HTTP_200_OK, response.data
        new_codes = response.data["recovery_codes"]
        assert isinstance(new_codes, list) and len(new_codes) == 8
        assert response.data["remaining"] == 8
        assert len(set(new_codes)) == 8, "eight distinct codes"
        for code in new_codes:
            assert re.fullmatch(r"[0-9a-f]{32}", code), "the 128-bit mint shape"
            assert code not in old_codes, "no old code is re-issued"
        # the store: the old live rows are revoked, the new ones hash-match
        live = _live_codes(test_user)
        assert len(live) == 8
        assert {row.code_hash for row in live} == {
            mfa_service._recovery_digest(code) for code in new_codes
        }
        assert TotpRecoveryCode.objects.filter(
            user=test_user, revoked_at__isnull=False
        ).count() == 7, "every previously-live code is revoked (the burned one stays used)"

    def test_the_new_codes_sign_in_and_every_old_code_is_refused(
        self, test_user: AppUser
    ) -> None:
        secret, old_codes = _enabled_device(test_user)
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "recovery_codes")
        new_codes = list(client.post(REGENERATE, {}, format="json").data["recovery_codes"])

        signed_in = _login(test_user.email, new_codes[0])
        assert signed_in.status_code == HTTP_200_OK, (
            "a freshly minted code is accepted in the code field (the fallback)"
        )
        refused = _login(test_user.email, old_codes[1])
        assert refused.status_code == HTTP_401_UNAUTHORIZED
        assert refused.data["error"]["code"] == "invalid_totp"
        # the whole old set is dead at the consume seam (no failure
        # accounting — the login ladder would otherwise lock the device
        # after five probes)
        for code in old_codes:
            assert mfa_service._consume_recovery_code(test_user, code) is False, (
                "an old code never consumes again"
            )
        assert len(_live_codes(test_user)) == 7

    def test_the_audit_row_lands_with_the_regeneration_marker(
        self, test_user: AppUser
    ) -> None:
        """The row: the EXISTING ``RECOVERY_CODE_USED`` word (the live
        vocabulary carries no regeneration word) carrying ``regenerated``
        + the count; a burned-at-login row carries neither."""
        secret, old_codes = _enabled_device(test_user)
        assert mfa_service._consume_recovery_code(test_user, old_codes[0]) is True
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "recovery_codes")
        client.post(REGENERATE, {}, format="json")

        rows = _regeneration_rows(test_user)
        assert len(rows) == 1, "exactly one regeneration row"
        row = rows[0]
        assert row.entity_table == "app_user"
        new_data = row.new_data
        assert isinstance(new_data, dict)
        assert new_data["regenerated"] is True
        assert new_data["count"] == 8
        assert new_data["email"] == test_user.email
        # the burn's own row (no marker) still stands beside it
        plain = [
            candidate
            for candidate in AuditEventLog.objects.filter(
                user_id=test_user.id, action="RECOVERY_CODE_USED"
            )
            if not (
                isinstance(candidate.new_data, dict)
                and candidate.new_data.get("regenerated") is True
            )
        ]
        assert len(plain) == 1, "the login-burn row is unmarked"

    def test_the_raw_codes_are_exposed_once_and_the_count_stays_truthful(
        self, test_user: AppUser
    ) -> None:
        secret, _old_codes = _enabled_device(test_user)
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "recovery_codes")
        new_codes = list(client.post(REGENERATE, {}, format="json").data["recovery_codes"])

        status_response = client.get(MFA_STATUS)
        assert status_response.status_code == HTTP_200_OK
        assert status_response.data == {
            "enabled": True,
            "pending": False,
            "recovery_codes_remaining": 8,
        }
        body = status_response.content.decode()
        for code in new_codes:
            assert code not in body, "the status surface never carries a raw code"
        # one burn later the count follows the store
        assert _login(test_user.email, new_codes[1]).status_code == HTTP_200_OK
        again = client.get(MFA_STATUS)
        assert again.data["recovery_codes_remaining"] == 7

    def test_the_device_and_its_window_survive_the_regeneration(
        self, test_user: AppUser
    ) -> None:
        """The factor itself is untouched: the device stays confirmed and
        the status surface keeps reporting it enabled (regeneration is NOT
        a re-enrolment — no pending row, no disarm)."""
        secret, _old_codes = _enabled_device(test_user)
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "recovery_codes")
        client.post(REGENERATE, {}, format="json")
        device = TotpDevice.objects.get(user=test_user, revoked_at=None)
        assert device.confirmed_at is not None
        assert device.revoked_at is None
        assert TotpDevice.objects.filter(user=test_user).count() == 1, (
            "no second device row — the live one keeps its identity"
        )
        assert mfa_service.status(test_user)["enabled"] is True

    def test_a_failed_audit_row_rolls_the_regeneration_back(
        self, test_user: AppUser
    ) -> None:
        """The P184 shape: the revocation, the mint and the audit row commit
        together or not at all — the old set stays live when the row cannot
        land."""
        secret, old_codes = _enabled_device(test_user)
        before = {row.code_hash for row in _live_codes(test_user)}
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "recovery_codes")
        with (
            mock.patch.object(
                AuditEventLog,
                "emit",
                side_effect=RuntimeError("append_event down (P336 test)"),
            ),
            pytest.raises(RuntimeError, match="append_event down"),
        ):
            mfa_service.regenerate_recovery_codes(test_user, sid=sid)
        assert {row.code_hash for row in _live_codes(test_user)} == before, (
            "the standing set is untouched"
        )
        for code in old_codes[1:]:
            assert mfa_service._recovery_digest(code) in before


class TestTheServiceSeam:
    def test_the_sid_less_call_fail_closes(self, test_user: AppUser) -> None:
        """A caller with no lineage to bind the window to is refused (an
        unbindable window is no window — the P149 doctrine)."""
        secret, _codes = _enabled_device(test_user)
        _open_window(test_user, secret, "sid-p336-c6", "recovery_codes")
        with pytest.raises(MfaStepUpRequired) as excinfo:
            mfa_service.regenerate_recovery_codes(test_user)
        assert excinfo.value.details["scope"] == "recovery_codes"
        assert len(_live_codes(test_user)) == 8

    def test_a_totp_less_user_is_refused_before_the_gate(self, test_user: AppUser) -> None:
        with pytest.raises(ValidationError) as excinfo:
            mfa_service.regenerate_recovery_codes(test_user, sid="sid-p336-c6")
        assert excinfo.value.code == "mfa_not_enabled"

    def test_the_scope_is_registered_before_any_call(self) -> None:
        """The fail-closed registry check: the gate itself would answer a
        LOUD programming error for an unregistered scope."""
        assert "recovery_codes" in mfa_service.STEP_UP_SCOPES
        assert "recovery_codes" in mfa_service.STEP_UP_STAMPED_SCOPES


# ---------------------------------------------------------------------------
# 4. the rate limit (P337 / L7c — the row the P336 file lacked)
# ---------------------------------------------------------------------------

# The test profile disables django-ratelimit outright (``RATELIMIT_ENABLE
# = False`` — the suite's auth endpoints are hit repeatedly from one IP).
# This row turns it back on for ONE test and moves the counters onto a
# process-local cache: the shared Redis test cache is never touched, so a
# concurrent suite in another process never sees these tallies.
_RL_CACHE_ALIAS = "p337-ratelimit"


class TestTheRateLimit:
    def test_five_regenerations_a_minute_then_the_typed_429(
        self, test_user: AppUser, settings: SettingsWrapper
    ) -> None:
        """The credential-mutation sibling's budget
        (MFA_DEACTIVATE_RATELIMIT_USER — 5/minute per user_or_ip): five
        step-up-gated regenerations land, the sixth answers the typed
        429 and writes nothing."""
        settings.RATELIMIT_ENABLE = True
        settings.RATELIMIT_USE_CACHE = _RL_CACHE_ALIAS
        settings.CACHES = {
            **settings.CACHES,
            _RL_CACHE_ALIAS: {
                "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                "LOCATION": _RL_CACHE_ALIAS,
            },
        }
        secret, _codes = _enabled_device(test_user)
        client, sid = _client_for(test_user)
        _open_window(test_user, secret, sid, "recovery_codes")
        assert str(settings.MFA_DEACTIVATE_RATELIMIT_USER) == "5/minute"

        responses = [client.post(REGENERATE, {}, format="json") for _ in range(6)]

        assert [response.status_code for response in responses] == [HTTP_200_OK] * 5 + [
            HTTP_429_TOO_MANY_REQUESTS
        ], [getattr(response, "data", None) for response in responses]
        refused = responses[-1].data
        assert refused["error"]["code"] == "rate_limit_exceeded"
        # the typed envelope carries the retry hint (the rate-limit view's
        # own details — the sibling credential-mutation seams' shape)
        assert isinstance(refused["error"]["details"], dict)
        assert "retry_after" in refused["error"]["details"]
        assert len(_live_codes(test_user)) == 8, "the refused call minted nothing"
        assert len(_regeneration_rows(test_user)) == 5, "exactly the five landed regenerations"
