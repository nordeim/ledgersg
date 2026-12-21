"""P240 — the M06-deeper claim-then-verify UEN lifecycle (the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P240.md``).

The pre-fix posture (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08):
the UEN is globally unique before any entity-ownership verification —
a first registrant can squat a legitimate entity's UEN forever, the
deactivated probe org still holds its UEN, and "recovery requires
operator intervention with no auditable product path". P237 landed
the neutral duplicate copy and REGISTERED the lifecycle as its own
rung.

This wave (ADR-P240): the ``core.uen_claim`` rung (v1.2.79 — one
table, three policies: the census moves 43/144 → 44/147), the
claim-then-verify state machine (PENDING is the TIME-LIMITED
reservation, VERIFIED the standing one, EXPIRED/RELEASED/TRANSFERRED
the audited releases), the lazy expiry sweeper (the SECURITY DEFINER
cross-boundary release — the reservation IS the org row's ``uen``,
so the UNIQUE and the neutral gate keep protecting by construction),
the operator verify/transfer/release path (the mfa_unlock_totp_device
convention: the operator shell IS the recovery channel, dry-run by
default, audited), the release-on-deactivation (LSG11-M04's own line),
and the LEGACY bridge (a pre-rung org's holding stands, disclosed,
never re-released by the sweeper — the P239 legacy-stamp doctrine).
"""

from __future__ import annotations

import uuid
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from django.db import connection
from django.utils import timezone as dj_tz
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.models import AppUser, Organisation, Role, UserOrganisation

pytestmark = pytest.mark.django_db

NEUTRAL = "verified entity ownership is required"
DISCLOSING = "already exists"

_SCHEMA_FILE = (
    Path(__file__).resolve().parents[2] / "database_schema.sql"
)


