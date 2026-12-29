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

import contextlib
import hashlib
import json
import os
from typing import TYPE_CHECKING, Any, TypedDict
from uuid import uuid4

from django.db import IntegrityError, connection, transaction
from django.utils import timezone as dj_tz

from common.exceptions import ResourceNotFound, ValidationError

if TYPE_CHECKING:
    from pathlib import Path
    from uuid import UUID

    from apps.core.models import AppUser
    from apps.core.models.gst_return import GSTReturn

# P287/A3: the verification report's own shape (the command prints
# every arm — a TypedDict, not dict[str, object], so the consumer
# type-checks without ignores). P288/A2/A7: the errors arm (a
# per-row filesystem failure never aborts the walk — the row is
# named and the walk continues) + the in_flight arm (a staging
# sibling younger than the grace window — or of UNKNOWN age, the
# conservative bin — is possibly a live purge's evidence, never
# "reclaim by hand" debris).
# P291/B1+B2: one report, one verdict — a sibling an arm already
# spoke for (in-flight or an abstention's survivor) never joins the
# debris list in the SAME report.
# P292/A3 (L-C): the SURVIVORS arm — every abstention that promises
# "the staging sibling survives for the next --verify" (and every
# verdict whose evidence lives only in the sibling) NAMES that
# sibling in the report; the operator never has to infer the file
# exists and find it by listing the directory.
# P293/C1 (L-D): every survivor entry is the FULL PATH — the scope
# the mismatched/missing/errors arms print (a multi-volume archive
# never forces a volume guess).
class _VerifyReport(
    TypedDict,
    total=False,
):
    ok: list[str]
    recovered: list[str]
    missing: list[str]
    mismatched: list[str]
    malformed: list[int]
    orphans: list[str]
    debris: list[str]
    errors: list[str]
    in_flight: list[str]
    # P292/A3 (L-C) + P293/C1 (L-D): the named survivors — files a
    # verdict KEPT as a row's evidence, each as a FULL PATH
    # (distinct from in_flight's age-based bin)
    survivors: list[str]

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

# P287/A1 (the REGISTERED head row R2-DB-03/R6-M06): the staging
# suffix — a staged export is a SIBLING of the final archive (the
# same filesystem, so the atomic os.link publish works), unique per
# attempt so a retry never collides with a prior attempt's debris,
# and NEVER the final name (a rolled-back purge leaves at most a
# staging sibling — the retry is never blocked).
_ARCHIVE_STAGING_SUFFIX = ".staging"

# P288/A2 (SA-L3): the volatile envelope keys — ONE definition (the
# digest basis at staging, the commit-time re-serialization, and the
# receiver's re-derivation all ride it; a drift in any one copy
# silently broke digest verification)
_ENVELOPE_VOLATILE_KEYS = ("archived_at", "archived_by")

# P288/A7 (SA-L2a): the in-flight grace — a staging sibling younger
# than this is a purge's LIVE evidence (Phase 1 written, Phase 3
# pending); --verify names it in-flight ("do NOT reclaim"), never
# debris. The staging window (serialize + fsync + the delete
# transaction + the link) is seconds; 15 minutes covers a paused
# operator shell without hiding real debris for a meaningful
# retention horizon.
_STAGING_IN_FLIGHT_GRACE_SECONDS = 15 * 60


def _canonical_json(doc: object) -> str:
    """The deterministic form — the same evidence always digests
    the same (the PDPA export convention's own separators)."""
    return json.dumps(
        doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )


def _get_return(return_id: UUID | str) -> GSTReturn:
    from uuid import UUID as _UUID

    from apps.core.models.gst_return import GSTReturn

    # P288/A6 (SA-L1): the id parses as a UUID BEFORE any query or
    # path construction — a malformed value answers the typed
    # refusal (a non-UUID would otherwise reach Django's
    # UUIDField.to_python and surface as an untyped
    # django.core.exceptions.ValidationError traceback)
    try:
        rid = (
            return_id
            if isinstance(return_id, _UUID)
            else _UUID(str(return_id))
        )
    except (ValueError, TypeError, AttributeError):
        raise ResourceNotFound(
            "RETENTION-PURGE-UNKNOWN: no gst.return carries that id "
            "— the purge never acts on a guess.",
            code="retention_purge_unknown",
        ) from None
    try:
        row = GSTReturn.objects.select_related("org").get(id=rid)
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
        # P324 (v1.2.105): the filing-evidence integrity pair — the
        # immutable compute-time snapshot + the review-stage override
        # evidence (the complete-export contract the P285 census pins).
        "computed_boxes_snapshot": ret.computed_boxes_snapshot,
        "review_evidence": ret.review_evidence,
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
        if key not in _ENVELOPE_VOLATILE_KEYS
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
    # P288/A8 (SA-Ic): the explicit typed refusal — an assert is
    # stripped under ``python -O`` and degrades to a None-comparison
    # TypeError; the DB trigger always stamps the floor, so this is
    # the in-memory-instance seam (a partial() or a manually built
    # row), and it answers the same floor vocabulary.
    if ret.retention_until is None:
        raise ValidationError(
            f"RETENTION-PURGE-FLOOR: the return {ret.id} carries no "
            "retention floor stamp (retention_until is NULL — the "
            "stamp trigger owns it on every write) — the purge "
            "refuses rather than compare against a missing floor.",
            code="retention_purge_floor",
        )
    if ret.retention_until > dj_tz.localdate():
        raise ValidationError(
            f"RETENTION-PURGE-FLOOR: the return {ret.id} is inside "
            f"the IRAS five-year retention floor (until "
            f"{ret.retention_until}) — the purge is refused.",
            code="retention_purge_floor",
        )


