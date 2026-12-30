"""P330 / Wave A — the below-direct Box-7 REDUCTION posting (the
2026-12-29 audit reports 1/4/5's H-02, reproduced LIVE by two
independent auditors and validated at source this session).

The pre-fix posture (the P324 N-1 closure's own residual): when the
filed Box 7 falls BELOW the directly-attributable input tax,
``post_apportionment_adjustment`` answered the typed ``derived_negative``
skip and the filing proceeded — the ledger's 1600 kept the FULL
directly-attributable claim while the statutory row filed less. On the
F7 path the superseded return's adjustment is ALSO reversed, so the
ledger landed at the bare direct figure (the auditors' exhibit: F5
filed at 20.00, F7 filed at 10.00, GL 1600 = 18.00 — an S$8.00
overstatement). The P324 A8 row codified the divergence (it asserted
GL 18.00 against a filed 10.00).

The fix: the negative derived figure posts the CONTROLLED REDUCTION —
Cr 1600 |derived| / Dr the DIRECT input-tax pool's expense accounts
pro-rata (the claimable purchase lines by account) — the same
idempotency pair, candidate walk and typed result, with
``"direction": "reduction"`` riding the result and the declaration.
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from uuid import UUID
from django.db import connection

from apps.core.models import (
    Account,
    AppUser,
    FiscalPeriod,
    GSTReturn,
    JournalEntry,
    Organisation,
)
from apps.gst.services import GSTReturnService, apportionment_service
from tests.gst.test_filing_evidence_snapshot_p324 import (
    _computed_return,
    _gl,
)

pytestmark = pytest.mark.django_db


def _entries(org: Organisation, return_id: UUID) -> list[JournalEntry]:
    return list(
        JournalEntry.objects.filter(
            org_id=org.id, source_type="GST_APPORTIONMENT", source_id=return_id
        ).order_by("entry_date", "created_at")
    )


def _legs(org: Organisation, entry: JournalEntry) -> list[tuple[str, Decimal, Decimal]]:
    """(account code, debit, credit) per leg of one entry."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT a.code, l.debit, l.credit FROM journal.line l "
            "JOIN coa.account a ON a.id = l.account_id WHERE l.entry_id = %s "
            "ORDER BY a.code",
            [str(entry.id)],
        )
        return [(r[0], Decimal(r[1]), Decimal(r[2])) for r in cursor.fetchall()]


