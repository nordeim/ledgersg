"""P155 / Leg A — the GST-registration turnover monitor (audit 2's M-07).

The problem (validated at source at ``ac594185``): the DDL has been
staged since the P124 audit-coverage rung — ``gst.threshold_snapshot``
(schema:948) with its ``UNIQUE(org_id, snapshot_date)``, the S$1M
``threshold_amount`` default, the ``NONE/WATCH/WARNING/CRITICAL`` alert
vocabulary and its own DB audit trigger — but NO model, NO service, NO
view and NO task ever existed. A growing SMB can cross the IRAS
registration liability unknowingly; the audit calls this "the
highest-value compliance automation for the platform's target segment".

The design (NO schema rung — the DDL is the contract):

- ``compute_turnover`` — the READ: the rolling 12-month taxable
  turnover (Box 1 + Box 2 — standard-rated + zero-rated supplies, the
  IRAS taxable-turnover basis) via the SAME audited F5 box compute the
  F7 proposal rides (one implementation, one truth) + the prospective
  view (the trailing 90-day run rate annualised × 4);
- the alert mapping per the DDL's own vocabulary — CRITICAL at
  retrospective ≥ 100% (the liability crossed on actual evidence — the
  IRAS 30-day clock), WARNING at prospective ≥ 100% (the
  expected-liability rule), WATCH at either ≥ 80% (the audit's notify
  band), NONE otherwise;
- ``record_snapshot`` — the upsert on the UNIQUE (same-day re-records
  update, never duplicate); the audit trigger lands the audit row the
  remedy demands;
- ``record_all_org_snapshots`` — the sweep for the monthly beat task
  (the "automated" half), targeting non-registered orgs (the DDL
  comment's own scope).
"""

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.core.models import InvoiceLine, Organisation
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

# The IRAS compulsory-registration threshold — the DDL's own default
# (gst.threshold_snapshot.threshold_amount NUMERIC(12,4) DEFAULT
# 1000000.0000); restated as the service's named constant (the P100
# doctrine) and asserted identical to the DDL by the gate test below.
THRESHOLD = Decimal("1000000")

AS_OF = date(2026, 12, 9)          # the pinned evaluation date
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
        self, test_organisation, test_accounts, test_tax_codes
    ):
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
        self, test_organisation, test_accounts, test_tax_codes
    ):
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
        self, test_organisation, test_accounts, test_tax_codes
    ):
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
    """The DDL's own vocabulary: CRITICAL at retrospective >= 100%
    (actual evidence — the 30-day clock), WARNING at prospective >=
    100% (the expected-liability rule), WATCH at either >= 80% (the
    audit's notify band), NONE below."""

    def _status(self, org, **kwargs):
        from apps.gst.services.turnover_monitor_service import compute_turnover

        return compute_turnover(org.id, as_of=AS_OF, **kwargs)

    def test_below_the_band_is_none(
        self, test_organisation, test_accounts, test_tax_codes
    ):
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("100000.00"), Decimal("9000.00"),
        )
        status = self._status(org)
        assert status["alert_level"] == "NONE"

    def test_eighty_percent_is_watch(
        self, test_organisation, test_accounts, test_tax_codes
    ):
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("800000.00"), Decimal("72000.00"),
        )
        status = self._status(org)
        assert Decimal(status["retrospective_pct"]) == Decimal("80.00")
        assert status["alert_level"] == "WATCH"

    def test_prospective_at_100_is_warning(
        self, test_organisation, test_accounts, test_tax_codes
    ):
        """250k in the trailing quarter annualises to exactly 100% —
        the expected-liability band, while the 12-month evidence
        (25%) stays under the line."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("250000.00"), Decimal("22500.00"), on=date(2026, 11, 1),
        )
        status = self._status(org)
        assert Decimal(status["prospective_pct"]) == Decimal("100.00")
        assert Decimal(status["retrospective_pct"]) == Decimal("25.00")
        assert status["alert_level"] == "WARNING"

    def test_retrospective_at_100_is_critical(
        self, test_organisation, test_accounts, test_tax_codes
    ):
        """S$1M in the trailing 12 months — the compulsory-registration
        evidence itself; the actual basis outranks the projected one."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000000.00"), Decimal("90000.00"), on=date(2026, 3, 1),
        )
        status = self._status(org)
        assert Decimal(status["retrospective_pct"]) == Decimal("100.00")
        assert status["alert_level"] == "CRITICAL"

    def test_the_registered_org_is_informational_only(
        self, test_organisation, test_accounts, test_tax_codes
    ):
        """The conftest org is gst_registered — the monitor's target
        class is the unregistered org (the DDL comment's own scope);
        the compute still works, flagged monitored=False."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1200000.00"), Decimal("108000.00"),
        )
        status = self._status(org)
        assert status["monitored"] is False
        assert status["alert_level"] == "CRITICAL"  # the evidence is the evidence

        org.gst_registered = False
        org.save(update_fields=["gst_registered"])
        status = self._status(org)
        assert status["monitored"] is True


class TestTheSnapshotP155:
    def test_record_is_an_upsert_on_the_unique(
        self, test_organisation, test_accounts, test_tax_codes
    ):
        """UNIQUE(org_id, snapshot_date): a same-day re-record updates
        the row, never duplicates it."""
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
        assert Decimal(first.threshold_pct) == Decimal("81.00")
        # the day's figures move (a late sale lands) — the same-day
        # re-record updates the row
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("300000.00"), Decimal("27000.00"), on=date(2026, 10, 1),
        )
        second = record_snapshot(org.id, as_of=AS_OF)
        assert second.id == first.id, "the same-day record is an UPDATE"
        assert ThresholdSnapshot.objects.filter(org=org).count() == 1
        assert Decimal(second.threshold_pct) == Decimal("111.00")
        assert second.alert_level == "CRITICAL"

    def test_the_audit_trigger_lands_the_row(
        self, test_organisation, test_accounts, test_tax_codes
    ):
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
        self, test_organisation, test_accounts, test_tax_codes
    ):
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
        self, test_organisation
    ):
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
        self, auth_client, test_organisation, test_accounts, test_tax_codes
    ):
        """GET /gst/turnover-status/ — the live compute + the latest
        snapshot; a read-only surface (the P144 doctrine)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("900000.00"), Decimal("81000.00"),
        )
        response = auth_client.get(
            f"/api/v1/{org.id}/gst/turnover-status/"
        )
        assert response.status_code == 200, response.content
        body = response.json()
        assert body["alert_level"] == "WATCH"
        assert Decimal(body["retrospective_pct"]) == Decimal("90.00")

    def test_the_status_read_refuses_the_outsider(
        self, api_client, test_organisation
    ):
        """The org-scoped read is member-only (IsOrgMember)."""
        response = api_client.get(
            f"/api/v1/{test_organisation.id}/gst/turnover-status/"
        )
        assert response.status_code in (401, 403)

    def test_the_record_endpoint_lands_the_snapshot(
        self, auth_client, test_organisation
    ):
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
