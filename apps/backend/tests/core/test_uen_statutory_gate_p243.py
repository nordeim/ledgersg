"""P243 — the ADR-4/5 family (the UEN statutory gate + the sweeper
concurrency): the five 2026-12-18 external audit reports' UEN rows
(``_18_1#M06``, ``_18_2#M06``, ``_18_3#M05``, ``_18_5#M07/M08`` —
``docs/Independent_Code_Review_Audit_Report_2026-12-18_{1,2,3,5}.md``).

The pre-fix posture (validated at source): a ``PENDING`` (unverified,
14-day reservation) UEN claim still populates ``core.organisation.uen``
and NO downstream guard — neither ``file_return`` nor the Peppol
transmission validation — consults the claim state (``return_service``
carries zero ``uen_claim`` references; ``_validate_peppol_requirements``
checks only that a UEN exists). An unverified claimant can reach
statutory workflows through the whole reservation window. The sweeper
``core.release_expired_uen_claims()`` iterates ``status = 'PENDING'``
WITHOUT ``FOR UPDATE SKIP LOCKED`` and its UPDATE lacks the
``AND status = 'PENDING'`` guard — two concurrent sweepers
double-process the same claims.

The fix (ADR-P243 §ADR-4, the P208 four-eyes precedent): the org
policy key ``require_verified_uen_filing`` (default OFF — the demo/
sandbox posture the owner's standing instruction protects; the knob
IS the audits' own "time-bounded, reviewed exception" made explicit).
Knob ON: the filing seam and the Peppol pre-dispatch consult
``get_uen_claim_position`` and refuse the typed
``uen_claim_unverified`` for ``PENDING`` / effectively-``EXPIRED``
claims; ``VERIFIED`` and ``LEGACY`` (the pre-rung bridge) proceed.
The receipt disclosure (knob-independent): the return detail surfaces
the additive ``uen_claim_status`` — the statutory artifact records the
identity's verification state. The sweeper (ADR-5): ``FOR UPDATE
SKIP LOCKED`` + the status guard in the same rung.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from django.db import connection
from django.utils import timezone as dj_tz

from apps.core.models import (
    AppUser,
    GSTReturn,
    Organisation,
    Role,
    UENClaim,
    UserOrganisation,
)
from apps.core.services import uen_claim_service
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"

VERIFIED_UEN_KEY = "require_verified_uen_filing"


def _pending_claim(org: Organisation) -> UENClaim:
    """A live PENDING claim on the org (the create seam's own shape)."""
    return UENClaim.objects.create(
        org=org,
        uen=org.uen or "202612345X",
        entity_name="P243 Reservation Co",
        status="PENDING",
        claimed_by=None,
        expires_at=dj_tz.now() + timedelta(days=14),
    )


def _verified_claim(org: Organisation) -> UENClaim:
    claim = _pending_claim(org)
    claim.status = "VERIFIED"
    claim.evidence_reference = "ACRA search 2026-12-18"
    claim.verified_at = dj_tz.now()
    claim.save(update_fields=["status", "evidence_reference", "verified_at"])
    return claim


def _set_knob(org: Organisation, *, enabled: bool) -> Any:
    from apps.core.services import org_policy_service

    return org_policy_service.set_policy(
        org, VERIFIED_UEN_KEY, {"enabled": enabled}
    )


def _reviewed_return(org: Organisation, reviewer: AppUser) -> GSTReturn:
    ret = GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="COMPUTED",
        computed_at=dj_tz.now(),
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
    return GSTReturnService.review_return(
        org_id=org.id, return_id=ret.id, reviewed_by_id=reviewer.id
    )


def _uen_org(name_suffix: str) -> tuple[Organisation, AppUser]:
    """An org whose uen rides a claim row (the P240 create-seam
    shape) + a filing-capable actor."""
    org = Organisation.objects.create(
        name=f"P243 UEN Org {name_suffix}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
        uen=f"20261{name_suffix[:5]}Z".ljust(9, "Z")[:9],
    )
    user = AppUser.objects.create(
        id=uuid4(), email=f"p243-{name_suffix}@ledgersg.example.sg",
        full_name="P243 UEN Actor", is_active=True,
        email_verified_at=dj_tz.now(),
    )
    # a NON-privileged role (the step-up seam's privileged-actor
    # check would demand a second factor for the seven control flags;
    # the statutory-gate rows are service-level, never the enrolment
    # doctrine's own surface)
    role = Role.objects.create(
        org=org, name="P243 Filer", description="p243",
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True,
        invited_at=dj_tz.now(), accepted_at=dj_tz.now(),
    )
    return org, user


class TestTheStatutoryGateP243:
    def test_d1_the_knob_on_pending_claim_refuses_filing(self) -> None:
        """The headline row: knob ON + a PENDING claim → the filing
        seam refuses the typed ``uen_claim_unverified`` (naming the
        state + the remedy). RED on the unfixed tree (the filing
        lands)."""
        org, actor = _uen_org("d1xxxxx")
        _pending_claim(org)
        _set_knob(org, enabled=True)
        ret = _reviewed_return(org, actor)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id, return_id=ret.id, filed_by_id=actor.id,
                filing_reference="P243-D1-REF",
            )
        assert raised.value.code == "uen_claim_unverified"

    def test_d2_the_verified_claim_files_control(self) -> None:
        """The control: a VERIFIED claim files clean under the
        knob."""
        org, actor = _uen_org("d2xxxxx")
        _verified_claim(org)
        _set_knob(org, enabled=True)
        ret = _reviewed_return(org, actor)
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=ret.id, filed_by_id=actor.id,
            filing_reference="P243-D2-REF",
        )
        assert filed.status == "FILED"

    def test_d3_the_legacy_bridge_control(self) -> None:
        """The control: a LEGACY org (uen set, NO claim row — the
        pre-rung bridge) files clean under the knob — the bridge is
        never gated."""
        org, actor = _uen_org("d3xxxxx")
        assert UENClaim.objects.filter(org=org).count() == 0
        _set_knob(org, enabled=True)
        ret = _reviewed_return(org, actor)
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=ret.id, filed_by_id=actor.id,
            filing_reference="P243-D3-REF",
        )
        assert filed.status == "FILED"

    def test_d5_the_knob_off_control(self) -> None:
        """The control: knob OFF (the default demo/sandbox posture) —
        a PENDING claim files clean; the owner's standing instruction
        (the demo mirror's own orgs live on PENDING claims) holds."""
        org, actor = _uen_org("d5xxxxx")
        _pending_claim(org)
        ret = _reviewed_return(org, actor)
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=ret.id, filed_by_id=actor.id,
            filing_reference="P243-D5-REF",
        )
        assert filed.status == "FILED"

    def test_d7_the_policy_registry_row(self) -> None:
        """The key rides the P157 registry: the description names the
        gate and the set/put pair validates the boolean shape."""
        from apps.core.services import org_policy_service

        assert VERIFIED_UEN_KEY in org_policy_service._POLICY_DESCRIPTIONS
        org, _actor = _uen_org("d7xxxxx")
        stored = _set_knob(org, enabled=True)
        assert stored is not None

    def test_d6_the_receipt_disclosure_row(self) -> None:
        """The universal disclosure: the return detail's serializer
        carries the additive ``uen_claim_status`` (the statutory
        artifact records the identity's verification state,
        knob-independent)."""
        org, _actor = _uen_org("d6xxxxx")
        _pending_claim(org)
        position = uen_claim_service.get_uen_claim_position(org)
        from apps.gst.serializers import GSTReturnDetailSerializer

        ret = _reviewed_return(org, _actor)
        data = GSTReturnDetailSerializer(ret).data
        assert "uen_claim_status" in data, (
            "the return detail must disclose the UEN claim state"
        )
        assert data["uen_claim_status"] == position["claim_status"]


