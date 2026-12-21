"""P285 Wave D — the archive's field census (report 1's LSG31-C01 /
report 6's C02 — the critical; ``docs/REMEDIATION_PLAN_2026-12-22_P285.md``
§1, §3 decision 4).

The P283/P284 archive was an FK census, never a FIELD census: the
return map carried Boxes 1-8, 18, 20 + the retention pair + notes —
Boxes 9-17, 19, 21, the filing declaration (the filed 21-box
snapshot), the retained-asset declaration, the amendment lineage, the
review/file/pay stamps and the IRAS confirmation never rode the
archive; the coverage child map carried 13 keys (no evidence
quartet, no supersession chain, no components, no checksum); the
allocation map carried 5 keys (no reversal state, no evidence links).

The fix is the P284 doctrine extended to the field grain: the
archive's contract is the MODEL's own concrete field list — a future
field addition FAILS the census until the archive carries it. The
envelope self-describes the contract (``archive_version`` 2: v1
archives stay readable — completeness-unknown, never silently
relabelled complete).
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any

import pytest

from apps.core.models import AppUser, Organisation
from apps.core.models.gst_return import GSTReturn

pytestmark = pytest.mark.django_db


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P285 Census Org {suffix}",
        legal_name=f"P285 Census {suffix} Pte Ltd",
        uen=f"202628{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"B7{suffix[:7]}Y",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _owner(suffix: str) -> AppUser:
    from django.utils import timezone as dj_tz

    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"census_{suffix.lower()}@example.com",
        full_name=f"P285 Census {suffix}",
        is_active=True,
        email_verified_at=dj_tz.now(),
    )


def _rich_return(org: Organisation, user: AppUser) -> GSTReturn:
    """A FILED, amended-once return with EVERY statutory field the
    model carries populated — the census walks the keys, but the
    values prove the deep fields actually serialize (never a
    fabricated key over a crashed attribute read)."""
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    original = GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2019, 1, 1),
        period_end=date(2019, 1, 31),
        filing_due_date=date(2019, 2, 28),
        status="FILED",
        box1_std_rated_supplies="10000.0000",
        box2_zero_rated_supplies="500.0000",
        box3_exempt_supplies="300.0000",
        box4_total_supplies="10800.0000",
        box5_total_taxable_purchases="4000.0000",
        box6_output_tax="900.0000",
        box7_input_tax_claimable="300.0000",
        box8_net_gst="600.0000",
        box9_imports_under_schemes="1000.0000",
        box10_tourist_refund="50.0000",
        box11_bad_debt_relief="70.0000",
        box12_pre_reg_input_tax="20.0000",
        box13_total_revenue="12000.0000",
        box14_reverse_charge_supplies="400.0000",
        box15_electronic_marketplace="0E0",
        box16_lvg_marketplace="0.0000",
        box17_lvg_own_supply="0.0000",
        box18_net_gst_copy="600.0000",
        box19_deferred_import_gst="10.0000",
        box20_total_tax="610.0000",
        box21_imports_under_scheme="0.0000",
        filing_declaration={
            "boxes": {"box1": "10000.0000"},
            "sha256": "deadbeef" * 8,
            "override_evidence": "operator note",
        },
        retained_asset_declaration={
            "assets": [{"description": "going concern"}],
        },
        residual_input_tax="15.0000",
        apportionment_rate=90,
        apportioned_input_tax="270.0000",
        legacy_fallback_rows=0,
        box13_document_basis="11800.0000",
        box13_gl_variance="0.0000",
        box13_out_of_scope="0.0000",
        de_minimis_satisfied=True,
        exempt_reg33_supplies="200.0000",
        exempt_incidental_supplies="100.0000",
        reg35_test_satisfied=True,
        computed_at=dj_tz.now(),
        reviewed_at=dj_tz.now(),
        reviewed_by=user,
        filed_at=dj_tz.now(),
        filed_by=user,
        paid_at=dj_tz.now(),
        payment_amount="600.0000",
        payment_reference="PAY-285-CENSUS",
        iras_confirmation="IRAS-ACK-285",
        notes="the census return",
        revision_no=2,
        requested_at=dj_tz.now() + timedelta(days=1),
    )
    # the amendment lineage: an AMENDED successor pointing back
    amended = GSTReturn.objects.create(
        org=org,
        source_return=original,
        return_type="F5",
        period_start=date(2019, 2, 1),
        period_end=date(2019, 2, 28),
        filing_due_date=date(2019, 3, 31),
        status="AMENDED",
        box1_std_rated_supplies="11000.0000",
        box4_total_supplies="11000.0000",
        box6_output_tax="990.0000",
        box8_net_gst="990.0000",
        box18_net_gst_copy="990.0000",
        box20_total_tax="990.0000",
        revision_no=1,
    )
    _ = amended
    return original


def _concrete_fields(model: Any) -> list[str]:
    """The model's own concrete field list — the census's basis (the
    P284 FK-census doctrine extended to the field grain)."""
    return sorted(f.name for f in model._meta.concrete_fields)


class TestTheFieldCensusP285:
    def test_d1_the_return_map_carries_every_concrete_field(self) -> None:
        """D1: the return's own evidence — every statutory field the
        MODEL carries rides the archive. The census is structural
        (a future field addition FAILS until the archive carries it);
        the value spot-checks prove the deep fields serialize."""
        from apps.core.services import retention_service

        org = _make_org("D1")
        user = _owner("D1")
        ret = _rich_return(org, user)

        doc = retention_service.archive_return(ret, as_user=user)
        body = doc["return"]

        from apps.core.models.gst_return import GSTReturn

        missing = [
            name for name in _concrete_fields(GSTReturn) if name not in body
        ]
        assert not missing, (
            f"P285 D1 RED: the return map omits the model's own fields "
            f"{missing} — the archive is not a complete export"
        )
        # the deep spot-checks (the fields the audit named)
        for box in ("box9_imports_under_schemes", "box10_tourist_refund",
                    "box11_bad_debt_relief", "box12_pre_reg_input_tax",
                    "box13_total_revenue", "box14_reverse_charge_supplies",
                    "box15_electronic_marketplace", "box16_lvg_marketplace",
                    "box17_lvg_own_supply", "box19_deferred_import_gst",
                    "box21_imports_under_scheme"):
            assert body[box] is not None, f"{box} must serialize its value"
        assert body["filing_declaration"]["sha256"] == "deadbeef" * 8
        assert body["retained_asset_declaration"]["assets"]
        assert body["filed_by"] == str(user.id)
        assert body["reviewed_by"] == str(user.id)
        assert body["iras_confirmation"] == "IRAS-ACK-285"
        assert body["paid_at"] is not None
        assert body["payment_reference"] == "PAY-285-CENSUS"
        assert body["source_return"] is None  # the original has no parent

    def test_d2_the_coverage_map_carries_every_concrete_field(self) -> None:
        """D2: the coverage children's evidence — the operator can
        reconstruct WHICH documents carried WHICH evidence: the
        evidence quartet, the supersession chain, the components, the
        exclusion reason, the counterparty UEN."""
        from datetime import timedelta

        from django.utils import timezone as dj_tz

        from apps.core.services import retention_service
        from apps.peppol.models import InvoiceNowCoverageDocument

        org = _make_org("D2")
        user = _owner("D2")
        ret = _rich_return(org, user)

        InvoiceNowCoverageDocument.objects.create(
            org=org,
            gst_return=ret,
            direction="OUTWARD",
            channel="PEPPOL",
            document_type="INVOICE",
            document_ref="CENSUS-D2-001",
            document_date=date(2019, 1, 10),
            counterparty_name="Census Counterparty",
            counterparty_uen="201912345D",
            component_sr_net="80.0000",
            component_sr_gst="7.2000",
            supply_type="STANDARD_RATED",
            net_amount="80.0000",
            gst_amount="7.2000",
            deadline=date(2019, 2, 28),
            submitted_at=dj_tz.now(),
            evidence_ref="IRAS-D2-001",
            is_manual=True,
            declaration_status="ACTIVE",
            content_checksum="cafebabe12345678",
            build_version="1.2.97",
            created_by=user,
        )
        dead = InvoiceNowCoverageDocument.objects.create(
            org=org,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="CENSUS-D2-002",
            document_date=date(2019, 1, 11),
            counterparty_name="Census Dead Chain",
            supply_type="STANDARD_RATED",
            net_amount="50.0000",
            gst_amount="4.5000",
            deadline=date(2019, 2, 28),
            is_manual=True,
            declaration_status="SUPERSEDED",
            supersession_reason="the census correction",
            superseded_at=dj_tz.now() - timedelta(days=1),
            superseded_by=user,
        )
        _ = dead

        doc = retention_service.archive_return(ret, as_user=user)
        rows = {
            row["document_ref"]: row
            for row in doc["coverage_documents"]
        }
        assert set(rows) == {"CENSUS-D2-001", "CENSUS-D2-002"}

        missing = [
            name
            for name in _concrete_fields(InvoiceNowCoverageDocument)
            if name not in rows["CENSUS-D2-001"]
        ]
        assert not missing, (
            f"P285 D2 RED: the coverage map omits the model's own fields "
            f"{missing} — the evidence quartet is invisible to the archive"
        )
        live_row = rows["CENSUS-D2-001"]
        assert live_row["evidence_ref"] == "IRAS-D2-001"
        assert live_row["submitted_at"] is not None
        assert live_row["counterparty_uen"] == "201912345D"
        assert live_row["created_by"] == str(user.id)
        assert live_row["components"]["sr_net"] == "80.0000"
        dead_row = rows["CENSUS-D2-002"]
        assert dead_row["declaration_status"] == "SUPERSEDED"
        assert dead_row["superseded_by"] == str(user.id)

    def test_d3_the_allocation_map_carries_every_concrete_field(self) -> None:
        """D3: the allocation children's evidence — the reversal
        state, the evidence links (the request hash, the linked
        payment), the status."""
        from apps.core.models.settlement_allocation import (
            GSTSettlementAllocation,
        )
        from apps.core.services import retention_service

        org = _make_org("D3")
        user = _owner("D3")
        ret = _rich_return(org, user)

        first = GSTSettlementAllocation.objects.create(
            org=org,
            gst_return=ret,
            idempotency_key="CENSUS-D3-001",
            allocation_type="PAYMENT",
            amount="600.0000",
            payment_date=date(2019, 3, 1),
            payment_reference="PAY-D3-001",
            status="POSTED",
        )
        GSTSettlementAllocation.objects.create(
            org=org,
            gst_return=ret,
            idempotency_key="CENSUS-D3-002",
            allocation_type="PAYMENT",
            amount="600.0000",
            payment_date=date(2019, 3, 2),
            payment_reference="PAY-D3-002",
            status="REVERSED",
            reverses_allocation=first,
        )

        doc = retention_service.archive_return(ret, as_user=user)
        rows = {
            row["idempotency_key"]: row
            for row in doc["settlement_allocations"]
        }
        assert set(rows) == {"CENSUS-D3-001", "CENSUS-D3-002"}

        missing = [
            name
            for name in _concrete_fields(GSTSettlementAllocation)
            if name not in rows["CENSUS-D3-001"]
        ]
        assert not missing, (
            f"P285 D3 RED: the allocation map omits the model's own "
            f"fields {missing} — the reversal state is invisible"
        )
        assert rows["CENSUS-D3-001"]["status"] == "POSTED"
        reversed_row = rows["CENSUS-D3-002"]
        assert reversed_row["reverses_allocation"] == str(first.id)
        assert reversed_row["status"] == "REVERSED"

    def test_d4_the_envelope_version_bumps_to_2(self) -> None:
        """D4's envelope half: the contract change self-describes —
        ``archive_version`` 2 (v1 archives stay readable:
        completeness-unknown, never silently relabelled complete)."""
        from apps.core.services import retention_service

        org = _make_org("D4")
        user = _owner("D4")
        ret = _rich_return(org, user)
        doc = retention_service.archive_return(ret, as_user=user)
        assert doc["archive_version"] == 2, (
            "P285 D4 RED: the envelope still claims the v1 contract "
            "over an incomplete export"
        )
