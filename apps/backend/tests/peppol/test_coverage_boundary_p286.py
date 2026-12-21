"""P286 Wave F — the coverage POST boundary's own honesty (reports 4's
F-L02 / 6's L01; ``docs/REMEDIATION_PLAN_2026-12-22_P286.md`` §1 Wave
F, §3 decision 6).

The two coverage POST paths took raw ``request.data`` dicts:
- an UNKNOWN KEY passed silently (a typo — ``documentdate`` for
  ``document_date`` — was dropped on the floor and the DEFAULT
  applied, creating wrong statutory evidence with a 201);
- a non-scalar value in a string field reached the service's
  ``str()`` coercion and was STORED (``counterparty_name`` as a dict
  landed as the literal ``"{'nested': 'dict'}"``).

The fix: strict DRF serializers at the two POST boundaries — unknown
keys refused with the typed ``coverage_unknown_field`` vocabulary,
non-scalars refused before the service's own domain validation (which
stays the single source of truth for the domain rules — the
serializer is the boundary guard, §3 decision 6).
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


def _evidence_url(org_id: Any, return_id: Any) -> str:
    return (
        f"/api/v1/{org_id}/peppol/invoice-now-coverage/evidence/"
        f"?return_id={return_id}"
    )


VALID_DECLARE = {
    "direction": "INWARD",
    "channel": "NON_PEPPOL",
    "document_type": "INVOICE",
    "document_ref": "SUP-BILL-P286",
    "document_date": "2026-02-18",
    "counterparty_name": "P286 Supply Pte Ltd",
    "counterparty_uen": "531678901Y",
    "supply_type": "STANDARD_RATED",
    "net_amount": "1000.00",
    "gst_amount": "70.00",
    "evidence_ref": "AP-RECEIPT-P286",
    "submitted_at": "2026-02-20T10:00:00+08:00",
}


class TestTheDeclarationBoundary:
    def test_f1_an_unknown_key_refuses_typed(
        self,
        auth_client: Any,
        test_organisation: Any,
        coverage_return: Any,
    ) -> None:
        """The typo exhibit: ``documentdate`` (the missing underscore)
        must be REFUSED — the pre-P286 boundary dropped it silently and
        the declaration landed with the default (wrong statutory
        evidence, 201 over a typo)."""
        payload = {**VALID_DECLARE, "documentdate": "2026-02-19"}
        resp = auth_client.post(
            _url(test_organisation.id, coverage_return.id),
            data=payload,
            format="json",
        )
        assert resp.status_code == 400, resp.content
        code = resp.json().get("error", {}).get("code")
        assert code == "coverage_unknown_field", (
            f"the unknown key refuses with the typed vocabulary (got {code!r})"
        )

    def test_f1b_a_non_scalar_string_field_refuses_typed(
        self,
        auth_client: Any,
        test_organisation: Any,
        coverage_return: Any,
    ) -> None:
        """The type-confusion exhibit: ``counterparty_name`` as a dict
        must be REFUSED — the pre-P286 ``str()`` coercion stored the
        literal ``"{'nested': 'dict'}"`` as the counterparty's name."""
        payload = {
            **VALID_DECLARE,
            "counterparty_name": {"nested": "dict"},
        }
        resp = auth_client.post(
            _url(test_organisation.id, coverage_return.id),
            data=payload,
            format="json",
        )
        assert resp.status_code == 400, resp.content
        code = resp.json().get("error", {}).get("code")
        assert code == "coverage_invalid_field_type", (
            f"the non-scalar refusal is typed (got {code!r})"
        )

    def test_f1c_the_valid_declaration_still_lands(
        self,
        auth_client: Any,
        test_organisation: Any,
        coverage_return: Any,
    ) -> None:
        """The non-regression row: the P249 valid shape lands unchanged
        (the boundary guard refuses the wrong, never the right)."""
        resp = auth_client.post(
            _url(test_organisation.id, coverage_return.id),
            data=VALID_DECLARE,
            format="json",
        )
        assert resp.status_code == 201, resp.content
        body = resp.json()["coverage_document"]
        assert body["document_ref"] == "SUP-BILL-P286"
        assert body["evidence_ref"] == "AP-RECEIPT-P286"


class TestTheManualEvidenceBoundary:
    def test_f1d_an_unknown_key_refuses_typed(
        self,
        auth_client: Any,
        test_organisation: Any,
        coverage_return: Any,
    ) -> None:
        """The evidence-upgrade seam carries the same boundary guard:
        an unknown key refuses with the typed vocabulary."""
        # declare a DECLARED row first (the evidence upgrade's target)
        resp = auth_client.post(
            _url(test_organisation.id, coverage_return.id),
            data={
                k: v
                for k, v in VALID_DECLARE.items()
                if k not in ("evidence_ref", "submitted_at")
            },
            format="json",
        )
        assert resp.status_code == 201, resp.content

        resp = auth_client.post(
            _evidence_url(test_organisation.id, coverage_return.id),
            data={
                "direction": "INWARD",
                "document_type": "INVOICE",
                "document_ref": "SUP-BILL-P286",
                "evidence_ref": "AP-RECEIPT-UPGRADED",
                "submitted_at": "2026-02-21T10:00:00+08:00",
                "evidenceRef": "the-typo-key",
            },
            format="json",
        )
        assert resp.status_code == 400, resp.content
        code = resp.json().get("error", {}).get("code")
        assert code == "coverage_unknown_field", (
            f"the unknown key refuses with the typed vocabulary (got {code!r})"
        )
