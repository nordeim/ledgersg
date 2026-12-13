"""P125 — the SGD base-amount history backfill (audit 2's H-02).

The audit's fix text: "…and **backfilling history**". The honest
conservative cut validated in the plan:

- an unstamped line on an **SGD** document carries its own correct
  SGD base amounts (the 1.0 rate — ``line_amount`` IS the base), so
  the schema's §13 accumulated-migration ladder gains a v1.2.25 rung
  that stamps ``base_line_amount = line_amount``,
  ``base_gst_amount = gst_amount`` and ``base_total_amount =
  total_amount`` for exactly those rows (idempotent by construction:
  once stamped, the WHERE no longer matches);
- an unstamped line on an **FX** document is deliberately NOT
  stamped — the historical rate is unknowable post-hoc, and
  inventing one would misstate history the other way. Those rows
  stay governed by the ``legacy_fallback_rows`` count + the P125
  REVIEWED filing gate.

This file pins BOTH the rung's presence in database_schema.sql (the
anchor — the drift pin: the migration must actually ship in the
schema file) and its semantics (extract the UPDATE text from the
schema file and execute it against fixture rows — the test exercises
the exact statement a v1.2.24 host runs).
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from apps.core.models import InvoiceLine
from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from apps.core.models import Account, Organisation, TaxCode

pytestmark = pytest.mark.django_db

SCHEMA_FILE = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the §13 ladder rung's anchor — the migration block's opening comment
RUNG_ANCHOR = "-- P125 (v1.2.25)"


def _hex() -> str:
    import uuid

    return uuid.uuid4().hex[:6]


def _extract_rung_sql() -> str:
    """Extract the v1.2.25 backfill UPDATE from the schema file — the
    exact statement a legacy host executes via the §13 ladder."""
    text = SCHEMA_FILE.read_text()
    assert RUNG_ANCHOR in text, (
        f"the v1.2.25 backfill rung is missing from database_schema.sql "
        f"(expected the {RUNG_ANCHOR!r} anchor in the §13 ladder)"
    )
    start = text.index(RUNG_ANCHOR)
    update_start = text.index("UPDATE", start)
    update_end = text.index(";", update_start)
    return text[update_start : update_end + 1]


def _unstamped_doc(org, currency):
    contact = create_test_contact(org, name=f"backfill-{_hex()}")
    return create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        issue_date=date(2023, 6, 15),
        due_date=date(2023, 7, 15),
        status="APPROVED",
        total_excl=Decimal("100.00"),
        gst_total=Decimal("9.00"),
        total_incl=Decimal("109.00"),
        document_number=f"INV-P125-{currency[:2]}-{_hex()}",
        currency=currency,
    )


def _unstamped_line(org, doc, account, tax_code):
    # the pre-P82 shape: base_* left at their DEFAULT 0 (unstamped),
    # line_amount non-zero — the exact row the F5 fallback reads.
    return InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description="unstamped legacy line",
        account=account,
        quantity=Decimal("1"),
        unit_price=Decimal("100.00"),
        tax_code=tax_code,
        tax_rate=tax_code.rate,
        line_amount=Decimal("100.00"),
        gst_amount=Decimal("9.00"),
        total_amount=Decimal("109.00"),
    )


class TestTheSGDBaseBackfillRung:
    def test_the_rung_exists_in_the_schema(self) -> None:
        """The drift pin: the migration ships in database_schema.sql
        (a v1.2.24 host re-runs it via the §13 ladder)."""
        sql = _extract_rung_sql()
        assert "invoicing.document_line" in sql
        assert "base_line_amount" in sql

    def test_sgd_unstamped_rows_get_their_provable_base(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The SGD row: line_amount IS the SGD base (rate 1.0) — the
        rung stamps all three base columns to the provably-correct
        values."""
        doc = _unstamped_doc(test_organisation, "SGD")
        line = _unstamped_line(test_organisation, doc, test_accounts["4000"], test_tax_codes["SR"])

        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(_extract_rung_sql())

        line.refresh_from_db()
        assert line.base_line_amount == Decimal("100.00")
        assert line.base_gst_amount == Decimal("9.00")
        assert line.base_total_amount == Decimal("109.00")

    def test_fx_unstamped_rows_are_deliberately_left_unstamped(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """The conservative cut: an FX row's historical rate is
        unknowable post-hoc — the rung must NOT invent a base amount;
        the row stays governed by the count + the REVIEWED gate."""
        doc = _unstamped_doc(test_organisation, "USD")
        line = _unstamped_line(test_organisation, doc, test_accounts["4000"], test_tax_codes["SR"])

        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(_extract_rung_sql())

        line.refresh_from_db()
        assert line.base_line_amount == Decimal("0") or line.base_line_amount == Decimal("0.0000")
        assert line.base_gst_amount == Decimal("0") or line.base_gst_amount == Decimal("0.0000")

    def test_the_rung_is_idempotent(
        self,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_tax_codes: dict[str, TaxCode],
    ) -> None:
        """A second pass is a no-op (the WHERE no longer matches a
        stamped row) — the §13 ladder's re-run contract."""
        doc = _unstamped_doc(test_organisation, "SGD")
        line = _unstamped_line(test_organisation, doc, test_accounts["4000"], test_tax_codes["SR"])

        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(_extract_rung_sql())
            cursor.execute(_extract_rung_sql())  # the re-run

        line.refresh_from_db()
        assert line.base_line_amount == Decimal("100.00")

    def test_the_rung_scopes_to_nonzero_lines_only(self) -> None:
        """The count's own shape (line_amount <> 0): a zero-value
        unstamped line (e.g. a comment-only row) is not the fallback
        seam and must not be stamped either."""
        sql = _extract_rung_sql()
        assert re.search(r"COALESCE\(dl\.line_amount, 0\)\s*<>\s*0", sql), (
            "the rung must scope to non-zero line amounts (the same "
            "shape as the legacy_fallback_rows count)"
        )
