"""P204 / the P203 forward register's snapshot row — the regime-aware
evidence table (the P182 evidence-table pattern extended to the P203
monitors) + the quote→invoice conversion's supply-class carry.

The forward register's own words (``REMEDIATION_PLAN_2026-12-13_P203``
§2): "the RC/OVR snapshot rows and the monthly-beat extension (the
P182 evidence-table pattern) if the monitors earn them" — the monitors
earned them: the P182 pattern (``gst.threshold_snapshot`` + the
same-day upsert + the unregistered-only beat over the SECURITY
DEFINER lister) is live and proven, and the P203 class monitors
(``compute_rc_liability``/``compute_ovr_liability``) need exactly
that evidence trail.

The design (the additive doctrine — zero drift for every existing
reader):

- the EXISTING columns keep their domestic meaning for EVERY org (the
  domestic registration question stays live for RC/OVR orgs too — an
  RC org exceeding S$1M LOCAL taxable turnover still must ordinarily
  register; the P182 columns' comments stay true);
- five NEW columns carry the class evidence: ``registration_regime``
  (the org's word at snapshot), ``rc_imported_services_value`` (the
  RC monitor's completed-CY imported read), ``ovr_b2c_remote_value``
  (the OVR monitor's trailing-12-month B2C slice),
  ``ovr_global_turnover_declared`` (the operator's declaration — NULL
  when none, the refusal-to-invent doctrine), ``regime_alert_level``
  (the class monitor's ladder word — 'NONE' when no class monitor
  runs);
- the schema rung v1.2.61 is ADD COLUMN ONLY ×5 — the census HOLDS at
  42/141 (the v1.2.54/v1.2.57/v1.2.59/v1.2.60 precedents).

The conversion-loss rider (measured at THIS tree): the quote→invoice
conversion create passes NO ``supply_class`` — a REMOTE_SERVICE quote
converts to a STANDARD invoice and the OVR slice loses the
correction's twin (the same doctrine as the credit-note's
same-contact rule — the corrected/converted supply stays assessable).
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from apps.core.models import InvoiceLine, Organisation, ThresholdSnapshot
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, AppUser, Contact, TaxCode
    from apps.core.models import Organisation as OrgT

pytestmark = pytest.mark.django_db

RC_THRESHOLD = Decimal("1000000")
OVR_B2C_THRESHOLD = Decimal("100000")

AS_OF = date(2026, 12, 13)          # the pinned evaluation date (this cycle)
BASIS_YEAR = 2025                    # the completed calendar year

REGIME_KEYS = (
    "registration_regime",
    "rc_imported_services_value",
    "ovr_b2c_remote_value",
    "ovr_global_turnover_declared",
    "regime_alert_level",
)


def _hex() -> str:
    return uuid.uuid4().hex[:6]


def _regime_org(regime: str) -> OrgT:
    """A fresh unregistered org pinned to the regime class (the p203
    _regime_org pattern; the monitor rows ride the word). The UEN is
    unique per org (the org UEN is unique repo-wide — the p203 lesson:
    a fixed UEN collides when one row mints several orgs)."""
    org = Organisation.objects.create(
        name=f"p204-{regime}-{_hex()}",
        uen=f"T21LL{uuid.uuid4().hex[:5].upper()}",
        entity_type="PARTNERSHIP",
    )
    Organisation.objects.filter(id=org.id).update(gst_registration_regime=regime)
    org.refresh_from_db()
    return org


def _flagged_purchase(
    org: OrgT,
    supplier: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    *,
    on: date = date(2025, 6, 15),
    supply_class: str = "IMPORTED_SERVICE",
) -> None:
    """A flagged purchase-side document feeding the RC assessable at
    the tax point ``on`` (the p203 helper, this module's own copy)."""
    doc = create_test_invoice(
        org, supplier, document_type="PURCHASE_INVOICE",
        issue_date=on, due_date=on + timedelta(days=30),
        status="APPROVED", total_excl=net, gst_total=Decimal("0.00"),
        total_incl=net,
        document_number=f"PUR-P204-{_hex()}",
        currency="SGD", supply_class=supply_class,
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p204-import",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate or Decimal("0"),
        line_amount=net, gst_amount=Decimal("0.00"), total_amount=net,
        base_line_amount=net,
    )


def _flagged_b2c_sale(
    org: OrgT,
    customer: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    *,
    on: date = date(2026, 10, 1),
    supply_class: str = "REMOTE_SERVICE",
) -> None:
    """A flagged SALES document feeding the OVR B2C slice (the p203
    helper, this module's own copy — the trailing-12-month read)."""
    doc = create_test_invoice(
        org, customer, document_type="SALES_INVOICE",
        issue_date=on, due_date=on + timedelta(days=30),
        status="APPROVED", total_excl=net, gst_total=Decimal("0.00"),
        total_incl=net,
        document_number=f"SAL-P204-{_hex()}",
        currency="SGD", supply_class=supply_class,
    )
    InvoiceLine.objects.create(
        org=org, document=doc, line_number=1, description="p204-remote",
        account=account, quantity=Decimal("1"), unit_price=net,
        tax_code=tax_code, tax_rate=tax_code.rate or Decimal("0"),
        line_amount=net, gst_amount=Decimal("0.00"), total_amount=net,
        base_line_amount=net,
    )


def _declare_ovr_global(
    org: OrgT,
    amount: str = "2000000.00",
) -> None:
    """The OVR global declaration — the P203 registry key, written
    through the production path (the DB audit trigger lands the row)."""
    from apps.core.services.org_policy_service import set_policy

    set_policy(
        org,
        "ovr_global_turnover_declared",
        {
            "global_turnover_12m": amount,
            "basis": "audited global management accounts FY2025",
            "effective_from": "2026-01-01",
            "effective_to": "2026-12-31",
        },
    )


# ---------------------------------------------------------------------------
# 1. the DDL rung (v1.2.61 — ADD COLUMN ONLY ×5, the census HOLDS)
# ---------------------------------------------------------------------------


class TestTheDDLRungP204:
    def test_the_five_columns_exist_at_the_live_schema(self) -> None:
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = 'gst'
                  AND table_name = 'threshold_snapshot'
                  AND column_name IN (
                      'registration_regime', 'rc_imported_services_value',
                      'ovr_b2c_remote_value', 'ovr_global_turnover_declared',
                      'regime_alert_level'
                  )
                ORDER BY column_name
                """
            )
            rows = cursor.fetchall()
        assert len(rows) == 5, "the v1.2.61 rung's five columns must exist"
        by_name = {r[0]: r for r in rows}
        assert by_name["registration_regime"][1] == "character varying"
        assert by_name["registration_regime"][2] == "NO"
        assert by_name["rc_imported_services_value"][1] == "numeric"
        assert by_name["rc_imported_services_value"][2] == "NO"
        assert by_name["ovr_b2c_remote_value"][1] == "numeric"
        assert by_name["ovr_b2c_remote_value"][2] == "NO"
        assert by_name["ovr_global_turnover_declared"][1] == "numeric"
        assert by_name["ovr_global_turnover_declared"][2] == "YES"
        assert by_name["regime_alert_level"][1] == "character varying"
        assert by_name["regime_alert_level"][2] == "NO"

    def test_the_check_words_refuse_the_fifth_regime_and_the_fifth_level(
        self,
    ) -> None:
        """The two CHECKs: the regime words are the org column's own
        four; the alert words are the DDL's shared ladder."""
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT pg_get_constraintdef(oid) FROM pg_constraint
                WHERE conrelid = 'gst.threshold_snapshot'::regclass
                  AND contype = 'c'
                """
            )
            defs = " ".join(str(r[0]) for r in cursor.fetchall()).upper()
        assert "REGISTRATION_REGIME" in defs
        assert "'RC'" in defs and "'OVR'" in defs
        assert "REGIME_ALERT_LEVEL" in defs
        assert "'CRITICAL'" in defs and "'WATCH'" in defs


# ---------------------------------------------------------------------------
# 2. the snapshot dispatch (the class evidence on the evidence row)
# ---------------------------------------------------------------------------


class TestTheRegimeSnapshotP204:
    def test_the_rc_snapshot_row_carries_the_class_evidence(
        self,
        test_tax_codes: dict[str, TaxCode],
        test_accounts: dict[str, Account],
    ) -> None:
        """An RC org's row carries the regime word, the CY imported
        read, and the class monitor's ladder word; the domestic columns
        keep their own reads (the domestic question stays live)."""
        from apps.gst.services.turnover_monitor_service import record_snapshot

        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            RC_THRESHOLD + Decimal("0.01"),
        )
        row = record_snapshot(org.id, as_of=AS_OF)
        assert row.registration_regime == "RC"
        assert Decimal(row.rc_imported_services_value) > RC_THRESHOLD
        assert row.regime_alert_level == "CRITICAL", (
            "the class monitor's own word — the RC CY crossing (§10.1.1(a))"
        )
        assert Decimal(row.statutory_cy_revenue) == Decimal("0.00"), (
            "the domestic columns keep their own read (no domestic sales)"
        )
        assert row.alert_level == "NONE", (
            "the domestic column keeps the domestic monitor's word — "
            "zero drift for every existing reader"
        )

    def test_the_ovr_snapshot_row_carries_the_slice_and_the_declaration(
        self,
        test_tax_codes: dict[str, TaxCode],
        test_accounts: dict[str, Account],
    ) -> None:
        """An OVR org's row carries the trailing B2C slice, the declared
        global figure, and the conjunctive ladder word."""
        from apps.gst.services.turnover_monitor_service import record_snapshot

        org = _regime_org("OVR")
        customer = create_test_contact(
            org, contact_type="CUSTOMER", country="SG",
            is_gst_registered=False, is_customer=True, is_supplier=False,
        )
        _flagged_b2c_sale(
            org, customer, test_tax_codes["SR"], test_accounts["4000"],
            OVR_B2C_THRESHOLD + Decimal("50000.00"),
        )
        _declare_ovr_global(org)
        row = record_snapshot(org.id, as_of=AS_OF)
        assert row.registration_regime == "OVR"
        assert Decimal(row.ovr_b2c_remote_value) > OVR_B2C_THRESHOLD
        assert row.ovr_global_turnover_declared is not None, (
            "the operator's own declaration is recorded — the NULL is "
            "the no-declaration rows' shape (the refusal-to-invent "
            "doctrine), never this one"
        )
        assert Decimal(row.ovr_global_turnover_declared) == Decimal(
            "2000000.00"
        )
        assert row.regime_alert_level == "CRITICAL", (
            "the conjunctive crossing — BOTH §2.1 arms live"
        )
        assert row.alert_level == "NONE", (
            "the domestic column keeps the domestic monitor's word"
        )

    def test_the_ovr_declaration_null_without_a_declaration(
        self,
        test_tax_codes: dict[str, TaxCode],
        test_accounts: dict[str, Account],
    ) -> None:
        """No declaration ⇒ the global column is NULL (the
        refusal-to-invent doctrine) and the slice still records."""
        from apps.gst.services.turnover_monitor_service import record_snapshot

        org = _regime_org("OVR")
        customer = create_test_contact(
            org, contact_type="CUSTOMER", country="SG",
            is_gst_registered=False, is_customer=True, is_supplier=False,
        )
        _flagged_b2c_sale(
            org, customer, test_tax_codes["SR"], test_accounts["4000"],
            Decimal("50000.00"),
        )
        row = record_snapshot(org.id, as_of=AS_OF)
        assert row.registration_regime == "OVR"
        assert row.ovr_global_turnover_declared is None
        assert row.regime_alert_level == "NONE", (
            "the slice alone at 50% of the S$100K band is below the 80% "
            "WATCH line — NONE (the conjunctive doctrine: without the "
            "declaration there is no crossing at any level above WATCH)"
        )

    def test_the_none_snapshot_row_stays_domestic(
        self,
        test_organisation: Organisation,
    ) -> None:
        """A NONE org's row carries the defaults — the class columns
        are 0/NULL/'NONE' and the domestic columns are untouched (the
        zero-drift row)."""
        from apps.gst.services.turnover_monitor_service import record_snapshot

        row = record_snapshot(test_organisation.id, as_of=AS_OF)
        assert row.registration_regime == "NONE"
        assert Decimal(row.rc_imported_services_value) == Decimal("0")
        assert Decimal(row.ovr_b2c_remote_value) == Decimal("0")
        assert row.ovr_global_turnover_declared is None
        assert row.regime_alert_level == "NONE"

    def test_the_same_day_rerecord_updates_the_class_columns(
        self,
        test_tax_codes: dict[str, TaxCode],
        test_accounts: dict[str, Account],
    ) -> None:
        """The upsert contract holds with the new columns: a same-day
        re-record UPDATEs the class evidence on the same row id."""
        from apps.gst.services.turnover_monitor_service import record_snapshot

        org = _regime_org("RC")
        supplier = create_test_contact(
            org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            Decimal("800000.00"), on=date(2026, 6, 1),
        )
        first = record_snapshot(org.id, as_of=AS_OF)
        assert first.regime_alert_level == "WATCH", (
            "the trailing-12m read at the 80% band — the WATCH arm "
            "before the CY crossing (the §10.1.1(a) CY read is still 0: "
            "the 2026 purchase is outside the completed-2025 basis year)"
        )
        _flagged_purchase(
            org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            Decimal("1100000.00"), on=date(2025, 6, 15),
        )
        second = record_snapshot(org.id, as_of=AS_OF)
        assert second.id == first.id, "the same-day upsert keeps one row"
        assert Decimal(second.rc_imported_services_value) == Decimal(
            "1100000.00"
        )
        assert second.regime_alert_level == "CRITICAL"
        assert ThresholdSnapshot.objects.filter(org=org).count() == 1

    def test_the_beat_sweeps_the_mixed_regime_list(
        self,
        test_tax_codes: dict[str, TaxCode],
        test_accounts: dict[str, Account],
    ) -> None:
        """The monthly beat threads the dispatch: a mixed-regime
        unregistered list records each org's own class evidence."""
        from apps.gst.services.turnover_monitor_service import (
            record_all_org_snapshots,
        )

        rc_org = _regime_org("RC")
        none_org = _regime_org("NONE")
        supplier = create_test_contact(
            rc_org, contact_type="SUPPLIER", country="US",
            is_gst_registered=False, is_supplier=True, is_customer=False,
        )
        _flagged_purchase(
            rc_org, supplier, test_tax_codes["TX"], test_accounts["6100"],
            Decimal("1200000.00"),
        )
        recorded = record_all_org_snapshots(as_of=AS_OF)
        assert recorded >= 2
        rc_row = ThresholdSnapshot.objects.get(
            org=rc_org, snapshot_date=AS_OF
        )
        assert rc_row.registration_regime == "RC"
        assert Decimal(rc_row.rc_imported_services_value) == Decimal(
            "1200000.00"
        )
        none_row = ThresholdSnapshot.objects.get(
            org=none_org, snapshot_date=AS_OF
        )
        assert none_row.registration_regime == "NONE"


# ---------------------------------------------------------------------------
# 3. the API surfaces (the additive keys on both snapshot bodies)
# ---------------------------------------------------------------------------


class TestTheSnapshotSurfacesP204:
    def test_the_latest_snapshot_gains_the_regime_keys(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
    ) -> None:
        """GET /gst/turnover-status/ — the latest_snapshot body carries
        the five regime keys (the 3.99.11 additive contract)."""
        from apps.gst.services.turnover_monitor_service import record_snapshot

        record_snapshot(test_organisation.id, as_of=AS_OF)
        response = auth_client.get(
            f"/api/v1/{test_organisation.id}/gst/turnover-status/"
        )
        assert response.status_code == 200, response.content
        latest = response.json()["latest_snapshot"]
        for key in REGIME_KEYS:
            assert key in latest, f"latest_snapshot must carry {key}"
        assert latest["registration_regime"] == "NONE"
        assert latest["regime_alert_level"] == "NONE"
        assert latest["ovr_global_turnover_declared"] is None

    def test_the_post_response_gains_the_regime_keys(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
    ) -> None:
        """POST /gst/turnover-snapshots/ — the recorded row's body
        carries the five regime keys (the 3.99.11 additive contract)."""
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/gst/turnover-snapshots/"
        )
        assert response.status_code in (200, 201), response.content
        body = response.json()
        for key in REGIME_KEYS:
            assert key in body["snapshot"], f"the POST body must carry {key}"
        assert body["snapshot"]["registration_regime"] == "NONE"


