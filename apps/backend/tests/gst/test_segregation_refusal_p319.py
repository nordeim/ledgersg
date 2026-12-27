"""P319 / Wave A — the segregation refusal family (r3's M-01, the
P318-registered full product shape, executed this wave).

The P318 posture landed the honest DISCLOSURE lane: a divergent
box override on a REVIEWED row filed, with the divergence stamped
on the declaration. The reviewer's certification was never binding
on the filed figures — r3's exhibit (reviewer saw Box 6 = 90.00;
filer filed 0.00) still filed at P318.

The P319 shape (docs/REMEDIATION_PLAN_2026-12-28_P319.md §1 A):
(1) ``review_return`` gains the optional ``boxes`` payload — the
REVIEWER supplies the FINAL figures under the review transaction
(the store-overrides-pre-review leg); the review stamps certify
THOSE values. (2) ``file_return`` with ``boxes`` refuses any value
diverging from the row's now-reviewed figures — the typed
``reviewed_boxes_divergent`` refusal (the refuse-different-figures
leg); identical values stay fileable (the confirmation no-op).
(3) the re-review loop (force-recompute clears the stamps per
P158/L-04) is the named remedy for a stale review.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _base_return(
    org: Organisation,
    *,
    status: str,
    period_start: date,
    period_end: date,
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


def _computed_return(org: Organisation) -> GSTReturn:
    """A COMPUTED return — the review seam's own input shape."""
    return _base_return(
        org,
        status="COMPUTED",
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        computed_at=dj_tz.now(),
    )


