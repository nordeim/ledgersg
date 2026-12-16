"""P235 / Leg A — the tombstone-seams family (the fresh-eyes audit's
W1/W2/W8; the plan:
``docs/REMEDIATION_PLAN_2026-12-17_P235.md``).

The pre-fix posture (confirmed at source this session):

- The P234 remedy-truth sweep closed the EXPIRED tombstone's
  dead-end copy at the compute and file seams — but two seams
  were missed:

  - ``pay_return``'s non-FILED refusal tells an EXPIRED row to
    "file the return first: POST /gst/returns/{id}/file/" — but
    ``file_return`` refuses the tombstone with
    ``return_expired_unfileable`` (P234's own closure): the
    advertised remedy is unreachable on a tombstone (the exact
    Y1/Y2 class, one seam short). The copy's URL also omits the
    ``/api/v1/{org_id}`` prefix every other seam message carries.

  - ``declare_incidental_exempt``'s immutable window refuses only
    ("FILED", "AMENDED"): a computed-then-expired F7 tombstone
    with a live box3-minus-reg33 pool PASSES the gate and the
    reg 29(3) write lands (``exempt_incidental_supplies`` + a
    post-retirement notes append) — a violation of the P233
    terminality doctrine (the Y6 class on an unwidened seam).

- The P234 EXPIRED copies say "the period's FILED record" while
  ``request_f7`` accepts FILED **or AMENDED** sources (W8 — the
  copy names one remedy where two exist).

The fix this wave: the pay seam branches EXPIRED to its own typed
refusal (``return_expired_unpayable``) naming the FILED statutory
record as the pay seam; the declare seam branches EXPIRED to its
own typed refusal (``return_expired_undeclarable``) BEFORE the
pool check; both P234 copies widen to "FILED/AMENDED record". The
FILED/DRAFT contracts are unchanged (the t2/t3/t5 controls).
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

# the fixture figures (the p234 shape): satisfy the derived-box
# CHECKs at non-DRAFT status — box4 = box1+2+3, box8 = box6-box7,
# box18 = box8, box20 = 18+19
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
    through the service seam — the p233/p234 fixtures' own shape)."""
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


def _pooled_expired_f7(org: Organisation, source: GSTReturn) -> GSTReturn:
    """A computed-then-expired F7 tombstone with a LIVE reg-29(3)
    pool (box3 5,000, reg33 0 — the pool the W2 finding's write
    needs). The boxes land via direct ORM while the row is DRAFT
    (the compute seam refuses EXPIRED post-P233 — the fixture's own
    escape, documented here), then the real retirement flow
    tombstones the row."""
    first = GSTReturnService.request_f7(
        org_id=org.id,
        return_id=source.id,
        reason="the request that will carry the pool and expire",
    )
    # the derived-box CHECKs bind at non-DRAFT status: the box
    # family is set consistently (box4 = box1 + box2 + box3)
    GSTReturn.objects.filter(id=first.id).update(
        box1_std_rated_supplies=Decimal("0.0000"),
        box2_zero_rated_supplies=Decimal("0.0000"),
        box3_exempt_supplies=Decimal("5000.0000"),
        box4_total_supplies=Decimal("5000.0000"),
        exempt_reg33_supplies=Decimal("0.0000"),
        status="COMPUTED",
    )
    first.refresh_from_db()
    first.filing_due_date = dj_timezone.localdate() - timedelta(days=1)
    first.save(update_fields=["filing_due_date"])
    GSTReturnService.request_f7(
        org_id=org.id,
        return_id=source.id,
        reason="the fresh request that retires the pooled one",
    )
    first.refresh_from_db()
    assert first.status == "EXPIRED", "the substrate: the pooled tombstone"
    assert (first.box3_exempt_supplies or Decimal("0")) > (
        first.exempt_reg33_supplies or Decimal("0")
    ), "the substrate: the live pool (box3 > reg33)"
    return first


