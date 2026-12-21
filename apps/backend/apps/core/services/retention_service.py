"""P282 Wave C + P283 — the authorised purge path (report 2's
LSG26-M05's recommended fix: "a separately authorised purge only
after the retention floor and legal-hold checks" +
"retention-aware archival" — the export-before-purge guarantee;
``docs/REMEDIATION_PLAN_2026-12-21_P282.md`` §1 +
``docs/REMEDIATION_PLAN_2026-12-21_P283.md`` §1).

The break-glass family's own conventions (the P209/P240 operator
shell doctrine): the service seam is the ONLY writer; the command
is the operator's shell (dry-run by default, ``--commit`` the
explicit write); the audit row lands on every committed action (the
P126 doctrine — an unauditable privileged mutation does not
happen); the operator identity is required; the refusals are
honest, typed exceptions — never silent no-ops.

The archival (P283): the purged evidence's warm-storage tier —
the canonical JSON (the PDPA export convention: sorted keys, the
deterministic separators) + the SHA-256 digest riding the audit
row (the append-only trail IS the tamper evidence). The children
are read from the LIVE rows before any delete — the archive is
never a post-hoc reconstruction.
"""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING, Any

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

# the archival's tamper-evidence anchor (the PDPA export
# convention — pdpa_service.py's own _INTEGRITY_ALGORITHM)
_ARCHIVE_INTEGRITY_ALGORITHM = "sha256"
_ARCHIVE_VERSION = 1
_ARCHIVE_SCHEMA_VERSION = "1.2.96"


def _canonical_json(doc: object) -> str:
    """The deterministic form — the same evidence always digests
    the same (the PDPA export convention's own separators)."""
    return json.dumps(
        doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )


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
    *,
    as_user: AppUser,
    ret: GSTReturn,
    action: str,
    archive_path: str | None = None,
    archive_sha256: str | None = None,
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
            "archive_path": archive_path,
            "archive_sha256": archive_sha256,
        },
        critical=True,
    )


def _serialize_return(ret: GSTReturn) -> dict[str, Any]:
    """The return's own evidence — the boxes, the period, the
    filing trail (the explicit field map, never model_to_dict's
    lazy-translation quirks)."""
    return {
        "id": str(ret.id),
        "return_type": ret.return_type,
        "status": ret.status,
        "period_start": str(ret.period_start),
        "period_end": str(ret.period_end),
        "filing_due_date": str(ret.filing_due_date),
        "box1_std_rated_supplies": str(ret.box1_std_rated_supplies),
        "box2_zero_rated_supplies": str(ret.box2_zero_rated_supplies),
        "box3_exempt_supplies": str(ret.box3_exempt_supplies),
        "box4_total_supplies": str(ret.box4_total_supplies),
        "box5_total_taxable_purchases": str(
            ret.box5_total_taxable_purchases
        ),
        "box6_output_tax": str(ret.box6_output_tax),
        "box7_input_tax_claimable": str(ret.box7_input_tax_claimable),
        "box8_net_gst": str(ret.box8_net_gst),
        "box18_net_gst_copy": str(ret.box18_net_gst_copy),
        "box20_total_tax": str(ret.box20_total_tax),
        "retention_until": str(ret.retention_until),
        "legal_hold": bool(ret.legal_hold),
        "notes": ret.notes,
    }


def archive_return(
    ret: GSTReturn, *, as_user: AppUser | None
) -> dict[str, Any]:
    """The purged evidence's warm-storage document: the return + its
    return-bound children, read from the LIVE rows BEFORE any delete
    (never a post-hoc reconstruction), in a self-describing envelope.
    The pure serialization seam — no I/O (the file write is the
    purge's own step). The children list is EXHAUSTIVE by the FK
    census (the P284 doctrine: every FK into the statutory record
    rides the archive or is RESTRICT — the census test holds it)."""
    from apps.core.models.reminder_delivery import ReminderDelivery
    from apps.core.models.retained_asset import RetainedAsset
    from apps.core.models.settlement_allocation import (
        GSTSettlementAllocation,
    )
    from apps.peppol.models import InvoiceNowCoverageDocument

    coverage = [
        {
            "id": str(row.id),
            "document_ref": row.document_ref,
            "direction": row.direction,
            "channel": row.channel,
            "document_type": row.document_type,
            "document_date": str(row.document_date),
            "counterparty_name": row.counterparty_name,
            "supply_type": row.supply_type,
            "net_amount": str(row.net_amount),
            "gst_amount": str(row.gst_amount),
            "deadline": str(row.deadline),
            "is_manual": bool(row.is_manual),
        }
        for row in InvoiceNowCoverageDocument.objects.filter(
            gst_return=ret
        ).order_by("document_ref")
    ]
    allocations = [
        {
            "id": str(row.id),
            "idempotency_key": row.idempotency_key,
            "allocation_type": row.allocation_type,
            "amount": str(row.amount),
            "payment_date": str(row.payment_date),
            "payment_reference": row.payment_reference,
        }
        for row in GSTSettlementAllocation.objects.filter(
            gst_return=ret
        ).order_by("idempotency_key")
    ]
    assets = [
        {
            "id": str(row.id),
            "description": row.description,
            "open_market_value": str(row.open_market_value),
            "input_tax_claimed": bool(row.input_tax_claimed),
            "going_concern_transfer": bool(row.going_concern_transfer),
            "acquired_as_going_concern": bool(
                row.acquired_as_going_concern
            ),
            "source_document_ref": row.source_document_ref,
        }
        for row in RetainedAsset.objects.filter(return_obj=ret).order_by(
            "id"
        )
    ]
    reminders = [
        {
            "id": str(row.id),
            "milestone_day": row.milestone_day,
            "recipient_email": row.recipient_email,
            "claimed_at": row.claimed_at.isoformat(),
            "claim_expires_at": row.claim_expires_at.isoformat(),
            "sent_at": (
                row.sent_at.isoformat() if row.sent_at else None
            ),
        }
        for row in ReminderDelivery.objects.filter(
            return_obj=ret
        ).order_by("milestone_day", "recipient_email")
    ]
    return {
        "kind": "retention_archive",
        "archive_version": _ARCHIVE_VERSION,
        "schema_version": _ARCHIVE_SCHEMA_VERSION,
        "org_id": str(ret.org_id),
        "return_id": str(ret.id),
        "period_start": str(ret.period_start),
        "period_end": str(ret.period_end),
        "archived_at": dj_tz.now().isoformat(),
        "archived_by": (
            str(as_user.id) if as_user is not None else None
        ),
        "integrity_algorithm": _ARCHIVE_INTEGRITY_ALGORITHM,
        "return": _serialize_return(ret),
        "coverage_documents": coverage,
        "settlement_allocations": allocations,
        "retained_assets": assets,
        "reminder_deliveries": reminders,
    }


