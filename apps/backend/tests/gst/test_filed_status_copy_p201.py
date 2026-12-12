"""P201 (audits 2026-12-12_7 R5-L4 + _5's family) — two filing-seam
copy/hash residuals:

D6 — the not-fileable refusal's copy branches on status: a FILED row
     hitting ``file_return`` read "compute the return first" —
     inapplicable to a statutory record that is already filed; the
     honest answer for FILED/AMENDED names the F7 amendment flow (the
     DRAFT shape keeps the compute-first copy).

D9 — the receipt hash covers BOTH shapes: ``snapshot_sha256`` hashed
     only ``computed_snapshot`` — the as-filed ``boxes`` (where an
     override, or the pre-P201 IGDS leak, actually landed) sat
     outside the cryptographic receipt, which is exactly why R5-H1's
     boxes-vs-snapshot mismatch went unnoticed. The hash now covers
     the canonical JSON of ``{"boxes": …, "computed_snapshot": …}``.
"""

import hashlib
import json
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
    *, status: str = "COMPUTED", email_domain: str = "p201f.test"
) -> tuple[AppUser, Organisation, GSTReturn]:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"filer@{email_domain}",
        full_name="P201 Seam Filer",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
    )
    user.set_password("testpassword123")
    user.save()
    org = Organisation.objects.create(
        name=f"Seam Org {email_domain}",
        uen=f"UEN{uuid.uuid4().hex[:8]}",
    )
    role = Role.objects.create(org=org, name="Owner", can_manage_org=True, can_file_gst=True)
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    gst_return = GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status=status,
        box1_std_rated_supplies="10000.0000",
        box6_output_tax="900.0000",
        box8_net_gst="900.0000",
        box4_total_supplies="10000.0000",
        computed_at=timezone.now(),
    )
    return user, org, gst_return


class TestFiledStatusCopyP201:
    def test_a_filed_row_names_the_amendment_flow(self) -> None:
        """RED for R5-L4: the pre-fix copy told the operator to
        "compute the return first" — nonsense for a filed record."""
        user, org, gst_return = _book(status="FILED")
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P201-F",
            )
        assert "amendment" in str(raised.value).lower(), (
            "a filed record's honest remedy is the F7 amendment flow"
        )

    def test_an_amended_row_names_the_amendment_flow(self) -> None:
        user, org, gst_return = _book(status="AMENDED", email_domain="p201g.test")
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P201-G",
            )
        assert "amendment" in str(raised.value).lower()

    def test_a_draft_row_keeps_the_compute_first_copy(self) -> None:
        """The standing pin: the never-computed shape keeps its honest
        compute-first copy."""
        user, org, gst_return = _book(status="DRAFT", email_domain="p201h.test")
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P201-H",
            )
        assert "compute the return first" in str(raised.value)


class TestReceiptHashCoversBothShapesP201:
    def test_the_hash_is_verifiable_over_boxes_and_snapshot(self) -> None:
        """RED for R5-L3: the pre-fix hash covered only
        ``computed_snapshot`` — the as-filed boxes sat outside the
        receipt. The P201 contract: the SHA-256 over the canonical
        JSON of BOTH shapes, recomputable from the declaration
        itself."""
        user, org, gst_return = _book()
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P201-I",
        )
        d = filed.filing_declaration
        assert d is not None, "the declaration exists"
        canonical = json.dumps(
            {"boxes": d["boxes"], "computed_snapshot": d["computed_snapshot"]},
            sort_keys=True,
        )
        expected = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        assert d["snapshot_sha256"] == expected, (
            "the receipt hash must cover the AS-FILED boxes too — the "
            "blind spot that hid the pre-P201 IGDS leak"
        )

    def test_an_override_filing_keeps_the_hash_verifiable(self) -> None:
        """The override path: the boxes and the snapshot diverge by
        design, and the hash still verifies over BOTH (the receipt is
        the proof of what was actually filed)."""
        user, org, gst_return = _book(email_domain="p201j.test")
        GSTReturn.objects.filter(pk=gst_return.pk).update(status="REVIEWED")
        gst_return.refresh_from_db()
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P201-J",
            boxes={"box6_output_tax": Decimal("800.0000")},
            override_reason="operator correction with statement evidence",
        )
        d = filed.filing_declaration
        assert d is not None, "the declaration exists"
        canonical = json.dumps(
            {"boxes": d["boxes"], "computed_snapshot": d["computed_snapshot"]},
            sort_keys=True,
        )
        expected = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        assert d["snapshot_sha256"] == expected
        assert d["boxes"]["box6_output_tax"] == "800.0000"
        assert d["computed_snapshot"]["box6_output_tax"] == "900.0000"
