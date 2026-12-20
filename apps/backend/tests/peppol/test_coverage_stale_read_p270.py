"""P270 — the coverage reads' content honesty (the stale read, the
content arm of the P268/P269 read family).

**The finding (validated at source this session, with a live scratch
reproduction):** the P268 wave gave the GET the two-sided honesty at
the IDENTITY grain — ``missing_source_rows`` (the period's covered
source documents with no ledger row) and ``extra_source_rows``
(source-linked rows whose document left the build's set) — and the
P269 wave made the missing read's membership identity-exact. But a
source document that EDITS its content after the build leaves every
read silent: the amounts arm (``total_excl`` 100 → 250) reads
``missing=0 extra=0`` while the row carries the STALE net/gst; the
date arm (``issue_date`` moved, still inside the period basis) reads
the same silence with the stale ``document_date``. The GET presents
a false all-clear over drifted content — the exact class the P269
registered-models baseline table predicted: "the reads now carry
BOTH sides but only at the IDENTITY grain, never the content grain."

The fix: the READ-side content slice of the registered two-way
reconciliation model — ``count_stale_source_documents`` audits the
SAME content the build materialises. The comparison basis is the
build's OWN ``update_or_create`` defaults recomputed from the source's
CURRENT content (the identity triple + the stable content fields);
the attempt-dependent fields (``channel``, ``evidence_ref`` — the
preserved-evidence doctrine) are NEVER compared — they ride the
transmissions, not the source's content. The MANUAL declarations are
never stale (a manual declaration OWNS its identity — the P256/P264
preservation doctrine); rows whose source LEFT the build's set are
the extras read's rows (the P268 split holds). NO build change, NO
schema rung, NO deletion policy rides this read (the two-way model's
build-side decisions stay REGISTERED).

**The domain rule the RED phase itself surfaced (kept for the next
reader):** the number-edit arm is STRUCTURALLY UNREACHABLE — the
DB's own ``trg_document_number_immutable`` trigger freezes the legal
number after approval (IRAS sequentiality: "the status machine,
payment columns and void fields stay free — only the number is
frozen"), and DRAFT documents (the only editable status) are never
in ``_COVERED_STATUSES``, so a covered source's number cannot drift.
The reachable content drift: the AMOUNTS (a1), the ISSUE DATE (a2),
the DUE DATE → the deadline basis (a3), and the TYPE → the identity
triple (a4). The read's identity-triple comparison still holds the
frozen number as defense in depth (a future trigger relaxation would
surface through it, never silently).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from rest_framework.test import APIClient  # noqa: TC002 — the runtime client

from apps.core.models import Contact, GSTReturn, InvoiceDocument
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import build_coverage_ledger

pytestmark = pytest.mark.django_db


def _make_return(org: Any, start: date, end: date) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=30),
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
    )


def _make_document(
    org: Any,
    contact: Any,
    *,
    number: str,
    issue: date,
    doc_type: str = "SALES_INVOICE",
    tax_point: date | None = None,
    status: str = "SENT",
) -> InvoiceDocument:
    return InvoiceDocument.objects.create(
        org=org,
        document_type=doc_type,
        document_number=number,
        contact=contact,
        issue_date=issue,
        tax_point_date=tax_point,
        due_date=issue,
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        total_excl=Decimal("100.0000"),
        gst_total=Decimal("9"),
        total_incl=Decimal("109.0000"),
        amount_paid=Decimal("0"),
        status=status,
    )


@pytest.fixture
def contact(test_organisation: Any) -> Contact:
    return Contact.objects.create(
        org=test_organisation,
        contact_type="CUSTOMER",
        name="P270 Contact",
        uen="202612347X",
    )


@pytest.fixture
def q1(test_organisation: Any) -> GSTReturn:
    return _make_return(test_organisation, date(2026, 1, 1), date(2026, 3, 31))


def _stale(org: Any, ret: GSTReturn) -> int:
    from apps.peppol.services.coverage_service import (
        count_stale_source_documents,
    )

    return count_stale_source_documents(org, ret)


def _extra(org: Any, ret: GSTReturn) -> int:
    from apps.peppol.services.coverage_service import (
        count_extra_source_documents,
    )

    return count_extra_source_documents(org, ret)


def _missing(org: Any, ret: GSTReturn) -> int:
    from apps.peppol.services.coverage_service import (
        count_unmaterialised_source_documents,
    )

    return count_unmaterialised_source_documents(org, ret)


class TestStaleReadContentP270:
    """Wave A — the read audits the SAME content the build
    materialises (the build's own update_or_create defaults,
    recomputed from the source's CURRENT content)."""

    def test_a1_the_amounts_edit_is_counted(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """A built row whose source document's AMOUNTS are edited
        after the build: the read must answer 1 — the row's net/gst
        no longer match what the build would materialise (the
        pre-P270 tree answers nothing at all: every read stays silent
        over the drifted amounts)."""
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-AMT",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        doc.total_excl = Decimal("250.0000")
        doc.gst_total = Decimal("22.50")
        doc.save()
        assert _stale(test_organisation, q1) == 1, (
            "P270 a1: a source document's amounts edit after the build "
            "leaves the row's materialised net/gst stale — the read must "
            "audit the same content the build materialises"
        )

    def test_a2_the_date_edit_is_counted(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The source's issue_date is edited AFTER the build (STILL
        inside the period basis — not an extras-arm basis move): the
        read must answer 1 (the row's document_date is stale)."""
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-DATE",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        doc.issue_date = date(2026, 3, 5)
        doc.save()
        assert _stale(test_organisation, q1) == 1, (
            "P270 a2: a source document's issue-date edit (still in the "
            "period basis) leaves the row's document_date stale — the "
            "content grain, not just the identity grain"
        )

    def test_a3_the_deadline_basis_edit_is_counted(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The RETURN's filing_due_date is edited after the build: the
        read must answer 1 — the row's deadline no longer matches
        ``_coverage_deadline`` recomputed from the return's CURRENT
        filing dates. (P263's doctrine: the coverage deadline is
        min(filed_at, filing_due_date) — the RETURN's own statutory
        pair, never the document's payment term; a document due-date
        edit is therefore NOT a deadline-drift arm, and the NUMBER-edit
        arm is structurally unreachable — the DB's own immutability
        trigger ``trg_document_number_immutable`` freezes the legal
        number after approval, IRAS sequentiality. The reachable drift:
        the amounts (a1), the issue date (a2), the return's filing
        basis (this row), and the type (a4).)"""
        _make_document(
            test_organisation,
            contact,
            number="INV-DUE",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        q1.filing_due_date = date(2026, 5, 31)
        q1.save()
        assert _stale(test_organisation, q1) == 1, (
            "P270 a3: a return's filing-due-date edit leaves every "
            "row's deadline stale — the P263 statutory pair the build "
            "computes must be recomputed by the read"
        )

    def test_a4_the_type_edit_is_counted_on_both_reads(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The source's document_type is edited SALES_INVOICE →
        SALES_CREDIT_NOTE after the build: the stale read answers 1
        (the row's ledger type INVOICE no longer matches what the
        build would materialise for this source — CREDIT_NOTE) AND
        the missing read answers 1 (the NEW identity has no row — the
        P269 read, honest): both reads carry their own side of the
        drift; the extras read stays silent (the source is STILL in
        the build's basis set under its new type)."""
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-TYPE",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        doc.document_type = "SALES_CREDIT_NOTE"
        doc.save()
        assert _stale(test_organisation, q1) == 1, (
            "P270 a4a: a source document's type edit leaves the row's "
            "ledger type stale — the build would materialise the new "
            "type's identity for this source"
        )
        assert _missing(test_organisation, q1) == 1, (
            "P270 a4b: the new identity (the credit-note ledger type) "
            "has no row — the missing read carries its own side of the "
            "split (the P269 read, honest on the identity grain)"
        )

    def test_a5_the_manual_declaration_is_never_stale(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The preservation control: a manual declaration occupying
        the auto document's EXACT identity triple — the read answers
        0 (a manual declaration OWNS its identity and its content is
        hand-entered; the read never second-guesses it — the
        P256/P264 doctrine)."""
        InvoiceNowCoverageDocument.objects.create(
            org=test_organisation,
            gst_return=q1,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="INV-MANUAL",
            document_date=date(2026, 2, 10),
            counterparty_name="A hand-declared buyer",
            supply_type="STANDARD_RATED",
            net_amount=Decimal("50.0000"),
            gst_amount=Decimal("4.5000"),
            deadline=date(2026, 4, 30),
            is_manual=True,
        )
        _make_document(
            test_organisation,
            contact,
            number="INV-MANUAL",
            issue=date(2026, 2, 15),
        )
        assert _stale(test_organisation, q1) == 0, (
            "P270 a5: a manual declaration's content is the operator's "
            "own assertion — the stale read audits only the rows the "
            "BUILD owns (never is_manual)"
        )

    def test_a6_the_left_set_source_is_never_stale(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The split control: the source VOIDED out of
        _COVERED_STATUSES after the build — the stale read answers 0
        and the extras read answers 1 (the P268 split holds: the
        extras read owns the left-the-set rows; the stale read owns
        the in-set content drift — never both, never neither)."""
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-VOID",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        doc.status = "VOID"
        doc.void_reason = "P270: the left-the-set control arm"
        doc.save()
        assert _stale(test_organisation, q1) == 0, (
            "P270 a6a: a row whose source left the build's set is the "
            "extras read's row, never the stale read's — the clean split"
        )
        assert _extra(test_organisation, q1) == 1, (
            "P270 a6b: the voided source IS an extra — the P268 read "
            "owns the left-the-set side"
        )

    def test_a7_the_aligned_control_reads_zero(
        self, test_organisation: Any, contact: Contact, q1: GSTReturn
    ) -> None:
        """The aligned control: a freshly-built row whose source is
        unchanged — 0 stale (the ordinary happy path; the read must
        never false-positive on a clean ledger)."""
        _make_document(
            test_organisation,
            contact,
            number="INV-OK",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)
        assert _stale(test_organisation, q1) == 0, (
            "P270 a7: a freshly-built, unchanged row is never stale — "
            "the read's comparison basis is exactly the build's own "
            "materialisation"
        )


class TestStaleReadGetP270:
    """Wave A3 — the GET wiring: the additive stale_source_rows key
    and the either-of-three ledger_stale activation (the wiring c2
    idiom: the GET is a read-only span; the rebuild is the write
    seam that refreshes the row)."""

    def test_a8_the_get_reports_the_content_drift_and_recovers(
        self,
        auth_client: APIClient,
        test_organisation: Any,
        contact: Contact,
        q1: GSTReturn,
    ) -> None:
        """Build → edit the source's amounts → the GET answers
        stale_source_rows=1 + activation.ledger_stale=true; the
        rebuild (the write seam) refreshes the row → the GET answers
        stale_source_rows=0 and ledger_stale absent — the drift is
        visible AND recoverable, never a silent false all-clear."""
        doc = _make_document(
            test_organisation,
            contact,
            number="INV-GET",
            issue=date(2026, 2, 10),
        )
        build_coverage_ledger(test_organisation, q1)

        url = (
            f"/api/v1/{test_organisation.id}/"
            f"peppol/invoice-now-coverage/?return_id={q1.id}"
        )
        before = auth_client.get(url)
        assert before.status_code == 200, before.content[:200]
        body = before.json()
        assert body.get("stale_source_rows") == 0, (
            "P270 a8a: a freshly-built, unchanged ledger reads clean"
        )

        doc.total_excl = Decimal("250.0000")
        doc.gst_total = Decimal("22.50")
        doc.save()

        drifted = auth_client.get(url)
        assert drifted.status_code == 200
        body = drifted.json()
        assert body.get("stale_source_rows") == 1, (
            "P270 a8b: a source document's amounts edit must surface "
            "through the GET as stale_source_rows — the pre-P270 GET "
            "presented a false all-clear over drifted content"
        )
        assert body.get("activation", {}).get("ledger_stale") is True, (
            "P270 a8c: the ledger_stale activation flag names the "
            "content drift (the either-of-three basis)"
        )

        # the write seam refreshes the row; the read is clean again
        build_coverage_ledger(test_organisation, q1)
        recovered = auth_client.get(url)
        assert recovered.status_code == 200
        body = recovered.json()
        assert body.get("stale_source_rows") == 0, (
            "P270 a8d: the rebuild refreshes the row — the drift is "
            "recoverable at the write seam (the read is honest both "
            "sides)"
        )
        assert body.get("activation", {}).get("ledger_stale") is None, (
            "P270 a8e: a refreshed ledger reads clean — ledger_stale "
            "absent (never a stale false-positive)"
        )
