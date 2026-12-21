"""P282 Wave C — the authorised purge path (report 2's LSG26-M05's
recommended fix: "a separately authorised purge only after the
retention floor and legal-hold checks";
``docs/REMEDIATION_PLAN_2026-12-21_P282.md`` §1).

The break-glass family's own conventions (the P209/P240 operator
shell doctrine): the service seam is the ONLY writer; the command
is the operator's shell (dry-run by default, ``--commit`` the
explicit write); the audit row lands on every committed action (the
P126 doctrine — an unauditable privileged mutation does not
happen); the operator identity is required; the refusals are
honest, typed exceptions — never silent no-ops.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import connection, transaction
from django.utils import timezone as dj_tz

from common.exceptions import ResourceNotFound, ValidationError

if TYPE_CHECKING:
    from uuid import UUID

    from apps.core.models import AppUser
    from apps.core.models.gst_return import GSTReturn

# the statutory statuses the purge acts on — a DRAFT/COMPUTED/
# REVIEWED return was never filed (no statutory evidence to purge:
# the app's own lifecycle); an EXPIRED tombstone is never deletable
# (its own doctrine preserves the revision history).
_STATUTORY_STATUSES = ("FILED", "AMENDED")


def _get_return(return_id: UUID | str) -> GSTReturn:
    from apps.core.models.gst_return import GSTReturn

    try:
        row = GSTReturn.objects.select_related("org").get(id=return_id)
    except GSTReturn.DoesNotExist as exc:
        raise ResourceNotFound(
            "RETENTION-PURGE-UNKNOWN: no gst.return carries that id — "
            "the purge never acts on a guess.",
            code="retention_purge_unknown",
        ) from exc
    return row


def _audit(
    *, as_user: AppUser, ret: GSTReturn, action: str
) -> None:
    from apps.core.models import AuditEventLog

    # the emission anchors on the ORGANISATION (the whitelisted,
    # SURVIVING subject — the purge deletes the return itself, so a
    # gst.return-anchored row would fail the live-row check); the
    # return's own identity rides new_data.
    AuditEventLog.emit(
        user_id=as_user.id,
        action=action,
        entity_schema="core",
        entity_table="organisation",
        entity_id=ret.org_id,
        new_data={
            "return_id": str(ret.id),
            "org_id": str(ret.org_id),
            "return_type": ret.return_type,
            "period_start": str(ret.period_start),
            "period_end": str(ret.period_end),
            "retention_until": str(ret.retention_until),
            "legal_hold": bool(ret.legal_hold),
        },
        critical=True,
    )


def purge_eligible_returns() -> list[dict[str, object]]:
    """The dry-run inventory: the FILED/AMENDED returns PAST their
    retention floor and NOT on legal hold — the sole set the
    authorised purge may act on."""
    from apps.core.models.gst_return import GSTReturn

    rows = (
        GSTReturn.objects.filter(
            status__in=_STATUTORY_STATUSES,
            legal_hold=False,
            retention_until__lte=dj_tz.localdate(),
        )
        .select_related("org")
        .order_by("period_end")
    )
    return [
        {
            "return_id": str(row.id),
            "org_id": str(row.org_id),
            "org_name": row.org.name,
            "return_type": row.return_type,
            "period_start": str(row.period_start),
            "period_end": str(row.period_end),
            "retention_until": str(row.retention_until),
        }
        for row in rows
    ]


def check_purge_eligible(ret: GSTReturn) -> None:
    """The three honest refusals, checked BEFORE any write (the
    engine guard is the belt; these are the operator's own precise
    messages)."""
    if ret.status not in _STATUTORY_STATUSES:
        raise ValidationError(
            f"RETENTION-PURGE-STATUS: the return {ret.id} is "
            f"{ret.status} — the purge acts on the FILED/AMENDED "
            "statutory evidence only (a pre-filing return is the "
            "app's own lifecycle; an EXPIRED tombstone is never "
            "deletable).",
            code="retention_purge_status",
        )
    if ret.legal_hold:
        raise ValidationError(
            f"RETENTION-PURGE-HOLD: the return {ret.id} is on legal "
            "hold — the purge is refused until the hold is released "
            "(the release itself is the command's own --hold "
            "action, audited).",
            code="retention_purge_hold",
        )
    assert ret.retention_until is not None
    if ret.retention_until > dj_tz.localdate():
        raise ValidationError(
            f"RETENTION-PURGE-FLOOR: the return {ret.id} is inside "
            f"the IRAS five-year retention floor (until "
            f"{ret.retention_until}) — the purge is refused.",
            code="retention_purge_floor",
        )


@transaction.atomic
def purge_return(return_id: UUID | str, *, as_user: AppUser) -> None:
    """The single-return authorised purge: the checks, the
    children-first ordered delete (the PROTECT mirror's own demand
    — the return-bound statutory children go first), the carve-out
    setting (the engine guard's own authorised path), and the
    CRITICAL audit row."""
    from apps.core.models.retained_asset import RetainedAsset
    from apps.core.models.settlement_allocation import (
        GSTSettlementAllocation,
    )
    from apps.peppol.models import InvoiceNowCoverageDocument

    ret = _get_return(return_id)
    check_purge_eligible(ret)

    # the engine guards' authorised path, set FIRST — every statutory
    # child guard (the allocation append-only arm, the coverage
    # manual-evidence arm, the return's own purge arm) reads the
    # session setting; the setting never leaves this transaction
    # (SET LOCAL), and the audit row rides THIS command
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL app.retention_purge = 'authorised'")

    # the children-first order (the PROTECT mirror: a parent with
    # live children refuses the delete)
    InvoiceNowCoverageDocument.objects.filter(gst_return=ret).delete()
    GSTSettlementAllocation.objects.filter(gst_return=ret).delete()
    RetainedAsset.objects.filter(return_obj=ret).delete()

    # the return itself (the statutory guard's purge arm — the same
    # live setting; the engine's refusal aborts the whole
    # transaction before the audit row, surfacing as the engine's
    # own error: a crash to investigate, never a muffled CommandError.
    # The pre-checks above are the operator's precise messages; the
    # guard is the belt).
    with connection.cursor() as cursor:
        cursor.execute(
            'DELETE FROM gst."return" WHERE id = %s', [str(ret.id)]
        )
    _audit(as_user=as_user, ret=ret, action="RETENTION_PURGE_APPLIED")


@transaction.atomic
def set_legal_hold(
    return_id: UUID | str,
    *,
    as_user: AppUser,
    held: bool,
) -> GSTReturn:
    """The legal hold's own toggle (the owner's administrative
    action): the metadata arm's sanctioned write on the statutory
    row — the hold NEVER touches the evidence, only the purge's
    own gate."""
    from apps.core.models.gst_return import GSTReturn

    ret = _get_return(return_id)
    if ret.legal_hold == held:
        raise ValidationError(
            f"RETENTION-HOLD-NOOP: the return {ret.id} already "
            f"reads legal_hold={held} — the toggle never re-stamps "
            "an unchanged state.",
            code="retention_hold_noop",
        )
    GSTReturn.objects.filter(id=ret.id).update(legal_hold=held)
    _audit(
        as_user=as_user,
        ret=ret,
        action="RETENTION_LEGAL_HOLD_SET"
        if held
        else "RETENTION_LEGAL_HOLD_RELEASED",
    )
    ret.refresh_from_db()
    return ret
