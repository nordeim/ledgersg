"""P241 — the M07-deeper sole-filer break-glass record (the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P241.md``).

The pre-fix posture (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09):
filing governance permits a sole factor-less privileged filer during
the bootstrap/grace defaults — P237 landed the strict deployment
flag (``REQUIRE_FILING_MFA`` — production ON) and VERIFIED-HELD the
P154 count-based four-eyes gate; P208's ``require_four_eyes_filing``
knob made strict four-eyes available. The remaining gap the reports
name: when strict four-eyes IS on and the org has only ONE
filing-capable member, today's only escape is the standing org-level
downgrade ("the org manager turns the policy off") — unaudited,
unexpiring, unreviewed. The reports' recommended fix: "require an
explicit time-limited sole-filer break-glass record with expiry and
independent review."

This wave (ADR-P241): the ``core.filing_break_glass`` rung (v1.2.80
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
— one table, three policies: the census moves 44/147 → 46/151, the
register's third object move), the break-glass lifecycle (ACTIVE is
the TIME-LIMITED grant with the reason; EXPIRED the lazy org-scoped
sweep; REVOKED the operator's terminal cancellation; the
reviewed_by/reviewed_at/review_note stamp is the INDEPENDENT review —
metadata on the record, never a status), the filing-gate carve-out
(the sole-filer shape ALONE: knob ON + reviewer==filer + census < 2 +
an ACTIVE record — the filing proceeds and emits
FILING_BREAK_GLASS_USED; the count gate and every MFA refusal are
NEVER break-glass-able), the operator review/revocation shell (the
mfa_unlock_totp_device / uen_claim_admin convention: dry-run by
default, audited, NO HTTP surface — the org has no second reviewer
BY CONSTRUCTION), and the payment-seam MFA answer (the register's own
question: YES — ``gst_payment`` shares ``REQUIRE_FILING_MFA``; both
payment seams refuse a factor-less privileged actor with the typed
``payment_mfa_required``).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from django.db import connection
from django.test import override_settings
from django.utils import timezone as dj_tz
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import (
    AppUser,
    AuditEventLog,
    GSTReturn,
    Organisation,
    Role,
    UserOrganisation,
)
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    import argparse  # noqa: F401  (the command-typing convention)

pytestmark = pytest.mark.django_db

FOUR_EYES_KEY = "require_four_eyes_filing"
BG_URL = "filing-break-glass/"

_SCHEMA_FILE = (
    Path(__file__).resolve().parents[2] / "database_schema.sql"
)


# ---------------------------------------------------------------------------
# helpers (the P154/P208 fixture shapes + the P240 service-probe shapes)
# ---------------------------------------------------------------------------


def _set_knob(org: Organisation, *, enabled: bool) -> Any:
    """Write the four-eyes policy key through the P157 registry."""
    from apps.core.services import org_policy_service

    return org_policy_service.set_policy(
        org, FOUR_EYES_KEY, {"enabled": enabled}
    )


def _base_return(
    org: Organisation, *, status: str,
    period_start: date = date(2024, 1, 1),
    period_end: date = date(2024, 1, 31),
    computed_at: datetime | None = None,
) -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=period_start,
        period_end=period_end,
        filing_due_date=period_end + timedelta(days=30),
        status=status,
        computed_at=computed_at,
        legacy_fallback_rows=0,
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )


def _reviewed_return(
    org: Organisation, reviewer_id: uuid.UUID,
) -> GSTReturn:
    """A REVIEWED return — the real review seam stamps the reviewer."""
    ret = _base_return(
        org, status="COMPUTED", computed_at=dj_tz.now()
    )
    return GSTReturnService.review_return(
        org_id=org.id, return_id=ret.id, reviewed_by_id=reviewer_id
    )


def _filer_member(
    org: Organisation, email: str, *, name: str = "P241 Filer"
) -> AppUser:
    """A second accepted member holding a filing-capable role — the
    multi-filer org shape (the P208 helper's own posture)."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P241 {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    role = Role.objects.create(
        org=org,
        name=name,
        description="P241 filing-capable role",
        can_file_gst=True,
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=False,
        invited_at=dj_tz.now(),
        accepted_at=dj_tz.now(),
    )
    return user


