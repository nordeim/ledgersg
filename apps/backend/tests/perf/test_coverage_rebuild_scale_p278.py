"""P278 Wave B — the coverage-rebuild benchmark at SCALE (report 1's
OPS-01 measurement arm, the register's measurement-first row;
``docs/REMEDIATION_PLAN_2026-12-20_P278.md`` §1 B).

OPS-01: "Coverage rebuilds scale with the whole period" — reasoned,
not benchmarked: the service collects period IDs, transmission
data, lines, existing rows and output in memory, and performs
update_or_create per source. The register's doctrine is
measurement-first: this module ESTABLISHES the measurement — a
1,000-document period (documents + lines, bulk-created), the full
``build_coverage_ledger`` walk, the wall time RECORDED in the
assertion message and pinned under a generous regression ceiling.

The ceiling (60s for the 1k walk) exists to catch the pathological
class — a 10x regression refuses, not the 5% machine noise. If the
honest measurement lands inside the budget, the bounded-batch /
set-based reconciliation stays REGISTERED (a design change without a
proven need); if it FAILS, the batching fix is the NEXT wave's
headline.
"""

from __future__ import annotations

import time
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import (
    Account,
    Contact,
    InvoiceDocument,
    Organisation,
    TaxCode,
)
from apps.core.models.gst_return import GSTReturn
from apps.peppol.services.coverage_service import build_coverage_ledger

pytestmark = pytest.mark.django_db

THE_SCALE = 1_000
# the generous regression ceiling (the pathological class, not the
# noise floor) — the first honest measurement is recorded in the
# assertion message; re-pin THIS constant only with a fresh
# measurement and a reason, never to make a failure pass
THE_CEILING_SECONDS = 60.0


def _make_org() -> Organisation:
    return Organisation.objects.create(
        name="P278 Benchmark Org",
        legal_name="P278 Benchmark Pte Ltd",
        uen="202619BMK1G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M9BMK0011X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


class TestTheCoverageRebuildAtScale:
    """B1 — the honest first measurement of the 1k-document period's
    full rebuild walk (OPS-01's profile ask)."""

    def test_b1_the_1k_document_rebuild_lands_inside_the_ceiling(
        self, test_user: Any
    ) -> None:
        org = _make_org()
        gst_return = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
        )
        contact = Contact.objects.create(
            org=org, contact_type="CUSTOMER", name="P278 Bench Co",
            email="bench@p278.test",
        )
        tax_code = TaxCode.objects.create(
            org=org,
            code="SR9",
            name="P278 Standard 9%",
            rate=Decimal("0.09"),
            is_gst_charged=True,
            is_input=False,
            is_output=True,
            effective_from=date(2026, 1, 1),
        )
        account = Account.objects.create(
            org=org, code="4999", name="P278 Bench Revenue",
            account_type="INCOME",
        )

        # the 1k source documents + their lines, seeded via raw SQL
        # with explicit enum casts (the ORM's bulk UNNEST path cannot
        # cast the doc_type enum; the seeding time is NOT the
        # measurement — only the rebuild walk below is timed)
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO invoicing.document (
                    id, org_id, document_type, document_number, contact_id,
                    document_date, due_date, currency, exchange_rate,
                    supply_class, subtotal, total_gst, total_amount,
                    amount_paid, status
                )
                SELECT gen_random_uuid(), %s::uuid,
                       'SALES_INVOICE'::invoicing.doc_type,
                       'INV-P278-' || lpad(g::text, 5, '0'),
                       %s::uuid, '2026-01-15', '2026-02-15', 'SGD',
                       1.000000, 'STANDARD', 100.0000, 9.0000, 109.0000,
                       0, 'SENT'::invoicing.doc_status
                FROM generate_series(1, %s) AS g
                """,
                [str(org.id), str(contact.id), THE_SCALE],
            )
            cursor.execute(
                """
                INSERT INTO invoicing.document_line (
                    id, org_id, document_id, line_number, description,
                    account_id, quantity, unit_price, tax_code_id,
                    tax_rate, line_amount, gst_amount, total_amount
                )
                SELECT gen_random_uuid(), %s::uuid, d.id, 1,
                       'P278 benchmark line', %s::uuid, 1, 100.0000,
                       %s::uuid, 0.09, 100.0000, 9.0000, 109.0000
                FROM invoicing.document d
                WHERE d.org_id = %s::uuid
                """,
                [str(org.id), str(account.id), str(tax_code.id), str(org.id)],
            )
        assert InvoiceDocument.objects.filter(org=org).count() == THE_SCALE

        started = time.monotonic()
        ledger = build_coverage_ledger(org, gst_return)
        elapsed = time.monotonic() - started

        # the walk's output contract at scale: every source document
        # materialised its coverage row (the membership basis holds at
        # 1k — the rebuild neither drops nor duplicates at scale)
        assert len(ledger) == THE_SCALE, (
            f"the 1k rebuild materialised {len(ledger)} rows (expected "
            f"{THE_SCALE}) — the membership basis must hold at scale"
        )
        assert elapsed < THE_CEILING_SECONDS, (
            f"the 1k-document coverage rebuild took {elapsed:.2f}s — over "
            f"the {THE_CEILING_SECONDS}s pathological-regression ceiling "
            "(OPS-01's scaling ask is now MEASURED, not reasoned: the "
            "bounded-batch/set-based reconciliation row graduates from "
            "REGISTERED to the next wave's headline)"
        )
        print(
            f"\n[P278-B1] the 1k-document rebuild walk: {elapsed:.2f}s "
            f"({THE_SCALE / elapsed:.0f} docs/s) — recorded as this "
            "wave's measurement baseline (the ceiling: "
            f"{THE_CEILING_SECONDS}s, the pathological class)"
        )
