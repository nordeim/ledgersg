"""P203 / the ADR-P202 execution contract (step 2) — the two regime
vocabularies, the schema cut's own rows.

``docs/ADR-P202-RC-OVR-regime.md`` §2: LedgerSG models the RC and OVR
regimes as separate registration classes on the organisation — the
four-word vocabulary ``('NONE','DOMESTIC','RC','OVR')`` (at most ONE
regime per organisation in this first cut, the ADR's own YAGNI rider)
— and the assessable flags at the document grain: ONE supply-class
vocabulary ``('STANDARD','IMPORTED_SERVICE','IMPORTED_LVG',
'REMOTE_SERVICE','LVG')`` carrying BOTH sides (the imported classes
mark the purchase side — the RC assessable's "flagged imported
services"; the remote/LVG classes mark the sales side — the OVR
assessable's "the remote/LVG flags on the document").

The schema rung v1.2.60 (ADD COLUMN ONLY x2 + the two CHECK
constraints — the P182 DDL-CHECK precedent): the census HOLDS at
42/141 (a CHECK is not a policy — the v1.2.54/v1.2.57/v1.2.59
ADD-COLUMN precedents).

The GST-critical rider (the P194/M-08 doctrine): the registration
regime is the tax-registration shape — ``gst_registration_regime``
joins ``_GST_CRITICAL_SETTINGS`` so the settings PATCH demands the
fresh step-up window (scope ``gst_settings``) like
``gst_registered``/``gst_reg_number`` already do.
"""

from __future__ import annotations

import uuid

import pytest
from django.db import IntegrityError, connection
from rest_framework import serializers

from apps.core.models import InvoiceDocument, Organisation
from apps.core.serializers.organisation import OrganisationSettingsSerializer
from apps.invoicing.serializers import InvoiceDocumentCreateSerializer
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

# The ADR-P202 §2 vocabulary (verbatim — the four registration classes)
REGIME_WORDS = ("NONE", "DOMESTIC", "RC", "OVR")
# The supply-class vocabulary: both sides in ONE column (the ADR's own
# "flagged imported-services" purchase-side word + "the remote/LVG
# flags" sales-side words; STANDARD = today's ordinary supply)
SUPPLY_WORDS = (
    "STANDARD",
    "IMPORTED_SERVICE",
    "IMPORTED_LVG",
    "REMOTE_SERVICE",
    "LVG",
)


class TestTheRegimeVocabularyP203:
    """The organisation column: the four words persist, the fifth
    refuses at the DDL's own CHECK (the house IntegrityError pattern —
    the reminder-outbox module's UNIQUE row is the precedent)."""

    def test_the_regime_column_exists_with_the_none_default(self) -> None:
        org = Organisation.objects.create(
            name=f"p203-regime-{uuid.uuid4().hex[:6]}",
            uen="T21LL1234A",
            entity_type="PARTNERSHIP",
        )
        assert org.gst_registration_regime == "NONE", (
            "the default posture is NONE — today's behaviour (the ADR §2: "
            "the default 'the existing posture'; a pre-rung org re-reads "
            "as NONE, never as an error)"
        )

    def test_the_four_words_persist(self) -> None:
        for word in REGIME_WORDS:
            org = Organisation.objects.create(
                name=f"p203-regime-{word}-{uuid.uuid4().hex[:6]}",
                uen=f"T21LL123{uuid.uuid4().hex[:6].upper()}",
                entity_type="PARTNERSHIP",
            )
            Organisation.objects.filter(id=org.id).update(
                gst_registration_regime=word
            )
            assert (
                Organisation.objects.get(id=org.id).gst_registration_regime
                == word
            ), f"the word {word} must persist (the ADR's own vocabulary)"

    def test_the_fifth_word_refuses_at_the_check(self) -> None:
        org = Organisation.objects.create(
            name=f"p203-regime-refusal-{uuid.uuid4().hex[:6]}",
            uen="T21LL1234A",
            entity_type="PARTNERSHIP",
        )
        # the DDL's own refusal (no savepoint catch — the raw UPDATE
        # under the CHECK raises the IntegrityError the vocabulary
        # arbitrates with; the p186 UNIQUE row is the precedent)
        with pytest.raises(IntegrityError), connection.cursor() as cursor:
            cursor.execute(
                "UPDATE core.organisation "
                "SET gst_registration_regime = 'QUEBEC' WHERE id = %s",
                [org.id],
            )


