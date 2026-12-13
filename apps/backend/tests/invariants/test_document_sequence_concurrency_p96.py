"""P96 — the document-sequence concurrency proof (audit M-05).

The auditor's concern (Assumed, never traced): the number-increment
path could race under concurrency (duplicates = unacceptable for legal
document numbers). The trace shows ``core.get_next_document_number``
is ALREADY atomic — ``SELECT ... FOR UPDATE`` + the increment inside
ONE plpgsql call — so this file is the PROOF the audit asked for
(a concurrency stress test), not a fix: 8 threads x 25 allocations must
produce 200 unique, contiguous numbers.

(Unlike the other P96 files, this test is expected GREEN on the
unchanged tree — it PINS the atomicity so a future refactor that
splits the lock from the increment fails loudly here.)
"""

from __future__ import annotations

import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from django.test import TransactionTestCase

from apps.core.models import DocumentSequence, Organisation

THREADS = 8
ALLOCATIONS_PER_THREAD = 25
TOTAL = THREADS * ALLOCATIONS_PER_THREAD


class DocumentSequenceConcurrencyP96(TransactionTestCase):
    """TransactionTestCase: the threads need to SEE the committed
    sequence row (the TestCase transaction would hide it — the P95 RLS
    test's own precedent for cross-connection behaviour)."""

    @staticmethod
    def _drop_org(org_id) -> None:
        # the self-cleanup the unmanaged tables never get: the committed
        # org + sequence rows must not leak into the next suite run.
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM core.document_sequence WHERE org_id = %s", [str(org_id)])
            cursor.execute("DELETE FROM core.organisation WHERE id = %s", [str(org_id)])

    def test_concurrent_allocations_are_unique_and_contiguous(self) -> None:
        org = Organisation.objects.create(
            id=uuid.uuid4(),
            name="Sequence Stress Org",
            legal_name="Sequence Stress Pte Ltd",
            # unique per run: the unmanaged-table teardown between
            # TransactionTestCase runs is NOT guaranteed for the
            # SQL-First (unmanaged) models — a fixed UEN collides with
            # the row a previous run committed (proven live).
            uen=f"{uuid.uuid4().int % 10**9:09d}P",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M87654321X",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        self.addCleanup(self._drop_org, org.id)
        DocumentSequence.objects.create(
            org=org,
            document_type="SALES_INVOICE",
            prefix="INV-",
            next_number=1,
            padding=5,
        )

        def allocate(_thread_ix):
            # each worker gets Django's per-thread connection
            from django.db import connection

            out = []
            for _ in range(ALLOCATIONS_PER_THREAD):
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT core.get_next_document_number(%s, %s)",
                        [str(org.id), "SALES_INVOICE"],
                    )
                    out.append(int(cursor.fetchone()[0]))
            connection.close()
            return out

        with ThreadPoolExecutor(max_workers=THREADS) as pool:
            lists = list(pool.map(allocate, range(THREADS)))

        numbers = [n for chunk in lists for n in chunk]
        assert len(numbers) == TOTAL
        assert len(set(numbers)) == TOTAL, (
            f"duplicate document numbers allocated under concurrency — "
            f"the legal-numbering invariant is broken: {sorted(numbers)}"
        )
        assert max(numbers) - min(numbers) == TOTAL - 1, (
            f"gaps in the allocated range: min={min(numbers)} "
            f"max={max(numbers)} expected span {TOTAL - 1} (a gap means a "
            f"number was consumed but never handed out)"
        )