def _verified_user() -> AppUser:
    """A claimant the P197 verified-email gate admits (the create path
    refuses an unverified creator — the claim rows ride the same
    gate)."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p240claim_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P240 Claim Probe",
        is_active=True,
    )
    AppUser.objects.filter(pk=user.pk).update(
        email_verified_at=dj_tz.now()
    )
    user.refresh_from_db()
    return user


def _create_with_uen(uen: str, name: str = "P240 Claim Org") -> Organisation:
    """The full service create path with a UEN — the claim lands in the
    same transaction (the seam under test)."""
    from apps.core.services.organisation_service import create_organisation

    return create_organisation(
        user=_verified_user(),
        name=name,
        uen=uen,
    )


def _claim_rows(org: Organisation) -> list[Any]:
    from apps.core.models import UENClaim

    return list(
        UENClaim.objects.filter(org=org).order_by("claimed_at", "id")
    )


def _force_expire(org: Organisation) -> None:
    """The test-only clock warp: the org's live PENDING claim is moved
    past its window (the direct DB write the fixture convention uses —
    the service seam under test is the RELEASE, not the warp)."""
    with connection.cursor() as cur:
        cur.execute(
            "UPDATE core.uen_claim SET expires_at = NOW() - INTERVAL '1 day' "
            "WHERE org_id = %s AND status = 'PENDING'",
            [str(org.id)],
        )


# ---------------------------------------------------------------------------
# Leg A — the rung (v1.2.79): the table, the sweeper, RLS, the census
# ---------------------------------------------------------------------------


class TestTheRungP240:
    def test_a1_the_table_exists_with_the_contract_columns(self) -> None:
        """The lifecycle table: the status CHECK vocabulary, the
        NOT-NULL expiry window, the supersedes chain FK."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT column_name, data_type, is_nullable "
                "FROM information_schema.columns "
                "WHERE table_schema = 'core' AND table_name = 'uen_claim' "
                "ORDER BY ordinal_position"
            )
            rows = cur.fetchall()
        columns = {name: (dtype, nullable) for (name, dtype, nullable) in rows}
        expected = {
            "id": ("uuid", "NO"),
            "org_id": ("uuid", "NO"),
            "uen": ("character varying", "NO"),
            "entity_name": ("character varying", "NO"),
            "status": ("character varying", "NO"),
            "evidence_reference": ("character varying", "YES"),
            "claimed_by": ("uuid", "YES"),
            "verified_by": ("uuid", "YES"),
            "claimed_at": ("timestamp with time zone", "NO"),
            "expires_at": ("timestamp with time zone", "NO"),
            "verified_at": ("timestamp with time zone", "YES"),
            "released_at": ("timestamp with time zone", "YES"),
            "supersedes_claim_id": ("uuid", "YES"),
            "created_at": ("timestamp with time zone", "NO"),
            "updated_at": ("timestamp with time zone", "NO"),
        }
        assert columns == expected, f"the claim table's column contract: {columns}"
        with connection.cursor() as cur:
            cur.execute(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conrelid = 'core.uen_claim'::regclass "
                "AND contype = 'c' ORDER BY conname"
            )
            defs = dict(cur.fetchall())
        joined = " | ".join(defs.values())
        for word in ("PENDING", "VERIFIED", "EXPIRED", "RELEASED", "TRANSFERRED"):
            assert word in joined, f"the status CHECK carries {word}"

    def test_a2_the_rls_posture_three_policies_no_delete(self) -> None:
        """org-scoped SELECT/INSERT/UPDATE policies — NO DELETE (the
        lifecycle rows are immutable evidence, the P239 precedent)."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT cmd FROM pg_policies WHERE schemaname = 'core' "
                "AND tablename = 'uen_claim' ORDER BY cmd"
            )
            cmds = sorted(cmd for (cmd,) in cur.fetchall())
        assert cmds == ["INSERT", "SELECT", "UPDATE"], (
            f"three org-scoped policies, never a DELETE: {cmds}"
        )
        with connection.cursor() as cur:
            cur.execute(
                "SELECT c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'core' AND c.relname = 'uen_claim'"
            )
            rls_on, rls_forced = cur.fetchone()
        assert (bool(rls_on), bool(rls_forced)) == (True, True)

    def test_a3_the_app_role_grant_carries_no_delete(self) -> None:
        """ledgersg_app: SELECT/INSERT/UPDATE — the §15 master grant's
        DELETE is REVOKEd (the P239 lesson)."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT privilege_type FROM information_schema.role_table_grants "
                "WHERE table_schema = 'core' AND table_name = 'uen_claim' "
                "AND grantee = 'ledgersg_app' ORDER BY privilege_type"
            )
            grants = sorted(priv for (priv,) in cur.fetchall())
        assert grants == ["INSERT", "SELECT", "UPDATE"], (
            f"the append-only grant posture: {grants}"
        )

    def test_a4_the_sweeper_exists_and_executes_for_the_app_role(self) -> None:
        """The cross-boundary release: SECURITY DEFINER (the lazy
        release must run under the app-role RLS server too — an
        org-scoped UPDATE on ANOTHER org's claim row would refuse),
        the pinned search_path, EXECUTE granted to ledgersg_app."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT p.prosecdef, pg_get_functiondef(p.oid) "
                "FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace "
                "WHERE n.nspname = 'core' "
                "AND p.proname = 'release_expired_uen_claims'"
            )
            row = cur.fetchone()
        assert row is not None, "core.release_expired_uen_claims() must exist"
        definer, body = row
        assert bool(definer) is True, "the sweeper is SECURITY DEFINER"
        assert "SET search_path" in body, (
            "the M-6a discipline: the definer's search_path is pinned"
        )
        with connection.cursor() as cur:
            cur.execute(
                "SELECT has_function_privilege('ledgersg_app', "
                "'core.release_expired_uen_claims()', 'EXECUTE')"
            )
            assert cur.fetchone()[0] is True, (
                "the app role may call the sweeper (the RLS-server path)"
            )

    def test_a5_the_census_moves_to_44_147(self) -> None:
        """The rung's own arithmetic: one table, three policies — the
        p207 probe re-measured (the second census move of the
        register)."""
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
            # P241 in-step: the census re-pin 44/147 -> 46/151 (the
            # sole-filer break-glass rung's own object move — one
            # table, three policies; the p186 convention).
            f"the v1.2.79 rung moved the census 43/144 → 44/147; the "
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
            f"v1.2.80 rung moves it to 47/154 — got {objects}/{policies}"
        )

    def test_a6_the_audit_vocabulary_carries_the_claim_words(self) -> None:
        """The three lifecycle words ride EVERY action-CHECK site (the
        p222 comma-clean doctrine) and the live constraint."""
        with connection.cursor() as cur:
            cur.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conname = 'chk_event_log_action'"
            )
            defn = str(cur.fetchone()[0])
        for word in (
            "UEN_CLAIM_VERIFIED",
            "UEN_CLAIM_TRANSFERRED",
            "UEN_CLAIM_RELEASED",
        ):
            assert f"'{word}'" in defn, (
                f"the live action vocabulary admits {word}"
            )

    def test_a7_the_emission_whitelist_admits_the_claim(self) -> None:
        """audit.append_event's whitelist gains ('core','uen_claim') —
        the claim row carries org_id on its own row (the live-row
        doctrine)."""
        sql = _SCHEMA_FILE.read_text(encoding="utf-8")
        assert "('core', 'uen_claim')" in sql, (
            "the append_event whitelist admits the claim entity"
        )


# ---------------------------------------------------------------------------
# Leg B — the lifecycle (the claim, the position, the releases)
# ---------------------------------------------------------------------------


class TestTheLifecycleP240:
    def test_b1_the_create_lands_a_pending_claim_in_the_same_transaction(
        self,
    ) -> None:
        """Claim-then-verify: creating an org WITH a UEN claims the
        reservation — PENDING, time-limited (the window rides the
        settings key), the entity name recorded, the claimant
        threaded."""
        from django.conf import settings

        org = _create_with_uen("T16LL0987K", "Claim Then Verify Pte Ltd")
        claims = _claim_rows(org)
        assert len(claims) == 1, "the create lands exactly one claim row"
        claim = claims[0]
        assert claim.status == "PENDING"
        assert claim.uen == "T16LL0987K"
        assert claim.entity_name == "Claim Then Verify Pte Ltd"
        assert claim.claimed_by_id is not None
        assert claim.evidence_reference is None
        window = int(getattr(settings, "UEN_CLAIM_WINDOW_DAYS", 14))
        assert claim.expires_at is not None and claim.claimed_at is not None
        drift = (claim.expires_at - claim.claimed_at) - timedelta(days=window)
        assert abs(drift).total_seconds() < 5, (
            "the expiry is the claimed_at + the configured window "
            f"(the sub-second clock drift tolerance): {drift}"
        )

    def test_b2_the_position_read_pending(self) -> None:
        """The honest state read: the PENDING claim's window is
        disclosed — the claimant sees the clock."""
        from apps.core.services.uen_claim_service import get_uen_claim_position

        org = _create_with_uen("T16LL0987K", "Position Read Pte Ltd")
        position = get_uen_claim_position(org)
        assert position["claim_status"] == "PENDING"
        assert position["uen"] == "T16LL0987K"
        assert position["entity_name"] == "Position Read Pte Ltd"
        days = position["days_remaining"]
        assert isinstance(days, int) and 13 <= days <= 14, (
            f"the window disclosure: {days}"
        )

    def test_b3_the_legacy_bridge_holds(self) -> None:
        """A pre-rung org (uen set, NO claim row) reads LEGACY — the
        holding stands, disclosed; the sweeper NEVER re-releases it
        (it has no claim row to sweep — the P239 legacy-stamp
        doctrine)."""
        from apps.core.services.uen_claim_service import (
            get_uen_claim_position,
            release_expired_claims,
        )

        org = Organisation.objects.create(
            name="Pre-Rung Legacy Org",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
            uen="52879432M",
        )
        position = get_uen_claim_position(org)
        assert position["claim_status"] == "LEGACY"
        assert position["uen"] == "52879432M"
        released = release_expired_claims()
        assert released == 0
        org.refresh_from_db()
        assert org.uen == "52879432M", "the legacy holding is never re-released"

    def test_b4_the_lazy_expiry_releases_the_reservation(self) -> None:
        """Unverified claims EXPIRE: a PENDING claim past its window
        flips to EXPIRED, the org's uen reservation releases (the
        reservation IS the org row's uen), and the position read
        discloses the expiry."""
        from apps.core.services.uen_claim_service import (
            get_uen_claim_position,
            release_expired_claims,
        )

        org = _create_with_uen("S6291144D", "Expiry Probe Pte Ltd")
        _force_expire(org)
        released = release_expired_claims()
        assert released >= 1, "the sweeper releases the expired claim"
        org.refresh_from_db()
        assert org.uen is None, "the reservation released with the expiry"
        position = get_uen_claim_position(org)
        assert position["claim_status"] == "EXPIRED"
        assert position["uen"] is None
        assert position["released_at"] is not None

    def test_b5_the_freed_uen_is_reclaimable(self) -> None:
        """Legitimate recovery WITHOUT database edits: after the
        expiry release, the SAME UEN registers again — the honest
        reservation pool (the acceptance evidence's own line)."""
        org1 = _create_with_uen("S6291144D", "Squatter Pte Ltd")
        _force_expire(org1)
        org2 = _create_with_uen("S6291144D", "Legitimate Entity Pte Ltd")
        assert org2.uen == "S6291144D"
        org1.refresh_from_db()
        assert org1.uen is None

    def test_b6_the_verify_seam_lands_the_standing_reservation(self) -> None:
        """The operator path: PENDING → VERIFIED with the evidence;
        without evidence the typed refusal (the audit's
        'transfers only with evidence and audit')."""
        from apps.core.services.uen_claim_service import verify_uen_claim
        from common.exceptions import ValidationError

        org = _create_with_uen("T16LL0987K", "Verify Probe Pte Ltd")
        claim = _claim_rows(org)[0]
        operator = _verified_user()
        with pytest.raises(ValidationError) as raised:
            verify_uen_claim(claim.id, operator, "  ")
        assert "evidence_required" in str(raised.value) or (
            raised.value.code == "evidence_required"
        )
        verified = verify_uen_claim(
            claim.id, operator, "ACRA-BizFile-2026-114932"
        )
        assert verified.status == "VERIFIED"
        assert verified.evidence_reference == "ACRA-BizFile-2026-114932"
        assert verified.verified_by_id == operator.id
        assert verified.verified_at is not None

    def test_b7_the_verified_holding_never_releases(self) -> None:
        """Verified ownership is the STANDING reservation: the
        sweeper passes it over (no expiry, no release)."""
        from apps.core.services.uen_claim_service import (
            release_expired_claims,
            verify_uen_claim,
        )

        org = _create_with_uen("T16LL0987K", "Standing Pte Ltd")
        claim = _claim_rows(org)[0]
        verify_uen_claim(claim.id, _verified_user(), "ACRA-BizFile-2026-771401")
        with connection.cursor() as cur:
            cur.execute(
                "UPDATE core.uen_claim SET expires_at = NOW() - INTERVAL '1 day' "
                "WHERE org_id = %s",
                [str(org.id)],
            )
        release_expired_claims()
        org.refresh_from_db()
        assert org.uen == "T16LL0987K", "the VERIFIED holding never releases"
        claim.refresh_from_db()
        assert claim.status == "VERIFIED"

    def test_b8_the_transfer_chain_and_release(self) -> None:
        """Audited dispute/transfer: the holding claim → TRANSFERRED
        with its org's reservation released, the target org's claim →
        VERIFIED with the evidence, the supersedes chain linking the
        successor to the predecessor — verified ownership transfers
        ONLY with evidence and audit."""
        from apps.core.services.uen_claim_service import transfer_uen_claim
        from common.exceptions import ValidationError

        holder = _create_with_uen("T16LL0987K", "Mistaken Holder Pte Ltd")
        target = _create_with_uen("", "Legitimate Owner Pte Ltd")
        operator = _verified_user()
        with pytest.raises(ValidationError) as raised:
            transfer_uen_claim(
                "T16LL0987K", target.id, operator, ""
            )
        assert raised.value.code == "evidence_required"
        new_claim = transfer_uen_claim(
            "T16LL0987K",
            target.id,
            operator,
            "ACRA-BizFile-2026-990218",
        )
        holder.refresh_from_db()
        target.refresh_from_db()
        assert holder.uen is None, "the superseded reservation releases"
        assert target.uen == "T16LL0987K", "the verified successor holds it"
        old_claim = _claim_rows(holder)[0]
        assert old_claim.status == "TRANSFERRED"
        assert old_claim.released_at is not None
        assert new_claim.status == "VERIFIED"
        assert new_claim.org_id == target.id
        assert new_claim.supersedes_claim_id == old_claim.id, (
            "the chain: the successor names the claim it supersedes"
        )
        assert new_claim.evidence_reference == "ACRA-BizFile-2026-990218"
        from apps.core.models import AuditEventLog

        assert (
            AuditEventLog.objects.filter(
                action="UEN_CLAIM_TRANSFERRED", entity_table="uen_claim"
            ).count()
            >= 1
        ), "the transfer is audited"

    def test_b9_the_deactivation_releases_the_reservation(self) -> None:
        """LSG11-M04's own line: 'Release the UEN on org deactivation'
        — the deactivated org's live claim RELEASES and its uen
        returns to the pool."""
        from apps.core.services.uen_claim_service import (
            get_uen_claim_position,
            release_on_deactivation,
        )

        org = _create_with_uen("T16LL0987K", "Deactivation Probe Pte Ltd")
        release_on_deactivation(org, actor_id=None)
        org.refresh_from_db()
        assert org.uen is None, "the reservation returned to the pool"
        position = get_uen_claim_position(org)
        assert position["claim_status"] == "RELEASED"
        assert position["released_at"] is not None

    def test_b10_the_patch_reclaim_rides_the_same_seam(self) -> None:
        """A uen CHANGE on the PATCH path: the old claim RELEASES
        (the org relinquished it), the new UEN lands a fresh PENDING
        claim — the re-claim rides the same seam."""
        from apps.core.services.uen_claim_service import sync_claim_on_uen_change

        org = _create_with_uen("T16LL0987K", "Reclaim Pte Ltd")
        old_uen = "T16LL0987K"
        new_uen = "52879432M"
        sync_claim_on_uen_change(org, old_uen, new_uen, actor_id=None)
        claims = _claim_rows(org)
        assert len(claims) == 2, "the relinquish + the re-claim"
        assert claims[0].status == "RELEASED"
        assert claims[0].uen == old_uen
        assert claims[1].status == "PENDING"
        assert claims[1].uen == new_uen

    def test_b11_the_none_position(self) -> None:
        """A UEN-less org with no claims reads NONE — the honest empty
        state."""
        from apps.core.services.uen_claim_service import get_uen_claim_position

        org = Organisation.objects.create(
            name="Uenless Org", entity_type="PRIVATE_LIMITED", base_currency="SGD"
        )
        position = get_uen_claim_position(org)
        assert position["claim_status"] == "NONE"
        assert position["uen"] is None


# ---------------------------------------------------------------------------
# Leg C — the API surface + the operator command
# ---------------------------------------------------------------------------


def _member_of(org: Organisation) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p240api_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P240 API Probe",
        is_active=True,
    )
    role = Role.objects.create(
        org=org, name="Viewer", description="p240 probe", can_view_reports=True
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=dj_tz.now(),
        accepted_at=dj_tz.now(),
    )
    return user


