"""P325/Wave D — the file-time computed-label re-sourcing (this
session's own fresh-eyes find over the P324 seams, validated at
source): the file-time ``structured_overrides`` record's
``"computed"`` key and the notes' delta trail read
``computed_snapshot`` — the IN-ROW pre-override figures — which for
a REVIEWED row are the REVIEWED figures, not the compute's word.
The declaration's 21-box baseline block re-sourced to the persisted
snapshot at P324 (r5's N-2); the per-box file-time records kept the
mislabel — a confirming tender on a reviewed row carries
``computed: <the reviewed figure>`` under the "computed" word (the
same class r5's exhibit closed on the baseline).

The fix (docs/REMEDIATION_PLAN_2026-12-29_P325.md §1 D): both
readers re-source from the persisted snapshot (the same baseline the
declaration's computed_snapshot uses — the snapshot's box value when
present, the in-row figure for the legacy pre-rung row). The
divergent-tender lane stays the P319 refusal's own (the divergence
contract is that gate — filed vs REVIEWED — and its labels are
honest); the confirming tender's disclosure block keeps its in-row
"reviewed" word by design.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.core.models import (
    AppUser,
    GSTReturn,
    Organisation,
    Role,
    UserOrganisation,
)
from apps.gst.services.return_service import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db


def _reviewed_with_snapshot(
    email_domain: str = "p325d.test",
) -> tuple[AppUser, Organisation, GSTReturn]:
    """A REVIEWED return whose PERSISTED compute-time snapshot says
    Box 7 = 23.49 while the review overwrote the row to 18.00 — the
    confirming-tender scenario the fresh-eyes find exhibits (the
    file-time record's "computed" key must be the compute's word)."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"filer@{email_domain}",
        full_name="P325 D Filer",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
    )
    user.set_password("testpassword123")
    user.save()
    org = Organisation.objects.create(
        name=f"Re-src Org {email_domain}",
        uen=f"UEN{uuid.uuid4().hex[:8]}",
        gst_registered=False,
    )
    role = Role.objects.create(
        org=org, name="Owner", can_manage_org=True, can_file_gst=True,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    gst_return = GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="REVIEWED",
        reviewed_at=timezone.now(),
        reviewed_by_id=user.id,
        box1_std_rated_supplies=Decimal("1000.0000"),
        box6_output_tax=Decimal("90.0000"),
        box7_input_tax_claimable=Decimal("18.0000"),  # the REVIEWED figure
        box8_net_gst=Decimal("72.0000"),
        box4_total_supplies=Decimal("1000.0000"),
        box18_net_gst_copy=Decimal("72.0000"),
        box20_total_tax=Decimal("72.0000"),
        residual_input_tax=Decimal("9.0000"),
        apportionment_rate=61,
        apportioned_input_tax=Decimal("5.4900"),
        computed_at=timezone.now(),
        legacy_fallback_rows=0,
        # the PERSISTED compute-time snapshot (the v1.2.105 rung's own
        # column): the compute's word says Box 7 = 23.49
        computed_boxes_snapshot={
            "boxes": {"box7_input_tax_claimable": "23.4900"},
            "apportionment": {
                "residual_input_tax": "9.0000",
                "apportioned_input_tax": "5.4900",
                "apportionment_rate": 61,
            },
        },
    )
    return user, org, gst_return


