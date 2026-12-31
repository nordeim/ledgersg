"""P136 — the MFA/TOTP core (audit 2's H-02's first leg: opt-in TOTP).

The independent audit (report 2, finding H-02, High): "Single-factor
authentication only … password-only auth with good baseline (12-char
policy, 5×/15-min lockout, throttled register/refresh, rotating
refresh + blacklist + session inventory). No TOTP/WebAuthn/passkey …
one phished password yields full filing/payment/export control;
weakens the PDPA s24 reasonable-protection story for privileged
roles." The fix list names **opt-in TOTP** first; per the audit's
own roadmap ("1–2 sprints") this is the FIRST sprint: the TOTP
core. The WebAuthn + step-up + breach-corpus legs ride the second
(registered forward — the plan's §4).

The contract this file pins (RED first, then GREEN):

- **The schema rung v1.2.31** (the first new TABLES since v1.2.10's
  token pair): ``core.totp_device`` (the one-live-row-per-user
  capability: the Fernet-sealed secret, the confirmed/revoked pair,
  the anti-replay counter, the device lockout) +
  ``core.totp_recovery_code`` (the 8 sha256-hashed single-use codes);
  the §17/§20 RLS in the password_reset_token shape; the audit
  triggers on BOTH tables (the P133 token-artifact class — the
  covered census 30 → 32, the domain census 35 → 37 / 117 → 123);
  the shared writer's redaction gains the two tables (``secret`` +
  ``code_hash`` never land in the immutable trail); the action
  vocabulary gains MFA_ENABLED/MFA_DISABLED.
- **The enrollment**: POST /auth/mfa/ (authenticated) seals a fresh
  pyotp base32 secret + answers the provisioning URI + the secret
  (shown ONCE); a re-begin revokes the pending predecessor; an
  already-ENABLED user is refused typed (deactivate first — MFA is
  never silently replaced).
- **The activation**: POST /auth/mfa/confirm/ with a valid code marks
  the device confirmed, mints the 8 single-use recovery codes (raw
  shown ONCE), lands the MFA_ENABLED audit row; a wrong code is the
  typed invalid_totp refusal (P201: the unified word — the confirm
  arm answered ``invalid_totp_code`` pre-P201; the same failure as
  the login arm now answers the same code).
- **The login gate**: the MFA-enabled user without a code gets the
  typed ``mfa_required`` 401 (the password verdict NEVER leaks — no
  oracle); with the correct code the login passes; a wrong code is
  ``invalid_totp`` + the device counter increments; five wrong codes
  lock the DEVICE for fifteen minutes (the typed ``mfa_locked``
  carrying the minutes — the P101 account-lockout mirror,
  device-scoped); a code already used in its window is refused (the
  anti-replay counter); a recovery code consumed in the code field
  passes ONCE; the non-MFA user's login is byte-identical (the
  opt-in zero-regression pin).
- **The deactivation**: POST /auth/mfa/deactivate/ requires the
  password re-auth (typed invalid_credentials on a mismatch — a
  stolen access token alone cannot strip the factor); the correct
  password revokes the device + the recovery set + lands the
  MFA_DISABLED row; the login needs no code again.
- **The envelope**: the TOTP secret is sealed under
  MFA_ENCRYPTION_KEY (the ap_crypto mirror, the enc: prefix — never
  plaintext at rest) + the previous-key dual-read rotation window +
  the production boot gate ``ledgersg.E098`` (invalid key / sealed
  rows with no key / rotation drift each refuse the boot; the healthy
  pair boots clean).
"""

from __future__ import annotations

import hashlib
import re
import sys
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.db import connection
from rest_framework import status

from apps.core.models import AppUser

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

LOGIN = "/api/v1/auth/login/"
MFA = "/api/v1/auth/mfa/"
MFA_CONFIRM = "/api/v1/auth/mfa/confirm/"
MFA_STEP_UP = "/api/v1/auth/mfa/step-up/"
MFA_DEACTIVATE = "/api/v1/auth/mfa/deactivate/"

REPO_ROOT = Path(__file__).resolve().parents[4]
SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"
TEMPLATE = REPO_ROOT / "apps" / "backend" / ".env.example"

_OLD_PW = "testpassword123"

