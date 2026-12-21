"""P102/M-03 — the PDPA service seam.

The M-03 remediation's service layer (database_schema.sql §21, v1.2.11):

- **Consent lifecycle**: ``grant_consent`` / ``withdraw_consent`` /
  ``list_consents`` — one live MARKETING consent per
  (contact, purpose, channel); a fresh grant supersedes the predecessor
  (the P101 one-live-token doctrine), a withdrawal stamps the row
  (records, not rows, are the lifecycle — consent history is itself
  compliance evidence). The grant/withdraw emit the ``CONSENT_GRANT`` /
  ``CONSENT_WITHDRAW`` audit rows on the consent entity.
- **The DNC clearance seam**: ``marketing_clearance`` — cleared ONLY
  with a live marketing consent for the channel AND the contact's
  ``do_not_contact`` flag unset; the typed reasons
  (``consent_missing`` / ``do_not_contact``) name whichever gate
  blocked. The Singapore DNC Registry check itself is the operator's
  statutory duty (documented in docs/PDPA_RETENTION_MATRIX.md); this
  seam carries the org-side truth that check starts from.
- **The subject-access export**: ``subject_access_report`` — the
  individual's holdings (the PII profile, the consent history, the
  document headers, the payment headers) + the ``DATA_EXPORT`` audit
  row per matched contact. ALWAYS-CALM: a stranger's email returns
  the same shape with an empty subject set (no enumeration).
- **The retention-floor-aware erasure**: ``erase_contact`` — the PII
  columns redacted, the IRAS 5-year floor keeps what it must (uen,
  gst_reg_number, peppol_id, every anchored financial row); the
  consents withdrawn en bloc; the ``DATA_ERASE`` audit row carries
  the redacted field LIST, never the values (an audit trail that
  re-stores the erased PII would defeat the erasure).
"""

from __future__ import annotations

import hashlib
import json
from datetime import date, datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from apps.core.models import InvoiceDocument

from django.db import transaction
from django.utils import timezone

if TYPE_CHECKING:  # pragma: no cover — the import-sort doctrine (P101)
    from collections.abc import Sequence
    from uuid import UUID

    from django.db.models import QuerySet

from apps.core.models import ConsentRecord, Contact
from apps.core.models.audit_event_log import AuditEventLog
from common.exceptions import ValidationError

# The redaction contract: these PII columns NULL out on erasure. The
# IRAS floor keeps the business identifiers (uen, gst_reg_number,
# peppol_id) — they ride every issued document for 5 years.
ERASE_PII_FIELDS = (
    "email",
    "phone",
    "fax",
    "website",
    "address_line_1",
    "address_line_2",
    "city",
    "state_province",
    "postal_code",
    "notes",
    "company_name",
    "legal_name",
)

_PURPOSES = {"MARKETING"}
_CHANNELS = {"EMAIL", "SMS", "PHONE"}

# P152/H-03: the DNC Registry covers Singapore telephone numbers —
# the REGISTRY channels require the attestation evidence; EMAIL is
# not registry-checkable (the consent + unsubscribe regime governs
# it). The freshness window: the registry check is a campaign-time
# control, not a one-off.
_DNC_REGISTRY_CHANNELS = frozenset({"SMS", "PHONE"})
_DNC_ATTESTATION_MAX_AGE_DAYS = 30

# P103/M-07b: the export's tamper-evidence anchor — the canonical JSON of
# the subjects list, digested with SHA-256. The digest rides the response
# (the receiver can re-derive it) and the DATA_EXPORT audit row (the
# append-only 5-year trail IS the tamper evidence).
_INTEGRITY_ALGORITHM = "sha256"