class TestThePaySeamP235:
    def test_t1_the_tombstone_refusal_names_the_honest_remedy(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """W1 — the pay seam's EXPIRED refusal is its OWN typed code
        (``return_expired_unpayable``) naming the honest remedy (the
        payment rides the period's FILED statutory record — the
        FILED/AMENDED F5's own id; the successor F7 once it files),
        NEVER "file the return first" (the dead path post-P234:
        ``file_return`` refuses the tombstone). Pre-fix: the generic
        non-FILED copy fires."""
        jan = _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))
        expired = _expired_f7(test_organisation, jan)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.pay_return(
                org_id=test_organisation.id,
                return_id=expired.id,
                actor_id=test_user.id,
                payment_date=dj_timezone.localdate(),
                payment_amount=Decimal("100.00"),
                payment_reference="IRAS-P235-TOMBSTONE",
            )
        assert raised.value.code == "return_expired_unpayable", (
            "the tombstone's pay-seam refusal is its own typed code"
        )
        message = str(raised.value)
        assert "EXPIRED" in message, "the refusal names the tombstone status"
        assert "FILED" in message, (
            "the copy names the FILED statutory record as the pay seam"
        )
        assert "successor" in message.lower(), (
            "the copy names the successor F7 as the period's live request"
        )
        assert "file the return first" not in message.lower(), (
            "the tombstone's pay refusal never advertises the filing "
            "path — file_return refuses EXPIRED (the P234 closure)"
        )

    def test_t2_the_control_a_filed_unpaid_f5_still_records(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """The FILED control (the unchanged happy path): a FILED
        unpaid F5 records the settlement evidence — the EXPIRED
        branch never broke the live contract."""
        jan = _filed_f5(test_organisation, date(2026, 2, 1), date(2026, 2, 28))
        assert jan.paid_at is None, "the substrate: the unpaid record"
        paid = GSTReturnService.pay_return(
            org_id=test_organisation.id,
            return_id=jan.id,
            actor_id=test_user.id,
            payment_date=dj_timezone.localdate(),
            payment_amount=Decimal("900.00"),
            payment_reference="IRAS-P235-FILED",
        )
        assert paid.paid_at is not None, "the payment records on the FILED row"
        assert paid.payment_reference == "IRAS-P235-FILED"

    def test_t3_the_generic_branch_carries_the_full_route(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """W1's sibling — the generic (non-tombstone) refusal's URL
        carries the ``/api/v1/{org_id}`` prefix every other seam
        message carries (the house route template). Pre-fix: the URL
        reads ``/gst/returns/{id}/file/`` (the prefix omitted)."""
        draft = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 3, 1),
            period_end=date(2026, 3, 31),
            filing_due_date=date(2026, 4, 28),
            status="DRAFT",
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.pay_return(
                org_id=test_organisation.id,
                return_id=draft.id,
                actor_id=test_user.id,
                payment_date=dj_timezone.localdate(),
                payment_amount=Decimal("100.00"),
                payment_reference="IRAS-P235-DRAFT",
            )
        message = str(raised.value)
        assert "file the return first" in message.lower(), (
            "the DRAFT refusal keeps its honest remedy (the filing "
            "path IS live for a DRAFT row)"
        )
        assert "/api/v1/{org_id}/gst/returns/{id}/file/" in message, (
            "the copy carries the full route template — the "
            "/api/v1/{org_id} prefix every other seam message carries"
        )


class TestTheDeclareSeamP235:
    def test_t4_the_tombstone_refuses_the_reg293_declaration(
        self,
        test_organisation: Organisation,
    ) -> None:
        """W2 — the terminality violation closed: a computed-then-
        expired F7 tombstone with a LIVE pool (box3 5,000 > reg33 0)
        REFUSES the reg 29(3) declaration with its own typed code
        (``return_expired_undeclarable``) — NEVER the write landing
        (the pre-fix posture: the window admits EXPIRED and the
        exempt_incidental_supplies write + the post-retirement notes
        append land on the tombstone)."""
        jan = _filed_f5(test_organisation, date(2026, 4, 1), date(2026, 4, 30))
        tombstone = _pooled_expired_f7(test_organisation, jan)
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.declare_incidental_exempt(
                org_id=test_organisation.id,
                return_id=tombstone.id,
                value=Decimal("1000.00"),
                reason="interest income, no dedicated staff (para 9.2(b))",
            )
        assert raised.value.code == "return_expired_undeclarable", (
            "the tombstone's declare-seam refusal is its own typed code"
        )
        message = str(raised.value)
        assert "EXPIRED" in message, "the refusal names the tombstone status"
        assert "successor" in message.lower(), (
            "the copy names the successor F7 as the period's live request"
        )
        tombstone.refresh_from_db()
        assert tombstone.exempt_incidental_supplies == Decimal("0.0000"), (
            "the write never landed on the tombstone (the column "
            "default is untouched)"
        )
        assert "reg 29(3) incidental-exempt declaration" not in (
            tombstone.notes or ""
        ), "the post-retirement notes append never landed either"

    def test_t5_the_control_a_filed_record_still_refuses(
        self,
        test_organisation: Organisation,
    ) -> None:
        """The FILED control (the unchanged contract): the filed
        record refuses the declaration with ``return_filed_immutable``
        — the P156-era gate rides unchanged. The pool boxes ride the
        row's INSERT (a FILED row is never mutated by the fixture —
        the immutability trigger refuses any non-sanctioned write)."""
        jan = GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 5, 1),
            period_end=date(2026, 5, 31),
            filing_due_date=date(2026, 6, 28),
            status="FILED",
            filing_declaration={"amendments": []},
            box1_std_rated_supplies=Decimal("10000.0000"),
            box2_zero_rated_supplies=Decimal("0.0000"),
            box3_exempt_supplies=Decimal("5000.0000"),
            box4_total_supplies=Decimal("15000.0000"),
            box6_output_tax=Decimal("900.0000"),
            box8_net_gst=Decimal("900.0000"),
            box18_net_gst_copy=Decimal("900.0000"),
            box20_total_tax=Decimal("900.0000"),
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.declare_incidental_exempt(
                org_id=test_organisation.id,
                return_id=jan.id,
                value=Decimal("1000.00"),
                reason="the filed record refuses the declaration",
            )
        assert raised.value.code == "return_filed_immutable", (
            "the FILED contract rides unchanged"
        )


