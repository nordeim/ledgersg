"""P331 / Wave A — the audit vocabulary's dead word: ``RECOVERY_CODE_USED``
(the 2026-12-29 audit report 4's L-06 lifecycle gap, validated live).

A burned recovery code is a security event the schema's audit
vocabulary names and the application never recorded: the consume path
sent the out-of-band "N codes left" notice but wrote NO audit row —
the one MFA login lane that left no evidence behind.

Grown live (the RED row's own finding): the service-layer emission
alone is NOT the fix — ``audit.append_event``'s OWN ``core.app_user``
auth-shape whitelist lagged the ``chk_event_log_action`` CHECK (the
CHECK carried the word since the MFA rungs; the SECURITY DEFINER
writer refused it 42501 and the fail-open leg dropped the row). So
the fix is the v1.2.107 rung: the function re-created with the word
joined to its whitelist (``scripts/apply_p331_rung.py``, the
p240/p241/p249/p274 function-body precedent) AND the consume path's
emission on the default (non-critical) leg — a login observability row
never breaks the login it observes (the P184 loud-swallow contract).
"""

from __future__ import annotations

import hashlib
import pathlib

import pytest

from apps.core.models import AppUser, AuditEventLog, TotpDevice, TotpRecoveryCode
from apps.core.services import mfa_service
from tests.security.test_recovery_code_hardening_p145 import _enabled_device

pytestmark = pytest.mark.django_db


def _audit_row(user: AppUser) -> AuditEventLog | None:
    """The emitted row, read through the ORM (the suite's connection
    reads ``audit.event_log`` as the ``ledgersg`` role — above the
    SELECT policy — so the read needs no GUC dance)."""
    return AuditEventLog.objects.filter(
        user_id=user.id, action="RECOVERY_CODE_USED"
    ).first()


class TestTheRecoveryCodeUsedAuditP331:
    def test_a1_the_consume_emits_the_audit_row(self, test_user: AppUser) -> None:
        _enabled_device(test_user)
        device = TotpDevice.objects.filter(user=test_user, revoked_at=None).first()
        assert device is not None, "_enabled_device must leave a live device"
        raw = "a1b2c3d4e5f60718293a4b5c6d7e8f90"
        TotpRecoveryCode.objects.create(
            user=test_user,
            device=device,
            code_hash=hashlib.sha256(raw.encode("ascii")).hexdigest(),
        )
        assert mfa_service._consume_recovery_code(test_user, raw) is True
        row = _audit_row(test_user)
        assert row is not None, (
            "a burned recovery code must leave its audit row — the "
            "vocabulary names the word and the consume never wrote it"
        )
        assert row.entity_table == "app_user"

    def test_a2_a_refused_consume_emits_nothing(self, test_user: AppUser) -> None:
        """The control: a code that matches no outstanding row writes no
        evidence (nothing was burned)."""
        _enabled_device(test_user)
        consumed = mfa_service._consume_recovery_code(
            test_user, "00000000000000000000000000000000"
        )
        assert consumed is False
        assert _audit_row(test_user) is None

    def test_a3_the_schema_vocabulary_admits_the_word(self) -> None:
        """The pin the fix rests on: the schema's audit-action CHECK
        carries the word (the definer path refuses an unknown action)."""
        import pathlib

        schema = (
            pathlib.Path(__file__).resolve().parents[2] / "database_schema.sql"
        ).read_text(encoding="utf-8")
        assert "'RECOVERY_CODE_USED'" in schema

    def test_a4_the_rung_applier_carries_the_word_and_the_chain_tail(
        self,
    ) -> None:
        """The held-volume path: ``scripts/apply_p331_rung.py`` exists,
        stamps v1.2.107, and its extraction of the schema file's LAST
        ``audit.append_event`` definition carries the word (the p274
        single-source doctrine — never a second copy); the drill chain
        ends at it (the never-trail invariant, p325 a5, re-aimed)."""
        import sys

        repo = pathlib.Path(__file__).resolve().parents[4]
        scripts = repo / "scripts"
        applier = scripts / "apply_p331_rung.py"
        assert applier.is_file(), "the v1.2.107 applier must land with the rung"
        if str(scripts) not in sys.path:
            sys.path.insert(0, str(scripts))
        import apply_p331_rung as rung  # type: ignore[import-not-found]
        import populated_upgrade_parity as drill  # type: ignore[import-not-found]

        assert rung.RUNG_VERSION == "1.2.107"
        body = rung.extract_append_event(
            (repo / "apps" / "backend" / "database_schema.sql").read_text(
                encoding="utf-8"
            )
        )
        assert "'RECOVERY_CODE_USED')" in body, (
            "the whitelist must carry the quoted word as its last member"
        )
        assert "/RECOVERY_CODE_USED)" in body, (
            "the refusal message must name the word too"
        )
        # P332 in-step: membership, not the tail — every later rung takes
        # the tail (the never-trail invariant lives in the p325 A5 row).
        assert "apply_p331_rung.py" in drill.THE_CHAIN

    def test_a5_the_live_whitelist_carries_every_emitted_auth_word(
        self,
    ) -> None:
        """The generic guard (the p222 doctrine, pinned for the
        definer's list too): every action the MFA service emits through
        ``_emit_mfa_audit`` on the ``core.app_user`` shape is in the
        LIVE function's auth-shape whitelist — a vocabulary extension
        that forgets the rung fails HERE, not as a silent fail-open
        drop in production."""
        import pathlib
        import re

        from django.db import connection

        service = (
            pathlib.Path(__file__).resolve().parents[2]
            / "apps" / "core" / "services" / "mfa_service.py"
        ).read_text(encoding="utf-8")
        emitted = set(re.findall(r'_emit_mfa_audit\(\s*\w+,\s*"([A-Z_]+)"', service))
        assert "RECOVERY_CODE_USED" in emitted
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT p.prosrc FROM pg_proc p JOIN pg_namespace n "
                "ON n.oid = p.pronamespace WHERE n.nspname = 'audit' "
                "AND p.proname = 'append_event'"
            )
            prosrc = cursor.fetchone()[0]
        whitelist = prosrc[prosrc.index("p_action NOT IN (") :]
        whitelist = whitelist[: whitelist.index(") THEN")]
        for action in sorted(emitted):
            assert f"'{action}'" in whitelist, (
                f"{action} is emitted on the app_user shape but absent "
                "from the live audit.append_event auth-shape whitelist"
            )

    def test_a6_the_schema_header_and_changelog_read_the_rung(self) -> None:
        """The header/banners/changelog/seed move together (the
        in-step re-pin family's own row for this rung)."""
        import pathlib

        schema = (
            pathlib.Path(__file__).resolve().parents[2] / "database_schema.sql"
        ).read_text(encoding="utf-8")
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in schema
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "LedgerSG v1.2.109 — PostgreSQL 16+ Database Initialization" in schema
        assert "RUNG v1.2.107 (2026-12-30, P331" in schema
        head = schema[schema.index("-- v1.2.107 (2026-12-30)") :]
        assert head.startswith(
            "-- v1.2.107 (2026-12-30) — the P331 audit auth-shape vocabulary rung"
        )
        assert "VALUES ('1.2.107', 'FRESH-BOOT', 'fresh-boot')" in schema