class TestTheSupplyClassVocabularyP203:
    """The document column: the five words persist, the sixth refuses
    at the DDL's own CHECK."""

    def test_the_supply_class_column_exists_with_the_standard_default(
        self,
    ) -> None:
        org = Organisation.objects.create(
            name=f"p203-supply-{uuid.uuid4().hex[:6]}",
            uen="T21LL1234A",
            entity_type="PARTNERSHIP",
        )
        contact = create_test_contact(org, is_supplier=True)
        doc = create_test_invoice(
            org, contact, document_type="PURCHASE_INVOICE", status="DRAFT"
        )
        assert doc.supply_class == "STANDARD", (
            "the default is the ordinary supply — today's documents "
            "re-read as STANDARD, never as an error (the additive-first "
            "doctrine)"
        )

    def test_the_five_words_persist(self) -> None:
        org = Organisation.objects.create(
            name=f"p203-supply-words-{uuid.uuid4().hex[:6]}",
            uen="T21LL1234A",
            entity_type="PARTNERSHIP",
        )
        for word in SUPPLY_WORDS:
            contact = create_test_contact(org, is_supplier=True)
            doc = create_test_invoice(
                org, contact, document_type="PURCHASE_INVOICE", status="DRAFT"
            )
            InvoiceDocument.objects.filter(id=doc.id).update(supply_class=word)
            assert (
                InvoiceDocument.objects.get(id=doc.id).supply_class == word
            ), f"the word {word} must persist (the assessable vocabulary)"

    def test_the_sixth_word_refuses_at_the_check(self) -> None:
        org = Organisation.objects.create(
            name=f"p203-supply-refusal-{uuid.uuid4().hex[:6]}",
            uen="T21LL1234A",
            entity_type="PARTNERSHIP",
        )
        contact = create_test_contact(org, is_supplier=True)
        doc = create_test_invoice(
            org, contact, document_type="PURCHASE_INVOICE", status="DRAFT"
        )
        with pytest.raises(IntegrityError), connection.cursor() as cursor:
            cursor.execute(
                "UPDATE invoicing.document "
                "SET supply_class = 'SMUGGLED' WHERE id = %s",
                [doc.id],
            )


class TestTheSerializerSurfacesP203:
    """The typed API surfaces: the org settings PATCH gains the regime
    ChoiceField (the P11/M-5 doctrine — a vocabulary field is a
    ChoiceField, never free text that violates the CHECK with a 500);
    the document create serializer gains the supply_class ChoiceField
    (the same doctrine); the regime joins the GST-critical subset (the
    P194/M-08 doctrine — the tax-registration shape demands step-up)."""

    def test_the_settings_serializer_carries_the_regime_choice(self) -> None:
        serializer = OrganisationSettingsSerializer()
        assert "gst_registration_regime" in serializer.fields, (
            "the settings PATCH's allowlist must carry the regime word "
            "(the operator sets the class through the typed seam)"
        )
        field = serializer.fields["gst_registration_regime"]
        assert isinstance(field, serializers.ChoiceField), (
            "the P11/M-5 doctrine: a vocabulary field is a ChoiceField — "
            "free text violates the DB CHECK with an IntegrityError 500"
        )
        assert set(field.choices) == set(REGIME_WORDS), (
            "the choices are the ADR's own four words"
        )

    def test_the_document_serializer_carries_the_supply_class_choice(
        self,
    ) -> None:
        serializer = InvoiceDocumentCreateSerializer()
        assert "supply_class" in serializer.fields, (
            "the document create payload carries the supply class (the "
            "assessable flag's typed seam)"
        )
        field = serializer.fields["supply_class"]
        assert isinstance(field, serializers.ChoiceField)
        assert set(field.choices) == set(SUPPLY_WORDS), (
            "the choices are the assessable vocabulary's own five words"
        )

    def test_the_regime_joins_the_gst_critical_step_up_subset(self) -> None:
        from apps.core.views.organisations import _GST_CRITICAL_SETTINGS

        assert "gst_registration_regime" in _GST_CRITICAL_SETTINGS, (
            "the P194/M-08 doctrine: the registration regime is the "
            "tax-registration shape — a PATCH touching it must demand "
            "the fresh step-up window (scope gst_settings) exactly like "
            "gst_registered/gst_reg_number already do"
        )
