"""P333 / Wave A2 + A3 — the apportionment service's allocation and the
direct pool's population (the 2026-12-30 remediation wave).

**A2 — the zero-cent leg (the H-02 class).** ``_allocate`` kept every
positive-weight account in its result even when the largest-remainder
share rounded to 0 cents, so a ``0.00`` leg was emitted;
``journal_service`` refuses the line ("Line must have either debit or
credit amount"), the candidate walk treats the refusal as a blocked
date and the WHOLE GL adjustment is skipped (``posting_refused``) — GL
1600 then diverges from the filed Box 7. The fix: only legs with a
share > 0 are returned; the remainder logic is untouched (a tiny
account whose remainder wins a cent still receives it).

**A3 — the direct pool's document types.** ``_direct_pool_composition``
filtered ``document_type::text LIKE 'PURCHASE%'`` — which admits
PURCHASE_ORDER — while the compute and the sibling ``_pool_composition``
use the three posting purchase types. A purchase order's lines must
not weight the direct pool.
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal

import pytest

from apps.core.models import (
    Account,
    AppUser,
    FiscalPeriod,
    InvoiceDocument,
    JournalEntry,
    Organisation,
)
from apps.gst.services import GSTReturnService, apportionment_service
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice
from tests.gst.test_filing_evidence_snapshot_p324 import (
    _current_period,
    _draft_return,
    _fixture,
    _gl,
    _line,
    _tax_code,
)

pytestmark = pytest.mark.django_db

TWO_PLACES = Decimal("0.01")

# the exhibit's account ids (the unit probe — any stable keys)
SUPPLIES = uuid.UUID("00000000-0000-0000-0000-000000000001")
BANK = uuid.UUID("00000000-0000-0000-0000-000000000002")
A = uuid.UUID("00000000-0000-0000-0000-00000000000a")
B = uuid.UUID("00000000-0000-0000-0000-00000000000b")
C = uuid.UUID("00000000-0000-0000-0000-00000000000c")


class TestTheZeroCentLegIsNeverEmittedP333:
    def test_a2u1_the_tiny_share_rounds_to_nothing_and_is_dropped(self) -> None:
        """THE unit exhibit: a 500.00 pool member beside a 0.07 member,
        10.00 to allocate — the 0.07 share floors to 0 cents (its
        remainder 0.44 loses the residue cent to the 0.56 remainder),
        so NO 0.00 leg rides the result and the legs still sum to
        EXACTLY 10.00."""
        legs = apportionment_service._allocate(
            Decimal("10.00"), {SUPPLIES: Decimal("500.00"), BANK: Decimal("0.07")}
        )
        assert all(amount > 0 for amount in legs.values()), (
            f"P333 A2: no leg may carry 0.00 (journal_service refuses the line "
            f"and the whole adjustment is skipped); got {legs}"
        )
        assert BANK not in legs
        assert legs == {SUPPLIES: Decimal("10.00")}
        assert sum(legs.values(), Decimal("0")) == Decimal("10.00")

    def test_a2u2_the_remainder_logic_still_gives_a_floored_account_its_cent(self) -> None:
        """Dropping zero legs must not disturb the remainder walk: with
        weights {1, 1, 0.5} and THREE cents to allocate, the 0.5-weight
        account's exact share is 0.6 — it FLOORS to zero but carries the
        LARGEST remainder, so the residue cent is its own: all three
        accounts end at one cent each, summing exactly to the total."""
        legs = apportionment_service._allocate(
            Decimal("0.03"), {A: Decimal("1"), B: Decimal("1"), C: Decimal("0.5")}
        )
        assert legs == {A: Decimal("0.01"), B: Decimal("0.01"), C: Decimal("0.01")}
        assert sum(legs.values(), Decimal("0")) == Decimal("0.03")

    def test_a2u3_a_tie_leaves_one_winner_and_no_zero_loser(self) -> None:
        """Two equal weights over one cent: the deterministic tie order
        (remainder desc, then id asc) picks ONE account; the loser's
        zero share is not a leg."""
        legs = apportionment_service._allocate(Decimal("0.01"), {B: Decimal("1"), A: Decimal("1")})
        assert legs == {A: Decimal("0.01")}

    def test_a2u4_every_positive_share_survives_and_sums_exactly(self) -> None:
        """The control: three accounts whose shares are all ≥ 1 cent
        keep their pro-rata legs (largest-remainder) and sum exactly to
        the total — the pre-P333 contract, unchanged."""
        legs = apportionment_service._allocate(
            Decimal("100.00"), {A: Decimal("1"), B: Decimal("1"), C: Decimal("1")}
        )
        assert legs == {A: Decimal("33.34"), B: Decimal("33.33"), C: Decimal("33.33")}
        assert sum(legs.values(), Decimal("0")) == Decimal("100.00")

    def test_a2u5_the_degenerate_pool_stays_empty(self) -> None:
        """No positive weight → no legs (the caller's typed skip)."""
        assert apportionment_service._allocate(Decimal("10.00"), {A: Decimal("-5.00")}) == {}
        assert apportionment_service._allocate(Decimal("10.00"), {}) == {}


def _tiny_claimable_purchase(
    org: Organisation, account: Account, *, doc_type: str, status: str, gst: Decimal
) -> InvoiceDocument:
    """A claimable TX purchase line (net = gst / 9%, cents-rounded)
    booked to ``account`` — as a posting bill or as a purchase order,
    per the probe (the document TYPE and STATUS are the probe's own)."""
    supplier = create_test_contact(org, is_customer=False)
    code = _tax_code(
        org,
        code=f"TX{_uuid_hex()}",
        rate=Decimal("0.09"),
        is_input=True,
        is_output=False,
        is_claimable=True,
    )
    net = (gst / Decimal("0.09")).quantize(TWO_PLACES)
    doc = create_test_invoice(
        org,
        supplier,
        document_type=doc_type,
        issue_date=date(2024, 1, 10),
        due_date=date(2024, 2, 10),
        status=status,
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"{doc_type[:3]}-P333-{_uuid_hex()}",
        currency="SGD",
    )
    _line(org, doc, code, account, net, gst)
    return doc


def _uuid_hex() -> str:
    return uuid.uuid4().hex[:8]


class TestTheBelowDirectFilingWithATinyShareAccountP333:
    def test_a2i_the_reduction_posts_and_the_ledger_equals_the_filed_box7(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """THE integration exhibit: the P330 substrate (direct 18.00 in
        5000) plus a 0.01 claimable purchase in 6100; Box 7 reviewed to
        10.00 → the 8.01 reduction. The 6100 share of 8.01 is 0.44
        cents — it floors to zero. Pre-fix the 0.00 leg refused the
        whole entry (``posting_refused``) and GL 1600 stayed at 18.01
        against a filed 10.00; the fix posts the entry and the ledger
        follows the statutory row."""
        org = test_organisation
        _current_period(org)
        docs = _fixture(org, test_accounts)
        tiny = _tiny_claimable_purchase(
            org,
            test_accounts["6100"],
            doc_type="PURCHASE_INVOICE",
            status="APPROVED",
            gst=Decimal("0.01"),
        )
        for doc in (*docs, tiny):
            JournalService.post_invoice(org.id, doc, user_id=test_user.id)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=_draft_return(org).id)
        assert result.status == "COMPUTED"
        assert result.box7_input_tax_claimable == Decimal("23.50"), (
            "the substrate: direct 18.01 + the 5.49 apportioned residual"
        )
        assert _gl(org.id, "1600") == Decimal("18.01"), "the books before the filing"

        GSTReturnService.review_return(
            org_id=org.id,
            return_id=result.id,
            reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("10.0000")},
            override_reason="P333: the tiny-share below-direct probe",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=result.id,
            filed_by_id=test_user.id,
            filing_reference="MYTAX-P333-A2I",
        )

        assert filed.status == "FILED", "the statutory filing stands"
        gl_block = dict(filed.filing_declaration or {}).get("apportionment_gl") or {}
        assert gl_block.get("posted") is True, (
            f"P333 A2: the reduction must LAND (pre-fix skip: {gl_block.get('skip_reason')!r})"
        )
        assert gl_block.get("direction") == "reduction"
        assert gl_block.get("derived") == "-8.01"
        assert _gl(org.id, "1600") == Decimal("10.0000"), (
            "∑GL(1600) == the FILED Box 7 (18.01 − the 8.01 reduction)"
        )
        # the entry's legs: Cr 1600 8.01 / Dr 5000 8.01 — and NO 6100 leg
        entry = JournalEntry.objects.get(
            org_id=org.id, source_type="GST_APPORTIONMENT", source_id=filed.id
        )
        legs = _legs(entry)
        assert legs == [
            ("1600", Decimal("0"), Decimal("8.01")),
            ("5000", Decimal("8.01"), Decimal("0")),
        ], "the zero-share 6100 account is simply absent from the entry"

    def test_a3_a_purchase_order_never_weights_the_direct_pool(
        self, test_organisation: Organisation
    ) -> None:
        """A3: the same 5.00 claimable TX line is a PURCHASE_ORDER's —
        the direct pool over its period must not carry the account.
        The control: as a PURCHASE_INVOICE the line IS in the pool."""
        org = test_organisation
        _current_period(org)
        account = _scratch_expense_account(org)
        jan = (date(2024, 1, 1), date(2024, 1, 31))  # the fixture's issue month
        po = _tiny_claimable_purchase(
            org, account, doc_type="PURCHASE_ORDER", status="SENT", gst=Decimal("5.00")
        )
        assert po.document_type == "PURCHASE_ORDER" and po.status == "SENT"
        pool = apportionment_service._direct_pool_composition(org.id, *jan)
        assert pool == {}, (
            f"P333 A3: a purchase order's lines must not weight the direct pool; got {pool}"
        )

        bill = _tiny_claimable_purchase(
            org, account, doc_type="PURCHASE_INVOICE", status="APPROVED", gst=Decimal("5.00")
        )
        assert bill.document_type == "PURCHASE_INVOICE"
        pool = apportionment_service._direct_pool_composition(org.id, *jan)
        assert pool == {account.id: Decimal("5.00")}, "the control: the posting bill IS the pool"


def _scratch_expense_account(org: Organisation) -> Account:
    """A digits-only 61xx expense account (the chart's code CHECK)."""
    code = f"61{uuid.uuid4().int % 100:02d}"
    return Account.objects.create(
        org=org, code=code, name=f"P333 scratch {code}", account_type="EXPENSE_ADMIN"
    )


def _legs(entry: JournalEntry) -> list[tuple[str, Decimal, Decimal]]:
    """(account code, debit, credit) per leg, by account code."""
    from django.db import connection

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT a.code, l.debit, l.credit FROM journal.line l "
            "JOIN coa.account a ON a.id = l.account_id WHERE l.entry_id = %s "
            "ORDER BY a.code",
            [str(entry.id)],
        )
        return [(r[0], Decimal(r[1]), Decimal(r[2])) for r in cursor.fetchall()]
