"""P271 — the coverage totals' status-vocabulary honesty (the DECLARED
bucket, the totals-grain arm of the P249→P270 read family).

**The finding (validated at source this session, with a live scratch
reproduction — a pytest module run at ``4edb5462``, captured, then
deleted):** the P263 split gave the computed-status vocabulary its
fifth member — ``DECLARED`` (a row whose ``submitted_at`` is set but
whose ``evidence_ref`` is null: "an operator's declaration of intent,
never a statutory submission", the P263 addendum's own words) — but the
P249-born ``totals`` dict was never widened. A DECLARED row fell into
NO bucket: the five keys (``submitted``/``pending``/``overdue``/
``excluded``/``never_submitted``) predate the split, and the
aggregation loop carries no ``DECLARED`` arm. Measured at source: the
DECLARED row read ``totals = {submitted: 0, pending: 0, overdue: 0,
excluded: 0, never_submitted: 0}`` while ``len(rows) == 1`` — an
ALL-ZERO totals dict over a covered document. The consumer-visible
consequences: the web dialog's green all-clear ("Every covered
document carries its submission evidence or an honest exclusion") was
FALSE over a DECLARED row (it carries neither); the never_submitted
callout ("covered document(s) with no submission evidence") was blind
to it; a CLI consumer reading only the totals could not see the row
at all; and the row's status chip rendered unstyled (STATUS_STYLES
carried no DECLARED key).

The fix (the read-side totals slice, the same family pattern P268
used for the extras read): ``coverage_position``'s totals gain the
additive ``declared`` member; the loop counts DECLARED rows into it.
``_row_status`` itself is UNCHANGED (the five-status vocabulary and
its precedence — DECLARED over OVERDUE past the deadline — are the
P263 doctrine); ``never_submitted``'s membership is UNCHANGED (the
P249 r5 never-ATTEMPTED doctrine: PENDING + OVERDUE only — a
declaration is the operator's own assertion of intent, never the
"required documents never attempted" gap IRAS asks about); NO build
change, NO schema rung, NO deletion policy rides this wave (the
two-way model's build-side decisions stay REGISTERED).
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any
from unittest.mock import patch

import pytest
from django.utils import timezone

from apps.core.models import Contact, GSTReturn
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import (
    build_coverage_ledger,
    count_extra_source_documents,
    count_stale_source_documents,
    count_unmaterialised_source_documents,
    coverage_position,
)
from tests.peppol.test_coverage_stale_read_p270 import (
    _make_document,
    _make_return,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def contact(test_organisation: Any) -> Contact:
    return Contact.objects.create(
        org=test_organisation,
        contact_type="CUSTOMER",
        name="P271 Contact",
        uen="202612349B",
    )


@pytest.fixture
def q1(test_organisation: Any) -> GSTReturn:
    return _make_return(test_organisation, date(2026, 1, 1), date(2026, 3, 31))


def _row(org: Any, ret: GSTReturn, ref: str) -> InvoiceNowCoverageDocument:
    return InvoiceNowCoverageDocument.objects.get(
        org=org, gst_return=ret, document_ref=ref
    )


def _position(org: Any, ret: GSTReturn, today: date) -> dict[str, Any]:
    with patch("apps.peppol.services.coverage_service._tz.localdate", return_value=today):
        return coverage_position(org, ret)


def _disjoint(totals: dict[str, int]) -> int:
    """The exhaustive-vocabulary invariant: the five DISJOINT buckets
    (submitted + declared + pending + overdue + excluded) must count
    every row exactly once — len(rows) for any period."""
    return (
        totals["submitted"]
        + totals["declared"]
        + totals["pending"]
        + totals["overdue"]
        + totals["excluded"]
    )


class TestDeclaredTotalsP271:
    """Wave A1 — the totals carry the DECLARED member (the P263
    vocabulary's fifth status joins the P249-born aggregation)."""

    def test_a1_the_declared_row_counts_in_its_own_bucket(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The scratch reproduction's exact arm, now the gate: a built
        row whose submitted_at is set and whose evidence_ref stays null
        reads declared=1 — never the all-zero totals the pre-P271
        position answered over it."""
        _make_document(
            test_organisation, contact, number="INV-P271-DECL", issue=date(2026, 2, 1)
        )
        build_coverage_ledger(test_organisation, q1)
        row = _row(test_organisation, q1, "INV-P271-DECL")
        row.submitted_at = timezone.make_aware(
            datetime(2026, 2, 15, 9, 0, 0)
        )
        row.evidence_ref = None
        row.save()

        position = _position(test_organisation, q1, date(2026, 3, 1))
        assert position["rows"][0]["submission_status"] == "DECLARED", (
            "P271 a1 premise: the row reads DECLARED (the P263 doctrine)"
        )
        totals = position["totals"]
        assert totals["declared"] == 1, (
            "P271 a1 RED: the DECLARED row counts in its own bucket "
            f"(got {totals!r})"
        )
        assert _disjoint(totals) == len(position["rows"]), (
            "P271 a1: the disjoint-five sum counts every row exactly once"
        )

    def test_a2_the_submitted_control_keeps_the_split_clean(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The same row with evidence_ref set reads SUBMITTED —
        declared=0, submitted=1 (the P263 evidence split holds)."""
        _make_document(
            test_organisation, contact, number="INV-P271-SUB", issue=date(2026, 2, 1)
        )
        build_coverage_ledger(test_organisation, q1)
        row = _row(test_organisation, q1, "INV-P271-SUB")
        row.submitted_at = timezone.make_aware(
            datetime(2026, 2, 15, 9, 0, 0)
        )
        row.evidence_ref = "IRAS-P271-001"
        row.save()

        position = _position(test_organisation, q1, date(2026, 3, 1))
        totals = position["totals"]
        assert position["rows"][0]["submission_status"] == "SUBMITTED"
        assert totals["declared"] == 0
        assert totals["submitted"] == 1
        assert _disjoint(totals) == len(position["rows"])

    def test_a3_the_pending_control_holds_the_pre_fix_buckets(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """Neither field set: the P249 buckets are untouched by this
        wave (declared=0, pending=1, never_submitted=1)."""
        _make_document(
            test_organisation, contact, number="INV-P271-PEND", issue=date(2026, 2, 1)
        )
        build_coverage_ledger(test_organisation, q1)

        position = _position(test_organisation, q1, date(2026, 3, 1))
        totals = position["totals"]
        assert position["rows"][0]["submission_status"] == "PENDING"
        assert totals["declared"] == 0
        assert totals["pending"] == 1
        assert totals["never_submitted"] == 1
        assert _disjoint(totals) == len(position["rows"])

    def test_a4_the_declared_row_never_joins_never_submitted(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The never-ATTEMPTED doctrine (P249 r5): never_submitted
        stays PENDING + OVERDUE — a declaration is the operator's own
        assertion of intent, never the "required documents never
        attempted" gap IRAS asks about."""
        _make_document(
            test_organisation, contact, number="INV-P271-NSD", issue=date(2026, 2, 1)
        )
        build_coverage_ledger(test_organisation, q1)
        row = _row(test_organisation, q1, "INV-P271-NSD")
        row.submitted_at = timezone.make_aware(
            datetime(2026, 2, 15, 9, 0, 0)
        )
        row.evidence_ref = None
        row.save()

        position = _position(test_organisation, q1, date(2026, 3, 1))
        assert position["totals"]["never_submitted"] == 0, (
            "P271 a4: the DECLARED row never joins never_submitted "
            "(the never-ATTEMPTED doctrine)"
        )

    def test_a5_the_past_deadline_declared_row_stays_in_its_bucket(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """DECLARED takes precedence over OVERDUE_NEVER_SUBMITTED in
        _row_status (the P263 precedence, unchanged) — the totals
        follow the vocabulary exactly: the row stays declared=1, never
        overdue, past the deadline."""
        _make_document(
            test_organisation, contact, number="INV-P271-LATE", issue=date(2026, 2, 1)
        )
        build_coverage_ledger(test_organisation, q1)
        row = _row(test_organisation, q1, "INV-P271-LATE")
        row.submitted_at = timezone.make_aware(
            datetime(2026, 2, 15, 9, 0, 0)
        )
        row.evidence_ref = None
        row.save()

        position = _position(test_organisation, q1, date(2026, 6, 1))
        assert position["rows"][0]["submission_status"] == "DECLARED", (
            "P271 a5 premise: the P263 precedence holds (the row reads "
            "DECLARED past its deadline, never OVERDUE_NEVER_SUBMITTED)"
        )
        totals = position["totals"]
        assert totals["declared"] == 1
        assert totals["overdue"] == 0
        assert _disjoint(totals) == len(position["rows"])

    def test_a6_the_exhaustive_vocabulary_period(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """One row of EACH status in one period: every bucket 1,
        never_submitted 2 (PENDING + OVERDUE — the P249 r5 doctrine),
        the disjoint-five sum == 5 == len(rows). The exhaustive
        vocabulary counts every row exactly once."""
        for ref in (
            "INV-P271-V1",
            "INV-P271-V2",
            "INV-P271-V3",
            "INV-P271-V4",
            "INV-P271-V5",
        ):
            _make_document(
                test_organisation, contact, number=ref, issue=date(2026, 2, 1)
            )
        build_coverage_ledger(test_organisation, q1)

        v1 = _row(test_organisation, q1, "INV-P271-V1")  # SUBMITTED
        v1.submitted_at = timezone.make_aware(datetime(2026, 2, 15, 9, 0, 0))
        v1.evidence_ref = "IRAS-P271-V1"
        v1.save()

        v2 = _row(test_organisation, q1, "INV-P271-V2")  # DECLARED
        v2.submitted_at = timezone.make_aware(datetime(2026, 2, 16, 9, 0, 0))
        v2.evidence_ref = None
        v2.save()

        # v3 stays untouched: PENDING (in date)
        v4 = _row(test_organisation, q1, "INV-P271-V4")  # OVERDUE (deadline past)
        v4.deadline = date(2026, 2, 10)
        v4.save()

        v5 = _row(test_organisation, q1, "INV-P271-V5")  # EXCLUDED
        v5.exclusion_reason = "Imported under an approved GST scheme (IMS)."
        v5.save()

        position = _position(test_organisation, q1, date(2026, 3, 1))
        totals = position["totals"]
        assert (totals["submitted"], totals["declared"], totals["pending"],
                totals["overdue"], totals["excluded"]) == (1, 1, 1, 1, 1), (
            f"P271 a6: the exhaustive-vocabulary period (got {totals!r})"
        )
        assert totals["never_submitted"] == 2, (
            "P271 a6: never_submitted = PENDING + OVERDUE (the P249 r5 "
            "doctrine, unchanged)"
        )
        assert _disjoint(totals) == 5 == len(position["rows"])

    def test_a7_the_get_surface_carries_the_additive_key_and_stays_orthogonal(
        self, test_organisation: Any, contact: Any, q1: Any
    ) -> None:
        """The coverage_position surface (the GET's own serialisation
        source) carries the additive declared key, and the two read
        families stay ORTHOGONAL: a DECLARED row touches neither the
        three staleness figures nor the ledger_stale activation."""
        _make_document(
            test_organisation, contact, number="INV-P271-ORTHO", issue=date(2026, 2, 1)
        )
        build_coverage_ledger(test_organisation, q1)
        row = _row(test_organisation, q1, "INV-P271-ORTHO")
        row.submitted_at = timezone.make_aware(
            datetime(2026, 2, 15, 9, 0, 0)
        )
        row.evidence_ref = None
        row.save()

        position = _position(test_organisation, q1, date(2026, 3, 1))
        assert position["totals"]["declared"] == 1

        # the staleness family is untouched by the DECLARED state —
        # the row's identity/content/membership are all aligned
        assert count_unmaterialised_source_documents(test_organisation, q1) == 0
        assert count_extra_source_documents(test_organisation, q1) == 0
        assert count_stale_source_documents(test_organisation, q1) == 0
        assert "activation" in position, (
            "the activation block rides the same response the GET wraps"
        )
