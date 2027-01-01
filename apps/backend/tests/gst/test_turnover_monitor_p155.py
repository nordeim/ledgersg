"""P155 / Leg A — the GST-registration turnover monitor (audit 2's M-07).

The problem (validated at source at ``ac594185``): the DDL had been
staged since the P124 audit-coverage rung — ``gst.threshold_snapshot``
(schema:948) with its ``UNIQUE(org_id, snapshot_date)``, the S$1M
``threshold_amount`` default, the ``NONE/WATCH/WARNING/CRITICAL`` alert
vocabulary and its own DB audit trigger — but NO model, NO service, NO
view and NO task ever existed. A growing SMB can cross the IRAS
registration liability unknowingly; the audit calls this "the
highest-value compliance automation for the platform's target segment".

**P182 supersession (audit 2's H-02, ADR-P182):** the monitor's level
drivers moved to the statutory basis — CRITICAL is the completed
CALENDAR YEAR's taxable turnover strictly ``>`` S$1m (the 30-January
application window), WARNING is the operator's DECLARED evidenced
forecast strictly ``>`` S$1m (the P157 policy key
``gst_registration_forecast``), and the rolling window + the trailing
×4 annualisation are informational only (the WATCH notify band's own
drivers). The module's rows that pinned the retired drivers flipped
in-step with the P182 note; the module's own truths that hold (the
Box 1 + Box 2 read basis, the credit-note netting, the registered-org
informational posture, the upsert, the audit trigger, the sweep's
definer seam, the view gates) keep their rows. The statutory
counterpart suite is ``test_turnover_monitor_statutory_p182.py``.

The design (the P155 legs that hold + the P182 statutory layer):

- ``compute_turnover`` — the READ: the taxable-turnover basis stays
  Box 1 + Box 2 (standard-rated + zero-rated supplies — the IRAS
  basis) with the same tax-point/status/sign guards, now joined to
  the COA for the capital-asset exclusion; the statutory basis is
  the completed calendar year (``test_turnover_monitor_statutory_p182``);
- ``record_snapshot`` — the upsert on the UNIQUE (same-day re-records
  update, never duplicate); the audit trigger lands the audit row the
  remedy demands; the v1.2.51 columns land the statutory evidence;
- ``record_all_org_snapshots`` — the sweep for the monthly beat task,
  targeting non-registered orgs (the DDL comment's own scope).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import InvoiceLine, Organisation
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from collections.abc import Iterator
    from contextlib import AbstractContextManager

    from rest_framework.test import APIClient

    from apps.core.models import Account, TaxCode

pytestmark = pytest.mark.django_db

# The IRAS compulsory-registration threshold — the DDL's own default
# (gst.threshold_snapshot.threshold_amount NUMERIC(12,4) DEFAULT
# 1000000.0000); restated as the service's named constant (the P100
# doctrine) and asserted identical to the DDL by the gate test below.
THRESHOLD = Decimal("1000000")

AS_OF = date(2026, 12, 9)          # the pinned evaluation date


def _clock_at(as_of: date) -> AbstractContextManager[None]:
    """P341 (the 2027-01-01 rollover class): the status VIEWS evaluate
    at the real clock while these fixtures are pinned to ``AS_OF`` —
    freeze the clock at the pin so the view reads the fixture's window
    on any future run date."""
    from contextlib import contextmanager
    from datetime import UTC, datetime
    from datetime import time as dt_time
    from unittest.mock import patch

    frozen = datetime.combine(as_of, dt_time(12, 0), tzinfo=UTC)

    @contextmanager
    def _frozen() -> Iterator[None]:
        with (
            patch.object(timezone, "localdate", return_value=as_of),
            patch.object(timezone, "now", return_value=frozen),
        ):
            yield

    return _frozen()

WINDOW_START = AS_OF - timedelta(days=365)
PROSPECTIVE_START = AS_OF - timedelta(days=90)


def _hex() -> str:
    return uuid.uuid4().hex[:6]


def _stamped_sale(
    org, contact, tax_code, account, net, gst, *, on=date(2026, 6, 15),
    document_type="SALES_INVOICE",
):
    """A base-stamped sales-side document feeding the F5 box compute at
    the tax point ``on`` (the P120 _stamped_sale pattern)."""
    doc = create_test_invoice(
        org, contact, document_type=document_type,
        issue_date=on, due_date=on + timedelta(days=30),
        status="APPROVED", total_excl=net, gst_total=gst,
        total_incl=net + gst,
        document_number=f"{document_type[:3]}-P155-{_hex()}",
        currency="SGD",
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p155",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate,
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=net, base_gst_amount=gst,
    )
    return doc


class TestTheComputeP155:
    def test_the_rolling_12m_is_the_box1_plus_box2_basis(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """An in-window APPROVED 9% sale feeds rolling_12m_taxable; an
        out-of-window sale does not; the compute is the SAME box basis
        the F5/F7 surfaces ride."""
        from apps.gst.services.turnover_monitor_service import compute_turnover

        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000.00"), Decimal("90.00"), on=date(2026, 6, 15),
        )
        # 18 months before the evaluation date — outside every window
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("500000.00"), Decimal("45000.00"), on=date(2025, 6, 1),
        )
        status = compute_turnover(org.id, as_of=AS_OF)
        assert Decimal(status["rolling_12m_taxable"]) == Decimal("1000.00"), (
            "the rolling window is the trailing 12 months — the 2025 sale "
            "outside the window must not count"
        )
        assert Decimal(status["threshold"]) == THRESHOLD

    def test_credit_notes_net_the_window(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """IRAS: the turnover is supplies NET of credit notes issued in
        the period (the F5 sign convention rides the same compute)."""
        from apps.gst.services.turnover_monitor_service import compute_turnover

        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("100000.00"), Decimal("9000.00"),
        )
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("40000.00"), Decimal("3600.00"),
            document_type="SALES_CREDIT_NOTE",
        )
        status = compute_turnover(org.id, as_of=AS_OF)
        assert Decimal(status["rolling_12m_taxable"]) == Decimal("60000.00")

    def test_the_prospective_view_is_the_annualised_run_rate(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The trailing 90-day Box1+2 × 4 — the disclosed run-rate
        annualisation (the operator's own projection stays theirs)."""
        from apps.gst.services.turnover_monitor_service import compute_turnover

        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        # 250k inside the prospective window, 100k inside the 12-month
        # window but BEFORE the 90-day window
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("250000.00"), Decimal("22500.00"), on=date(2026, 11, 1),
        )
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("100000.00"), Decimal("9000.00"), on=date(2026, 2, 1),
        )
        status = compute_turnover(org.id, as_of=AS_OF)
        assert Decimal(status["rolling_12m_taxable"]) == Decimal("350000.00")
        assert Decimal(status["prospective_annualized"]) == Decimal("1000000.00")


