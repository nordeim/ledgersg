"""P324 / Wave B — the supersession persistence + the typed reversal
result (the 2026-12-28 audit report 5's M-1 + M-2, both validated at
source this session).

The pre-fix posture (confirmed at source on the P323 tree):

- **M-1:** the F7 supersession block mutated the in-memory
  ``declaration`` dict AFTER ``gst_return.save()`` — the filing's
  LAST save of the statutory row — so ``supersession_reversal``
  never persisted (the POST response showed the reversal entry id;
  a later GET returned none — r5's own exhibit: "the audit trail
  loses the reversal entry id"). The FILED-row immutability trigger
  forbids a second save — the fix is ordering.
- **M-2:** ``reverse_apportionment_adjustment`` returned a bare
  ``None`` for BOTH nothing-to-reverse AND refused-reversal; both
  lanes labelled ``no_apportionment_entry`` (r5's exhibit: with no
  open period for the filing day both candidates refuse and the
  ledger silently stays at the stale figure while the declaration
  says nothing-to-reverse). The amend path used the same reason text.

The fix (docs/REMEDIATION_PLAN_2026-12-29_P324.md §1 Wave B): the
stamp + reversal block relocated ABOVE the filing's own save (the
evidence persists — no second save of the FILED row), the typed
result ``{"reversed", "skipped"}`` distinguishes the refusal (with
the verbatim cause) from nothing-to-reverse on BOTH callers (the F7
supersession seam + the amend lane), and the reversal walks its
date candidates BEFORE the F7's own FILED save lands (the
not-yet-FILED F7 never locks its own period against the source's
reversal — the pre-fix refusal cause r5 exhibited).
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from django.utils import timezone

from apps.core.models import (
    Account,
    AppUser,
    FiscalPeriod,
    GSTReturn,
    Organisation,
)
from apps.gst.services import GSTReturnService
from tests.gst.test_f7_supersession_reversal_p318 import (
    _computed_then_file,
    _current_period,
    _draft_return,
    _fixture,
    _post_all,
)

pytestmark = pytest.mark.django_db


class TestTheSupersessionPersistenceP324:
    """M-1's own row: the reversal evidence PERSISTS."""

    def test_b1_the_reversal_block_survives_the_re_read(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """r5's M-1 exhibit, closed: after the F7's filing, a FRESH
        re-read of the statutory row still carries the
        ``supersession_reversal`` block with the landed entry_id (the
        pre-fix POST showed it, the GET lost it)."""
        org = test_organisation
        _current_period(org)
        docs = _fixture(org, test_accounts)
        _post_all(org, docs, test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        assert (result.apportioned_input_tax or Decimal("0.00")) > 0
        f5 = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P324-B1",
        )

        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=f5.id, reason="the P324 persistence probe"
        )
        filed_f7 = _computed_then_file(
            org, f7, test_user, "IRAS-P324-F7-B1"
        )
        assert filed_f7.status == "FILED"

        # THE re-read: the declaration's supersession block persists
        fresh = GSTReturn.objects.get(id=filed_f7.id)
        declaration = dict(fresh.filing_declaration or {})
        reversal_block = declaration.get("supersession_reversal")
        assert reversal_block is not None, (
            "the supersession_reversal block must persist on the FILED "
            "row (r5's M-1: the pre-fix block lived only in the POST "
            "response's in-memory dict)"
        )
        assert reversal_block.get("posted") is True
        assert reversal_block.get("entry_id"), "the landed entry_id persists"

    def test_b2_the_no_entry_skip_is_the_typed_word(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """M-2's no-entry lane: a source with NO apportionment entry
        (the a4-class substrate) — the persisted skip reason is the
        typed ``no_entry_to_reverse``, never the blanket
        ``no_apportionment_entry`` that masked the refusal lane."""
        org = test_organisation
        _current_period(org)

        row = _draft_return(org)
        row.status = "FILED"
        row.filing_declaration = {"amendments": []}
        row.save()
        f5 = row

        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=f5.id, reason="the typed skip probe"
        )
        filed_f7 = _computed_then_file(
            org, f7, test_user, "IRAS-P324-F7-B2"
        )
        fresh = GSTReturn.objects.get(id=filed_f7.id)
        declaration = dict(fresh.filing_declaration or {})
        reversal_block = declaration.get("supersession_reversal") or {}
        assert reversal_block.get("skip_reason") == "no_entry_to_reverse", (
            "the nothing-to-reverse lane carries its own typed word "
            "(r5's M-2: the blanket label masked the refusal lane)"
        )


