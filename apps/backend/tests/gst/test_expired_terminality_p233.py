"""P233 / Leg A — the EXPIRED-terminality family (the fresh-eyes
audit's Medium; the plan:
``docs/REMEDIATION_PLAN_2026-12-16_P233.md``).

The pre-fix posture (confirmed at source this session):

- The P232 ``EXPIRED`` tombstone ("the IRAS deleted-request
  semantics — never a row DELETE, never a resurrection path") is
  resurrectable through the FORCE-RECOMPUTE seam:
  ``generate_f5``'s immutability gate refuses only FILED/AMENDED;
  an EXPIRED row falls to the force branch and the compute path
  writes ``status = "COMPUTED"`` — the tombstone un-dies. The P232
  remedy chain itself advertises the path: the expired filing
  refusal says "compute the return first", the next refusal says
  "use force_recalculate".
- Two harms: (a) with a successor minted (the normal
  post-retirement state) the resurrecting UPDATE violates
  ``uq_gst_return_f7_active`` → unhandled ``IntegrityError`` → 500
  (the crash class this wave family exists to close); (b) without
  one, the full un-death chain is walkable: force-compute → extend
  (COMPUTED is ACTIVE) → file — a request IRAS "deleted" files as
  a live correction.

The fix this wave: ``generate_f5``'s immutable-status family widens
to ``("FILED", "AMENDED", "EXPIRED")`` — the tombstone joins the
statutory-record family; the P14/C-2 pre-filing refresh contract
(DRAFT/COMPUTED/REVIEWED) is unchanged.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone as dj_timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

# the fixture figures (the p231/p232 shape): satisfy the derived-box
# CHECKs at FILED — box4 = box1+2+3, box8 = box6-box7, box18 = box8,
# box20 = 18+19
_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


def _filed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
    """A FILED F5 (direct ORM — the generation/filing path is not
    under test; the period row is the substrate)."""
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


def _expired_f7(org: Organisation, source: GSTReturn) -> GSTReturn:
    """An EXPIRED F7 tombstone (the P232 retirement flow, driven
    through the service seam: request → the window closes → the
    re-request retires the dead row and mints the successor)."""
    first = GSTReturnService.request_f7(
        org_id=org.id,
        return_id=source.id,
        reason="the request that will expire unfiled",
    )
    first.filing_due_date = dj_timezone.localdate() - timedelta(days=1)
    first.save(update_fields=["filing_due_date"])
    # the retirement trigger: the re-request tombstones the dead row
    GSTReturnService.request_f7(
        org_id=org.id,
        return_id=source.id,
        reason="the fresh request that retires the first",
    )
    first.refresh_from_db()
    assert first.status == "EXPIRED", "the substrate: the P232 tombstone"
    return first


class TestExpiredTerminalityP233:
    def test_e1_the_force_recompute_resurrection_is_refused(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """THE terminality contract: ``generate_f5`` with
        ``force_recalculate=True`` on an EXPIRED row → the typed
        immutable-status refusal naming 'EXPIRED'. Pre-fix: the row
        un-dies to COMPUTED (and, with a successor minted, the
        resurrection UPDATE violates ``uq_gst_return_f7_active`` →
        the unhandled-500 crash class)."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        expired = _expired_f7(test_organisation, jan)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.generate_f5(
                org_id=test_organisation.id,
                return_id=expired.id,
                force_recalculate=True,
            )
        message = str(raised.value)
        assert "EXPIRED" in message, "the refusal must name the tombstone status honestly"
        assert "immutable" in message.lower()
        expired.refresh_from_db()
        assert expired.status == "EXPIRED", "the tombstone stays dead — never a resurrection path"

    def test_e2_the_plain_recompute_is_refused_too(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """The same gate covers the non-forced branch: an EXPIRED row
        without force → the SAME immutable-status refusal (never the
        "use force_recalculate" remedy that advertises the
        resurrection path)."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        expired = _expired_f7(test_organisation, jan)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.generate_f5(
                org_id=test_organisation.id,
                return_id=expired.id,
                force_recalculate=False,
            )
        message = str(raised.value)
        assert "EXPIRED" in message
        assert "immutable" in message.lower()
        assert "force" not in message.lower(), (
            "the tombstone's refusal never advertises the force remedy"
        )

    def test_e3_the_control_a_reviewed_f5_still_force_recomputes(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """The doctrine's honest scope (the P14/C-2 contract,
        unchanged): a PRE-FILING row (REVIEWED) force-recomputes —
        the terminality gate widens the statutory-record family only."""
        ret = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="REVIEWED",
        )
        result = GSTReturnService.generate_f5(
            org_id=test_organisation.id,
            return_id=ret.id,
            force_recalculate=True,
        )
        assert result.status == "COMPUTED", (
            "the pre-filing refresh contract holds for REVIEWED rows"
        )

    def test_e4_the_successor_world_stays_consistent(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """After the refused resurrection, the period's successor F7
        remains the ONLY ACTIVE F7 (the P231 unique holds; the
        tombstone stays EXPIRED and visible in the lister — the
        honest history)."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        expired = _expired_f7(test_organisation, jan)
        # the resurrection attempt (refused by e1's gate)
        with pytest.raises(ValidationError):
            GSTReturnService.generate_f5(
                org_id=test_organisation.id,
                return_id=expired.id,
                force_recalculate=True,
            )
        active = GSTReturn.objects.filter(
            org=test_organisation,
            return_type="F7",
            status__in=("DRAFT", "COMPUTED", "REVIEWED"),
        )
        assert active.count() == 1, "the successor is the period's only ACTIVE F7"
        successor = active.first()
        assert successor is not None
        assert successor.revision_no == 2
        tombstone = GSTReturn.objects.filter(id=expired.id).first()
        assert tombstone is not None
        assert tombstone.status == "EXPIRED"
