"""P139 — the WebAuthn/passkey surface (audit 2's H-02, the third leg).

The independent audit (report 2, finding H-02, High): "No
TOTP/WebAuthn/passkey … one phished password yields full
filing/payment/export control; weakens the PDPA s24
reasonable-protection story for privileged roles." The fix list's
remaining leg — **WebAuthn for approvers/admins** — lands here: the
browser-credential core (the registration + assertion ceremonies
against the maintained ``webauthn==3.0.1`` verifier), the login
second factor beside the P136 TOTP gate, the step-up window via the
passkey (the P137 window opened by EITHER factor), and the
privileged-role enforcement (``test_privileged_role_enforcement_p139``).

The contract this file pins (RED first, then GREEN):

- **The schema rung v1.2.33**: ``core.webauthn_credential`` (the
  COSE public key — public by design, never sealed; the sign-count
  monotonic counter; the revoke residue) + ``core.webauthn_challenge``
  (the Fernet-SEALED server challenge — single-use, 120s TTL, the
  kind CHECK registration/login/step_up) + ``core.app_user.mfa_step_up_at``
  (the user-level step-up stamp both factor paths write); the §17/§20
  RLS shape of the totp pair; the audit triggers + the shared
  writer's redaction (the sealed challenge + the public key never
  ride the immutable trail); the action vocabulary gains
  MFA_PASSKEY_ADDED/MFA_PASSKEY_REMOVED; the domain census 37 → 39
  objects / 123 → 129 policies / 32 → 34 covered tables; the explicit
  app-role GRANTs (the session-284 live catch, never repeated).
- **The registration**: POST /auth/webauthn/register/begin|finish/
  (authenticated) — begin answers the options JSON (the RP id + the
  sealed challenge); finish verifies the ``none``-format attestation
  against the REAL verifier and lands the credential row + the
  MFA_PASSKEY_ADDED audit row. A duplicate credential_id is the typed
  refusal; the challenge is single-use; an expired challenge is the
  typed refusal.
- **The login factor**: a passkey-only user with password alone gets
  the typed ``webauthn_required`` 401 (AFTER the password verdict —
  no oracle); a confirmed TOTP device WINS the precedence (the P136
  login is byte-identical — the pinned zero-regression); the login
  begin (email+password — the password verdict first) mints the
  assertion challenge; the finish verifies the assertion
  (authenticatorData || SHA-256(clientDataJSON), the sign-count
  monotonicity — a replayed counter is the typed refusal) and mints
  the JWT pair; a revoked credential is refused; the non-passkey
  user's login is byte-identical.
- **The step-up factor**: the authenticated assertion/begin +
  finish open the per-operation window (the user-level stamp — the
  same 300s TTL) — every seam gate within it proceeds; the totp
  step_up path also stamps the user row (the P137 behavior held);
  the gate's refusal carries the factor (totp / webauthn) in the
  details.
- **The removal**: DELETE /auth/webauthn/<id>/ requires the password
  re-auth (typed invalid_credentials — a stolen token cannot strip
  the factor); the row revokes + the MFA_PASSKEY_REMOVED audit row
  lands; the login needs no factor again.
- **The knobs**: WEBAUTHN_RP_ID / WEBAUTHN_ORIGIN / the ratelimit
  pair — all templated in .env.example (zero drift), the login begin
  ratelimited through the settings knobs (the login pair's posture).
"""

from __future__ import annotations

import re
import uuid
from datetime import timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.db import connection
from django.utils import timezone as dj_tz
from rest_framework import status

from apps.core.models import AppUser

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

LOGIN = "/api/v1/auth/login/"
WEBAUTHN = "/api/v1/auth/webauthn/"
REGISTER_BEGIN = "/api/v1/auth/webauthn/register/begin/"
REGISTER_FINISH = "/api/v1/auth/webauthn/register/finish/"
LOGIN_BEGIN = "/api/v1/auth/webauthn/login/begin/"
ASSERTION_BEGIN = "/api/v1/auth/webauthn/assertion/begin/"
ASSERTION_FINISH = "/api/v1/auth/webauthn/assertion/finish/"

REPO_ROOT = Path(__file__).resolve().parents[4]
SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"
TEMPLATE = REPO_ROOT / "apps" / "backend" / ".env.example"

_OLD_PW = "testpassword123"

