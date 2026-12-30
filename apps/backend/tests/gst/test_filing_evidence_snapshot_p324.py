"""P324 / Wave A — the filing-evidence integrity family (the
2026-12-28 audit report 5's N-1 + N-2, both validated at source this
session).

The pre-fix posture (confirmed at source on the P323 tree):

- **N-2:** ``file_return`` builds ``computed_snapshot`` /
  ``declaration_snapshot`` / ``snapshot_sha256`` from the ROW the
  ``review_return`` boxes-lane already overwrote — the statutory
  evidence records REVIEWED figures as "computed" (r5's exhibit:
  computed Box 7 = 135, the declaration's ``computed_snapshot.box7``
  = 0 with ``overrides = []``; only the free-text notes keep the
  true figure).
- **N-1:** ``review_return`` writes ``box7_input_tax_claimable`` but
  never re-derives ``apportioned_input_tax``; the filing seam's
  ``post_apportionment_adjustment`` reads THAT stale field — account
  1600 is debited the COMPUTED figure while the statutory row files
  the reviewer's Box 7 (r5's exhibit: filed Box 7 = 0, 1600 debited
  135.00).

The fix (docs/REMEDIATION_PLAN_2026-12-29_P324.md §1 Wave A): the
schema rung v1.2.105's two evidence columns —
``gst.return.computed_boxes_snapshot`` (the immutable full-21-box
compute-time snapshot, persisted AT THE COMPUTE) +
``gst.return.review_evidence`` (the per-box review-stage override
records) — and the declaration builds from THEM; the posting derives
the journal amount from the figure ACTUALLY FILED (filed Box 7 −
directly-attributable input tax), never the stale computed figure.
"""

from __future__ import annotations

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

# the P318/P310 fixture's own figures: taxable 1000 + exempt 650
# supplies, a claimable TX purchase (18.00) + a TX-RE residual
# purchase (9.00) — computed Box 7 = 23.49 (18.00 directly
# attributable + 5.49 apportioned at the 61% ratio).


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
            "end_date": date(
                today.year, today.month,
                (date(today.year, today.month + 1, 1) - date(today.year, today.month, 1)).days
                if today.month < 12 else 31,
            ),
            "is_open": True,
        },
    )


def _tax_code(org: Organisation, **kwargs: object) -> TaxCode:
    defaults = {
        "org": org,
        "code": f"TC{_uuid_hex()}",
        "name": "P324 code",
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
    org: Organisation, doc: InvoiceDocument, tax_code: TaxCode, account: Account,
    net: Decimal, gst: Decimal,
) -> None:
    from apps.core.models import InvoiceLine

    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description="P324 line",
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
        document_number=f"PUR-P324-{_uuid_hex()}",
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
        document_number=f"INV-P324-{_uuid_hex()}",
        currency="SGD",
    )
    _line(org, doc, tax_code, account, net, gst)
    return doc


def _fixture(org: Organisation, accounts: dict[str, Account]) -> tuple[InvoiceDocument, ...]:
    """The P310-class apportioning fixture: taxable 1000 + exempt 650
    supplies, a claimable TX purchase (18.00) and a TX-RE residual
    purchase (9.00) — computed Box 7 = 23.49 (18 + 5.49)."""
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


def _computed_return(
    org: Organisation, user: AppUser, accounts: dict[str, Account]
) -> GSTReturn:
    """The canonical substrate: posted books + a COMPUTED F5 carrying
    the fixture's apportionment block (Box 7 = 23.49)."""
    _current_period(org)
    docs = _fixture(org, accounts)
    _post_all(org, docs, user.id)
    row = _draft_return(org)
    return GSTReturnService.generate_f5(org_id=org.id, return_id=row.id)


