"""P201 (audits 2026-12-12_4 N-1 / _5 R5-H1 / _7 R5-H1) — the IGDS
file-seam gate: a NON-IGDS organisation's FILED receipt never carries
the IGDS section's 18/20 pair.

The audits' measured truth: the compute seams gate the pair on
``igds_approved`` (compute-initial and the P193 residual-apportionment
restore), but ``file_return`` re-derives ``box18 = box8`` and
``box20 = 18 + 19`` UNCONDITIONALLY (return_service L1495-1498) — the
general filer's zeroed pair is re-leaked at the statutory boundary,
and the immutable FILED receipt (the declaration's ``boxes``) bakes
the IGDS section into a fifteen-box return. The R5 shape: a non-IGDS
org with Box 8 = S$58.50 files and its receipt shows Box 18 = S$58.50
while the payload says ``igds_section=not_applicable``.

The fix: ONE shared ``_derive_igds_boxes`` helper — the
``igds_approved`` read, the identity arm for IGDS, the zero arm for
the general filer — threaded through compute-initial, compute-final
AND ``file_return``; the P99/A11 escape hatch stays honest — a non-IGDS
org's REVIEWED ``box19`` override (the MES-deferred import GST capture)
flows through the identity arm, the only DB-legal shape for a filed
box19 (chk_box18_net/chk_box20_total accept the identity or the
all-zero blank; the zero arm requires 19 = 0), while the NO-override
shape zeroes the pair exactly as the compute gates do.
"""

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn, Organisation, Role, UserOrganisation
from apps.gst.services.return_service import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _book(
    *, igds: bool = False, email_domain: str = "p201.test", box19: str = "0"
) -> tuple[AppUser, Organisation, GSTReturn]:
    """A factor-less privileged owner (the standing P150 grandfather) +
    an org + a COMPUTED F5 whose IGDS pair carries the COMPUTE-GATE
    shape (zero for the general filer, the identity for IGDS)."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"filer@{email_domain}",
        full_name="P201 Filer",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
    )
    user.set_password("testpassword123")
    user.save()
    org = Organisation.objects.create(
        name=f"IGDS Seam Org {email_domain}",
        uen=f"UEN{uuid.uuid4().hex[:8]}",
        # chk_igds_requires_gst + chk_gst_consistency: IGDS rides a GST
        # registration, and a registration carries its number + date
        gst_registered=igds,
        gst_reg_number="M12345678K" if igds else "",
        gst_reg_date=date(2024, 1, 1) if igds else date(2024, 1, 1),
        igds_approved=igds,
        # P221 in-step: an approved org is born WITH its evidence
        # (chk_igds_evidence — the A3-M05 finding itself)
        **(
            {
                "igds_approval_reference": "IGDS-P201-0001",
                "igds_approval_date": date(2026, 1, 1),
            }
            if igds
            else {}
        ),
    )
    role = Role.objects.create(
        org=org,
        name="Owner",
        can_manage_org=True,
        can_file_gst=True,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    box8 = Decimal("900.0000")
    gst_return = GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="COMPUTED",
        # a computed position with a NON-ZERO Box 8 — the leak's fuel
        box1_std_rated_supplies="10000.0000",
        box6_output_tax="900.0000",
        box8_net_gst=box8,
        box4_total_supplies="10000.0000",
        # the compute-gate shape: the pair the compute seam wrote
        box18_net_gst_copy=box8 if igds else Decimal("0"),
        box19_deferred_import_gst=box19,
        box20_total_tax=(box8 + Decimal(box19)) if igds else Decimal("0"),
        computed_at=timezone.now(),
    )
    return user, org, gst_return


class TestIgesFileSeamP201:
    def test_non_igds_file_seam_leaves_18_20_zero(self) -> None:
        """RED for R5-H1: the general filer's FILED receipt keeps the
        IGDS section blank — the declaration's as-filed boxes and the
        row itself both carry zero (the pre-fix seam re-leaks
        18 = Box 8 at the statutory boundary)."""
        user, org, gst_return = _book(igds=False)
        assert org.igds_approved is False
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P201-A",
        )
        filed.refresh_from_db()
        assert filed.box8_net_gst == Decimal("900.0000")
        assert filed.box18_net_gst_copy == Decimal("0"), (
            "the file seam re-derived 18 = Box 8 for a NON-IGDS org — the "
            "audits' live shape: the general filer's fifteen-box form "
            "carries no IGDS section (report _5 R5-H1)"
        )
        assert filed.box20_total_tax == Decimal("0")
        d = filed.filing_declaration
        assert d is not None, "the declaration exists"
        assert d["boxes"]["box18_net_gst_copy"] == "0.0000", (
            "the immutable receipt leaked the IGDS pair into the "
            "as-filed declaration"
        )
        assert d["boxes"]["box20_total_tax"] == "0.0000"

    def test_igds_file_seam_keeps_the_derived_pair(self) -> None:
        """The standing IGDS identity re-pinned at the file seam: an
        IGDS org's 18 = Box 8 and 20 = 18 + 19 (the fix must not
        over-zero the approved filer's section)."""
        user, org, gst_return = _book(igds=True, box19="50.0000")
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P201-B",
        )
        filed.refresh_from_db()
        assert filed.box18_net_gst_copy == Decimal("900.0000")
        assert filed.box20_total_tax == Decimal("950.0000")

    def test_non_igds_box19_override_is_refused_p206(self) -> None:
        """P206 (R1-F-01 / R2-R9-L3 / R4-R8-M1): the escape hatch
        CLOSES — a non-IGDS org's REVIEWED box19 override is refused
        with the typed ``igds_section_requires_approval`` error the
        repo's own docs promise (the CHANGELOG P201 row named it; the
        code never carried it). The pre-P206 row blessed the leak this
        very shape pins: the identity arms filed IGDS-only boxes into
        the fifteen-box filer's immutable receipt — the exact defect
        three 2026-12-13 audits live-proved. The MES figures belong to
        Box 9 (the operator's channel); the IGDS section opens only on
        Comptroller approval.
        """
        user, org, gst_return = _book(igds=False, email_domain="p201c.test")
        GSTReturn.objects.filter(pk=gst_return.pk).update(status="REVIEWED")
        gst_return.refresh_from_db()
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P201-C",
                boxes={"box19_deferred_import_gst": Decimal("50.0000")},
                override_reason="deferred import GST under MES",
            )
        assert raised.value.code == "igds_section_requires_approval"

    def test_igds_box19_override_still_flows_into_box20(self) -> None:
        """The operator's honest escape hatch stays: an IGDS org's
        filed box19 override flows into Box 20 (18 + 19) — the P99/A11
        identity the file seam exists to enforce."""
        user, org, gst_return = _book(igds=True, email_domain="p201d.test")
        GSTReturn.objects.filter(pk=gst_return.pk).update(status="REVIEWED")
        gst_return.refresh_from_db()
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P201-D",
            boxes={"box19_deferred_import_gst": Decimal("50.0000")},
            override_reason="deferred GST per IGDS statement",
        )
        filed.refresh_from_db()
        assert filed.box19_deferred_import_gst == Decimal("50.0000")
        assert filed.box20_total_tax == Decimal("950.0000")