def _client(user: AppUser) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


class TestTheApiP240:
    def test_c1_the_member_reads_the_position(self) -> None:
        """GET /api/v1/{org_id}/uen-claim/ — the member-open read (the
        P210 read doctrine): the envelope carries the honest state."""
        org = _create_with_uen("T16LL0987K", "API Probe Pte Ltd")
        member = _member_of(org)
        response = _client(member).get(f"/api/v1/{org.id}/uen-claim/")
        assert response.status_code == status.HTTP_200_OK, response.content
        envelope = response.json()["uen_claim"]
        assert envelope["claim_status"] == "PENDING"
        assert envelope["uen"] == "T16LL0987K"
        assert envelope["window_days"] == 14

    def test_c2_the_non_member_refuses(self) -> None:
        """IsOrgMember: a member of ANOTHER org reads nothing of this
        org's claim (the tenant boundary)."""
        org = _create_with_uen("T16LL0987K", "Boundary Probe Pte Ltd")
        other = _create_with_uen("52879432M", "Other Org Pte Ltd")
        stranger = _member_of(other)
        response = _client(stranger).get(f"/api/v1/{org.id}/uen-claim/")
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestTheOperatorCommandP240:
    def test_c3_the_verify_dry_run_touches_nothing_then_commits(
        self,
    ) -> None:
        """The mfa_unlock_totp_device convention: dry-run by default
        (the report names the plan, --commit lands it), the audit row
        rides the commit."""
        from django.core.management import call_command

        from apps.core.models import AuditEventLog, UENClaim

        org = _create_with_uen("T16LL0987K", "Command Probe Pte Ltd")
        claim = _claim_rows(org)[0]
        operator = _verified_user()
        argv = [
            "--verify",
            "--claim",
            str(claim.id),
            "--evidence",
            "ACRA-BizFile-2026-330117",
            "--as-user",
            operator.email,
        ]
        call_command("uen_claim_admin", *argv)
        claim.refresh_from_db()
        assert claim.status == "PENDING", "the dry-run touches nothing"
        assert (
            AuditEventLog.objects.filter(action="UEN_CLAIM_VERIFIED").count()
            == 0
        )
        call_command("uen_claim_admin", *(argv + ["--commit"]))
        claim = UENClaim.objects.get(pk=claim.pk)
        assert claim.status == "VERIFIED"
        assert (
            AuditEventLog.objects.filter(
                action="UEN_CLAIM_VERIFIED", entity_table="uen_claim"
            ).count()
            >= 1
        )

    def test_c4_the_unknown_claim_reports_honestly(self) -> None:
        """The honest outcomes: an unknown claim id is a nonzero-exit
        CommandError, never a silent no-op."""
        from django.core.management import call_command
        from django.core.management.base import CommandError

        with pytest.raises(CommandError):
            call_command(
                "uen_claim_admin",
                "--verify",
                "--claim",
                str(uuid.uuid4()),
                "--evidence",
                "ACRA-BizFile-2026-000000",
                "--commit",
            )


