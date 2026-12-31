"""P152 / Leg A — the DNC-check evidence (audit 2's H-03): the
operator's statutory DNC-registry check made a system control.

The problem (confirmed at source at ``71532b7d``): the DNC Registry
check is an operator manual duty — ``marketing_clearance``'s
two-source gate (a live MARKETING consent + the do-not-contact flag
unset) can pass while the statutory check was never done, exposing
the organisation to unsolicited-marketing liability under PDPA s.43.

The fix (the audit's own shape, rung v1.2.41 COLUMN-ONLY):
``core.contact.dnc_attestation`` (JSONB) — the evidence record
(``{checked_at, source, ticket, checked_by}``) that the REGISTRY
channels (SMS, PHONE — the DNC Registry covers Singapore telephone
numbers; email is not registry-checkable and keeps the consent +
unsubscribe regime) must carry FRESHLY (within 30 days) before the
clearance clears. The typed reasons gain ``dnc_check_missing`` /
``dnc_check_stale``; the write path is the can_manage_org-gated
``POST /invoicing/contacts/{id}/dnc-check/`` with a P96 audit row —
the compliance-mandated mutation is audited.
"""

import json
import uuid
from datetime import timedelta
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import (
    AppUser,
    AuditEventLog,
    ConsentRecord,
    Contact,
    Organisation,
    Role,
    UserOrganisation,
)
from apps.core.services.pdpa_service import ConsentService

pytestmark = pytest.mark.django_db


def _book(channels: tuple[str, ...] = ("SMS", "EMAIL")):
    """An org + an owner (can_manage_org) + a contact with live
    MARKETING consents for the channels — the consent gate passes, so
    the attestation gate is the only variable under test."""
    org = Organisation.objects.create(
        name=f"DNC Org {uuid.uuid4().hex[:6]}",
        entity_type="PRIVATE_LIMITED",
        base_currency="SGD",
    )
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"owner_{uuid.uuid4().hex[:8]}@example.com",
        full_name="DNC Owner",
        is_active=True,
    )
    user.set_password("testpassword123")
    user.save()
    role = Role.objects.create(org=org, name="Owner", can_manage_org=True)
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True,
        invited_at=timezone.now(), accepted_at=timezone.now(),
    )
    contact = Contact.objects.create(
        org=org,
        contact_type="CUSTOMER",
        name="DNC Contact",
        email="dnc.contact@example.com",
        phone="+6591234567",
    )
    for channel in channels:
        ConsentRecord.objects.create(
            org=org,
            contact=contact,
            purpose="MARKETING",
            channel=channel,
            granted_at=timezone.now() - timedelta(days=1),
        )
    return user, org, contact


