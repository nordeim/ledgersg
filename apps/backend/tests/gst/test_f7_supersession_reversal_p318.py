"""P318 / Wave A — the F7 supersession's own reversal family (the
2026-12-27 audit report 3's H-01, validated at source this session).

The pre-fix posture (confirmed on the P317 tree):

- the supersession block in ``file_return`` (F7 + source_return_id)
  marks the source AMENDED and stamps notes/declaration — but NEVER
  calls ``reverse_apportionment_adjustment`` (only ``amend_return``
  does), while the F7's own filing posts its OWN GST_APPORTIONMENT
  entry keyed on the F7's id.
- the idempotence guard in ``post_apportionment_adjustment`` filters
  ``source_id=gst_return.id`` (the F7's OWN id) — the SOURCE's live
  entry is invisible to it, so nothing prevents the double count.
- the ledger's 1600 carries BOTH the source's and the F7's
  apportionment entries (r3's live exhibit: Box 7 27.00, ledger 1600
  net 36.00, 2× 9.00 journals; F5→F7→F7 would triple-post). r3's own
  control case (amend-then-F7) is correct ONLY because the amend seam
  already reversed the source's entry.

The fix (docs/REMEDIATION_PLAN_2026-12-27_P318.md §1 A): the
supersession block reverses the source's apportionment journal INSIDE
the filing transaction, riding the SAME §11e override-pair + disarm
shape the amend seam carries (the P316 disarm), disclosing the
outcome on the F7's declaration. The F7's filing itself proceeds on
every reversal outcome (the never-block doctrine).
"""

from __future__ import annotations

import calendar
import uuid as uuid_module
from datetime import date
from decimal import Decimal
from pathlib import Path
from uuid import UUID

import pytest
from django.db import connection
from django.utils import timezone

from apps.core.models import (
    Account,
    AppUser,
    Contact,
    FiscalPeriod,
    GSTReturn,
    InvoiceDocument,
    JournalEntry,
    Organisation,
    TaxCode,
)
from apps.gst.services import GSTReturnService
from apps.journal.services import JournalService
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _uuid_hex() -> str:
    return uuid_module.uuid4().hex[:8]