# ---------------------------------------------------------------------------
# The controls — the P237 floor stays green (the oracle stays shut)
# ---------------------------------------------------------------------------


class TestTheP237FloorStaysGreenP240:
    def test_z1_a_live_claim_still_refuses_the_neutral_copy(self) -> None:
        """The P237 floor: a UEN held by a LIVE (PENDING, unexpired)
        claim still refuses a duplicate with the SAME neutral copy —
        the existence oracle stays shut, the duplicate protection
        stands."""
        from rest_framework import serializers as drf_serializers

        from apps.core.serializers.organisation import ensure_uen_available

        org = _create_with_uen("T16LL0987K", "Floor Probe Pte Ltd")
        with pytest.raises(drf_serializers.ValidationError) as raised:
            ensure_uen_available(org.uen)
        message = str(raised.value)
        assert DISCLOSING not in message, "the oracle stays shut"
        assert NEUTRAL in message

    def test_z2_a_freed_uen_passes_the_gate(self) -> None:
        """The recovery the audit demanded: the gate consults the
        sweeper FIRST — a freed (expired) reservation no longer
        refuses."""
        from apps.core.serializers.organisation import ensure_uen_available

        org = _create_with_uen("S6291144D", "Freed Probe Pte Ltd")
        _force_expire(org)
        ensure_uen_available("S6291144D")  # no ValidationError — the recovery

    def test_z3_a_legacy_holding_still_refuses(self) -> None:
        """The pre-rung protection is unchanged: a LEGACY org's UEN
        still refuses a duplicate (the demo substrate + every existing
        journey rides it)."""
        from rest_framework import serializers as drf_serializers

        from apps.core.serializers.organisation import ensure_uen_available

        org = Organisation.objects.create(
            name="Legacy Floor Org",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
            uen="52879432M",
        )
        with pytest.raises(drf_serializers.ValidationError):
            ensure_uen_available(org.uen)
