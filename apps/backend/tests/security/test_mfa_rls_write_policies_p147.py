"""P147 / Leg B — the policy-expression rung v1.2.36 (audit report
_3's F-07, the deferred audit 1's L-03's sharpened half).

The finding (confirmed at source): the four MFA-table write-policy pairs
(``database_schema.sql:6376-6410`` totp_device + totp_recovery_code,
``:6568-6572`` webauthn_credential, ``:6598-6602`` webauthn_challenge)
are ``WITH CHECK (core.current_org_id() IS NULL)`` / ``USING (… IS
NULL)`` ALONE — no user-id conjunct. Any org-less context satisfies
them at the RLS layer, INCLUDING an unauthenticated one (both GUCs
unset); the service queries are user-scoped, so this is a weakening of
the safety net, not a live hole — but the rung closes it: the write
policies gain ``AND core.current_user_id() = user_id``.

The census invariant: the policy COUNT is unchanged (129; the domain
objects 39 / covered tables 34 hold too) — an expression-only rung.
"""

import os
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest

import tests._pg_seams as _pg_seams  # P312/D2: the port seam rides the family
from apps.core.models import AppUser, TotpDevice

_PG_TEST_PORT = _pg_seams.pg_test_port()


SCHEMA = Path("database_schema.sql")

# P215/CR-3: the host segment honours the TEST_PG_HOST env seam — the
# test-invocation-only knob for hosts where PostgreSQL is reached off
# loopback (the Unix-socket CageFS class the Hostinger VPS documents:
# TEST_PG_HOST=<the socket directory>). Env unset: the byte-identical
# loopback DSN (the concatenation form keeps the {db} placeholder and
# the literal 5432 port untouched).
_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")

APP_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT
    + " dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)


@pytest.mark.django_db(transaction=True)

class TestMfaWritePolicyConjunctP147:
    # transaction=True: the app-role connection runs OUTSIDE the test
    # transaction — the fixture user must be really committed for the
    # FK to resolve across the two connections
    def test_the_orgless_userless_context_cannot_insert(self) -> None:
        """The RLS behavioral pin: an app-role connection with NO tenant
        context (both GUCs unset — the unauthenticated shape) cannot
        INSERT a totp_device row. Pre-v1.2.36 the bare ``IS NULL`` policy
        let it through."""
        user = AppUser.objects.create(
            id=uuid4(),
            email=f"p147-rls-{uuid4().hex[:8]}@t.sg",
            full_name="p",
            is_active=True,
        )
        from django.conf import settings

        dsn = APP_DSN.format(db=settings.DATABASES["default"]["NAME"])  # noqa: E501 — the single-connection literal
        with (
            psycopg.connect(dsn, autocommit=True) as conn,
            pytest.raises(psycopg.errors.InsufficientPrivilege),
        ):
            conn.cursor().execute(
                "INSERT INTO core.totp_device (id, user_id, secret) "
                "VALUES (gen_random_uuid(), %s, 'enc:p147')",
                [str(user.id)],
            )

    def test_the_user_scoped_context_writes(self) -> None:
        """The user-scoped context (the middleware's own shape —
        ``current_user_id`` set, ``current_org_id`` unset) still
        writes: the service paths are untouched."""
        user = AppUser.objects.create(
            id=uuid4(),
            email=f"p147-rls-ok-{uuid4().hex[:8]}@t.sg",
            full_name="p",
            is_active=True,
        )
        from django.conf import settings

        dsn = APP_DSN.format(db=settings.DATABASES["default"]["NAME"])
        with psycopg.connect(dsn, autocommit=True) as conn:
            conn.execute(
                "SELECT set_config('app.current_user_id', %s, false)",
                [str(user.id)],
            )
            conn.cursor().execute(
                "INSERT INTO core.totp_device (id, user_id, secret) "
                "VALUES (gen_random_uuid(), %s, 'enc:p147')",
                [str(user.id)],
            )
        # the operator sweep (the app-role connection committed outside
        # the test transaction — the device row AND the trigger's audit
        # rows both persist past the test; the P136 audit pins need a
        # clean slate — the p146_mfa_db_sweep precedent, scoped here)
        TotpDevice.objects.filter(user=user).delete()
        from apps.core.models import AuditEventLog

        AuditEventLog.objects.filter(entity_table="totp_device").delete()
        assert True, "the user-scoped write lands"


class TestMfaWritePolicySourceP147:
    def test_the_eight_write_policies_carry_the_conjunct(self) -> None:
        """The static source gate: all four pairs gain the user-id
        conjunct — structurally, not by convention."""
        s = SCHEMA.read_text(encoding="utf-8")
        for table in (
            "totp_device",
            "totp_recovery_code",
            "webauthn_credential",
            "webauthn_challenge",
        ):
            for action in ("INSERT", "UPDATE"):
                needle = f"rls_{action.lower()}_{table}"
                block = s.split(f"CREATE POLICY {needle}")[1].split(";")[0]
                assert "core.current_user_id() = user_id" in block, (
                    f"{needle} must carry the user-id conjunct (v1.2.36)"
                )

    def test_the_header_carries_the_rung(self) -> None:
        s = SCHEMA.read_text(encoding="utf-8")
        # P156 in-step: v1.2.41 -> v1.2.42 (the partial-exemption rung, M-09).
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
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in s, "the header rung (P285 in-step)"
        assert "v1.2.67 (2026-12-15)" in s, "the changelog row"
