"""P206 (audits 2026-12-13: R1-F-01 / R2-R9-L3 / R4-R8-M1) — the IGDS
file-seam REFUSAL: the escape hatch closes.

The three-audit corroborated truth: a NON-IGDS organisation's
REVIEWED ``box19``/``box21`` override rode the identity arms
(``box18 = box8``, ``box20 = 18 + 19``) into the immutable FILED
receipt — while the repo's own docs (CHANGELOG P201, the
``file_return`` docstring) claimed a typed ``igds_section_requires_approval``
refusal that existed NOWHERE in the code (three independent greps:
0 hits). IRAS's F5 guidance: Boxes 18-21 are the IGDS section; the
MES figures belong to Box 9 (the operator's own channel); the IGDS
section opens only on Comptroller approval (``igds_approved``).

The fix: ``file_return`` refuses the non-approved filing of a nonzero
Box 19 or Box 21 with the typed error the docs promise — the zero
pair stays the only DB-legal non-IGDS shape (chk_box18_net /
chk_box20_total's all-zero arm), so no schema change is needed; the
IGDS-approved filer's identity rows are untouched.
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
    *, igds: bool = False, email_domain: str = "p206.test", box19: str = "0"
) -> tuple[AppUser, Organisation, GSTReturn]:
    """A factor-less privileged owner (the standing P150 grandfather) +
    an org + a REVIEWED F5 whose IGDS pair carries the compute-gate
    shape (zero for the general filer, the identity for IGDS)."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"filer@{email_domain}",
        full_name="P206 Filer",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
    )
    user.set_password("testpassword123")
    user.save()
    org = Organisation.objects.create(
        name=f"IGDS Refusal Org {email_domain}",
        uen=f"UEN{uuid.uuid4().hex[:8]}",
        gst_registered=igds,
        gst_reg_number="M12345678K" if igds else "",
        gst_reg_date=date(2024, 1, 1),
        igds_approved=igds,
        # P221 in-step: an approved org is born WITH its evidence
        # (chk_igds_evidence — the A3-M05 finding itself)
        **(
            {
                "igds_approval_reference": "IGDS-P206-0001",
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
        status="REVIEWED",
        box1_std_rated_supplies="10000.0000",
        box6_output_tax="900.0000",
        box8_net_gst=box8,
        box4_total_supplies="10000.0000",
        box18_net_gst_copy=box8 if igds else Decimal("0"),
        box19_deferred_import_gst=box19,
        box20_total_tax=(box8 + Decimal(box19)) if igds else Decimal("0"),
        computed_at=timezone.now(),
    )
    return user, org, gst_return


class TestIgdsFileSeamRefusalP206:
    def test_non_igds_box19_override_is_refused(self) -> None:
        """RED: the escape hatch closes — a non-IGDS org's REVIEWED
        box19 override raises the typed ``igds_section_requires_approval``
        error (the refusal the docs claim), NOT the identity-arm filing
        three audits live-proved (box18 = 900, box20 = 950 on a
        fifteen-box filer)."""
        user, org, gst_return = _book(igds=False, email_domain="p206a.test")
        assert org.igds_approved is False
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P206-A",
                boxes={"box19_deferred_import_gst": Decimal("50.0000")},
                override_reason="deferred import GST under MES",
            )
        assert raised.value.code == "igds_section_requires_approval", (
            "the typed refusal the CHANGELOG P201 row and the test "
            "docstrings promise — three audits grepped for it and "
            "found 0 hits"
        )
        gst_return.refresh_from_db()
        assert gst_return.status == "REVIEWED", (
            "the refusal leaves the statutory record untouched — no "
            "partial FILED transition"
        )
        assert gst_return.box18_net_gst_copy == Decimal("0")
        assert gst_return.box20_total_tax == Decimal("0")

    def test_non_igds_box21_override_is_refused(self) -> None:
        """RED: R4-R8-M1's second half — Box 21 (imports under scheme)
        is the IGDS section's own box; a non-IGDS filing of a nonzero
        box21 rides the same refusal."""
        user, org, gst_return = _book(igds=False, email_domain="p206b.test")
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P206-B",
                boxes={"box21_imports_under_scheme": Decimal("100.0000")},
                override_reason="imports under scheme",
            )
        assert raised.value.code == "igds_section_requires_approval"

    def test_non_igds_no_override_still_files_clean(self) -> None:
        """The P201 no-override row unchanged: a non-IGDS org with NO
        box override files clean with the zero pair (the general
        filer's fifteen-box form)."""
        user, org, gst_return = _book(igds=False, email_domain="p206c.test")
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P206-C",
        )
        filed.refresh_from_db()
        assert filed.status == "FILED"
        assert filed.box18_net_gst_copy == Decimal("0")
        assert filed.box20_total_tax == Decimal("0")

    def test_igds_box19_override_still_flows_the_identity(self) -> None:
        """The approved filer's section is untouched: an IGDS org's
        REVIEWED box19 override files through the identity arms
        (18 = Box 8, 20 = 18 + 19) — the P99/A11 contract."""
        user, org, gst_return = _book(
            igds=True, email_domain="p206d.test", box19="50.0000"
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P206-D",
            boxes={"box19_deferred_import_gst": Decimal("50.0000")},
            override_reason="deferred GST per IGDS statement",
        )
        filed.refresh_from_db()
        assert filed.box18_net_gst_copy == Decimal("900.0000")
        assert filed.box20_total_tax == Decimal("950.0000")

    def test_non_igds_zero_box19_override_files_clean(self) -> None:
        """The zero-value edge: a non-IGDS org EXPLICITLY overriding
        box19 = 0 is the all-zero arm itself — no refusal (the zero
        pair is the legal non-IGDS shape, the override's own value
        proves it)."""
        user, org, gst_return = _book(igds=False, email_domain="p206e.test")
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P206-E",
            boxes={"box19_deferred_import_gst": Decimal("0")},
            override_reason="explicit zero re-affirmation",
        )
        filed.refresh_from_db()
        assert filed.status == "FILED"
        assert filed.box20_total_tax == Decimal("0")