class TestTheSweeperConcurrencyP243:
    def test_d8_the_sweeper_body_carries_the_lock_and_guard(self) -> None:
        """The §ADR-5 rows: the schema file's function body AND the
        live DB's function both carry ``FOR UPDATE SKIP LOCKED`` on
        the candidate SELECT and ``AND status = 'PENDING'`` on the
        UPDATE (two concurrent sweepers can no longer double-process
        one claim). The live two-connection barrier run is the
        registered follow-up (the same limit the audits honestly
        recorded)."""
        schema = SCHEMA_FILE.read_text(encoding="utf-8")
        # the §P243 RE-definition (the LAST occurrence — the §P240
        # rung's original body rides earlier in the file)
        body = schema.rsplit(
            "CREATE OR REPLACE FUNCTION core.release_expired_uen_claims", 1
        )[1]
        body = body.split("$$;", 1)[0]
        assert "FOR UPDATE SKIP LOCKED" in body, (
            "the candidate SELECT must lock-and-skip"
        )
        assert "AND status = 'PENDING'" in body, (
            "the UPDATE must re-guard the status"
        )
        with connection.cursor() as cur:
            cur.execute(
                "SELECT prosrc FROM pg_proc p JOIN pg_namespace n "
                "ON p.pronamespace = n.oid WHERE n.nspname = 'core' "
                "AND p.proname = 'release_expired_uen_claims'"
            )
            live = str(cur.fetchone()[0])
        assert "SKIP LOCKED" in live
        assert "status = 'PENDING'" in live

    def test_d9_the_sequential_idempotence_control(self) -> None:
        """The control: a second sweep releases nothing (the
        sequential contract, unchanged)."""
        org, _actor = _uen_org("d9xxxxx")
        claim = _pending_claim(org)
        claim.expires_at = dj_tz.now() - timedelta(days=1)
        claim.save(update_fields=["expires_at"])
        first = uen_claim_service.release_expired_claims()
        second = uen_claim_service.release_expired_claims()
        assert first >= 1
        assert second == 0
        claim.refresh_from_db()
        assert claim.status == "EXPIRED"
        org.refresh_from_db()
        assert org.uen is None
