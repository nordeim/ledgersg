"""P312 Wave B — the apportionment posting's honest lanes (the P311
register's M-1 + L-2, re-validated at HEAD this session).

The register (the lanes traced at source):
- **M-1** the posting ran AFTER ``gst_return.save()``, dated
  ``timezone.localdate()``, riding ``assert_not_gst_locked`` — an early
  filing (today inside the return's own period: the just-saved FILED row
  covers today) refused the posting; the swallow (``except Exception``)
  answered Box 7 with the apportioned figure and NO 1600 re-class,
  nothing operator-visible.
- **L-2** no savepoint around the posting inside the outer atomic — a
  DB error poisoned the outer transaction → the whole filing 500s.

The fix (executed): the posting moves ABOVE the save; the entry date
walks the candidates ``[today, period_end]``; the skip lanes become
operator-visible (the typed ``filing_declaration.apportionment_gl``);
the posting rides its own savepoint.

Rows (RED-first):
- b1  the early-filing lane: a return whose period covers today (the
      self-lock shape) still POSTS — dated ``period_end`` (the candidate
      walk's second candidate).
- b2  the degenerate pool: the apportioned figure exists, no positive
      residual row does — the declaration discloses the typed skip.
- b3  the savepoint lane: a DB-error simulation mid-posting leaves the
      filing transaction usable — the filing lands, the declaration
      carries the ``posting_error`` skip.
- b4  the amend disclosure lane: a reversal skip (no entry exists) is
      disclosed in the amendments trail, never silent.
- b5  the healthy control: the happy-path posting still lands and the
      declaration carries the truth (the P310 C4 gate's companion).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.db import connection

from apps.core.models import (
    Account,
    AppUser,
    FiscalPeriod,
    GSTReturn,
    InvoiceDocument,
    Organisation,
)
from apps.gst.services import GSTReturnService

# the P310 reconciliation test's own fixture helpers (the same fixture
# family: taxable 1000 + exempt 650, a claimable TX purchase and a
# TX-RE residual purchase — rate 1000/1650, apportioned 5.49)
from tests.gst.test_gl_f5_reconciliation_p310 import (
    _current_period,
    _draft_return,
    _fixture,
    _gl,
    _post_all,
)

pytestmark = pytest.mark.django_db


def _declaration(return_row: GSTReturn) -> dict[str, Any]:
    decl = return_row.filing_declaration or {}
    return decl


def _open_period_for(org: Organisation, day: date) -> None:
    """An OPEN fiscal period covering ``day`` (the P324 idiom,
    date-parameterised: P341 — on the 1st of a month YESTERDAY lies in
    a period the today-only helper never opens)."""
    from apps.core.models import FiscalPeriod, FiscalYear

    fy, _ = FiscalYear.objects.get_or_create(
        org=org,
        label=f"FY{day.year}",
        defaults={
            "start_date": date(day.year, 1, 1),
            "end_date": date(day.year, 12, 31),
            "is_closed": False,
        },
    )
    FiscalPeriod.objects.get_or_create(
        org=org,
        label=f"{day.year}-{day.month:02d}",
        defaults={
            "fiscal_year": fy,
            "period_number": day.month,
            "start_date": date(day.year, day.month, 1),
            "end_date": date(
                day.year,
                day.month,
                (date(day.year, day.month + 1, 1) - date(day.year, day.month, 1)).days
                if day.month < 12
                else 31,
            ),
            "is_open": True,
        },
    )


class TestTheEarlyFilingLane:
    def test_b1_early_filing_posts_dated_period_end(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The out-of-order/self-lock shapes: a return whose period ended
        yesterday files TODAY, and another FILED return covers today —
        the today candidate is GST-locked, so the posting must fall
        back to the period end date (the candidate walk's own lane)."""
        from django.utils import timezone

        org = test_organisation
        _open_period_for(org, timezone.localdate())
        _open_period_for(org, timezone.localdate() - timedelta(days=1))
        sale, exempt, p_tx, p_txre = _fixture(org, test_accounts)
        _post_all(org, (sale, exempt, p_tx, p_txre), test_user.id)

        today = timezone.localdate()
        yesterday = today - __import__("datetime").timedelta(days=1)
        period_end = yesterday if yesterday >= date(2024, 2, 2) else date(2024, 2, 29)
        row = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2024, 1, 1),
            period_end=period_end,
            filing_due_date=date(2024, 3, 31),
            status="DRAFT",
        )
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        apportioned = result.apportioned_input_tax or Decimal("0.00")
        assert apportioned > 0, "the fixture must apportion"

        # the out-of-order lock: an ALREADY-FILED return covers today
        # (a later period filed first) — today is GST-locked
        GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=today,
            period_end=today + __import__("datetime").timedelta(days=1),
            filing_due_date=today + __import__("datetime").timedelta(days=30),
            status="FILED",
            filed_at=timezone.now(),
        )

        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P312-B1",
        )
        assert filed.status == "FILED"

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT e.entry_date FROM journal.entry e "
                "WHERE e.org_id = %s AND e.source_type = 'GST_APPORTIONMENT' "
                "AND e.source_id = %s",
                [str(org.id), str(row.id)],
            )
            entries = cursor.fetchall()
        assert len(entries) == 1, (
            "the early-filing lane must still post (RED at HEAD: the "
            "self-lock refused and the swallow hid it) — declaration: "
            f"{_declaration(filed).get('apportionment_gl')!r}"
        )
        assert entries[0][0] == row.period_end, (
            "the self-lock lane posts dated the period end (the "
            "candidate walk's second candidate)"
        )
        decl = _declaration(filed)
        assert decl.get("apportionment_gl", {}).get("posted") is True


