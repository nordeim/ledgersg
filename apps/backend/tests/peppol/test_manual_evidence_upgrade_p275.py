"""P275 Wave D — the manual-row evidence UPGRADE seam (the registered
lifecycle completion: ``docs/REMEDIATION_PLAN_2026-12-20_P275.md`` §1 D).

**The register's own language** (the P272/P273/P274 plans): a DECLARED
manual row can never become SUBMITTED — the ``coverage_guard_manual_evidence``
trigger refuses UPDATE (append-only evidence), so an operator who
declared "evidence received externally" with no reference yet could
never complete the lifecycle when the IRAS submission reference later
arrived. The resolved decision (§3.4): the upgrade is ONE-SHOT and
evidence-only — ``evidence_ref``/``submitted_at`` may fill from NULL
exactly once; every other column stays frozen.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

import pytest
from django.db import DatabaseError

from apps.core.models import GSTReturn
from apps.peppol.models import InvoiceNowCoverageDocument
from apps.peppol.services.coverage_service import (
    CoverageError,
    coverage_position,
    declare_document,
    submit_manual_evidence,
)
from tests.peppol.test_coverage_stale_read_p270 import _make_return

pytestmark = pytest.mark.django_db


def _declare(
    org: Any,
    ret: GSTReturn,
    user: Any,
    ref: str,
    doc_date: date,
    *,
    evidence: str | None = None,
    submitted: str | None = None,
) -> InvoiceNowCoverageDocument:
    payload: dict[str, Any] = {
        "direction": "INWARD",
        "document_ref": ref,
        "document_type": "INVOICE",
        "document_date": doc_date.isoformat(),
        "supply_type": "STANDARD_RATED",
        "net_amount": "80.00",
        "gst_amount": "7.20",
    }
    if evidence is not None:
        payload["evidence_ref"] = evidence
    if submitted is not None:
        payload["submitted_at"] = submitted
    return declare_document(org=org, gst_return=ret, payload=payload, user=user)


class TestTheUpgradeSeam:
    def test_d1_a_declared_row_gains_its_evidence_and_reads_submitted(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        start = date(2026, 3, 1)
        end = date(2026, 3, 31)
        ret = _make_return(test_organisation, start, end)
        row = _declare(test_organisation, ret, test_user, "SUP-UPG-001", date(2026, 3, 10))
        assert row.evidence_ref is None

        upgraded = submit_manual_evidence(
            org=test_organisation,
            gst_return=ret,
            direction="INWARD",
            document_type="INVOICE",
            document_ref="SUP-UPG-001",
            evidence_ref="IRAS-UPG-2026-001",
            submitted_at=datetime(2026, 3, 14, 10, 0, 0),
            user=test_user,
        )
        assert upgraded.evidence_ref == "IRAS-UPG-2026-001"
        # the lifecycle completes: the position read derives SUBMITTED
        position = coverage_position(test_organisation, ret)
        matched = [r for r in position["rows"] if r["document_ref"] == "SUP-UPG-001"]
        assert matched, "the upgraded row stays in the ledger"
        assert matched[0]["submission_status"] == "SUBMITTED"

    def test_d2_the_upgrade_is_one_shot(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        start = date(2026, 4, 1)
        end = date(2026, 4, 30)
        ret = _make_return(test_organisation, start, end)
        _declare(test_organisation, ret, test_user, "SUP-UPG-002", date(2026, 4, 10))
        submit_manual_evidence(
            org=test_organisation,
            gst_return=ret,
            direction="INWARD",
            document_type="INVOICE",
            document_ref="SUP-UPG-002",
            evidence_ref="IRAS-UPG-2026-002",
            submitted_at=datetime(2026, 4, 14, 10, 0, 0),
            user=test_user,
        )
        with pytest.raises(CoverageError) as exc:
            submit_manual_evidence(
                org=test_organisation,
                gst_return=ret,
                direction="INWARD",
                document_type="INVOICE",
                document_ref="SUP-UPG-002",
                evidence_ref="IRAS-UPG-2026-002B",
                submitted_at=datetime(2026, 4, 15, 10, 0, 0),
                user=test_user,
            )
        assert exc.value.code == "coverage_evidence_already_submitted"

    def test_d3_the_filed_period_refuses(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        start = date(2026, 5, 1)
        end = date(2026, 5, 31)
        ret = _make_return(test_organisation, start, end)
        _declare(test_organisation, ret, test_user, "SUP-UPG-003", date(2026, 5, 10))
        GSTReturn.objects.filter(id=ret.id).update(status="FILED")
        ret.refresh_from_db()
        with pytest.raises(CoverageError) as exc:
            submit_manual_evidence(
                org=test_organisation,
                gst_return=ret,
                direction="INWARD",
                document_type="INVOICE",
                document_ref="SUP-UPG-003",
                evidence_ref="IRAS-UPG-2026-003",
                submitted_at=datetime(2026, 5, 20, 10, 0, 0),
                user=test_user,
            )
        assert exc.value.code == "coverage_period_filed"

    def test_d4_a_non_manual_row_refuses(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        from apps.core.models import Contact, InvoiceDocument
        from apps.peppol.services.coverage_service import build_coverage_ledger

        contact = Contact.objects.create(
            org=test_organisation,
            contact_type="CUSTOMER",
            name="P275 Src Pte Ltd",
            email="src@p275.test",
        )
        start = date(2026, 6, 1)
        end = date(2026, 6, 30)
        ret = _make_return(test_organisation, start, end)
        InvoiceDocument.objects.create(
            org=test_organisation,
            document_type="SALES_INVOICE",
            document_number="INV-SRC-UPG",
            contact=contact,
            issue_date=date(2026, 6, 5),
            due_date=date(2026, 6, 5),
            currency="SGD",
            exchange_rate=Decimal("1.000000"),
            total_excl=Decimal("100.0000"),
            gst_total=Decimal("9"),
            total_incl=Decimal("109.0000"),
            amount_paid=Decimal("0"),
            status="SENT",
        )
        build_coverage_ledger(test_organisation, ret)
        with pytest.raises(CoverageError) as exc:
            submit_manual_evidence(
                org=test_organisation,
                gst_return=ret,
                direction="OUTWARD",
                document_type="INVOICE",
                document_ref="INV-SRC-UPG",
                evidence_ref="IRAS-SRC-UPG",
                submitted_at=datetime(2026, 6, 20, 10, 0, 0),
                user=test_user,
            )
        assert exc.value.code == "coverage_not_a_manual_declaration"

    def test_d5_any_other_field_change_still_refuses_at_the_trigger(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        start = date(2026, 7, 1)
        end = date(2026, 7, 31)
        ret = _make_return(test_organisation, start, end)
        row = _declare(test_organisation, ret, test_user, "SUP-UPG-005", date(2026, 7, 10))
        with pytest.raises(DatabaseError, match="manual"):
            InvoiceNowCoverageDocument.objects.filter(id=row.id).update(
                net_amount=Decimal("999.0000")
            )

    def test_d6_the_http_seam_answers_the_typed_envelope(
        self, test_organisation: Any, test_user: Any, auth_client: Any
    ) -> None:
        start = date(2026, 8, 1)
        end = date(2026, 8, 31)
        ret = _make_return(test_organisation, start, end)
        _declare(test_organisation, ret, test_user, "SUP-UPG-006", date(2026, 8, 10))
        resp = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/evidence/",
            data={
                "direction": "INWARD",
                "document_type": "INVOICE",
                "document_ref": "SUP-UPG-006",
                "evidence_ref": "IRAS-UPG-2026-006",
                "submitted_at": "2026-08-15T10:00:00",
            },
            format="json",
        )
        assert resp.status_code == 200, resp.content
        body = resp.json()
        doc = body.get("coverage_document") or body
        assert doc.get("evidence_ref") == "IRAS-UPG-2026-006"

        # the one-shot refusal renders the same envelope
        resp2 = auth_client.post(
            f"/api/v1/{test_organisation.id}/peppol/invoice-now-coverage/evidence/",
            data={
                "direction": "INWARD",
                "document_type": "INVOICE",
                "document_ref": "SUP-UPG-006",
                "evidence_ref": "IRAS-UPG-2026-006B",
                "submitted_at": "2026-08-16T10:00:00",
            },
            format="json",
        )
        assert resp2.status_code == 400
        assert resp2.json()["error"]["code"] == "coverage_evidence_already_submitted"
