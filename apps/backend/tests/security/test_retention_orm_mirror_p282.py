"""P282 Wave A — the ORM RESTRICT mirror (this wave's own re-audit
of the P278–P281 changes; ``docs/REMEDIATION_PLAN_2026-12-21_P282.md``
§1).

The P278 retention rung (v1.2.92) flipped ten FKs ``ON DELETE
CASCADE → ON DELETE RESTRICT`` at the DB level — but the ORM mirror
never landed: ``common/models.py``'s ``TenantModel.org`` still
declares ``on_delete=models.CASCADE`` (and the statutory models'
own return FKs likewise). Django's deletion collector follows the
MODEL's declaration — it deletes the children first, in Python,
then the parent, so the children are already gone when the parent's
DELETE statement runs and the DB RESTRICT never fires on any
Django-driven delete. LSG26-M05's exact scenario (a privileged
hard delete erasing statutory evidence) is alive on the ORM path.

This lane pins the ORM-level guard: the statutory parents refuse
deletion with ``ProtectedError`` while their statutory children
live, at ANY grant level (the owner-role cascade lane LSG26-M05
itself demands), and the non-statutory lifecycle is unchanged.
"""

from __future__ import annotations

from datetime import date

import pytest
from django.db.models.deletion import ProtectedError

from apps.core.models import Contact, InvoiceDocument, Organisation
from apps.core.models.gst_return import GSTReturn
from apps.core.models.retained_asset import RetainedAsset
from apps.core.models.settlement_allocation import (
    GSTSettlementAllocation,
)
from apps.peppol.models import (
    InvoiceNowCoverageDocument,
    PeppolTransmissionLog,
)

pytestmark = pytest.mark.django_db


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P282 Mirror Org {suffix}",
        legal_name=f"P282 Mirror {suffix} Pte Ltd",
        uen=f"202621{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"M9{suffix[:7]}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
    )


def _make_coverage_row(
    org: Organisation, ret: GSTReturn, ref: str
) -> InvoiceNowCoverageDocument:
    return InvoiceNowCoverageDocument.objects.create(
        org=org,
        gst_return=ret,
        direction="OUTWARD",
        channel="NON_PEPPOL",
        document_type="INVOICE",
        document_ref=ref,
        document_date=date(2026, 1, 15),
        counterparty_name="P282 Co",
        supply_type="STANDARD_RATED",
        deadline=date(2026, 1, 31),
    )


class TestTheOrgRefusesTheOrmCascade:
    """The owner-role lane (LSG26-M05's own ask): the ORM delete —
    the path any management shell, test or future cleanup job takes
    — never cascades the statutory evidence."""

    def test_a1_the_org_with_a_coverage_row_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("C01")
        ret = _make_return(org)
        _make_coverage_row(org, ret, "INV-P282-C01")
        with pytest.raises(ProtectedError):
            org.delete()
        # the evidence SURVIVED the attempt
        assert InvoiceNowCoverageDocument.objects.filter(
            document_ref="INV-P282-C01"
        ).exists()

    def test_a2_the_org_with_a_transmission_log_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("T02")
        doc = InvoiceDocument.objects.create(
            org=org,
            document_type="SALES_INVOICE",
            document_number="INV-P282-T02",
            contact=Contact.objects.create(
                org=org, contact_type="CUSTOMER", name="P282 T02 Co"
            ),
            issue_date=date(2026, 1, 15),
            due_date=date(2026, 1, 31),
            currency="SGD",
            exchange_rate="1.000000",
            supply_class="STANDARD",
            total_excl="100.0000",
            gst_total="9.0000",
            total_incl="109.0000",
            amount_paid="0",
            status="SENT",
        )
        PeppolTransmissionLog.objects.create(
            org=org,
            document_id=doc.id,
            status="DELIVERED",
        )
        with pytest.raises(ProtectedError):
            org.delete()
        assert PeppolTransmissionLog.objects.filter(org=org).exists()

    def test_a3_the_org_with_a_settlement_allocation_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("A03")
        ret = _make_return(org)
        GSTSettlementAllocation.objects.create(
            org=org,
            gst_return=ret,
            idempotency_key="p282-mirror-A03",
            allocation_type="PAYMENT",
            amount="900.0000",
            payment_date=date(2026, 2, 15),
            payment_reference="GIRO-P282",
        )
        with pytest.raises(ProtectedError):
            org.delete()
        assert GSTSettlementAllocation.objects.filter(org=org).exists()

    def test_a4_the_org_with_a_retained_asset_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("R04")
        ret = _make_return(org)
        RetainedAsset.objects.create(
            org=org,
            return_obj=ret,
            description="P282 probe",
            open_market_value="100.00",
            input_tax_claimed=False,
            going_concern_transfer=False,
            acquired_as_going_concern=False,
            source_document_ref="INV-P282-RA",
        )
        with pytest.raises(ProtectedError):
            org.delete()
        assert RetainedAsset.objects.filter(org=org).exists()


class TestTheReturnRefusesTheOrmCascade:
    """The return's own deletion (the ledger family's parent) is
    refused while its statutory children live."""

    def test_a5_the_return_with_a_coverage_row_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("V05")
        ret = _make_return(org)
        _make_coverage_row(org, ret, "INV-P282-V05")
        with pytest.raises(ProtectedError):
            ret.delete()
        assert InvoiceNowCoverageDocument.objects.filter(
            document_ref="INV-P282-V05"
        ).exists()

    def test_a6_the_return_with_an_allocation_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("L06")
        ret = _make_return(org)
        GSTSettlementAllocation.objects.create(
            org=org,
            gst_return=ret,
            idempotency_key="p282-mirror-L06",
            allocation_type="PAYMENT",
            amount="100.0000",
            payment_date=date(2026, 2, 15),
            payment_reference="GIRO-P282",
        )
        with pytest.raises(ProtectedError):
            ret.delete()
        assert GSTSettlementAllocation.objects.filter(org=org).exists()

    def test_a7_the_return_with_a_retained_asset_refuses_deletion(
        self,
    ) -> None:
        org = _make_org("S07")
        ret = _make_return(org)
        RetainedAsset.objects.create(
            org=org,
            return_obj=ret,
            description="P282 probe S07",
            open_market_value="10.00",
            input_tax_claimed=False,
            going_concern_transfer=False,
            acquired_as_going_concern=False,
            source_document_ref="INV-P282-S07",
        )
        with pytest.raises(ProtectedError):
            ret.delete()
        assert RetainedAsset.objects.filter(org=org).exists()


class TestTheHonestNegatives:
    """The guard only bites when statutory records exist — the
    non-statutory lifecycle (the org's own data following the org)
    is unchanged."""

    def test_a8_the_contact_still_cascades(self) -> None:
        org = _make_org("N08")
        Contact.objects.create(
            org=org,
            contact_type="CUSTOMER",
            name="P282 Non-statutory Co",
        )
        org.delete()  # no statutory children: the cascade holds
        assert not Contact.objects.filter(
            name="P282 Non-statutory Co"
        ).exists()

    def test_a9_the_statutory_clean_org_deletes_clean(self) -> None:
        org = _make_org("K09")
        org.delete()
        assert not Organisation.objects.filter(id=org.id).exists()

    def test_a10_the_childless_return_deletes_clean(self) -> None:
        """The PROTECT mirror is the live-children guard, never a
        blanket refusal — a childless return is deletable (the
        statutory floor is Wave B's own layer)."""
        org = _make_org("E10")
        ret = _make_return(org)
        ret.delete()
        assert not GSTReturn.objects.filter(id=ret.id).exists()
