"""P206 (audit 2026-12-13 report 4: R8-M3) — the period-creation
``IntegrityError`` swallow narrows to the exact-duplicate race.

R8-M3's measured truth: ``create_return_periods``'s
``except IntegrityError: continue`` (the P18/BE-L4 catch, written for
the concurrent exact-duplicate UNIQUE race alone) swallows EVERY
integrity violation — the P201 overlap trigger's ``check_violation``
(23514) included — so the statutory refusal the trigger encodes
surfaces as ``201 Created 0 return periods``: the API's silent-skip
class (a whole calendar refused with an empty list and a 201 status).
The audits' live shape: an F5 window over a FILED F8's exact segment
lands in this catch via the trigger and vanishes without one error
byte.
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


def _org_with_frequency(
    frequency: str = "MONTHLY", domain: str = "p206pc.test"
) -> tuple[AppUser, Organisation]:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"filer@{domain}",
        full_name="P206 Period Filer",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
        email_verified_at=timezone.now(),
    )
    user.set_password("testpassword123")
    user.save()
    org = Organisation.objects.create(
        name=f"Period Org {domain}",
        uen=f"UEN{uuid.uuid4().hex[:8]}",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        gst_filing_frequency=frequency,
    )
    role = Role.objects.create(
        org=org, name="Owner", can_manage_org=True, can_file_gst=True
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    return user, org


class TestPeriodCreationIntegrityP206:
    def test_the_exact_window_over_a_filed_f8_is_refused_not_swallowed(
        self,
    ) -> None:
        """RED for R8-M3: an F5 period request over a FILED F8's exact
        segment (the trigger's cross-type predicate, reached because the
        service's own overlap pre-check deliberately excludes exact
        windows) must surface the typed refusal — the pre-P206 catch
        swallowed the trigger's check_violation and returned
        ``201 Created 0 return periods`` (the audit's silent-skip
        live shape)."""
        user, org = _org_with_frequency("MONTHLY", "p206f8.test")
        GSTReturn.objects.create(
            org=org,
            return_type="F8",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="FILED",
            box1_std_rated_supplies=Decimal("0"),
            box4_total_supplies=Decimal("0"),
            box6_output_tax=Decimal("0"),
            box8_net_gst=Decimal("0"),
            box18_net_gst_copy=Decimal("0"),
            box20_total_tax=Decimal("0"),
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.create_return_periods(
                org_id=org.id,
                filing_frequency="MONTHLY",
                start_date=date(2026, 1, 1),
                periods=1,
            )
        assert raised.value.code in (
            "overlapping_period",
            "period_create_refused",
        ), (
            "the trigger's statutory refusal surfaces through the typed "
            "mapping — never the silent 201/0-periods swallow"
        )
        assert not GSTReturn.objects.filter(
            org=org, return_type="F5"
        ).exists(), "no F5 row was created over the F8's segment"

    def test_the_exact_duplicate_f5_race_still_skips_clean(self) -> None:
        """The P18/BE-L4 contract survives: an existing F5 over the
        identical window stays the idempotent skip (the ``.exists()``
        pre-check path — no row, no error, the empty tail)."""
        user, org = _org_with_frequency("MONTHLY", "p206dup.test")
        GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="DRAFT",
        )
        created = GSTReturnService.create_return_periods(
            org_id=org.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 1, 1),
            periods=1,
        )
        assert created == [], (
            "the exact duplicate is the idempotent skip's jurisdiction"
        )
        assert (
            GSTReturn.objects.filter(
                org=org, return_type="F5", period_start=date(2026, 1, 1)
            ).count()
            == 1
        )

    def test_the_happy_path_still_creates(self) -> None:
        """The ordinary calendar creation is unchanged — the untouched
        family's control row."""
        user, org = _org_with_frequency("MONTHLY", "p206ok.test")
        created = GSTReturnService.create_return_periods(
            org_id=org.id,
            filing_frequency="MONTHLY",
            start_date=date(2026, 1, 1),
            periods=1,
        )
        assert len(created) == 1
        assert created[0].period_start == date(2026, 1, 1)
