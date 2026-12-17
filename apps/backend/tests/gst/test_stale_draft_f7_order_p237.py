"""P237 / Leg A (W11 — the standing register's stale-DRAFT-F7 gate
order; the plan: ``docs/REMEDIATION_PLAN_2026-12-17_P237.md``).

The pre-fix posture (confirmed at source, session 488):

- ``file_return``'s STATUS gate answers a DRAFT F7 with the generic
  code-less "compute the return first" refusal BEFORE the F7-expiry
  gate ever runs — a DRAFT F7 one day past its 14-day window sends
  the operator to COMPUTE a request IRAS has already deleted, and
  the expiry truth surfaces only one gate deeper (after the wasted
  compute). The P231 b1 family pins the COMPUTED-stale shape
  (``f7_request_expired``); NO test pins the DRAFT-stale order —
  this file's RED row does.

The fix this wave (the W11 gate-order redesign): the F7-expiry
gate moves INSIDE the status block, after the FILED/AMENDED and
EXPIRED branches, before the generic compute-first raise — the
expiry truth precedes the compute remedy for every unfiled status
(DRAFT/COMPUTED/REVIEWED alike). The fresh-DRAFT control keeps
the honest compute-first copy (the request is live; computing it
is the right next step).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone as dj_timezone

from apps.core.models import AppUser, GSTReturn, Organisation
from apps.gst.services import GSTReturnService

pytestmark = pytest.mark.django_db

# the p111 fixture shape (the derived-box CHECKs hold at FILED)
_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


def _filed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
    """A FILED F5 (direct ORM — the F7's period substrate)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=28),
        status="FILED",
        filing_declaration={"amendments": []},
        **_FILED_BOXES,
    )


def _draft_f7(org: Organisation, source: GSTReturn, due: date) -> GSTReturn:
    """A DRAFT F7 for the source period (never computed — the stale
    DRAFT is the shape under test)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F7",
        period_start=source.period_start,
        period_end=source.period_end,
        filing_due_date=due,
        status="DRAFT",
    )


def _file(org: Organisation, row: GSTReturn, actor: AppUser) -> GSTReturn:
    return GSTReturnService.file_return(
        org_id=org.id,
        return_id=row.id,
        filed_by_id=actor.id,
        filing_reference="IRAS-P237-W11",
    )


@pytest.fixture
def jan_filed(test_organisation: Organisation) -> GSTReturn:
    return _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))


class TestTheStaleDraftOrderP237:
    def test_w11_a_stale_draft_f7_refuses_with_the_typed_expiry(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """THE RED row: a DRAFT F7 one day past its window answers
        the TYPED ``f7_request_expired`` — the expiry truth, never
        the generic compute-first deferral (the operator must not
        compute a request IRAS has already deleted)."""
        stale = _draft_f7(
            test_organisation, jan_filed, dj_timezone.localdate() - timedelta(days=1)
        )
        with pytest.raises(Exception) as raised:
            _file(test_organisation, stale, test_user)
        assert getattr(raised.value, "code", None) == "f7_request_expired", (
            "the stale DRAFT F7 must refuse with the typed expiry code — "
            "the pre-fix order answered the generic compute-first refusal "
            "first (the W11 wrinkle)"
        )

    def test_w11_the_fresh_draft_control_keeps_the_compute_remedy(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The control: a FRESH DRAFT F7 (inside its window) still
        refuses with the generic compute-first copy — the request is
        live, computing it IS the honest remedy; the reorder must not
        swallow the fresh-DRAFT branch."""
        fresh = _draft_f7(
            test_organisation, jan_filed, dj_timezone.localdate() + timedelta(days=13)
        )
        with pytest.raises(Exception) as raised:
            _file(test_organisation, fresh, test_user)
        message = str(raised.value)
        assert "compute the return first" in message, (
            "the fresh DRAFT keeps the compute-first remedy copy"
        )
        assert getattr(raised.value, "code", None) != "f7_request_expired"

    def test_w11_the_computed_stale_shape_is_unchanged(
        self, test_organisation: Organisation, jan_filed: GSTReturn, test_user: AppUser
    ) -> None:
        """The P231 b1 shape (COMPUTED stale F7 → the typed expiry)
        rides unchanged through the reorder — the standing row's own
        proof, restated here as the leg's regression control."""
        stale = _draft_f7(
            test_organisation, jan_filed, dj_timezone.localdate() - timedelta(days=1)
        )
        stale.status = "COMPUTED"
        stale.computed_at = dj_timezone.now()
        stale.save(update_fields=["status", "computed_at"])
        with pytest.raises(Exception) as raised:
            _file(test_organisation, stale, test_user)
        assert getattr(raised.value, "code", None) == "f7_request_expired"