def _gl(org_id: UUID, code: str) -> Decimal:
    """The P310 family's own ledger probe: ∑(Dr − Cr) on the account."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COALESCE(SUM(l.debit - l.credit), 0) "
            "FROM journal.line l JOIN coa.account a ON a.id = l.account_id "
            "WHERE a.org_id = %s AND a.code = %s",
            [str(org_id), code],
        )
        row = cursor.fetchone()
    return Decimal(row[0] or 0)


def _current_period(org: Organisation) -> None:
    """An OPEN fiscal period covering TODAY (the filing-day posting
    target — the P310 idiom)."""
    from apps.core.models import FiscalPeriod, FiscalYear

    today = timezone.localdate()
    fy, _ = FiscalYear.objects.get_or_create(
        org=org,
        label=f"FY{today.year}",
        defaults={
            "start_date": date(today.year, 1, 1),
            "end_date": date(today.year, 12, 31),
            "is_closed": False,
        },
    )
    FiscalPeriod.objects.get_or_create(
        org=org,
        label=f"{today.year}-{today.month:02d}",
        defaults={
            "fiscal_year": fy,
            "period_number": today.month,
            "start_date": date(today.year, today.month, 1),
            # P324/M-4 (r5): the month-end form — a day-28 period
            # end fails on the 29th-31st (today falls outside the
            # period and the filing-day candidate refuses).
            "end_date": date(
                today.year, today.month,
                calendar.monthrange(today.year, today.month)[1],
            ),
            "is_open": True,
        },
    )


def _tax_code(org: Organisation, **kwargs: object) -> TaxCode:
    defaults = {
        "org": org,
        "code": f"TC{_uuid_hex()}",
        "name": "P318 code",
        "rate": Decimal("0.09"),
        "is_gst_charged": True,
        "is_input": True,
        "is_output": False,
        "is_claimable": False,
        "is_residual_input_tax": False,
        "f5_purchase_box": 5,
        "f5_tax_box": 7,
        "is_active": True,
        "effective_from": date(2024, 1, 1),
    }
    defaults.update(kwargs)
    return TaxCode.objects.create(**defaults)


def _line(
    org: Organisation, doc: InvoiceDocument, tax_code: TaxCode,
    account: Account, net: Decimal, gst: Decimal,
) -> None:
    from apps.core.models import InvoiceLine

    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description="P318 line",
        account=account,
        quantity=Decimal("1"),
        unit_price=net,
        tax_code=tax_code,
        tax_rate=tax_code.rate if tax_code.rate is not None else Decimal("0"),
        line_amount=net,
        gst_amount=gst,
        total_amount=net + gst,
        base_line_amount=net,
        base_gst_amount=gst,
    )


def _purchase(
    org: Organisation, contact: Contact, tax_code: TaxCode,
    account: Account, net: Decimal, gst: Decimal,
) -> InvoiceDocument:
    doc = create_test_invoice(
        org,
        contact,
        document_type="PURCHASE_INVOICE",
        issue_date=date(2024, 1, 10),
        due_date=date(2024, 2, 10),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"PUR-P318-{_uuid_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _sale(
    org: Organisation, contact: Contact, tax_code: TaxCode,
    account: Account, net: Decimal, gst: Decimal,
) -> InvoiceDocument:
    doc = create_test_invoice(
        org,
        contact,
        document_type="SALES_INVOICE",
        issue_date=date(2024, 1, 15),
        due_date=date(2024, 2, 15),
        status="APPROVED",
        total_excl=net,
        gst_total=gst,
        total_incl=net + gst,
        document_number=f"INV-P318-{_uuid_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _fixture(
    org: Organisation, accounts: dict[str, Account]
) -> tuple[InvoiceDocument, ...]:
    """The P310-class apportioning fixture: taxable 1000 + exempt 650
    supplies, a claimable TX purchase (18.00) and a TX-RE residual
    purchase (9.00) — apportioned = 5.49 (the P310 figures)."""
    supplier = create_test_contact(org, is_customer=False)
    customer = create_test_contact(org, is_customer=True)
    revenue = accounts["4000"]
    expense = accounts["5000"]

    sale = _sale(
        org, customer,
        _tax_code(
            org, code=f"SR{_uuid_hex()}", rate=Decimal("0.09"),
            is_input=False, is_output=True, is_claimable=True,
            f5_purchase_box=None, f5_supply_box=1, f5_tax_box=6,
        ),
        revenue, Decimal("1000.00"), Decimal("90.00"),
    )
    exempt = _sale(
        org, customer,
        _tax_code(
            org, code=f"ES{_uuid_hex()}", rate=Decimal("0.00"),
            is_gst_charged=False, is_input=False, is_output=True,
            is_claimable=True, f5_purchase_box=None, f5_supply_box=3,
            f5_tax_box=None,
        ),
        revenue, Decimal("650.00"), Decimal("0.00"),
    )
    p_tx = _purchase(
        org, supplier,
        _tax_code(
            org, code=f"TX{_uuid_hex()}", rate=Decimal("0.09"),
            is_input=True, is_output=False, is_claimable=True,
        ),
        expense, Decimal("200.00"), Decimal("18.00"),
    )
    p_txre = _purchase(
        org, supplier,
        _tax_code(
            org, code=f"TR{_uuid_hex()}", rate=Decimal("0.09"),
            is_input=True, is_output=False, is_claimable=False,
            is_residual_input_tax=True,
        ),
        expense, Decimal("100.00"), Decimal("9.00"),
    )
    return sale, exempt, p_tx, p_txre


def _post_all(
    org: Organisation, docs: tuple[InvoiceDocument, ...], user_id: UUID
) -> None:
    for doc in docs:
        JournalService.post_invoice(org.id, doc, user_id=user_id)


def _draft_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2024, 1, 1),
        period_end=date(2024, 1, 31),
        filing_due_date=date(2024, 2, 29),
        status="DRAFT",
    )


def _computed_then_file(
    org: Organisation, f7: GSTReturn, user: AppUser, reference: str
) -> GSTReturn:
    """The operator's revised figures ride the F7 row (the request
    seam is fail-closed BY DESIGN — it never invents figures; in this
    probe the revision is identical to the source's filed figures,
    r3's own exhibit shape)."""
    source_id = f7.source_return_id
    source = (
        GSTReturn.objects.filter(org_id=org.id, id=source_id).first()
        if source_id is not None
        else None
    )
    if source is not None:
        for field in (
            "box1_std_rated_supplies", "box2_zero_rated_supplies",
            "box3_exempt_supplies", "box4_total_supplies",
            "box6_output_tax", "box7_input_tax_claimable",
            "box8_net_gst", "box18_net_gst_copy", "box20_total_tax",
            "apportioned_input_tax", "apportionment_rate",
            "residual_input_tax",
        ):
            setattr(f7, field, getattr(source, field))
    f7.status = "COMPUTED"
    f7.computed_at = timezone.now()
    f7.save()
    return GSTReturnService.file_return(
        org_id=org.id, return_id=f7.id, filed_by_id=user.id,
        filing_reference=reference,
    )