# ---------------------------------------------------------------------------
# 4. the quote→invoice conversion carry (the class-loss rider)
# ---------------------------------------------------------------------------


class TestTheQuoteConversionCarryP204:
    def test_the_remote_service_quote_converts_with_its_class(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """A REMOTE_SERVICE quote converts to a REMOTE_SERVICE invoice —
        the class carries (the converted supply stays assessable; the
        OVR slice keeps the correction's twin)."""
        from apps.invoicing.services.document_service import DocumentService

        customer = create_test_contact(
            test_organisation, contact_type="CUSTOMER", is_customer=True,
            country="SG", is_gst_registered=False,
        )
        quote = DocumentService.create_document(
            org_id=test_organisation.id,
            document_type="SALES_QUOTE",
            contact_id=customer.id,
            issue_date=date(2026, 11, 20),
            supply_class="REMOTE_SERVICE",
            lines=[{
                "account_id": test_accounts["4000"].id,
                "description": "the remote service quoted",
                "quantity": Decimal("1"),
                "unit_price": Decimal("1000.00"),
                "tax_code_id": test_tax_codes["SR"].id,
            }],
            user_id=test_user.id,
        )
        converted = DocumentService.convert_quote_to_invoice(
            org_id=test_organisation.id,
            quote_id=quote.id,
            user_id=test_user.id,
        )
        converted.refresh_from_db()
        assert converted.supply_class == "REMOTE_SERVICE", (
            "the conversion must carry the quote's supply class — the "
            "OVR B2C read would lose the correction's twin otherwise"
        )

    def test_the_standard_quote_stays_standard(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The default class carries as the default — byte-identical to
        every pre-rung quote's conversion."""
        from apps.invoicing.services.document_service import DocumentService

        customer = create_test_contact(
            test_organisation, contact_type="CUSTOMER", is_customer=True,
        )
        quote = DocumentService.create_document(
            org_id=test_organisation.id,
            document_type="SALES_QUOTE",
            contact_id=customer.id,
            issue_date=date(2026, 11, 20),
            lines=[{
                "account_id": test_accounts["4000"].id,
                "description": "the ordinary supply quoted",
                "quantity": Decimal("1"),
                "unit_price": Decimal("100.00"),
                "tax_code_id": test_tax_codes["SR"].id,
            }],
            user_id=test_user.id,
        )
        converted = DocumentService.convert_quote_to_invoice(
            org_id=test_organisation.id,
            quote_id=quote.id,
            user_id=test_user.id,
        )
        converted.refresh_from_db()
        assert converted.supply_class == "STANDARD"