def _canonical_subjects_json(subjects: Any) -> str:
    return json.dumps(subjects, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _digest_subjects(subjects: Any) -> str:
    return hashlib.sha256(_canonical_subjects_json(subjects).encode("utf-8")).hexdigest()


class ConsentService:
    """The consent lifecycle (the consent-obligation seam)."""

    @staticmethod
    def get_contact(org_id: UUID, contact_id: UUID) -> Contact:
        from apps.invoicing.services.contact_service import ContactService

        return ContactService.get_contact(org_id, contact_id)

    @staticmethod
    def grant_consent(
        org_id: UUID,
        contact_id: UUID,
        *,
        user_id: UUID | None,
        purpose: str = "MARKETING",
        channel: str,
        source: str = "",
    ) -> ConsentRecord:
        """Grant a live consent for (contact, purpose, channel).

        A live predecessor is superseded first (the one-live-consent
        doctrine — the partial unique index backstops the race).
        """
        if purpose not in _PURPOSES:
            raise ValidationError(f"unsupported consent purpose: {purpose}")
        if channel not in _CHANNELS:
            raise ValidationError(f"unsupported consent channel: {channel}")
        contact = ConsentService.get_contact(org_id, contact_id)
        with transaction.atomic():
            now = timezone.now()
            ConsentRecord.objects.filter(
                org_id=org_id,
                contact_id=contact.id,
                purpose=purpose,
                channel=channel,
                withdrawn_at__isnull=True,
                superseded_at__isnull=True,
            ).update(superseded_at=now)
            record = ConsentRecord.objects.create(
                org_id=org_id,
                contact=contact,
                purpose=purpose,
                channel=channel,
                granted_at=now,
                source=source or "",
            )
            # P132/M-02: the emission rides INSIDE the block — the
            # grant and its audit row are atomic (the critical
            # re-raise rolls both back).
            _emit_pdpa_audit(
                user_id=user_id,
                action="CONSENT_GRANT",
                entity_schema="core",
                entity_table="consent_record",
                entity_id=record.id,
                new_data={"purpose": purpose, "channel": channel},
            )
        return record

    @staticmethod
    def withdraw_consent(
        org_id: UUID,
        consent_id: UUID,
        *,
        user_id: UUID | None,
        reason: str = "",
    ) -> ConsentRecord:
        """Withdraw a live consent (a record, never a delete)."""
        try:
            record = ConsentRecord.objects.select_for_update().get(org_id=org_id, id=consent_id)
        except ConsentRecord.DoesNotExist as exc:
            from common.exceptions import ResourceNotFound

            raise ResourceNotFound("consent record not found") from exc
        if record.withdrawn_at is not None or record.superseded_at is not None:
            # idempotent-calm: re-withdrawing a closed row is a no-op
            return record
        with transaction.atomic():
            record.withdrawn_at = timezone.now()
            record.withdrawn_reason = (reason or "")[:255]
            record.save(update_fields=["withdrawn_at", "withdrawn_reason", "updated_at"])
            # P132/M-02: the emission rides INSIDE the block — the
            # withdrawal and its audit row are atomic.
            _emit_pdpa_audit(
                user_id=user_id,
                action="CONSENT_WITHDRAW",
                entity_schema="core",
                entity_table="consent_record",
                entity_id=record.id,
                old_data={"channel": record.channel},
            )
        return record

    @staticmethod
    def list_consents(org_id: UUID, contact_id: UUID) -> QuerySet[ConsentRecord]:
        """The consent history for a contact (live first, then closed)."""
        ConsentService.get_contact(org_id, contact_id)  # the org-scoped 404
        return ConsentRecord.objects.filter(org_id=org_id, contact_id=contact_id).order_by(
            "-granted_at", "-created_at"
        )

    @staticmethod
    def marketing_clearance(org_id: UUID, contact_id: UUID, channel: str) -> dict[str, Any]:
        """The DNC clearance seam: is this marketing channel cleared?

        The two-source gate: a LIVE marketing consent for the channel
        AND the contact's do_not_contact flag unset. The typed reasons
        name whichever gate blocked (the seam an operator's DNC-registry
        check starts from — see docs/PDPA_RETENTION_MATRIX.md).
        """
        if channel not in _CHANNELS:
            raise ValidationError(f"unsupported channel: {channel}")
        contact = ConsentService.get_contact(org_id, contact_id)
        reasons: list[str] = []
        live = ConsentRecord.objects.filter(
            org_id=org_id,
            contact_id=contact.id,
            purpose="MARKETING",
            channel=channel,
            withdrawn_at__isnull=True,
            superseded_at__isnull=True,
        ).exists()
        if not live:
            reasons.append("consent_missing")
        if contact.do_not_contact:
            reasons.append("do_not_contact")
        # P152/H-03: the registry channels require the DNC-check
        # evidence — the operator's statutory registry check made a
        # system control (the typed reasons name the gap; the evidence
        # block carries the receipt).
        attestation_required = channel in _DNC_REGISTRY_CHANNELS
        attestation_report: dict[str, Any] | None = None
        if attestation_required:
            attestation = getattr(contact, "dnc_attestation", None)
            if attestation is None or not attestation.get("checked_at"):
                reasons.append("dnc_check_missing")
            else:
                checked_at = _parse_iso(attestation["checked_at"])
                age_days = (timezone.now() - checked_at).days if checked_at else None
                attestation_report = {
                    "source": attestation.get("source"),
                    "ticket": attestation.get("ticket"),
                    "checked_at": attestation["checked_at"],
                    "age_days": age_days,
                }
                if age_days is None or age_days > _DNC_ATTESTATION_MAX_AGE_DAYS:
                    reasons.append("dnc_check_stale")
        return {
            "contact_id": str(contact.id),
            "channel": channel,
            "cleared": not reasons,
            "reasons": reasons,
            "consent_granted": live,
            "do_not_contact": contact.do_not_contact,
            "attestation_required": attestation_required,
            "dnc_attestation": attestation_report,
        }


    @staticmethod
    def record_dnc_check(
        *,
        org_id: UUID,
        contact_id: UUID,
        source: str,
        ticket: str,
        checked_by_id: UUID,
    ) -> dict[str, Any]:
        """P152/H-03: record the operator's statutory DNC-registry
        check — the evidence the REGISTRY channels' clearance requires
        ({checked_at, source, ticket, checked_by} on the contact row).
        The compliance-mandated mutation is audited (the P96/P132
        doctrine: a failed emission rolls the write back)."""
        source = (source or "").strip()
        ticket = (ticket or "").strip()
        if len(source) < 3:
            raise ValidationError(
                "The DNC check must name its source (>= 3 chars — e.g. "
                "DNC_REGISTRY or MANUAL_REVIEW)."
            )
        if len(ticket) < 1:
            raise ValidationError(
                "The DNC check must carry the operator's ticket/reference."
            )
        contact = ConsentService.get_contact(org_id, contact_id)
        now = timezone.now()
        attestation = {
            "checked_at": now.isoformat(),
            "source": source,
            "ticket": ticket,
            "checked_by": str(checked_by_id),
        }
        with transaction.atomic():
            Contact.objects.filter(pk=contact.pk).update(dnc_attestation=attestation)
            _emit_pdpa_audit(
                user_id=checked_by_id,
                action="DNC_CHECK_RECORDED",
                entity_schema="invoicing",
                entity_table="contact",
                entity_id=contact.id,
                old_data=None,
                new_data={
                    "source": source,
                    "ticket": ticket,
                    "checked_at": attestation["checked_at"],
                },
            )
        return attestation


class SubjectAccessService:
    """The access + portability surface (the subject-access export)."""

    @staticmethod
    def verify_subject_access_export(subjects: Any, digest: str) -> bool:
        """P103/M-07b — the later-dispute verification: re-derive the
        digest of a payload and compare it with the digest the export
        carried (and the one anchored in the DATA_EXPORT audit row).
        A tampered payload fails; a truthful one re-derives identically.
        """
        return digest == _digest_subjects(subjects)

    @staticmethod
    def subject_access_report(org_id: UUID, *, email: str, user_id: UUID | None) -> dict[str, Any]:
        """The individual's holdings, ALWAYS-CALM.

        A stranger's email returns the same 200 shape with an empty
        subject set — no enumeration (the P101 always-calm doctrine).
        Every matched contact emits one DATA_EXPORT audit row.
        """
        from apps.core.models import InvoiceDocument, Payment

        contacts = list(
            Contact.objects.filter(org_id=org_id, email__iexact=email).order_by("created_at")
        )
        subjects = []
        for contact in contacts:
            consents = [
                _consent_row(record)
                for record in ConsentRecord.objects.filter(contact=contact).order_by(
                    "-granted_at", "-created_at"
                )
            ]
            documents = [
                {
                    "id": str(doc.id),
                    "document_type": doc.document_type,
                    "document_number": doc.document_number,
                    "status": doc.status,
                    "issue_date": str(doc.issue_date),
                    "due_date": str(doc.due_date),
                    "total_amount": str(doc.total_incl or 0),
                    "currency": doc.currency,
                }
                for doc in InvoiceDocument.objects.filter(contact=contact).order_by(
                    "-issue_date", "-id"
                )
            ]
            payments = [
                {
                    "id": str(payment.id),
                    "payment_date": str(payment.payment_date),
                    "amount": str(payment.amount),
                    "payment_method": payment.payment_method,
                }
                for payment in Payment.objects.filter(contact=contact).order_by(
                    "-payment_date", "-id"
                )
            ]
            subjects.append(
                {
                    "contact": _contact_profile(contact),
                    "consents": consents,
                    "documents": documents,
                    "payments": payments,
                }
            )
        # P103/M-07b: the digest of the COMPLETE export (the subjects list
        # is fully built here) — anchored in every matched contact's
        # DATA_EXPORT row + the response's integrity block.
        digest = _digest_subjects(subjects)
        for contact in contacts:
            _emit_pdpa_audit(
                user_id=user_id,
                action="DATA_EXPORT",
                entity_schema="invoicing",
                entity_table="contact",
                entity_id=contact.id,
                new_data={
                    "fields": _profile_field_names(),
                    # P103/M-07b: the digest anchored in the append-only
                    # trail — the tamper evidence for this export.
                    "algorithm": _INTEGRITY_ALGORITHM,
                    "digest": digest,
                },
            )
        return {
            "email": email,
            "generated_at": timezone.now().isoformat(),
            "count": len(subjects),
            "subjects": subjects,
            # P103/M-07b: the integrity block — the receiver re-derives
            # the SHA-256 of the canonical subjects JSON; the same digest
            # is anchored in the DATA_EXPORT audit row.
            "integrity": {
                "algorithm": _INTEGRITY_ALGORITHM,
                "digest": digest,
                "payload": "subjects",
            },
        }


class RetentionFloorBlockedError(Exception):
    """P114/M-04: the hard-erase request is INSIDE the IRAS floor (or
    hits the allocation RESTRICT hazard) — fail-closed with the
    retention-until derivation and the blocking documents, never a
    silent partial delete."""

    def __init__(
        self,
        retention_until: date | None,
        blocked_by: list[dict[str, str]],
        *,
        reason: str = "retention_floor",
        allocation_count: int = 0,
        payment_count: int = 0,
        payment_dates: Sequence[str] = (),
        transmission_log_count: int = 0,
    ) -> None:
        self.retention_until = retention_until
        self.blocked_by = blocked_by
        self.reason = reason
        self.allocation_count = allocation_count
        # P130/audit-1 F-04: the payments hazard's own payload — the
        # count + the dates of the banking.payment rows referencing the
        # contact (the DPO sees exactly the blockers).
        self.payment_count = payment_count
        self.payment_dates = list(payment_dates)
        # P278: the statutory-evidence hazard's own payload — the
        # transmission log rows that block the delete (the delivery
        # evidence IS the record, the row-11 doctrine enforced).
        self.transmission_log_count = transmission_log_count
        super().__init__(f"hard erase blocked: {reason}")


def _document_retention_until(doc: InvoiceDocument) -> date:
    """The IRAS floor for ONE document (the matrix's own rule: "5 years
    after the year of transaction") — P108's tax_point_date is the
    transaction basis when present, else the issue date."""
    basis = doc.tax_point_date or doc.issue_date
    return date(basis.year + 5, 12, 31)


class ErasureService:
    """The retention-floor-aware erasure (the erasure request surface)."""

    @staticmethod
    def erase_contact(
        org_id: UUID,
        contact_id: UUID,
        *,
        user_id: UUID | None,
        mode: str = "anonymise",
    ) -> dict[str, Any]:
        """P114/M-04: the two-mode erasure.

        ``mode="anonymise"`` (the default — the P102 behavior, unchanged):
        redact the PII columns; keep what the IRAS floor requires.

        ``mode="delete"`` (the hard-erase request — fail-closed): the
        IRAS floor is EVALUATED, not assumed — any anchored document
        still inside "5 years after the year of transaction" blocks the
        delete (RetentionFloorBlockedError → 409 with the blocking documents
        and the retention-until date); only a fully past-floor contact
        is hard-deleted (documents + contact row; the journal entries
        survive via SET_NULL; the transmission evidence survives — the
        matrix's row-11 doctrine).

        Returns a dict: ``{"contact", "mode", "deleted",
        "retention_until"}`` — the retention-until is derived in BOTH
        modes so the DPO console can always show the clock.
        """
        contact = ConsentService.get_contact(org_id, contact_id)
        retention_until = ErasureService.contact_retention_until(contact)

        if mode == "delete":
            ErasureService._hard_delete(contact, user_id=user_id,
                                        retention_until=retention_until)
            return {
                "contact": None,
                "mode": "delete",
                "deleted": True,
                "retention_until": retention_until,
            }

        already = contact.name.startswith("Anonymised") and not (contact.email or contact.phone)
        if already:
            return {
                "contact": contact,
                "mode": "anonymise",
                "deleted": False,
                "retention_until": retention_until,
            }
        with transaction.atomic():
            now = timezone.now()
            ConsentRecord.objects.filter(contact=contact, withdrawn_at__isnull=True).update(
                withdrawn_at=now, withdrawn_reason="contact erased (PDPA request)"
            )
            for field in ERASE_PII_FIELDS:
                setattr(contact, field, None)
            contact.name = f"Anonymised {str(contact.id)[:8]}"
            contact.is_active = False
            contact.save()
            # P132/M-02: the emission rides INSIDE the block — the
            # erase and its audit row are atomic (an un-audited erase
            # is exactly the PDPA accountability gap the s24 story
            # forbids).
            _emit_pdpa_audit(
                user_id=user_id,
                action="DATA_ERASE",
                entity_schema="invoicing",
                entity_table="contact",
                entity_id=contact.id,
                old_data={"redacted_fields": list(ERASE_PII_FIELDS)},
                new_data={"name": contact.name, "is_active": False},
            )
        return {
            "contact": contact,
            "mode": "anonymise",
            "deleted": False,
            "retention_until": retention_until,
        }

    # -----------------------------------------------------------------
    # P114: the hard-delete path + the floor derivation
    # -----------------------------------------------------------------

    @staticmethod
    def contact_retention_until(contact: Contact) -> date | None:
        """The contact's IRAS floor: the MAX retention-until across its
        anchored documents (None when no documents anchor it)."""
        from apps.core.models import InvoiceDocument

        until = None
        docs = InvoiceDocument.objects.filter(org_id=contact.org_id, contact=contact)
        for doc in docs.only("tax_point_date", "issue_date"):
            d = _document_retention_until(doc)
            if until is None or d > until:
                until = d
        return until

    @staticmethod
    def _hard_delete(
        contact: Contact, *, user_id: UUID | None, retention_until: date | None
    ) -> None:
        """The fail-closed gate + the past-floor hard delete.

        Never a silent partial delete: any in-window document, any
        surviving payment allocation, or any payment still referencing
        the contact raises RetentionFloorBlockedError and the
        transaction never opens.
        """
        from apps.core.models import InvoiceDocument, Payment, PaymentAllocation

        docs = list(
            InvoiceDocument.objects.filter(org_id=contact.org_id, contact=contact)
            .only("id", "document_number", "tax_point_date", "issue_date")
        )

        # the allocation RESTRICT hazard FIRST (a paid document's trail
        # can never be hard-deleted, past-floor or not)
        alloc_count = PaymentAllocation.objects.filter(document__in=docs).count()
        if alloc_count:
            raise RetentionFloorBlockedError(
                retention_until, [], reason="payment_allocations",
                allocation_count=alloc_count,
            )

        # P278 (report 2's LSG26-M05, the v1.2.92 retention rung): the
        # statutory-evidence hazard. The transmission log's document FK
        # is ON DELETE RESTRICT at the DDL now — the matrix's row-11
        # doctrine (the delivery evidence IS the record) is ENFORCED,
        # not assumed. A document with a live transmission log blocks
        # the hard delete with the same typed 409: the statutory
        # evidence family is the retention floor's own extension.
        from apps.peppol.models import PeppolTransmissionLog

        log_count = PeppolTransmissionLog.objects.filter(
            org_id=contact.org_id, document_id__in=[d.id for d in docs]
        ).count()
        if log_count:
            raise RetentionFloorBlockedError(
                retention_until, [], reason="statutory_evidence",
                transmission_log_count=log_count,
            )

        # the IRAS floor: every blocking document, named
        # P119 (audit L-01): the Singapore date — the retention floor
        # must not lapse eight hours early (the UTC date is yesterday
        # between 00:00 and 08:00 SGT).
        today = timezone.localdate()
        blocked = [
            {
                "document_number": d.document_number,
                "document_date": (d.tax_point_date or d.issue_date).isoformat(),
                "retention_until": _document_retention_until(d).isoformat(),
            }
            for d in docs
            if _document_retention_until(d) >= today
        ]
        if blocked:
            raise RetentionFloorBlockedError(
                retention_until, blocked, reason="retention_floor"
            )

        # P130/audit-1 F-04: the payments pre-check. The two gates above
        # cover ALLOCATIONS on the contact's documents and the documents'
        # own floor — but banking.payment.contact_id is a plain FK (NO
        # ACTION at the DDL, RESTRICT at the model): a payment still
        # referencing the contact (an unallocated deposit, or a payment
        # on a contact with no documents) would make contact.delete()
        # raise the collector's RestrictedError as an opaque 500. The
        # gate fails CLEAN: the same typed 409 with the payment
        # count/dates and the SAME retention derivation — payments are
        # financial records, so the matrix's own "5 years after the
        # year of transaction" rule applies, derived from the EARLIEST
        # payment.
        payments = list(
            Payment.objects.filter(org_id=contact.org_id, contact=contact)
            .only("payment_date")
            .order_by("payment_date")
        )
        if payments:
            raise RetentionFloorBlockedError(
                date(payments[0].payment_date.year + 5, 12, 31),
                [],
                reason="payments",
                payment_count=len(payments),
                payment_dates=[p.payment_date.isoformat() for p in payments],
            )

        # past-floor: the hard delete, one transaction. The audit row
        # lands BEFORE the delete — append_event derives the org from a
        # LIVE whitelisted entity row (the P96 live-row doctrine), so
        # the DATA_DELETE emission must ride the still-live contact;
        # the append-only audit.event_log row itself then SURVIVES the
        # delete (its own table is never touched) — the trail outlives
        # the rows it records.
        with transaction.atomic():
            _emit_pdpa_audit(
                user_id=user_id,
                # 'DELETE' — the audit.event_log action CHECK's own
                # vocabulary (DATA_ERASE is the P102 anonymise; the hard
                # delete is the plain DELETE action, the unallocate
                # precedent's choice for its own delete emission).
                action="DELETE",
                entity_schema="invoicing",
                entity_table="contact",
                entity_id=contact.id,
                old_data={
                    "operation": "PDPA_HARD_DELETE",
                    "deleted_documents": [d.document_number for d in docs],
                },
                new_data={"mode": "delete", "retention_until": str(retention_until)},
            )
            InvoiceDocument.objects.filter(
                org_id=contact.org_id, contact=contact
            ).delete()  # lines CASCADE; the journal entries SURVIVE with
            # their plain source_id UUID (NO FK by design — the
            # immutability doctrine: the GL truth outlives the document
            # row, the reference dangles by design); the transmission
            # log rows never reach this path (the statutory-evidence
            # gate above refused the delete when any log row references
            # the documents — matrix row 11 enforced by the v1.2.92
            # RESTRICT rung, P278)
            contact.delete()


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _contact_profile(contact: Contact) -> dict[str, Any]:
    """The full PII profile (the subject-access copy — never masked)."""
    return {
        "id": str(contact.id),
        "name": contact.name,
        "company_name": contact.company_name,
        "legal_name": contact.legal_name,
        "contact_type": contact.contact_type,
        "uen": contact.uen,
        "gst_reg_number": contact.gst_reg_number,
        "email": contact.email,
        "phone": contact.phone,
        "fax": contact.fax,
        "website": contact.website,
        "address_line_1": contact.address_line_1,
        "address_line_2": contact.address_line_2,
        "city": contact.city,
        "state_province": contact.state_province,
        "postal_code": contact.postal_code,
        "country": contact.country,
        "peppol_id": contact.peppol_id,
        "do_not_contact": contact.do_not_contact,
        "is_active": contact.is_active,
        "created_at": str(contact.created_at),
        "updated_at": str(contact.updated_at),
    }


def _profile_field_names() -> list[str]:
    return [
        "name",
        "company_name",
        "legal_name",
        "uen",
        "gst_reg_number",
        "email",
        "phone",
        "fax",
        "website",
        "address_line_1",
        "address_line_2",
        "city",
        "state_province",
        "postal_code",
        "peppol_id",
    ]


def _consent_row(record: ConsentRecord) -> dict[str, Any]:
    return {
        "id": str(record.id),
        "purpose": record.purpose,
        "channel": record.channel,
        "granted_at": str(record.granted_at),
        "source": record.source,
        "withdrawn_at": str(record.withdrawn_at) if record.withdrawn_at else None,
        "withdrawn_reason": record.withdrawn_reason,
        "superseded_at": str(record.superseded_at) if record.superseded_at else None,
        "is_live": record.is_live,
    }


def _parse_iso(value: str) -> datetime | None:
    """P152: the attestation's checked_at is stored as ISO text — the
    JSONB value has no timestamp type; parse defensively (None on a
    malformed value → the stale gate refuses)."""
    from datetime import datetime

    try:
        return datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def _emit_pdpa_audit(
    *,
    user_id: UUID | None,
    action: str,
    entity_schema: str,
    entity_table: str,
    entity_id: UUID,
    old_data: dict[str, Any] | None = None,
    new_data: dict[str, Any] | None = None,
) -> None:
    """The P96 service-level emission discipline: append-only through
    the SECURITY DEFINER writer (the org derived from the whitelisted
    entity row).

    P132/M-02 (audit 2): the emission is CRITICAL — the PDPA events
    (consent grant/withdraw, subject-access, erasure) are
    compliance-mandated mutations: an un-audited erase is exactly the
    accountability gap the s24 story forbids. A failed emission
    re-raises and the caller's atomic block rolls the mutation back
    (every call site sits inside one — verified in the P132 §0
    ledger)."""
    AuditEventLog.emit(
        user_id=user_id,
        action=action,
        entity_schema=entity_schema,
        entity_table=entity_table,
        entity_id=entity_id,
        old_data=old_data,
        new_data=new_data,
        critical=True,
    )