def archive_document_and_digest(
    ret: GSTReturn, *, as_user: AppUser | None
) -> tuple[dict[str, Any], str]:
    """The archive document + its SHA-256 digest over the canonical
    JSON of the EVIDENCE (the document minus the volatile envelope
    fields — archived_at/archived_by — the same evidence always
    digests the same; the PDPA convention digests the SUBJECTS,
    never the response envelope). The digest rides the audit row,
    and the receiver re-derives it from the archive file by
    stripping the same two envelope keys."""
    doc = archive_return(ret, as_user=as_user)
    basis = {
        key: value
        for key, value in doc.items()
        if key not in ("archived_at", "archived_by")
    }
    digest = hashlib.sha256(
        _canonical_json(basis).encode("utf-8")
    ).hexdigest()
    return doc, digest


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
def purge_return(
    return_id: UUID | str,
    *,
    as_user: AppUser,
    archive_dir: str,
) -> None:
    """The single-return authorised purge: the checks, the ARCHIVE
    (the export-before-purge guarantee — the evidence is serialized
    from the live rows and written to the operator-named directory
    BEFORE any delete), the children-first ordered delete (the
    PROTECT mirror's own demand), the carve-out setting (the engine
    guard's own authorised path), and the CRITICAL audit row (the
    archive path + the digest ride it — the tamper evidence)."""
    from pathlib import Path

    from apps.core.models.reminder_delivery import ReminderDelivery
    from apps.core.models.retained_asset import RetainedAsset
    from apps.core.models.settlement_allocation import (
        GSTSettlementAllocation,
    )
    from apps.peppol.models import InvoiceNowCoverageDocument

    if not archive_dir:
        raise ValidationError(
            "RETENTION-PURGE-ARCHIVE: the purge refuses to run "
            "without the archive destination — the export-before-"
            "purge guarantee is structural (no archive, no purge).",
            code="retention_purge_archive_required",
        )
    directory = Path(archive_dir)
    if not directory.is_dir():
        raise ValidationError(
            f"RETENTION-PURGE-ARCHIVE-DIR: {archive_dir} does not "
            "exist or is not a directory — the purge never creates "
            "trees (prepare the destination first).",
            code="retention_purge_archive_dir",
        )
    target = directory / f"return_{return_id}.json"
    if target.exists():
        raise ValidationError(
            f"RETENTION-PURGE-ARCHIVE-EXISTS: {target} already "
            "exists — a prior archive is never overwritten (the "
            "append-only doctrine at the file level).",
            code="retention_purge_archive_exists",
        )

    ret = _get_return(return_id)
    check_purge_eligible(ret)

    # the archive FIRST: the live serialization (the children are
    # read before any delete — never a post-hoc reconstruction),
    # then the file write; the digest rides the audit row below
    doc, digest = archive_document_and_digest(ret, as_user=as_user)
    target.write_bytes(
        _canonical_json(doc).encode("utf-8"),  # noqa: P103 — the canonical form is the archive's own contract
    )

    # the engine guards' authorised path, set FIRST — every statutory
    # child guard (the allocation append-only arm, the coverage
    # manual-evidence arm, the return's own purge arm) reads the
    # session setting; the setting never leaves this transaction
    # (SET LOCAL), and the audit row rides THIS command
    with connection.cursor() as cursor:
        cursor.execute("SET LOCAL app.retention_purge = 'authorised'")

    # the children-first order (the PROTECT mirror: a parent with
    # live children refuses the delete) — EXHAUSTIVE by the FK
    # census (the P284 doctrine): every FK child is deleted
    # explicitly after being archived, so the raw return delete
    # below never relies on a silent DB cascade (the reminder
    # family's own FK is CASCADE — the operational split; the
    # census test holds the doctrine against future FK additions)
    InvoiceNowCoverageDocument.objects.filter(gst_return=ret).delete()
    GSTSettlementAllocation.objects.filter(gst_return=ret).delete()
    RetainedAsset.objects.filter(return_obj=ret).delete()
    ReminderDelivery.objects.filter(return_obj=ret).delete()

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
    _audit(
        as_user=as_user,
        ret=ret,
        action="RETENTION_PURGE_APPLIED",
        archive_path=str(target),
        archive_sha256=digest,
    )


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
