"""
P273 (session 552): the coverage position's filed-period
pre-disclosure — the additive ``return.status`` member.

The write seam's UI arm (the CoverageDialog's declaration form) needs
the return's OWN status to gate the form on the immutable family
(FILED/AMENDED/EXPIRED — the family the POST refuses with
``coverage_period_filed``): pre-P273 the operator filled the whole
form and learned the refusal only at submit. The additive member
closes the pre-disclosure gap — the typed refusal stays the backend's
own guard (the UI disclosure is additive, never a bypass).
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


def test_the_open_return_discloses_its_status(
    auth_client: Any, test_organisation: Any, test_user: Any, coverage_return: Any
) -> None:
    """The additive ``return.status`` member — the open return's own
    status (DRAFT, the fixture default) beside the period members, so
    the dialog can gate the declaration form on the immutable family
    BEFORE the operator types (the pre-disclosure honesty)."""
    resp = auth_client.get(
        _url(test_organisation.id, coverage_return.id), format="json"
    )
    assert resp.status_code == 200
    body = resp.json()
    # the additive member: the period's own shape carries the status
    assert body["return"]["status"] == "DRAFT"
    # the standing period members hold unchanged
    assert body["return"]["period_start"] == "2026-01-01"
    assert body["return"]["period_end"] == "2026-03-31"
    assert body["return"]["filing_due_date"] == "2026-04-30"


def test_the_filed_return_discloses_the_immutable_family(
    auth_client: Any, test_organisation: Any, test_user: Any, coverage_return: Any
) -> None:
    """A FILED return's position read carries ``"FILED"`` — the
    dialog's gate pin. The coverage ledger for a filed period is the
    filed evidence (the P256/M02 doctrine the POST's own refusal
    names); the read discloses the family so the UI never presents an
    unactionable form over it."""
    coverage_return.status = "FILED"
    coverage_return.save(update_fields=["status"])

    resp = auth_client.get(
        _url(test_organisation.id, coverage_return.id), format="json"
    )
    assert resp.status_code == 200
    assert resp.json()["return"]["status"] == "FILED"