class TestTheDisclosureLanes:
    def test_b2_degenerate_pool_discloses(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The apportioned figure with NO positive residual row (the
        amendment-history edge): the filing proceeds, the declaration
        carries the typed skip — never a silent Box-7-without-GL."""
        org = test_organisation
        _current_period(org)
        sale, exempt, p_tx, p_txre = _fixture(org, test_accounts)
        _post_all(org, (sale, exempt, p_tx, p_txre), test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        assert (result.apportioned_input_tax or Decimal("0.00")) > 0

        # the degenerate pool: strip the residual documents' pool share
        # by moving their period outside the return's window (the row
        # shape an amendment history leaves behind) — the COMPUTED row
        # keeps its filed figures (the compute already ran), while the
        # LIVE pool the posting reads is now degenerate
        InvoiceDocument.objects.filter(org=org, id__in=[p_txre.id]).update(
            tax_point_date=date(2023, 1, 1),
        )
        row.refresh_from_db()
        assert (row.apportioned_input_tax or Decimal("0.00")) > 0, (
            "the computed figures persist (the amendment-history shape)"
        )

        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P312-B2",
        )
        decl = _declaration(filed)
        gl_note = decl.get("apportionment_gl")
        assert gl_note is not None, (
            "the skip lane must disclose (RED at HEAD: the silent skip)"
        )
        assert gl_note.get("posted") is False
        skip = gl_note.get("skip_reason") or ""
        assert (
            skip == "degenerate_pool" or skip.startswith("posting_refused:")
        ), f"the typed skip reason, got {skip!r}"

    def test_b4_amend_reversal_skip_discloses(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """A return that never posted (no apportioned figure) takes its
        amendment: the amendments trail discloses the reversal skip —
        never a silent vanish."""
        org = test_organisation
        _current_period(org)
        row = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P312-B4",
        )
        decl = _declaration(filed)
        # a fixture with no apportioned figure: the filing disclosed
        # the no-figure skip (itself the disclosure lane) OR posted;
        # either way the amendment below discloses the reversal lane
        amended = GSTReturnService.amend_return(
            org_id=org.id, return_id=row.id,
            reason="P312 b4 amendment lane", filer_id=test_user.id,
        )
        decl2 = _declaration(amended)
        amendments = decl2.get("amendments") or []
        assert amendments, "the amendments trail exists"
        last = amendments[-1]
        if (decl.get("apportionment_gl") or {}).get("posted") is not True:
            assert "apportionment_reversal" in last, (
                "the reversal skip discloses in the amendments trail "
                "(RED at HEAD: the silent skip)"
            )


class TestTheSavepointLane:
    def test_b3_db_error_leaves_filing_usable(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
        monkeypatch: Any,
    ) -> None:
        """The L-2 lane: a DB-level failure inside the posting rolls
        back to the savepoint — the filing transaction stays usable and
        the FILED row lands with the posting_error disclosure."""
        org = test_organisation
        _current_period(org)
        sale, exempt, p_tx, p_txre = _fixture(org, test_accounts)
        _post_all(org, (sale, exempt, p_tx, p_txre), test_user.id)

        row = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)

        from apps.gst.services import apportionment_service

        def _exploding_post(org_row: Any, gst_return: Any, user_id: Any) -> Any:
            raise Exception("the simulated DB-level failure")

        original = apportionment_service.post_apportionment_adjustment
        monkeypatch.setattr(
            apportionment_service, "post_apportionment_adjustment",
            _exploding_post,
        )
        filed = None
        try:
            filed = GSTReturnService.file_return(
                org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
                filing_reference="IRAS-ACK-P312-B3",
            )
        finally:
            monkeypatch.setattr(
                apportionment_service,
                "post_apportionment_adjustment",
                original,
            )
        # the filing survived the poisoned-posting class (RED at HEAD:
        # the TransactionManagementError 500)
        assert filed is not None and filed.status == "FILED"
        decl = _declaration(filed)
        gl_note = decl.get("apportionment_gl")
        assert gl_note is not None and gl_note.get("posted") is False
        assert gl_note.get("skip_reason") == "posting_error"


class TestTheHealthyControl:
    def test_b5_happy_path_posts_and_discloses(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The control row: the healthy posting still lands and the
        declaration carries the truth (the P310 C4 gate's companion —
        the standing invariant never regressed)."""
        org = test_organisation
        _current_period(org)
        sale, exempt, p_tx, p_txre = _fixture(org, test_accounts)
        _post_all(org, (sale, exempt, p_tx, p_txre), test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        apportioned = result.apportioned_input_tax or Decimal("0.00")
        assert apportioned > 0

        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P312-B5",
        )
        assert filed.status == "FILED"
        assert _gl(org.id, "1600") == result.box7_input_tax_claimable, (
            "the P310 reconciliation invariant holds (the posting still "
            "lands above the save — the reordering never broke it)"
        )
        decl = _declaration(filed)
        assert decl.get("apportionment_gl", {}).get("posted") is True