class TestTheFileTimeComputedLabelP325:
    def test_d1_the_file_time_override_record_reads_the_persisted_computed(
        self,
    ) -> None:
        """D1: a CONFIRMING tender on a REVIEWED row (the only
        file-time override lane the P319 divergence gate leaves open)
        writes its structured record — whose "computed" key must read
        the PERSISTED snapshot's value (23.49 — the compute's word),
        never the in-row reviewed figure (18.00) it mislabeled
        pre-fix — the same baseline the declaration's own
        computed_snapshot block uses."""
        user, org, gst_return = _reviewed_with_snapshot()
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P325-D1",
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P325/D1: the confirming tender, the re-sourced computed label",
        )
        d = dict(filed.filing_declaration or {})
        file_time = [
            o
            for o in (d.get("overrides") or [])
            if o.get("box") == "box7_input_tax_claimable"
            and o.get("stage") != "review"
        ]
        assert file_time, f"the file-time override record is missing: {d.get('overrides')}"
        assert file_time[0].get("computed") == "23.4900", (
            f"the file-time record's 'computed' key carries the REVIEWED "
            f"figure ({file_time[0].get('computed')}) under the 'computed' "
            "word — the N-2 mislabel class the declaration's baseline block "
            "closed at P324; the record must read the persisted snapshot "
            "(the compute's own word, 23.49)"
        )
        assert file_time[0].get("filed") == "18.0000"

    def test_d2_the_notes_delta_trail_reads_the_persisted_computed(
        self,
    ) -> None:
        """D2: the notes' override trail's "computed=" value reads the
        same persisted snapshot figure — the confirming tender's trail
        discloses the compute-vs-reviewed delta (computed=23.49
        filed=18), never the pre-fix's "no material deltas" line that
        compared the reviewed figure to itself."""
        user, org, gst_return = _reviewed_with_snapshot(
            email_domain="p325d2.test"
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P325-D2",
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P325/D2: the confirming tender, the re-sourced notes trail",
        )
        notes = filed.notes or ""
        assert "computed=23.49" in notes, (
            f"the notes' delta trail must carry the persisted computed "
            f"figure (computed=23.49 vs the filed 18 — the compute-vs-"
            f"reviewed delta the trail exists to disclose); the trail "
            f"reads: {[ln for ln in notes.splitlines() if 'computed=' in ln]}"
        )

    def test_d3_the_legacy_row_falls_back_to_the_in_row_figure(self) -> None:
        """D3: the legacy pre-rung lane (NULL snapshot) keeps the
        in-row fallback (the honest row-at-filing read — the P151
        tolerance doctrine; the label carries the row's own word
        there, the only word it has)."""
        user, org, gst_return = _reviewed_with_snapshot(
            email_domain="p325d3.test"
        )
        gst_return.computed_boxes_snapshot = None  # the legacy lane
        # P336: the snapshot trigger admits a snapshot change only in the
        # statement that re-stamps computed_at — the legacy lane is built
        # through that same statement (the trigger is never bypassed).
        from django.utils import timezone as dj_timezone

        gst_return.computed_at = dj_timezone.now()
        gst_return.save(update_fields=["computed_boxes_snapshot", "computed_at"])
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P325-D3",
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P325/D3: the confirming tender, the legacy fallback control",
        )
        d = dict(filed.filing_declaration or {})
        file_time = [
            o
            for o in (d.get("overrides") or [])
            if o.get("box") == "box7_input_tax_claimable"
            and o.get("stage") != "review"
        ]
        assert file_time, "the file-time override record is missing"
        assert file_time[0].get("computed") == "18.0000", (
            "the legacy lane's only word is the in-row figure (18.00 — the "
            "P151 NULL-declaration tolerance; the honest fallback)"
        )
        assert d.get("snapshot_source") == "row_at_filing"

    def test_d4_the_divergence_contract_holds_its_own_words(self) -> None:
        """D4: the divergence contract's own words stay honest — the
        DIVERGENT tender refuses under the P319 gate (filed vs the
        REVIEWED figures, its own typed code), and the confirming
        tender's disclosure block carries the in-row reviewed word
        with ``diverged: false`` (the block's labels are honest; only
        the "computed"-labeled readers re-source)."""
        user, org, gst_return = _reviewed_with_snapshot(
            email_domain="p325d4.test"
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=org.id,
                return_id=gst_return.id,
                filed_by_id=user.id,
                filing_reference="MYTAX-P325-D4-X",
                boxes={"box7_input_tax_claimable": Decimal("10.0000")},
                override_reason="P325/D4: the divergent tender must refuse",
            )
        assert getattr(raised.value, "code", None) == "reviewed_boxes_divergent", (
            "the divergent tender is the P319 refusal's own contract (filed "
            "vs REVIEWED — the labels that block carries stay honest)"
        )
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-P325-D4",
            boxes={"box7_input_tax_claimable": Decimal("18.0000")},
            override_reason="P325/D4: the confirming tender, the disclosure control",
        )
        d = dict(filed.filing_declaration or {})
        div = d.get("override_divergence")
        assert div, "the divergence disclosure is missing"
        assert div.get("diverged") is False, (
            f"the confirming tender's disclosure carries diverged: false "
            f"(the in-row reviewed word it compares against is its own "
            f"contract): {div}"
        )
