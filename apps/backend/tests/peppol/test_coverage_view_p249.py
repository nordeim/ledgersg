"""
P249/LSG16-H03: the coverage ledger's HTTP surface —
GET/POST /api/v1/{org_id}/peppol/invoice-now-coverage/ (the
member-open position read; the filer-gated declaration — the
UEN-claim/break-glass read doctrine's own per-method shape).
"""

from datetime import date
from typing import Any

import pytest

pytestmark = pytest.mark.django_db


@pytest.fixture
def coverage_return(test_organisation: Any) -> Any:
    from apps.core.models import GSTReturn

    return GSTReturn.objects.create(
        org=test_organisation,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 3, 31),
        filing_due_date=date(2026, 4, 30),
    )


def _url(org_id: Any, return_id: Any = None) -> str:
    base = f"/api/v1/{org_id}/peppol/invoice-now-coverage/"
    if return_id:
        return f"{base}?return_id={return_id}"
    return base


def test_get_reads_the_honest_position(
    auth_client: Any, test_organisation: Any, test_user: Any, coverage_return: Any
) -> None:
    resp = auth_client.get(_url(test_organisation.id), format="json")
    assert resp.status_code == 200
    body = resp.json()
    # the honest empty position (no rows, no submissions, the honest
    # activation note)
    assert body["totals"]["submitted"] == 0
    assert body["totals"]["never_submitted"] == 0
    assert body["activation"]["ap_configured"] is False
    assert "C5/IRAS activation" in body["activation"]["note"]
    # the period's own shape
    assert body["return"]["filing_due_date"] == "2026-04-30"


def test_post_declares_a_purchase_document(
    auth_client: Any, test_organisation: Any, test_user: Any, coverage_return: Any
) -> None:
    resp = auth_client.post(
        _url(test_organisation.id, coverage_return.id),
        data={
            "direction": "INWARD",
            "channel": "NON_PEPPOL",
            "document_type": "INVOICE",
            "document_ref": "SUP-BILL-V001",
            "document_date": "2026-02-18",
            "counterparty_name": "View Test Supply Pte Ltd",
            "counterparty_uen": "531678901Y",
            "supply_type": "STANDARD_RATED",
            "net_amount": "1000.00",
            "gst_amount": "70.00",
            "evidence_ref": "AP-RECEIPT-V001",
            "submitted_at": "2026-02-20T10:00:00+08:00",
        },
        format="json",
    )
    assert resp.status_code == 201
    body = resp.json()["coverage_document"]
    assert body["direction"] == "INWARD"
    assert body["document_ref"] == "SUP-BILL-V001"
    assert body["evidence_ref"] == "AP-RECEIPT-V001"

    # the read carries the declaration
    resp = auth_client.get(
        _url(test_organisation.id, coverage_return.id), format="json"
    )
    assert resp.json()["totals"]["submitted"] == 1


def test_post_duplicate_refuses_with_the_typed_code(
    auth_client: Any, test_organisation: Any, test_user: Any, coverage_return: Any
) -> None:
    payload = {
        "direction": "INWARD",
        "channel": "NON_PEPPOL",
        "document_type": "INVOICE",
        "document_ref": "SUP-BILL-DUP",
        "document_date": "2026-02-18",
        "counterparty_name": "View Test Supply Pte Ltd",
        "supply_type": "STANDARD_RATED",
        "net_amount": "100.00",
        "gst_amount": "7.00",
        "evidence_ref": "AP-RECEIPT-DUP",
    }
    first = auth_client.post(
        _url(test_organisation.id, coverage_return.id), data=payload, format="json"
    )
    assert first.status_code == 201

    second = auth_client.post(
        _url(test_organisation.id, coverage_return.id), data=payload, format="json"
    )
    assert second.status_code == 400
    # P256: the house {error:{code,message}} envelope (the audits'
    # non-standard-envelope finding closed)
    assert (
        second.json()["error"]["code"] == "coverage_duplicate_document"
    )


def test_the_non_member_is_refused(api_client: Any, test_organisation: Any, test_user: Any) -> None:
    """The member gate: a stranger's token never reads the org's
    compliance posture."""
    from apps.core.models import AppUser
    from apps.core.services.auth_service import generate_tokens

    stranger = AppUser.objects.create_user(
        email="stranger_p249@example.com",
        password="Str0ngPass!2026",
    )
    tokens = generate_tokens(stranger)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    resp = api_client.get(_url(test_organisation.id), format="json")
    assert resp.status_code in (403, 404)