def _fsync_dir(directory: Path) -> None:
    """POSIX durability for a directory entry (the link/rename
    contract: the file's fsync alone does not make the NAME
    durable)."""
    fd = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _write_staged_archive(staging: Path, payload: bytes) -> None:
    """P287/A1 — the staged durable export (the reports' verbatim
    prescription: "stage an exclusive durable export, verify it …
    before deletion"). O_CREAT | O_EXCL (the unique per-attempt name
    is the exclusivity), write, fsync the FILE, then fsync the
    DIRECTORY so the staged name itself is durable — the evidence
    reaches the platter BEFORE the delete transaction even starts
    (the W3 window's death: a post-commit power loss can no longer
    lose an archive that was fsynced pre-transaction)."""
    fd = os.open(
        staging, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        # a mid-write failure (disk-full, the W2 window) never
        # leaves the FINAL name touched — the debris is a staging
        # sibling only, and the caller's cleanup owns it
        with contextlib.suppress(OSError):
            os.unlink(staging)
        raise
    _fsync_dir(staging.parent)


def _rederive_file_digest(path: Path, *, strict: bool = False) -> str:
    """The receiver's re-derivation: the digest over the canonical
    JSON of the file's evidence minus the volatile envelope keys
    (archived_at/archived_by — the archive_document_and_digest
    convention). An unreadable or non-JSON file digests to "" (a
    mismatch, never a crash).

    P289/A4 (L-5) + P290/A1 (F-1): ``strict=True`` re-raises ONLY
    the OSError — the read failure the verify walk's errors arm
    exists for (a permissions wall or volume failure; never a
    tamper claim without a read). The PARSE/SHAPE failures (a
    readable-but-corrupt final: non-JSON garbage raises
    ValueError, valid-JSON-non-dict raises AttributeError) fold to
    "" in EVERY mode — the read SUCCEEDED, the content is wrong,
    which is the MISMATCHED arm's own shape (the pre-P290 shape
    re-raised all three past every catch arm and crashed the walk
    mid-report). The suppressing default stays load-bearing for
    the staging-sibling scan (a not-a-match sibling never crashes
    the scan)."""
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        basis = {
            key: value
            for key, value in doc.items()
            if key not in _ENVELOPE_VOLATILE_KEYS
        }
        return hashlib.sha256(
            _canonical_json(basis).encode("utf-8")
        ).hexdigest()
    except OSError:
        if strict:
            raise
        return ""
    except (ValueError, AttributeError):
        # P290/A1: the corrupt-content class always folds — a
        # readable final that is not the canonical evidence shape
        # digests "" and answers mismatched through the caller's
        # comparison, never a mid-walk crash
        return ""


def _publish_archive(
    staging: Path, final: Path, digest: str, *, defer_reclaim: bool = False
) -> None:
    """P287/A3 — the resumable publish: os.link is the atomic
    create-if-absent (EEXIST is the TOCTOU-safe never-overwrite the
    reports demanded — the pre-P287 write_bytes could overwrite a
    concurrent archive); the directory fsync makes the published
    name durable; the staging sibling is reclaimed. An EEXIST whose
    existing content digests EQUAL is an idempotent success (the
    same evidence); UNEQUAL refuses typed — never an overwrite (the
    append-only doctrine at the file level).

    P288/A2 (SA-H1): the idempotent arm requires a REGULAR file at
    the final name — a symlink squats the directory entry while
    ``exists()`` and the digest read THROUGH it answer for the
    sibling; the evidence must BE at the final name, never merely
    reachable through a link someone else owns.

    P289/A2 (M-2): ``defer_reclaim=True`` moves the staging
    sibling's unlink OUT of this call — the recovery path runs the
    link INSIDE the emit's transaction, and a sibling unlinked
    before the COMMIT is unrecoverable evidence when the commit
    fails after the link landed (the unaudited-publish window: the
    next --verify could no longer see the sibling it needs to
    reconcile the row). The caller reclaims AFTER its commit."""
    try:
        os.link(staging, final)
    except FileExistsError:
        if (
            not final.is_symlink()
            and _rederive_file_digest(final) == digest
        ):
            if not defer_reclaim:
                staging.unlink(missing_ok=True)
            return
        raise ValidationError(
            f"RETENTION-PURGE-ARCHIVE-CONFLICT: {final} already "
            "exists with DIFFERENT content — an existing archive is "
            "never overwritten (the append-only doctrine at the file "
            "level); the staged evidence SURVIVES as the staging "
            "sibling beside it — retention_purge_admin --verify "
            "reconciles the volumes before any retry.",
            code="retention_purge_archive_conflict",
        ) from None
    _fsync_dir(final.parent)
    if not defer_reclaim:
        staging.unlink(missing_ok=True)


def _preflight_paths(archive_dir: str, ret: Any) -> Path:
    """P290/D1 (F-4) — the ONE shared pre-flight over the archive
    destination (the parity the dry run's "faithful rehearsal"
    claim requires, by construction instead of by per-class test
    discipline): the ABSOLUTE check (the manifest's statutory path
    is never CWD-dependent), the IS-DIR check (the purge never
    creates trees), the final-name construction (the typed id —
    `_get_return` ran BEFORE this helper — never the operator's
    raw string), and the LEXISTS squat refusal (P289/B1: a
    dangling symlink answers False to `exists()` — the append-only
    doctrine at the file level, refused BEFORE any destructive
    phase). Both `preview_purge` (the dry run) and `purge_return`
    (the commit) call this — a future refusal class added here
    fires in BOTH paths, never one-sided."""
    from pathlib import Path

    directory = Path(archive_dir)
    if not directory.is_absolute():
        raise ValidationError(
            f"RETENTION-PURGE-ARCHIVE-RELATIVE: {archive_dir!r} is a "
            "relative path — the manifest's archive_path must be "
            "absolute (the audit row is the statutory record of "
            "WHERE the evidence lives; a CWD-dependent path is an "
            "accident waiting to be misread by --verify).",
            code="retention_purge_archive_relative",
        )
    if not directory.is_dir():
        raise ValidationError(
            f"RETENTION-PURGE-ARCHIVE-DIR: {archive_dir} does not "
            "exist or is not a directory — the purge never creates "
            "trees (prepare the destination first).",
            code="retention_purge_archive_dir",
        )
    final = directory / f"return_{ret.id}.json"
    if os.path.lexists(final):
        raise ValidationError(
            f"RETENTION-PURGE-ARCHIVE-EXISTS: {final} already "
            "exists (or is symlinked) — a prior archive is never "
            "overwritten and a squatted name (even a dangling "
            "symlink) never reaches the destructive phase (the "
            "append-only doctrine at the file level).",
            code="retention_purge_archive_exists",
        )
    return final


def preview_purge(
    return_id: UUID | str,
    *,
    archive_dir: str = "",
) -> Path | None:
    """P289/B2 (L-4) + P290/D1 — the dry run's faithful rehearsal:
    the SAME cheap pre-flight validators the commit runs (the id
    parse, the eligibility floor, and — when --archive-dir is
    given — the SHARED `_preflight_paths` destination checks),
    read-only. Returns the resolved final path when --archive-dir
    was given (None otherwise — the dry run DISCLOSES that the
    commit refuses without the destination); raises the same typed
    ValidationErrors the commit would raise, BEFORE any evidence
    is touched. The operator identity is NOT required here (the
    dry run writes no audit row — the commit's own --as-user gate
    records WHO)."""
    ret = _get_return(return_id)
    check_purge_eligible(ret)
    if not archive_dir:
        return None
    return _preflight_paths(archive_dir, ret)


def purge_return(
    return_id: UUID | str,
    *,
    as_user: AppUser,
    archive_dir: str,
) -> None:
    """The single-return authorised purge — P287's two-phase flow
    (the REGISTERED head row R2-DB-03/R6-M06: "archive writes and
    database rollback can diverge"). Phase 1 STAGES the export
    durably OUTSIDE the delete transaction (serialize from the live
    rows; O_EXCL + file fsync + directory fsync — the evidence is
    on the platter before any delete). Phase 2 is the delete
    transaction with the commit-time re-checks the reports
    prescribed: the return row locked FOR UPDATE (concurrent
    purges serialize; a concurrent child INSERT blocks on the FK's
    KEY SHARE vs this FOR UPDATE), the floor/hold/status re-checked
    on the locked row, and the child snapshot re-serialized and
    digest-compared (a child that landed in the staging window
    refuses typed — never an incomplete archive). Phase 3 is the
    post-commit publish (os.link, atomic, never-overwrite) — an
    interrupted publish is resumable via --verify from the staging
    file. A failed attempt leaves at most a staging sibling, never
    the final name: the retry is never blocked."""
    from pathlib import Path

    from apps.core.models.gst_return import GSTReturn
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
    # P288/A6 (SA-L1) + P290/D1 (F-4): the id validates and the
    # eligibility floor runs BEFORE any path is built — an
    # unvalidated string never reaches the filesystem (the
    # pre-P288 shape probed <archive_dir>/return_<raw>.json with
    # the operator's raw input), and the dry run (preview_purge)
    # answers the SAME typed refusals in the SAME order (the
    # parity the shared _preflight_paths helper makes structural)
    ret = _get_return(return_id)
    check_purge_eligible(ret)
    # P290/D1: the ABSOLUTE / IS-DIR / LEXISTS destination checks
    # are the SHARED pre-flight (the same code path the dry run
    # rehearses — P288/A3's CWD-dependence refusal, P289/B1's
    # dangling-symlink squat refusal, both BEFORE the destructive
    # phase)
    final = _preflight_paths(archive_dir, ret)
    directory = Path(archive_dir)

    # ── Phase 1: the staged durable export (no transaction — the
    # export reads the live rows, writes + fsyncs the evidence)
    doc, digest = archive_document_and_digest(ret, as_user=as_user)
    staging = directory / (
        f"return_{ret.id}.json.{uuid4().hex}"
        f"{_ARCHIVE_STAGING_SUFFIX}"
    )
    _write_staged_archive(
        staging,
        _canonical_json(doc).encode("utf-8"),
    )

    published = False
    committed = False
    try:
        # ── Phase 2: the delete transaction + the commit-time
        # re-checks ("recheck holds and child snapshot at commit")
        with transaction.atomic():
            try:
                locked = GSTReturn.objects.select_for_update().get(
                    id=ret.id
                )
            except GSTReturn.DoesNotExist:
                # a concurrent purge committed between staging and
                # the lock — the return is already gone (and its
                # archive already published by that worker)
                raise ValidationError(
                    f"RETENTION-PURGE-CONCURRENT: the return "
                    f"{return_id} vanished between staging and "
                    "commit — a concurrent purge likely completed; "
                    "reconcile with retention_purge_admin --verify.",
                    code="retention_purge_concurrent",
                ) from None
            check_purge_eligible(locked)
            _, commit_digest = archive_document_and_digest(
                locked, as_user=as_user
            )
            if commit_digest != digest:
                raise ValidationError(
                    f"RETENTION-PURGE-SNAPSHOT-CHANGED: the return "
                    f"{return_id}'s evidence changed between the "
                    "staged export and the commit (a child row or a "
                    "field moved in the window) — the purge refuses "
                    "rather than delete evidence the archive does "
                    "not carry; re-run (the re-stage sees the "
                    "current rows).",
                    code="retention_purge_snapshot_changed",
                )

            # the engine guards' authorised path, set FIRST — every
            # statutory child guard (the allocation append-only arm,
            # the coverage manual-evidence arm, the return's own
            # purge arm) reads the session setting; the setting
            # never leaves this transaction (SET LOCAL), and the
            # audit row rides THIS command
            with connection.cursor() as cursor:
                cursor.execute(
                    "SET LOCAL app.retention_purge = 'authorised'"
                )

            # the children-first order (the PROTECT mirror: a parent
            # with live children refuses the delete) — EXHAUSTIVE by
            # the FK census (the P284 doctrine): every FK child is
            # deleted explicitly after being archived, so the raw
            # return delete below never relies on a silent DB
            # cascade (the reminder family's own FK is CASCADE — the
            # operational split; the census test holds the doctrine
            # against future FK additions)
            InvoiceNowCoverageDocument.objects.filter(
                gst_return=locked
            ).delete()
            GSTSettlementAllocation.objects.filter(
                gst_return=locked
            ).delete()
            RetainedAsset.objects.filter(return_obj=locked).delete()
            ReminderDelivery.objects.filter(return_obj=locked).delete()

            # the return itself (the statutory guard's purge arm —
            # the same live setting; the engine's refusal aborts the
            # whole transaction before the audit row, surfacing as
            # the engine's own error: a crash to investigate, never
            # a muffled CommandError. The pre-checks above are the
            # operator's precise messages; the guard is the belt).
            with connection.cursor() as cursor:
                cursor.execute(
                    'DELETE FROM gst."return" WHERE id = %s',
                    [str(locked.id)],
                )
            _audit(
                as_user=as_user,
                ret=locked,
                action="RETENTION_PURGE_APPLIED",
                archive_path=str(final),
                archive_sha256=digest,
            )

        # ── Phase 3: the post-commit publish (resumable — an
        # interrupted publish is completed by --verify from the
        # staging file, which was fsynced BEFORE the transaction)
        committed = True  # the delete transaction is DURABLE from here
        _publish_archive(staging, final, digest)
        published = True
    finally:
        # P288/A1 (SA-C1, the Critical): the reclaim is bounded by
        # the COMMIT, never the publish. Pre-commit, a failure
        # leaves at most a staging sibling (W1's death: never the
        # final name — the retry is not blocked; best-effort
        # reclaim, the survivor is named by --verify). Post-commit,
        # the staging file is the ONLY surviving copy of the purged
        # statutory evidence — a publish failure KEEPS it for
        # --verify's recovery arm (the registered row's own
        # doctrine: never discard an existing archive simply to
        # make retry succeed).
        if not published and not committed:
            with contextlib.suppress(OSError):
                staging.unlink(missing_ok=True)


def _emit_recovery_row(
    *,
    row: Any,
    target: Path,
    digest: str,
    sibling_name: str,
) -> None:
    """P288/A4 (SA-M2) + P289/A2 (M-2) — the AUDITED recovery's
    emit half. The pre-P288 recovery published the archive with no
    audit row (the only record of a privileged mutation was
    ephemeral stdout — the P126 doctrine violated). The emit rides
    the publish's transaction (the caller's atomic): an audit
    outage prevents the publish (an unauditable privileged
    mutation does not happen) and a pre-link publish failure rolls
    the emit back (no phantom row).

    P289/A2 (M-2): the link is not transactional, so a link that
    LANDS inside the atomic can outlive a failed COMMIT — the
    deferred reclaim (the sibling survives for the NEXT --verify's
    compensating arm) plus this emit's idempotency guard
    (``_recovery_row_claimed``) make every durable publish
    eventually audited.

    P289/C3 (I-3): the row anchors on the LIVING organisation —
    the audit trigger probes ``core.organisation`` for the org
    anchor, so a hard-deleted org is the permanent errors-arm
    shape (the row lands there named, never a silent skip; the
    operator hand-links the staging file)."""
    import uuid as _uuid

    from apps.core.models import AuditEventLog

    data = row.new_data or {}
    AuditEventLog.emit(
        user_id=row.user_id,
        action="RETENTION_PURGE_RECOVERED",
        entity_schema="core",
        entity_table="organisation",
        entity_id=_uuid.UUID(str(data["org_id"])),
        new_data={
            "return_id": str(data.get("return_id", "?")),
            "org_id": str(data["org_id"]),
            "archive_path": str(target),
            "archive_sha256": digest,
            "recovered_from": sibling_name,
            "completes": row.id,
        },
        critical=True,
    )


def _recovery_row_claimed(row_id: Any) -> bool:
    """P289/A3 (L-1) — the idempotency guard: a
    RETENTION_PURGE_RECOVERED row already carrying this
    ``completes`` id means the audit half landed (a racing verify,
    or a crash between the recovery's commit and its post-commit
    reclaim). The filesystem publish still runs (the evidence
    outranks the row); the emit does not — the practical
    racing-verify duplicate window collapses. The residual
    (both racers check before either commits) is documented
    benign: a duplicate CRITICAL row is provenance noise, never
    a wrong publish."""
    from apps.core.models import AuditEventLog

    return AuditEventLog.objects.filter(
        action="RETENTION_PURGE_RECOVERED", new_data__completes=row_id
    ).exists()


def _is_recovery_completion_unique_violation(exc: Exception) -> bool:
    """P296/B — the P219 doctrine on the recovery emit: True only
    when the v1.2.101 rung's partial unique index
    ``uq_event_log_recovery_completes`` refused THIS emit (sqlstate
    23505 + the constraint's own NAME — the cause-walk the
    coverage_service/P219 family established). Every other
    integrity failure — a different unique constraint, a
    foreign-key violation, a future NOT NULL added to the trail —
    is a FOREIGN violation: the audit-outage class, never the
    idempotent ok (the sqlstate alone is never sufficient; the
    constraint name alone is never sufficient)."""
    cause = getattr(exc, "__cause__", None)
    if cause is None:
        return False
    diag = getattr(cause, "diag", None)
    sqlstate = getattr(cause, "sqlstate", None) or getattr(
        diag, "sqlstate", None
    )
    constraint = getattr(diag, "constraint_name", None)
    return (
        sqlstate == "23505"
        and constraint == "uq_event_log_recovery_completes"
    )


def _scan_staging_sibling(target: Path, digest: str) -> Path | None:
    """P289/A2 — the digest-gated staging-sibling scan (the one
    scan both the resumable arm and the compensating arm ride): a
    sibling of the final name that re-derives to the SAME digest
    is this row's evidence; a non-matching sibling is not (it is
    named by the orphan/debris walk, never chased here)."""
    for sibling in sorted(
        target.parent.glob(f"{target.name}.*{_ARCHIVE_STAGING_SUFFIX}")
    ):
        if _rederive_file_digest(sibling) == digest:
            return sibling
    return None


def _evidence_twin_of(
    leftover: Path, survivors: list[str]
) -> str | None:
    """P293/C2 (L-I): the evidence's identical twin — a leftover
    staging file that shares a named survivor's final-name prefix
    (the staging suffix's uuid stripped: ``return_X.json.<uuid>
    .staging``.rsplit('.', 2)[0] == the final name) AND re-derives
    to the SAME digest is the same row's byte-identical evidence
    copy (a retry whose pre-commit unlink failed): it rides the
    survivor verdict, never a "reclaim by hand" invitation in the
    same report that names its sibling a survivor. A
    different-digest leftover is NOT the row's evidence — the
    P287 never-chase doctrine stands (the debris verdict keeps
    it)."""
    from pathlib import Path

    leftover_digest = _rederive_file_digest(leftover)
    if not leftover_digest:
        return None
    leftover_prefix = leftover.name.rsplit(".", 2)[0]
    for survivor in survivors:
        survivor_path = Path(survivor)
        if survivor_path.name == leftover.name:
            continue  # the survivor itself, never its own twin
        if survivor_path.name.rsplit(".", 2)[0] != leftover_prefix:
            continue
        if _rederive_file_digest(survivor_path) == leftover_digest:
            return survivor
    return None


def _sibling_is_possibly_live(sibling: Path) -> bool:
    """P290/B1 (F-2) — the arms' liveness gate: a staging sibling
    YOUNGER than the in-flight grace may be a LIVE purge's own
    evidence (its Phase 1 wrote it; Phase 3 has not reclaimed it
    yet) — the verify arms never touch it (the same sentence the
    debris walk's A7 grace enforces for the in-flight/debris
    split). An UN-STATABLE sibling answers True too: the unknown
    age is the conservative possibly-live bin (the P289/B3
    doctrine — never an invitation to touch what may be running).
    Only a sibling past the grace window is the crash-left shape
    the resumable and compensating arms exist to reconcile.

    P291/B3 (F-2, the doctrine's own honesty): the deferral is
    UNBOUNDED under mtime refresh — a sibling kept young (a touch,
    a backup-restore) is never reclaimed and its owed audit row
    never lands. That is the conservative trade the A7 grace
    always made (a false destruction of possibly-live evidence is
    irreversible; a delayed bookkeeping row is honest and
    self-healing) and the IN-FLIGHT naming keeps the file visible
    on every run."""
    import time as _time

    try:
        age = _time.time() - sibling.stat().st_mtime
    except OSError:
        return True
    return age < _STAGING_IN_FLIGHT_GRACE_SECONDS


def verify_archives(archive_dir: str = "") -> _VerifyReport:
    """P287/A3 — the reconciliation protocol (the reports'
    "resumable manifest"): the CRITICAL audit rows ARE the manifest
    (the durable DB record of every committed purge's path +
    digest); this protocol reconciles the rows against the
    filesystem. A committed purge whose final file is missing but
    whose staging sibling survives is AUTO-PUBLISHED from the
    staging file (the resumable arm — the crash-between-commit-and-
    publish window). A missing archive with no staging survivor, a
    digest mismatch, or a malformed manifest row is a CRITICAL
    finding (the caller exits nonzero). Orphan final files (no
    audit row) and leftover staging debris are NAMED for the
    operator — never deleted by this protocol.

    P288: the recovery is AUDITED (a ``RETENTION_PURGE_RECOVERED``
    CRITICAL row rides every completed publish — the v1.2.99
    vocabulary rung); a per-row filesystem failure lands the row in
    the ``errors`` arm and the walk CONTINUES (a reconciliation
    tool must never abort mid-report); a relative manifest path is
    the malformed arm (never chased against the CWD); a staging
    sibling younger than the in-flight grace — or of UNKNOWN age,
    the conservative bin — is named IN-FLIGHT (a purge may be
    running — do NOT reclaim), never debris.

    P291/B: one report, one verdict — a sibling the report already
    spoke for (in-flight, or an abstaining arm's survivor) is never
    re-named "reclaim by hand" by the debris walk in the SAME
    report; the walk's debris arm carries only what NO manifest
    arm spoke for.

    P292/A: the verdict's own evidence — the arms whose verdict
    leaves the row's evidence in the staging sibling (the
    mismatched/errors sub-arms' scanned evidence, the publish
    conflict's sibling) speak for that sibling too, and every
    survivor is NAMED in the ``survivors`` arm (an abstention that
    promises "survives for the next --verify" shows the operator
    WHICH file; the pre-P292 report left it invisible)."""
    import time as _time
    from pathlib import Path

    from apps.core.models import AuditEventLog

    directory = Path(archive_dir) if archive_dir else None
    # P288/A3 (SA-M1): a named scan dir that does not exist is the
    # typed refusal — never a false-green "0 orphans · 0 debris"
    if directory is not None and not directory.is_dir():
        raise ValidationError(
            f"RETENTION-PURGE-VERIFY-DIR: {archive_dir} does not "
            "exist or is not a directory — the orphan/debris scan "
            "never runs against a guess (a typo'd path would read "
            "as a clean volume).",
            code="retention_purge_verify_dir",
        )
    ok: list[str] = []
    recovered: list[str] = []
    missing: list[str] = []
    mismatched: list[str] = []
    malformed: list[int] = []
    errors: list[str] = []
    in_flight: list[str] = []
    # P291/B1+B2 (F-1/F-1a): one report, one verdict — the sibling
    # names the manifest arms ALREADY spoke for (in-flight, or an
    # abstaining arm's survivor) suppress the debris walk's
    # "reclaim by hand" line for the SAME file in the SAME report
    spoken_for: set[str] = set()
    # P292/A3 (L-C): the named survivors — the report's own record of
    # every file a verdict KEPT as a row's evidence (the abstention
    # arms' survivors + the evidence siblings the mismatched/errors
    # sub-arms scan for). Distinct from in_flight (the age-based
    # possibly-live bin): a survivor is spoken for BY A VERDICT.
    # P293/C1 (L-D): every entry carries the FULL PATH — the same
    # scope every other arm prints (mismatched/missing/errors name
    # full paths; a bare basename forced the operator of a
    # multi-volume archive to guess the volume).
    survivors: list[str] = []
    seen_paths: set[str] = set()

    rows = AuditEventLog.objects.filter(
        action="RETENTION_PURGE_APPLIED"
    ).order_by("id")
    for row in rows:
        data = row.new_data or {}
        path_s = data.get("archive_path")
        digest = data.get("archive_sha256")
        return_id = data.get("return_id", "?")
        if not path_s or not digest:
            malformed.append(row.id)
            continue
        target = Path(str(path_s))
        # P288/A3 (SA-M1): a relative manifest path is malformed —
        # the pre-P288 CWD-era rows are named honestly and
        # reconciled by hand, never chased against this process's
        # working directory
        if not target.is_absolute():
            malformed.append(row.id)
            continue
        # P289/B4 (I-2): the orphan comparison normalises BOTH sides
        # — the operator's --archive-dir spelling (a `..` segment, a
        # symlinked mount) is not an orphan verdict
        seen_paths.add(os.path.realpath(target))
        # P288/A2 (SA-H1): the per-row body is resilient — an
        # OSError (unreadable directory, vanished sibling, a
        # permission wall mid-walk) lands the row in the errors arm
        # and the walk CONTINUES; the recovery's typed conflict (a
        # squatted or tampered final name) is the mismatched arm
        try:
            if target.exists():
                # P289/A1 (M-1): the ok arm enforces the symlink
                # doctrine _publish_archive declares — the evidence
                # must BE at the final name, never merely reachable
                # through a link someone else owns (a digest-equal
                # link is still a squattable directory entry)
                if target.is_symlink():
                    mismatched.append(str(target))
                    # P292/A1 (M-A): the verdict's own evidence — the
                    # mismatched verdict's remedy (restore the final
                    # from the evidence) needs a digest-good sibling
                    # ALIVE; speak for it and NAME it (never a debris
                    # invitation in the same report)
                    _sibling_evidence = _scan_staging_sibling(
                        target, str(digest)
                    )
                    if _sibling_evidence is not None:
                        spoken_for.add(_sibling_evidence.name)
                        survivors.append(str(_sibling_evidence))
                    continue
                # P289/A4 (L-5): a read failure is the errors arm —
                # never a "tamper or corruption" accusation without
                # a successful read
                try:
                    final_digest = _rederive_file_digest(
                        target, strict=True
                    )
                except OSError:
                    errors.append(
                        f"{target} (unreadable — a permissions wall "
                        "or volume failure; never a tamper claim "
                        "without a read)"
                    )
                    # P292/A1 (M-A): the unreadable final's digest-good
                    # sibling is the row's only READABLE evidence copy
                    _sibling_evidence = _scan_staging_sibling(
                        target, str(digest)
                    )
                    if _sibling_evidence is not None:
                        spoken_for.add(_sibling_evidence.name)
                        survivors.append(str(_sibling_evidence))
                    continue
                if final_digest != digest:
                    mismatched.append(str(target))
                    # P292/A1 (M-A): the wrong-content final's
                    # digest-good sibling is the evidence the operator
                    # restores FROM — spoken for and named, never
                    # debris in the same report
                    _sibling_evidence = _scan_staging_sibling(
                        target, str(digest)
                    )
                    if _sibling_evidence is not None:
                        spoken_for.add(_sibling_evidence.name)
                        survivors.append(str(_sibling_evidence))
                    continue
                # P289/A2 (M-2) — the COMPENSATING arm: a digest-ok
                # final with its staging sibling still surviving is
                # the interrupted-recovery shape (a link that landed
                # inside an atomic whose commit failed — the deferred
                # reclaim kept the sibling). Complete the audit here
                # (idempotent) and reclaim: every durable publish is
                # eventually audited.
                lingering = _scan_staging_sibling(target, str(digest))
                if lingering is not None:
                    if _sibling_is_possibly_live(lingering):
                        # P290/B2 (F-2): a young (or unstat-able)
                        # sibling may be a LIVE purge's own Phase-3
                        # evidence — the arm never touches it. The
                        # evidence verdict is TRUE (the final is
                        # published and digest-ok) so the row answers
                        # ok; the sibling is named in-flight (the
                        # audit completion rides the NEXT --verify
                        # after the grace window — a false
                        # "interrupted" CRITICAL row on the
                        # append-only trail is permanent statutory
                        # noise; a delayed bookkeeping row is honest
                        # and self-healing)
                        ok.append(str(return_id))
                        in_flight.append(lingering.name)
                        spoken_for.add(lingering.name)
                        continue
                    if not data.get("org_id"):
                        # the anchor-less shape keeps the sibling (the
                        # operator's hand-reconciliation marker — the
                        # audit row can never land without the anchor)
                        # P291/B2 (F-1a): the marker is SPOKEN FOR —
                        # the debris walk defers to this arm's word
                        # P292/A3 (L-C): and NAMED — the survivor is
                        # visible in the report
                        spoken_for.add(lingering.name)
                        survivors.append(str(lingering))
                        errors.append(
                            f"{target} (the manifest row carries "
                            "no org anchor for the recovery audit "
                            "row)"
                        )
                        continue

                    # the narrowed locals (the guard above proved
                    # both non-None) — the closure's default-arg
                    # binding closes over the CURRENT iteration (the
                    # B023 doctrine), and the explicit Path types
                    # keep the full-strict product scope happy
                    _linger: Path = lingering
                    _target: Path = target

                    def _compensating_outage(
                        *,
                        lingering: Path = _linger,
                        target: Path = _target,
                    ) -> None:
                        # P296/B: ONE copy — the narrowed FOREIGN
                        # violation and the Exception sibling share
                        # the audit-outage handling (a divergence
                        # between the two arms' outage copy would be
                        # its own drift class)
                        spoken_for.add(lingering.name)
                        survivors.append(str(lingering))
                        errors.append(
                            f"{target} (the compensating audit row "
                            "could not land — the publish stands and "
                            "the sibling survives; re-run --verify)"
                        )

                    try:
                        if not _recovery_row_claimed(row.id):
                            with transaction.atomic():
                                _emit_recovery_row(
                                    row=row,
                                    target=target,
                                    digest=str(digest),
                                    sibling_name=lingering.name,
                                )
                            recovered.append(str(return_id))
                        else:
                            ok.append(str(return_id))
                    except IntegrityError as exc:
                        if _is_recovery_completion_unique_violation(
                            exc
                        ):
                            # P295/D3 (the v1.2.101 rung's service seam):
                            # the DB-level idempotency decided — the
                            # completion link's partial unique index
                            # refused THIS racer's emit because a racing
                            # verify's row already landed (the exact
                            # both-check-before-either-commit window the
                            # guard's own docstring documented as the
                            # residual since P289). The idempotent
                            # outcome: ok (the row IS claimed — by the
                            # winner), never an error, never a duplicate
                            ok.append(str(return_id))
                        else:
                            # P296/B (the P219 doctrine): a FOREIGN
                            # integrity failure is the audit-outage
                            # class, never the idempotent ok — the
                            # publish stands, the audit stays owed
                            _compensating_outage()
                    except Exception:  # noqa: BLE001 — the compensating
                        # emit's own audit-outage class: the publish
                        # stands, the audit stays owed — the sibling
                        # SURVIVES for the next --verify (P291/B2:
                        # spoken for — the debris walk defers;
                        # P292/A3: and NAMED — the survivor visible)
                        _compensating_outage()
                    else:
                        # the reclaim is best-effort and post-commit:
                        # an OSError leaves the sibling for the next
                        # run (never a report-changer)
                        with contextlib.suppress(OSError):
                            lingering.unlink(missing_ok=True)
                    continue
                ok.append(str(return_id))
                continue
            # the resumable arm: a staging sibling that digests
            # right — AUDITED (P288/A4) and raced through
            # _publish_archive (P288/A2: EEXIST → digest-compare →
            # idempotent-or-typed, never a bare crash)
            org_id_s = data.get("org_id")
            sibling_match = _scan_staging_sibling(target, str(digest))
            if sibling_match is None:
                missing.append(str(target))
            elif _sibling_is_possibly_live(sibling_match):
                # P290/B3 (F-2): the final is missing but the
                # sibling is YOUNG — a live purge may be RUNNING
                # (its Phase 2 committed the manifest row, its
                # Phase 3 has not published yet). The arm publishes
                # nothing and emits nothing — the purge's own Phase
                # 3 owns the publish; a false "interrupted" CRITICAL
                # row is permanent statutory noise. The sibling is
                # named in-flight with the re-run instruction; the
                # next --verify after the grace either finds the
                # published final (ok) or resumes the crash shape
                # (the compensating/resumable arms as before)
                in_flight.append(sibling_match.name)
                spoken_for.add(sibling_match.name)
            elif not org_id_s:
                # P291/B2 (F-1a): the anchor-less abstention keeps
                # the sibling as the operator's marker — spoken for,
                # never a debris invitation in the same report
                # P292/A3 (L-C): and NAMED — the survivor is visible
                spoken_for.add(sibling_match.name)
                survivors.append(str(sibling_match))
                errors.append(
                    f"{target} (the manifest row carries no org "
                    "anchor for the recovery audit row)"
                )
            else:
                # P289/A2 (M-2) + A3 (L-1): the idempotency guard
                # (a racing verify's already-landed row never
                # duplicates) + the DEFERRED RECLAIM (the sibling's
                # unlink moves past the commit — a link-then-commit-
                # failure leaves the sibling for the NEXT --verify's
                # compensating arm) + the honest error copy (the
                # post-link publish state is UNKNOWN, never "no
                # publish happened")
                reached_link = False
                try:
                    with transaction.atomic():
                        # P295/D3 (the v1.2.101 rung's service seam):
                        # the DB-level idempotency — the completion
                        # link's partial unique index decides; the
                        # emit rides its OWN inner savepoint so a
                        # losing racer's IntegrityError (a racing
                        # verify's row already landed — the
                        # both-check-before-either-commit window)
                        # never unwinds the publish: the evidence
                        # still lands, the row is claimed by the
                        # winner, this racer proceeds
                        try:
                            with transaction.atomic():
                                if not _recovery_row_claimed(row.id):
                                    _emit_recovery_row(
                                        row=row,
                                        target=target,
                                        digest=str(digest),
                                        sibling_name=sibling_match.name,
                                    )
                        except IntegrityError as exc:
                            if _is_recovery_completion_unique_violation(
                                exc
                            ):
                                # the already-claimed outcome (the DB
                                # decided — the idempotent no-op)
                                pass
                            else:
                                # P296/B (the P219 doctrine): a FOREIGN
                                # integrity failure re-raises into the
                                # arm's own audit-outage family below —
                                # never a silent un-audited publish
                                # (the sibling handler's docstring
                                # names this exact class: "the
                                # critical emit re-raises whatever the
                                # writer raised")
                                raise
                        reached_link = True
                        _publish_archive(
                            sibling_match,
                            target,
                            str(digest),
                            defer_reclaim=True,
                        )
                except ValidationError:
                    # P290/C1 (F-2a/F-7): the publish's TYPED
                    # conflict (a squatted final name — a dangling
                    # symlink — or EEXIST with different content)
                    # means OUR link provably did NOT land and the
                    # atomic rolled the emit back — the doctrinal
                    # verdict is the per-row MISMATCHED arm (the
                    # evidence must BE at the final name), never
                    # the UNKNOWN copy.
                    # P291/C1 (F-3): the reached_link discriminator —
                    # the emit block runs BEFORE the flag flips, so
                    # a ValidationError from THAT side (the
                    # future-drift shape the AuditEventLog contract
                    # excludes today: None-or-re-raise of writer
                    # errors) is an audit OUTAGE, never a tamper
                    # claim — the errors arm's no-publish copy
                    if not reached_link:
                        spoken_for.add(sibling_match.name)
                        survivors.append(str(sibling_match))
                        errors.append(
                            f"{target} (the recovery could not be "
                            "audited — an emit-side failure; no "
                            "publish happened; re-run --verify after "
                            "the audit writer recovers)"
                        )
                    else:
                        # P292/A2 (M-A): the publish-conflict path
                        # speaks for the sibling BEFORE the raise —
                        # the per-row MISMATCHED verdict names the
                        # TARGET; the sibling (the row's evidence
                        # copy, provably digest-good) is spoken for
                        # and named a survivor, never a debris
                        # invitation in the same report
                        spoken_for.add(sibling_match.name)
                        survivors.append(str(sibling_match))
                        raise
                except OSError as exc:
                    # P291/B2 (F-1a): the sibling survives by doctrine
                    # — spoken for, never a debris invitation
                    # P292/A3 (L-C): and NAMED — the survivor visible
                    spoken_for.add(sibling_match.name)
                    survivors.append(str(sibling_match))
                    errors.append(
                        f"{target} ({exc.strerror or type(exc).__name__})"
                        " — the publish state is UNKNOWN: the link may "
                        "have landed un-audited; the staging sibling "
                        "survives for the next --verify"
                    )
                except Exception:  # noqa: BLE001 — the audit-outage
                    # class (the critical emit re-raises whatever the
                    # writer raised — an IntegrityError on a dirty
                    # volume, a RuntimeError in an outage): the row
                    # lands in the errors arm, the walk continues, the
                    # exit is nonzero — never a mid-report crash. The
                    # copy is split by reached_link: pre-link the
                    # publish truly never happened; post-link (the
                    # commit failed after the body) the publish state
                    # is UNKNOWN and the sibling survives (P289/A2)
                    if reached_link:
                        spoken_for.add(sibling_match.name)
                        survivors.append(str(sibling_match))
                        errors.append(
                            f"{target} (the recovery's audit did not "
                            "commit — the publish state is UNKNOWN; "
                            "the staging sibling survives for the next "
                            "--verify)"
                        )
                    else:
                        spoken_for.add(sibling_match.name)
                        survivors.append(str(sibling_match))
                        errors.append(
                            f"{target} (the recovery could not be "
                            "audited — no publish happened; re-run "
                            "--verify after the audit writer recovers)"
                        )
                else:
                    # the post-commit reclaim (P289/A2): best-effort,
                    # never a report-changer — an OSError leaves the
                    # sibling for the next --verify's compensating arm
                    with contextlib.suppress(OSError):
                        sibling_match.unlink(missing_ok=True)
                    recovered.append(str(return_id))
        except ValidationError:
            mismatched.append(str(target))
        except OSError as exc:
            errors.append(
                f"{target} ({exc.strerror or type(exc).__name__})"
            )

    orphans: list[str] = []
    debris: list[str] = []
    if directory is not None:
        for candidate in sorted(directory.glob("return_*.json")):
            # P289/B4 (I-2): the normalised comparison — the same
            # directory spelled differently is not an orphan
            if os.path.realpath(candidate) not in seen_paths:
                orphans.append(candidate.name)
        now = _time.time()
        for leftover in sorted(
            directory.glob(
                f"return_*.json.*{_ARCHIVE_STAGING_SUFFIX}"
            )
        ):
            # P291/B1+B2 (F-1/F-1a): one report, one verdict — the
            # manifest arms' own words about this file (in-flight,
            # or an abstaining arm's "survives for the next
            # --verify") WIN within this report; the debris walk
            # names only what NO arm spoke for. Without this, a
            # sibling whose age sat at the grace boundary (young at
            # the arm's stat, aged at the walk's re-stat) answered
            # BOTH "do NOT reclaim it" and "reclaim by hand", and
            # the resumable arm's abstention shapes (the audit
            # outage, the anchor-less row) had their ONLY-evidence
            # survivor invited to hand destruction by the same
            # report that promised it survival
            if leftover.name in spoken_for:
                continue
            # P288/A7 (SA-L2a): the in-flight grace — a staging
            # sibling younger than the grace window is a live
            # purge's evidence (Phase 1 written, Phase 3 pending);
            # naming it "reclaim by hand" invited the operator to
            # destroy a running purge's evidence
            try:
                age = now - leftover.stat().st_mtime
            except OSError:
                # P289/B3 (L-6): an unreadable mtime is an UNKNOWN
                # age — the conservative bin (a live purge's Phase-1
                # evidence may be this very file); "reclaim by hand"
                # was the pre-P289 invitation to destroy possibly-
                # live evidence
                age = 0
            if age < _STAGING_IN_FLIGHT_GRACE_SECONDS:
                in_flight.append(leftover.name)
            else:
                # P293/C2 (L-I): the evidence's identical twin — an
                # AGED leftover that shares a named survivor's
                # final-name prefix and re-derives to the SAME
                # digest is the same row's byte-identical evidence
                # copy: it rides the survivor verdict (spoken for +
                # named), never a "reclaim by hand" invitation in
                # the same report that names its sibling a survivor.
                # A different-digest leftover keeps its debris
                # verdict (the never-chase doctrine)
                twin = _evidence_twin_of(leftover, survivors)
                if twin is not None:
                    spoken_for.add(leftover.name)
                    survivors.append(str(leftover))
                else:
                    debris.append(leftover.name)

    return _VerifyReport(
        ok=ok,
        recovered=recovered,
        missing=missing,
        mismatched=mismatched,
        malformed=malformed,
        orphans=orphans,
        debris=debris,
        errors=errors,
        # P290/B4: the in-flight names DEDUPE — the manifest arms
        # (P290/B2/B3) and the debris walk can both name the same
        # sibling file; the report is a set, never a double count
        in_flight=sorted(set(in_flight)),
        # P292/A3 (L-C) + P293/C1 (L-D): the named survivors — every
        # file a verdict KEPT as a row's evidence (the abstentions'
        # survivors + the evidence siblings the mismatched/errors
        # sub-arms scanned for + the evidence twins the debris walk
        # recognised), each as a FULL PATH; the same dedupe
        # convention as in_flight
        survivors=sorted(set(survivors)),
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
