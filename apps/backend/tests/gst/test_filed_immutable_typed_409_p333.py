"""P333 / Wave E1 — the FILED/AMENDED recompute refusal is the typed 409.

``generate_f5`` refused a FILED/AMENDED return with an untyped
``ValidationError`` → HTTP 400 + the default ``validation_error`` code,
while API_CLI_Usage_Guide.md documents a typed 409 for
``POST /gst/returns/{id}/?force=true`` ("A FILED/AMENDED return is
refused with a typed 409 — the statutory record is immutable") and
``common/exceptions.py`` defines ``ImmutabilityError`` (409) for exactly
this. The fix raises ``ImmutabilityError(code="return_filed_immutable")``
(the code the declaration seam's sibling refusal already carries); the
EXPIRED tombstone's refusal keeps its documented 400
``return_expired_immutable`` untouched.

Observable contract (the HTTP envelope, no mocks):
  E1-a  POST on a FILED return → 409, ``error.code == return_filed_immutable``
  E1-b  POST on an AMENDED return → the same 409 + code (with and without force)
  E1-c  POST on an EXPIRED tombstone → 400 ``return_expired_immutable`` (unchanged)
  E1-d  the statutory row is not mutated by the refused recompute
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone
from rest_framework import status

from apps.core.models import GSTReturn, Organisation

pytestmark = pytest.mark.django_db

# the derived-box identities the FILED CHECKs enforce (the P234 fixture shape)
_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


def _row(org: Organisation, return_status: str) -> GSTReturn:
    """A January 2026 F5 in the given statutory status (direct ORM —
    the period row is the substrate; the generation path is under test,
    not the filing path)."""
    return GSTReturn.objects.create(
        id=uuid.uuid4(),
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status=return_status,
        filed_at=timezone.now() if return_status in ("FILED", "AMENDED") else None,
        filing_declaration={"amendments": []},
        **_FILED_BOXES,
    )


def _recompute(auth_client: Any, row: GSTReturn, *, force: bool = False) -> Any:
    url = f"/api/v1/{row.org_id}/gst/returns/{row.id}/"
    if force:
        url += "?force=true"
    return auth_client.post(url, format="json")


class TestTheFiledRecomputeRefusalIsTheTyped409P333:
    def test_e1a_a_filed_return_refuses_the_recompute_with_409(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """THE exhibit: POST on a FILED F5 answers 409 with the typed
        ``return_filed_immutable`` (pre-fix: 400 ``validation_error``)."""
        filed = _row(test_organisation, "FILED")

        response = _recompute(auth_client, filed)

        assert response.status_code == status.HTTP_409_CONFLICT, (
            f"P333 E1-a: the FILED recompute must answer 409; got "
            f"{response.status_code} {getattr(response, 'data', None)!r}"
        )
        error = response.data["error"]
        assert error["code"] == "return_filed_immutable", error
        assert "immutable" in error["message"].lower()
        assert "amendment flow" in error["message"].lower(), (
            "the refusal keeps its honest remedy copy"
        )

    def test_e1b_an_amended_return_refuses_the_forced_recompute_with_409(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """The AMENDED arm under ``?force=true`` — the guide's own
        documented route — refuses with the same typed 409."""
        amended = _row(test_organisation, "AMENDED")

        response = _recompute(auth_client, amended, force=True)

        assert response.status_code == status.HTTP_409_CONFLICT, (
            f"P333 E1-b: the forced AMENDED recompute must answer 409; got "
            f"{response.status_code} {getattr(response, 'data', None)!r}"
        )
        assert response.data["error"]["code"] == "return_filed_immutable"

    def test_e1c_the_expired_tombstone_keeps_its_documented_400(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """The control: EXPIRED is NOT moved to 409 — the guide documents
        the 400 ``return_expired_immutable`` for the tombstone and it
        stays exactly as it was."""
        tombstone = _row(test_organisation, "EXPIRED")

        response = _recompute(auth_client, tombstone, force=True)

        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"P333 E1-c: the EXPIRED refusal keeps its 400; got {response.status_code}"
        )
        assert response.data["error"]["code"] == "return_expired_immutable"

    def test_e1d_the_refused_recompute_never_touches_the_statutory_row(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """The refused POST leaves the FILED row byte-identical: status,
        the filed boxes and the compute stamp are untouched."""
        filed = _row(test_organisation, "FILED")
        before = GSTReturn.objects.get(id=filed.id)

        response = _recompute(auth_client, filed, force=True)

        assert response.status_code == status.HTTP_409_CONFLICT
        after = GSTReturn.objects.get(id=filed.id)
        assert after.status == "FILED" == before.status
        assert after.box1_std_rated_supplies == before.box1_std_rated_supplies
        assert after.computed_at == before.computed_at
        assert after.filed_at == before.filed_at
