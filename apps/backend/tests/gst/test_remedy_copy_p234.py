"""P234 / Leg A — the remedy-copy family (the fresh-eyes audit's
Y1/Y2; the plan:
``docs/REMEDIATION_PLAN_2026-12-16_P234.md``).

The pre-fix posture (confirmed at source this session):

- P233 closed the EXPIRED tombstone's RESURRECTION at every seam,
  but the refusals the closure leaves behind advertise remedies
  that are DEAD ENDS on a tombstone row:

  - ``generate_f5``'s widened gate reuses the FILED/AMENDED message
    verbatim ("the filed return is the statutory record and is
    immutable. Use the amendment flow to correct it") — but the
    tombstone was never FILED, and ``request_f7`` on the EXPIRED
    row itself refuses (the source must be FILED/AMENDED), so "the
    amendment flow" pointed at the tombstone is a dead end. The
    P233 plan's B1 promised the message would name the honest
    remedy (the successor F7 / the fresh request on the FILED
    source); the code COMMENT documents it, the MESSAGE does not.

  - ``file_return``'s generic status branch tells an EXPIRED row to
    "compute the return first (POST … the generation seam)" — but
    ``generate_f5`` now refuses EXPIRED, so the advertised path
    dead-ends at the immutable refusal. This is the exact
    remedy-chain residue class the P233 Z1 finding condemned ("the
    P232 remedy chain itself advertises the path"), on the file
    seam.

The fix this wave: both seams branch EXPIRED to its own typed
refusal — ``return_expired_immutable`` (the compute seam) and
``return_expired_unfileable`` (the file seam) — whose copy names
the successor F7 as the period's live request and the fresh-request
path on the FILED source, never the dead remedies. The FILED/AMENDED
contracts are unchanged (the r3/r4 controls).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

import pytest
from django.utils import timezone as dj_timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ImmutabilityError, ValidationError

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
    through the service seam — the P233 e-family's own fixture)."""
    first = GSTReturnService.request_f7(
        org_id=org.id,
        return_id=source.id,
        reason="the request that will expire unfiled",
    )
    first.filing_due_date = dj_timezone.localdate() - timedelta(days=1)
    first.save(update_fields=["filing_due_date"])
    # the retirement trigger: the re-request tombstones the dead row
    # and mints the successor
    GSTReturnService.request_f7(
        org_id=org.id,
        return_id=source.id,
        reason="the fresh request that retires the first",
    )
    first.refresh_from_db()
    assert first.status == "EXPIRED", "the substrate: the P232 tombstone"
    return first


class TestExpiredRemedyCopyP234:
    def test_r1_the_compute_seam_names_the_honest_remedy(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """THE copy-fidelity contract (Y1): the EXPIRED refusal at the
        compute seam carries its own typed code
        (``return_expired_immutable``) and names the honest remedy —
        the successor F7 / the fresh request on the FILED source —
        NEVER "the amendment flow" (the dead end on a tombstone row:
        ``request_f7`` refuses non-FILED/AMENDED sources). Pre-fix:
        the FILED/AMENDED message fires verbatim."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        expired = _expired_f7(test_organisation, jan)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.generate_f5(
                org_id=test_organisation.id,
                return_id=expired.id,
                force_recalculate=True,
            )
        assert raised.value.code == "return_expired_immutable", (
            "the tombstone's compute-seam refusal is its own typed code"
        )
        message = str(raised.value)
        assert "EXPIRED" in message, "the refusal names the tombstone status"
        assert "successor" in message.lower(), (
            "the copy names the successor F7 as the period's live request"
        )
        assert "amendment flow" not in message.lower(), (
            "the tombstone's refusal never advertises the amendment flow — "
            "request_f7 on the EXPIRED row is a dead end"
        )

    def test_r2_the_file_seam_names_the_honest_remedy(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """THE file-seam contract (Y2): an EXPIRED row at
        ``file_return`` carries its own typed code
        (``return_expired_unfileable``) and names the successor/fresh-
        request remedy — NEVER "compute the return first" (the dead
        path post-P233: ``generate_f5`` refuses EXPIRED). Pre-fix: the
        generic status branch's copy fires."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        expired = _expired_f7(test_organisation, jan)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=expired.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P234-TOMBSTONE",
            )
        assert raised.value.code == "return_expired_unfileable", (
            "the tombstone's file-seam refusal is its own typed code"
        )
        message = str(raised.value)
        assert "EXPIRED" in message, "the refusal names the tombstone status"
        assert "successor" in message.lower(), (
            "the copy names the successor F7 as the period's live request"
        )
        assert "compute the return first" not in message.lower(), (
            "the tombstone's file refusal never advertises the compute "
            "path — generate_f5 refuses EXPIRED (the P233 closure)"
        )

    def test_r3_the_control_a_filed_f5_keeps_the_amendment_remedy(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """The FILED control at the compute seam: the amendment flow IS
        the honest remedy for a FILED record — the existing copy rides
        unchanged, now under the typed 409 ``return_filed_immutable``
        code (P333 / Wave E1 — pre-P333: the default
        ``validation_error`` code)."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        with pytest.raises(ImmutabilityError) as raised:
            GSTReturnService.generate_f5(
                org_id=test_organisation.id,
                return_id=jan.id,
                force_recalculate=True,
            )
        assert raised.value.code == "return_filed_immutable", (
            "the FILED/AMENDED refusal carries its own typed code (P333 E1)"
        )
        assert "amendment flow" in str(raised.value).lower(), (
            "the FILED record's honest remedy is the amendment flow — "
            "unchanged"
        )

    def test_r4_the_control_a_filed_f5_keeps_the_f7_request_remedy(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """The FILED control at the file seam (the unchanged
        contract): ``return_already_filed`` keeps the F7-request
        remedy copy for FILED/AMENDED records."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=jan.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P234-CONTROL",
            )
        assert raised.value.code == "return_already_filed", (
            "the FILED/AMENDED file-seam refusal keeps its typed code"
        )
        assert "request-f7" in str(raised.value), (
            "the FILED record's file refusal keeps the F7-request remedy"
        )