class TestTheCopyPrecisionP235:
    def test_t6_the_p234_copies_name_the_filed_amended_record(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """W8 — the copy-precision widen: both P234 EXPIRED refusals
        (the compute seam's ``return_expired_immutable`` and the file
        seam's ``return_expired_unfileable``) name the "FILED/AMENDED
        record" as the fresh-request source — ``request_f7`` accepts
        BOTH sources (the AMENDED path works; the copy named one
        remedy where two exist). Pre-fix: the copies say "FILED
        record". The assertion reads the RENDERED messages (the
        source's string-literal concatenation splits the phrase)."""
        jan = _filed_f5(test_organisation, date(2026, 6, 1), date(2026, 6, 30))
        expired = _expired_f7(test_organisation, jan)

        with pytest.raises(ValidationError) as compute_raised:
            GSTReturnService.generate_f5(
                org_id=test_organisation.id,
                return_id=expired.id,
                force_recalculate=True,
            )
        assert "FILED/AMENDED record" in str(compute_raised.value), (
            "the compute seam's refusal names the FILED/AMENDED record "
            "— request_f7 accepts both sources (the W8 widen)"
        )

        with pytest.raises(ValidationError) as file_raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=expired.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P235-W8",
            )
        assert "FILED/AMENDED record" in str(file_raised.value), (
            "the file seam's refusal names the FILED/AMENDED record — "
            "request_f7 accepts both sources (the W8 widen)"
        )