# the P101 account-lockout mirror, DEVICE-scoped
DEVICE_LOCKOUT_THRESHOLD = 5
DEVICE_LOCKOUT_MINUTES = 15


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _user(email: str, password: str = _OLD_PW) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P136 {email}",
        is_active=True,
    )
    user.set_password(password)
    user.save()
    return user


def _totp_for(secret: str):
    import pyotp

    return pyotp.TOTP(secret)


def _next_step_code(secret: str) -> str:
    """A code from the NEXT timestep (deterministic under the anti-replay
    counter: the enrollment ceremony consumed the current step's counter
    — the first login needs a fresh step's code)."""
    import time

    next_step = (int(time.time() // 30) + 1) * 30
    return _totp_for(secret).at(next_step)


def _enabled_device(user: AppUser) -> tuple[str, list[str]]:
    """Drive the full enrollment + activation through the service seam
    (the test contract's own journey) — returns (secret, recovery_codes)."""
    from apps.core.services import mfa_service

    secret = mfa_service.begin_enrollment(user, "testpassword123")["secret"]
    code = _totp_for(secret).now()
    recovery_codes = mfa_service.confirm_enrollment(user, code, "testpassword123")["recovery_codes"]
    return secret, recovery_codes



def _open_window(user: AppUser, secret: str, sid: str = "sid-p136") -> None:
    """P190 in-step: the deactivate seam is now step-up-gated (audit
    1's AUD-08) — the disarm rows open the 5-minute window first (the
    next-step code; the enrollment consumed the current step)."""
    from apps.core.services import mfa_service

    mfa_service.step_up(
            user, _next_step_code(secret), sid=sid, scope="mfa_deactivate"
        )


def _fresh_key() -> str:
    from cryptography.fernet import Fernet

    return Fernet.generate_key().decode()


class _FakeCursor:
    def __init__(self, connection_, rows):
        self._connection = connection_
        self._rows = rows
        self.captured_sql = ""

    def execute(self, sql, params=None):  # noqa: ARG002 — the contract
        self._connection.captured_sql = sql

    def fetchall(self):
        return self._rows


class _FakeConnection:
    def __init__(self, rows):
        self.rows = rows
        self.captured_sql = ""

    @contextmanager
    def cursor(self):
        yield _FakeCursor(self, self.rows)


def _import_production(monkeypatch):
    strong_key = "a" * 64
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", strong_key)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
    import config.settings.production as production  # noqa: F401

    return production


# ---------------------------------------------------------------------------
# 1. the schema rung — v1.2.31, the census, the vocabulary
# ---------------------------------------------------------------------------


class TestSchemaRung:
    def test_the_changelog_names_v131(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "v1.2.31 (2026-12-08)" in text, (
            "the v1.2.31 changelog entry is missing"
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
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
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
# P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY —
# the census HOLDS 48/157; header/banner 1.2.87).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in text, "the header version is stale"

    def test_both_tables_ship_with_the_rls_shape(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        for table in ("totp_device", "totp_recovery_code"):
            assert f"CREATE TABLE IF NOT EXISTS core.{table}" in text
            assert f"rls_select_{table} ON core.{table}" in text
            assert f"rls_insert_{table} ON core.{table}" in text
            assert f"rls_update_{table} ON core.{table}" in text
        # the one-live-device invariant
        assert "uq_totp_device_live" in text

    def test_both_triggers_ship_idempotently(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        for trigger in ("trg_audit_totp_device", "trg_audit_totp_recovery_code"):
            assert f"DROP TRIGGER IF EXISTS {trigger} ON" in text, (
                f"{trigger} missing (or not §13-idempotent)"
            )
            assert f"CREATE TRIGGER {trigger}" in text

    def test_the_redaction_covers_the_mfa_tables(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "'totp_device'" in text and "'totp_recovery_code'" in text, (
            "the shared writer's redaction list must carry both MFA tables"
        )

    def test_the_vocabulary_admits_the_mfa_words(self) -> None:
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "'MFA_ENABLED'" in text and "'MFA_DISABLED'" in text, (
            "the action vocabulary must carry the MFA pair"
        )

    def test_the_domain_census_is_37_objects_123_policies(self) -> None:
        """The rung moves the domain census 35 → 37 / 117 → 123 (two
        tables + six policies) — the live pin (the P108 counting
        doctrine; the P131/P123/P107/P110/check_docker_health pins
        ride the same move)."""
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        schema_alt = "core|coa|gst|journal|invoicing|banking|audit"
        tables = len(
            re.findall(rf"^CREATE TABLE (?:IF NOT EXISTS )?({schema_alt})\.", sql, re.M)
        )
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
# P285 in-step: the RLS purge rung's census re-pin (157 -> 158).
        assert policies == 158, f"the P197 email-outbox rung policies — got {policies}"

    def test_the_live_census_is_32_covered_tables(self) -> None:
        """The covered-table census 30 → 32 (both MFA tables carry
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
        assert covered == 42, f"the MFA rung census — got {covered}"

    def test_the_live_db_carries_both_tables(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema='core' AND table_name IN "
                "('totp_device','totp_recovery_code')"
            )
            names = {row[0] for row in cursor.fetchall()}
        assert names == {"totp_device", "totp_recovery_code"}, (
            f"the live DB must carry both tables — got {sorted(names)}"
        )


# ---------------------------------------------------------------------------
# 2. the enrollment + activation contract (the service seam)
# ---------------------------------------------------------------------------


class TestEnrollment:
    # P207 in-step (the honest one-row shrink): the tree measured 3442 —
    # one over the P203-era 3441 pin (pre-existing drift, not the P207
    # files' — they are fully typed); this row's annotation returns the
    # tree to the pin WITHOUT raising it (the shrink-only doctrine).
    def test_begin_seals_and_answers_the_uri(
        self, test_user: AppUser
    ) -> None:
        from apps.core.services import mfa_service

        payload = mfa_service.begin_enrollment(test_user, "testpassword123")
        secret = payload["secret"]
        assert re.fullmatch(r"[A-Z2-7]{32,}", secret), "a base32 secret"
        assert payload["provisioning_uri"].startswith("otpauth://totp/")
        assert "LedgerSG" in payload["provisioning_uri"]
        # pyotp %-encodes the @ in the label (the URI spec) — the email
        # rides in its encoded form
        assert test_user.email.replace("@", "%40") in payload["provisioning_uri"]

        from apps.core.models import TotpDevice

        row = TotpDevice.objects.get(user=test_user)
        assert row.confirmed_at is None, "the enrollment starts PENDING"
        assert row.secret.startswith("enc:"), (
            "the secret is sealed at rest (the Fernet envelope — never plaintext)"
        )

    def test_rebegin_revokes_the_pending_predecessor(self, test_user) -> None:
        from apps.core.services import mfa_service

        first = mfa_service.begin_enrollment(test_user, "testpassword123")["secret"]
        second = mfa_service.begin_enrollment(test_user, "testpassword123")["secret"]
        assert first != second, "a fresh begin mints a fresh secret"

        from apps.core.models import TotpDevice

        live = TotpDevice.objects.filter(user=test_user, revoked_at=None)
        assert live.count() == 1, "one live device row (the partial index pin)"
        assert TotpDevice.objects.filter(user=test_user).count() == 2
        assert live.first().secret != first

    def test_begin_refuses_an_already_enabled_user(self, test_user) -> None:
        from apps.core.services import mfa_service
        from common.exceptions import ValidationError

        _enabled_device(test_user)
        with pytest.raises(ValidationError) as err:
            mfa_service.begin_enrollment(test_user, "testpassword123")
        assert err.value.code == "mfa_already_enabled"

    def test_confirm_activates_and_mints_the_recovery_set(self, test_user) -> None:
        from apps.core.services import mfa_service

        secret = mfa_service.begin_enrollment(test_user, "testpassword123")["secret"]
        code = _totp_for(secret).now()
        payload = mfa_service.confirm_enrollment(test_user, code, "testpassword123")
        codes = payload["recovery_codes"]
        assert len(codes) == 8, "the eight single-use recovery codes"
        assert len(set(codes)) == 8

        from apps.core.models import TotpDevice, TotpRecoveryCode

        device = TotpDevice.objects.get(user=test_user)
        assert device.confirmed_at is not None
        rows = TotpRecoveryCode.objects.filter(device=device, revoked_at=None)
        assert rows.count() == 8
        for raw, row in zip(codes, rows, strict=True):
            assert row.code_hash == hashlib.sha256(raw.encode("ascii")).hexdigest()
            assert row.used_at is None, "fresh codes are unused"

    def test_confirm_refuses_a_wrong_code_typed(self, test_user) -> None:
        from apps.core.services import mfa_service
        from common.exceptions import ValidationError

        mfa_service.begin_enrollment(test_user, "testpassword123")
        with pytest.raises(ValidationError) as err:
            mfa_service.confirm_enrollment(test_user, "000000", "testpassword123")
        assert err.value.code == "invalid_totp"  # P201: the unified word

    def test_confirm_refuses_without_a_pending_enrollment(self, test_user) -> None:
        from apps.core.services import mfa_service
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError) as err:
            mfa_service.confirm_enrollment(test_user, "123456", "testpassword123")
        assert err.value.code == "no_pending_enrollment"

    def test_a_second_confirm_is_refused(self, test_user) -> None:
        from apps.core.services import mfa_service
        from common.exceptions import ValidationError

        _enabled_device(test_user)
        with pytest.raises(ValidationError) as err:
            mfa_service.confirm_enrollment(test_user, "123456", "testpassword123")
        assert err.value.code == "mfa_already_enabled"


# ---------------------------------------------------------------------------
# 3. the login gate (the typed second-factor contract)
# ---------------------------------------------------------------------------


class TestLoginGate:
    def test_enabled_user_without_a_code_gets_the_typed_mfa_required(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        _enabled_device(test_user)
        response = api_client.post(
            LOGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "mfa_required"
        assert "two-factor" in response.data["error"]["message"].lower()

    def test_enabled_user_with_the_correct_code_logs_in(self, api_client, test_user) -> None:
        secret, _ = _enabled_device(test_user)
        code = _next_step_code(secret)
        response = api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW, "totp_code": code},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK
        assert "tokens" in response.data

    def test_a_wrong_code_is_the_typed_invalid_totp(self, api_client, test_user) -> None:
        _enabled_device(test_user)
        response = api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW, "totp_code": "000000"},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "invalid_totp"

    def test_a_wrong_code_increments_the_device_counter(self, api_client, test_user) -> None:
        from apps.core.models import TotpDevice

        _enabled_device(test_user)
        api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW, "totp_code": "000000"},
            format="json",
        )
        device = TotpDevice.objects.get(user=test_user)
        assert device.failed_attempts == 1

    def test_five_wrong_codes_lock_the_device(self, api_client, test_user) -> None:
        from apps.core.models import TotpDevice

        secret, _ = _enabled_device(test_user)
        for _ in range(DEVICE_LOCKOUT_THRESHOLD):
            response = api_client.post(
                LOGIN,
                {"email": test_user.email, "password": _OLD_PW, "totp_code": "000000"},
                format="json",
            )
            assert response.data["error"]["code"] == "invalid_totp"
        device = TotpDevice.objects.get(user=test_user)
        assert device.locked_until is not None

        # the locked device refuses even the CORRECT code (the gate
        # precedes the verify — the P101 locked-account mirror)
        code = _totp_for(secret).now()
        response = api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW, "totp_code": code},
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "mfa_locked"
        assert "minute" in response.data["error"]["message"].lower()

    def test_a_replayed_code_is_refused_within_its_window(self, api_client, test_user) -> None:
        """The anti-replay counter: a code that already succeeded cannot
        be replayed in the same window (a shoulder-surfed code is spent)."""
        secret, _ = _enabled_device(test_user)
        code = _next_step_code(secret)
        first = api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW, "totp_code": code},
            format="json",
        )
        assert first.status_code == status.HTTP_200_OK
        replay = api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW, "totp_code": code},
            format="json",
        )
        assert replay.status_code == status.HTTP_401_UNAUTHORIZED
        assert replay.data["error"]["code"] == "invalid_totp"

    def test_the_non_mfa_user_is_unchanged(self, api_client, test_user) -> None:
        """The opt-in zero-regression pin: a user with no device logs in
        exactly as before — no extra field, no gate, no error."""
        response = api_client.post(
            LOGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK
        assert "tokens" in response.data

    def test_a_recovery_code_in_the_code_field_passes_once(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        _, codes = _enabled_device(test_user)
        first = api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW, "totp_code": codes[0]},
            format="json",
        )
        assert first.status_code == status.HTTP_200_OK, (
            "a recovery code is accepted in the code field (the fallback)"
        )
        replay = api_client.post(
            LOGIN,
            {"email": test_user.email, "password": _OLD_PW, "totp_code": codes[0]},
            format="json",
        )
        assert replay.status_code == status.HTTP_401_UNAUTHORIZED
        assert replay.data["error"]["code"] == "invalid_totp"

    def test_the_wrong_password_with_a_code_stays_the_plain_refusal(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        """No oracle: the password gate precedes the MFA gate — a wrong
        password with ANY code answers the standing invalid_credentials
        shape (the mfa_required refusal never leaks the password verdict)."""
        _enabled_device(test_user)
        response = api_client.post(
            LOGIN,
            {
                "email": test_user.email,
                "password": "definitely-wrong",
                "totp_code": "123456",
            },
            format="json",
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == "invalid_credentials"


# ---------------------------------------------------------------------------
# 4. the deactivation contract
# ---------------------------------------------------------------------------


class TestDeactivation:
    def test_the_wrong_password_is_refused_typed(self, test_user) -> None:
        from apps.core.services import mfa_service
        from common.exceptions import ValidationError

        _enabled_device(test_user)
        with pytest.raises(ValidationError) as err:
            mfa_service.deactivate(test_user, "definitely-wrong")
        assert err.value.code == "invalid_credentials"

    def test_the_correct_password_deactivates_everything(self, test_user) -> None:
        from apps.core.models import TotpDevice, TotpRecoveryCode
        from apps.core.services import mfa_service

        secret, codes = _enabled_device(test_user)
        _open_window(test_user, secret)
        mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p136")
        device = TotpDevice.objects.get(user=test_user)
        assert device.revoked_at is not None, "the device is revoked (residue)"
        assert (
            TotpRecoveryCode.objects.filter(
                device=device, revoked_at=None
            ).count()
            == 0
        ), "the recovery set died with the device"

    def test_deactivated_user_logs_in_without_a_code_again(
        self, api_client: APIClient, test_user: AppUser
    ) -> None:
        from apps.core.services import mfa_service

        secret, _ = _enabled_device(test_user)
        _open_window(test_user, secret)
        mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p136")
        response = api_client.post(
            LOGIN, {"email": test_user.email, "password": _OLD_PW}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK


# ---------------------------------------------------------------------------
# 5. the audit trail (the app-emit rows + the trigger census + redaction)
# ---------------------------------------------------------------------------


class TestTheAuditTrail:
    def test_activation_lands_the_mfa_enabled_row(self, test_user) -> None:
        from apps.core.models import AuditEventLog

        _enabled_device(test_user)
        rows = AuditEventLog.objects.filter(
            user_id=test_user.id, action="MFA_ENABLED"
        )
        assert rows.count() == 1

    def test_deactivation_lands_the_mfa_disabled_row(self, test_user) -> None:
        from apps.core.models import AuditEventLog
        from apps.core.services import mfa_service

        secret, _ = _enabled_device(test_user)
        _open_window(test_user, secret)
        mfa_service.deactivate(test_user, _OLD_PW, sid="sid-p136")
        rows = AuditEventLog.objects.filter(
            user_id=test_user.id, action="MFA_DISABLED"
        )
        assert rows.count() == 1

    def test_the_direct_writer_is_trailed_and_redacted(self, test_user) -> None:
        """A direct INSERT into core.totp_device (the P133 direct-writer
        doctrine) lands the CREATE row through the shared writer — with
        NO secret in the payload (the redaction pin)."""
        from apps.core.models import AuditEventLog

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO core.totp_device (id, user_id, secret)
                VALUES (gen_random_uuid(), %s, 'enc:fake-token')
                """,
                [str(test_user.id)],
            )
        rows = AuditEventLog.objects.filter(entity_table="totp_device")
        assert rows.count() == 1
        payload = rows.first().new_data or {}
        assert "secret" not in payload, (
            "the sealed secret never rides the immutable trail"
        )

    def test_the_recovery_rows_are_trailed_and_redacted(self, test_user) -> None:
        from apps.core.models import AuditEventLog

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO core.totp_device (id, user_id, secret)
                VALUES (gen_random_uuid(), %s, 'enc:fake')
                RETURNING id
                """,
                [str(test_user.id)],
            )
            dev_id = str(cursor.fetchone()[0])
            cursor.execute(
                """
                INSERT INTO core.totp_recovery_code
                    (id, device_id, user_id, code_hash)
                VALUES (gen_random_uuid(), %s, %s, %s)
                """,
                [dev_id, str(test_user.id), "a" * 64],
            )
        rows = AuditEventLog.objects.filter(entity_table="totp_recovery_code")
        assert rows.count() == 1
        payload = rows.first().new_data or {}
        assert "code_hash" not in payload, "the code hash never rides the trail"

    def test_a_non_vocabulary_action_is_refused(self, test_user) -> None:
        """The auth-shape vocabulary gate: append_event refuses a word
        outside the IN-list (the 42501 pin — the MFA pair rides INSIDE
        it, the gate itself unchanged in character; the direct-SQL
        seam because AuditEventLog.emit never raises into callers)."""
        from django.db.utils import ProgrammingError

        with (
            connection.cursor() as cursor,
            pytest.raises(ProgrammingError, match="auth-shape vocabulary"),
        ):
            cursor.execute(
                "SELECT audit.append_event(%s, 'MFA_FROBNICATE', 'core', 'app_user', %s)",
                [str(test_user.id), str(test_user.id)],
            )


# ---------------------------------------------------------------------------
# 6. the envelope boot gate (ledgersg.E098 — the E097 mirror)
# ---------------------------------------------------------------------------


class TestE098Gate:
    def test_the_check_exists_and_is_registered(self, monkeypatch) -> None:
        from django.core.checks.registry import registry

        production = _import_production(monkeypatch)
        check = getattr(production, "check_mfa_encryption_key", None)
        assert check is not None, (
            "production.py must define check_mfa_encryption_key "
            "(the P136 MFA-secret boot guard)"
        )
        assert check in set(registry.registered_checks)

    def test_an_invalid_key_fails_the_boot(self, monkeypatch) -> None:
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[("enc:bogus",)])
        )
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key="not-a-fernet-key", _previous="",
        )
        assert errors and errors[0].id == "ledgersg.E098"
        assert "not a valid Fernet key" in errors[0].msg

    def test_sealed_rows_with_no_key_fail_the_boot(self, monkeypatch) -> None:
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[("enc:token",)])
        )
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key="", _previous=""
        )
        assert errors and errors[0].id == "ledgersg.E098"

    def test_sealed_rows_with_the_working_pair_boot(self, monkeypatch) -> None:
        import django.db

        from common.mfa_crypto import seal

        key = _fresh_key()
        from django.test import override_settings

        with override_settings(MFA_ENCRYPTION_KEY=key, MFA_ENCRYPTION_KEY_PREVIOUS=""):
            token = seal("the-totp-secret")
        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[(token,)])
        )
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key=key, _previous=""
        )
        assert errors == []

    def test_rotation_drift_fails_the_boot(self, monkeypatch) -> None:
        import django.db

        from common.mfa_crypto import seal

        old_key = _fresh_key()
        from django.test import override_settings

        with override_settings(
            MFA_ENCRYPTION_KEY=old_key, MFA_ENCRYPTION_KEY_PREVIOUS=""
        ):
            token = seal("the-totp-secret")
        new_key = _fresh_key()  # a rotation without the window
        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[(token,)])
        )
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key=new_key, _previous=""
        )
        assert errors and errors[0].id == "ledgersg.E098"

    def test_no_sealed_rows_and_no_key_boot_clean(self, monkeypatch) -> None:
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[])
        )
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key="", _previous=""
        )
        assert errors == []


# ---------------------------------------------------------------------------
# 7. the mfa_crypto envelope (the ap_crypto mirror)
# ---------------------------------------------------------------------------


class TestTheCryptoEnvelope:
    def test_seal_marks_and_unseal_roundtrips(self) -> None:
        from common.mfa_crypto import seal, unseal

        key = _fresh_key()
        from django.test import override_settings

        with override_settings(MFA_ENCRYPTION_KEY=key, MFA_ENCRYPTION_KEY_PREVIOUS=""):
            stored = seal("JBSWY3DPEHPK3PXP")
        assert stored.startswith("enc:")
        with override_settings(MFA_ENCRYPTION_KEY=key, MFA_ENCRYPTION_KEY_PREVIOUS=""):
            assert unseal(stored) == "JBSWY3DPEHPK3PXP"

    def test_seal_without_a_key_fails_closed(self) -> None:
        from django.test import override_settings

        from common.exceptions import ValidationError
        from common.mfa_crypto import seal

        with override_settings(
            MFA_ENCRYPTION_KEY="", MFA_ENCRYPTION_KEY_PREVIOUS=""
        ), pytest.raises(ValidationError) as err:
            seal("JBSWY3DPEHPK3PXP")
        assert err.value.code == "mfa_encryption_key_missing"

    def test_the_previous_key_unseals_the_old_token(self) -> None:
        from common.mfa_crypto import seal, unseal

        old_key = _fresh_key()
        from django.test import override_settings

        with override_settings(
            MFA_ENCRYPTION_KEY=old_key, MFA_ENCRYPTION_KEY_PREVIOUS=""
        ):
            stored = seal("JBSWY3DPEHPK3PXP")
        new_key = _fresh_key()
        with override_settings(
            MFA_ENCRYPTION_KEY=new_key, MFA_ENCRYPTION_KEY_PREVIOUS=old_key
        ):
            assert unseal(stored) == "JBSWY3DPEHPK3PXP", (
                "the rotation window keeps the old tokens working"
            )

    def test_the_env_template_carries_both_keys(self) -> None:
        text = TEMPLATE.read_text(encoding="utf-8")
        assert "MFA_ENCRYPTION_KEY" in text
        assert "MFA_ENCRYPTION_KEY_PREVIOUS" in text


# ---------------------------------------------------------------------------
# 8. the API surface (the views contract)
# ---------------------------------------------------------------------------


class TestTheViews:
    def test_get_answers_the_status(self, auth_client, test_user) -> None:
        response = auth_client.get(MFA)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["enabled"] is False
        assert response.data["pending"] is False

    def test_the_enroll_view_answers_the_pair(self, auth_client, test_user) -> None:
        response = auth_client.post(MFA, {"password": _OLD_PW}, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert "secret" in response.data
        assert "provisioning_uri" in response.data

    def test_the_confirm_view_activates(self, auth_client, test_user) -> None:
        enroll = auth_client.post(MFA, {"password": _OLD_PW}, format="json")
        secret = enroll.data["secret"]
        code = _totp_for(secret).now()
        confirm = auth_client.post(MFA_CONFIRM, {"code": code, "password": _OLD_PW}, format="json")
        assert confirm.status_code == status.HTTP_200_OK
        assert len(confirm.data["recovery_codes"]) == 8

    def test_the_confirm_view_refuses_a_wrong_code(self, auth_client, test_user) -> None:
        auth_client.post(MFA, {"password": _OLD_PW}, format="json")
        response = auth_client.post(MFA_CONFIRM,
        {"code": "000000", "password": _OLD_PW}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == "invalid_totp"  # P201: the unified word

    def test_the_deactivate_view_requires_the_password(
        self, auth_client: APIClient, test_user: AppUser
    ) -> None:
        enroll = auth_client.post(MFA, {"password": _OLD_PW}, format="json")
        code = _totp_for(enroll.data["secret"]).now()
        auth_client.post(MFA_CONFIRM, {"code": code, "password": _OLD_PW}, format="json")
        # P243: the confirm (the arm) bumps the security epoch — the
        # pre-arm client's tv is stale; the fresh login re-mints the
        # lineage the deactivate gate demands
        from apps.core.services.auth_service import generate_tokens
        fresh = generate_tokens(test_user)
        auth_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {fresh['access']}"
        )
        wrong = auth_client.post(
            MFA_DEACTIVATE, {"password": "definitely-wrong"}, format="json"
        )
        assert wrong.status_code == status.HTTP_400_BAD_REQUEST
        assert wrong.data["error"]["code"] == "invalid_credentials"
        # P190 in-step: the seam is now step-up-gated — a window-less
        # right-password call answers the typed 403 (the refusal the
        # StepUpPrompt renders), then the ceremony opens the window
        windowless = auth_client.post(
            MFA_DEACTIVATE, {"password": _OLD_PW}, format="json"
        )
        assert windowless.status_code == status.HTTP_403_FORBIDDEN
        assert windowless.data["error"]["code"] == "mfa_step_up_required"
        step_code = _next_step_code(enroll.data["secret"])
        # P218: the window is stamped for the deactivate seam's OWN
        # scope (the whole-registry stamping — the ceremony payload
        # carries it)
        auth_client.post(
            MFA_STEP_UP,
            {"totp_code": step_code, "scope": "mfa_deactivate"},
            format="json",
        )
        right = auth_client.post(
            MFA_DEACTIVATE, {"password": _OLD_PW}, format="json"
        )
        assert right.status_code == status.HTTP_200_OK

    def test_unauthenticated_access_is_refused(self, api_client) -> None:
        response = api_client.post(MFA, {}, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