def _viewer_member(org: Organisation) -> AppUser:
    """An accepted member WITHOUT filing rights — the write-family
    permission floor."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p241viewer_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P241 Viewer Probe",
        is_active=True,
    )
    role = Role.objects.create(
        org=org, name="Viewer", description="p241 probe",
        can_view_reports=True,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True,
        invited_at=dj_tz.now(), accepted_at=dj_tz.now(),
    )
    return user


def _client(user: AppUser) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _create_bg(
    org: Organisation, user: AppUser, reason: str = "Sole director overseas filing window"
) -> Any:
    """The service create path — the seam under test."""
    from apps.core.services import filing_break_glass_service

    return filing_break_glass_service.create_break_glass(
        org=org, user=user, reason=reason
    )


def _force_bg_expiry(org: Organisation) -> None:
    """The test-only clock warp: the org's live ACTIVE record is moved
    past its window (the direct DB write the fixture convention uses —
    the service seam under test is the EXPIRY, not the warp)."""
    with connection.cursor() as cur:
        cur.execute(
            "UPDATE core.filing_break_glass "
            "SET expires_at = NOW() - INTERVAL '1 day' "
            "WHERE org_id = %s AND status = 'ACTIVE'",
            [str(org.id)],
        )


# ---------------------------------------------------------------------------
# Leg A — the rung (v1.2.80): the table, RLS, the census, the vocabulary
# ---------------------------------------------------------------------------


class TestTheRungP241:
    def test_a1_the_table_exists_with_the_contract_columns(self) -> None:
        """The break-glass record: the status CHECK vocabulary, the
        required reason + expiry window, the review stamps, the
        revocation stamp."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT column_name, is_nullable, column_default "
                "FROM information_schema.columns "
                "WHERE table_schema = 'core' "
                "AND table_name = 'filing_break_glass'"
            )
            cols = {row[0]: (row[1], row[2]) for row in cur.fetchall()}
        assert cols, "the rung's table exists"
        assert cols["reason"][0] == "NO", "the justification is required"
        assert cols["expires_at"][0] == "NO", "the grant is time-limited"
        for stamp in ("reviewed_by", "reviewed_at", "review_note",
                      "revoked_at", "created_by", "created_at"):
            assert stamp in cols, f"the {stamp} column exists"
        with connection.cursor() as cur:
            cur.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conrelid = 'core.filing_break_glass'::regclass "
                "AND contype = 'c'"
            )
            checks = " ".join(str(r[0]) for r in cur.fetchall())
        for word in ("ACTIVE", "EXPIRED", "REVOKED"):
            assert f"'{word}'" in checks, f"the status CHECK admits {word}"

    def test_a2_the_rls_posture_three_policies_no_delete(self) -> None:
        """The §17b posture: enabled + forced, THREE org-scoped
        policies (SELECT/INSERT/UPDATE) — NO DELETE policy (the record
        is immutable evidence, the P239/P240 precedent)."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT relrowsecurity, relforcerowsecurity "
                "FROM pg_catalog.pg_class c "
                "JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'core' AND c.relname = 'filing_break_glass'"
            )
            rls, forced = cur.fetchone()
            cur.execute(
                "SELECT policyname, cmd FROM pg_policies "
                "WHERE schemaname = 'core' "
                "AND tablename = 'filing_break_glass'"
            )
            policies = sorted((r[0], r[1]) for r in cur.fetchall())
        assert (rls, forced) == (True, True), "RLS enabled + forced"
        assert policies == [
            ("rls_insert_filing_break_glass", "INSERT"),
            ("rls_select_filing_break_glass", "SELECT"),
            ("rls_update_filing_break_glass", "UPDATE"),
        ], "exactly the three org-scoped policies — NO DELETE"

    def test_a3_the_app_role_grant_carries_no_delete(self) -> None:
        """The §15 REVOKE: the app role may SELECT/INSERT/UPDATE the
        record; DELETE is revoked (immutable evidence)."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT privilege_type FROM information_schema.role_table_grants "
                "WHERE grantee = 'ledgersg_app' "
                "AND table_schema = 'core' "
                "AND table_name = 'filing_break_glass'"
            )
            grants = {str(r[0]) for r in cur.fetchall()}
        assert grants == {"SELECT", "INSERT", "UPDATE"}, (
            "the app-role grant carries exactly the three — DELETE revoked"
        )

    def test_a4_the_census_moves_to_45_150(self) -> None:
        """The rung's own arithmetic: one table, three policies — the
        register's third object move (the canonical in-suite probe)."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM information_schema.tables WHERE "
                "table_schema IN ('core','coa','gst','journal',"
                "'invoicing','banking','audit') "
                "AND table_name NOT LIKE 'django_%' "
                "AND table_name NOT LIKE 'auth_%' "
                "AND table_name NOT LIKE 'token_blacklist_%'"
            )
            objects = int(cur.fetchone()[0])
            cur.execute(
                "SELECT count(*) FROM pg_policies WHERE schemaname IN "
                "('core','coa','gst','journal','invoicing','banking','audit')"
            )
            policies = int(cur.fetchone()[0])
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the census
# 47/154 → 48/157 — core.session_revoke + its THREE §17b policies).
        assert (objects, policies) == (48, 158), (  # P285 in-step (the RLS purge rung)
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
            f"the v1.2.80 rung moves the census 44/147 → 46/151 — "
            f"got {objects}/{policies}"
        )

    def test_a5_the_audit_vocabulary_carries_the_four_words(self) -> None:
        """The four lifecycle words ride the LIVE action constraint
        (the p222 comma-clean doctrine — every action-CHECK site
        identical, the file-source re-derive admitted in-step)."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conname = 'chk_event_log_action'"
            )
            defn = str(cur.fetchone()[0])
        for word in (
            "FILING_BREAK_GLASS_CREATED",
            "FILING_BREAK_GLASS_USED",
            "FILING_BREAK_GLASS_REVIEWED",
            "FILING_BREAK_GLASS_REVOKED",
        ):
            assert f"'{word}'" in defn, (
                f"the live action vocabulary admits {word}"
            )

    def test_a6_the_emission_whitelist_admits_the_record(self) -> None:
        """audit.append_event's whitelist gains
        ('core','filing_break_glass') — the record carries org_id on
        its own row (the live-row doctrine)."""
        sql = _SCHEMA_FILE.read_text(encoding="utf-8")
        assert "('core', 'filing_break_glass')" in sql, (
            "the append_event whitelist admits the break-glass entity"
        )

    def test_a7_the_sweeper_exists_executes_for_the_app_role_only(
        self,
    ) -> None:
        """The P144 read-only doctrine's own demand: the GET position
        read cannot carry a direct UPDATE (the live-probe refusal), so
        the lazy expiry rides the ORG-SCOPED SECURITY DEFINER sweeper
        (the P240 precedent) — EXECUTE granted to ledgersg_app, never
        PUBLIC (the §19/p226 gate class)."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT has_function_privilege('ledgersg_app', "
                "'core.expire_stale_filing_break_glass(uuid)', 'EXECUTE')"
            )
            app_role = cur.fetchone()[0]
            cur.execute(
                "SELECT has_function_privilege('public', "
                "'core.expire_stale_filing_break_glass(uuid)', 'EXECUTE')"
            )
            public = cur.fetchone()[0]
        assert app_role is True, "the app role may call the sweeper"
        assert public is False, (
            "PUBLIC EXECUTE is revoked — the §19/p226 doctrine "
            "(a SECURITY DEFINER function never carries it)"
        )


# ---------------------------------------------------------------------------
# Leg B — the lifecycle (the create gates, the lazy expiry, the review)
# ---------------------------------------------------------------------------


class TestTheLifecycleP241:
    def test_b1_the_create_refuses_when_the_knob_is_off(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The honesty gate: with strict four-eyes OFF there is no gate
        to break — the record is never needed (the P154 count doctrine
        governs alone)."""
        with pytest.raises(ValidationError) as raised:
            _create_bg(test_organisation, test_user)
        assert raised.value.code == "break_glass_not_required"

    def test_b2_the_create_refuses_a_second_filer_org(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The honesty gate: an org with a second filing-capable member
        has its remedy — the record can never defeat the count gate."""
        _set_knob(test_organisation, enabled=True)
        _filer_member(test_organisation, "p241-b2@example.com")
        with pytest.raises(ValidationError) as raised:
            _create_bg(test_organisation, test_user)
        assert raised.value.code == "break_glass_second_filer_available"

    def test_b3_the_create_refuses_a_second_live_record(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """One live record per org: a fresh emergency needs the old
        record expired or revoked, never a parallel grant."""
        _set_knob(test_organisation, enabled=True)
        _create_bg(test_organisation, test_user)
        with pytest.raises(ValidationError) as raised:
            _create_bg(test_organisation, test_user)
        assert raised.value.code == "break_glass_already_active"

    def test_b4_the_create_requires_the_reason(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The EXPLICIT act: a reason with actual words — the record is
        never a silent default."""
        _set_knob(test_organisation, enabled=True)
        with pytest.raises(ValidationError) as raised:
            _create_bg(test_organisation, test_user, reason="   ")
        assert raised.value.code == "break_glass_reason_required"

    def test_b5_the_create_lands_the_time_limited_grant(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The honest shape (knob ON, the sole filer, the reason): the
        record lands ACTIVE with the 7-day window and its critical
        CREATED audit row carrying the reason (the P126 doctrine)."""
        from apps.core.services import filing_break_glass_service

        _set_knob(test_organisation, enabled=True)
        record = _create_bg(
            test_organisation, test_user,
            reason="Sole director filing the Q4 return from overseas",
        )
        assert record.status == "ACTIVE"
        assert record.created_by_id == test_user.id
        window = filing_break_glass_service._window_days()
        assert window == 7, "the emergency window is deliberately short"
        delta = record.expires_at - dj_tz.now()
        assert timedelta(days=6, hours=23) <= delta <= timedelta(days=7)
        rows = AuditEventLog.objects.filter(
            action="FILING_BREAK_GLASS_CREATED",
            entity_table="filing_break_glass",
        )
        assert rows.count() == 1, "the CREATED row lands"
        created_row = rows.first()
        assert created_row is not None
        payload = created_row.new_data or {}
        assert (
            "overseas" in str(payload.get("reason"))
        ), "the audit row carries the justification"

    def test_b6_the_lazy_expiry_reads_expiring_and_materialises_at_writes(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The P144 read-only doctrine (the live-probe lesson): the
        position read is a GET — its request-spanning transaction is
        SET TRANSACTION READ ONLY, and a materialising UPDATE refuses
        the moment it executes. The read therefore COMPUTES the stale
        record's EXPIRED state and writes NOTHING (the row untouched);
        the materialising flip runs at the WRITE seams (idempotent —
        a swept record never re-matches)."""
        from apps.core.services import filing_break_glass_service

        _set_knob(test_organisation, enabled=True)
        record = _create_bg(test_organisation, test_user)
        _force_bg_expiry(test_organisation)

        # the GET-shaped read: the effective state, computed — the row
        # is untouched (the P144 proof)
        position = filing_break_glass_service.get_break_glass_position(
            test_organisation
        )
        assert position["record_status"] == "EXPIRED"
        assert position["days_remaining"] is None
        record.refresh_from_db()
        assert record.status == "ACTIVE", (
            "the read wrote nothing — the materialisation runs at the "
            "write seams (the P144 read-only doctrine)"
        )

        # the write seam materialises the flip (the filing gate's own
        # read, the create, the operator shell — all read-write)
        flipped = filing_break_glass_service._expire_stale(
            test_organisation.id
        )
        assert flipped == 1, "the sweep flips exactly the stale record"
        record.refresh_from_db()
        assert record.status == "EXPIRED"
        # idempotent — the second sweep matches nothing
        assert filing_break_glass_service._expire_stale(
            test_organisation.id
        ) == 0
        # and the CREATED audit row was never duplicated by the reads
        assert AuditEventLog.objects.filter(
            action="FILING_BREAK_GLASS_CREATED"
        ).count() == 1

    def test_b7_the_position_reads_every_state(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The honest state read: NONE pre-create, ACTIVE with the
        window + the reason + the review stamps, the terminal shapes
        disclosed."""
        from apps.core.services import filing_break_glass_service

        get = filing_break_glass_service.get_break_glass_position
        position = get(test_organisation)
        assert position["record_status"] == "NONE"
        assert position["record_id"] is None
        assert position["window_days"] == 7

        _set_knob(test_organisation, enabled=True)
        record = _create_bg(test_organisation, test_user)
        position = get(test_organisation)
        assert position["record_status"] == "ACTIVE"
        assert position["record_id"] == record.id
        assert position["days_remaining"] is not None
        assert 0 <= position["days_remaining"] <= 7
        assert position["reason"] == record.reason
        assert position["reviewed_by"] is None
        assert position["reviewed_at"] is None

        _force_bg_expiry(test_organisation)
        assert get(test_organisation)["record_status"] == "EXPIRED"

    def test_b8_the_operator_review_stamps_the_record(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The INDEPENDENT review: the operator stamps
        reviewed_by/reviewed_at/review_note (metadata, never a status
        — an ACTIVE record stays usable within its window) with the
        critical REVIEWED audit row naming the reviewer."""
        from apps.core.services import filing_break_glass_service

        _set_knob(test_organisation, enabled=True)
        record = _create_bg(test_organisation, test_user)
        operator = AppUser.objects.create(
            id=uuid.uuid4(),
            email="p241-operator@example.com",
            full_name="P241 Operator",
            is_active=True,
        )
        reviewed = filing_break_glass_service.review_break_glass(
            record.id, operator=operator, note="Legitimate sole-director emergency"
        )
        assert reviewed.status == "ACTIVE", "the review never mutates the grant"
        assert reviewed.reviewed_by_id == operator.id
        assert reviewed.reviewed_at is not None
        assert "Legitimate" in str(reviewed.review_note)
        row = AuditEventLog.objects.filter(
            action="FILING_BREAK_GLASS_REVIEWED",
            entity_table="filing_break_glass",
        ).first()
        assert row is not None, "the REVIEWED row lands (critical, the P126 doctrine)"
        assert str(operator.id) in str((row.new_data or {}).get("reviewed_by"))

        # a REVOKED record is never reviewable — terminal
        revoked = filing_break_glass_service.revoke_break_glass(
            record.id, operator=operator, reason="post-hoc"
        )
        assert revoked.status == "REVOKED"
        with pytest.raises(ValidationError) as raised:
            filing_break_glass_service.review_break_glass(
                record.id, operator=operator, note="late"
            )
        assert raised.value.code == "break_glass_not_reviewable"

    def test_b9_the_operator_revoke_kills_the_grant(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The accountability channel: ACTIVE → REVOKED (the grant
        dies going forward) with the critical REVOKED audit row; the
        terminal states never move."""
        from apps.core.services import filing_break_glass_service

        _set_knob(test_organisation, enabled=True)
        record = _create_bg(test_organisation, test_user)
        operator = AppUser.objects.create(
            id=uuid.uuid4(),
            email="p241-revoke-op@example.com",
            full_name="P241 Revoke Operator",
            is_active=True,
        )
        revoked = filing_break_glass_service.revoke_break_glass(
            record.id, operator=operator, reason="review found misuse"
        )
        assert revoked.status == "REVOKED"
        assert revoked.revoked_at is not None
        row = AuditEventLog.objects.filter(
            action="FILING_BREAK_GLASS_REVOKED",
            entity_table="filing_break_glass",
        ).first()
        assert row is not None, "the REVOKED row lands (critical, the P126 doctrine)"
        # a second revoke is the typed refusal — terminal states never move
        with pytest.raises(ValidationError) as raised:
            filing_break_glass_service.revoke_break_glass(
                record.id, operator=operator, reason="again"
            )
        assert raised.value.code == "break_glass_not_revocable"


# ---------------------------------------------------------------------------
# Leg C — the filing-gate carve-out (the sole-filer shape alone)
# ---------------------------------------------------------------------------


class TestTheFilingSeamP241:
    def test_c1_the_sole_filer_refusal_names_the_break_glass_seam(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Without a record the strict-knob sole-filer refusal stands
        — and its copy now names the break-glass seam (the per-incident
        remedy beside the standing knob-off escape)."""
        _set_knob(test_organisation, enabled=True)
        ret = _reviewed_return(test_organisation, reviewer_id=test_user.id)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert raised.value.code == "reviewer_filer_same"
        assert BG_URL in str(raised.value), (
            "the refusal names the break-glass seam"
        )
        ret.refresh_from_db()
        assert ret.status == "REVIEWED", "the FILED mutation never lands"

    def test_c2_the_active_record_lets_the_sole_filer_file(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The carve-out: knob ON, reviewer==filer, the sole-filer
        census, an ACTIVE record — the filing PROCEEDS and emits the
        critical FILING_BREAK_GLASS_USED row naming the record (the
        accountability evidence the reports demand)."""
        _set_knob(test_organisation, enabled=True)
        record = _create_bg(test_organisation, test_user)
        ret = _reviewed_return(test_organisation, reviewer_id=test_user.id)
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"
        row = AuditEventLog.objects.filter(
            action="FILING_BREAK_GLASS_USED",
            entity_table="filing_break_glass",
        ).first()
        assert row is not None, "the USED row lands on the filing (critical, the P126 doctrine)"
        used_payload = row.new_data or {}
        assert str(record.id) in str(
            used_payload.get("record_id") or row.entity_id
        )
        assert str(filed.id) in str(used_payload.get("return_id"))

    def test_c3_the_expired_record_never_opens_the_gate(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """EXPIRING means expiring: a record past its window flips at
        the gate (the lazy sweep) and the refusal returns."""
        _set_knob(test_organisation, enabled=True)
        _create_bg(test_organisation, test_user)
        _force_bg_expiry(test_organisation)
        ret = _reviewed_return(test_organisation, reviewer_id=test_user.id)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert raised.value.code == "reviewer_filer_same"

    def test_c4_the_revoked_record_never_opens_the_gate(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The operator's cancellation is immediate: a REVOKED record
        is terminal evidence, never a grant."""
        from apps.core.services import filing_break_glass_service

        _set_knob(test_organisation, enabled=True)
        record = _create_bg(test_organisation, test_user)
        operator = AppUser.objects.create(
            id=uuid.uuid4(),
            email="p241-c4-op@example.com",
            full_name="P241 C4 Operator",
            is_active=True,
        )
        filing_break_glass_service.revoke_break_glass(
            record.id, operator=operator, reason="immediate cancellation"
        )
        ret = _reviewed_return(test_organisation, reviewer_id=test_user.id)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert raised.value.code == "reviewer_filer_same"

    def test_c5_the_two_member_org_refuses_regardless_of_a_record(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The census is re-read AT FILING TIME: a record created as
        the sole filer never survives a second filing-capable member
        joining — the strict knob's two-person remedy stands."""
        _set_knob(test_organisation, enabled=True)
        _create_bg(test_organisation, test_user)
        _filer_member(test_organisation, "p241-c5@example.com")
        ret = _reviewed_return(test_organisation, reviewer_id=test_user.id)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert raised.value.code == "reviewer_filer_same"

    def test_c6_the_count_gate_stays_armed_without_the_knob(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The P154 floor (the honest control): knob OFF, a second
        filing-capable member, reviewer==filer — the count-based
        refusal fires exactly as before; no break-glass record is
        involved (creation is refused with the knob off)."""
        _filer_member(test_organisation, "p241-c6@example.com")
        ret = _reviewed_return(test_organisation, reviewer_id=test_user.id)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert raised.value.code == "reviewer_filer_same"
        with pytest.raises(ValidationError) as create_raised:
            _create_bg(test_organisation, test_user)
        assert create_raised.value.code == "break_glass_not_required"


# ---------------------------------------------------------------------------
# Leg C — the payment-seam MFA answer (the register's own question)
# ---------------------------------------------------------------------------


class TestThePaymentSeamP241:
    def test_c7_the_strict_flag_refuses_a_factorless_privileged_payer(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The ADR's payment-seam answer: under ``REQUIRE_FILING_MFA``
        the privileged factor-less Owner (inside the enrolment grace —
        the P150 posture) is refused at the pay seam with the TYPED
        ``payment_mfa_required`` — money evidence waits for the factor
        exactly like the return itself."""
        row = _base_return(
            test_organisation, status="COMPUTED", computed_at=dj_tz.now()
        )
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=row.id,
            filed_by_id=test_user.id,
        )
        with (
            override_settings(REQUIRE_FILING_MFA=True),
            pytest.raises(ValidationError) as raised,
        ):
            GSTReturnService.pay_return(
                org_id=test_organisation.id,
                return_id=filed.id,
                actor_id=test_user.id,
                payment_date=dj_tz.localdate(),
                payment_amount=Decimal("90.00"),
                payment_reference="IRAS-241-C7",
            )
        assert raised.value.code == "payment_mfa_required"
        assert "/api/v1/auth/mfa/" in str(raised.value)
        filed.refresh_from_db()
        assert filed.paid_at is None, "the payment evidence never lands"

    def test_c8_the_strict_flag_refuses_a_factorless_privileged_allocator(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The second payment seam: the allocation ledger refuses the
        factor-less privileged actor identically (the ``gst_payment``
        family shares the strict flag)."""
        row = _base_return(
            test_organisation, status="COMPUTED", computed_at=dj_tz.now()
        )
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=row.id,
            filed_by_id=test_user.id,
        )
        with (
            override_settings(REQUIRE_FILING_MFA=True),
            pytest.raises(ValidationError) as raised,
        ):
            GSTReturnService.record_allocation(
                org_id=test_organisation.id,
                return_id=filed.id,
                actor_id=test_user.id,
                allocation_type="PAYMENT",
                amount=Decimal("90.00"),
                payment_date=dj_tz.localdate(),
                payment_reference="IRAS-241-C8",
                idempotency_key="p241-c8",
            )
        assert raised.value.code == "payment_mfa_required"

    def test_c9_the_dev_default_keeps_the_grandfathered_payment(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The honest control: the testing default (the flag OFF — the
        base profile's own value) — the privileged factor-less Owner
        inside the grace still records the payment (the P150
        grandfather doctrine the e2e journeys ride)."""
        from django.conf import settings as dj_settings

        assert dj_settings.REQUIRE_FILING_MFA is False
        row = _base_return(
            test_organisation, status="COMPUTED", computed_at=dj_tz.now()
        )
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=row.id,
            filed_by_id=test_user.id,
        )
        paid = GSTReturnService.pay_return(
            org_id=test_organisation.id,
            return_id=filed.id,
            actor_id=test_user.id,
            payment_date=dj_tz.localdate(),
            payment_amount=Decimal("90.00"),
            payment_reference="IRAS-241-C9",
        )
        assert paid.paid_at is not None

    def test_c10_the_filing_seam_keeps_its_own_code(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The P237 floor: the strict flag's FILING refusal stays
        ``filing_mfa_required`` — the codes never blur between the
        statutory act and its settlement."""
        row = _base_return(
            test_organisation, status="COMPUTED", computed_at=dj_tz.now()
        )
        with (
            override_settings(REQUIRE_FILING_MFA=True),
            pytest.raises(ValidationError) as raised,
        ):
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=row.id,
                filed_by_id=test_user.id,
            )
        assert raised.value.code == "filing_mfa_required"


# ---------------------------------------------------------------------------
# Leg C — the API pair (the member surface)
# ---------------------------------------------------------------------------


class TestTheApiP241:
    def test_c11_the_member_reads_the_position(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """GET /api/v1/{org_id}/filing-break-glass/ — the member-open
        read (the P210 read doctrine): NONE, then ACTIVE after the
        create (the org's members SEE the emergency posture)."""
        from apps.core.services import filing_break_glass_service

        response = _client(test_user).get(
            f"/api/v1/{test_organisation.id}/{BG_URL}"
        )
        assert response.status_code == status.HTTP_200_OK, response.content
        envelope = response.json()["filing_break_glass"]
        assert envelope["record_status"] == "NONE"
        assert envelope["window_days"] == 7

        _set_knob(test_organisation, enabled=True)
        record = filing_break_glass_service.create_break_glass(
            org=test_organisation, user=test_user, reason="API probe reason"
        )
        response = _client(test_user).get(
            f"/api/v1/{test_organisation.id}/{BG_URL}"
        )
        envelope = response.json()["filing_break_glass"]
        assert envelope["record_status"] == "ACTIVE"
        assert envelope["record_id"] == str(record.id)
        assert envelope["reason"] == "API probe reason"

        # the stale-record GET (the P144 read-only doctrine's own
        # acceptance): the read-only transaction carries NO write —
        # the computed EXPIRED state answers 200, never the latent
        # 500 of a materialising UPDATE inside a GET.
        _force_bg_expiry(test_organisation)
        response = _client(test_user).get(
            f"/api/v1/{test_organisation.id}/{BG_URL}"
        )
        assert response.status_code == status.HTTP_200_OK, response.content
        envelope = response.json()["filing_break_glass"]
        assert envelope["record_status"] == "EXPIRED"
        record.refresh_from_db()
        assert record.status == "ACTIVE", "the GET wrote nothing (P144)"

    def test_c12_the_non_member_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """IsOrgMember: a stranger reads nothing of this org's
        break-glass posture (the tenant boundary)."""
        stranger = AppUser.objects.create(
            id=uuid.uuid4(),
            email=f"p241stranger_{uuid.uuid4().hex[:8]}@example.com",
            full_name="P241 Stranger",
            is_active=True,
        )
        response = _client(stranger).get(
            f"/api/v1/{test_organisation.id}/{BG_URL}"
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_c13_the_unauthenticated_floor_is_the_typed_401(self) -> None:
        """The typed not_authenticated envelope on both verbs (the
        P237/P240 API floor convention)."""
        client = APIClient()
        fake_org = uuid.uuid4()
        response = client.get(f"/api/v1/{fake_org}/{BG_URL}")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.json()["error"]["code"] == "not_authenticated"
        response = client.post(
            f"/api/v1/{fake_org}/{BG_URL}", {"reason": "x"}, format="json"
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.json()["error"]["code"] == "not_authenticated"

    def test_c14_the_owner_creates_the_record_over_the_api(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """POST /api/v1/{org_id}/filing-break-glass/ — CanFileGST +
        the fresh filing-scoped step-up window (the grandfather
        doctrine passes the factor-less Owner inside the grace): the
        201 envelope carries the ACTIVE record."""
        _set_knob(test_organisation, enabled=True)
        response = _client(test_user).post(
            f"/api/v1/{test_organisation.id}/{BG_URL}",
            {"reason": "Overseas director emergency, Q4 F5 due"},
            format="json",
        )
        assert response.status_code == status.HTTP_201_CREATED, response.content
        envelope = response.json()["filing_break_glass"]
        assert envelope["record_status"] == "ACTIVE"
        assert envelope["days_remaining"] is not None

    def test_c15_the_member_without_filing_rights_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The write family's typed floor: a member WITHOUT
        ``can_file_gst`` never creates the emergency record
        (CanFileGST — the filer's own right)."""
        _set_knob(test_organisation, enabled=True)
        viewer = _viewer_member(test_organisation)
        response = _client(viewer).post(
            f"/api/v1/{test_organisation.id}/{BG_URL}",
            {"reason": "not my right"},
            format="json",
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# Leg C — the operator shell (the review/revocation channel)
# ---------------------------------------------------------------------------


class TestTheOperatorCommandP241:
    def test_c16_the_review_dry_run_touches_nothing_then_commits(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The mfa_unlock_totp_device convention: dry-run by default
        (the report names the plan, --commit lands it), the audit row
        rides the commit naming the --as-user operator."""
        from django.core.management import call_command

        _set_knob(test_organisation, enabled=True)
        record = _create_bg(test_organisation, test_user)
        operator = AppUser.objects.create(
            id=uuid.uuid4(),
            email="p241-c16-op@example.com",
            full_name="P241 C16 Operator",
            is_active=True,
        )
        argv = [
            "--review",
            "--record", str(record.id),
            "--note", "Legitimate emergency, verified by phone",
            "--as-user", operator.email,
        ]
        call_command("filing_break_glass_admin", *argv)
        record.refresh_from_db()
        assert record.reviewed_at is None, "the dry-run touches nothing"
        assert AuditEventLog.objects.filter(
            action="FILING_BREAK_GLASS_REVIEWED"
        ).count() == 0
        call_command("filing_break_glass_admin", *(argv + ["--commit"]))
        record.refresh_from_db()
        assert record.reviewed_at is not None
        assert record.reviewed_by_id == operator.id
        assert AuditEventLog.objects.filter(
            action="FILING_BREAK_GLASS_REVIEWED"
        ).count() == 1

    def test_c17_the_revoke_commit_kills_the_grant(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The revocation channel: --revoke --commit flips the live
        grant to REVOKED with the critical audit row."""
        from django.core.management import call_command

        _set_knob(test_organisation, enabled=True)
        record = _create_bg(test_organisation, test_user)
        operator = AppUser.objects.create(
            id=uuid.uuid4(),
            email="p241-c17-op@example.com",
            full_name="P241 C17 Operator",
            is_active=True,
        )
        call_command(
            "filing_break_glass_admin",
            "--revoke",
            "--record", str(record.id),
            "--reason", "review found the emergency overstated",
            "--as-user", operator.email,
            "--commit",
        )
        record.refresh_from_db()
        assert record.status == "REVOKED"
        assert AuditEventLog.objects.filter(
            action="FILING_BREAK_GLASS_REVOKED"
        ).count() == 1

    def test_c18_the_unknown_record_reports_honestly(self) -> None:
        """The honest outcomes: an unknown record id is a nonzero-exit
        CommandError, never a silent no-op."""
        from django.core.management import call_command
        from django.core.management.base import CommandError

        with pytest.raises(CommandError):
            call_command(
                "filing_break_glass_admin",
                "--review",
                "--record", str(uuid.uuid4()),
                "--note", "unknown",
                "--commit",
            )

    def test_c19_exactly_one_action_per_invocation(self) -> None:
        """The shell's own contract: --review and --revoke never fire
        together; an actionless invocation refuses."""
        from django.core.management import call_command
        from django.core.management.base import CommandError

        with pytest.raises(CommandError):
            call_command(
                "filing_break_glass_admin",
                "--review",
                "--revoke",
                "--record", str(uuid.uuid4()),
                "--commit",
            )
        with pytest.raises(CommandError):
            call_command("filing_break_glass_admin", "--commit")


# ---------------------------------------------------------------------------
# The controls — the P237/P208 floors stay green (the gates never weaken)
# ---------------------------------------------------------------------------


class TestTheFloorsStayGreenP241:
    def test_z1_the_p208_strict_mode_never_over_blocks(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The P208 floor (the honest control): knob ON, a DIFFERENT
        filing-capable member files the review — passes; the strict
        mode's legitimate two-person flow is untouched by the
        break-glass wave."""
        second = _filer_member(test_organisation, "p241-z1@example.com")
        _set_knob(test_organisation, enabled=True)
        ret = _reviewed_return(test_organisation, reviewer_id=test_user.id)
        filed = GSTReturnService.file_return(
            org_id=test_organisation.id,
            return_id=ret.id,
            filed_by_id=second.id,
        )
        assert filed.status == "FILED"

    def test_z2_the_p237_strict_flag_keeps_the_filing_bar(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The P237 floor (the honest control): the strict flag's
        filing refusal is NOT weakened by the break-glass wave — the
        sole-filer WITH a break-glass record still cannot file without
        a factor under REQUIRE_FILING_MFA (break-glass substitutes no
        credential)."""
        _set_knob(test_organisation, enabled=True)
        _create_bg(test_organisation, test_user)
        row = _base_return(
            test_organisation, status="COMPUTED", computed_at=dj_tz.now()
        )
        with (
            override_settings(REQUIRE_FILING_MFA=True),
            pytest.raises(ValidationError) as raised,
        ):
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=row.id,
                filed_by_id=test_user.id,
            )
        assert raised.value.code == "filing_mfa_required"

    def test_z3_the_p240_position_read_is_read_only_compliant(self) -> None:
        """The P241 rider's acceptance (the live-probe lesson, the
        P144 read-only doctrine): the P240 position read carried the
        sweeper UNCONDITIONALLY — inside a GET, with a stale claim
        standing, the sweeper's UPDATE statement refuses the
        read-only transaction (the latent 500; it only ever passed
        because no API test carried a stale claim). The compute-only
        doctrine answers the stale claim's position as the effective
        EXPIRED state through the GET, writing nothing."""
        from apps.core.services import organisation_service
        from apps.core.services.uen_claim_service import (
            get_uen_claim_position,
        )

        creator = AppUser.objects.create(
            id=uuid.uuid4(),
            email=f"p241z3_{uuid.uuid4().hex[:8]}@example.com",
            full_name="P241 Z3 Creator",
            is_active=True,
        )
        AppUser.objects.filter(pk=creator.pk).update(
            email_verified_at=dj_tz.now()
        )
        creator.refresh_from_db()
        org = organisation_service.create_organisation(
            user=creator,
            name="P241 Z3 UEN Claim Org",
            uen="T16LL0987K",
        )
        # the clock warp: the org's PENDING claim is moved past its
        # window (the direct DB write the fixture convention uses)
        with connection.cursor() as cur:
            cur.execute(
                "UPDATE core.uen_claim "
                "SET expires_at = NOW() - INTERVAL '1 day' "
                "WHERE org_id = %s AND status = 'PENDING'",
                [str(org.id)],
            )

        # the service read computes the effective expiry, writing nothing
        position = get_uen_claim_position(org)
        assert position["claim_status"] == "EXPIRED"
        assert position["days_remaining"] is None

        # the GET answers 200 — the read-only transaction carries no
        # materialising UPDATE (the pre-P241 latent 500, closed)
        response = _client(creator).get(f"/api/v1/{org.id}/uen-claim/")
        assert response.status_code == status.HTTP_200_OK, response.content
        envelope = response.json()["uen_claim"]
        assert envelope["claim_status"] == "EXPIRED"
        from apps.core.models import UENClaim

        assert (
            UENClaim.objects.filter(org=org, status="PENDING").count() == 1
        ), "the GET wrote nothing (the P144 doctrine)"
