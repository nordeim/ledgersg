"""P182 / audit 2's H-02 — the registration monitor's statutory basis.

The gap (validated at source at ``a905fcf5``, the P181 forward register's
own registered head): the P155 monitor rides a ROLLING 365-day window with
``>=`` triggers and a trailing-90-day x4 annualisation as the prospective
WARNING driver. IRAS's tests are different in all four dimensions:

- the retrospective basis is the completed CALENDAR YEAR (1 Jan - 31 Dec),
  strictly ``more than`` S$1m, with the application window closing
  30 January (audit report 2, H-02: "IRAS's retrospective period is
  1 Jan-31 Dec with application 1-30 Jan");
- capital-asset sales are EXCLUDED from registration turnover (the
  monitor reuses F5 Box 1 + Box 2 without the distinction);
- the prospective test is the operator's own EVIDENCED expectation
  (the signed-contracts class), never a platform extrapolation (the
  P155 refusal-to-invent doctrine);
- the rolling run-rate is informational only.

The design (ADR-P182, ``docs/ADR-P182-registration-monitor-statutory-basis.md``):

- the statutory read is the calendar year preceding ``as_of`` —
  ``basis_year = as_of.year - 1`` — capital-asset-excluded;
- the capital-asset exclusion rides the existing COA: sales lines posted
  to FIXED_ASSET-sub-typed GL accounts (1510/1520/1530 in the seed chart);
- the forecast is the P157 policy key ``gst_registration_forecast`` —
  the operator's declaration (amount + REQUIRED evidence basis + an
  effective window), validated through the registry, audit-triggered;
- the levels: CRITICAL at statutory ``>`` 1m (+ the 30-January deadline
  + the overdue state), WARNING at the declared forecast ``>`` 1m
  (strict, effective), WATCH at the run-rate/forecast ``>=`` 80% band,
  NONE otherwise — the DDL's own four-level vocabulary unchanged.

The schema rung v1.2.51 (ADDITIVE-ONLY): ``gst.threshold_snapshot`` gains
``statutory_cy_revenue`` + ``forecast_amount``; the census holds at
129/39/34 (no new tables, no new policies).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import (
    Account,
    AccountSubType,
    InvoiceLine,
    ThresholdSnapshot,
)
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from collections.abc import Iterator
    from contextlib import AbstractContextManager

    from rest_framework.test import APIClient

    from apps.core.models import Organisation, TaxCode

pytestmark = pytest.mark.django_db

THRESHOLD = Decimal("1000000")

AS_OF = date(2026, 12, 9)          # the pinned evaluation date
BASIS_YEAR = 2025                    # the completed calendar year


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



def _hex() -> str:
    return uuid.uuid4().hex[:6]


def _stamped_sale(
    org, contact, tax_code, account, net, gst, *, on=date(2025, 6, 15),
    document_type="SALES_INVOICE",
):
    """A base-stamped sales-side document feeding the reads at the tax
    point ``on`` (the p155 _stamped_sale pattern, pinned to the statutory
    CY2025 by default)."""
    doc = create_test_invoice(
        org, contact, document_type=document_type,
        issue_date=on, due_date=on + timedelta(days=30),
        status="APPROVED", total_excl=net, gst_total=gst,
        total_incl=net + gst,
        document_number=f"{document_type[:3]}-P182-{_hex()}",
        currency="SGD",
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p182",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate,
        line_amount=net, gst_amount=gst, total_amount=net + gst,
        base_line_amount=net, base_gst_amount=gst,
    )
    return doc


def _fixed_asset_account(org):
    """A FIXED_ASSET-sub-typed GL account — the capital-asset exclusion's
    own anchor (the seed chart's 1510/1520/1530 vocabulary)."""
    sub = AccountSubType.objects.get(code="FIXED_ASSET")
    account, _ = Account.objects.get_or_create(
        org=org, code="1530",
        defaults={
            "name": f"Computer Equipment P182 {_hex()}",
            "account_type": "ASSET",
            "account_sub_type": sub,
        },
    )
    return account


def _fixed_asset_sale(
    org, contact, tax_code, net, gst, *, on=date(2025, 6, 15),
    document_type="SALES_INVOICE",
):
    """A capital-asset sale — the line posted against the FIXED_ASSET
    account (excluded from registration turnover, NOT from the F5
    boxes)."""
    return _stamped_sale(
        org, contact, tax_code, _fixed_asset_account(org), net, gst,
        on=on, document_type=document_type,
    )


def _declare_forecast(
    org,
    amount="1500000.00",
    basis="signed contracts dated 2025-11-30 (copy on file)",
    effective_from="2026-01-01",
    effective_to="2026-12-31",
):
    """The declaration seam — the P157 registry's third key, written
    through the production path (the DB audit trigger lands the row)."""
    from apps.core.services.org_policy_service import set_policy

    row, _stamped = set_policy(
        org,
        "gst_registration_forecast",
        {
            "forecast_12m_amount": amount,
            "basis": basis,
            "effective_from": effective_from,
            "effective_to": effective_to,
        },
    )
    return row


def _status(org, as_of=AS_OF):
    from apps.gst.services.turnover_monitor_service import compute_turnover

    return compute_turnover(org.id, as_of=as_of)


class TestTheStatutoryRetrospectiveP182:
    """IRAS's retrospective test: the completed calendar year, strictly
    ``more than`` S$1m, the application window closing 30 January."""

    def test_exactly_one_million_is_not_critical(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """S$1,000,000.00 of completed-CY turnover is exactly at the
        threshold — IRAS's test is 'more than', the strict boundary."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000000.00"), Decimal("90000.00"), on=date(2025, 6, 15),
        )
        status = _status(org)
        assert Decimal(status["statutory_cy_taxable"]) == Decimal("1000000.00")
        assert Decimal(status["retrospective_pct"]) == Decimal("100.00")
        assert status["alert_level"] != "CRITICAL"
        assert status["alert_level"] == "NONE"

    def test_one_cent_over_is_critical_with_the_january_deadline(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """S$1,000,000.01 crosses the strict line; the CRITICAL alert
        carries the application deadline — 30 January of the following
        year — and the overdue state when as_of is past it."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000000.01"), Decimal("90000.00"), on=date(2025, 6, 15),
        )
        status = _status(org)
        assert status["alert_level"] == "CRITICAL"
        assert status["basis_year"] == BASIS_YEAR
        assert status["application_deadline"] == "2026-01-30"
        assert status["overdue"] is True  # as_of 2026-12-09 is past it

        # the same crossing evaluated inside the window: not overdue
        in_window = _status(org, as_of=date(2026, 1, 15))
        assert in_window["alert_level"] == "CRITICAL"
        assert in_window["application_deadline"] == "2026-01-30"
        assert in_window["overdue"] is False

    def test_the_basis_flips_at_the_year_boundary(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The completed-CY window rolls 2025 -> 2026 on 1 January: the
        basis is the FULL calendar year (1 Jan - 31 Dec), and a 2026
        sale that never fed the 2025 basis becomes the statutory
        evidence the moment the year completes."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1200000.00"), Decimal("108000.00"), on=date(2026, 6, 1),
        )
        # 31 Dec 2026: the completed year is still 2025 (the 2026 sale
        # is in-window for the rolling run-rate but NOT statutory)
        at_year_end = _status(org, as_of=date(2026, 12, 31))
        assert at_year_end["basis_year"] == 2025
        assert Decimal(at_year_end["statutory_cy_taxable"]) == Decimal("0.00")
        assert at_year_end["alert_level"] in ("WATCH", "NONE")  # 1.2m rolling >= 80%
        # 1 Jan 2027: the completed year flips to 2026 — the sale is
        # now the statutory evidence with the 2027 deadline
        at_year_start = _status(org, as_of=date(2027, 1, 1))
        assert at_year_start["basis_year"] == 2026
        assert Decimal(at_year_start["statutory_cy_taxable"]) == Decimal("1200000.00")
        assert at_year_start["alert_level"] == "CRITICAL"
        assert at_year_start["application_deadline"] == "2027-01-30"

    def test_the_zeroed_sale_of_2025_reaches_the_statutory_basis(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The statutory read covers the whole completed calendar year —
        a 2025 sale that sits OUTSIDE the rolling 12-month window is
        still the statutory evidence (the p155 module's own out-of-window
        fixture)."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1200000.00"), Decimal("108000.00"), on=date(2025, 6, 1),
        )
        status = _status(org)
        assert Decimal(status["statutory_cy_taxable"]) == Decimal("1200000.00")
        assert Decimal(status["rolling_12m_taxable"]) == Decimal("0.00")
        assert status["alert_level"] == "CRITICAL"