class TestTheBelowDirectReductionP330:
    def test_a1_the_reduction_posts_and_the_ledger_equals_the_filed_box7(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """THE exhibit: Box 7 reviewed to 10.00 (computed 23.49, direct
        18.00) — the filing posts the 8.00 reduction and ∑GL(1600)
        equals the FILED Box 7 (never the bare 18.00 the A8 row
        codified)."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("10.0000")},
            override_reason="P330: the below-direct disallowance",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P330-A1",
        )
        assert filed.status == "FILED", "the statutory filing stands"
        assert _gl(org.id, "1600") == Decimal("10.0000"), (
            "∑GL(1600) == the FILED Box 7 (the direct 18.00 − the 8.00 "
            "reduction — the ledger never claims input tax the return "
            "did not)"
        )
        declaration = dict(filed.filing_declaration or {})
        gl_block = declaration.get("apportionment_gl") or {}
        assert gl_block.get("posted") is True, "the reduction LANDED"
        assert gl_block.get("direction") == "reduction", (
            "the declaration discloses the entry's direction"
        )
        assert gl_block.get("derived") == "-8.00"

    def test_a2_the_reduction_legs_credit_1600_and_debit_the_direct_pool(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The double entry: Cr 1600 the reduction / Dr the DIRECT
        input-tax pool's expense account (the TX purchase's own 5000)
        the same figure — balanced, the disallowed claim re-expensed."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("10.0000")},
            override_reason="P330: the legs probe",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P330-A2",
        )
        entries = _entries(org, filed.id)
        assert len(entries) == 1, "exactly one apportionment entry for the return"
        legs = _legs(org, entries[0])
        debit_total = sum(leg[1] for leg in legs)
        credit_total = sum(leg[2] for leg in legs)
        assert debit_total == Decimal("8.00") and credit_total == Decimal("8.00")
        assert ("1600", Decimal("0"), Decimal("8.00")) in legs, "Cr 1600 the reduction"
        assert ("5000", Decimal("8.00"), Decimal("0")) in legs, (
            "Dr the direct pool's expense account (the TX line's own account)"
        )

    def test_a3_the_f7_below_direct_cycle_leaves_a_coherent_ledger(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The auditors' LIVE exhibit, closed end to end: the F5 filed
        at 20.00 (GL 20.00) → the F7 reviewed to 10.00 → the source's
        2.00 adjustment reversed AND the F7's 8.00 reduction posted →
        ∑GL(1600) == the F7's FILED Box 7 (10.00), never the bare
        18.00 the pre-fix lane left."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("20.0000")},
            override_reason="P330: the F5 partial allowance",
        )
        f5 = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P330-A3-F5",
        )
        assert _gl(org.id, "1600") == Decimal("20.0000")

        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=f5.id, reason="the P330 below-direct correction"
        )
        f7 = GSTReturnService.generate_f5(org_id=org.id, return_id=f7.id)
        assert f7.status == "COMPUTED"
        GSTReturnService.review_return(
            org_id=org.id, return_id=f7.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("10.0000")},
            override_reason="P330: the F7 below-direct correction",
        )
        filed_f7 = GSTReturnService.file_return(
            org_id=org.id, return_id=f7.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P330-A3-F7",
        )
        assert filed_f7.status == "FILED"
        assert _gl(org.id, "1600") == Decimal("10.0000"), (
            "∑GL(1600) == the F7's FILED Box 7 (20.00 − the reversed 2.00 "
            "− the 8.00 reduction)"
        )
        fresh = GSTReturn.objects.get(id=filed_f7.id)
        declaration = dict(fresh.filing_declaration or {})
        assert (declaration.get("supersession_reversal") or {}).get("posted") is True
        assert (declaration.get("apportionment_gl") or {}).get("direction") == "reduction"

    def test_a4_the_service_is_idempotent_and_reverses_as_a_pair(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The service-level contract: a second call skips
        ``already_posted``; the reduction entry takes its reversal
        (the flipped legs — Dr 1600 / Cr the expense account)."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("10.0000")},
            override_reason="P330: the idempotency probe",
        )
        # the service reads the ROW (the filing seam's own re-read) —
        # the review's override lives on the database row, not on the
        # compute's returned in-memory object
        result = GSTReturn.objects.get(id=result.id)
        first = apportionment_service.post_apportionment_adjustment(
            org, result, test_user.id
        )
        assert first["posted"] is not None and first["direction"] == "reduction"
        assert _gl(org.id, "1600") == Decimal("10.0000")
        second = apportionment_service.post_apportionment_adjustment(
            org, result, test_user.id
        )
        assert second == {"posted": None, "skipped": "already_posted"}
        assert _gl(org.id, "1600") == Decimal("10.0000"), "no double reduction"

        reversal = apportionment_service.reverse_apportionment_adjustment(
            org, result, test_user.id
        )
        assert reversal["reversed"] is not None
        assert _gl(org.id, "1600") == Decimal("18.0000"), (
            "the reversal restores the direct claim (the flipped pair)"
        )

    def test_a5_a_degenerate_direct_pool_is_the_typed_skip(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """No claimable purchase line in the period (the direct pool is
        empty) while the derived figure is negative — the honest
        ``degenerate_direct_pool`` skip, disclosed on the declaration;
        the filing itself stands."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        # move the direct TX purchase OUT of the period after the
        # compute (the pool composition re-reads the books)
        from apps.core.models import InvoiceDocument

        direct_doc = InvoiceDocument.objects.filter(
            org=org, document_type="PURCHASE_INVOICE", lines__tax_code__is_claimable=True
        ).first()
        assert direct_doc is not None
        InvoiceDocument.objects.filter(pk=direct_doc.pk).update(
            tax_point_date=None, issue_date=result.period_end + _days(400)
        )
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("10.0000")},
            override_reason="P330: the degenerate probe",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P330-A5",
        )
        assert filed.status == "FILED"
        gl_block = (dict(filed.filing_declaration or {})).get("apportionment_gl") or {}
        assert gl_block.get("skip_reason") == "degenerate_direct_pool"


def _days(count: int) -> timedelta:
    return timedelta(days=count)
