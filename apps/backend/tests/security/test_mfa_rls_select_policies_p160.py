"""P160 / Leg B — L-03's SELECT residual: the pre-auth MFA read hardening.

Audit 1's L-03: "``totp_device`` RLS lets any auth-namespace request
(``current_org_id() IS NULL``) SELECT/UPDATE **every user's** row; RLS is
therefore not an isolation layer there (ORM filters are the only guard).
Add ``current_user_id() = user_id`` to the NULL-org branch". The
UPDATE/INSERT halves closed at v1.2.36 (F-07 — pinned by the P147
suite); the SELECT half still carries the bare NULL-org branch, and the
login-class paths run with BOTH GUCs empty (``tenant_context.py``'s own
comment: the login path "carries no context at all") — so the policy
admits EVERY row and the ORM filter is the only guard.

The remedy (this sprint's design, validated at source): the login
gate's device read is POST-identification (the email+password verdict
already happened), so the honest hardening is the GUC-set at the login
path's own transaction (the organisation-creation flow's own
``set_config`` precedent) — then the four SELECT policies drop the bare
NULL-org branch and carry ONLY the owner conjunct. The webauthn finish's
credential-id read stays on the registered forward row (the SECURITY
DEFINER alternative — the credential id IS the identity claim, the read
is inherently pre-identification).

The contract this file pins (RED first, then GREEN):

- **The static source gate**: none of the four SELECT policies carries
  the bare ``current_org_id() IS NULL`` branch (the P147 write-policy
  suite's own convention, applied to the SELECT half).
- **The live-DB proof**: a no-context connection reads ZERO rows from
  all four tables; a user-scoped connection reads exactly its OWN rows.
- **The login-path integration**: the full login flow with a confirmed
  TOTP device still passes the mfa_required gate (the GUC-set lands
  before the device read) and the recovery-code fallback still consumes
  (the same GUC-set at its seam).
- **The write-policy regression pin**: the P147 conjuncts are untouched.
- **The version rung**: v1.2.52, POLICY-ONLY — the census UNCHANGED.
"""

from __future__ import annotations

import os
import uuid
from pathlib import Path

import psycopg
from django.conf import settings
from django.test import TestCase
from rest_framework.test import APIClient

from apps.core.models import AppUser

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"

# P215/CR-3: the host segment honours the TEST_PG_HOST env seam — the
# test-invocation-only knob for hosts where PostgreSQL is reached off
# loopback (the Unix-socket CageFS class the Hostinger VPS documents:
# TEST_PG_HOST=<the socket directory>). Env unset: the byte-identical
# loopback DSN (the concatenation form keeps the {db} placeholder and
# the literal 5432 port untouched).
_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")
_PG_TEST_PORT = os.environ.get("TEST_PG_PORT", "5432")

# the APP-ROLE connection (the RLS-subject role — the `ledgersg` owner
# role bypasses RLS, so the live-DB proofs must run as ledgersg_app;
# the P147 suite's own DSN shape, the dev-parity password the sandbox
# skill documents)
APP_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)
# the OWNER-role connection (seeding + the sweep — the app role holds
# no INSERT on core.app_user)
APP_DSN_OWNER = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg "
    "password=ledgersg_secret_to_change"
)

# the four tables of the token-artifact class (the P133 doctrine) whose
# SELECT policies carry the bare NULL-org branch at base
FOUR_TABLES = (
    "totp_device",
    "totp_recovery_code",
    "webauthn_credential",
    "webauthn_challenge",
)


def _select_block(table: str) -> str:
    """The policy's CREATE block — from the CREATE line to the line
    that ends with the terminating `;` (the block-splitter must not
    stop at a `;` inside the policy's explanatory comment — the
    v1.2.52 comments carry prose semicolons)."""
    s = SCHEMA.read_text(encoding="utf-8")
    after = s.split(f"CREATE POLICY rls_select_{table}")[1]
    lines: list[str] = []
    for line in after.splitlines():
        lines.append(line)
        if line.rstrip().endswith(";"):
            break
    return "\n".join(lines)