class TestTheTypedReversalResultP324:
    """M-2's own shape: the result is typed, the refusal named."""

    def test_b3_the_service_result_is_the_typed_pair(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The typed contract: ``{"reversed", "skipped"}`` — the
        no-entry lane answers ``no_entry_to_reverse`` (never a bare
        None), and the landed lane answers the entry with a NULL
        skip."""
        from apps.gst.services import apportionment_service

        org = test_organisation
        _current_period(org)
        docs = _fixture(org, test_accounts)
        _post_all(org, docs, test_user.id)

        row = _draft_return(org)
        GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        f5 = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P324-B3",
        )

        # the no-entry lane: a return with NO apportionment entry
        # (a DIFFERENT period — the overlap gate refuses a second
        # FILED F5 in the same one)
        from datetime import date as _date

        bare = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=_date(2024, 2, 1),
            period_end=_date(2024, 2, 29),
            filing_due_date=_date(2024, 3, 31),
            status="FILED",
            filing_declaration={"amendments": []},
        )
        typed = apportionment_service.reverse_apportionment_adjustment(
            org, bare, test_user.id
        )
        assert isinstance(typed, dict), (
            "the typed result contract (the pre-fix bare None)"
        )
        assert typed["reversed"] is None
        assert typed["skipped"] == "no_entry_to_reverse"

        # the landed lane: the source's own reversal answers the entry
        landed = apportionment_service.reverse_apportionment_adjustment(
            org, f5, test_user.id
        )
        assert isinstance(landed, dict)
        assert landed["reversed"] is not None
        assert landed["skipped"] is None

    def test_b4_the_reversal_lands_before_the_f7_locks_the_period(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """r5's M-2 refusal exhibit, closed: with NO open fiscal period
        covering TODAY (the filing day), the pre-fix code refused the
        source's reversal at BOTH candidates — the F7 row itself (then
        FILED in the DB) locked its own period_end against the
        reversal. The relocated block walks the candidates BEFORE the
        F7's own FILED save lands — the not-yet-FILED F7 never locks
        the period, and the source's reversal lands at its own
        period_end (the source's exclusion covers the F5 row)."""
        org = test_organisation
        _current_period(org)
        docs = _fixture(org, test_accounts)
        _post_all(org, docs, test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        assert (result.apportioned_input_tax or Decimal("0.00")) > 0
        f5 = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P324-B4",
        )
        assert f5.status == "FILED"

        # the filing day has NO open fiscal period (r5's exhibit shape)
        today = timezone.localdate()
        FiscalPeriod.objects.filter(
            org=org, start_date__lte=today, end_date__gte=today, is_open=True
        ).update(is_open=False)

        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=f5.id, reason="the locked-period probe"
        )
        filed_f7 = _computed_then_file(
            org, f7, test_user, "IRAS-P324-F7-B4"
        )
        assert filed_f7.status == "FILED"
        fresh = GSTReturn.objects.get(id=filed_f7.id)
        declaration = dict(fresh.filing_declaration or {})
        reversal_block = declaration.get("supersession_reversal") or {}
        assert reversal_block.get("posted") is True, (
            "the source's reversal LANDS at its own period_end — the "
            "not-yet-FILED F7 never locks the period (the pre-fix "
            "refusal cause: the already-saved FILED F7 row covering "
            "its own period_end)"
        )


class TestTheAmendLaneTypedSkipP324:
    """M-2's amend-path rider (r5: "The amend path uses the same
    reason text")."""

    def test_b5_the_amend_skip_is_the_typed_word(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """The amend lane on a source with NO apportionment entry:
        the amendments trail's skip reason is the typed
        ``no_entry_to_reverse`` (never the blanket
        ``no_apportionment_entry``)."""
        org = test_organisation
        _current_period(org)

        row = _draft_return(org)
        row.status = "FILED"
        row.filing_declaration = {"amendments": []}
        row.save()

        amended = GSTReturnService.amend_return(
            org_id=org.id, return_id=row.id,
            reason="the P324 amend typed-skip probe",
            filer_id=test_user.id,
        )
        assert amended.status == "AMENDED"
        declaration = dict(amended.filing_declaration or {})
        amendments = declaration.get("amendments", [])
        assert amendments, "the amendment record lands"
        gl_block = amendments[-1].get("apportionment_reversal") or {}
        assert gl_block.get("skip_reason") == "no_entry_to_reverse", (
            "the amend path's own typed word (r5: the same reason text "
            "masked the refusal lane here too)"
        )
