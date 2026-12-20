"""P274 — the coverage ledger's automatic OUT_OF_SCOPE honesty (the
eight 2026-12-20 independent audit reports' convergent top finding:
R1-HIGH-01 / R4-GST-01 / R5-R16-H01 / R6-LSG27-H02 / R7-H01 /
R8-AUD-H01, plus R1-MED-02's code-family dispatch and R1-LOW-01's
immutable-family default lookup).

**The finding (validated at source this session):**
``build_coverage_ledger``'s ``update_or_create`` defaults carry
``supply_type`` but NEVER ``exclusion_reason`` — an approved OS/OP
document classifies ``OUT_OF_SCOPE`` and the v1.2.88
``ck_coverage_exclusion_has_reason`` CHECK refuses the INSERT
(SQLSTATE 23514), re-raising through ``generate_f5`` as HTTP 500 for
the whole return (verified live by four of the eight reports
independently). The manual path enforces the reason
(``declare_document``); only the AUTOMATIC build is missing it.

The code-family dispatch (R1-MED-02): ``_supply_type``'s
rate/charged inference maps ``NA`` (not-charged, rate 0) into the ES
arm → EXEMPT, and ``ME`` lands in the ZR arm only by accident of its
``is_gst_charged`` flag. The code's OWN identity must dispatch first:
``{OS,OP,NA}→OUT_OF_SCOPE``, ``{ZR,ZP,ME}→ZERO_RATED``,
``{ES,ES33,ESN33,EP}→EXEMPT``.

The default lookup (R1-LOW-01): the coverage view's open-return
lookup excluded only FILED — an AMENDED/EXPIRED return could be
selected as "the open return" although the POST refuses the whole
immutable family.
"""

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import Contact, GSTReturn
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import (
    CoverageError,
    build_coverage_ledger,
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
        name="P274 OS/OP Contact",
        uen="202612350K",
    )


@pytest.fixture
def q1(test_organisation: Any) -> GSTReturn:
    return _make_return(test_organisation, date(2026, 1, 1), date(2026, 3, 31))


def _tax_code(org: Any, code: str, *, charged: bool, rate: str = "0.0000") -> Any:
    from apps.core.models import TaxCode

    return TaxCode.objects.create(
        org=org,
        code=code,
        name=f"P274 tax code {code}",
        rate=Decimal(rate),
        is_gst_charged=charged,
        is_input=False,
        is_output=True,
        effective_from=date(2026, 1, 1),
    )


def _line(org: Any, doc: Any, tax_code: Any) -> Any:
    from apps.core.models import Account, InvoiceLine

    account = Account.objects.filter(org=org).first()
    if account is None:
        account = Account.objects.create(
            org=org,
            code="4999",
            name="P274 Fixture Account",
            account_type="INCOME",
        )
    return InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=1,
        description=f"P274 {tax_code.code} line",
        account=account,
        quantity=Decimal("1"),
        unit_price=Decimal("100.0000"),
        tax_code=tax_code,
        tax_rate=Decimal(rate_str(tax_code.rate)),
        line_amount=Decimal("100.0000"),
        gst_amount=Decimal("0"),
        total_amount=Decimal("100.0000"),
    )


def rate_str(rate: Decimal) -> str:
    return f"{rate:.4f}"


def _os_document(org: Any, contact: Any, number: str, code: str = "OS") -> Any:
    doc = _make_document(
        org,
        contact,
        number=number,
        issue=date(2026, 2, 1),
    )
    # an out-of-scope document carries no GST
    doc.gst_total = Decimal("0")
    doc.save(update_fields=["gst_total"])
    _line(org, doc, _tax_code(org, code, charged=False))
    return doc


