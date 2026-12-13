"""P206 (audit 2026-12-13 report 2: R9-M1) — the journal create
surface's ``source_type`` forgery closes at the API boundary.

R9-M1's measured truth: ``JournalEntryCreateSerializer`` accepts all
twelve ``source_type`` choices (SALES_INVOICE, PAYMENT_RECEIVED,
REVERSAL, ...) with an OPTIONAL ``source_id`` — a client can POST an
entry typed ``SALES_INVOICE`` with no source document, and the stored
row carries a system-looking posting provenance: the GL's GST control
accounts move without a Box 6 movement (the silent
GL-to-F5 reconciliation break) and the entry's audit trail claims a
source it never had.

The fix: the API create surface restricts ``source_type`` to MANUAL —
the operator's own channel. The system vocabulary stays the SERVICES'
own (the invoice/posting services write their ``source_type``
internally, never through this serializer).
"""

import uuid
from datetime import date, timedelta

import pytest
from django.utils import timezone

from apps.core.models import AppUser, Organisation, Role, UserOrganisation
from apps.journal.serializers import JournalEntryCreateSerializer

pytestmark = pytest.mark.django_db


def _actor(domain: str = "p206j.test") -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"journalist@{domain}",
        full_name="P206 Journalist",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timedelta(days=14),
        email_verified_at=timezone.now(),
    )
    user.set_password("testpassword123")
    user.save()
    return user


def _org(user: AppUser) -> Organisation:
    org = Organisation.objects.create(
        name=f"Journal Guard Org {uuid.uuid4().hex[:8]}",
        uen=f"UEN{uuid.uuid4().hex[:8]}",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
    )
    role = Role.objects.create(
        org=org, name="Owner", can_manage_org=True, can_create_journals=True
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    return org


def _payload(source_type: str) -> dict[str, object]:
    return {
        "entry_date": "2026-03-01",
        "source_type": source_type,
        "narration": "P206 guard probe",
        "lines": [
            {
                "account_id": str(uuid.uuid4()),
                "debit": "100.0000",
                "credit": "0.0000",
                "description": "line a",
            },
            {
                "account_id": str(uuid.uuid4()),
                "debit": "0.0000",
                "credit": "100.0000",
                "description": "line b",
            },
        ],
    }


class TestJournalSourceTypeGuardP206:
    def test_a_forged_system_source_type_is_refused(self) -> None:
        """RED for R9-M1: a POST-typed ``SALES_INVOICE`` source (no
        source document, no service provenance) is refused at the
        serializer — the API's own channel is MANUAL alone."""
        serializer = JournalEntryCreateSerializer(data=_payload("SALES_INVOICE"))
        assert not serializer.is_valid(), (
            "the forged system posting must not validate — MANUAL is "
            "the API create surface's only source_type"
        )
        assert "source_type" in serializer.errors

    def test_the_reversal_vocabulary_is_refused_too(self) -> None:
        """The system's other internal vocabularies (PAYMENT_RECEIVED,
        REVERSAL, YEAR_END, ...) are equally not the API's own — each
        is refused."""
        for forged in (
            "PAYMENT_RECEIVED",
            "PURCHASE_INVOICE",
            "REVERSAL",
            "YEAR_END",
            "OPENING_BALANCE",
        ):
            serializer = JournalEntryCreateSerializer(data=_payload(forged))
            assert not serializer.is_valid(), (
                f"{forged} is a system vocabulary, not an API create "
                "surface choice"
            )
            assert "source_type" in serializer.errors

    def test_manual_still_validates(self) -> None:
        """The ordinary operator row is unchanged: MANUAL validates
        (the balance/2-line shape unchanged — the pre-fix behaviour
        byte-identical)."""
        serializer = JournalEntryCreateSerializer(data=_payload("MANUAL"))
        assert serializer.is_valid(), (
            serializer.errors
        )
        assert serializer.validated_data["source_type"] == "MANUAL"