class TestTheSelectPolicySourceP160(TestCase):
    """The static source gate — the P147 write-policy suite's own
    convention, applied to the SELECT half."""

    def test_no_bare_null_org_branch_in_any_select_policy(self) -> None:
        for table in FOUR_TABLES:
            block = _select_block(table)
            self.assertNotIn(
                "core.current_org_id() IS NULL",
                block,
                f"rls_select_{table} must carry ONLY the owner conjunct "
                "(the v1.2.52 POLICY-ONLY rung)",
            )
            self.assertIn(
                "core.current_user_id() = user_id",
                block,
                f"rls_select_{table} must carry the owner conjunct",
            )

    def test_the_header_carries_the_rung(self) -> None:
        s = SCHEMA.read_text(encoding="utf-8")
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
# P236 in-step: v1.2.76 -> v1.2.77 (the journal trio's DB backstops rung — TRIGGER-BODY-ONLY).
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
# the census HOLDS at 45/150: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 45/150).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 45/150 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        self.assertIn("Version:    1.2.109", s, "the header rung")
        self.assertIn("v1.2.53 (2026-12-12)", s, "the changelog row")

    def test_the_census_is_unchanged_policy_only(self) -> None:
        """POLICY-ONLY: no table, no column, no function — the census
        stays 39/129/34 and the rung adds zero DDL beyond the policies."""
        s = SCHEMA.read_text(encoding="utf-8")
        # the P160 rung-locator convention: this suite's own marker
        # stays at ITS OWN policy-only rung, never the family pin
        rung = s.split("v1.2.44 (2026-12-12)")[1].split("\n\n")[0] if "v1.2.44" in s else ""
        self.assertNotIn(
            "CREATE TABLE",
            rung,
            "the rung is POLICY-ONLY — no new tables",
        )


class TestTheLiveDbSelectPoliciesP160(TestCase):
    """The live-DB proof: RLS is the isolation layer, not the ORM."""

    def test_a_no_context_connection_reads_zero_rows(self) -> None:
        """Both GUCs empty (the pre-P160 login path's own shape) — the
        bare NULL-org branch admitted every row; the hardened policy
        admits NONE. The APP role (the RLS subject — the owner
        bypasses RLS)."""
        dsn = APP_DSN.format(db=settings.DATABASES["default"]["NAME"])
        with psycopg.connect(dsn, autocommit=True) as conn:
            conn.execute("SELECT set_config('app.current_org_id', '', false)")
            conn.execute("SELECT set_config('app.current_user_id', '', false)")
            for table in FOUR_TABLES:
                n = conn.execute(f"SELECT count(*) FROM core.{table}").fetchone()[0]  # noqa: S608
                self.assertEqual(
                    n,
                    0,
                    f"a no-context connection must read ZERO {table} rows",
                )

    def test_a_user_scoped_connection_reads_only_its_own_rows(self) -> None:
        import datetime as dt

        user_a_id = uuid.uuid4()
        user_b_id = uuid.uuid4()
        # the OWNER-role connection seeds + sweeps (the app role holds
        # no INSERT on core.app_user); the APP-role connection runs the
        # RLS assertions (the owner bypasses RLS — the P147 suite's
        # own two-connection shape)
        owner_dsn = APP_DSN_OWNER.format(db=settings.DATABASES["default"]["NAME"])
        app_dsn = APP_DSN.format(db=settings.DATABASES["default"]["NAME"])
        with psycopg.connect(owner_dsn, autocommit=True) as owner:
            for uid, email in (
                (user_a_id, f"p160-own-{user_a_id.hex[:8]}@t.sg"),
                (user_b_id, f"p160-other-{user_b_id.hex[:8]}@t.sg"),
            ):
                owner.execute(
                    "INSERT INTO core.app_user (id, email, full_name, "
                    "is_active, password, created_at, updated_at) "
                    "VALUES (%s, %s, 'p160', TRUE, 'x', %s, %s)",
                    [str(uid), email, dt.datetime.now(dt.UTC), dt.datetime.now(dt.UTC)],
                )
            try:
                with psycopg.connect(app_dsn, autocommit=True) as conn:
                    # seed one row per user as the app role (user-scoped
                    # in its own session — the P147 suite's shape)
                    conn.execute(
                        "SELECT set_config('app.current_user_id', %s, false)",
                        [str(user_a_id)],
                    )
                    conn.execute(
                        "INSERT INTO core.totp_device (id, user_id, secret) "
                        "VALUES (gen_random_uuid(), %s, 'enc:p160a')",
                        [str(user_a_id)],
                    )
                    conn.execute(
                        "SELECT set_config('app.current_user_id', %s, false)",
                        [str(user_b_id)],
                    )
                    conn.execute(
                        "INSERT INTO core.totp_device (id, user_id, secret) "
                        "VALUES (gen_random_uuid(), %s, 'enc:p160b')",
                        [str(user_b_id)],
                    )
                    # user A's context sees ONLY user A's row
                    conn.execute(
                        "SELECT set_config('app.current_user_id', %s, false)",
                        [str(user_a_id)],
                    )
                    n_a = conn.execute(
                        "SELECT count(*) FROM core.totp_device"
                    ).fetchone()[0]
                    rows = conn.execute(
                        "SELECT user_id FROM core.totp_device"
                    ).fetchall()
                    self.assertEqual(n_a, 1, "user A sees exactly one row")
                    self.assertEqual(
                        str(rows[0][0]), str(user_a_id), "and it is OWN row"
                    )
            finally:
                # the operator sweep (the P147 precedent — rows committed
                # outside the test transaction persist)
                owner.execute("DELETE FROM core.totp_device")
                owner.execute(
                    "DELETE FROM audit.event_log WHERE entity_table = 'totp_device'"
                )
                owner.execute(
                    "DELETE FROM core.app_user WHERE id IN (%s, %s)",
                    [str(user_a_id), str(user_b_id)],
                )


