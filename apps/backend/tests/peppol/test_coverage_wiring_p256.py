"""P256 TDD module (Wave C) — the coverage ledger's operational wiring
(the 2026-12-19 audit cohort's H03/M02 family: `LSG19-H03`,
`LSG20-H02/M02`, `LSG21-H02`, `LSG22-H02/M05`, report 4's GST-01..05).

The validated bugs: (a) ``build_coverage_ledger`` has ZERO non-test
callers — approved documents never populate the ledger (the audits'
live ``rows=0`` read); (b) ``declare_document`` parses raw input with
``date.fromisoformat`` / ``Decimal(str(...))`` / ``datetime.fromisoformat``
WITHOUT typed validation — malformed input escapes ``CoverageError``
and answers **HTTP 500** (the audits' live probe), the envelope is
``{detail, code}`` (not the house ``{error:{code,message}}``), only
``FILED`` is blocked, and there is no period-membership check on
``document_date``; (c) ``_earlier_of(doc.due_date, ...)`` raises
TypeError on a NULL due_date; (d) a rebuild's ``update_or_create``
defaults overwrite manual evidence with None.

The rows:
- c1  the F5 compute seam builds the ledger (an approved document in
      the period materialises a row — the wiring the audits demand).
- c2  the coverage GET populates the ledger on first read (the
      read-before-return honesty the P249 GET owes).
- c3  the strict serializer rejects a malformed date with 400 (never
      500) — the HTTP-boundary validation.
- c4  the house error envelope ``{error:{code,message}}``.
- c5  the NULL due_date guard (the TypeError class dies).
- c6  the manual-evidence preservation on rebuild.
- c7  the period-membership refusal (a document_date outside the
      return's window is refused, typed).

The plan: ``docs/REMEDIATION_PLAN_2026-12-19_P256.md`` §1 Wave C.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from rest_framework.test import APIClient  # noqa: TC002 — the runtime client

from apps.core.models import GSTReturn

pytestmark = pytest.mark.django_db


def _make_return(org: Any, start: Any, end: Any, due: Any) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=due,
        box1_std_rated_supplies=Decimal("0"),
        box2_zero_rated_supplies=Decimal("0"),
        box3_exempt_supplies=Decimal("0"),
        box4_total_supplies=Decimal("0"),
        box5_total_taxable_purchases=Decimal("0"),
        box6_output_tax=Decimal("0"),
        box7_input_tax_claimable=Decimal("0"),
        box8_net_gst=Decimal("0"),
        box9_imports_under_schemes=Decimal("0"),
    )


def _make_document(
    org: Any,
    contact: Any,
    *,
    doc_type: str,
    number: str,
    issue: Any,
    due: Any,
    gst: Decimal = Decimal("9"),
    status: str = "SENT",
) -> Any:
    from apps.core.models import InvoiceDocument

    return InvoiceDocument.objects.create(
        org=org,
        document_type=doc_type,
        document_number=number,
        contact=contact,
        issue_date=issue,
        due_date=due,
        currency="SGD",
        exchange_rate=Decimal("1.000000"),
        total_excl=Decimal("100.0000"),
        gst_total=gst,
        total_incl=Decimal("100.0000") + gst,
        amount_paid=Decimal("0"),
        status=status,
    )


def _coverage_url(org: Any, ret: GSTReturn) -> str:
    return f"/api/v1/{org.id}/peppol/invoice-now-coverage/?return_id={ret.id}"


class TestCoverageWiringP256:
    """The coverage ledger's operational rows (c1/c2/c5/c6 service
    level; c3/c4/c7 through the HTTP view)."""

    def test_c1_the_compute_seam_builds(
        self, test_organisation: Any, test_user: Any, test_contact_factory: Any = None
    ) -> None:
        from apps.core.models import Contact
        from apps.peppol.models import InvoiceNowCoverageDocument

        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="C1 Contact",
            uen="202612345X",
        )
        ret = _make_return(
            test_organisation,
            date(2026, 1, 1),
            date(2026, 3, 31),
            date(2026, 4, 30),
        )
        _make_document(
            test_organisation,
            contact,
            doc_type="SALES_INVOICE",
            number="C1-001",
            issue=date(2026, 2, 1),
            due=date(2026, 2, 21),
        )
        assert InvoiceNowCoverageDocument.objects.filter(gst_return=ret).count() == 0, (
            "the precondition: nothing built yet"
        )

        # the compute seam the wiring must ride
        from apps.gst.services import GSTReturnService

        GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=ret.id)
        assert (
            InvoiceNowCoverageDocument.objects.filter(gst_return=ret, document_ref="C1-001").count()
            == 1
        ), (
            "P256 c1 RED: generate_f5 never materialises the coverage "
            "ledger — the audits' live rows=0 (build_coverage_ledger has "
            "no production caller)."
        )

    def test_c2_the_get_reports_staleness_honestly(
        self, auth_client: APIClient, test_organisation: Any
    ) -> None:
        """P144 doctrine: the GET is a read-only span and never writes
        (the first build attempt raised 'cannot execute SELECT FOR
        UPDATE in a read-only transaction' through the middleware's
        SET TRANSACTION READ ONLY). The honest read: a period with
        approved documents but no ledger rows reports the gap
        (missing_source_rows + the ledger_stale flag), and after the
        compute seam materialises the rows the same read is clean."""
        from apps.core.models import Contact
        from apps.peppol.models import InvoiceNowCoverageDocument

        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="C2 Contact",
            uen="202612346X",
        )
        ret = _make_return(
            test_organisation,
            date(2026, 1, 1),
            date(2026, 3, 31),
            date(2026, 4, 30),
        )
        _make_document(
            test_organisation,
            contact,
            doc_type="SALES_INVOICE",
            number="C2-001",
            issue=date(2026, 2, 1),
            due=date(2026, 2, 21),
        )
        assert InvoiceNowCoverageDocument.objects.filter(gst_return=ret).count() == 0

        # (a) the stale read — the gap is REPORTED, never a clean
        # all-clear over unmaterialised documents
        response = auth_client.get(_coverage_url(test_organisation, ret))
        assert response.status_code == 200, response.content[:200]
        body = response.json()
        assert body.get("missing_source_rows") == 1, (
            "P256 c2 RED: a period with an approved document and no "
            "ledger rows must report the staleness (missing_source_rows) "
            f"— the audits' empty-all-clear; got {body.get('missing_source_rows')}"
        )
        assert body.get("activation", {}).get("ledger_stale") is True, (
            "the ledger_stale activation flag must name the gap"
        )

        # (b) the compute seam materialises; the read is now clean
        from apps.gst.services import GSTReturnService

        GSTReturnService.generate_f5(org_id=test_organisation.id, return_id=ret.id)
        response = auth_client.get(_coverage_url(test_organisation, ret))
        assert response.status_code == 200
        body = response.json()
        assert body.get("missing_source_rows") == 0
        assert body.get("activation", {}).get("ledger_stale") is None
        rows = body.get("rows", [])
        assert any(r.get("document_ref") == "C2-001" for r in rows), (
            "after the compute seam the ledger row is materialised and "
            "readable (the audits' live rows=0 fixed at the write seam)"
        )

    def test_c3_the_malformed_date_is_a_typed_400(
        self, auth_client: APIClient, test_organisation: Any
    ) -> None:
        _make_return(
            test_organisation,
            date(2026, 1, 1),
            date(2026, 3, 31),
            date(2026, 4, 30),
        )
        payload = {
            "direction": "INWARD",
            "document_ref": "C3-PROBE",
            "document_type": "INVOICE",
            "document_date": "not-a-date",
            "net_amount": "100.00",
            "gst_amount": "9.00",
        }
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/",
            data=payload,
            format="json",
        )
        assert response.status_code == 400, (
            f"P256 c3 RED: a malformed document_date must answer a typed "
            f"400, never a 500; got {response.status_code}: "
            f"{response.content[:160]}"
        )

    def test_c4_the_house_error_envelope(
        self, auth_client: APIClient, test_organisation: Any
    ) -> None:
        ret = _make_return(
            test_organisation,
            date(2026, 1, 1),
            date(2026, 3, 31),
            date(2026, 4, 30),
        )
        payload = {
            "direction": "SIDEWAYS",
            "document_ref": "C4-PROBE",
            "document_type": "INVOICE",
            "document_date": "2026-02-01",
        }
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/?return_id={ret.id}",
            data=payload,
            format="json",
        )
        assert response.status_code == 400
        body = response.json()
        assert "error" in body and "code" in body.get("error", {}), (
            f"P256 c4 RED: the refusal envelope must be the house "
            f"{{error:{{code,message}}}} shape; got {body}"
        )

    def test_c5_the_null_due_date_guard(self, test_organisation: Any) -> None:
        from apps.core.models import Contact
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="C5 Contact",
            uen="202612347X",
        )
        ret = _make_return(
            test_organisation,
            date(2026, 1, 1),
            date(2026, 3, 31),
            date(2026, 4, 30),
        )
        _make_document(
            test_organisation,
            contact,
            doc_type="SALES_INVOICE",
            number="C5-001",
            issue=date(2026, 2, 1),
            due=None,
        )
        try:
            rows = build_coverage_ledger(test_organisation, ret)
        except TypeError as exc:
            raise AssertionError(
                f"P256 c5 RED: a NULL due_date crashes the build with "
                f"TypeError (the audits' named defect): {exc}"
            ) from exc
        assert len(rows) == 1
        assert rows[0].deadline is not None

    def test_c6_the_manual_evidence_survives_the_rebuild(self, test_organisation: Any) -> None:
        from apps.core.models import Contact
        from apps.peppol.services.coverage_service import (
            build_coverage_ledger,
            declare_document,
        )

        Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="C6 Contact",
            uen="202612348X",
        )
        ret = _make_return(
            test_organisation,
            date(2026, 1, 1),
            date(2026, 3, 31),
            date(2026, 4, 30),
        )
        # a manual declaration with evidence
        row = declare_document(
            org=test_organisation,
            gst_return=ret,
            payload={
                "direction": "INWARD",
                "document_ref": "MAN-C6-001",
                "document_type": "INVOICE",
                "document_date": "2026-02-15",
                "net_amount": "50.00",
                "gst_amount": "4.50",
                "evidence_ref": "MANUAL-EVIDENCE-C6",
            },
        )
        assert row.evidence_ref == "MANUAL-EVIDENCE-C6"
        build_coverage_ledger(test_organisation, ret)
        row.refresh_from_db()
        assert row.evidence_ref == "MANUAL-EVIDENCE-C6", (
            "P256 c6 RED: the rebuild overwrites the manual evidence_ref "
            "with None (the update_or_create defaults — the audits' "
            "preservation finding)."
        )

    def test_c7_the_period_membership_refusal(
        self, auth_client: APIClient, test_organisation: Any
    ) -> None:
        ret = _make_return(
            test_organisation,
            date(2026, 1, 1),
            date(2026, 3, 31),
            date(2026, 4, 30),
        )
        payload = {
            "direction": "INWARD",
            "document_ref": "C7-PROBE",
            "document_type": "INVOICE",
            "document_date": "2025-06-15",  # outside the 2026-Q1 window
            "net_amount": "100.00",
            "gst_amount": "9.00",
        }
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/?return_id={ret.id}",
            data=payload,
            format="json",
        )
        assert response.status_code == 400, (
            f"a document_date OUTSIDE the return's period must be a typed "
            f"refusal (the audits' period-membership ask); got "
            f"{response.status_code}: {response.content[:160]}"
        )
        body = response.json()
        assert body.get("error", {}).get("code") not in (None, "internal_error")
