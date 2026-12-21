"""P282 Wave C — the authorised purge path (report 2's LSG26-M05's
recommended fix; ``docs/REMEDIATION_PLAN_2026-12-21_P282.md`` §1).

The break-glass family's own doctrine pinned: dry-run by default,
``--commit`` the explicit write, the operator identity required,
the CRITICAL audit row on every committed action, and the honest
nonzero refusals (the floor, the hold, the status, the unknown
return). The children-first ordered delete is the PROTECT mirror's
own demand — the purge deletes the return-bound statutory children
before the return itself.
"""

from __future__ import annotations

import io
from datetime import date
from typing import Any
from uuid import uuid4

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.core.models import AuditEventLog, Organisation
from apps.core.models.gst_return import GSTReturn

pytestmark = pytest.mark.django_db


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P282 Purge Org {suffix}",
        legal_name=f"P282 Purge {suffix} Pte Ltd",
        uen=f"202623{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"P9{suffix[:7]}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(
    org: Organisation,
    *,
    start: date = date(2019, 1, 1),
    end: date = date(2019, 1, 31),
    status: str = "FILED",
) -> GSTReturn:
    """A FILED return whose floor has RUN OUT (2019 + 5 = 2024)
    — the purge-eligible shape."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(2019, 2, 28),
        status=status,
    )


def _run(*args: str, op: str = "") -> str:
    if op:
        args = (*args, "--as-user", op)
    out = io.StringIO()
    call_command(
        "retention_purge_admin", *args, stdout=out, stderr=out
    )
    return out.getvalue()


def _fail(*args: str, op: str = "") -> str:
    if op:
        args = (*args, "--as-user", op)
    out = io.StringIO()
    with pytest.raises(CommandError) as excinfo:
        call_command(
            "retention_purge_admin", *args, stdout=out, stderr=out
        )
    return str(excinfo.value)


class TestThePurgePath:
    def test_c1_the_dry_run_default_writes_nothing(
        self, test_user: Any
    ) -> None:
        org = _make_org("D01")
        ret = _make_return(org)
        out = _run("--purge", "--return", str(ret.id))
        assert "DRY RUN" in out
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_c2_the_committed_purge_is_complete_and_audited(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        from apps.core.models.retained_asset import RetainedAsset
        from apps.core.models.settlement_allocation import (
            GSTSettlementAllocation,
        )
        from apps.peppol.models import InvoiceNowCoverageDocument

        org = _make_org("P02")
        ret = _make_return(org)
        InvoiceNowCoverageDocument.objects.create(
            org=org,
            gst_return=ret,
            direction="OUTWARD",
            channel="NON_PEPPOL",
            document_type="INVOICE",
            document_ref="INV-P282-P02",
            document_date=date(2019, 1, 15),
            counterparty_name="P282 Purge Co",
            supply_type="STANDARD_RATED",
            deadline=date(2019, 1, 31),
        )
        GSTSettlementAllocation.objects.create(
            org=org,
            gst_return=ret,
            idempotency_key="p282-purge-P02",
            allocation_type="PAYMENT",
            amount="100.0000",
            payment_date=date(2019, 2, 15),
            payment_reference="GIRO-P282",
        )
        RetainedAsset.objects.create(
            org=org,
            return_obj=ret,
            description="P282 purge probe",
            open_market_value="10.00",
            input_tax_claimed=False,
            going_concern_transfer=False,
            acquired_as_going_concern=False,
            source_document_ref="INV-P282-P02-RA",
        )
        out = _run(
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
        )
        assert "RETENTION_PURGE_APPLIED" in out
        # the return AND its return-bound statutory children are gone
        assert not GSTReturn.objects.filter(id=ret.id).exists()
        assert not InvoiceNowCoverageDocument.objects.filter(
            document_ref="INV-P282-P02"
        ).exists()
        assert not GSTSettlementAllocation.objects.filter(
            org=org
        ).exists()
        assert not RetainedAsset.objects.filter(org=org).exists()
        # the CRITICAL audit row landed
        # the audit anchors on the ORG (the surviving subject)
        assert AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED",
            entity_id=org.id,
        ).exists()

    def test_c3_the_inside_floor_refusal(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("F03")
        ret = _make_return(
            org, start=date(2026, 1, 1), end=date(2026, 1, 31)
        )
        msg = _fail(
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
        )
        assert "RETENTION-PURGE-FLOOR" in msg
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_c4_the_held_refusal(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("H04")
        ret = _make_return(org)
        GSTReturn.objects.filter(id=ret.id).update(legal_hold=True)
        msg = _fail(
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
        )
        assert "RETENTION-PURGE-HOLD" in msg
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_c5_the_draft_refusal(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("S05")
        ret = _make_return(
            org, start=date(2026, 1, 1), end=date(2026, 1, 31),
            status="DRAFT",
        )
        msg = _fail(
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
        )
        assert "RETENTION-PURGE-STATUS" in msg
        assert GSTReturn.objects.filter(id=ret.id).exists()


class TestTheHoldToggleAndTheGuards:
    def test_c6_the_hold_toggle_lands_and_releases(
        self, test_user: Any
    ) -> None:
        org = _make_org("T06")
        ret = _make_return(org)
        assert ret.legal_hold is False
        _run(
            "--hold",
            "--return",
            str(ret.id),
            "--as-user",
            test_user.email,
            "--commit",
        )
        ret.refresh_from_db()
        assert ret.legal_hold is True
        assert AuditEventLog.objects.filter(
            action="RETENTION_LEGAL_HOLD_SET", entity_id=org.id
        ).exists()
        _run(
            "--hold",
            "--release",
            "--return",
            str(ret.id),
            "--as-user",
            test_user.email,
            "--commit",
        )
        ret.refresh_from_db()
        assert ret.legal_hold is False
        assert AuditEventLog.objects.filter(
            action="RETENTION_LEGAL_HOLD_RELEASED", entity_id=org.id
        ).exists()
        # the noop toggle is the honest refusal
        msg = _fail(
            "--hold",
            "--release",
            "--return",
            str(ret.id),
            "--as-user",
            test_user.email,
            "--commit",
        )
        assert "RETENTION-HOLD-NOOP" in msg

    def test_c7_the_unknown_return_refusal(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        msg = _fail(
            "--purge",
            "--return",
            str(uuid4()),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
        )
        assert "RETENTION-PURGE-UNKNOWN" in msg

    def test_c8_the_operator_identity_is_required(
        self, tmp_path: Any
    ) -> None:
        org = _make_org("I08")
        ret = _make_return(org)
        msg = _fail(
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--commit",
        )
        assert "--as-user" in msg
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_c9_the_inventory_lists_the_eligible(self) -> None:
        org = _make_org("L09")
        ret = _make_return(org)  # 2019: eligible
        _make_return(
            org, start=date(2026, 1, 1), end=date(2026, 1, 31)
        )  # inside the floor: NOT eligible
        out = _run("--list")
        assert str(ret.id) in out
        assert "1 purge-eligible" in out
