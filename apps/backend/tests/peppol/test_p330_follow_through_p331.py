"""P331 / Wave C — the P330 diff under fresh eyes (two own
follow-through finds, validated at source against ``388c7d2b``).

C1 — ``PaymentAllocation.org`` (the P330/E2 PROTECT mirror) carried an
explicit ``related_name="payment_allocation_set"`` while the inherited
``TenantModel`` name (``"%(class)s_set"``) was ``paymentallocation_set``
— a silent reverse-relation rename with no consumer today (the sibling
P330 edits, journal_line / invoice_line, kept the inherited name). The
fix restores the inherited accessor.

C2 — ``peppol.coverage_service._supply_type`` evaluated
``doc.lines.all()`` four times (inside ``_component_amounts``, the RC
arm, the BCRS arm). Both the build and the stale read prefetch
``lines__tax_code``, so the reads were cache-served — a tidiness row;
the fix evaluates the line set ONCE and hands it to every arm.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import Any

import pytest

pytestmark = pytest.mark.django_db


class TestThePaymentAllocationReverseAccessorP331:
    def test_c1_the_inherited_reverse_accessor_is_kept(self) -> None:
        """The pre-P330 name: ``Organisation.paymentallocation_set``
        (TenantModel's ``%(class)s_set``) — a PROTECT mirror is not a
        relation rename."""
        from apps.core.models import Organisation, PaymentAllocation

        field = PaymentAllocation._meta.get_field("org")
        assert field.remote_field is not None
        assert field.remote_field.related_name == "paymentallocation_set", (
            "the org FK's reverse accessor must stay the inherited "
            "paymentallocation_set — P330's explicit payment_allocation_set "
            "renamed the relation silently"
        )
        assert hasattr(Organisation, "paymentallocation_set")
        assert not hasattr(Organisation, "payment_allocation_set")


class _CountingLines:
    """A document double whose ``lines.all()`` counts its calls."""

    def __init__(self, lines: list[Any]) -> None:
        self._lines = lines
        self.calls = 0

    def all(self) -> list[Any]:
        self.calls += 1
        return list(self._lines)


def _doc(lines: list[Any], *, gst_total: str = "9") -> Any:
    return SimpleNamespace(
        lines=_CountingLines(lines), gst_total=Decimal(gst_total)
    )


def _line(code: str, *, bcrs: bool = False, reverse_charge: bool = False) -> Any:
    tax_code = SimpleNamespace(
        code=code,
        rate=Decimal("9"),
        is_gst_charged=True,
        is_reverse_charge=reverse_charge,
    )
    return SimpleNamespace(
        tax_code=tax_code,
        line_amount=Decimal("100"),
        gst_amount=Decimal("9"),
        is_bcrs_deposit=bcrs,
    )


class TestTheLineSetIsEvaluatedOnceP331:
    def test_c2_a_a_pure_standard_document_reads_the_lines_once(self) -> None:
        from apps.peppol.services import coverage_service

        doc = _doc([_line("SR")])
        assert coverage_service._supply_type(doc) == "STANDARD_RATED"
        assert doc.lines.calls == 1, (
            "the three arms (components, RC, BCRS) must share ONE "
            f"evaluation of doc.lines.all() — got {doc.lines.calls}"
        )

    def test_c2_b_the_bcrs_arm_still_classifies_through_the_shared_list(
        self,
    ) -> None:
        """The behaviour pin: the BCRS-only document still reads
        OUT_OF_SCOPE; the RC document still reads OUT_OF_SCOPE (the
        P330 classification, unchanged by the refactor)."""
        from apps.peppol.services import coverage_service

        bcrs = _doc([_line("SR", bcrs=True)], gst_total="0")
        assert coverage_service._supply_type(bcrs) == "OUT_OF_SCOPE"
        assert bcrs.lines.calls == 1
        rc = _doc([_line("SR", reverse_charge=True)])
        assert coverage_service._supply_type(rc) == "OUT_OF_SCOPE"
        assert rc.lines.calls == 1

    def test_c2_c_the_component_amounts_accept_a_pre_evaluated_list(
        self,
    ) -> None:
        """The shared seam: ``_component_amounts`` takes the caller's
        line list and does not re-read the document; without one it
        still reads the document itself (the P263 callers' contract)."""
        from apps.peppol.services import coverage_service

        doc = _doc([_line("SR")])
        components = coverage_service._component_amounts(
            doc, lines=list(doc.lines.all())
        )
        assert doc.lines.calls == 1
        assert "SR" in components
        plain = _doc([_line("ZR")])
        assert "ZR" in coverage_service._component_amounts(plain)
        assert plain.lines.calls == 1
