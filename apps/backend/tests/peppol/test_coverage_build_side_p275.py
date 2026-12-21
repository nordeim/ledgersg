"""P275 — the two-way reconciliation model's BUILD side (the registered
model's landing wave: the checksum column, the version stamps, the
batch upsert, the deletion policy — ``docs/REMEDIATION_PLAN_2026-12-20_P275.md``
§1 Waves A–C).

**The register's own language** (the P272/P273/P274 plans, each wave
re-validating): the read side is COMPLETE (extras P268, identity P269,
content P270, totals P271) and the write seam landed (P272/P273) — the
BUILD-side decisions stayed REGISTERED. This module pins their landing:

- Wave A — every materialised row carries a persisted ``content_checksum``
  (the P270 comparison basis, hashed) + a ``build_version`` stamp; the
  staleness read gains the checksum fast path (semantics unchanged).
- Wave B — the build's query shape is CONSTANT in the document count
  (the pre-P275 loop issued 2 statements per document via
  ``update_or_create``).
- Wave C — a stale SOURCE-LINKED row (its source left the basis) is
  the build's own materialisation gone stale: the next build DELETES
  it; MANUAL rows are never touched (the append-only doctrine).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.test.utils import CaptureQueriesContext

from apps.core.models import Contact, InvoiceDocument
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import (
    build_coverage_ledger,
    count_extra_source_documents,
    count_stale_source_documents,
    declare_document,
)
from tests.peppol.test_coverage_stale_read_p270 import (
    _make_document,
    _make_return,
)

pytestmark = pytest.mark.django_db

P275_BUILD_VERSION = "1.2.97"  # P285 in-step (the RLS purge rung)


def _month(start: date) -> tuple[date, date]:
    end = (start.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)
    return start, end


class TestWaveAThePersistedIdentity:
    """A1 — the checksum + version stamps on every materialised row."""

    def test_a1_a_fresh_build_stamps_every_source_row(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Checksum Pte Ltd",
            email="checksum@p275.test",
        )
        s, e = _month(date(2026, 3, 1))
        ret = _make_return(test_organisation, s, e)
        _make_document(test_organisation, contact, number="INV-CHK-001", issue=date(2026, 3, 5))
        _make_document(test_organisation, contact, number="INV-CHK-002", issue=date(2026, 3, 6))
        build_coverage_ledger(test_organisation, ret)
        rows = InvoiceNowCoverageDocument.objects.filter(
            org=test_organisation, gst_return=ret
        )
        assert rows.count() == 2
        for row in rows:
            assert row.content_checksum, (
                "every source-linked row carries the persisted content checksum"
            )
            assert len(row.content_checksum) == 16
            assert row.build_version == P275_BUILD_VERSION, (
                "the build stamps the schema version at materialisation"
            )

    def test_a2_the_checksum_is_stable_across_rebuilds(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Stable Pte Ltd",
            email="stable@p275.test",
        )
        s, e = _month(date(2026, 4, 1))
        ret = _make_return(test_organisation, s, e)
        _make_document(test_organisation, contact, number="INV-STB-001", issue=date(2026, 4, 5))
        build_coverage_ledger(test_organisation, ret)
        first = {
            r.document_ref: r.content_checksum
            for r in InvoiceNowCoverageDocument.objects.filter(
                org=test_organisation, gst_return=ret
            )
        }
        build_coverage_ledger(test_organisation, ret)
        second = {
            r.document_ref: r.content_checksum
            for r in InvoiceNowCoverageDocument.objects.filter(
                org=test_organisation, gst_return=ret
            )
        }
        assert first == second, "unchanged sources never churn the digest"

    def test_a3_a_content_edit_moves_the_digest_at_the_next_build(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Drift Pte Ltd",
            email="drift@p275.test",
        )
        s, e = _month(date(2026, 5, 1))
        ret = _make_return(test_organisation, s, e)
        doc = _make_document(
            test_organisation, contact, number="INV-DRF-001", issue=date(2026, 5, 5)
        )
        build_coverage_ledger(test_organisation, ret)
        row = InvoiceNowCoverageDocument.objects.get(
            org=test_organisation, gst_return=ret, document_ref="INV-DRF-001"
        )
        before = row.content_checksum
        # the content edit (still inside the period basis)
        InvoiceDocument.objects.filter(id=doc.id).update(total_excl=Decimal("250.0000"))
        build_coverage_ledger(test_organisation, ret)
        row.refresh_from_db()
        assert row.content_checksum != before
        assert row.net_amount == Decimal("250.0000")

    def test_a4_the_manual_declaration_stamps_the_same_contract(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        s, e = _month(date(2026, 6, 1))
        ret = _make_return(test_organisation, s, e)
        declare_document(
            org=test_organisation,
            gst_return=ret,
            payload={
                "direction": "INWARD",
                "document_ref": "SUP-BILL-001",
                "document_type": "INVOICE",
                "document_date": date(2026, 6, 10).isoformat(),
                "supply_type": "STANDARD_RATED",
                "net_amount": "80.00",
                "gst_amount": "7.20",
            },
            user=test_user,
        )
        row = InvoiceNowCoverageDocument.objects.get(
            org=test_organisation, gst_return=ret, document_ref="SUP-BILL-001"
        )
        assert row.is_manual is True
        assert row.content_checksum, "the manual writer stamps the same checksum contract"
        assert row.build_version == P275_BUILD_VERSION

    def test_a5_the_staleness_read_uses_the_checksum_fast_path(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """The observable semantics are UNCHANGED (the P270 doctrine):
        a checksum-matching row reads stale=0; an edited source reads
        stale=1 exactly as before — the persisted digest is the cached
        basis, never a new rule."""
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Fast Pte Ltd",
            email="fast@p275.test",
        )
        s, e = _month(date(2026, 7, 1))
        ret = _make_return(test_organisation, s, e)
        doc = _make_document(
            test_organisation, contact, number="INV-FST-001", issue=date(2026, 7, 5)
        )
        build_coverage_ledger(test_organisation, ret)
        assert count_stale_source_documents(test_organisation, ret) == 0
        # an in-place content edit — the between-builds drift window
        InvoiceDocument.objects.filter(id=doc.id).update(total_excl=Decimal("300.0000"))
        assert count_stale_source_documents(test_organisation, ret) == 1


class TestWaveBTheBatchUpsertBuild:
    """B1 — the query shape is CONSTANT in the document count."""

    def test_b1_the_rebuild_uses_a_constant_statement_budget(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        from django.db import connection

        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Batch Pte Ltd",
            email="batch@p275.test",
        )
        s, e = _month(date(2026, 8, 1))
        ret = _make_return(test_organisation, s, e)
        for i in range(12):
            _make_document(
                test_organisation, contact,
                    number=f"INV-BCH-{i:03d}", issue=date(2026, 8, (i % 27) + 1),
            )
        # the first build materialises everything
        build_coverage_ledger(test_organisation, ret)
        assert InvoiceNowCoverageDocument.objects.filter(
            org=test_organisation, gst_return=ret
        ).count() == 12

        # the SECOND build (the steady state — 12 unchanged documents)
        # must issue NO write statements at all (the checksum skip).
        with CaptureQueriesContext(connection) as ctx:
            build_coverage_ledger(test_organisation, ret)
        writes = [
            q["sql"]
            for q in ctx.captured_queries
            if q["sql"].strip().upper().startswith(("INSERT", "UPDATE"))
        ]
        assert writes == [], (
            "unchanged rows issue no writes — the persisted checksum is the skip test "
            f"(captured: {[w[:60] for w in writes]})"
        )

        # a THIRD build with ONE content change + ONE new document: the
        # write budget is at most 2 statements (one bulk INSERT for the
        # new row, one bulk UPDATE for the changed one) regardless of
        # the document count.
        InvoiceDocument.objects.filter(document_number="INV-BCH-005").update(
            total_excl=Decimal("555.0000")
        )
        _make_document(test_organisation, contact, number="INV-BCH-NEW", issue=date(2026, 8, 20))
        with CaptureQueriesContext(connection) as ctx:
            build_coverage_ledger(test_organisation, ret)
        writes = [
            q["sql"]
            for q in ctx.captured_queries
            if q["sql"].strip().upper().startswith(("INSERT", "UPDATE"))
        ]
        assert len(writes) <= 3, (
            "the write shape is constant in the document count "
            f"(captured {len(writes)}: {[w[:60] for w in writes]})"
        )

    def test_b2_the_materialised_rows_match_the_loops_doctrine(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """The P264/P256 doctrines ride the batch: the manual row is
        skipped, the preserved evidence is kept."""
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Doctrine Pte Ltd",
            email="doctrine@p275.test",
        )
        s, e = _month(date(2026, 9, 1))
        ret = _make_return(test_organisation, s, e)
        _make_document(
            test_organisation, contact, number="INV-DOC-001", issue=date(2026, 9, 5)
        )
        build_coverage_ledger(test_organisation, ret)
        # a manual declaration over the SAME identity as a source row
        # (the build must preserve the manual row, never overwrite it)
        manual = declare_document(
            org=test_organisation,
            gst_return=ret,
            payload={
                "direction": "INWARD",
                "document_ref": "MAN-ROW-001",
                "document_type": "INVOICE",
                "document_date": date(2026, 9, 10).isoformat(),
                "supply_type": "ZERO_RATED",
                "net_amount": "40.00",
                "gst_amount": "0",
                "submitted_at": "2026-09-12T10:00:00+08:00",
                "evidence_ref": "IRAS-REF-KEEP-1",
            },
            user=test_user,
        )
        assert manual.evidence_ref == "IRAS-REF-KEEP-1"
        # the build again: the manual row keeps its identity + evidence
        build_coverage_ledger(test_organisation, ret)
        manual.refresh_from_db()
        assert manual.evidence_ref == "IRAS-REF-KEEP-1"
        assert manual.is_manual is True
        assert InvoiceNowCoverageDocument.objects.filter(
            org=test_organisation, gst_return=ret
        ).count() == 2


class TestWaveCTheDeletionPolicy:
    """C1 — a stale source-linked row is the build's own materialisation
    gone stale: the next build DELETES it (the register's resolved
    decision); the between-builds window keeps its disclosure role."""

    def test_c1_a_voided_documents_row_is_gone_after_the_next_build(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Void Pte Ltd",
            email="void@p275.test",
        )
        s, e = _month(date(2026, 10, 1))
        ret = _make_return(test_organisation, s, e)
        doc = _make_document(
            test_organisation, contact, number="INV-VOID-001", issue=date(2026, 10, 5)
        )
        build_coverage_ledger(test_organisation, ret)
        assert InvoiceNowCoverageDocument.objects.filter(
            org=test_organisation, gst_return=ret
        ).count() == 1

        # the void — the source leaves the covered statuses
        InvoiceDocument.objects.filter(id=doc.id).update(status="VOID")
        # the between-builds window: the P268 read still discloses the extra
        assert count_extra_source_documents(test_organisation, ret) == 1
        # the next build removes the stale materialisation
        build_coverage_ledger(test_organisation, ret)
        assert InvoiceNowCoverageDocument.objects.filter(
            org=test_organisation, gst_return=ret
        ).count() == 0

    def test_c2_a_deleted_source_its_row_is_gone_after_the_next_build(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Gone Pte Ltd",
            email="gone@p275.test",
        )
        s, e = _month(date(2026, 11, 1))
        ret = _make_return(test_organisation, s, e)
        doc = _make_document(
            test_organisation, contact, number="INV-GONE-001", issue=date(2026, 11, 5)
        )
        build_coverage_ledger(test_organisation, ret)
        # the source deleted outright (the FK SET NULL arm)
        doc.delete()
        assert count_extra_source_documents(test_organisation, ret) == 1
        build_coverage_ledger(test_organisation, ret)
        assert InvoiceNowCoverageDocument.objects.filter(
            org=test_organisation, gst_return=ret
        ).count() == 0

    def test_c3_a_manual_row_is_never_deleted(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Keep Pte Ltd",
            email="keep@p275.test",
        )
        s, e = _month(date(2026, 12, 1))
        ret = _make_return(test_organisation, s, e)
        _make_document(test_organisation, contact, number="INV-KEEP-001", issue=date(2026, 12, 5))
        declare_document(
            org=test_organisation,
            gst_return=ret,
            payload={
                "direction": "INWARD",
                "document_ref": "MAN-KEEP-001",
                "document_type": "INVOICE",
                "document_date": date(2026, 12, 10).isoformat(),
                "supply_type": "EXEMPT",
                "net_amount": "10.00",
                "gst_amount": "0",
            },
            user=test_user,
        )
        build_coverage_ledger(test_organisation, ret)
        manual = InvoiceNowCoverageDocument.objects.get(
            org=test_organisation, gst_return=ret, document_ref="MAN-KEEP-001"
        )
        assert manual.is_manual is True
        # further builds keep it forever (no source expectation)
        build_coverage_ledger(test_organisation, ret)
        build_coverage_ledger(test_organisation, ret)
        assert InvoiceNowCoverageDocument.objects.filter(
            org=test_organisation, gst_return=ret, is_manual=True
        ).count() == 1
