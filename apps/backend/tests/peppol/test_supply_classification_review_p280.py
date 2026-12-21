"""P280 — the classification honesty (report 2's LSG26-M03, the
register's stored-mixed-supply-classification row;
``docs/REMEDIATION_PLAN_2026-12-20_P280.md`` §1).

The finding: the document-level ``_supply_type`` invents certainty —
positive aggregate GST immediately yields one document-level
STANDARD_RATED (a mixed SR+ZR document loses its composition), the
strongest component wins for zero-tax documents, and missing metadata
becomes "a confident zero-rated assertion rather than an explicit
unknown". The honest fix (the report's ask): the two review markers —
``MIXED_REVIEW_REQUIRED`` for 2+ component families,
``UNKNOWN_REVIEW_REQUIRED`` for absent evidence — and the position
reads exclude the review rows from the compliant/overdue
denominators until resolved.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from apps.core.models import Organisation
from apps.core.models.gst_return import GSTReturn
from apps.peppol.services.coverage_service import (
        _supply_type,
        coverage_position,
        supersede_declaration,
    )

pytestmark = pytest.mark.django_db


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P280 Review Org {suffix}",
        legal_name=f"P280 Review {suffix} Pte Ltd",
        uen=f"202620{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"M9{suffix[:7]}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _contact(org: Organisation) -> Any:
    from apps.core.models import Contact

    return Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="P280-C Contact",
        uen=f"2026P280{(org.uen or "")[-4:]}",
    )


def _account(org: Organisation) -> Any:
    from apps.core.models import Account

    existing = Account.objects.filter(org=org).first()
    if existing is not None:
        return existing
    return Account.objects.create(
        org=org,
        code="4800",
        name="P280 Fixture Account",
        account_type="INCOME",
    )


def _tax_code(
    org: Organisation,
    *,
    code: str,
    rate: Decimal,
    charged: bool,
) -> Any:
    from apps.core.models import TaxCode

    return TaxCode.objects.create(
        org=org,
        code=code,
        name=f"P280 code {code}",
        rate=rate,
        is_gst_charged=charged,
        is_input=False,
        is_output=True,
        effective_from=date(2026, 1, 1),
    )


def _make_document(
    org: Organisation,
    contact: Any,
    *,
    number: str,
    supply_class: str = "STANDARD",
    gst: Decimal = Decimal("0"),
) -> Any:
    from apps.core.models import InvoiceDocument

    return InvoiceDocument.objects.create(
        org=org,
        document_type="SALES_INVOICE",
        document_number=number,
        contact=contact,
        issue_date=date(2026, 11, 1),
        due_date=date(2026, 12, 1),
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        supply_class=supply_class,
        total_excl=Decimal("100.0000"),
        gst_total=gst,
        total_incl=Decimal("100.0000") + gst,
        amount_paid=Decimal("0"),
        status="SENT",
    )


def _add_line(
    org: Organisation,
    doc: Any,
    account: Any,
    *,
    code: str,
    rate: Decimal,
    charged: bool,
    line_number: int = 1,
) -> None:
    from apps.core.models import InvoiceLine

    InvoiceLine.objects.create(
        org=org,
        document=doc,
        line_number=line_number,
        description=f"P280 line {code}",
        account=account,
        quantity=Decimal("1"),
        unit_price=Decimal("100.0000"),
        tax_code=_tax_code(org, code=code, rate=rate, charged=charged),
        tax_rate=rate,
        line_amount=Decimal("100.0000"),
        gst_amount=(
            (Decimal("100.0000") * rate).quantize(Decimal("0.0001"))
        ),
        total_amount=(
            (Decimal("100.0000")
             + Decimal("100.0000") * rate).quantize(Decimal("0.0001"))
        ),
    )


class TestTheMixedDocumentMarker:
    """A1 — the composition loss ends: 2+ component families read
    MIXED_REVIEW_REQUIRED (the report's own first defect: positive
    aggregate GST immediately yielded one document-level
    STANDARD_RATED)."""

    def test_a1_sr_plus_zr_with_positive_gst_reads_mixed(
        self, test_organisation: Any
    ) -> None:
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P280-A1",
            gst=Decimal("9.0000"),
        )
        account = _account(test_organisation)
        _add_line(
            test_organisation, doc, account,
            code="SR", rate=Decimal("0.0900"), charged=True, line_number=1,
        )
        _add_line(
            test_organisation, doc, account,
            code="ZR", rate=Decimal("0.0000"), charged=True, line_number=2,
        )
        assert _supply_type(doc) == "MIXED_REVIEW_REQUIRED"

    def test_a2_zr_plus_es_zero_tax_reads_mixed(
        self, test_organisation: Any
    ) -> None:
        """The strongest-component certainty ends (the P263 doctrine
        re-aimed: a mixed zero-tax document carries the review marker,
        never an invented single label)."""
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P280-A2",
            gst=Decimal("0"),
        )
        account = _account(test_organisation)
        _add_line(
            test_organisation, doc, account,
            code="ZR", rate=Decimal("0.0000"), charged=True, line_number=1,
        )
        _add_line(
            test_organisation, doc, account,
            code="ES", rate=Decimal("0.0000"), charged=False, line_number=2,
        )
        assert _supply_type(doc) == "MIXED_REVIEW_REQUIRED"


class TestTheUnknownMarker:
    """A3 — absent evidence reads UNKNOWN_REVIEW_REQUIRED, never a
    confident zero-rated assertion."""

    def test_a3a_no_lines_at_all_reads_unknown(
        self, test_organisation: Any
    ) -> None:
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number="INV-P280-A3A",
            gst=Decimal("0"),
        )
        assert _supply_type(doc) == "UNKNOWN_REVIEW_REQUIRED"

    def test_a3b_codeless_line_evidence_reads_unknown(self) -> None:
        """The defensive branch (a line with no tax code) — the DB
        shape is NOT NULL so the branch is defensive-only; the unit
        stub exercises it honestly (the classification never invents
        certainty from absent evidence)."""
        from types import SimpleNamespace

        doc = SimpleNamespace(
            gst_total=Decimal("0"),
            supply_class="STANDARD",
            lines=SimpleNamespace(
                all=lambda: [SimpleNamespace(tax_code=None)]
            ),
        )
        assert _supply_type(doc) == "UNKNOWN_REVIEW_REQUIRED"


class TestThePureFamiliesHold:
    """A4/A5 — the identity-driven dispatch never changes: the pure
    families keep their labels, the OVR quartet keeps ZERO_RATED."""

    @pytest.mark.parametrize(
        ("code", "rate", "charged", "expected"),
        [
            ("SR", Decimal("0.0900"), True, "STANDARD_RATED"),
            ("ZR", Decimal("0.0000"), True, "ZERO_RATED"),
            ("ES", Decimal("0.0000"), False, "EXEMPT"),
            ("OS", Decimal("0.0000"), False, "OUT_OF_SCOPE"),
        ],
    )
    def test_a4_the_pure_families(
        self, test_organisation: Any, code: str, rate: Decimal,
        charged: bool, expected: str,
    ) -> None:
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number=f"INV-P280-A4-{code}",
            gst=Decimal("0"),
        )
        _add_line(
            test_organisation, doc, _account(test_organisation),
            code=code, rate=rate, charged=charged,
        )
        assert _supply_type(doc) == expected

    @pytest.mark.parametrize(
        "supply_class",
        ["IMPORTED_SERVICE", "IMPORTED_LVG", "REMOTE_SERVICE", "LVG"],
    )
    def test_a5_the_ovr_quartet_holds_zero_rated(
        self, test_organisation: Any, supply_class: str
    ) -> None:
        doc = _make_document(
            test_organisation,
            _contact(test_organisation),
            number=f"INV-P280-A5-{supply_class[:3]}",
            supply_class=supply_class,
            gst=Decimal("0"),
        )
        assert _supply_type(doc) == "ZERO_RATED"


class TestTheRungAdmitsTheMarkers:
    """A6 — the v1.2.94 rung: the DB CHECK admits the two review
    markers (the coverage document stores them)."""

    def test_a6_the_check_admits_the_review_markers(
        self, test_organisation: Any
    ) -> None:
        ret = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
        )
        from apps.peppol.models import InvoiceNowCoverageDocument

        for marker in ("MIXED_REVIEW_REQUIRED", "UNKNOWN_REVIEW_REQUIRED"):
            row = InvoiceNowCoverageDocument.objects.create(
                org=test_organisation,
                gst_return=ret,
                direction="OUTWARD",
                channel="NON_PEPPOL",
                document_type="INVOICE",
                document_ref=f"INV-P280-A6-{marker[:6]}",
                document_date=date(2026, 1, 15),
                counterparty_name="P280 Rung Co",
                supply_type=marker,
                net_amount="100.0000",
                gst_amount="0.0000",
                deadline=date(2026, 1, 31),
                is_manual=True,
            )
            assert row.supply_type == marker


def _make_review_return(org: Any) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
    )


class TestThePositionReads:
    """B1 — the review rows' own bucket: REVIEW_REQUIRED, excluded
    from the compliant/overdue denominators until resolved."""

    def test_b1_the_review_row_reads_its_own_bucket(
        self, test_organisation: Any
    ) -> None:
        from apps.peppol.models import InvoiceNowCoverageDocument

        ret = _make_review_return(test_organisation)

        def _row(
            ref: str, supply: str, evidence: str | None,
            deadline: date = date(2026, 1, 31),
        ) -> Any:
            return InvoiceNowCoverageDocument.objects.create(
                org=test_organisation,
                gst_return=ret,
                direction="OUTWARD",
                channel="NON_PEPPOL",
                document_type="INVOICE",
                document_ref=ref,
                document_date=date(2026, 1, 15),
                counterparty_name="P280 Position Co",
                supply_type=supply,
                net_amount="100.0000",
                gst_amount="0.0000",
                deadline=deadline,
                is_manual=True,
                evidence_ref=evidence,
                submitted_at=date(2026, 1, 20) if evidence else None,
            )

        # the MIXED row (no evidence) + the UNKNOWN row (no evidence)
        # + a real submitted row + a real pending row
        _row("INV-P280-B1M", "MIXED_REVIEW_REQUIRED", None)
        _row("INV-P280-B1U", "UNKNOWN_REVIEW_REQUIRED", None)
        _row("INV-P280-B1S", "STANDARD_RATED", "IRAS-2026-B1S")
        # the no-evidence real row: the manual row's projected
        # deadline collapses to the return's own filing date (past —
        # the honest OVERDUE_NEVER_SUBMITTED verdict)
        _row("INV-P280-B1P", "STANDARD_RATED", None)

        position = coverage_position(
            org=test_organisation, gst_return=ret
        )
        totals = position["totals"]
        # the review rows count ONLY in their own bucket
        assert totals["review_required"] == 2
        # never in the compliant/overdue denominators
        assert totals["submitted"] == 1
        assert totals["overdue"] == 1
        assert totals["never_submitted"] == 1
        assert totals["pending"] == 0
        # the rows carry the review status (visible, never silently
        # green)
        statuses = {
            r["document_ref"]: r["submission_status"]
            for r in position["rows"]
        }
        assert statuses["INV-P280-B1M"] == "REVIEW_REQUIRED"
        assert statuses["INV-P280-B1U"] == "REVIEW_REQUIRED"
        assert statuses["INV-P280-B1S"] == "SUBMITTED"
        assert statuses["INV-P280-B1P"] == "OVERDUE_NEVER_SUBMITTED"


class TestTheCorrectionStepUpRider:
    """C1 — the supersede route joins the deliberate statutory acts:
    the coverage_correction-scoped step-up window (the P279
    register's rider)."""

    def test_c1_the_correction_demands_the_fresh_window(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        from django.utils import timezone as dj_timezone

        from apps.core.models import AppUser, TotpDevice
        from common.exceptions import MfaStepUpRequired

        ret = _make_review_return(test_organisation)
        from apps.peppol.models import InvoiceNowCoverageDocument

        original = InvoiceNowCoverageDocument.objects.create(
            org=test_organisation,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="INV-P280-C1",
            document_date=date(2026, 1, 15),
            counterparty_name="P280 StepUp Co",
            supply_type="STANDARD_RATED",
            net_amount="100.0000",
            gst_amount="9.0000",
            deadline=date(2026, 1, 31),
            is_manual=True,
        )
        payload = {
            "direction": "OUTWARD", "channel": "NON_PEPPOL",
            "document_type": "INVOICE", "document_ref": "INV-P280-C1",
            "document_date": "2026-01-15",
            "counterparty_name": "P280 Corrected Co",
            "supply_type": "STANDARD_RATED",
            "net_amount": "100.0000", "gst_amount": "9.0000",
            "supersession_reason": "wrong counterparty (C1)",
        }

        # a factor-holding actor WITHOUT a window: the typed refusal
        TotpDevice.objects.create(
            user=test_user, secret="seed-c1",
            confirmed_at=dj_timezone.now(),
        )
        with pytest.raises(MfaStepUpRequired):
            supersede_declaration(
                org=test_organisation,
                declaration_id=original.id,
                payload=payload,
                user=test_user,
                sid="sid-c1",
            )
        # nothing moved (the original stays ACTIVE)
        original.refresh_from_db()
        assert original.declaration_status == "ACTIVE"

        # the fresh coverage_correction-scoped, sid-bound window: the
        # correction lands
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_step_up_at=dj_timezone.now(),
            mfa_step_up_sid="sid-c1",
            mfa_step_up_scope="coverage_correction",
        )
        successor = supersede_declaration(
            org=test_organisation,
            declaration_id=original.id,
            payload=payload,
            user=test_user,
            sid="sid-c1",
        )
        assert successor.supersedes_declaration_id == original.id
        original.refresh_from_db()
        assert original.declaration_status == "SUPERSEDED"

        # a stale-scope window (the filing scope) still refuses — the
        # window is per-operation-class
        AppUser.objects.filter(pk=test_user.pk).update(
            mfa_step_up_scope="filing",
        )
        from apps.peppol.models import InvoiceNowCoverageDocument as C

        other = C.objects.create(
            org=test_organisation,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="INV-P280-C1X",
            document_date=date(2026, 1, 16),
            counterparty_name="P280 Scope Co",
            supply_type="STANDARD_RATED",
            net_amount="10.0000",
            gst_amount="0.9000",
            deadline=date(2026, 1, 31),
            is_manual=True,
        )
        with pytest.raises(MfaStepUpRequired):
            supersede_declaration(
                org=test_organisation,
                declaration_id=other.id,
                payload={
                    **payload,
                    "document_ref": "INV-P280-C1X",
                    "supersession_reason": "the scope probe",
                },
                user=test_user,
                sid="sid-c1",
            )
