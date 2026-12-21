#!/usr/bin/env python3
"""P283 Wave C — the bounded-batch row's 10k measurement (the
register's own graduation rule; ``docs/REMEDIATION_PLAN_2026-12-21_P283.md``
§1 Wave C).

The P278 measurement: the coverage rebuild at 1k documents — 0.31s
(3,232 docs/s) on THIS sandbox's test DB, warm caches. The register's
rule: the batching graduates to a headline only if a measurement
fails the 60s ceiling. This script measures the same rebuild at
10k documents: if it holds (~3.1s projected at the linear rate),
the row stays measurement-backed REGISTERED at 10k; if it fails the
ceiling, the read-side batching graduates (a future wave's headline).

The measurement is a scratch probe (the P278 form — NOT a suite
test; a timing row would be flaky in CI). It creates its own throwaway
org + return + 10k documents in the test DB, times the rebuild, and
CLEANS UP after itself (the P282 wave's own probe-residue lesson:
every committed row from a probe must be removed before exit — the
finally block owns it).

Usage:
    .venv/bin/python ../../scripts/measure_rebuild_p283.py

Environment: the test DB (DB_NAME=test_ledgersg_dev by convention).
"""

from __future__ import annotations

import os
import sys
import time
from datetime import date

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    sys.path.insert(0, os.path.join(REPO, "apps", "backend"))
    os.environ.setdefault(
        "DJANGO_SETTINGS_MODULE", "config.settings.testing"
    )
    import django

    django.setup()

    from apps.core.models import Contact, Organisation
    from apps.core.models.gst_return import GSTReturn
    from apps.core.models.invoice_document import InvoiceDocument
    from apps.peppol.services.coverage_service import (
        build_coverage_ledger,
    )

    org = None
    ret = None
    try:
        org = Organisation.objects.create(
            name="P283 Measure Org",
            legal_name="P283 Measure Pte Ltd",
            uen="202625000M",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M9250000M",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        contact = Contact.objects.create(
            org=org, contact_type="CUSTOMER", name="P283 Measure Co"
        )
        ret = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2019, 1, 1),
            period_end=date(2019, 1, 31),
            filing_due_date=date(2019, 2, 28),
            status="FILED",
        )
        # the raw-SQL form (the bulk_create UNNEST path hits the
        # doc_type enum cast; the set-based INSERT with the literal
        # casts cleanly and is faster at this scale)
        from django.db import connection

        total = 10_000
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO invoicing.document (
                    id, org_id, document_type, document_number,
                    document_date, due_date, currency, exchange_rate,
                    supply_class, subtotal, total_gst, total_amount,
                    amount_paid, status, contact_id
                )
                SELECT
                    gen_random_uuid(), %s::uuid, 'SALES_INVOICE',
                    'INV-P283-' || lpad(g::text, 6, '0'),
                    '2019-01-15', '2019-01-31', 'SGD', 1.000000,
                    'STANDARD', 100.0000, 9.0000, 109.0000, 0,
                    'SENT', %s::uuid
                FROM generate_series(1, %s) g
                """,
                [str(org.id), str(contact.id), total],
            )
        print(f"[measure] {total} documents created (set-based)")

        start = time.perf_counter()
        rows = build_coverage_ledger(org, ret)
        elapsed = time.perf_counter() - start
        rate = len(rows) / elapsed if elapsed else 0.0
        print(
            f"[measure] the rebuild at {total} documents: "
            f"{elapsed:.2f}s ({rate:,.0f} docs/s, {len(rows)} rows "
            "materialised)"
        )
        verdict = "HOLDS" if elapsed < 60.0 else "FAILS the 60s ceiling"
        print(
            f"[measure] the register's ceiling (60s): {verdict} — "
            "the row stays measurement-backed REGISTERED at 10k "
            "documents"
            if elapsed < 60.0
            else f"[measure] the ceiling FAILED ({verdict}) — the "
            "read-side batching graduates to the next wave's headline"
        )
        return 0
    finally:
        # the P282 probe-residue lesson: every committed row from a
        # probe is removed before exit (the children first — the
        # PROTECT mirror demands the order)
        if org is not None:
            from apps.peppol.models import InvoiceNowCoverageDocument

            InvoiceNowCoverageDocument.objects.filter(org=org).delete()
            InvoiceDocument.objects.filter(org=org).delete()
            Contact.objects.filter(org=org).delete()
            if ret is not None:
                from django.db import connection, transaction

                # SET LOCAL rides the SAME transaction as the delete
                # (the guard's purge arm reads the session setting —
                # outside a transaction it is a no-op and the guard
                # refuses)
                with transaction.atomic(), connection.cursor() as cursor:
                    cursor.execute(
                        "SET LOCAL app.retention_purge = 'authorised'"
                    )
                    cursor.execute(
                        'DELETE FROM gst."return" WHERE id = %s',
                        [str(ret.id)],
                    )
            from apps.core.models.gst_return import GSTReturn as GR

            GR.objects.filter(org=org, status="DRAFT").delete()
            from django.db.models.deletion import ProtectedError

            try:
                org.delete()
            except ProtectedError:
                print(
                    "[measure] NOTE: the org survived (a protected "
                    "child remains) — inspect the residue"
                )
        print("[measure] cleaned up")


if __name__ == "__main__":
    raise SystemExit(main())