def _filer_member(org: Organisation, email: str) -> AppUser:
    """A second accepted member holding a filing-capable role (the
    P154 helper shape — the reviewer≠filer segregation the org can
    actually produce)."""
    from apps.core.models import Role, UserOrganisation

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P319 {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    role = Role.objects.create(
        org=org,
        name=f"P319 filing role {email}",
        description="P319 filing-capable role",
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


class TestSegregationRefusalP319:
    def test_a1_the_divergent_override_on_a_reviewed_row_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """THE r3 M-01 exhibit under the refusal shape: reviewer A
        reviewed (Box 6 = 90.00); filer B tenders Box 6 = 0.00 — the
        filing is REFUSED with the typed ``reviewed_boxes_divergent``
        (the reviewer must see the figures actually filed; the
        corrections route through the review seam)."""
        org = test_organisation
        reviewer = test_user
        filer = _filer_member(org, "p319-filer@example.com")

        ret = _computed_return(org)
        GSTReturnService.review_return(
            org_id=org.id, return_id=ret.id, reviewed_by_id=reviewer.id
        )
        assert ret.box6_output_tax == Decimal("90.00")

        with pytest.raises(ValidationError) as err:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=ret.id,
                filed_by_id=filer.id,
                filing_reference="IRAS-P319-A1",
                boxes={"box6_output_tax": Decimal("0.00")},
                override_reason="the r3 M-01 exhibit override",
            )
        assert err.value.code == "reviewed_boxes_divergent", (
            "the typed refusal — the filed figures must be the figures "
            "the reviewer saw"
        )
        assert "box6_output_tax" in str(err.value), (
            "the refusal names the divergent box"
        )
        ret.refresh_from_db()
        assert ret.status == "REVIEWED", "the refusal leaves the row untouched"

    def test_a2_the_reviewer_supplies_the_final_figures_at_review(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The store-overrides-pre-review leg: the REVIEWER supplies
        the final figures at the review transition (the corrected
        computed box and the manual section) — the row carries them,
        the review stamps certify THOSE values, and the plain filing
        files exactly what the reviewer saw."""
        org = test_organisation
        reviewer = test_user
        filer = _filer_member(org, "p319-review-figures@example.com")

        ret = _computed_return(org)
        reviewed = GSTReturnService.review_return(
            org_id=org.id,
            return_id=ret.id,
            reviewed_by_id=reviewer.id,
            boxes={
                "box6_output_tax": Decimal("0.00"),
                "box10_tourist_refund": Decimal("55.00"),
            },
            override_reason="the corrected figures the reviewer certifies",
        )
        assert reviewed.status == "REVIEWED"
        assert reviewed.box6_output_tax == Decimal("0.00"), (
            "the reviewer's corrected figure rides the row"
        )
        assert reviewed.box10_tourist_refund == Decimal("55.00"), (
            "the manual section the reviewer supplied rides the row"
        )
        # the derived identity re-derives under the review's own write
        assert reviewed.box8_net_gst == Decimal("0.00") - Decimal("0")

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=filer.id,
            filing_reference="IRAS-P319-A2",
        )
        assert filed.status == "FILED"
        assert filed.box6_output_tax == Decimal("0.00")
        assert filed.box10_tourist_refund == Decimal("55.00"), (
            "the filed figures ARE the figures the reviewer saw"
        )

    def test_a3_the_confirming_override_still_files(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The confirmation no-op: an override whose figures MATCH the
        row's reviewed figures (the operator confirming the reviewed
        figures box-by-box at the filing) still files — the refusal
        owns only the divergence."""
        org = test_organisation
        reviewer = test_user
        filer = _filer_member(org, "p319-confirm@example.com")

        ret = _computed_return(org)
        GSTReturnService.review_return(
            org_id=org.id, return_id=ret.id, reviewed_by_id=reviewer.id
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=filer.id,
            filing_reference="IRAS-P319-A3",
            boxes={"box6_output_tax": Decimal("90.00")},
            override_reason="the confirming override",
        )
        assert filed.status == "FILED"

    def test_a4_the_re_review_loop_is_the_remedy(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The named remedy: a divergent tender refuses; the
        force-recompute regresses the row to COMPUTED and clears the
        review stamps (P158/L-04); the re-review (with the revised
        figures, or plain) re-certifies; the filing then succeeds —
        the loop the refusal's own message names."""
        org = test_organisation
        reviewer = test_user
        filer = _filer_member(org, "p319-reloop@example.com")

        ret = _computed_return(org)
        GSTReturnService.review_return(
            org_id=org.id, return_id=ret.id, reviewed_by_id=reviewer.id
        )

        with pytest.raises(ValidationError) as err:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=ret.id,
                filed_by_id=filer.id,
                filing_reference="IRAS-P319-A4-REFUSED",
                boxes={"box6_output_tax": Decimal("0.00")},
                override_reason="the divergent tender that refuses",
            )
        assert err.value.code == "reviewed_boxes_divergent"
        assert "review" in str(err.value).lower(), (
            "the refusal names the review-seam remedy"
        )

        # the re-review loop: force-recompute clears the stamps...
        recomputed = GSTReturnService.generate_f5(
            org_id=org.id, return_id=ret.id, force_recalculate=True
        )
        assert recomputed.status == "COMPUTED"
        assert recomputed.reviewed_at is None, (
            "P158/L-04: the review stamps die with the status they certify"
        )
        # ...the reviewer re-certifies the revised figures...
        reviewed = GSTReturnService.review_return(
            org_id=org.id,
            return_id=ret.id,
            reviewed_by_id=reviewer.id,
            boxes={"box6_output_tax": Decimal("0.00")},
            override_reason="the re-review of the corrected figures",
        )
        assert reviewed.status == "REVIEWED"
        # ...the filing of the figures the reviewer saw succeeds.
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=filer.id,
            filing_reference="IRAS-P319-A4",
        )
        assert filed.status == "FILED"
        assert filed.box6_output_tax == Decimal("0.00")

    def test_a5_the_plain_filing_control(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: a plain filing of a reviewed return (no boxes
        payload — the reviewed figures file as-is) is untouched by the
        refusal."""
        org = test_organisation
        filer = _filer_member(org, "p319-plain@example.com")

        ret = _computed_return(org)
        GSTReturnService.review_return(
            org_id=org.id, return_id=ret.id, reviewed_by_id=test_user.id
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=filer.id,
            filing_reference="IRAS-P319-A5",
        )
        assert filed.status == "FILED"
        assert filed.box6_output_tax == Decimal("90.00")


class TestReviewFiguresValidationP319:
    """The review seam's own figures validation — the same gates the
    file-time lane carries (the allow-list, the parse, the Box-13
    negative refusal) apply under the reviewer's write."""

    def test_b1_unknown_box_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError) as err:
            GSTReturnService.review_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                reviewed_by_id=test_user.id,
                boxes={"status": "FILED"},  # type: ignore[dict-item]  # the untyped tender itself is the exhibit
                override_reason="a mass-assignment attempt at the review",
            )
        assert "Invalid box name" in str(err.value)

    def test_b2_unparseable_value_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError):
            GSTReturnService.review_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                reviewed_by_id=test_user.id,
                boxes={"box6_output_tax": "not-a-number"},  # type: ignore[dict-item]  # the untyped tender is the exhibit
                override_reason="an unparseable tender at the review",
            )

    def test_b3_negative_box13_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        ret = _computed_return(test_organisation)
        with pytest.raises(ValidationError) as err:
            GSTReturnService.review_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                reviewed_by_id=test_user.id,
                boxes={"box13_total_revenue": Decimal("-5.00")},
                override_reason="the IRAS Box-13 single exception",
            )
        assert err.value.code == "negative_box_value"

    def test_b4_review_from_non_computed_refuses(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The review transition's own status gate owns the payload too
        — a REVIEWED row cannot be re-stamped by the figures path."""
        ret = _computed_return(test_organisation)
        GSTReturnService.review_return(
            org_id=test_organisation.id, return_id=ret.id, reviewed_by_id=test_user.id
        )
        with pytest.raises(ValidationError) as err:
            GSTReturnService.review_return(
                org_id=test_organisation.id,
                return_id=ret.id,
                reviewed_by_id=test_user.id,
                boxes={"box6_output_tax": Decimal("1.00")},
                override_reason="a re-stamp attempt",
            )
        assert "REVIEWED" in str(err.value)
