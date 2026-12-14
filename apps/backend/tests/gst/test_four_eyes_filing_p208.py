"""P208/GST — the four-eyes filing toggle (R9-M2, audit 2's Medium).

The 2026-12-13 independent audit report 2 (finding R9-M2, Medium,
Verified live): the same Owner moved a return COMPUTED -> REVIEWED ->
FILED within one second (``reviewed_by`` == ``filed_by``), MFA
disabled, no step-up asked — because the P154 segregation gate fires
only when the org holds >= 2 filing-capable members, and the P150
grandfather window passes factor-less privileged actors for 14 days.
The audit's fix names three parts: (a) MFA at first privileged action
for the Owner role or a shorter window — the owner-policy decision
(the audit itself: "consistent with the code's stated design"); (b)
the org-level maker-checker toggle — THIS leg; (c) the grandfather
window stated next to the "step-up on filing" docs claims — the docs
half.

The toggle: the organisation policy key ``require_four_eyes_filing``
(body ``{"enabled": true}``) riding the P157 registry. The enforcement
arm in ``file_return``: when the knob is ON, the P154 reviewer==filer
refusal fires REGARDLESS of the member census — the strict mode: the
single-user org must bring a second filing-capable member (or the org
manager turns the knob off — the toggle IS the documented single-user
fallback). The default (knob absent or off): the P154 count-based
gate unchanged.

This suite pins:

1. the strict refusal — a single-member knob-on org: the reviewer
   filing their own review REFUSES with the typed ``reviewer_filer_same``
   (the audit's exact one-second self-approval repro);
2. the knob-on control — a DIFFERENT filing-capable member files the
   review — passes (the control satisfied; the strict mode never
   over-blocks);
3. the knob-off default — the single-filer org self-files (the P154
   documented exception — unchanged, zero regression);
4. the multi-filer refusal — knob OFF, a second member, reviewer ==
   filer — refuses (the P154 count-based gate still armed);
5. the COMPUTED path — no reviewer stamps, knob ON, self-file passes
   (the gate rides the REVIEWED path only — the P154 doctrine);
6. the validator — ``{"enabled": true|false}`` round-trips; a non-bool
   or non-dict refuses ``invalid_policy_value``;
7. the list envelope — the saved key surfaces in ``list_policies``;
8. the API surface — the PUT route writes the knob (CanManageOrg),
   the member-readable GET carries it.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from apps.core.models import GSTReturn, Role, UserOrganisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

if TYPE_CHECKING:
    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db

FOUR_EYES_KEY = "require_four_eyes_filing"


# ---------------------------------------------------------------------------
# helpers (the P154 fixture shapes)
# ---------------------------------------------------------------------------


def _base_return(
    org: Any, *, status: str, period_start: date, period_end: date,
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


def _filer_member(org: Any, email: str, *, name: str = "P208 Filer") -> Any:
    """A second accepted member holding a filing-capable role — the
    multi-filer org shape (the P154 helper's own posture: the standing
    grandfather stamp so the enrolment doctrine stays out of scope)."""
    from django.utils import timezone as dj_tz

    from apps.core.models import AppUser

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P208 {email}",
        is_active=True,
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )
    role = Role.objects.create(
        org=org,
        name=name,
        description="P208 filing-capable role",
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


def _reviewed_return(
    org: Any, reviewer_id: uuid.UUID, *, period_start: date = date(2024, 1, 1),
    period_end: date = date(2024, 1, 31),
) -> GSTReturn:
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


def _set_knob(org: Any, *, enabled: bool) -> Any:
    """Write the four-eyes policy key through the P157 registry."""
    from apps.core.services import org_policy_service

    return org_policy_service.set_policy(
        org, FOUR_EYES_KEY, {"enabled": enabled}
    )


# ---------------------------------------------------------------------------
# the strict-mode gate
# ---------------------------------------------------------------------------


class TestFourEyesStrictModeP208:
    def test_the_single_member_knob_on_org_self_files_refused(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 1 (the audit's exact repro): a SINGLE-member knob-on org —
        the reviewer filing their own review refuses with the typed
        ``reviewer_filer_same`` REGARDLESS of the member census (the
        strict mode; pre-P208 the P154 exception passed this through)."""
        org = test_organisation
        _set_knob(org, enabled=True)

        ret = _reviewed_return(org, reviewer_id=test_user.id)

        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=ret.id,
                filed_by_id=test_user.id,  # the reviewer files their own review
            )
        assert excinfo.value.code == "reviewer_filer_same", (
            "the strict-mode refusal rides the P154 typed code"
        )

    def test_the_knob_on_org_different_filer_passes(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 2 (the control satisfied): knob ON, a DIFFERENT
        filing-capable member files the review — passes (the strict mode
        never over-blocks the legitimate two-person flow)."""
        org = test_organisation
        second = _filer_member(org, "p208-four-eyes-b@example.com")
        _set_knob(org, enabled=True)

        ret = _reviewed_return(org, reviewer_id=test_user.id)

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=second.id,
        )
        assert filed.status == "FILED"
        assert filed.filed_by_id == second.id

    def test_the_knob_off_single_filer_self_files_unchanged(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 3 (zero regression): knob OFF (or never set) — the
        single-filer org self-files (the P154 documented exception —
        the count-based gate's own row, unchanged by this wave)."""
        org = test_organisation  # test_user is the sole filing-capable member

        ret = _reviewed_return(org, reviewer_id=test_user.id)

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"

    def test_the_knob_off_multi_filer_refusal_unchanged(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 4 (the P154 gate still armed): knob OFF, a second
        filing-capable member exists, reviewer == filer — the
        count-based refusal fires (never weakened by the toggle)."""
        org = test_organisation
        _filer_member(org, "p208-count-gate@example.com")

        ret = _reviewed_return(org, reviewer_id=test_user.id)

        with pytest.raises(ValidationError) as excinfo:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=ret.id,
                filed_by_id=test_user.id,
            )
        assert excinfo.value.code == "reviewer_filer_same"

    def test_the_computed_path_unchanged_under_the_knob(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 5 (the REVIEWED-path doctrine): knob ON, a COMPUTED
        return (no reviewer stamps) self-files — the gate fires only
        on the REVIEWED path (the P154 comment's own doctrine: a
        COMPUTED return carries no reviewer stamps; the P108 override
        gate owns the filer-written-figures class)."""
        org = test_organisation
        _set_knob(org, enabled=True)

        ret = _base_return(
            org,
            status="COMPUTED",
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            computed_at=datetime.now(),
        )

        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=ret.id,
            filed_by_id=test_user.id,
        )
        assert filed.status == "FILED"

    def test_the_knob_off_shape_round_trips(
        self, test_organisation: Organisation
    ) -> None:
        """Row 6a: the explicit OFF shape is accepted (the documented
        single-user fallback — the org manager's own remedy)."""

        row, stamped = _set_knob(test_organisation, enabled=False)
        assert row.setting_value == {"enabled": False}
        assert stamped == 0  # no enrolment stamping on this key

    def test_the_non_bool_value_refuses(
        self, test_organisation: Organisation
    ) -> None:
        """Row 6b: the validator's typed refusal — a non-bool ``enabled``
        is ``invalid_policy_value`` (the registry's own vocabulary)."""
        from apps.core.services import org_policy_service

        with pytest.raises(ValidationError) as excinfo:
            org_policy_service.set_policy(
                test_organisation, FOUR_EYES_KEY, {"enabled": "yes"}
            )
        assert excinfo.value.code == "invalid_policy_value"

    def test_the_non_dict_value_refuses(
        self, test_organisation: Organisation
    ) -> None:
        """Row 6c: a non-dict payload refuses identically."""
        from apps.core.services import org_policy_service

        with pytest.raises(ValidationError) as excinfo:
            org_policy_service.set_policy(
                test_organisation, FOUR_EYES_KEY, True
            )
        assert excinfo.value.code == "invalid_policy_value"

    def test_the_saved_key_surfaces_in_the_list_envelope(
        self, test_organisation: Organisation
    ) -> None:
        """Row 7: the policy list (the member-readable GET's own rows)
        carries the saved key."""
        from apps.core.services import org_policy_service

        _set_knob(test_organisation, enabled=True)
        keys = {
            row["setting_key"]
            for row in org_policy_service.list_policies(test_organisation)
        }
        assert FOUR_EYES_KEY in keys


# ---------------------------------------------------------------------------
# the API surface (the P157 integration shape)
# ---------------------------------------------------------------------------


class TestFourEyesApiSurfaceP208:
    def test_the_put_route_writes_the_knob(
        self, api_client: Any, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 8a: ``PUT /settings/policies/require_four_eyes_filing/``
        (CanManageOrg — the Owner) writes the knob; the 200 envelope
        carries the key + the cleaned value."""
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(test_user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}"
        )

        response = api_client.put(
            f"/api/v1/{test_organisation.id}/settings/policies/"
            f"{FOUR_EYES_KEY}/",
            {"enabled": True},
            format="json",
        )
        assert response.status_code == 200, response.data
        assert response.data["setting_key"] == FOUR_EYES_KEY
        assert response.data["setting_value"] == {"enabled": True}

    def test_the_member_readable_get_carries_the_knob(
        self, api_client: Any, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """Row 8b: the member-readable policy list carries the saved
        row (the roster posture — visibility is not admin-gated)."""
        from rest_framework_simplejwt.tokens import RefreshToken

        _set_knob(test_organisation, enabled=True)
        refresh = RefreshToken.for_user(test_user)
        api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}"
        )

        response = api_client.get(
            f"/api/v1/{test_organisation.id}/settings/policies/"
        )
        assert response.status_code == 200, response.data
        keys = {row["setting_key"] for row in response.data["results"]}
        assert FOUR_EYES_KEY in keys