class TestTheClearanceGateP152:
    def test_a_registry_channel_without_an_attestation_is_refused(self) -> None:
        """THE fix: the SMS clearance no longer passes on the consent
        gate alone — the registry check's evidence is required."""
        _, org, contact = _book()
        result = ConsentService.marketing_clearance(org.id, contact.id, "SMS")
        assert result["attestation_required"] is True
        assert result["cleared"] is False
        assert "dnc_check_missing" in result["reasons"]

    def test_a_fresh_attestation_clears_the_registry_channel(self) -> None:
        user, org, contact = _book()
        ConsentService.record_dnc_check(
            org_id=org.id,
            contact_id=contact.id,
            source="DNC_REGISTRY",
            ticket="IRAS-2026-0042",
            checked_by_id=user.id,
        )
        result = ConsentService.marketing_clearance(org.id, contact.id, "SMS")
        assert result["cleared"] is True
        assert result["reasons"] == []
        # the evidence block: the receipt the operator can show
        att = result["dnc_attestation"]
        assert att["source"] == "DNC_REGISTRY"
        assert att["ticket"] == "IRAS-2026-0042"
        assert att["age_days"] == 0

    def test_a_stale_attestation_is_refused(self) -> None:
        """The 30-day freshness window — the registry check is a
        campaign-time control, not a one-off."""
        user, org, contact = _book()
        ConsentService.record_dnc_check(
            org_id=org.id,
            contact_id=contact.id,
            source="DNC_REGISTRY",
            ticket="IRAS-2026-0042",
            checked_by_id=user.id,
        )
        # age the attestation past the window (refresh first — the
        # service wrote the DB, not this in-memory object)
        contact.refresh_from_db()
        stale = json.loads(json.dumps(contact.dnc_attestation))
        stale["checked_at"] = (
            timezone.now() - timedelta(days=31)
        ).isoformat()
        Contact.objects.filter(pk=contact.pk).update(dnc_attestation=stale)
        result = ConsentService.marketing_clearance(org.id, contact.id, "SMS")
        assert result["cleared"] is False
        assert "dnc_check_stale" in result["reasons"]
        assert result["dnc_attestation"]["age_days"] >= 31

    def test_email_never_requires_an_attestation(self) -> None:
        """The statutory-honest shape: the DNC Registry does not cover
        email addresses — the consent + unsubscribe regime governs it;
        the two-source gate stands alone for EMAIL."""
        _, org, contact = _book()
        result = ConsentService.marketing_clearance(org.id, contact.id, "EMAIL")
        assert result["attestation_required"] is False
        assert result["cleared"] is True  # the live consent + no flag

    def test_the_do_not_contact_flag_still_refuses_everything(self) -> None:
        user, org, contact = _book()
        ConsentService.record_dnc_check(
            org_id=org.id, contact_id=contact.id,
            source="DNC_REGISTRY", ticket="T1", checked_by_id=user.id,
        )
        Contact.objects.filter(pk=contact.pk).update(do_not_contact=True)
        result = ConsentService.marketing_clearance(org.id, contact.id, "SMS")
        assert result["cleared"] is False
        assert "do_not_contact" in result["reasons"]


class TestTheWritePathP152:
    def test_record_dnc_check_writes_the_evidence_and_the_audit_row(self) -> None:
        """The compliance mutation is audited — the P96/P132 doctrine."""
        user, org, contact = _book()
        before = AuditEventLog.objects.filter(action="DNC_CHECK_RECORDED").count()
        ConsentService.record_dnc_check(
            org_id=org.id,
            contact_id=contact.id,
            source="DNC_REGISTRY",
            ticket="IRAS-2026-0042",
            checked_by_id=user.id,
        )
        contact.refresh_from_db()
        att = contact.dnc_attestation
        assert att["source"] == "DNC_REGISTRY"
        assert att["ticket"] == "IRAS-2026-0042"
        assert att["checked_by"] == str(user.id)
        assert att["checked_at"]
        # the audit row (the DNC_CHECK_RECORDED action — the contact
        # row's own UPDATE trail rides the DB-level trigger, separate
        # and legitimate, per the P102 pattern)
        assert AuditEventLog.objects.filter(action="DNC_CHECK_RECORDED").count() == before + 1
        row = (
            AuditEventLog.objects.filter(action="DNC_CHECK_RECORDED")
            .order_by("-created_at")
            .first()
        )
        assert row is not None
        assert row.new_data["ticket"] == "IRAS-2026-0042"

    def test_the_source_and_ticket_are_required(self) -> None:
        """An empty attestation is worse than none — the evidence must
        name its source and carry the operator's ticket."""
        user, org, contact = _book()
        from common.exceptions import ValidationError

        with pytest.raises(ValidationError):
            ConsentService.record_dnc_check(
                org_id=org.id, contact_id=contact.id,
                source="", ticket="T1", checked_by_id=user.id,
            )
        with pytest.raises(ValidationError):
            ConsentService.record_dnc_check(
                org_id=org.id, contact_id=contact.id,
                source="DNC_REGISTRY", ticket="", checked_by_id=user.id,
            )


class TestTheRungSourceGatesP152:
    def test_the_schema_rung_carries_the_column(self) -> None:
        sql = Path("database_schema.sql").read_text(encoding="utf-8")
        assert "dnc_attestation" in sql, "the v1.2.41 column"
        # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 45/150: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 45/150).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 45/150 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in sql, "the header bump (P285 in-step)"

    def test_the_model_carries_the_field(self) -> None:
        model = Path("apps/core/models/contact.py").read_text(encoding="utf-8")
        assert "dnc_attestation" in model, "the model field"
