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
_ARCHIVE_VERSION = 2
_ARCHIVE_SCHEMA_VERSION = "1.2.97"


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
    """The return's own evidence — P285/D1 (report 1's LSG31-C01 /
    report 6's C02, the critical): EVERY concrete field the model
    carries rides the archive (the P284 FK-census doctrine extended
    to the field grain — a future field addition FAILS the census
    test until it appears here). The explicit field map, never
    model_to_dict's lazy-translation quirks: Boxes 1-21 + the filing
    declaration snapshot + the retained-asset declaration + the
    amendment lineage (source_return) + the review/file/pay stamps
    + the IRAS confirmation."""
    def _fk(value: Any) -> str | None:
        return str(value.id) if value is not None else None

    def _dt(value: Any) -> str | None:
        return value.isoformat() if value is not None else None

    return {
        "id": str(ret.id),
        "org": _fk(ret.org),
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
        "box9_imports_under_schemes": str(
            ret.box9_imports_under_schemes
        ),
        "box10_tourist_refund": str(ret.box10_tourist_refund),
        "box11_bad_debt_relief": str(ret.box11_bad_debt_relief),
        "box12_pre_reg_input_tax": str(ret.box12_pre_reg_input_tax),
        "box13_total_revenue": str(ret.box13_total_revenue),
        "box14_reverse_charge_supplies": str(
            ret.box14_reverse_charge_supplies
        ),
        "box15_electronic_marketplace": str(
            ret.box15_electronic_marketplace
        ),
        "box16_lvg_marketplace": str(ret.box16_lvg_marketplace),
        "box17_lvg_own_supply": str(ret.box17_lvg_own_supply),
        "box18_net_gst_copy": str(ret.box18_net_gst_copy),
        "box19_deferred_import_gst": str(
            ret.box19_deferred_import_gst
        ),
        "box20_total_tax": str(ret.box20_total_tax),
        "box21_imports_under_scheme": str(
            ret.box21_imports_under_scheme
        ),
        "filing_declaration": ret.filing_declaration,
        "retained_asset_declaration": ret.retained_asset_declaration,
        "residual_input_tax": str(ret.residual_input_tax),
        "apportionment_rate": ret.apportionment_rate,
        "apportioned_input_tax": str(ret.apportioned_input_tax),
        "legacy_fallback_rows": ret.legacy_fallback_rows,
        "box13_document_basis": str(ret.box13_document_basis),
        "box13_gl_variance": str(ret.box13_gl_variance),
        "box13_out_of_scope": str(ret.box13_out_of_scope),
        "de_minimis_satisfied": bool(ret.de_minimis_satisfied),
        "exempt_reg33_supplies": str(ret.exempt_reg33_supplies),
        "exempt_incidental_supplies": str(
            ret.exempt_incidental_supplies
        ),
        "reg35_test_satisfied": bool(ret.reg35_test_satisfied),
        "computed_at": _dt(ret.computed_at),
        "reviewed_at": _dt(ret.reviewed_at),
        "reviewed_by": _fk(ret.reviewed_by),
        "filed_at": _dt(ret.filed_at),
        "filed_by": _fk(ret.filed_by),
        "paid_at": _dt(ret.paid_at),
        "payment_amount": (
            str(ret.payment_amount)
            if ret.payment_amount is not None
            else None
        ),
        "payment_reference": ret.payment_reference,
        "iras_confirmation": ret.iras_confirmation,
        "notes": ret.notes,
        "retention_until": str(ret.retention_until),
        "legal_hold": bool(ret.legal_hold),
        "source_return": _fk(ret.source_return),
        "requested_at": _dt(ret.requested_at),
        "revision_no": ret.revision_no,
        "created_at": _dt(ret.created_at),
        "updated_at": _dt(ret.updated_at),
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
            # P285/D2 (reports 1 LSG31-C01 / 6 C02): the coverage
            # child map carries EVERY concrete field the model carries
            # (the field census) — the operator can reconstruct WHICH
            # documents carried WHICH evidence: the evidence quartet
            # (submitted_at/evidence_ref/declaration_status), the
            # supersession chain, the exclusion reason, the
            # counterparty UEN, the component octet (the nested
            # `components` view) and the build attribution pair.
            "id": str(row.id),
            "org": str(row.org_id),
            "gst_return": str(row.gst_return_id),
            "direction": row.direction,
            "channel": row.channel,
            "document_type": row.document_type,
            "document_ref": row.document_ref,
            "document_date": str(row.document_date),
            "counterparty_name": row.counterparty_name,
            "counterparty_uen": row.counterparty_uen,
            "component_sr_net": str(row.component_sr_net),
            "component_sr_gst": str(row.component_sr_gst),
            "component_zr_net": str(row.component_zr_net),
            "component_zr_gst": str(row.component_zr_gst),
            "component_es_net": str(row.component_es_net),
            "component_es_gst": str(row.component_es_gst),
            "component_os_net": str(row.component_os_net),
            "component_os_gst": str(row.component_os_gst),
            "components": {
                "sr_net": str(row.component_sr_net),
                "sr_gst": str(row.component_sr_gst),
                "zr_net": str(row.component_zr_net),
                "zr_gst": str(row.component_zr_gst),
                "es_net": str(row.component_es_net),
                "es_gst": str(row.component_es_gst),
                "os_net": str(row.component_os_net),
                "os_gst": str(row.component_os_gst),
            },
            "supply_type": row.supply_type,
            "net_amount": str(row.net_amount),
            "gst_amount": str(row.gst_amount),
            "deadline": str(row.deadline),
            "submitted_at": (
                row.submitted_at.isoformat()
                if row.submitted_at is not None
                else None
            ),
            "evidence_ref": row.evidence_ref,
            "exclusion_reason": row.exclusion_reason,
            "source_document": (
                str(row.source_document_id)
                if row.source_document_id is not None
                else None
            ),
            "is_manual": bool(row.is_manual),
            "declaration_status": row.declaration_status,
            "supersedes_declaration": (
                str(row.supersedes_declaration_id)
                if row.supersedes_declaration_id is not None
                else None
            ),
            "supersession_reason": row.supersession_reason,
            "superseded_at": (
                row.superseded_at.isoformat()
                if row.superseded_at is not None
                else None
            ),
            "superseded_by": (
                str(row.superseded_by_id)
                if row.superseded_by_id is not None
                else None
            ),
            "content_checksum": row.content_checksum,
            "build_version": row.build_version,
            "created_by": (
                str(row.created_by_id)
                if row.created_by_id is not None
                else None
            ),
            "created_at": (
                row.created_at.isoformat()
                if row.created_at is not None
                else None
            ),
            "updated_at": (
                row.updated_at.isoformat()
                if row.updated_at is not None
                else None
            ),
        }
        for row in InvoiceNowCoverageDocument.objects.filter(
            gst_return=ret
        ).order_by("document_ref")
    ]
    allocations = [
        {
            # P285/D3: the allocation child map carries EVERY concrete
            # field — the reversal state (reverses_allocation), the
            # evidence links (the request hash, the linked payment),
            # the status vocabulary, the org/return anchors.
            "id": str(row.id),
            "org": str(row.org_id),
            "gst_return": str(row.gst_return_id),
            "idempotency_key": row.idempotency_key,
            "allocation_type": row.allocation_type,
            "amount": str(row.amount),
            "payment_date": str(row.payment_date),
            "payment_reference": row.payment_reference,
            "status": row.status,
            "reverses_allocation": (
                str(row.reverses_allocation_id)
                if row.reverses_allocation_id is not None
                else None
            ),
            "request_hash": row.request_hash,
            "linked_payment": (
                str(row.linked_payment_id)
                if row.linked_payment_id is not None
                else None
            ),
            "linked_bank_transaction": (
                str(row.linked_bank_transaction_id)
                if row.linked_bank_transaction_id is not None
                else None
            ),
            "linked_journal_entry": (
                str(row.linked_journal_entry_id)
                if row.linked_journal_entry_id is not None
                else None
            ),
            "linked_at": (
                row.linked_at.isoformat()
                if row.linked_at is not None
                else None
            ),
            "linked_by": row.linked_by,
            "recorded_by": (
                str(row.recorded_by_id)
                if row.recorded_by_id is not None
                else None
            ),
            "recorded_at": (
                row.recorded_at.isoformat()
                if row.recorded_at is not None
                else None
            ),
            "created_at": (
                row.created_at.isoformat()
                if row.created_at is not None
                else None
            ),
            "updated_at": (
                row.updated_at.isoformat()
                if row.updated_at is not None
                else None
            ),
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
