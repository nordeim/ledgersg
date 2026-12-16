"""P228 / Leg A — the STORED box-13 out-of-scope disclosure gate (W1,
this session's own find): the OOS figure must ride the ROW (the
compute's own accumulation), not a read-time derivation.

The finding (confirmed at source): the P227 V8 fix DERIVED
``box13_out_of_scope = GL − basis − variance`` at read time — an
identity that assumes the P183 columns were written by the compute.
But the v1.2.49 rung added ``box13_document_basis`` /
``box13_gl_variance`` as ``NOT NULL DEFAULT 0`` with NO backfill: a
pre-P183 FILED row (box13 = the old document-sum, basis = 0,
variance = 0) derives ``OOS = box13`` and renders "Box 13 includes
{entire revenue} of out-of-scope supplies" — a FALSE compliance
disclosure on the in-place-upgrade path. A legacy row and a
legitimately-computed pure-OS row are stored-shape-identical (basis
0 / variance 0), so no read-time heuristic can separate them — only
the compute knows, and only if it persists what it already
accumulates (``calculation_service.py`` carries the OOS arm; the
payload key exists).

The fix (schema rung v1.2.71): the STORED
``gst."return".box13_out_of_scope NUMERIC(19,4) NOT NULL DEFAULT 0``
— the compute persists it, the twin's INSERT writes it, and the
serializer reads the stored value. Legacy rows keep DEFAULT 0 (the
disclosure stays silent on rows whose OOS the system never
computed); computed rows disclose the true figure.
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    GSTReturn,
    InvoiceDocument,
    InvoiceLine,
    Organisation,
    TaxCode,
)
from apps.gst.serializers import GSTReturnDetailSerializer
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

SCHEMA = Path("database_schema.sql")


def _hex() -> str:
    return uuid4().hex[:8]


def _line(
    org: Organisation,
    doc: InvoiceDocument,
    tax_code: TaxCode,
    account: Account,
    amount: Decimal,
    gst: Decimal,
) -> InvoiceLine:
    return InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description="P228 line",
        account=account,
        quantity=Decimal("1"),
        unit_price=amount,
        tax_code=tax_code,
        tax_rate=tax_code.rate if tax_code.rate is not None else Decimal("0"),
        line_amount=amount,
        gst_amount=gst,
        total_amount=amount + gst,
        base_line_amount=amount,
        base_gst_amount=gst,
    )


def _sale(
    org: Organisation,
    contact: Contact,
    tax_code: TaxCode,
    account: Account,
    net: Decimal,
    gst: Decimal,
    user_id: UUID | None = None,
) -> InvoiceDocument:
    """The p148 fixture shape: the sale posts through the production
    journal path (Box 13 is the P&L basis — the books must carry it)."""
    doc = create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 15),
        due_date=date(2024, 2, 15),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"INV-P228-{_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    from apps.journal.services import JournalService  # noqa: PLC0415

    JournalService.post_invoice(org.id, doc, user_id=user_id)
    return doc


# P235: the typed shape (the tests-tree mypy slice)
def _return(test_organisation: Organisation, **boxes: Decimal) -> GSTReturn:
    """A COMPUTED return with the caller's box figures (the p227
    fixture shape — the derived identities hold at status COMPUTED)."""
    defaults: dict[str, Any] = {
        "org_id": test_organisation.id,
        "period_start": date(2024, 1, 1),
        "period_end": date(2024, 1, 31),
        "filing_due_date": date(2024, 2, 29),
        "status": "COMPUTED",
        "return_type": "F5",
        "box1_std_rated_supplies": Decimal("100.00"),
        "box4_total_supplies": Decimal("100.00"),
        "box6_output_tax": Decimal("9.00"),
        "box7_input_tax_claimable": Decimal("0"),
        "box8_net_gst": Decimal("9.00"),
        "box13_total_revenue": Decimal("110.00"),
        "box13_document_basis": Decimal("100.00"),
        "box13_gl_variance": Decimal("0.0000"),
        "box18_net_gst_copy": Decimal("9.00"),
        "box20_total_tax": Decimal("9.00"),
    }
    defaults.update(boxes)
    defaults["box4_total_supplies"] = (
        defaults.get("box1_std_rated_supplies", Decimal("0"))
        + defaults.get("box2_zero_rated_supplies", Decimal("0"))
        + defaults.get("box3_exempt_supplies", Decimal("0"))
    )
    defaults["box6_output_tax"] = defaults["box8_net_gst"] + defaults.get(
        "box7_input_tax_claimable", Decimal("0")
    )
    defaults["box18_net_gst_copy"] = defaults["box8_net_gst"]
    defaults["box20_total_tax"] = defaults["box18_net_gst_copy"] + defaults.get(
        "box19_deferred_import_gst", Decimal("0")
    )
    return GSTReturn.objects.create(**defaults)


class TestStoredOosDisclosureP228:
    """W1: the OOS figure rides the ROW — stored, not derived."""

    def test_the_stored_oos_figure_rides_the_payload(
        self, test_organisation: Organisation
    ) -> None:
        """A computed return with a STORED OOS of 10.00 — the detail
        payload's apportionment block carries it verbatim (the read
        is a field read, not an identity derivation)."""
        row = _return(test_organisation, box13_out_of_scope=Decimal("10.0000"))
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["box13_out_of_scope"] == "10.00", (
            "the STORED OOS figure is the consumer-facing explanation "
            "of a zero variance — the compute wrote 10.00, the payload "
            "must carry exactly that"
        )

    def test_the_review_note_names_the_stored_figure(
        self, test_organisation: Organisation
    ) -> None:
        row = _return(test_organisation, box13_out_of_scope=Decimal("10.0000"))
        data = GSTReturnDetailSerializer(row).data
        oos_notes = [w for w in data["warnings"] if "out-of-scope" in w.lower()]
        assert oos_notes, (
            "a zero variance explained by out-of-scope revenue must carry its own disclosure line"
        )
        assert "10.00" in oos_notes[0]

    def test_the_legacy_shape_discloses_no_false_oos(
        self, test_organisation: Organisation
    ) -> None:
        """THE W1 ROW: a pre-P183 legacy row — box13 = 10000 (the old
        document-sum semantics), basis = 0, variance = 0 (the DEFAULT-0
        columns the v1.2.49 rung added with no backfill). The
        read-time derivation claimed the ENTIRE revenue was
        out-of-scope; the stored-truth read stays SILENT (the system
        never computed this row's OOS — DEFAULT 0 is the honest
        posture, the legacy_fallback_rows precedent)."""
        row = _return(
            test_organisation,
            box13_total_revenue=Decimal("10000.0000"),
            box13_document_basis=Decimal("0"),
            box13_gl_variance=Decimal("0"),
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["box13_out_of_scope"] == "0.00", (
            "a legacy row's OOS was never computed — the stored "
            "DEFAULT 0 is the disclosure, never the derived "
            "entire-revenue false claim"
        )
        assert not [w for w in data["warnings"] if "out-of-scope" in w.lower()], (
            "the false 'entire revenue is out of scope' warning line "
            "must die with the derivation (the pre-P183 upgrade path "
            f"was served: {data['warnings']})"
        )

    def test_a_computed_pure_os_row_discloses_the_true_figure(
        self, test_organisation: Organisation
    ) -> None:
        """The complement: a COMPUTED pure-OS row (all revenue OOS —
        basis 0 / variance 0 / OOS 100, the shape the derivation
        could not distinguish from legacy) discloses its TRUE figure
        from the stored column."""
        row = _return(
            test_organisation,
            box13_total_revenue=Decimal("100.0000"),
            box13_document_basis=Decimal("0"),
            box13_gl_variance=Decimal("0"),
            box13_out_of_scope=Decimal("100.0000"),
        )
        data = GSTReturnDetailSerializer(row).data
        assert data["apportionment"]["box13_out_of_scope"] == "100.00"
        oos_notes = [w for w in data["warnings"] if "out-of-scope" in w.lower()]
        assert oos_notes and "100.00" in oos_notes[0]


class TestTwinWritesTheStoredOosP228:
    """The SQL twin's half of W1: the INSERT persists the OOS figure
    it already computes (v_box13_out_of_scope)."""

    def test_the_twin_insert_persists_the_oos_figure(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: object,
        test_user: AppUser,
    ) -> None:
        org = test_organisation
        contact = create_test_contact(org)
        _hex = uuid4().hex[:8]
        os_code = TaxCode.objects.create(
            org=org,
            code=f"OS{_hex}",
            name="OS",
            description="oos",
            rate=Decimal("0.0000"),
            is_gst_charged=False,
            is_input=False,
            is_output=True,
            is_claimable=True,
            is_active=True,
            effective_from=date(2024, 1, 1),
            f5_supply_box=None,
        )
        std_code = TaxCode.objects.create(
            org=org,
            code=f"TX{_hex}",
            name="TX",
            description="std",
            rate=Decimal("0.0900"),
            is_gst_charged=True,
            is_input=False,
            is_output=True,
            is_claimable=True,
            is_active=True,
            effective_from=date(2024, 1, 1),
            f5_supply_box=1,
            f5_tax_box=6,
        )
        _sale(
            org,
            contact,
            std_code,
            test_accounts["4000"],
            Decimal("100.00"),
            Decimal("9.00"),
            user_id=test_user.id,
        )
        _sale(
            org,
            contact,
            os_code,
            test_accounts["4000"],
            Decimal("50.00"),
            Decimal("0.00"),
            user_id=test_user.id,
        )
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT gst.compute_f5_return(%s, %s, %s)",
                [str(org.id), "2024-01-01", "2024-01-31"],
            )
            row = GSTReturn.objects.get(id=cursor.fetchone()[0])
        assert row.box13_out_of_scope == Decimal("50.0000"), (
            "the twin already computes v_box13_out_of_scope — the "
            "INSERT must persist it (the SR 100 + OS 50 shape)"
        )


class TestSchemaCarriesTheStoredOosColumnP228:
    """The schema-file pins: the column + the twin's INSERT list."""

    def test_the_base_table_carries_the_column(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        assert re.search(
            r"box13_out_of_scope\s+NUMERIC\(19,4\)\s+NOT NULL DEFAULT 0",
            sql,
        ), (
            'gst."return" must carry the stored box13_out_of_scope '
            "column (the v1.2.71 rung — the compute's own figure, "
            "persisted)"
        )
