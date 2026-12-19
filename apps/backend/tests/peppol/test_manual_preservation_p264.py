"""P264 Wave E (A04/A07 + N-10) — the coverage provenance + the
manual-evidence immutability (the PR-2 RUNG-2 design over PR-1's
FIX-8).

The validated bugs (this sandbox at ``200d8aca``):

1. The build's ``update_or_create`` overwrote every
   manual-declaration field except ``evidence_ref`` (the P256 c6
   fix's partial guard) — a manual declaration sharing a
   ``document_ref`` with a source document had its supply_type,
   channel, amounts, deadline and counterparty rewritten on every F5
   recompute (A04/A07).
2. PR-1's proposed discriminator (``source_document_id IS NULL``)
   is UNSAFE (N-10): that FK is ``ON DELETE SET_NULL``, so deleting
   a source document would reclassify a derived row as manual.

The fix: the EXPLICIT ``is_manual`` column (the v1.2.88 rung) —
``declare_document`` stamps it TRUE, the build skips manual rows
entirely (a manual declaration OWNS its identity), and the rung's
``coverage_guard_manual_evidence`` trigger makes a manual row's
UPDATE/DELETE refuse at the DB (the append-only doctrine the table
comment always claimed).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 10, 1),
        period_end=date(2026, 12, 31),
        filing_due_date=date(2027, 1, 31),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
        status="COMPUTED",
        filed_at=None,
    )


def _declare(org: Any, ret: Any, user: Any, **overrides: Any) -> Any:
    from apps.peppol.services.coverage_service import declare_document

    payload: dict[str, Any] = {
        "direction": "OUTWARD",
        "document_type": "INVOICE",
        "document_ref": "INV-P264-MANUAL",
        "document_date": "2026-11-15",
        "counterparty_name": "Manual Buyer Pte Ltd",
        "counterparty_uen": "531264401W",
        "channel": "NON_PEPPOL",
        "supply_type": "STANDARD_RATED",
        "net_amount": "500.00",
        "gst_amount": "45.00",
        "evidence_ref": "AP-RECEIPT-P264",
        "submitted_at": "2026-11-20T10:00:00+08:00",
        "exclusion_reason": None,
    }
    payload.update(overrides)
    return declare_document(
        org=org, gst_return=ret, payload=payload, user=user
    )


def _source_document(org: Organisation, number: str) -> Any:
    from apps.core.models import Account, Contact, InvoiceDocument, InvoiceLine, TaxCode

    contact = Contact.objects.create(
        org=org, contact_type="CUSTOMER", name=f"Buyer {number}"
    )
    code = TaxCode.objects.create(
        org=org,
        code=f"SR{number[-4:]}",
        name=f"P264 standard rate {number}",
        rate=Decimal("0.0900"),
        is_gst_charged=True,
        is_input=False,
        is_output=True,
        effective_from=date(2026, 1, 1),
    )
    account = Account.objects.filter(
        org=org, account_type="INCOME"
    ).first()
    if account is None:
        account = Account.objects.create(
            org=org, code="4995", name="P264 Revenue", account_type="INCOME"
        )
    doc = InvoiceDocument.objects.create(
        org=org,
        contact=contact,
        document_number=number,
        document_type="SALES_INVOICE",
        status="APPROVED",
        issue_date=date(2026, 11, 15),
        due_date=date(2026, 12, 15),
        currency="SGD",
        total_excl=Decimal("500.0000"),
        gst_total=Decimal("45.0000"),
        total_incl=Decimal("545.0000"),
    )
    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description="P264 line",
        account=account,
        quantity=Decimal("1"),
        unit_price=Decimal("500.0000"),
        tax_code=code,
        tax_rate=Decimal("0.0900"),
        line_amount=Decimal("500.0000"),
        gst_amount=Decimal("45.0000"),
        total_amount=Decimal("545.0000"),
    )
    return doc


class TestManualProvenanceP264:
    def test_declare_stamps_is_manual_true(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        ret = _make_return(test_organisation)
        row = _declare(test_organisation, ret, test_user)
        assert row.is_manual is True, (
            "declare_document is the manual path — the explicit "
            "provenance stamp rides the create"
        )

    def test_the_build_never_touches_a_manual_row(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """A04/A07 RED: a manual declaration sharing a document_ref
        with a period source document keeps EVERY field through a
        rebuild — the pre-P264 shape overwrote all but evidence_ref."""
        from apps.peppol.services.coverage_service import build_coverage_ledger

        ret = _make_return(test_organisation)
        manual = _declare(
            test_organisation, ret, test_user,
            net_amount="500.00",
            counterparty_name="Manual Buyer Pte Ltd",
        )
        _source_document(test_organisation, "INV-P264-MANUAL")

        build_coverage_ledger(test_organisation, ret)
        build_coverage_ledger(test_organisation, ret)

        manual.refresh_from_db()
        assert manual.is_manual is True
        assert manual.counterparty_name == "Manual Buyer Pte Ltd"
        assert manual.net_amount == Decimal("500.00")
        assert manual.gst_amount == Decimal("45.00")
        assert manual.channel == "NON_PEPPOL"
        assert manual.evidence_ref == "AP-RECEIPT-P264"
        assert manual.supply_type == "STANDARD_RATED"

    def test_the_build_still_refreshes_source_rows(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The control: source-derived rows (is_manual = FALSE) stay
        refreshable — the build's update_or_create is their legal
        mutation."""
        from apps.peppol.services.coverage_service import build_coverage_ledger

        ret = _make_return(test_organisation)
        doc = _source_document(test_organisation, "INV-P264-SRC-1")
        rows = build_coverage_ledger(test_organisation, ret)
        assert len(rows) == 1
        row = rows[0]
        assert row.is_manual is False
        assert row.source_document_id == doc.id

    def test_source_deletion_never_reclassifies_a_manual_row(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """N-10 RED: the discriminator is the explicit column, never
        source_document_id (SET NULL on the source's deletion would
        silently convert a derived row into a 'manual' one under
        PR-1's proposed patch)."""
        from apps.peppol.services.coverage_service import build_coverage_ledger

        ret = _make_return(test_organisation)
        doc = _source_document(test_organisation, "INV-P264-SRC-2")
        build_coverage_ledger(test_organisation, ret)

        doc.delete()  # the FK is ON DELETE SET NULL

        from apps.peppol.models import InvoiceNowCoverageDocument

        row = InvoiceNowCoverageDocument.objects.get(
            org=test_organisation, gst_return=ret, document_ref="INV-P264-SRC-2"
        )
        assert row.source_document_id is None
        assert row.is_manual is False, (
            "N-10: a source-derived row keeps is_manual = FALSE even "
            "after its source document's deletion (the FK SET NULL must "
            "never reclassify provenance)"
        )

    def test_the_rung_trigger_refuses_manual_updates(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        """The DB-level guard (the enforce_allocation_append_only
        idiom): a manual row's UPDATE refuses at the source."""
        from django.db import connection

        ret = _make_return(test_organisation)
        manual = _declare(test_organisation, ret, test_user)

        with (
            pytest.raises(Exception, match="immutable|manual"),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "UPDATE gst.invoicenow_coverage_document "
                "SET evidence_ref = 'FORGED' "
                "WHERE id = %s",
                [manual.id],
            )

    def test_the_rung_trigger_refuses_manual_deletes(
        self, test_organisation: Organisation, test_user: Any
    ) -> None:
        from django.db import connection

        ret = _make_return(test_organisation)
        manual = _declare(test_organisation, ret, test_user)

        with (
            pytest.raises(Exception, match="append-only|manual"),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "DELETE FROM gst.invoicenow_coverage_document "
                "WHERE id = %s",
                [manual.id],
            )
