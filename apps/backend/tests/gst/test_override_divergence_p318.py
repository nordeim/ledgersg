"""P318 / Wave C — the override-divergence disclosure family (the
2026-12-27 audit report 3's M-01, validated at source this session).

The pre-fix posture (r3's live exhibit): user A reviewed the return
(Box 6 = 90.00, Box 8 = 66.51); user B then filed with Box 6 = 0.00
and a text reason — it filed, Box 8 = −23.49. The reviewer never saw
the figures actually filed: the REVIEWED row's figures are never
compared against the override payload, and the filed declaration
carries only the computed-vs-filed deltas (the P14 trail) — never the
REVIEWED-vs-filed divergence.

The disclosure lane this wave lands (docs/REMEDIATION_PLAN_2026-12-27_
P318.md §1 C): the filed declaration gains an
``override_divergence`` block — which boxes changed vs the row's last
REVIEWED figures (the REVIEWED row's own box values at the filing),
who reviewed, who filed — the operator-visible audit trail. The full
segregation-of-duties product shape (store overrides pre-review +
attest-hash + refuse divergence at filing) is registered for the next
wave (the owner's product decision).
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from uuid import UUID

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.services import GSTReturnService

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


def _reviewed_return(org: Organisation, reviewer_id: UUID) -> GSTReturn:
    """A REVIEWED return — the real review seam stamps the reviewer."""
    ret = _base_return(
        org,
        status="COMPUTED",
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        computed_at=dj_tz.now(),
    )
    return GSTReturnService.review_return(
        org_id=org.id, return_id=ret.id, reviewed_by_id=reviewer_id
    )


def _filer_member(org: Organisation, email: str) -> AppUser:
    """A second accepted member holding a filing-capable role (the
    P154 helper shape)."""
    from apps.core.models import Role, UserOrganisation

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P318 {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    role = Role.objects.create(
        org=org,
        name="P318 filing role",
        description="P318 filing-capable role",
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


class TestOverrideDivergenceDisclosureP318:
    def test_c1_the_divergent_override_discloses_the_reviewed_delta(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """THE r3 M-01 exhibit: reviewer A reviewed (Box 6 = 90.00);
        filer B filed Box 6 = 0.00 with a reason — the filing proceeds
        (the P108 gate is satisfied: the status IS REVIEWED) but the
        declaration now carries the operator-visible divergence block
        (which boxes moved vs the REVIEWED figures, who reviewed, who
        filed)."""
        org = test_organisation
        reviewer = test_user
        filer = _filer_member(org, "p318-filer@example.com")

        ret = _reviewed_return(org, reviewer_id=reviewer.id)
        assert ret.box6_output_tax == Decimal("90.00")

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=filer.id,
            filing_reference="IRAS-P318-C1",
            boxes={"box6_output_tax": Decimal("0.00")},
            override_reason="the r3 M-01 exhibit override",
        )
        assert filed.status == "FILED"
        declaration = filed.filing_declaration or {}
        divergence = declaration.get("override_divergence")
        assert divergence is not None, (
            "the divergent override must disclose the REVIEWED-vs-filed "
            "delta (r3's M-01: the reviewer never saw these figures — "
            "the trail is the operator's only visibility)"
        )
        assert divergence.get("diverged") is True
        changed = divergence.get("changed_boxes") or []
        assert {"box": "box6_output_tax", "reviewed": "90.0000", "filed": "0.0000"} in (
            {k: str(v) for k, v in entry.items()} for entry in changed
        ) or any(
            entry.get("box") == "box6_output_tax"
            and str(entry.get("reviewed")) in ("90.0000", "90.00", "90")
            and str(entry.get("filed")) in ("0.0000", "0.00", "0")
            for entry in changed
        ), f"the changed-box entry for box6: {changed}"
        assert divergence.get("reviewed_by") == str(reviewer.id)
        assert divergence.get("filed_by") == str(filer.id)

    def test_c2_the_unchanged_override_declares_no_divergence(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The control: an override whose figures match the REVIEWED
        figures (a confirming override) declares diverged=False with
        an empty changed list — the block exists on every override
        lane, honest about its content."""
        org = test_organisation
        reviewer = test_user
        filer = _filer_member(org, "p318-confirm-filer@example.com")

        ret = _reviewed_return(org, reviewer_id=reviewer.id)
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=filer.id,
            filing_reference="IRAS-P318-C2",
            boxes={"box6_output_tax": Decimal("90.00")},
            override_reason="the confirming override",
        )
        declaration = filed.filing_declaration or {}
        divergence = declaration.get("override_divergence")
        assert divergence is not None, (
            "the block rides every override lane (never silent)"
        )
        assert divergence.get("diverged") is False, (
            f"figures matching the REVIEWED shape: {divergence}"
        )
        assert divergence.get("changed_boxes") == []

    def test_c3_the_plain_filing_carries_no_block(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """A plain filing (no boxes payload — the computed figures
        filed as-is) carries NO divergence block: the disclosure is
        the override lane's own shape."""
        org = test_organisation
        ret = _reviewed_return(org, reviewer_id=test_user.id)
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
            filing_reference="IRAS-P318-C3",
        )
        declaration = filed.filing_declaration or {}
        assert "override_divergence" not in declaration, (
            "the plain filing never carries the override-lane block"
        )
