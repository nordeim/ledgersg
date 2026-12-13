"""P154/GST — the reviewer≠filer segregation gate (audit 1's M-07).

The 2026-12-09 independent audit report 1 (finding M-07, Medium,
Verified at source): ``review_return`` stores ``reviewed_by`` and
``file_return`` stores ``filed_by`` — nothing compares them, so the
P108 review gate ("filer-written figures require REVIEWED") can be
SELF-APPROVED. The audit trail advertises a human review before
filer-written figures; the same person can be both. IRAS's own
Corppass model separates Preparer and Approver.

The audit's remedy: "Enforce ``reviewed_by != filed_by`` when the org
has ≥ 2 ``can_file_gst`` members (or whenever overrides are present);
surface the exception explicitly for single-person orgs."

This suite pins the gate (the P145 filing-gate triplet's own fixture
shape):

1. the multi-filer org: the reviewer filing their own review is
   refused with the typed ``reviewer_filer_same`` (the message names
   the segregation remedy);
2. the multi-filer org: a DIFFERENT filing-capable member files the
   review — passes (the control satisfied);
3. the single-filer org: the sole filer self-files — passes (the
   documented exception — a one-person org cannot conjure a second
   filer; the exception is explicit in the code comment and the API
   guide row);
4. the COMPUTED path (no reviewer stamps): unchanged — passes (zero
   regression; the P108 override gate owns the filer-written-figures
   class).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import GSTReturn, Role, UserOrganisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _base_return(org, *, status: str, period_start: date, period_end: date,
                 computed_at=None) -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=org.id,
        period_start=period_start,
        period_end=period_end,
        filing_due_date=period_end + __import__("datetime").timedelta(days=30),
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


def _filer_member(org, email: str, *, name: str = "P154 Filer"):
    """A second accepted member holding a filing-capable role — the
    multi-filer org shape (the audit's '≥ 2 can_file_gst members').

    The P150 standing grandfather stamp (the enrolment window): these
    suites exercise the segregation doctrine, not the enrolment one —
    the conftest test_user's own posture."""
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P154 {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    role = Role.objects.create(
        org=org,
        name=name,
        description="P154 filing-capable role",
        can_file_gst=True,
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=False,
        invited_at=datetime.now(),
        accepted_at=datetime.now(),
    )
    return user


def _reviewed_return(org, reviewer_id, *, period_start=date(2024, 1, 1),
                     period_end=date(2024, 1, 31)) -> GSTReturn:
    """A REVIEWED return — the real review seam stamps the reviewer."""
    ret = _base_return(
        org,
        status="COMPUTED",
        period_start=period_start,
        period_end=period_end,
        computed_at=datetime.now(),
    )
    return GSTReturnService.review_return(
        org_id=org.id, return_id=ret.id, reviewed_by_id=reviewer_id
    )


# ---------------------------------------------------------------------------
# the segregation gate
# ---------------------------------------------------------------------------


class TestReviewerFilerSegregationP154:
    def test_the_reviewer_filing_their_own_review_is_refused_in_a_multi_filer_org(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Gate 1: the audit trail's control — the reviewer and the filer
        must be different people when a second filing-capable member
        exists. The typed refusal carries the remedy."""
        org = test_organisation
        _filer_member(org, "p154-second-filer@example.com")  # the multi-filer shape

        ret = _reviewed_return(org, reviewer_id=test_user.id)

        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=ret.id,
                filed_by_id=test_user.id,  # the reviewer files their own review
            )
        assert excinfo.value.code == "reviewer_filer_same", (
            "the typed segregation refusal"
        )
        assert "segregation" in excinfo.value.message.lower()

    def test_a_different_filer_passes_in_a_multi_filer_org(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Gate 2 (the control SATISFIED): the reviewer reviewed, a
        different filing-capable member files."""
        org = test_organisation
        second = _filer_member(org, "p154-other-filer@example.com")

        ret = _reviewed_return(org, reviewer_id=test_user.id)

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=second.id,
        )
        assert filed.status == "FILED"
        assert filed.filed_by_id == second.id

    def test_the_single_filer_org_self_files(self, test_organisation, test_user) -> None:
        """Gate 3 (the documented exception): an org whose ONLY
        filing-capable member is the reviewer — the one-person org
        cannot conjure a second filer; the filing proceeds (the
        exception is explicit in the code comment + the API guide)."""
        org = test_organisation  # test_user is the sole filing-capable member

        ret = _reviewed_return(org, reviewer_id=test_user.id)

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"

    def test_the_computed_path_is_unchanged(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Gate 4 (zero regression): a COMPUTED return carries no
        reviewer stamps — the segregation gate has nothing to compare
        (the P108 override gate owns the filer-written-figures class)."""
        org = test_organisation
        _filer_member(org, "p154-computed-filer@example.com")

        ret = _base_return(
            org,
            status="COMPUTED",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            computed_at=datetime.now(),
        )
        assert ret.reviewed_by_id is None

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"