class TestTheComputeTimeSnapshotP324:
    """N-2's own storage leg: the immutable compute-time snapshot."""

    def test_a1_the_compute_persists_the_full_box_snapshot(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """generate_f5 persists ``computed_boxes_snapshot`` — the full
        21-box form + the apportionment block + the compute stamp. The
        compute's OWN word, frozen before any review lane touches the
        row."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        snapshot = result.computed_boxes_snapshot
        assert snapshot is not None, (
            "the compute must persist the immutable snapshot (the "
            "declaration's computed_baseline source — r5's N-2)"
        )
        boxes = snapshot.get("boxes", {})
        assert len(boxes) == 21, "the full 21-box form"
        assert boxes["box1_std_rated_supplies"] == "1000.0000"
        assert boxes["box7_input_tax_claimable"] == "23.4900"
        apportionment = snapshot.get("apportionment", {})
        assert apportionment.get("residual_input_tax") == "9.0000"
        assert apportionment.get("apportioned_input_tax") == "5.4900"
        assert snapshot.get("computed_at") is not None

    def test_a2_the_snapshot_survives_a_review_override_untouched(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """Immutability: a review-stage Box 7 override writes the ROW
        (23.49 → 18.00) while the persisted snapshot keeps the
        computed word — the delta trail's own baseline (the exact
        evidence r5's N-2 exhibit showed lost)."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        before = result.computed_boxes_snapshot
        assert before is not None
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P324: the reg-34 residual disallowance",
        )
        row = GSTReturn.objects.get(id=result.id)
        assert row.box7_input_tax_claimable == Decimal("18.0000"), (
            "the review's figures ride the row (the P319/A lane)"
        )
        assert row.computed_boxes_snapshot == before, (
            "the compute-time snapshot is IMMUTABLE across the review — "
            "the row is mutable, the evidence is not (r5's N-2: the "
            "declaration must build from the compute's own word)"
        )
        assert row.computed_boxes_snapshot["boxes"][
            "box7_input_tax_claimable"
        ] == "23.4900"

    def test_a3_the_review_writes_the_per_box_evidence_records(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """N-2's review leg: ``review_evidence`` carries the per-box
        records the r5 audit demanded — box, computed, reviewed,
        reviewer, reason, at (the query surface, never only free
        text)."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P324: the reg-34 residual disallowance",
        )
        row = GSTReturn.objects.get(id=result.id)
        evidence = row.review_evidence
        assert evidence is not None, "the review evidence must persist"
        records = evidence.get("overrides", [])
        assert len(records) == 1
        record = records[0]
        assert record["box"] == "box7_input_tax_claimable"
        assert record["computed"] == "23.4900"
        assert record["reviewed"] == "18.0000"
        assert record["reviewer"] == str(test_user.id)
        assert record["reason"] == "P324: the reg-34 residual disallowance"
        assert record["at"] is not None


class TestTheDeclarationBuildsFromTheSnapshotP324:
    """N-2's filing leg: the declaration's computed_baseline."""

    def test_a4_the_declaration_snapshot_is_the_compute_word(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """r5's N-2 exhibit, closed: after the review override
        (23.49 → 18.00), the FILED declaration's ``computed_snapshot``
        says 23.49 — never the overwritten row's 18.00 — and the hash
        pins that true baseline."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P324: the reg-34 residual disallowance",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P324-A4",
        )
        d = dict(filed.filing_declaration or {})
        assert d["computed_snapshot"]["box7_input_tax_claimable"] == "23.4900", (
            "the declaration's computed snapshot is the COMPUTE's word "
            "(23.49), never the review-overwritten row (r5's N-2: the "
            "statutory evidence recorded reviewed figures as computed)"
        )
        assert d["boxes"]["box7_input_tax_claimable"] == "18.0000"
        assert d.get("snapshot_source") == "computed_boxes_snapshot"

    def test_a5_the_review_overrides_ride_the_declaration_overrides(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """r5's N-2 second exhibit (``overrides = []`` though an
        override happened): the review-stage records ride the
        declaration's ``overrides`` array — the structured query
        surface with the reviewer, the reason, and the time."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P324: the reg-34 residual disallowance",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P324-A5",
        )
        d = dict(filed.filing_declaration or {})
        overrides = d.get("overrides", [])
        assert len(overrides) == 1, (
            "the review-stage override must ride the structured "
            "overrides array (r5's N-2: overrides = [] was the lie)"
        )
        entry = overrides[0]
        assert entry["box"] == "box7_input_tax_claimable"
        assert entry["computed"] == "23.4900"
        assert entry["filed"] == "18.0000"
        assert entry.get("stage") == "review"
        assert entry.get("reviewer") == str(test_user.id)
        assert entry.get("reason") == "P324: the reg-34 residual disallowance"

    def test_a9_the_legacy_row_falls_back_to_the_row_at_filing(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
    ) -> None:
        """The pre-rung tolerance (the P151 NULL-declaration doctrine):
        a row with NO compute-time snapshot (a legacy/pre-v1.2.105
        compute) still files — the declaration discloses the honest
        ``row_at_filing`` fallback source, never a fabricated
        snapshot."""
        org = test_organisation
        _current_period(org)
        row = _draft_return(org)
        row.status = "COMPUTED"
        row.computed_at = timezone.now()
        row.box1_std_rated_supplies = Decimal("1000.0000")
        row.box6_output_tax = Decimal("90.0000")
        row.box7_input_tax_claimable = Decimal("23.4900")
        row.box4_total_supplies = Decimal("1000.0000")
        row.box8_net_gst = Decimal("90.0000") - Decimal("23.4900")
        row.save(update_fields=[
            "status", "computed_at", "box1_std_rated_supplies",
            "box6_output_tax", "box7_input_tax_claimable",
            "box4_total_supplies", "box8_net_gst",
        ])
        assert row.computed_boxes_snapshot is None
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=row.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P324-A9",
        )
        d = dict(filed.filing_declaration or {})
        assert d["computed_snapshot"]["box7_input_tax_claimable"] == "23.4900"
        assert d.get("snapshot_source") == "row_at_filing", (
            "the legacy lane discloses the honest fallback — a NULL "
            "snapshot never fabricates a computed-at source"
        )


class TestTheOverrideDerivedPostingP324:
    """N-1's own closure: the GL posts the figure ACTUALLY filed."""

    def test_a6_the_review_override_kills_the_apportionment_posting(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """r5's N-1 headline exhibit, closed: the reviewer overrides
        Box 7 to exactly the directly-attributable figure (23.49 →
        18.00 — the reg-34 residual disallowance) — the filing posts
        NOTHING to 1600 for the apportioned part and ∑GL(1600) equals
        the FILED Box 7 (the audit's own demanded assertion), never
        the stale computed 23.49."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P324: the reg-34 residual disallowance",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P324-A6",
        )
        assert filed.status == "FILED", "the filing stands"
        assert _gl(org.id, "1600") == Decimal("18.0000"), (
            "∑GL(1600) == the FILED Box 7 (18.00: the TX posting alone; "
            "the apportioned 5.49 never posts — r5's N-1: the ledger "
            "must never claim input tax IRAS was not asked for)"
        )
        assert not JournalEntry.objects.filter(
            org_id=org.id, source_type="GST_APPORTIONMENT", source_id=filed.id
        ).exists(), "no apportionment entry for the disallowed figure"

    def test_a7_a_partial_override_posts_the_partial_figure(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The partial lane: Box 7 overridden to 20.00 (between the
        directly-attributable 18.00 and the computed 23.49) — the
        posting debits exactly the derived 2.00 and ∑GL(1600) equals
        the FILED Box 7 (18 + 2.00)."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("20.0000")},
            override_reason="P324: the partial residual allowance",
        )
        GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P324-A7",
        )
        assert _gl(org.id, "1600") == Decimal("20.0000"), (
            "∑GL(1600) == the FILED Box 7 (the TX 18.00 + the derived "
            "apportioned 2.00 — the override's delta flows 1:1 into "
            "the GL)"
        )

    def test_a8_a_below_directly_derived_figure_posts_the_reduction(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The negative lane, RE-PINNED at P330 (the 2026-12-29 audit
        reports 1/4/5's H-02, reproduced live by two auditors): Box 7
        overridden BELOW the directly-attributable figure (computed
        23.49 → 10.00, direct 18.00) — the derived figure is negative
        and the filing posts the CONTROLLED REDUCTION (Cr 1600 the
        8.00 / Dr the direct pool), so ∑GL(1600) equals the FILED Box 7.
        The P324 shape answered the ``derived_negative`` skip and this
        row asserted GL 18.00 against a filed 10.00 — codifying the
        divergence instead of detecting it. The statutory filing itself
        proceeds as before (the never-block doctrine)."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("10.0000")},
            override_reason="P324: the below-basis disallowance",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P324-A8",
        )
        assert filed.status == "FILED", (
            "the filing stands — the never-block doctrine"
        )
        d = dict(filed.filing_declaration or {})
        gl = d.get("apportionment_gl") or {}
        assert gl.get("posted") is True and gl.get("direction") == "reduction", (
            "the reduction LANDED and the declaration discloses its direction"
        )
        assert _gl(org.id, "1600") == Decimal("10.0000"), (
            "∑GL(1600) == the FILED Box 7 (the direct 18.00 − the 8.00 "
            "reduction — never the bare 18.00 the pre-P330 lane left)"
        )

    def test_a10_the_plain_filing_posture_is_unchanged(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The regression control (the P310/P318 invariant): no
        override — the posting debits the full computed apportioned
        5.49 and ∑GL(1600) == 23.49 == Box 7 exactly as before (the
        derivation reduces to the identity on the unmodified lane)."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P324-A10",
        )
        assert _gl(org.id, "1600") == Decimal("23.4900"), (
            "the plain lane is unchanged: ∑GL(1600) == the computed "
            "Box 7 (the P310 invariant holds under the derivation)"
        )

    def test_a11_the_derived_figure_quantizes_to_the_gl_granularity(
        self,
        test_organisation: Organisation,
        test_user: AppUser,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The GL's own granularity: a 4dp override residue (Box 7 →
        19.9999 — the derived apportioned 1.9999) posts cent-quantised
        HALF_UP legs (2.00 debit == 2.00 credits — the balanced entry;
        never a 4dp debit against 2dp credits)."""
        org = test_organisation
        result = _computed_return(org, test_user, test_accounts)
        GSTReturnService.review_return(
            org_id=org.id, return_id=result.id, reviewed_by_id=test_user.id,
            boxes={"box7_input_tax_claimable": Decimal("19.9999")},
            override_reason="P324: the cent-granularity probe",
        )
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=result.id, filed_by_id=test_user.id,
            filing_reference="MYTAX-P324-A11",
        )
        entry = JournalEntry.objects.filter(
            org_id=org.id, source_type="GST_APPORTIONMENT", source_id=filed.id
        ).first()
        assert entry is not None, "the derived 1.9999 rounds up to a posting"
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COALESCE(SUM(l.debit), 0), COALESCE(SUM(l.credit), 0) "
                "FROM journal.line l WHERE l.entry_id = %s",
                [str(entry.id)],
            )
            debit, credit = (Decimal(v) for v in cursor.fetchone())
        assert debit == credit, "the posted entry is balanced"
        assert debit == Decimal("2.00"), (
            "the derived 1.9999 quantises HALF_UP to the cent (2.00) — "
            "the GL accounts' own granularity"
        )