def test_a_an_os_document_builds_a_row_with_the_statutory_reason(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    """The automatic OUT_OF_SCOPE row carries the statutory exclusion
    basis — the CHECK's own demand, never a fabricated blank (the
    pre-P274 shape crashed the build with SQLSTATE 23514 and the F5
    compute answered HTTP 500 for the whole period)."""
    _os_document(test_organisation, contact, "INV-OS-001", code="OS")
    rows = build_coverage_ledger(test_organisation, q1)
    row = next(r for r in rows if r.document_ref == "INV-OS-001")
    assert row.supply_type == "OUT_OF_SCOPE"
    assert row.exclusion_reason, (
        "the automatic OUT_OF_SCOPE row must carry the statutory "
        "exclusion basis (ck_coverage_exclusion_has_reason)"
    )
    assert "OS" in row.exclusion_reason


def test_b_an_op_document_builds_a_row_with_the_statutory_reason(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    _os_document(test_organisation, contact, "INV-OP-001", code="OP")
    rows = build_coverage_ledger(test_organisation, q1)
    row = next(r for r in rows if r.document_ref == "INV-OP-001")
    assert row.supply_type == "OUT_OF_SCOPE"
    assert row.exclusion_reason and "OP" in row.exclusion_reason


def test_c_a_mixed_sr_document_carries_no_exclusion_reason(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    """A document with actual GST is STANDARD_RATED — the exclusion
    basis is only for the OUT_OF_SCOPE family."""
    _make_document(
        test_organisation, contact, number="INV-SR-001", issue=date(2026, 2, 2)
    )  # gst_total 9 → STANDARD_RATED
    rows = build_coverage_ledger(test_organisation, q1)
    row = next(r for r in rows if r.document_ref == "INV-SR-001")
    assert row.supply_type == "STANDARD_RATED"
    assert row.exclusion_reason is None


def test_d_the_na_code_family_is_out_of_scope(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    """NA (not applicable) is the OUT_OF_SCOPE family by code identity
    — the pre-P274 inference read it EXEMPT (the not-charged/zero-rate
    else arm)."""
    _os_document(test_organisation, contact, "INV-NA-001", code="NA")
    rows = build_coverage_ledger(test_organisation, q1)
    row = next(r for r in rows if r.document_ref == "INV-NA-001")
    assert row.supply_type == "OUT_OF_SCOPE"
    assert row.exclusion_reason and "NA" in row.exclusion_reason


def test_e_the_me_code_family_is_zero_rated(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    """ME (the Major Exporter Scheme import code) is the ZERO_RATED
    family by code identity — never the charged-flag accident."""
    doc = _make_document(
        test_organisation, contact, number="INV-ME-001", issue=date(2026, 2, 3)
    )
    doc.gst_total = Decimal("0")
    doc.save(update_fields=["gst_total"])
    _line(test_organisation, doc, _tax_code(test_organisation, "ME", charged=False))
    rows = build_coverage_ledger(test_organisation, q1)
    row = next(r for r in rows if r.document_ref == "INV-ME-001")
    assert row.supply_type == "ZERO_RATED"
    assert row.exclusion_reason is None


def test_f_a_zr_document_stays_zero_rated(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    """The control: ZR (charged at zero) keeps the ZERO_RATED label —
    the P263 dispatch's own arm holds."""
    doc = _make_document(
        test_organisation, contact, number="INV-ZR-001", issue=date(2026, 2, 4)
    )
    doc.gst_total = Decimal("0")
    doc.save(update_fields=["gst_total"])
    _line(test_organisation, doc, _tax_code(test_organisation, "ZR", charged=True))
    rows = build_coverage_ledger(test_organisation, q1)
    row = next(r for r in rows if r.document_ref == "INV-ZR-001")
    assert row.supply_type == "ZERO_RATED"


def test_g_an_es_document_stays_exempt(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    """The control: ES keeps the EXEMPT label."""
    doc = _make_document(
        test_organisation, contact, number="INV-ES-001", issue=date(2026, 2, 5)
    )
    doc.gst_total = Decimal("0")
    doc.save(update_fields=["gst_total"])
    _line(test_organisation, doc, _tax_code(test_organisation, "ES", charged=False))
    rows = build_coverage_ledger(test_organisation, q1)
    row = next(r for r in rows if r.document_ref == "INV-ES-001")
    assert row.supply_type == "EXEMPT"
    assert row.exclusion_reason is None


def test_h_the_manual_reason_is_never_overwritten(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    """The manual declaration's OWN reason survives the rebuild (the
    P264 preservation doctrine — the build never touches manual
    rows)."""
    InvoiceNowCoverageDocument.objects.create(
        org=test_organisation,
        gst_return=q1,
        direction="INWARD",
        channel="NON_PEPPOL",
        document_type="INVOICE",
        document_ref="SUP-MANUAL-001",
        document_date=date(2026, 2, 6),
        counterparty_name="Manual Supplier",
        supply_type="OUT_OF_SCOPE",
        net_amount=Decimal("50.0000"),
        gst_amount=Decimal("0"),
        deadline=date(2026, 4, 30),
        exclusion_reason="Operator's own documented reason",
        is_manual=True,
    )
    _os_document(test_organisation, contact, "INV-OS-002")
    rows = build_coverage_ledger(test_organisation, q1)
    # the manual row is not the build's returned family (it carries
    # no source document) — its preservation is the DB's own row
    assert all(r.document_ref != "SUP-MANUAL-001" for r in rows)
    manual = InvoiceNowCoverageDocument.objects.get(
        org=test_organisation, gst_return=q1, document_ref="SUP-MANUAL-001"
    )
    assert manual.is_manual is True
    assert manual.exclusion_reason == "Operator's own documented reason"


def test_i_the_rebuild_is_idempotent_over_os_documents(
    test_organisation: Any, contact: Any, q1: GSTReturn
) -> None:
    """The rebuild over an OS document answers the SAME single row
    twice (the update_or_create idempotence the P249 doctrine
    pins) — never a duplicate, never a crash on the second pass."""
    _os_document(test_organisation, contact, "INV-OS-003")
    build_coverage_ledger(test_organisation, q1)
    build_coverage_ledger(test_organisation, q1)
    assert (
        InvoiceNowCoverageDocument.objects.filter(
            org=test_organisation, gst_return=q1, document_ref="INV-OS-003"
        ).count()
        == 1
    )


def test_j_the_declaration_bounds_the_numerics(
    test_organisation: Any, q1: GSTReturn
) -> None:
    """The declaration's amount parser enforces the NUMERIC(19,4)
    column's own contract — an oversized or over-precise value is
    the typed refusal, never a DataError → HTTP 500 (R1-MED-03)."""
    from apps.peppol.services.coverage_service import declare_document

    with pytest.raises(CoverageError) as exc:
        declare_document(
            org=test_organisation,
            gst_return=q1,
            payload={
                "direction": "INWARD",
                "document_type": "INVOICE",
                "document_ref": "SUP-BOUNDS-1",
                "document_date": "2026-02-07",
                "supply_type": "STANDARD_RATED",
                "net_amount": "1e20",
                "gst_amount": "0",
            },
        )
    assert exc.value.code == "coverage_invalid_amount"

    with pytest.raises(CoverageError) as exc:
        declare_document(
            org=test_organisation,
            gst_return=q1,
            payload={
                "direction": "INWARD",
                "document_type": "INVOICE",
                "document_ref": "SUP-BOUNDS-2",
                "document_date": "2026-02-07",
                "supply_type": "STANDARD_RATED",
                "net_amount": "12.34567",
                "gst_amount": "0",
            },
        )
    assert exc.value.code == "coverage_invalid_amount"


def test_k_the_default_return_lookup_skips_the_immutable_family(
    auth_client: Any, test_organisation: Any
) -> None:
    """The coverage view's open-return lookup excludes the FULL
    immutable family {FILED, AMENDED, EXPIRED} — an EXPIRED later
    period never shadows the DRAFT period a declaration targets
    (R1-LOW-01)."""
    from apps.core.models import GSTReturn

    draft = GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 3, 31),
        filing_due_date=date(2026, 4, 30),
        status="DRAFT",
    )
    GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 4, 1),
        period_end=date(2026, 6, 30),
        filing_due_date=date(2026, 7, 31),
        status="EXPIRED",
    )
    resp = auth_client.get(
        f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/",
        format="json",
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["return"]["id"] == str(draft.id), (
        "the EXPIRED later return must never be the default target — "
        "the immutable family {FILED, AMENDED, EXPIRED} is excluded"
    )
