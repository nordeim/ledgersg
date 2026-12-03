"""P83/PEPPOL — the overdue-marking sweep's own unit truth suite.

The P83 context (the audit's F-10 residue, verified in source this
session): the P81 sprint closed the F-10 surface — the
``peppol-overdue-sweep`` beat row (seeded by
``scripts/seed_beat_tasks.py``) and the sweep itself
(``apps.peppol.tasks.mark_overdue_documents_task``) exist, and the
seeder's idempotence is test-pinned — but the TASK function itself has
zero direct test consumers (verified: ``grep -rn mark_overdue
apps/backend/tests/`` → 0 hits). A regression in the sweep's filter
(past-due only), its status guard (APPROVED only) or its org iteration
(RLS tenant context per org) would pass every CI run.

These tests pin the sweep's own contract:
- an APPROVED document past its due date flips to OVERDUE;
- a future-dated APPROVED document stays APPROVED;
- a non-APPROVED past-due document is untouched (the state machine's
  own accepted transition source set);
- the return shape is ``{"marked": n}``;
- the sweep iterates orgs and scopes each batch to that org's tenant
  (a past-due document in another org is also marked — the sweep is
  housekeeping, org by org, not a one-org bug).
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db


def _today() -> date:
    """The task's own clock: the UTC calendar date the sweep filters by.

    P84 (the date-line independence doctrine): the sweep filters
    ``due_date__lt=timezone.now().date()`` — the UTC calendar date —
    while ``date.today()`` is the SERVER-LOCAL date (UTC+8 under the
    repo's Asia/Singapore TIME_ZONE). Between 16:00 UTC and midnight
    UTC the two disagree, so a fixture computed with ``date.today()``
    can claim a document is "past due" that the task's own UTC filter
    says is due TODAY — the exact date-line flakiness the P83 suite
    shipped with (it passed at authoring time because that run happened
    inside the window where both dates agree). Every date in this suite
    is derived from the SAME clock the task filters with, so the
    suite's truth is date-line-independent at any hour.
    """
    from django.utils import timezone

    return timezone.now().date()


class TestMarkOverdueDocumentsTask:
    """The F-10 producer's own contract (the P83 unit batch)."""

    def test_past_due_approved_document_flips_to_overdue(self, test_organisation):
        """The core F-10 contract: APPROVED + past due → OVERDUE."""
        from apps.peppol.tasks import mark_overdue_documents_task

        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            due_date=_today() - timedelta(days=5),
        )

        result = mark_overdue_documents_task()

        invoice.refresh_from_db()
        assert invoice.status == "OVERDUE", (
            "an APPROVED document past its due date must be marked OVERDUE "
            f"(got {invoice.status})"
        )
        assert result == {"marked": 1}, (
            f"the return shape is the marked count (got {result})"
        )

    def test_future_dated_approved_document_stays_approved(self, test_organisation):
        """A document not yet due is never touched by the sweep."""
        from apps.peppol.tasks import mark_overdue_documents_task

        contact = create_test_contact(test_organisation)
        invoice = create_test_invoice(
            test_organisation,
            contact,
            status="APPROVED",
            due_date=_today() + timedelta(days=30),
        )

        result = mark_overdue_documents_task()

        invoice.refresh_from_db()
        assert invoice.status == "APPROVED", (
            "a future-dated APPROVED document must stay APPROVED "
            f"(got {invoice.status})"
        )
        assert result == {"marked": 0}, (
            f"nothing was due to mark (got {result})"
        )

    def test_past_due_draft_document_is_untouched(self, test_organisation):
        """The state machine's own guard: only APPROVED transitions to
        OVERDUE — a DRAFT (or SENT) past-due document keeps its status."""
        from apps.peppol.tasks import mark_overdue_documents_task

        contact = create_test_contact(test_organisation)
        draft = create_test_invoice(
            test_organisation,
            contact,
            status="DRAFT",
            due_date=_today() - timedelta(days=5),
        )

        result = mark_overdue_documents_task()

        draft.refresh_from_db()
        assert draft.status == "DRAFT", (
            "a DRAFT document must never be marked OVERDUE by the sweep "
            f"(got {draft.status})"
        )
        assert result == {"marked": 0}

    def test_sweep_iterates_every_org(self, test_organisation, test_user):
        """The housekeeping contract: the sweep runs org by org — a
        past-due document in a SECOND org is also marked (the sweep
        cannot degrade into a single-org bug under RLS)."""
        import uuid

        from apps.core.models import DocumentSequence, Organisation
        from apps.peppol.tasks import mark_overdue_documents_task

        # a second org (the conftest's own shape)
        org2 = Organisation.objects.create(
            id=uuid.uuid4(),
            name="Second Organisation",
            legal_name="Second Organisation Pte Ltd",
            uen="987654321B",
            entity_type="PRIVATE_LIMITED",
            gst_registered=False,
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        DocumentSequence.objects.create(
            org=org2,
            document_type="SALES_INVOICE",
            next_number=1,
            prefix="INV-",
            padding=5,
        )

        contact1 = create_test_contact(test_organisation)
        contact2 = create_test_contact(org2)
        inv1 = create_test_invoice(
            test_organisation,
            contact1,
            status="APPROVED",
            due_date=_today() - timedelta(days=3),
        )
        inv2 = create_test_invoice(
            org2,
            contact2,
            status="APPROVED",
            due_date=_today() - timedelta(days=1),
        )

        result = mark_overdue_documents_task()

        inv1.refresh_from_db()
        inv2.refresh_from_db()
        assert inv1.status == "OVERDUE" and inv2.status == "OVERDUE", (
            f"both orgs' past-due documents must be marked "
            f"(got {inv1.status} / {inv2.status})"
        )
        assert result == {"marked": 2}, (
            f"the sweep's count covers every org (got {result})"
        )
