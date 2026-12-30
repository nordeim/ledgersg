"""P334 / Waves F7 + F8 — the two coverage gaps the eight-report walk
named (12-29_3 H-04 and the P333 F7 boundary).

F7 — four of the five P325 RESTRICT families carried only the
DECLARATION pin (c2: the ORM mirrors declare PROTECT); the DYNAMIC
proof (the collector refuses the org delete) existed for break-glass
alone. Each sibling family gets its own row here, the c3 shape.

F8 — the P333 F7 date-expired seams pinned ``due = today ± 1`` only;
the boundary day itself (``filing_due_date == today`` → still inside
the window, the IRAS "within 14 days" inclusive read) was unpinned.

Both are CHARACTERIZATION pins: green on the P334 tree, RED the day
the contract regresses.
"""

from __future__ import annotations

import datetime
import uuid
from datetime import date, timedelta
from typing import TYPE_CHECKING, Any

import pytest
from django.db.models import ProtectedError
from django.utils import timezone
from rest_framework import status

from apps.core.models import (
    ConsentRecord,
    GSTReturn,
    Organisation,
    PdpaBreachLog,
    UENClaim,
)
from apps.core.models.reminder_delivery import ReminderDelivery
from tests.conftest import create_test_contact
from tests.gst.test_f7_date_expired_seams_p333 import _f7, _filed_f5

if TYPE_CHECKING:
    from django.db import models

pytestmark = pytest.mark.django_db


def _clean_org(tag: str) -> Organisation:
    """A CLEAN org (no membership/role rows) — the shared fixture's
    PROTECT pair would answer the refusal for reasons unrelated to the
    statutory FK (the c3 doctrine)."""
    return Organisation.objects.create(
        name=f"P334 retention probe {tag}",
        legal_name=f"P334 Retention Probe {tag} Pte Ltd",
        uen=f"P334{tag[:5]}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"A9{uuid.uuid4().int % 10_000_000:07d}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _plant(org: Organisation, family: str, user: Any) -> models.Model:
    if family == "core.consent_record":
        return ConsentRecord.objects.create(
            org=org,
            contact=create_test_contact(org),
            purpose="MARKETING",
            channel="EMAIL",
            granted_at=datetime.datetime(2026, 12, 8, 10, 0, tzinfo=datetime.UTC),
            source="p334-retention-probe",
        )
    if family == "core.pdpa_breach_log":
        return PdpaBreachLog.objects.create(
            org=org,
            reported_by=user,
            discovered_at=datetime.datetime(2026, 12, 7, 9, 0, tzinfo=datetime.UTC),
            breach_class="LOSS",
            affected_count=1,
            description="P334 retention probe — minimised",
        )
    if family == "core.uen_claim":
        return UENClaim.objects.create(
            org=org,
            uen=f"P334{uuid.uuid4().int % 10_000:04d}",
            entity_name=org.legal_name,
            status="PENDING",
            evidence_reference=f"p334-{uuid.uuid4().hex[:8]}",
            claimed_by=user,
            claimed_at=datetime.datetime(2026, 12, 8, 10, 0, tzinfo=datetime.UTC),
            expires_at=datetime.datetime(2026, 12, 9, 10, 0, tzinfo=datetime.UTC),
        )
    if family == "gst.reminder_delivery":
        ret = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2019, 1, 1),
            period_end=date(2019, 1, 31),
            filing_due_date=date(2019, 2, 28),
            status="FILED",
            box1_std_rated_supplies="10000.0000",
            box4_total_supplies="10000.0000",
            box6_output_tax="900.0000",
            box8_net_gst="900.0000",
            box18_net_gst_copy="900.0000",
            box20_total_tax="900.0000",
        )
        now = datetime.datetime(2026, 12, 8, 10, 0, tzinfo=datetime.UTC)
        return ReminderDelivery.objects.create(
            org=org,
            return_obj=ret,
            milestone_day=14,
            recipient_email="finance@p334-probe.sg",
            claimed_at=now,
            claim_expires_at=now + timedelta(minutes=15),
            sent_at=None,
        )
    raise AssertionError(family)


class TestTheFourSiblingFamiliesRefuseTheOrgDelete:
    @pytest.mark.parametrize(
        "family",
        [
            "core.consent_record",
            "core.pdpa_breach_log",
            "core.uen_claim",
            "gst.reminder_delivery",
        ],
    )
    def test_f7_the_collector_refuses_before_any_evidence_row_vanishes(
        self, family: str, test_user: Any
    ) -> None:
        """The c3 shape per family: the collector raises ProtectedError
        and the evidence row survives."""
        org = _clean_org(family[-6:])
        row = _plant(org, family, test_user)
        with pytest.raises(ProtectedError):
            org.delete()
        assert row._meta.model._default_manager.filter(pk=row.pk).exists(), (
            f"{family}: the evidence row must survive the refused delete"
        )
        assert Organisation.objects.filter(pk=org.pk).exists()


class TestTheF7BoundaryDayIsInsideTheWindow:
    def test_f8_an_f7_due_today_still_computes(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """``filing_due_date == today`` is the LAST day inside the window
        (the predicate is ``localdate() > filing_due_date``): compute
        succeeds; tomorrow's refusal is the P333 e2a row."""
        source = _filed_f5(test_organisation, date(2026, 1, 31))
        boundary = _f7(
            test_organisation, source, due=timezone.localdate(), status="DRAFT"
        )
        computed = auth_client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/{boundary.id}/", format="json"
        )
        assert computed.status_code == status.HTTP_200_OK, computed.data
        assert GSTReturn.objects.get(id=boundary.id).status == "COMPUTED"

