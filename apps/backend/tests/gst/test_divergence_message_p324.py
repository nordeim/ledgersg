"""P324 / Wave G — the divergence refusal's honest remedy copy (the
2026-12-28 audit report 5's L-1, re-validated at source this session).

The pre-fix posture (confirmed at source on the P323 tree): the
``reviewed_boxes_divergent`` refusal fires ONLY on REVIEWED rows (the
gate's own guard: ``boxes and gst_return.reviewed_at is not None``) —
yet its remedy copy told the operator to "route the corrections
through the review seam (POST /gst/returns/{id}/review/)" — a dead
path for the very state the gate fires in: ``review_return`` refuses
any non-COMPUTED row, so a REVIEWED row can NEVER be re-reviewed (r5's
L-1: "A REVIEWED return cannot be re-reviewed, yet the divergence
refusal tells the user to use the review endpoint. Only a force
recompute works.").

The fix (docs/REMEDIATION_PLAN_2026-12-29_P324.md §1 Wave G): the
message states the honest remedies — the confirming tender (file the
reviewed figures as-is, box-by-box) or the force-recompute loop
(POST the generation seam with force_recalculate — the row regresses
to COMPUTED and the fresh figures can be reviewed again); the review
endpoint is never named for a row that cannot take it.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone as dj_tz

from apps.core.models import (
    AppUser,
    GSTReturn,
    Organisation,
    Role,
    UserOrganisation,
)
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _reviewed_return(org: Organisation) -> GSTReturn:
    """A REVIEWED row (the state the divergence gate fires in)."""
    ret = GSTReturn.objects.create(
        org_id=org.id,
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="REVIEWED",
        computed_at=dj_tz.now(),
        reviewed_at=dj_tz.now(),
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
    return ret


def _filer_member(org: Organisation, email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P324 {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    role = Role.objects.create(
        org=org,
        name=f"P324 filing role {email}",
        description="P324 filing-capable role",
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


class TestTheDivergenceRemedyCopyP324:
    def test_g1_the_refusal_names_the_honest_remedies(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """L-1's own row: the refusal copy on a REVIEWED row never
        names the review endpoint (the dead path), and names BOTH
        honest remedies — the confirming tender and the
        force-recompute loop."""
        org = test_organisation
        filer = _filer_member(org, "p324-filer@example.com")
        ret = _reviewed_return(org)

        with pytest.raises(ValidationError) as err:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=ret.id,
                filed_by_id=filer.id,
                filing_reference="IRAS-P324-G1",
                boxes={"box6_output_tax": Decimal("0.00")},
                override_reason="the L-1 remedy-copy probe",
            )
        assert err.value.code == "reviewed_boxes_divergent"
        message = str(err.value)

        assert "POST /gst/returns/{id}/review/" not in message, (
            "the dead path must not be named — a REVIEWED row can never "
            "be re-reviewed (review_return refuses non-COMPUTED rows; "
            "r5's L-1: the copy sent the operator to an endpoint that "
            "refuses them)"
        )
        assert "force" in message.lower() and "recompute" in message.lower(), (
            "the force-recompute loop is named (the working remedy)"
        )
        assert "confirming" in message.lower() or "matching figures" in message.lower(), (
            "the confirming tender is named (the file-as-reviewed lane)"
        )
