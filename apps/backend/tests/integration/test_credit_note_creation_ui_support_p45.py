"""
P45/BE-P45-M1: the documents list's `related_document_id` filter —
the already-credited query the credit-note creation UI needs.

The P45 gap: the backend fully supports credit-note creation
(POST /invoicing/documents/ with document_type=SALES_CREDIT_NOTE +
related_document_id — the P14/H-4 same-contact/direction/non-VOID
rules + the P18/BE-M2/M6 locked cumulative cap), but no UI surface
creates one, and no list query can ask "which credit notes correct
THIS invoice" — the existing filter vocabulary (type/status/contact/
date/search) has no related-document dimension. The credit-note form's
remaining-creditable display (the original total − the already-credited)
needs exactly that query.

The additive contract (the P24 back-compat shape preserved):
  - `?related_document_id=<uuid>` filters the list to documents whose
    related_document_id matches (composed with every existing filter);
  - garbage values raise the typed 400 (the contact_id parse
    convention — P9/S-1);
  - the param-absent response stays byte-identical {results, count}.

RED gates (the base tree): the filter does not filter (the param is
ignored — every org credit note returns for any original) and the
garbage param is not a 400.

Controls (PASS on the base tree, must stay green): the param-absent
envelope shape + an original with no credit notes against a fresh org
returns the empty set.
"""

from __future__ import annotations

import datetime
from typing import TYPE_CHECKING

import pytest
from rest_framework import status

from tests.conftest import create_test_contact, create_test_invoice

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import AppUser, Organisation

# The fiscal window the test_fiscal_period fixture opens (January 2024).
OPEN_PERIOD_DATE = datetime.date(2024, 1, 15)


def _credit_note_for(org, original, contact, number):
    """A credit note correcting `original` (the P14/H-4 shape: same
    contact, related_document set)."""
    return create_test_invoice(
        org,
        contact,
        status="DRAFT",
        document_type="SALES_CREDIT_NOTE",
        document_number=number,
        related_document=original,
        issue_date=OPEN_PERIOD_DATE,
        due_date=OPEN_PERIOD_DATE + datetime.timedelta(days=30),
    )


def _original_invoice(org, contact, number):
    return create_test_invoice(
        org,
        contact,
        status="APPROVED",
        document_number=number,
        issue_date=OPEN_PERIOD_DATE,
        due_date=OPEN_PERIOD_DATE + datetime.timedelta(days=30),
    )


@pytest.mark.django_db
class TestRelatedDocumentIdListFilter:
    """The credit-note creation UI's already-credited query."""

    def test_filter_returns_only_cns_correcting_the_original(
        self, auth_client: APIClient, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        """RED on the base tree: two originals each with a credit note —
        the filtered list must return ONLY the CN correcting the asked
        original (the base view ignores the param and returns both)."""
        contact = create_test_contact(test_organisation)
        original_a = _original_invoice(test_organisation, contact, "INV-90001")
        original_b = _original_invoice(test_organisation, contact, "INV-90002")
        cn_a = _credit_note_for(test_organisation, original_a, contact, "DRAFT-CN-90001")
        _credit_note_for(test_organisation, original_b, contact, "DRAFT-CN-90002")

        url = (
            f"/api/v1/{test_organisation.id}/invoicing/documents/"
            f"?type=SALES_CREDIT_NOTE&related_document_id={original_a.id}"
        )
        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK, response.data
        results = response.json()["results"]
        assert len(results) == 1, (
            "the related_document_id filter must return only the credit "
            f"notes correcting the asked original (got {len(results)} rows)"
        )
        assert results[0]["document_number"] == cn_a.document_number

    def test_filter_composes_with_contact_id(self, auth_client, test_user, test_organisation):
        """RED on the base tree: the filter composes with the existing
        contact_id dimension — the intersection, not a union."""
        contact_1 = create_test_contact(test_organisation, email="p45-a@example.sg")
        contact_2 = create_test_contact(test_organisation, email="p45-b@example.sg")
        original_1 = _original_invoice(test_organisation, contact_1, "INV-90011")
        original_2 = _original_invoice(test_organisation, contact_2, "INV-90012")
        cn_1 = _credit_note_for(test_organisation, original_1, contact_1, "DRAFT-CN-90011")
        _credit_note_for(test_organisation, original_2, contact_2, "DRAFT-CN-90012")

        url = (
            f"/api/v1/{test_organisation.id}/invoicing/documents/"
            f"?type=SALES_CREDIT_NOTE&related_document_id={original_1.id}"
            f"&contact_id={contact_1.id}"
        )
        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK, response.data
        results = response.json()["results"]
        assert len(results) == 1, (
            "the related_document_id filter must compose with contact_id "
            f"(the intersection — got {len(results)} rows)"
        )
        assert results[0]["document_number"] == cn_1.document_number

    def test_garbage_related_document_id_is_typed_400(
        self, auth_client: APIClient, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        """RED on the base tree: a non-UUID value is the typed 400 (the
        contact_id parse convention) — the base view ignores it."""
        url = f"/api/v1/{test_organisation.id}/invoicing/documents/?related_document_id=not-a-uuid"
        response = auth_client.get(url)

        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            "a garbage related_document_id must surface as the typed 400, not be silently ignored"
        )

    # -------------------------------------------------------------------
    # Controls (PASS on the base tree; must stay green)
    # -------------------------------------------------------------------

    def test_param_absent_envelope_is_unchanged(self, auth_client, test_user, test_organisation):
        """Control: the param-absent response keeps the P24 back-compat
        shape {results, count} (no pagination keys)."""
        contact = create_test_contact(test_organisation)
        original = _original_invoice(test_organisation, contact, "INV-90021")
        _credit_note_for(test_organisation, original, contact, "DRAFT-CN-90021")

        url = f"/api/v1/{test_organisation.id}/invoicing/documents/?type=SALES_CREDIT_NOTE"
        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK, response.data
        body = response.json()
        assert set(body.keys()) == {"results", "count"}, (
            f"the param-absent envelope must stay byte-identical (got keys {sorted(body.keys())})"
        )
        assert body["count"] == 1
        assert len(body["results"]) == 1

    def test_original_with_no_credit_notes_returns_empty(
        self, auth_client: APIClient, test_user: AppUser, test_organisation: Organisation
    ) -> None:
        """Control: the filtered list for an original with no credit
        notes is the empty set (a fresh org has no CNs at all)."""
        contact = create_test_contact(test_organisation)
        original = _original_invoice(test_organisation, contact, "INV-90031")

        url = (
            f"/api/v1/{test_organisation.id}/invoicing/documents/"
            f"?type=SALES_CREDIT_NOTE&related_document_id={original.id}"
        )
        response = auth_client.get(url)

        assert response.status_code == status.HTTP_200_OK, response.data
        body = response.json()
        assert body["count"] == 0
        assert body["results"] == []