class TestTheCapitalAssetExclusionP182:
    """IRAS: capital-asset sales are excluded from registration
    turnover — but NOT from the F5 boxes (the return's own statute)."""

    def test_the_equipment_only_crossing_is_not_critical(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """A S$1.2m office-equipment sale (the FIXED_ASSET account)
        does not create a registration liability; the excluded amount
        is disclosed, never silently dropped."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _fixed_asset_sale(
            org, contact, test_tax_codes["SR"],
            Decimal("1200000.00"), Decimal("108000.00"), on=date(2025, 6, 15),
        )
        status = _status(org)
        assert Decimal(status["statutory_cy_taxable"]) == Decimal("0.00")
        assert Decimal(status["capital_assets_excluded"]) == Decimal("1200000.00")
        assert status["alert_level"] == "NONE"

    def test_the_sale_still_feeds_the_f5_boxes(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The exclusion is registration-specific: the same sale rides
        Box 1 (and its GST Box 6) in the F5 compute — one sale, two
        statutes."""
        from apps.gst.services.calculation_service import GSTCalculationService

        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _fixed_asset_sale(
            org, contact, test_tax_codes["SR"],
            Decimal("1200000.00"), Decimal("108000.00"), on=date(2025, 6, 15),
        )
        boxes = GSTCalculationService.get_f5_box_amounts(
            org.id, "2025-01-01", "2025-12-31"
        )
        assert Decimal(boxes["box1"]) == Decimal("1200000.00")
        assert Decimal(boxes["box6"]) == Decimal("108000.00")

    def test_the_mixed_case_excludes_only_the_equipment(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """S$700k trade + S$600k equipment (both in the completed CY):
        the statutory basis is the trade alone; the excluded amount is
        disclosed, never silently dropped."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("700000.00"), Decimal("63000.00"), on=date(2025, 3, 1),
        )
        _fixed_asset_sale(
            org, contact, test_tax_codes["SR"],
            Decimal("600000.00"), Decimal("54000.00"), on=date(2025, 6, 15),
        )
        status = _status(org)
        assert Decimal(status["statutory_cy_taxable"]) == Decimal("700000.00")
        assert Decimal(status["capital_assets_excluded"]) == Decimal("600000.00")
        assert Decimal(status["rolling_12m_taxable"]) == Decimal("0.00")
        assert status["alert_level"] == "NONE"

    def test_the_run_rate_excludes_the_equipment_too(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """A one-off equipment sale inside the rolling window must not
        inflate the run-rate's notify band either — the exclusion is
        the monitor's own basis, both reads ride it."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _fixed_asset_sale(
            org, contact, test_tax_codes["SR"],
            Decimal("900000.00"), Decimal("81000.00"), on=date(2026, 6, 15),
        )
        status = _status(org)
        assert Decimal(status["rolling_12m_taxable"]) == Decimal("0.00")
        assert Decimal(status["rolling_pct"]) == Decimal("0.00")
        assert status["alert_level"] == "NONE"


class TestTheProspectiveBasisP182:
    """IRAS's prospective test: the operator's own evidenced
    expectation, declared — never a platform extrapolation."""

    def test_the_mid_year_rolling_crossing_never_fires_the_statutory_bands(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """A mid-year rolling 1.2m crossing with NO declared forecast:
        the run-rate is disclosed information — the notify band at
        most, never the statutory levels."""
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1200000.00"), Decimal("108000.00"), on=date(2026, 6, 15),
        )
        status = _status(org)
        assert Decimal(status["rolling_12m_taxable"]) == Decimal("1200000.00")
        assert Decimal(status["rolling_pct"]) == Decimal("120.00")
        assert status["alert_level"] == "WATCH"
        assert status["forecast"] is None
        # the June sale sits outside the trailing quarter — the
        # disclosed annualisation reads zero (information only)
        assert Decimal(status["prospective_annualized"]) == Decimal("0.00")

    def test_the_declared_forecast_with_no_trailing_sales_is_warning(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The signed-contract class: a declared S$1.5m forecast with
        zero trailing sales fires the prospective liability warning —
        the evidence is the operator's own declaration."""
        org = test_organisation
        _declare_forecast(org)
        status = _status(org)
        assert status["alert_level"] == "WARNING"
        assert status["forecast"] is not None
        assert Decimal(status["forecast"]["amount"]) == Decimal("1500000.00")
        assert Decimal(status["forecast"]["pct"]) == Decimal("150.00")
        assert "signed contracts" in status["forecast"]["basis"]
        assert Decimal(status["prospective_pct"]) == Decimal("150.00")
        assert Decimal(status["statutory_cy_taxable"]) == Decimal("0.00")

    def test_the_expired_forecast_is_ignored(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """A declaration whose effective window closed before as_of is
        no evidence — the level falls back to the run-rate band."""
        org = test_organisation
        _declare_forecast(
            org, effective_from="2025-01-01", effective_to="2025-12-31"
        )
        status = _status(org)
        assert status["forecast"] is None
        assert status["alert_level"] == "NONE"

    def test_the_forecast_exactly_at_the_threshold_is_not_warning(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The strict boundary: a declared forecast of exactly
        S$1,000,000 does not cross IRAS's 'more than' line — the notify
        band catches it."""
        org = test_organisation
        _declare_forecast(org, amount="1000000.00")
        status = _status(org)
        assert status["alert_level"] == "WATCH"
        assert Decimal(status["prospective_pct"]) == Decimal("100.00")

    def test_the_forecast_declaration_is_validator_checked(
        self, test_organisation: Organisation
    ) -> None:
        """The typed refusals: the evidence basis is REQUIRED (the
        refusal-to-invent gate), the amount is money, the window is
        ordered and at most a 12-month expectation."""
        from apps.core.services.org_policy_service import set_policy
        from common.exceptions import ValidationError

        org = test_organisation
        with pytest.raises(ValidationError):
            set_policy(
                org, "gst_registration_forecast",
                {"forecast_12m_amount": "1500000.00",
                 "effective_from": "2026-01-01", "effective_to": "2026-12-31"},
            )  # the basis note is MISSING
        with pytest.raises(ValidationError):
            set_policy(
                org, "gst_registration_forecast",
                {"forecast_12m_amount": "fifteen hundred",
                 "basis": "signed contracts",
                 "effective_from": "2026-01-01", "effective_to": "2026-12-31"},
            )  # the amount is not money
        with pytest.raises(ValidationError):
            set_policy(
                org, "gst_registration_forecast",
                {"forecast_12m_amount": "1500000.00",
                 "basis": "signed contracts",
                 "effective_from": "2026-12-31", "effective_to": "2026-01-01"},
            )  # the window is inverted
        with pytest.raises(ValidationError):
            set_policy(
                org, "gst_registration_forecast",
                {"forecast_12m_amount": "1500000.00",
                 "basis": "signed contracts",
                 "effective_from": "2025-01-01", "effective_to": "2027-01-01"},
            )  # the span exceeds the 12-month expectation window


class TestTheSnapshotP182:
    """The evidence row: the upsert now writes the statutory basis and
    the forecast that drove the level."""

    def test_the_upsert_writes_the_statutory_columns(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1200000.00"), Decimal("108000.00"), on=date(2025, 3, 1),
        )
        _declare_forecast(org)
        from apps.gst.services.turnover_monitor_service import record_snapshot

        first = record_snapshot(org.id, as_of=AS_OF)
        assert first.alert_level == "CRITICAL"
        assert Decimal(first.statutory_cy_revenue) == Decimal("1200000.00")
        assert Decimal(first.threshold_pct) == Decimal("120.00")
        assert Decimal(first.forecast_amount) == Decimal("1500000.00")
        assert Decimal(first.rolling_12m_revenue) == Decimal("0.00")

        # the same-day re-record is still an UPDATE on the UNIQUE
        second = record_snapshot(org.id, as_of=AS_OF)
        assert second.id == first.id
        assert ThresholdSnapshot.objects.filter(org=org).count() == 1

    def test_the_snapshot_forecast_column_is_null_without_a_declaration(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        org = test_organisation
        from apps.gst.services.turnover_monitor_service import record_snapshot

        row = record_snapshot(org.id, as_of=AS_OF)
        assert row.forecast_amount is None
        assert Decimal(row.statutory_cy_revenue) == Decimal("0.00")
        assert row.alert_level == "NONE"


class TestTheDDLRungP182:
    """Schema rung v1.2.51 — the two additive columns on
    gst.threshold_snapshot (the census holds: no new tables/policies)."""

    def test_the_columns_exist_at_the_live_schema(self) -> None:
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = 'gst'
                  AND table_name = 'threshold_snapshot'
                  AND column_name IN ('statutory_cy_revenue', 'forecast_amount')
                ORDER BY column_name
                """
            )
            rows = cursor.fetchall()
        assert len(rows) == 2, "the v1.2.51 rung's two columns must exist"
        by_name = {r[0]: r for r in rows}
        assert by_name["statutory_cy_revenue"][1] == "numeric"
        assert by_name["statutory_cy_revenue"][2] == "NO"
        assert by_name["forecast_amount"][1] == "numeric"
        assert by_name["forecast_amount"][2] == "YES"

    def test_the_schema_file_pins_the_rung(self) -> None:
        """The header's version pin (the repin family's own
        convention)."""
        from pathlib import Path

        schema = Path(__file__).resolve().parents[2] / "database_schema.sql"
        text = schema.read_text(encoding="utf-8")
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 45/150: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 45/150).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 45/150 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in text
        # the rung's own columns are in the CREATE TABLE block
        assert "statutory_cy_revenue" in text
        assert "forecast_amount" in text


class TestTheViewP182:
    """The turnover-status read carries the statutory payload (the API
    guide's 3.97.0 contract) and the forecast declaration rides the
    P157 policy surface."""

    def test_the_status_read_carries_the_statutory_keys(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        _stamped_sale(
            org, contact, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("1000000.01"), Decimal("90000.00"), on=date(2025, 6, 15),
        )
        with _clock_at(AS_OF):
            response = auth_client.get(
                f"/api/v1/{org.id}/gst/turnover-status/"
            )
        assert response.status_code == 200, response.content
        body = response.json()
        assert body["basis_year"] == BASIS_YEAR
        assert Decimal(body["statutory_cy_taxable"]) == Decimal("1000000.01")
        assert body["alert_level"] == "CRITICAL"
        assert body["application_deadline"] == "2026-01-30"
        assert body["overdue"] is True
        assert "capital_assets_excluded" in body
        assert "rolling_pct" in body
        assert "statutory_basis" in body

    def test_the_forecast_declaration_rides_the_policy_surface(
        self, auth_client: APIClient, test_organisation: Organisation
    ) -> None:
        """PUT /settings/policies/gst_registration_forecast/ — the
        CanManageOrg-gated declaration (the P157 registry's third key):
        the valid payload lands, the round-trip reads back, the value
        shape carries the evidence basis."""
        org = test_organisation
        payload = {
            "forecast_12m_amount": "1500000.00",
            "basis": "signed contracts dated 2025-11-30 (copy on file)",
            "effective_from": "2026-01-01",
            "effective_to": "2026-12-31",
        }
        response = auth_client.put(
            f"/api/v1/{org.id}/settings/policies/gst_registration_forecast/",
            data=payload, content_type="application/json",
        )
        assert response.status_code == 200, response.content
        body = response.json()
        assert body["setting_key"] == "gst_registration_forecast"
        value = body["setting_value"]
        assert Decimal(value["forecast_12m_amount"]) == Decimal("1500000.00")
        assert "signed contracts" in value["basis"]
        assert "declared_at" in value