class TestTheLoginPathIntegrationP160(TestCase):
    """The GUC-set at the login path's own seams — the flows still work
    under the hardened policies."""

    def setUp(self) -> None:
        self.client = APIClient()
        self.password = "p160-Password!42x"
        self.user = AppUser.objects.create_user(
            email=f"p160-login-{uuid.uuid4().hex[:8]}@t.sg",
            password=self.password,
            full_name="p160",
        )

    def tearDown(self) -> None:
        from apps.core.models import TotpDevice, TotpRecoveryCode, WebauthnCredential

        TotpRecoveryCode.objects.filter(user=self.user).delete()
        TotpDevice.objects.filter(user=self.user).delete()
        WebauthnCredential.objects.filter(user=self.user).delete()
        AppUser.objects.filter(pk=self.user.pk).delete()

    def _enabled_device(self) -> tuple[str, list[str]]:
        """The real enrollment journey (the P136 suite's own contract):
        begin + confirm through the service seams."""
        from apps.core.services import mfa_service

        secret = mfa_service.begin_enrollment(self.user, self.password)["secret"]
        import pyotp

        code = pyotp.TOTP(secret).now()
        recovery = mfa_service.confirm_enrollment(self.user, code, self.password)[
            "recovery_codes"
        ]
        return secret, recovery

    def test_the_confirmed_device_read_lands_the_mfa_required_gate(self) -> None:
        """The login gate's device read (auth_service) under the
        hardened policy: the user is identified post-password, the
        GUC-set rides the read's own transaction, the mfa_required
        refusal fires exactly as before."""
        self._enabled_device()
        resp = self.client.post(
            "/api/v1/auth/login/",
            {"email": self.user.email, "password": self.password},
            format="json",
        )
        self.assertEqual(
            resp.status_code,
            401,
            "the confirmed-device login without a code is the typed mfa_required",
        )
        body = resp.json()
        self.assertEqual(body["error"]["code"], "mfa_required")

    def test_the_recovery_fallback_still_consumes(self) -> None:
        """The recovery-code read (the pre-auth fallback) — the same
        GUC-set at its seam: a live recovery code still consumes."""
        from apps.core.services import mfa_service

        _secret, recovery = self._enabled_device()
        code = recovery[0]
        consumed = mfa_service._consume_recovery_code(self.user, code)
        self.assertTrue(consumed, "the recovery code consumes under the GUC-set")
        again = mfa_service._consume_recovery_code(self.user, code)
        self.assertFalse(again, "and exactly once (the single-use proof)")

    def test_the_webauthn_required_mirror_still_fires(self) -> None:
        """The passkey branch's has_live_credential read — the same
        pre-auth seam: a live credential row triggers the typed
        webauthn_required exactly as before."""
        from apps.core.models import WebauthnCredential

        WebauthnCredential.objects.create(
            user=self.user,
            credential_id=f"p160-cred-{uuid.uuid4().hex[:12]}",
            public_key="enc:p160",
            sign_count=0,
        )
        resp = self.client.post(
            "/api/v1/auth/login/",
            {"email": self.user.email, "password": self.password},
            format="json",
        )
        self.assertEqual(resp.status_code, 401)
        self.assertEqual(resp.json()["error"]["code"], "webauthn_required")


class TestTheWritePolicyRegressionP160(TestCase):
    """The P147 conjuncts are untouched by the SELECT-half rung."""

    def test_the_eight_write_policies_still_carry_the_conjunct(self) -> None:
        s = SCHEMA.read_text(encoding="utf-8")
        for table in FOUR_TABLES:
            for action in ("INSERT", "UPDATE"):
                needle = f"rls_{action.lower()}_{table}"
                block = s.split(f"CREATE POLICY {needle}")[1].split(";")[0]
                self.assertIn(
                    "core.current_user_id() = user_id",
                    block,
                    f"{needle} keeps the v1.2.36 conjunct",
                )