class TestF7SupersessionReversalP318:
    def test_a1_the_f7_supersession_reverses_the_source_journal(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """THE headline defect (r3's H-01): F5 (with an apportionment
        entry) → request F7 → file F7 — the SOURCE's entry takes its
        reversal INSIDE the F7's filing transaction; the ledger's 1600
        equals the F7's Box 7 (never the double count)."""
        org = test_organisation
        _current_period(org)
        docs = _fixture(org, test_accounts)
        _post_all(org, docs, test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        apportioned = result.apportioned_input_tax or Decimal("0.00")
        assert apportioned > 0, "the fixture must apportion"

        f5 = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P318-1",
        )
        assert f5.status == "FILED"
        source_entry = JournalEntry.objects.filter(
            org_id=org.id, source_type="GST_APPORTIONMENT", source_id=f5.id
        ).first()
        assert source_entry is not None and not source_entry.is_reversed

        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=f5.id, reason="the P318 supersession probe"
        )
        filed_f7 = _computed_then_file(
            org, f7, test_user, "IRAS-P318-F7-1"
        )
        assert filed_f7.status == "FILED"

        # THE assertion: the source's entry is reversed (the live
        # double-post's own exhibit — 1600 == the F7's Box 7)
        source_entry.refresh_from_db()
        assert source_entry.is_reversed, (
            "the superseded F5's apportionment entry must take its "
            "reversal at the F7's own filing (r3's H-01: the ledger "
            "double-posts otherwise)"
        )
        f7_box7 = filed_f7.box7_input_tax_claimable or Decimal("0.00")
        assert _gl(org.id, "1600") == f7_box7, (
            "∑GL(1600) == the F7's Box 7 after the supersession "
            "reversal (the source's legs are flipped; the F7's own "
            "entry stands alone)"
        )

    def test_a2_the_successive_f7_chain_never_triple_posts(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """F5 → F7 → F7: the second supersession reverses the FIRST
        F7's own entry (r3's 'once more for each further F7 revision'
        exhibit — the ledger must carry exactly ONE live apportionment
        entry, the latest revision's)."""
        org = test_organisation
        _current_period(org)
        docs = _fixture(org, test_accounts)
        _post_all(org, docs, test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        assert (result.apportioned_input_tax or Decimal("0.00")) > 0
        f5 = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P318-2",
        )

        f7_first = GSTReturnService.request_f7(
            org_id=org.id, return_id=f5.id, reason="first revision"
        )
        filed_first = _computed_then_file(
            org, f7_first, test_user, "IRAS-P318-F7-2a"
        )

        f7_second = GSTReturnService.request_f7(
            org_id=org.id, return_id=filed_first.id, reason="second revision"
        )
        filed_second = _computed_then_file(
            org, f7_second, test_user, "IRAS-P318-F7-2b"
        )

        live_entries = JournalEntry.objects.filter(
            org_id=org.id, source_type="GST_APPORTIONMENT", is_reversed=False
        )
        assert live_entries.count() == 1, (
            "exactly ONE live apportionment entry after F5→F7→F7 — "
            f"found {live_entries.count()} (the triple-post exhibit)"
        )
        live_first = live_entries.first()
        assert live_first is not None and live_first.source_id == filed_second.id, (
            "the live entry is the SECOND F7's own (the latest "
            "revision's — the successor doctrine)"
        )
        assert _gl(org.id, "1600") == (
            filed_second.box7_input_tax_claimable or Decimal("0.00")
        ), "∑GL(1600) == the second F7's Box 7"

    def test_a3_the_f7_declaration_discloses_the_reversal(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The disclosure truth (the never-silently-skip doctrine): the
        F7's own filing_declaration carries the supersession reversal's
        landed entry_id (or the typed skip reason) — operator-visible
        on every lane."""
        org = test_organisation
        _current_period(org)
        docs = _fixture(org, test_accounts)
        _post_all(org, docs, test_user.id)

        row = _draft_return(org)
        result = GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)
        assert (result.apportioned_input_tax or Decimal("0.00")) > 0
        f5 = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="IRAS-ACK-P318-3",
        )

        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=f5.id, reason="disclosure probe"
        )
        filed_f7 = _computed_then_file(
            org, f7, test_user, "IRAS-P318-F7-3"
        )
        declaration = dict(filed_f7.filing_declaration or {})
        reversal_block = declaration.get("supersession_reversal")
        assert reversal_block is not None, (
            "the F7's declaration must carry the supersession reversal "
            "block (the disclosure truth — never silently vanished)"
        )
        assert reversal_block.get("posted") is True and reversal_block.get(
            "entry_id"
        ), "the landed reversal's entry_id rides the declaration"

    def test_a4_the_no_apportionment_source_files_cleanly(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """A source with NO apportionment entry (the skip lane): the
        F7 files cleanly — the typed skip rides the declaration, never
        a failure (the statutory act is the F7's own filing)."""
        org = test_organisation
        _current_period(org)

        row = _draft_return(org)
        # no compute, no transactions — a bare FILED F5 with no
        # apportionment entry (apportioned figure zero)
        row.status = "FILED"
        row.filing_declaration = {"amendments": []}
        row.save()
        f5 = row

        f7 = GSTReturnService.request_f7(
            org_id=org.id, return_id=f5.id, reason="skip lane probe"
        )
        filed_f7 = _computed_then_file(
            org, f7, test_user, "IRAS-P318-F7-4"
        )
        assert filed_f7.status == "FILED", (
            "the no-apportionment source never blocks the F7's filing"
        )
        declaration = dict(filed_f7.filing_declaration or {})
        block = declaration.get("supersession_reversal") or {}
        # P324/M-2 in-step: the typed word — the nothing-to-reverse
        # lane carries its own honest label (the pre-fix blanket
        # ``no_apportionment_entry`` masked the refusal lane).
        assert block.get("skip_reason") == "no_entry_to_reverse", (
            f"the typed skip rides the declaration: {block}"
        )
