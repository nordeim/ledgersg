"""P203 / the ADR-P202 execution contract (steps 3-4) — the RC and OVR
assessors, the regime-aware dispatch, and the turnover-status class
bodies.

The statutory basis (cited-then-coded, re-verified this cycle — NEVER
invented):

- **RC** — IRAS e-Tax Guide *GST: Reverse Charge* (10th ed.) §10.1.1 /
  §4.1.8: the imported services and LVG within the scope of reverse
  charge exceed **S$1M in a 12-month period** — the retrospective
  basis sums the **calendar year** (1 Jan - 31 Dec, §10.1.1(a)); the
  prospective basis is the operator's own expectation (§10.1.1(b)).
  The assessable: the purchase-typed documents flagged
  ``IMPORTED_SERVICE``/``IMPORTED_LVG`` whose counterparty carries NO
  SG GST registration (the ADR §2's own counterparty test).
- **OVR** — the OVR remote-services guide §2.1: the supplier belonging
  outside Singapore registers when its **global turnover exceeds
  S$1M** AND its **B2C supplies of remote services/LVG to customers
  belonging in Singapore exceed S$100K** — B2C is §3.2 verbatim ("a
  non-GST registered customer, which includes non-GST registered
  individuals and businesses"). The global figure is operator-DECLARED
  (the P182 refusal-to-invent doctrine — the platform never computes
  the number it cannot see).

The box mapping (the ADR's implementation-time gate, VERIFIED against
the 10th edition §11.1.1): the imported-services/LVG value → **Box 1,
Box 5 and Box 14**; the self-accounted output tax → **Box 6**; the
claimable input tax → **Box 7**; the unpaid-invoice recovery →
**Box 7 + Box 11** (§11.2). The F5 compute already renders
``is_reverse_charge`` rows in exactly this shape (P95/A02) — THIS
WAVE TOUCHES NO BOX ARITHMETIC; the regime only changes WHAT feeds
the boxes.

The schema rung v1.2.60 (ADD COLUMN ONLY x2): the census HOLDS at
42/141. The monitors are READS (the P182 service's own conventions);
the snapshot rows stay the domestic monitor's evidence store (the
first cut's YAGNI rider — registered forward).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone

from apps.core.models import InvoiceLine, Organisation
from apps.gst.services.regime_monitor_service import (
    compute_registration_liability,
)
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from collections.abc import Iterator
    from contextlib import AbstractContextManager

    from rest_framework.test import APIClient

    from apps.core.models import Account, AppUser, Contact, TaxCode
    from apps.core.models import Organisation as OrgT

pytestmark = pytest.mark.django_db

RC_THRESHOLD = Decimal("1000000")
OVR_B2C_THRESHOLD = Decimal("100000")
OVR_GLOBAL_THRESHOLD = Decimal("1000000")

AS_OF = date(2026, 12, 13)          # the pinned evaluation date (this cycle)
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


def _flagged_purchase(
    org: OrgT,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    *,
    on: date = date(2025, 6, 15),
    supply_class: str = "IMPORTED_SERVICE",
    document_type: str = "PURCHASE_INVOICE",
    tax_point: date | None = None,
) -> None:
    """A flagged purchase-side document feeding the RC assessable at
    the tax point ``on`` (the p182 _stamped_sale pattern, the purchase
    side)."""
    doc = create_test_invoice(
        org, contact, document_type=document_type,
        issue_date=on, due_date=on + timedelta(days=30),
        status="APPROVED", total_excl=net, gst_total=Decimal("0.00"),
        total_incl=net,
        document_number=f"{document_type[:3]}-P203-{_hex()}",
        currency="SGD", supply_class=supply_class,
    )
    if tax_point is not None:
        doc.tax_point_date = tax_point
        doc.save(update_fields=["tax_point_date"])
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p203-import",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate or Decimal("0"),
        line_amount=net, gst_amount=Decimal("0.00"), total_amount=net,
        base_line_amount=net,
    )


def _flagged_b2c_sale(
    org: OrgT,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    *,
    on: date = date(2026, 10, 1),
    supply_class: str = "REMOTE_SERVICE",
    document_type: str = "SALES_INVOICE",
) -> None:
    """A flagged SALES document feeding the OVR B2C slice (the trailing
    12-month read — the OVR retrospective basis rides the trailing
    window, the global figure rides the declaration)."""
    doc = create_test_invoice(
        org, contact, document_type=document_type,
        issue_date=on, due_date=on + timedelta(days=30),
        status="APPROVED", total_excl=net, gst_total=Decimal("0.00"),
        total_incl=net,
        document_number=f"{document_type[:3]}-P203-{_hex()}",
        currency="SGD", supply_class=supply_class,
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p203-remote",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate or Decimal("0"),
        line_amount=net, gst_amount=Decimal("0.00"), total_amount=net,
        base_line_amount=net,
    )


def _regime_org(regime: str, *, member: AppUser | None = None) -> OrgT:
    """A fresh org pinned to the regime class (the vocabulary module
    pins the column's own gates; the monitor rows ride the word). The
    optional ``member`` wires the Owner membership (the test_organisation
    fixture's own pattern — the endpoint rows are member-only reads)."""

    from apps.core.models import Role, UserOrganisation

    org = Organisation.objects.create(
        name=f"p203-{regime}-{_hex()}",
        uen="T21LL1234A",
        entity_type="PARTNERSHIP",
    )
    Organisation.objects.filter(id=org.id).update(gst_registration_regime=regime)
    org.refresh_from_db()
    if member is not None:
        owner_role = Role.objects.create(
            org=org, name="Owner", description="Full access",
            can_manage_org=True, can_manage_users=True, can_manage_coa=True,
            can_create_invoices=True, can_approve_invoices=True,
            can_void_invoices=True, can_create_journals=True,
            can_manage_banking=True, can_file_gst=True,
            can_view_reports=True, can_export_data=True, is_system=True,
        )
        UserOrganisation.objects.create(
            user=member, org=org, role=owner_role, is_default=False,
            invited_at=timezone.now(), accepted_at=timezone.now(),
        )
    return org


# ---------------------------------------------------------------------------
# 1. the RC assessable (the imported-services read)
# ---------------------------------------------------------------------------


class TestTheRCAssessableP203:
    def test_the_flagged_import_reads_the_cy(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """A flagged IMPORTED_SERVICE purchase from a NON-registered
        overseas supplier feeds the CY statutory read — the §10.1.1(a)
        retrospective basis (the calendar year summed)."""
        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD + Decimal("0.01"),
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["registration_regime"] == "RC"
        assert body["alert_level"] == "CRITICAL", (
            "the CY imported-services value strictly exceeds S$1M — the "
            "RC registration obligation is live (§10.1.1(a))"
        )
        assert Decimal(str(body["imported_services_cy"])) > RC_THRESHOLD

    def test_the_lvg_class_feeds_identically(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """IMPORTED_LVG rides the same assessable (the 1 Jan 2023 LVG
        extension — the guide's own 'imported services and LVG'
        basis)."""
        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD + Decimal("1.00"), supply_class="IMPORTED_LVG",
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "CRITICAL"

    def test_the_registered_counterparty_never_feeds(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """The ADR §2's counterparty test: a GST-registered supplier's
        purchase is NOT an imported service (the local-supply posture)
        — the read refuses it."""
        org = _regime_org("RC")
        local_vendor = create_test_contact(
            org, contact_type="SUPPLIER", country="SG",
            is_gst_registered=True, gst_reg_number="M5xxxxxxxxA",
            is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            org, local_vendor, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD * 2,
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "NONE", (
            "a GST-registered counterparty's purchase is not within the "
            "RC scope — the counterparty test is the guard"
        )

    def test_the_side_and_class_guards(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """Three refusals: an UNFLAGGED purchase feeds nothing; a
        REMOTE_SERVICE-flagged PURCHASE is the wrong side for that
        class; an IMPORTED_SERVICE-flagged SALES doc is the wrong side
        for this assessable."""
        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        # unflagged purchase
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD * 2, supply_class="STANDARD",
        )
        # the OVR class on the purchase side
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD * 2, supply_class="REMOTE_SERVICE",
        )
        # the RC class on the SALES side
        _flagged_purchase(
            org, supplier, test_tax_codes["SR"], test_accounts["4000"],
            RC_THRESHOLD * 2, supply_class="IMPORTED_SERVICE",
            document_type="SALES_INVOICE",
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "NONE"

    def test_the_credit_note_nets_negative(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """A flagged PURCHASE_CREDIT_NOTE nets DOWN the CY read (the
        sign column — the p182 convention)."""
        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            Decimal("1200000.00"),
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            Decimal("300000.00"),
            document_type="PURCHASE_CREDIT_NOTE",
            supply_class="IMPORTED_SERVICE",
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert Decimal(str(body["imported_services_cy"])) == Decimal("900000.00"), (
            "the credit note nets the CY read down to 900k — under the "
            "threshold, alert NONE (the amounts, never the pcts)"
        )
        assert body["alert_level"] == "NONE"

    def test_the_tax_point_basis(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """The window reads the tax point (COALESCE tax_point_date,
        issue_date — the P108 doctrine the p182 read rides)."""
        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        # issued 2024-12-01 (outside the CY2025 window) but the tax
        # point moved INTO 2025 — the read counts it in the CY window
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD * 2,
            on=date(2024, 12, 1), tax_point=date(2025, 6, 1),
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "CRITICAL", (
            "the tax point (2025-06-01) lands the value in the CY2025 "
            "window despite the 2024 issue date — the P108 COALESCE basis"
        )

    def test_the_cy_threshold_is_strict(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """Exactly S$1M does NOT cross; the one-cent crossing DOES (the
        amounts, never the pcts — the p182 one-cent lesson)."""
        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD,
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] != "CRITICAL", (
            "'exceed S$1 million' is strict — exactly 1M is the WATCH "
            "band (100%), never the CRITICAL crossing"
        )
        assert Decimal(str(body["retrospective_pct"])) == Decimal("100.00")

    def test_the_windows_and_the_declared_forecast(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """The P182 pair mirrored: the CY statutory read + the rolling
        disclosure + the operator-declared prospective (the
        ``rc_imported_services_forecast`` key drives WARNING exactly as
        ``gst_registration_forecast`` does for the domestic monitor)."""
        from apps.core.services.org_policy_service import set_policy

        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        # the rolling window (2026) — NOT the CY (2025): the run-rate
        # rides the trailing 12 months, disclosed
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            Decimal("800000.00"), on=date(2026, 6, 1),
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "WATCH", (
            "the 800k trailing run-rate is the 80% band — the courtesy "
            "notification, never the statutory crossing"
        )
        assert Decimal(str(body["rolling_pct"])) == Decimal("80.00")

        # the declared forecast (the §10.1.1(b) prospective basis)
        set_policy(
            org,
            "rc_imported_services_forecast",
            {
                "forecast_12m_amount": "1500000.00",
                "basis": "signed supplier contracts for 2027 dated 2026-11",
                "effective_from": "2026-12-01",
                "effective_to": "2027-11-30",
            },
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "WARNING", (
            "the operator's own evidenced expectation exceeding S$1M is "
            "the WARNING driver (the prospective basis §10.1.1(b))"
        )
        assert Decimal(str(body["prospective_pct"])) == Decimal("150.00")


# ---------------------------------------------------------------------------
# 2. the OVR assessable (the B2C slice + the declared global)
# ---------------------------------------------------------------------------


class TestTheOVRAssessableP203:
    def _sg_consumer(self, org: OrgT) -> Contact:
        return create_test_contact(
            org, contact_type="CUSTOMER", country="SG",
            is_gst_registered=False, is_customer=True, is_supplier=False,
        )

    def test_the_flagged_b2c_slice_reads_the_trailing_window(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """A REMOTE_SERVICE sale to an SG non-registered contact feeds
        the trailing-12-month B2C slice (§3.2's own B2C test)."""
        org = _regime_org("OVR")
        consumer = self._sg_consumer(org)
        _flagged_b2c_sale(
            org, consumer, test_tax_codes["SR"], test_accounts["4000"],
            OVR_B2C_THRESHOLD + Decimal("0.01"),
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["registration_regime"] == "OVR"
        assert Decimal(str(body["b2c_remote_lvg_12m"])) > OVR_B2C_THRESHOLD

    def test_the_lvg_class_feeds_identically(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        org = _regime_org("OVR")
        consumer = self._sg_consumer(org)
        _flagged_b2c_sale(
            org, consumer, test_tax_codes["SR"], test_accounts["4000"],
            OVR_B2C_THRESHOLD + Decimal("1.00"), supply_class="LVG",
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert Decimal(str(body["b2c_remote_lvg_12m"])) > OVR_B2C_THRESHOLD

    def test_the_b2c_test_excludes_the_b2b_and_foreign_contacts(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """§3.2 verbatim: B2C = the NON-GST-registered customer. An
        SG-registered customer is B2B (excluded); a non-SG customer
        does not belong in Singapore (excluded)."""
        org = _regime_org("OVR")
        b2b = create_test_contact(
            org, contact_type="CUSTOMER", country="SG",
            is_gst_registered=True, gst_reg_number="M5xxxxxxxxA",
            is_customer=True, is_supplier=False,
        )
        foreigner = create_test_contact(
            org, contact_type="CUSTOMER", country="AU",
            is_gst_registered=False, is_customer=True, is_supplier=False,
        )
        _flagged_b2c_sale(
            org, b2b, test_tax_codes["SR"], test_accounts["4000"],
            OVR_B2C_THRESHOLD * 10,
        )
        _flagged_b2c_sale(
            org, foreigner, test_tax_codes["SR"], test_accounts["4000"],
            OVR_B2C_THRESHOLD * 10,
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert Decimal(str(body["b2c_remote_lvg_12m"])) == Decimal("0.00")

    def test_the_conjunctive_ladder_never_invents_the_global(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """The OVR conditions are CONJUNCTIVE (§2.1): the slice >
        S$100K alone never crosses — the platform cannot see the global
        figure and must not invent it; the DECLARED global > S$1M +
        the slice > S$100K is the CRITICAL pair; the slice at exactly
        S$100K never crosses (strict)."""
        from apps.core.services.org_policy_service import set_policy

        org = _regime_org("OVR")
        consumer = self._sg_consumer(org)
        _flagged_b2c_sale(
            org, consumer, test_tax_codes["SR"], test_accounts["4000"],
            OVR_B2C_THRESHOLD + Decimal("0.01"),
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "WATCH", (
            "the slice crossed S$100K but the global condition is "
            "undeclared — never CRITICAL (the refusal-to-invent doctrine)"
        )
        # the declaration completes the pair
        set_policy(
            org,
            "ovr_global_turnover_declared",
            {
                "global_turnover_12m": "2000000.00",
                "basis": "audited global management accounts FY2026",
                "effective_from": "2026-01-01",
                "effective_to": "2026-12-31",
            },
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "CRITICAL", (
            "both conditions live — the declared global > S$1M and the "
            "computed slice > S$100K — the OVR obligation"
        )
        assert Decimal(str(body["global_pct"])) == Decimal("200.00")

    def test_the_slice_band_and_the_strict_crossing(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        org = _regime_org("OVR")
        consumer = self._sg_consumer(org)
        _flagged_b2c_sale(
            org, consumer, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("80000.00"),
        )
        body = compute_registration_liability(org.id, AS_OF)
        assert body["alert_level"] == "WATCH"
        assert Decimal(str(body["b2c_pct"])) == Decimal("80.00")


# ---------------------------------------------------------------------------
# 3. the declaration keys (the registry rows)
# ---------------------------------------------------------------------------


class TestTheDeclarationKeysP203:
    """The two new org-policy keys ride the FORECAST_KEY pattern
    (amount + REQUIRED evidence basis + an ordered <=366-day window —
    the P182 validator's own shape)."""

    def test_the_rc_forecast_key_registers(self) -> None:
        from apps.core.services.org_policy_service import set_policy

        org = _regime_org("RC")
        row, _ = set_policy(
            org,
            "rc_imported_services_forecast",
            {
                "forecast_12m_amount": "1200000.00",
                "basis": "signed supplier contracts dated 2026-11-30",
                "effective_from": "2026-12-01",
                "effective_to": "2027-11-30",
            },
        )
        assert row.setting_value["forecast_12m_amount"] == "1200000.00"

    def test_the_rc_forecast_key_demands_the_basis(self) -> None:
        from apps.core.services.org_policy_service import set_policy
        from common.exceptions import ValidationError

        org = _regime_org("RC")
        with pytest.raises(ValidationError) as exc_info:
            set_policy(
                org,
                "rc_imported_services_forecast",
                {
                    "forecast_12m_amount": "1200000.00",
                    "basis": "short",
                    "effective_from": "2026-12-01",
                    "effective_to": "2027-11-30",
                },
            )
        assert exc_info.value.code == "invalid_forecast_basis"

    def test_the_ovr_global_declaration_registers(self) -> None:
        from apps.core.services.org_policy_service import set_policy

        org = _regime_org("OVR")
        row, _ = set_policy(
            org,
            "ovr_global_turnover_declared",
            {
                "global_turnover_12m": "2000000.00",
                "basis": "audited global management accounts FY2026",
                "effective_from": "2026-01-01",
                "effective_to": "2026-12-31",
            },
        )
        assert row.setting_value["global_turnover_12m"] == "2000000.00"

    def test_the_ovr_global_declaration_demands_the_basis(self) -> None:
        from apps.core.services.org_policy_service import set_policy
        from common.exceptions import ValidationError

        org = _regime_org("OVR")
        with pytest.raises(ValidationError) as exc_info:
            set_policy(
                org,
                "ovr_global_turnover_declared",
                {
                    "global_turnover_12m": "2000000.00",
                    "basis": "",
                    "effective_from": "2026-01-01",
                    "effective_to": "2026-12-31",
                },
            )
        assert exc_info.value.code == "invalid_forecast_basis"


# ---------------------------------------------------------------------------
# 4. the dispatch + the endpoint (the class bodies)
# ---------------------------------------------------------------------------


class TestTheRegimeDispatchP203:
    def test_the_none_regime_keeps_the_domestic_body_plus_the_key(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        """The additive-first doctrine: a NONE-regime org answers
        today's domestic body byte-identical PLUS the one new
        ``registration_regime`` key."""
        org = _regime_org("NONE")
        body = compute_registration_liability(org.id, AS_OF)
        assert body["registration_regime"] == "NONE"
        for key in (
            "alert_level", "retrospective_pct", "rolling_pct",
            "prospective_pct", "threshold", "basis_year",
        ):
            assert key in body, (
                f"the domestic body's key {key} must hold (additive-first)"
            )
        assert Decimal(str(body["threshold"])) == RC_THRESHOLD

    def test_the_rc_class_body(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        org = _regime_org("RC")
        body = compute_registration_liability(org.id, AS_OF)
        assert body["registration_regime"] == "RC"
        for key in (
            "imported_services_cy", "imported_services_rolling_12m",
            "retrospective_pct", "rolling_pct",
        ):
            assert key in body

    def test_the_ovr_class_body(
        self, test_tax_codes: dict[str, TaxCode], test_accounts: dict[str, Account]
    ) -> None:
        org = _regime_org("OVR")
        body = compute_registration_liability(org.id, AS_OF)
        assert body["registration_regime"] == "OVR"
        for key in (
            "b2c_remote_lvg_12m", "declared_global_turnover",
            "b2c_pct", "global_pct",
        ):
            assert key in body

    def test_the_endpoint_carries_the_regime_and_the_class_body(
        self,
        auth_client: APIClient,
        test_user: AppUser,
        test_organisation: Organisation,
        test_tax_codes: dict[str, TaxCode],
        test_accounts: dict[str, Account],
    ) -> None:
        """GET /gst/turnover-status/ answers the regime-aware body (the
        3.99.10 additive contract: the NONE org keeps today's keys +
        the regime word; an RC org answers the RC class body)."""
        with _clock_at(AS_OF):
            response = auth_client.get(
                f"/api/v1/{test_organisation.id}/gst/turnover-status/"
            )
        assert response.status_code == 200, response.content
        body = response.json()
        assert body["registration_regime"] == "NONE", (
            "the fresh test org's default posture — the additive key"
        )
        assert "alert_level" in body, "today's keys hold untouched"

        org = _regime_org("RC", member=test_user)
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD * 2,
        )
        with _clock_at(AS_OF):
            response = auth_client.get(f"/api/v1/{org.id}/gst/turnover-status/")
        assert response.status_code == 200, response.content
        body = response.json()
        assert body["registration_regime"] == "RC"
        assert body["alert_level"] == "CRITICAL"