class TestTheLevelMatrixP155:
    """The DDL's own vocabulary, the P182 statutory mapping: CRITICAL at
    the completed-CY turnover strictly > 1m (the statutory suite's own
    rows), WARNING at the declared forecast strictly > 1m, WATCH at
    the run-rate/forecast >= 80% (the audit's notify band), NONE
    below. The rows below pin the run-rate band + the informational
    posture; the retired-driver rows flipped in-step (the P182 note)."""

    def _status(self, org, **kwargs):
        from apps.gst.services.turnover_monitor_service import compute_turnover

        return compute_turnover(org.id, as_of=AS_OF, **kwargs)

    def test_below_the_band_is_none(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("100000.00"), Decimal("9000.00"),
        )
        status = self._status(org)
        assert status["alert_level"] == "NONE"

    def test_eighty_percent_is_watch(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("800000.00"), Decimal("72000.00"),
        )
        status = self._status(org)
        # P182: the run-rate drives the notify band — the rolling pct
        # carries the 80% line (the statutory CY pct reads zero: the
        # 2026-dated sale never reaches the completed-2025 basis)
        assert Decimal(status["rolling_pct"]) == Decimal("80.00")
        assert Decimal(status["retrospective_pct"]) == Decimal("0.00")
        assert status["alert_level"] == "WATCH"

    def test_prospective_at_100_is_warning(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """250k in the trailing quarter annualises to exactly 100% — the
        disclosed run-rate (P182: informational only). The trailing
        ×4 annualisation NO LONGER fires the WARNING band: the
        statutory WARNING driver is the operator's declared forecast
        (none declared here) — the pre-P182 row pinned WARNING."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("250000.00"), Decimal("22500.00"), on=date(2026, 11, 1),
        )
        status = self._status(org)
        assert Decimal(status["prospective_annualized"]) == Decimal("1000000.00")
        assert Decimal(status["rolling_pct"]) == Decimal("25.00")
        assert status["forecast"] is None
        assert status["alert_level"] == "NONE"  # P182: no declaration, no WARNING

    def test_retrospective_at_100_is_critical(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """S$1M in the trailing 12 months — the run-rate band at exactly
        100% (P182: the notify band, never the statutory driver — a
        mid-year rolling crossing is WATCH, the CRITICAL driver is the
        completed calendar year; the pre-P182 row pinned CRITICAL at
        the inclusive >= on the rolling pct)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000000.00"), Decimal("90000.00"), on=date(2026, 3, 1),
        )
        status = self._status(org)
        assert Decimal(status["rolling_pct"]) == Decimal("100.00")
        assert status["alert_level"] == "WATCH"

    def test_the_registered_org_is_informational_only(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The conftest org is gst_registered — the monitor's target
        class is the unregistered org (the DDL comment's own scope);
        the compute still works, flagged monitored=False (the
        run-rate band still computes — the evidence is information
        for the registered org)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1200000.00"), Decimal("108000.00"),
        )
        status = self._status(org)
        assert status["monitored"] is False
        assert status["alert_level"] == "WATCH"  # P182: the run-rate band

        org.gst_registered = False
        org.save(update_fields=["gst_registered"])
        status = self._status(org)
        assert status["monitored"] is True


class TestTheSnapshotP155:
    def test_record_is_an_upsert_on_the_unique(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """UNIQUE(org_id, snapshot_date): a same-day re-record updates
        the row, never duplicates it (P182: the row now lands the
        statutory basis + the informational run-rate — the
        threshold_pct column carries the STATUTORY pct)."""
        from apps.core.models import ThresholdSnapshot
        from apps.gst.services.turnover_monitor_service import record_snapshot

        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("810000.00"), Decimal("72900.00"),
        )
        first = record_snapshot(org.id, as_of=AS_OF)
        assert first.alert_level == "WATCH"
        # P182: the 2026-dated sale rides the run-rate only — the
        # statutory CY2025 basis reads zero and threshold_pct (the
        # statutory pct) follows; the run-rate's 81% drives the WATCH
        assert Decimal(first.rolling_12m_revenue) == Decimal("810000.0000")
        assert Decimal(first.statutory_cy_revenue) == Decimal("0.0000")
        assert Decimal(first.threshold_pct) == Decimal("0.00")
        assert first.forecast_amount is None
        # the day's figures move (a late sale lands) — the same-day
        # re-record updates the row
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("300000.00"), Decimal("27000.00"), on=date(2026, 10, 1),
        )
        second = record_snapshot(org.id, as_of=AS_OF)
        assert second.id == first.id, "the same-day record is an UPDATE"
        assert ThresholdSnapshot.objects.filter(org=org).count() == 1
        assert Decimal(second.rolling_12m_revenue) == Decimal("1110000.0000")
        assert Decimal(second.threshold_pct) == Decimal("0.00")
        # P182: the 1.11m run-rate rides the notify band — never the
        # pre-P182 CRITICAL (the statutory driver is the completed CY)
        assert second.alert_level == "WATCH"

    def test_the_audit_trigger_lands_the_row(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The remedy's '+ audit row' half: the DB trigger
        (trg_audit_threshold_snapshot) writes audit.event_log — the
        snapshot is compliance evidence, its trail is statutory."""
        from apps.core.models import AuditEventLog
        from apps.gst.services.turnover_monitor_service import record_snapshot

        org = test_organisation
        before = AuditEventLog.objects.filter(
            entity_table="threshold_snapshot"
        ).count()
        record_snapshot(org.id, as_of=AS_OF)
        after = AuditEventLog.objects.filter(
            entity_table="threshold_snapshot"
        ).count()
        assert after > before, "the DB audit trigger must land the row"

    def test_the_sweep_targets_unregistered_orgs_only(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The beat cadence's own scope: the monitor rows mint for the
        non-registered orgs (the DDL comment's 'non-GST-registered
        businesses'); a registered org stays out of the sweep."""
        from apps.core.models import ThresholdSnapshot
        from apps.gst.services.turnover_monitor_service import (
            record_all_org_snapshots,
        )

        unregistered = Organisation.objects.create(
            name=f"Unregistered {uuid.uuid4().hex[:6]}",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
            gst_registered=False,
        )
        registered = test_organisation  # gst_registered=True
        recorded = record_all_org_snapshots(as_of=AS_OF)
        assert recorded >= 1
        orgs_recorded = list(
            ThresholdSnapshot.objects.filter(snapshot_date=AS_OF)
            .values_list("org_id", flat=True)
        )
        assert unregistered.id in orgs_recorded
        assert registered.id not in orgs_recorded

    def test_the_beat_task_exercises_the_sweep(
        self, test_organisation: Organisation
    ) -> None:
        """The @shared_task wrapper (the P102 PDPA precedent — the
        testing settings' eager mode runs .delay() inline): the task
        carries no logic of its own; it returns the sweep's count."""
        from apps.core.models import ThresholdSnapshot
        from apps.gst.tasks import record_turnover_snapshots

        unregistered = Organisation.objects.create(
            name=f"Beat org {uuid.uuid4().hex[:6]}",
            entity_type="PRIVATE_LIMITED",
            base_currency="SGD",
            gst_registered=False,
        )
        recorded = record_turnover_snapshots.delay()
        assert recorded.result >= 1
        assert ThresholdSnapshot.objects.filter(org=unregistered).count() == 1


class TestTheViewsP155:
    def test_the_status_read(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """GET /gst/turnover-status/ — the live compute + the latest
        snapshot; a read-only surface (the P144 doctrine)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("900000.00"), Decimal("81000.00"),
        )
        with _clock_at(AS_OF):
            response = auth_client.get(
                f"/api/v1/{org.id}/gst/turnover-status/"
            )
        assert response.status_code == 200, response.content
        body = response.json()
        assert body["alert_level"] == "WATCH"
        # P182: the 2026-dated 900k sale rides the run-rate (90% — the
        # notify band); the statutory CY2025 pct reads zero
        assert Decimal(body["rolling_pct"]) == Decimal("90.00")
        assert Decimal(body["retrospective_pct"]) == Decimal("0.00")

    def test_the_status_read_refuses_the_outsider(
        self, api_client: APIClient, test_organisation: Organisation
    ) -> None:
        """The org-scoped read is member-only (IsOrgMember)."""
        response = api_client.get(
            f"/api/v1/{test_organisation.id}/gst/turnover-status/"
        )
        assert response.status_code in (401, 403)

    def test_the_record_endpoint_lands_the_snapshot(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        """POST /gst/turnover-snapshots/ — the CanFileGST surface (the
        conftest Owner carries it); returns the row + the compute."""
        from apps.core.models import ThresholdSnapshot

        org = test_organisation
        response = auth_client.post(
            f"/api/v1/{org.id}/gst/turnover-snapshots/"
        )
        assert response.status_code in (200, 201), response.content
        body = response.json()
        assert body["snapshot"]["alert_level"] == "NONE"
        assert ThresholdSnapshot.objects.filter(org=org).count() == 1
