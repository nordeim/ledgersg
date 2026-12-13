"""P176 / Leg D — audit 1's H-03 residuals: the filing-reference
statutory pair (the API boundary half).

Audit 1's H-03 ("FILED is self-attested and undisclosed") landed its
disclosure legs across P145–P151 (the boundary copy, the confirmation
dialog, the receipt card, the structured declaration with the myTax
confirmation field). The two deferred sub-items (validated at source
this session — both genuinely absent):

- ``filing_reference`` is OPTIONAL at the API boundary
  (``GSTReturnFileSerializer``: ``required=False, allow_blank=True``)
  — an operator can file with NO myTax acknowledgement reference at
  all, and the FILED record's ``iras_confirmation`` lands empty
  (``return_service.py:946``: ``filing_reference or ""``). IRAS
  e-filing ALWAYS yields an acknowledgement reference — recording it
  is the statutory evidence the P151 declaration promised (the
  receipt card's own copy tells the filer to copy it).
- The web dialog's label even says "(optional)" — the product surface
  actively instructs the operator the evidence is disposable.

The contract this file pins (RED first, then GREEN):

- the API boundary REFUSES a filing with no reference (a 400 naming
  the field — the typed-error doctrine, the P17 contract-batch shape);
- the API boundary REFUSES a blank reference (``""`` — the
  allow_blank hole);
- a filing WITH a reference still files (the honest guard — the
  contract change never blocks the compliant path);
- the SERVICE signature keeps ``str | None`` (internal callers and
  the test corpus construct filings directly; the API boundary is the
  operator-facing contract where the statutory evidence bites — the
  source pin).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from apps.core.models import GSTReturn
from tests.conftest import get_auth_token

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser, Organisation

pytestmark = pytest.mark.django_db


def _auth(client, user):
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {get_auth_token(user)}")
    return client


def _computed_return(organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org_id=organisation.id,
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="COMPUTED",
        box1_std_rated_supplies=Decimal("1000.00"),
        box4_total_supplies=Decimal("1000.00"),
        box6_output_tax=Decimal("90.00"),
        box8_net_gst=Decimal("90.00"),
        box13_total_revenue=Decimal("1000.00"),
        box18_net_gst_copy=Decimal("90.00"),
        box20_total_tax=Decimal("90.00"),
    )


class TestTheFilingReferenceIsRequiredAtTheApiBoundary:
    def test_a_missing_reference_is_a_400(self, api_client, test_organisation, test_user) -> None:
        """Today: accepted and FILED with an empty ``iras_confirmation``
        — the statutory evidence silently discarded. The RED row."""
        _auth(api_client, test_user)
        ret = _computed_return(test_organisation)
        url = f"/api/v1/{test_organisation.id}/gst/returns/{ret.id}/file/"
        response = api_client.post(url, {}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"a filing with no reference must 400 naming the field, got "
            f"{response.status_code}: {getattr(response, 'data', None)}"
        )
        body = str(getattr(response, "data", "")).lower()
        assert "filing_reference" in body, (
            "the 400 names the field (the typed-error doctrine)"
        )
        ret.refresh_from_db()
        assert ret.status == "COMPUTED", "the return was NOT filed (the refusal)"

    def test_a_blank_reference_is_a_400(self, api_client, test_organisation, test_user) -> None:
        """The ``allow_blank`` hole: ``""`` is not an acknowledgement."""
        _auth(api_client, test_user)
        ret = _computed_return(test_organisation)
        url = f"/api/v1/{test_organisation.id}/gst/returns/{ret.id}/file/"
        response = api_client.post(url, {"filing_reference": ""}, format="json")
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"blank is not an acknowledgement, got {response.status_code}"
        )

    def test_a_filing_with_a_reference_still_files(
        self, api_client: APIClient, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The honest guard: the compliant path (reference recorded)
        never changed — the e2e specs already file this shape."""
        _auth(api_client, test_user)
        ret = _computed_return(test_organisation)
        url = f"/api/v1/{test_organisation.id}/gst/returns/{ret.id}/file/"
        response = api_client.post(
            url, {"filing_reference": "P176-ACK-1"}, format="json"
        )
        assert response.status_code == status.HTTP_200_OK, (
            f"the compliant path files, got {response.status_code}: "
            f"{getattr(response, 'data', None)}"
        )
        ret.refresh_from_db()
        assert ret.status == "FILED"
        assert ret.iras_confirmation == "P176-ACK-1"


class TestTheServiceKeepsTheProgrammaticSeam:
    def test_the_service_signature_keeps_the_none_default(self) -> None:
        """The service seam pin: internal/programmatic callers and the
        test corpus construct filings directly — the API boundary is
        where the statutory evidence bites (the scope decision, named
        in the plan)."""
        import inspect

        from apps.gst.services.return_service import GSTReturnService

        signature = inspect.signature(GSTReturnService.file_return)
        param = signature.parameters.get("filing_reference")
        assert param is not None, "the service keeps the parameter"
        assert param.default is None, (
            "the service default stays None (the programmatic seam — "
            "the requirement lives at the API boundary)"
        )