# the dev/test posture (the settings' documented defaults — the
# development/testing profiles; the production profile sets its own)
RP_ID = "localhost"
ORIGIN = "http://localhost:3000"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P139 {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _authenticator(user: AppUser):
    """The software authenticator bound to the test posture."""
    from tests.security.software_authenticator import SoftwareAuthenticator

    return SoftwareAuthenticator(rp_id=RP_ID, origin=ORIGIN, user_id=user.id.bytes)


def _register_passkey(user: AppUser, authed_client) -> dict:
    """Drive the full registration through the API seam (the test
    contract's own journey) — returns the finish response's data."""
    from tests.security.software_authenticator import b64url_decode

    begin = authed_client.post(REGISTER_BEGIN, {"password": _OLD_PW}, format="json")
    assert begin.status_code == status.HTTP_200_OK, begin.data
    challenge = b64url_decode(begin.data["public_key"]["challenge"])
    authenticator = _authenticator(user)
    payload = authenticator.registration_response(challenge)
    finish = authed_client.post(REGISTER_FINISH, {**payload, "password": _OLD_PW}, format="json")
    assert finish.status_code == status.HTTP_200_OK, finish.data
    # P231 (C3 — the flake closure): the registration STAMPS the P229
    # cutoff — the caller's fixture token was minted BEFORE the arm,
    # and a second-boundary crossing between the fixture mint and the
    # finish kills it (the coin flip the P230 fix closed for the
    # _enroll_passkey family; the register journey rode the same
    # shape — the session-467 audit's own find). The re-mint is the
    # P230 doctrine: every post-arm authenticated call rides a fresh
    # lineage.
    from apps.core.services.auth_service import generate_tokens

    tokens = generate_tokens(user)
    authed_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return dict(finish.data)


def _expired_challenge(user: AppUser) -> None:
    """Expire the user's outstanding challenge rows (the TTL boundary)."""
    from apps.core.models import WebauthnChallenge

    WebauthnChallenge.objects.filter(
        user=user, consumed_at=None, expires_at__gt=dj_tz.now()
    ).update(expires_at=dj_tz.now() - timedelta(seconds=1))


# ---------------------------------------------------------------------------
# 1. the schema rung — v1.2.33, the census, the vocabulary
# ---------------------------------------------------------------------------


class TestSchemaRung:
    def test_the_changelog_names_v133(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
        assert "v1.2.67 (2026-12-15)" in text, (
            "the newest changelog row must be v1.2.35 (the P142 in-step)"
        )
        # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in text, "the header version is stale"

    def test_both_tables_ship_with_the_rls_shape(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        for table in ("webauthn_credential", "webauthn_challenge"):
            assert f"CREATE TABLE IF NOT EXISTS core.{table}" in text
            assert f"rls_select_{table} ON core.{table}" in text
            assert f"rls_insert_{table} ON core.{table}" in text
            assert f"rls_update_{table} ON core.{table}" in text
        # the credential-id uniqueness among live rows
        assert "uq_webauthn_credential_live" in text

    def test_both_triggers_ship_idempotently(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        for trigger in (
            "trg_audit_webauthn_credential",
            "trg_audit_webauthn_challenge",
        ):
            assert f"DROP TRIGGER IF EXISTS {trigger} ON" in text, (
                f"{trigger} missing (or not §13-idempotent)"
            )
            assert f"CREATE TRIGGER {trigger}" in text

    def test_the_redaction_covers_the_webauthn_tables(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "'webauthn_credential'" in text and "'webauthn_challenge'" in text, (
            "the shared writer's redaction list must carry both webauthn tables"
        )

    def test_the_vocabulary_admits_the_passkey_words(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "'MFA_PASSKEY_ADDED'" in text and "'MFA_PASSKEY_REMOVED'" in text, (
            "the action vocabulary must carry the passkey pair"
        )

    def test_the_user_row_carries_the_step_up_column(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "mfa_step_up_at" in text, (
            "the user-level step-up stamp column is missing from the rung"
        )

    def test_the_app_role_grants_ship(self) -> None:
        """The session-284 live catch, pinned: a rung is self-contained —
        the explicit ledgersg_app GRANTs must ship in the section."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        grant = (
            "GRANT SELECT, INSERT, UPDATE, DELETE ON core.webauthn_credential, "
            "core.webauthn_challenge TO ledgersg_app"
        )
        assert grant in text, "the explicit app-role GRANT is missing"

    def test_the_domain_census_is_39_objects_129_policies(self) -> None:
        """The rung moves the domain census 37 → 39 / 123 → 129 (two
        tables + six policies) — the live pin."""
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        schema_alt = "core|coa|gst|journal|invoicing|banking|audit"
        tables = len(re.findall(rf"^CREATE TABLE (?:IF NOT EXISTS )?({schema_alt})\.", sql, re.M))
        views = len(re.findall(rf"CREATE (?:OR REPLACE )?VIEW ({schema_alt})\.", sql))
# P186 in-step: 39/129/34 -> 40/133/35 (the P186 outbox
# rung — gst.reminder_delivery + its 4 policies + trigger).
# P197 in-step: 41/137 -> 42/141 (the generic email-outbox rung —
# core.email_outbox + its 4 §17b policies).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47 → 48 — core.session_revoke; the header/banner 1.2.86).
        assert tables + views == 48, f"the P197 email-outbox rung census — got {tables + views}"
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname "
                "IN ('core','coa','gst','journal','invoicing','banking','audit')"
            )
            policies = cursor.fetchone()[0]
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 154 → 157 policies — core.session_revoke's THREE §17b policies).
        # P285 in-step: 157 -> 158 (the RLS purge rung)
        assert policies == 158, f"the P197 email-outbox rung policies — got {policies}"

    def test_the_live_census_is_34_covered_tables(self) -> None:
        """The covered-table census 32 → 34 (both webauthn tables carry
        their trigger — the P133 token-artifact class)."""
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT count(*) FROM (
                    SELECT DISTINCT t.tgrelid
                      FROM pg_trigger t
                      JOIN pg_class c ON c.oid = t.tgrelid
                      JOIN pg_namespace n ON n.oid = c.relnamespace
                     WHERE t.tgname LIKE 'trg\\_audit\\_%'
                       AND c.relkind = 'r'
                       AND n.nspname IN ('core','gst','journal',
                           'invoicing','banking','coa')
                ) covered
                """
            )
            covered = cursor.fetchone()[0]
        # P197 in-step: the email-outbox rung's trg_audit_email_outbox (36 -> 37)
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P251 in-step: the trigger-coverage census moves 41 → 42
# (core.session_revoke's trg_audit_session_revoke).
        assert covered == 42, f"the webauthn rung census — got {covered}"

    def test_the_live_db_carries_both_tables(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema='core' AND table_name IN "
                "('webauthn_credential','webauthn_challenge')"
            )
            names = {row[0] for row in cursor.fetchall()}
        assert names == {"webauthn_credential", "webauthn_challenge"}, (
            f"the live DB must carry both tables — got {sorted(names)}"
        )


# ---------------------------------------------------------------------------
# 2. the registration contract (the service seam)
# ---------------------------------------------------------------------------


class TestRegistration:
    def test_begin_answers_the_options_and_seals_the_challenge(self, test_user) -> None:
        from apps.core.services import webauthn_service

        payload = webauthn_service.begin_registration(test_user, "testpassword123")
        assert "public_key" in payload
        options = payload["public_key"]
        assert options["rp"]["id"] == RP_ID
        assert options["user"]["name"] == test_user.email
        # the challenge row: exactly one, registration-kind, SEALED
        from apps.core.models import WebauthnChallenge

        rows = list(
            WebauthnChallenge.objects.filter(user=test_user, kind="registration", consumed_at=None)
        )
        assert len(rows) == 1
        assert rows[0].challenge.startswith("enc:"), (
            "the server challenge is a secret — it must ship in the envelope"
        )

    def test_finish_verifies_and_lands_the_credential(self, test_user) -> None:
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import b64url_decode

        begin = webauthn_service.begin_registration(test_user, "testpassword123")
        challenge = b64url_decode(begin["public_key"]["challenge"])
        authenticator = _authenticator(test_user)
        payload = authenticator.registration_response(challenge)
        result = webauthn_service.finish_registration(test_user, payload, "testpassword123")
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        assert row is not None
        assert row.public_key and not row.public_key.startswith("enc:"), (
            "the COSE public key is public by design — never sealed"
        )
        assert row.sign_count == 0
        assert result, "the finish answers a body (the list-friendly shape)"

    def test_a_duplicate_credential_id_is_refused(self, test_user) -> None:
        """The REAL duplicate shape: a fresh begin + a NEW attestation for
        the SAME authenticator (the browser re-offering the registered
        passkey) — the verification passes, the live row rejects."""
        from apps.core.services import webauthn_service
        from common.exceptions import ValidationError
        from tests.security.software_authenticator import arm_factor_add, b64url_decode

        authenticator = _authenticator(test_user)
        begin = webauthn_service.begin_registration(test_user, "testpassword123")
        challenge = b64url_decode(begin["public_key"]["challenge"])
        webauthn_service.finish_registration(
            test_user, authenticator.registration_response(challenge)
        , "testpassword123")
        # P336/A1: the actor now HOLDS a factor — the second enrolment
        # rides a factor_add window (the duplicate probe is the subject)
        sid = arm_factor_add(test_user)
        second_begin = webauthn_service.begin_registration(
            test_user, "testpassword123", sid=sid
        )
        second_challenge = b64url_decode(second_begin["public_key"]["challenge"])
        payload = authenticator.registration_response(second_challenge)
        with pytest.raises(ValidationError) as exc:
            webauthn_service.finish_registration(
                test_user, payload, "testpassword123", sid=sid
            )
        assert exc.value.code == "webauthn_credential_exists"

    def test_an_expired_challenge_is_refused(self, test_user) -> None:
        from apps.core.services import webauthn_service
        from common.exceptions import ValidationError
        from tests.security.software_authenticator import b64url_decode

        begin = webauthn_service.begin_registration(test_user, "testpassword123")
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = _authenticator(test_user).registration_response(challenge)
        _expired_challenge(test_user)
        with pytest.raises(ValidationError) as exc:
            webauthn_service.finish_registration(test_user, payload, "testpassword123")
        assert exc.value.code == "webauthn_challenge_expired"

    def test_finish_lands_the_passkey_audit_row(self, test_user) -> None:
        from apps.core.models import AuditEventLog
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import b64url_decode

        begin = webauthn_service.begin_registration(test_user, "testpassword123")
        challenge = b64url_decode(begin["public_key"]["challenge"])
        payload = _authenticator(test_user).registration_response(challenge)
        webauthn_service.finish_registration(test_user, payload, "testpassword123")
        assert (
            AuditEventLog.objects.filter(user_id=test_user.id, action="MFA_PASSKEY_ADDED").count()
            == 1
        ), "the MFA_PASSKEY_ADDED auth-shape row must land"

    def test_begin_revokes_the_predecessor_challenge(self, test_user) -> None:
        from apps.core.models import WebauthnChallenge
        from apps.core.services import webauthn_service

        webauthn_service.begin_registration(test_user, "testpassword123")
        webauthn_service.begin_registration(test_user, "testpassword123")
        live = list(
            WebauthnChallenge.objects.filter(user=test_user, kind="registration", consumed_at=None)
        )
        assert len(live) == 1, "a fresh begin supersedes the predecessor"


# ---------------------------------------------------------------------------
# 3. the login factor (the gate + the assertion journey)
# ---------------------------------------------------------------------------


class TestTheLoginFactor:
    def test_a_passkey_only_user_gets_the_typed_webauthn_required(self, api_client, test_user):
        _enroll_passkey(test_user)
        response = api_client.post(
            LOGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "webauthn_required"

    def test_the_totp_factor_wins_the_precedence(self, api_client, test_user) -> None:
        """A user with BOTH factors: the P136 login gate is untouched —
        the typed mfa_required (never webauthn_required)."""
        _enroll_totp(test_user)
        # P336/A1: the passkey joins a factor-holding account inside a
        # factor_add window (the password lane's precedence is the subject)
        from tests.security.software_authenticator import arm_factor_add

        _enroll_passkey(test_user, sid=arm_factor_add(test_user))
        response = api_client.post(
            LOGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "mfa_required"

    def test_the_login_begin_verifies_the_password(self, api_client, test_user) -> None:
        _enroll_passkey(test_user)
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": "wrong-password"},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "invalid_credentials"

    def test_the_login_begin_mints_the_assertion_options(self, api_client, test_user) -> None:
        _enroll_passkey(test_user)
        response = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["public_key"]["challenge"], "the challenge ships"

    def test_the_full_assertion_journey_mints_tokens(self, api_client, test_user) -> None:
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user)
        begin = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = authenticator.assertion_response(challenge, sign_count=1)
        finish = api_client.post(ASSERTION_FINISH, assertion, format="json")
        assert finish.status_code == status.HTTP_200_OK, finish.data
        assert "access" in finish.data["tokens"], "the JWT pair lands"
        assert finish.data["user"]["email"] == test_user.email

    def test_a_replayed_assertion_is_refused_by_the_sign_count(self, api_client, test_user) -> None:
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user)
        begin = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        first = authenticator.assertion_response(challenge, sign_count=1)
        assert (
            api_client.post(ASSERTION_FINISH, first, format="json").status_code
            == status.HTTP_200_OK
        )
        # a fresh challenge, a NON-INCREASING counter — the clone shape
        second_begin = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        challenge2 = b64url_decode(second_begin.data["public_key"]["challenge"])
        replay = authenticator.assertion_response(challenge2, sign_count=1)
        response = api_client.post(ASSERTION_FINISH, replay, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "webauthn_sign_count_stale"

    def test_a_revoked_credential_is_refused(self, api_client, test_user) -> None:
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service
        from tests.security.software_authenticator import b64url_decode

        authenticator = _enroll_passkey(test_user)
        begin = api_client.post(
            LOGIN_BEGIN,
            {"email": test_user.email, "password": _OLD_PW},
            format="json",
        )
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        # P194/M-08 in-step: the removal is step-up-gated — the factor
        # holder re-proves the live passkey first (the revoked-refusal
        # row keeps its own doctrine: the login finish below must
        # answer webauthn_credential_revoked, not the window refusal)
        _p194_open_step_up_window(test_user, authenticator, "sid-p139-revoke")
        webauthn_service.remove_credential(
            test_user, row.credential_id, _OLD_PW, sid="sid-p139-revoke"
        )
        assertion = authenticator.assertion_response(challenge, sign_count=1)
        response = api_client.post(ASSERTION_FINISH, assertion, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "webauthn_credential_revoked"

    def test_the_non_passkey_user_is_untouched(self, api_client, test_user) -> None:
        """The opt-in zero-regression pin: a user with NO second factor
        logs in byte-identically (no webauthn surface ever fires)."""
        response = api_client.post(
            LOGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["user"]["email"] == test_user.email


# ---------------------------------------------------------------------------
# 4. the step-up factor (the window via the passkey)
# ---------------------------------------------------------------------------


class TestTheStepUpFactor:
    def test_the_assertion_begin_mints_the_step_up_challenge(self, auth_client, test_user) -> None:
        from apps.core.models import WebauthnChallenge

        _enroll_passkey(test_user, auth_client)
        response = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert list(
            WebauthnChallenge.objects.filter(user=test_user, kind="step_up", consumed_at=None)
        ), "the step_up-kind challenge row lands"

    def test_the_finish_opens_the_window_for_every_seam(self, auth_client, test_user) -> None:
        from apps.core.services import mfa_service

        authenticator = _enroll_passkey(test_user, auth_client)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        from tests.security.software_authenticator import b64url_decode

        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = authenticator.assertion_response(challenge, sign_count=1)
        finish = auth_client.post(
            ASSERTION_FINISH, {**assertion, "scope": "exports"}, format="json"
        )
        assert finish.status_code == status.HTTP_200_OK, finish.data
        assert "step_up_expires_at" in finish.data
        # the seam gate: the window is open for the passkey actor's OWN
        # lineage (P149: the sid the finish wrote — auth_client's real
        # login mint carried it)
        from apps.core.models import AppUser

        sid = AppUser.objects.filter(pk=test_user.pk).values_list(
            "mfa_step_up_sid", flat=True
        ).first()
        assert sid, "the finish wrote the lineage sid"
        mfa_service.require_step_up(test_user.id, scope="exports", sid=sid)

    def test_the_window_expires_at_the_ttl(self, auth_client, test_user) -> None:
        from apps.core.models import AppUser
        from apps.core.services import mfa_service
        from common.exceptions import MfaStepUpRequired

        _enroll_passkey(test_user, auth_client)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        from tests.security.software_authenticator import b64url_decode

        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = _authenticator(test_user).assertion_response(challenge, sign_count=1)
        auth_client.post(ASSERTION_FINISH, assertion, format="json")
        # age the user-level stamp past the TTL
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_step_up_at=dj_tz.now() - timedelta(seconds=301)
        )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(test_user.id, scope="exports")

    def test_the_gate_refusal_carries_the_factor(self, auth_client, test_user) -> None:
        """The refusal IS the disclosure: the details carry the factor —
        the prompt branches on it (totp / webauthn)."""
        from apps.core.services import mfa_service
        from common.exceptions import MfaStepUpRequired

        _enroll_passkey(test_user)
        with pytest.raises(MfaStepUpRequired) as exc:
            mfa_service.require_step_up(test_user.id, scope="exports")
        assert exc.value.details["factor"] == "webauthn"

        from tests.security.software_authenticator import arm_factor_add

        # P336/A1: the totp joins a passkey holder inside a factor_add
        # window — the totp factor now wins the precedence
        _enroll_totp(test_user, sid=arm_factor_add(test_user))
        with pytest.raises(MfaStepUpRequired) as exc:
            mfa_service.require_step_up(test_user.id, scope="exports")
        assert exc.value.details["factor"] == "totp"

    def test_the_totp_step_up_still_stamps_the_user_row(self, auth_client, test_user) -> None:
        """The P137 behavior held: the totp step-up stamps the user row
        too (the gate reads the user-level stamp)."""
        from apps.core.services import mfa_service

        secret = _enroll_totp(test_user)
        # P243: the enrolment (the arm) bumps the security epoch — the
        # pre-enrolment client's tv is stale; the fresh login re-mints
        # the lineage the step-up stamps
        from apps.core.services.auth_service import generate_tokens
        fresh = generate_tokens(test_user)
        auth_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {fresh['access']}"
        )
        code = _next_totp_code(secret)
        auth_client.post(
            "/api/v1/auth/mfa/step-up/",
            {"totp_code": code, "scope": "exports"},
            format="json",
        )
        test_user.refresh_from_db()
        assert test_user.mfa_step_up_at is not None, "the totp path writes the user-level stamp"
        sid = AppUser.objects.filter(pk=test_user.pk).values_list(
            "mfa_step_up_sid", flat=True
        ).first()
        mfa_service.require_step_up(test_user.id, scope="exports", sid=sid)

    def test_a_sidless_finish_does_not_extend_a_sid_bound_lineage(
        self, auth_client: APIClient, test_user: AppUser
    ) -> None:
        """P175 (the cycle's N-4): a sid-less step-up finish (the token
        absent or expired at the finish — the AllowAny view's own
        window) must NOT extend a previous sid-bound lineage. The
        pre-P175 shape refreshed ``mfa_step_up_at`` while LEAVING the
        old ``mfa_step_up_sid`` intact — the old lineage's callers got
        a fresh window by construction (TTL-extension semantics for a
        stamp the sid-less finish never proved ownership of).

        P178 (F-7, the registered polish row): the sid-less finish is
        now refused TYPED (``step_up_sid_missing`` — the TOTP arm's
        own contract) BEFORE the challenge consumption, so the
        lineage-extension invariant below holds by refusal, stronger
        than by clearing. The re-login is the remedy the refusal
        names."""
        from apps.core.services import mfa_service
        from common.exceptions import MfaStepUpRequired

        _enroll = _enroll_passkey(test_user, auth_client)

        # establish the sid-A lineage: a real step-up through the
        # authenticated client (its token's sid rides the stamp)
        begin = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        from tests.security.software_authenticator import b64url_decode

        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        assertion = _enroll.assertion_response(challenge, sign_count=1)
        first = auth_client.post(
            ASSERTION_FINISH, {**assertion, "scope": "exports"}, format="json"
        )
        assert first.status_code == status.HTTP_200_OK, first.data
        sid = AppUser.objects.filter(pk=test_user.pk).values_list(
            "mfa_step_up_sid", flat=True
        ).first()
        assert sid, "the sid-bearing finish stamped the lineage sid"

        # age the stamp toward the TTL edge
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_step_up_at=dj_tz.now() - timedelta(seconds=240)
        )

        # a SID-LESS finish: a FRESH client with no credentials (the
        # auth_client fixture sets its token on the SHARED api_client
        # instance — a fresh APIClient is the honest sid-less shape)
        begin2 = auth_client.post(ASSERTION_BEGIN, {}, format="json")
        challenge2 = b64url_decode(begin2.data["public_key"]["challenge"])
        assertion2 = _enroll.assertion_response(challenge2, sign_count=2)
        from rest_framework.test import APIClient

        finish = APIClient().post(ASSERTION_FINISH, assertion2, format="json")
        # P178: the typed refusal (the TOTP arm's own shape) — the
        # sid-less finish never opens a window at all
        assert finish.status_code == status.HTTP_400_BAD_REQUEST, finish.data
        assert (
            finish.data["error"]["code"] == "step_up_sid_missing"
        ), finish.data

        # the sid-A caller's window was NOT extended — the refusal is
        # the strongest proof: the sid-less attempt wrote NOTHING
        # (the user-level pair is byte-identical to the aged state —
        # neither a TTL-extension nor the pre-P175 clearing write)
        pair = (
            AppUser.objects.filter(pk=test_user.pk)
            .values_list("mfa_step_up_at", "mfa_step_up_sid")
            .first()
        )
        assert pair[0] is not None and pair[1] == sid, (
            "the refused attempt leaves the sid-A lineage's own state "
            f"untouched: {pair}"
        )
        # the sid-A caller's OWN window is still theirs (the aged
        # stamp is within the TTL; the refusal changed nothing)
        mfa_service.require_step_up(test_user.id, scope="exports", sid=sid)

        # the TTL owns the expiry, never the sid-less attempt: past
        # the boundary the sid-A caller is refused
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_step_up_at=dj_tz.now() - timedelta(seconds=400)
        )
        with pytest.raises(MfaStepUpRequired):
            mfa_service.require_step_up(test_user.id, scope="exports", sid=sid)


# ---------------------------------------------------------------------------
# 5. the removal (the password re-auth)
# ---------------------------------------------------------------------------


class TestRemoval:
    def test_remove_requires_the_password(self, test_user) -> None:
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service
        from common.exceptions import ValidationError

        _enroll_passkey(test_user)
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        with pytest.raises(ValidationError) as exc:
            webauthn_service.remove_credential(test_user, row.credential_id, "wrong-password")
        assert exc.value.code == "invalid_credentials"

    def test_remove_revokes_and_the_login_needs_no_factor(self, api_client, test_user) -> None:
        from apps.core.models import WebauthnCredential
        from apps.core.services import webauthn_service

        # P194/M-08: the removal is step-up-gated — the passkey ceremony
        # opens the window first (the TOTP disarm's own parity)
        authenticator = _enroll_passkey(test_user)
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        _p194_open_step_up_window(test_user, authenticator, "p139-removal-sid")
        webauthn_service.remove_credential(
            test_user, row.credential_id, _OLD_PW, sid="p139-removal-sid"
        )
        response = api_client.post(
            LOGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, (
            "with the factor stripped the login is single-factor again"
        )

    def test_remove_lands_the_passkey_audit_row(self, test_user) -> None:
        from apps.core.models import AuditEventLog, WebauthnCredential
        from apps.core.services import webauthn_service

        # P194/M-08: the step-up window opens first
        authenticator = _enroll_passkey(test_user)
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        _p194_open_step_up_window(test_user, authenticator, "p139-audit-sid")
        webauthn_service.remove_credential(
            test_user, row.credential_id, _OLD_PW, sid="p139-audit-sid"
        )
        assert (
            AuditEventLog.objects.filter(user_id=test_user.id, action="MFA_PASSKEY_REMOVED").count()
            == 1
        )


# ---------------------------------------------------------------------------
# 6. the API surface (the views contract)
# ---------------------------------------------------------------------------


class TestTheViews:
    def test_get_answers_the_credential_list(self, auth_client, test_user) -> None:
        response = auth_client.get(WEBAUTHN)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["credentials"] == [], "the fresh user has none"

    def test_the_register_view_journey(self, auth_client, test_user) -> None:
        payload = _register_passkey(test_user, auth_client)
        listing = auth_client.get(WEBAUTHN)
        assert len(listing.data["credentials"]) == 1
        entry = listing.data["credentials"][0]
        assert entry["id"], "the listing carries the credential id"
        assert payload, "the finish answers a body"

    def test_the_register_finish_refuses_the_expired_challenge(self, auth_client, test_user):
        from tests.security.software_authenticator import b64url_decode

        begin = auth_client.post(REGISTER_BEGIN, {"password": _OLD_PW}, format="json")
        challenge = b64url_decode(begin.data["public_key"]["challenge"])
        payload = _authenticator(test_user).registration_response(challenge)
        _expired_challenge(test_user)
        response = auth_client.post(REGISTER_FINISH,
        {**payload, "password": _OLD_PW}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "webauthn_challenge_expired"

    def test_the_login_begin_view_requires_both_fields(self, api_client) -> None:
        response = api_client.post(LOGIN_BEGIN, {"email": "x@example.com"}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_the_remove_view_requires_the_password(self, auth_client, test_user) -> None:
        from apps.core.models import WebauthnCredential

        _enroll_passkey(test_user, auth_client)
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        response = auth_client.delete(
            f"{WEBAUTHN}{row.credential_id}/",
            {"password": "wrong-password"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "invalid_credentials"

    def test_the_remove_view_revokes(self, api_client, test_user) -> None:
        # P194/M-08: the removal is step-up-gated — mint the lineage
        # token, open the window bound to its sid, then the view's own
        # DELETE (the actor_sid plumb) passes
        from apps.core.models import WebauthnCredential
        from apps.core.services.auth_service import generate_tokens

        authenticator = _enroll_passkey(test_user)
        row = WebauthnCredential.objects.filter(user=test_user, revoked_at=None).first()
        tokens = generate_tokens(test_user)
        sid = _sid_of_token(tokens["access"])
        _p194_open_step_up_window(test_user, authenticator, sid)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        response = api_client.delete(
            f"{WEBAUTHN}{row.credential_id}/",
            {"password": _OLD_PW},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        row.refresh_from_db()
        assert row.revoked_at is not None

    def test_the_views_are_ratelimited_through_the_knobs(self) -> None:
        """The login begin carries the login pair's own posture (the
        settings-knob ratelimits — the P4 doctrine)."""
        from apps.core.views import auth as auth_views

        text = Path(auth_views.__file__).read_text(encoding="utf-8")
        assert "config.ratelimits.webauthn_login_user" in text, (
            "the webauthn login/begin view must be ratelimited via the knob"
        )


# ---------------------------------------------------------------------------
# 7. the knobs + the env template
# ---------------------------------------------------------------------------


class TestTheKnobs:
    def test_the_settings_carry_the_posture(self) -> None:
        from django.conf import settings as dj_settings

        assert dj_settings.WEBAUTHN_RP_ID == RP_ID
        assert dj_settings.WEBAUTHN_ORIGIN == ORIGIN

    def test_the_env_template_carries_the_knobs(self) -> None:
        text = TEMPLATE.read_text(encoding="utf-8")
        for knob in (
            "WEBAUTHN_RP_ID",
            "WEBAUTHN_ORIGIN",
            "WEBAUTHN_RATELIMIT_IP",
            "WEBAUTHN_RATELIMIT_USER",
        ):
            assert knob in text, f"the env template must carry {knob}"


# ---------------------------------------------------------------------------
# the shared enrollment helpers (the suites' own journeys)
# ---------------------------------------------------------------------------


def _enroll_totp(user: AppUser, sid: str | None = None) -> str:
    """The P136 enrollment through the service seam — returns the secret
    (the confirm rides the CURRENT step's code; the later step-up /
    assertion ceremonies ride the next-step codes — the anti-replay
    budget is per-ceremony). P336/A1: a passkey-holding actor's TOTP
    enrolment needs the ``factor_add`` window — pass the sid
    ``arm_factor_add`` stamped."""
    import pyotp

    from apps.core.services import mfa_service

    secret = mfa_service.begin_enrollment(user, "testpassword123", sid=sid)["secret"]
    mfa_service.confirm_enrollment(
        user, pyotp.TOTP(secret).now(), "testpassword123", sid=sid
    )["recovery_codes"]
    return secret


def _next_totp_code(secret: str) -> str:
    """A code from the NEXT timestep (the P136 anti-replay pattern)."""
    import time

    import pyotp

    next_step = (int(time.time() // 30) + 1) * 30
    return pyotp.TOTP(secret).at(next_step)


# P235: the typed shape (the tests-tree mypy slice — the P230
# re-mint param; the return row stays the P199-era pin's own)
def _enroll_passkey(
    user: AppUser, client: APIClient | None = None, sid: str | None = None
):
    """The registration through the service seam — returns the bound
    software authenticator (for the later assertion ceremonies).
    P336/A1: a factor-holding actor's enrolment needs the ``factor_add``
    window — pass the sid ``arm_factor_add`` stamped (``sid=None`` is
    the factor-less actor's shape)."""
    from apps.core.services import webauthn_service
    from tests.security.software_authenticator import b64url_decode

    authenticator = _authenticator(user)
    begin = webauthn_service.begin_registration(user, "testpassword123", sid=sid)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.registration_response(challenge)
    webauthn_service.finish_registration(user, payload, "testpassword123", sid=sid)
    if client is not None:
        # P230 (the flake closure): the enrollment STAMPS the P229
        # cutoff — a pre-arm fixture token rides only the same-second
        # grace, and a second-boundary crossing between the fixture
        # mint and the stamp kills it (the coin flip the full suite
        # kept landing on). The re-mint is the P229 e2e doctrine
        # applied to the service path: every post-arm authenticated
        # call rides a fresh lineage.
        from apps.core.services.auth_service import generate_tokens

        tokens = generate_tokens(user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return authenticator



def _p194_open_step_up_window(
    user: AppUser, authenticator, sid: str, scope: str = "passkey_removal"
) -> None:
    """P194/M-08: the removal rows' own window opener — the passkey
    step-up ceremony bound to the caller's sid lineage. P218: the
    window is stamped for the seam's OWN scope."""
    from apps.core.services import webauthn_service
    from tests.security.software_authenticator import b64url_decode

    begin = webauthn_service.begin_step_up(user)
    challenge = b64url_decode(begin["public_key"]["challenge"])
    payload = authenticator.assertion_response(challenge, sign_count=1)
    webauthn_service.finish_assertion(payload, sid=sid, scope=scope)


def _sid_of_token(access_token: str) -> str:
    """The P149 lineage sid off a minted access token (the window's
    binding)."""
    import base64
    import json

    payload = json.loads(
        base64.urlsafe_b64decode(access_token.split(".")[1] + "==")
    )
    sid = payload.get("sid")
    assert isinstance(sid, str), "generate_tokens mints the lineage sid"
    return sid
