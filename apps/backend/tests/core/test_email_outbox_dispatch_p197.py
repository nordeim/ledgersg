"""P197 / the standing register's own row — the generic email-outbox
dispatcher (Leg B: the queue seam + the claim/stamp ceremony + the
six-site routing).

The outbox contract (docs/REMEDIATION_PLAN_2026-12-12_P197.md §1):
``core.email_outbox`` is the durable TRANSPORT evidence every outbound
email kind shares. Before this rung the six send sites called
``EmailMessage(...).send()`` with NO delivery record — a failed send
was lost silently. The P186 ``gst.reminder_delivery`` stays the
filing-reminder BUSINESS evidence (the dedup triple); this is the send
lifecycle itself.

The dispatch ceremony (the P186 doctrine generalized):

- claim-first: the dispatcher's ``FOR UPDATE SKIP LOCKED`` claim — two
  concurrent workers never double-claim;
- the 15-minute crashed-worker lease: an expired UNSTAMPED claim is
  re-claimable (the half-sent ceremony is retried); a STAMPED row is
  NEVER re-claimed (the evidence is final);
- the bounded retry: a failed send increments ``attempts`` + records
  ``last_error`` and stays PENDING under the cap; AT the cap the row
  reads the terminal FAILED and never dispatches again;
- the dispatch-at-queue-time: the send sites queue + best-effort
  dispatch in the SAME request (the availability doctrine — a send
  failure NEVER fails the business request; the row stays PENDING for
  the command's drain). The transport is UNCHANGED — Django's test
  locmem / dev console backends keep answering (the e2e log channel
  survives byte-identically);
- the command (the P185 ``mfa_reseal_devices`` precedent):
  ``manage.py dispatch_email_outbox`` drains PENDING rows across the
  auth-namespace pass + the per-org windows (the reminder sweep's own
  RLS-respecting shape — the NULL-GUC worker sees ZERO org rows under
  the §17b policy, so the org pass rides ``tenant_context``).

The rows: the queue · the claim/stamp · the stamp-finality · the
lease reclaim · the bounded retry · the terminal FAILED · the
live-lease lock-out · the command drain · the six-site routing.
"""

from __future__ import annotations

import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.core import mail
from django.core.management import call_command
from django.utils import timezone

from apps.core.models import AppUser, EmailOutbox, Organisation

pytestmark = pytest.mark.django_db


def _user(email: str = "p197-dispatch@example.com") -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name="P197 Dispatch Fixture",
        is_active=True,
    )
    user.set_password("p197-dispatch-pass-123")
    user.save()
    return user


class TestTheQueueSeam:
    def test_queue_email_writes_the_pending_row(self) -> None:
        """The queue: one PENDING row, in-transaction with the business
        event (the caller's own transaction commits both together)."""
        from apps.core.services import email_outbox_service as svc

        row = svc.queue_email(
            EmailOutbox.KIND_VERIFICATION_EMAIL,
            "queue@example.com",
            "Confirm your LedgerSG email address",
            "the rendered body",
            user=_user("queue@example.com"),
        )
        assert row.status == EmailOutbox.STATUS_PENDING
        assert row.sent_at is None
        assert row.claimed_at is None
        assert row.kind == EmailOutbox.KIND_VERIFICATION_EMAIL
        assert row.recipient_email == "queue@example.com"

    def test_queue_email_honours_the_org_anchor(self) -> None:
        """The org-scoped kinds carry their org (the §17b INSERT
        policy's own org window); the pre-org kinds stay NULL."""
        from apps.core.services import email_outbox_service as svc

        org = Organisation.objects.create(
            id=uuid.uuid4(),
            name=f"P197 Org {uuid.uuid4().hex[:6]}",
            legal_name="P197 Org Pte Ltd",
            uen=f"T197{uuid.uuid4().hex[:8].upper()}",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M12345678K",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        row = svc.queue_email(
            EmailOutbox.KIND_INVITATION,
            "member@example.com",
            "You're invited",
            "body",
            org=org,
        )
        assert row.org_id == org.id
        assert row.org_id is not None


class TestTheDispatchCeremony:
    def _queue(self, recipient: str = "dispatch@example.com") -> EmailOutbox:
        from apps.core.services import email_outbox_service as svc

        return svc.queue_email(
            EmailOutbox.KIND_PASSWORD_RESET,
            recipient,
            "Reset your LedgerSG password",
            "the body",
            user=_user(recipient),
        )

    def test_dispatch_pending_claims_sends_and_stamps(self) -> None:
        """The ceremony: claim (the lease stamps) → send (the EMAIL
        backend) → stamp (sent_at + SENT — the evidence is final)."""
        from apps.core.services import email_outbox_service as svc

        row = self._queue()
        assert row.status == EmailOutbox.STATUS_PENDING
        counts = svc.dispatch_pending()
        row.refresh_from_db()
        assert row.status == EmailOutbox.STATUS_SENT
        assert row.sent_at is not None
        assert row.claimed_at is not None
        assert row.claim_expires_at is not None
        assert counts["sent"] == 1
        # the transport fired once — the locmem outbox carries it
        assert len(mail.outbox) == 1
        assert mail.outbox[0].subject == "Reset your LedgerSG password"
        assert mail.outbox[0].to == ["dispatch@example.com"]

    def test_a_stamped_row_is_never_re_claimed(self) -> None:
        """The P186 stamp-finality: a SENT row is invisible to the next
        claim pass (never a duplicate send)."""
        from apps.core.services import email_outbox_service as svc

        row = self._queue("stamped@example.com")
        svc.dispatch_pending()
        mail.outbox.clear()
        counts = svc.dispatch_pending()
        row.refresh_from_db()
        assert counts["sent"] == 0
        assert len(mail.outbox) == 0, "a stamped row never re-sends"

    def test_an_expired_unstamped_claim_is_re_claimable(self) -> None:
        """The crashed-worker lease: an unstamped row whose lease
        expired is re-claimable (the half-sent ceremony is retried)."""
        from apps.core.services import email_outbox_service as svc

        row = self._queue("lease@example.com")
        # a crashed worker's shape: claimed, lease live, never stamped
        EmailOutbox.objects.filter(pk=row.pk).update(
            claimed_at=timezone.now() - timedelta(minutes=20),
            claim_expires_at=timezone.now() - timedelta(minutes=5),
        )
        counts = svc.dispatch_pending()
        row.refresh_from_db()
        assert counts["sent"] == 1
        assert row.status == EmailOutbox.STATUS_SENT

    def test_a_live_lease_locks_out_the_second_claimer(self) -> None:
        """The concurrency arbiter: a concurrent worker's live claim
        (the lease unexpired, the row unstamped) is NOT re-claimed —
        the FOR UPDATE SKIP LOCKED shape."""
        from apps.core.services import email_outbox_service as svc

        row = self._queue("concurrent@example.com")
        # worker A holds the claim mid-send
        EmailOutbox.objects.filter(pk=row.pk).update(
            claimed_at=timezone.now(),
            claim_expires_at=timezone.now() + timedelta(minutes=15),
        )
        counts = svc.dispatch_pending()
        row.refresh_from_db()
        assert counts["sent"] == 0
        assert row.status == EmailOutbox.STATUS_PENDING

    def test_a_failed_send_stays_pending_under_the_cap(self) -> None:
        """The bounded retry: the transport failure increments attempts
        + records last_error, the row stays PENDING for the next pass."""
        from unittest.mock import patch

        from apps.core.services import email_outbox_service as svc

        row = self._queue("retry@example.com")
        with patch(
            "apps.core.services.email_outbox_service._transport_send",
            side_effect=OSError("smtp unreachable"),
        ):
            counts = svc.dispatch_pending()
        row.refresh_from_db()
        assert counts["sent"] == 0
        assert counts["failed"] == 1
        assert row.status == EmailOutbox.STATUS_PENDING
        assert row.attempts == 1
        assert "smtp unreachable" in (row.last_error or "")

    def test_the_cap_moves_the_row_to_the_terminal_failed(self) -> None:
        """At the cap (3) the row reads the terminal FAILED and never
        dispatches again — the operator's surfaced failure."""
        from unittest.mock import patch

        from apps.core.services import email_outbox_service as svc

        row = self._queue("terminal@example.com")
        EmailOutbox.objects.filter(pk=row.pk).update(attempts=2)
        with patch(
            "apps.core.services.email_outbox_service._transport_send",
            side_effect=OSError("still unreachable"),
        ):
            svc.dispatch_pending()
        row.refresh_from_db()
        assert row.status == EmailOutbox.STATUS_FAILED
        assert row.attempts == 3
        mail.outbox.clear()
        counts = svc.dispatch_pending()
        row.refresh_from_db()
        assert counts["sent"] == 0
        assert row.status == EmailOutbox.STATUS_FAILED, (
            "a FAILED row never re-enters the claim pass"
        )


class TestTheCommandDrain:
    def test_the_command_drains_pending_rows(self) -> None:
        """The P185 command shape: ``manage.py dispatch_email_outbox``
        drains the PENDING rows (the auth-namespace pass — the NULL-org
        rows) and reports the counts."""
        from apps.core.services import email_outbox_service as svc

        row = svc.queue_email(
            EmailOutbox.KIND_BREACH_ALERT,
            "drain@example.com",
            "Security alert",
            "the body",
            user=_user("drain@example.com"),
        )
        assert row.status == EmailOutbox.STATUS_PENDING
        call_command("dispatch_email_outbox", "--commit", verbosity=0)
        row.refresh_from_db()
        assert row.status == EmailOutbox.STATUS_SENT
        assert len(mail.outbox) == 1

    def test_the_command_is_a_dry_run_by_default(self) -> None:
        """The P185 safety posture: without --commit the command
        reports and changes NOTHING (the bounded operational surface)."""
        from apps.core.services import email_outbox_service as svc

        row = svc.queue_email(
            EmailOutbox.KIND_BREACH_ALERT,
            "dryrun@example.com",
            "Security alert",
            "the body",
            user=_user("dryrun@example.com"),
        )
        call_command("dispatch_email_outbox", verbosity=0)
        row.refresh_from_db()
        assert row.status == EmailOutbox.STATUS_PENDING, (
            "the dry run leaves the row untouched"
        )

    def test_the_command_reclaims_the_expired_lease(self) -> None:
        """The crash recovery: the command's pass re-claims the expired
        unstamped lease (the worker died mid-send)."""
        from apps.core.services import email_outbox_service as svc

        row = svc.queue_email(
            EmailOutbox.KIND_VERIFICATION_EMAIL,
            "reclaim@example.com",
            "Confirm your address",
            "the body",
            user=_user("reclaim@example.com"),
        )
        EmailOutbox.objects.filter(pk=row.pk).update(
            claimed_at=timezone.now() - timedelta(minutes=30),
            claim_expires_at=timezone.now() - timedelta(minutes=15),
        )
        call_command("dispatch_email_outbox", "--commit", verbosity=0)
        row.refresh_from_db()
        assert row.status == EmailOutbox.STATUS_SENT


class TestTheSixSiteRouting:
    """Every send site lands its outbox row — the transport evidence
    the six ``EmailMessage(...).send()`` callers never wrote."""

    def test_the_verification_email_queues_its_row(self) -> None:
        from apps.core.services.auth_service import (
            _deliver_verification_email_calmly,
        )

        user = _user("verify-route@example.com")
        mail.outbox.clear()
        _deliver_verification_email_calmly(user)
        row = EmailOutbox.objects.filter(
            kind=EmailOutbox.KIND_VERIFICATION_EMAIL,
            recipient_email="verify-route@example.com",
        ).first()
        assert row is not None, "the verification send landed its transport row"
        assert "Confirm your LedgerSG email address" in row.subject
        assert len(mail.outbox) == 1

    def test_the_password_reset_email_queues_its_row(self) -> None:
        from apps.core.services.auth_service import _deliver_reset_email

        user = _user("reset-route@example.com")
        mail.outbox.clear()
        _deliver_reset_email(user, "the-raw-token")
        row = EmailOutbox.objects.filter(
            kind=EmailOutbox.KIND_PASSWORD_RESET,
            recipient_email="reset-route@example.com",
        ).first()
        assert row is not None, "the reset send landed its transport row"
        assert len(mail.outbox) == 1

    def test_the_breach_alert_queues_its_row(self) -> None:
        from apps.core.services.breach_screening_service import (
            _deliver_breach_alert_email,
        )

        user = _user("breach-route@example.com")
        mail.outbox.clear()
        _deliver_breach_alert_email(user)
        row = EmailOutbox.objects.filter(
            kind=EmailOutbox.KIND_BREACH_ALERT,
            recipient_email="breach-route@example.com",
        ).first()
        assert row is not None, "the breach alert landed its transport row"
        assert len(mail.outbox) == 1

    def test_the_filing_reminder_queues_its_row(self) -> None:
        from apps.core.models import GSTReturn
        from apps.gst.services.filing_reminder_service import _deliver_reminder

        org = Organisation.objects.create(
            id=uuid.uuid4(),
            name=f"P197 Reminder Org {uuid.uuid4().hex[:6]}",
            legal_name="P197 Reminder Org Pte Ltd",
            uen=f"T197{uuid.uuid4().hex[:8].upper()}",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M12345678K",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        gst_return = GSTReturn.objects.create(
            org=org,
            period_start=date(2026, 11, 1),
            period_end=date(2026, 11, 30),
            filing_due_date=date(2026, 12, 14),
            status="COMPUTED",
            computed_at=timezone.now(),
            legacy_fallback_rows=0,
            box8_net_gst=Decimal("0"),
            box18_net_gst_copy=Decimal("0"),
            box20_total_tax=Decimal("0"),
        )
        mail.outbox.clear()
        # the sweep's own tenant window — the §17b INSERT policy admits
        # the org-scoped row only inside the org's window
        from common.tenant_context import tenant_context

        with tenant_context(str(org.id)):
            _deliver_reminder(gst_return, ["filer@reminder.example"], 14)
        row = EmailOutbox.objects.filter(
            kind=EmailOutbox.KIND_FILING_REMINDER,
            recipient_email="filer@reminder.example",
        ).first()
        assert row is not None, "the reminder send landed its transport row"
        assert row.org_id == org.id
        assert len(mail.outbox) == 1

    def test_the_invitation_email_queues_its_row(self) -> None:
        from apps.core.models import EmailInvitation, Role
        from apps.core.services.email_invitation_service import (
            _deliver_invitation_email,
        )

        org = Organisation.objects.create(
            id=uuid.uuid4(),
            name=f"P197 Invite Org {uuid.uuid4().hex[:6]}",
            legal_name="P197 Invite Org Pte Ltd",
            uen=f"T197{uuid.uuid4().hex[:8].upper()}",
            entity_type="PRIVATE_LIMITED",
            gst_registered=True,
            gst_reg_number="M12345678K",
            gst_reg_date=date(2024, 1, 1),
            fy_start_month=1,
            base_currency="SGD",
            is_active=True,
        )
        role = Role.objects.create(org=org, name="Viewer")
        invitation = EmailInvitation.objects.create(
            org=org,
            role=role,
            email="invitee@example.com",
            token_hash="a" * 64,
            expires_at=timezone.now() + timedelta(days=3),
        )
        mail.outbox.clear()
        from common.tenant_context import tenant_context

        with tenant_context(str(org.id)):
            _deliver_invitation_email(invitation, org, "raw-token", "invitee@example.com")
        row = EmailOutbox.objects.filter(
            kind=EmailOutbox.KIND_INVITATION,
            recipient_email="invitee@example.com",
        ).first()
        assert row is not None, "the invitation send landed its transport row"
        assert row.org_id == org.id
        assert len(mail.outbox) == 1

    def test_the_invoice_email_queues_its_row(self, test_organisation) -> None:
        """The INVOICE kind: the task's own multi-part send — the row is
        the TRANSPORT evidence (queued + stamped by the task; the
        dispatch-exempt kind)."""
        from unittest.mock import patch

        from apps.invoicing.tasks import send_invoice_email_task
        from tests.conftest import create_test_contact, create_test_invoice

        org = test_organisation
        contact = create_test_contact(org, is_customer=True)
        invoice = create_test_invoice(org, contact, status="APPROVED")

        class _FakePdfStream:
            def getvalue(self) -> bytes:
                return b"%PDF-fake"

        mail.outbox.clear()
        with (
            patch(
                "apps.invoicing.services.DocumentService.generate_pdf",
                return_value=_FakePdfStream(),
            ),
        ):
            send_invoice_email_task.apply(
                args=[str(org.id), str(invoice.id), ["billing@customer.example"]],
                kwargs={"cc": None, "bcc": None},
            )
        row = EmailOutbox.objects.filter(
            kind=EmailOutbox.KIND_INVOICE,
            recipient_email="billing@customer.example",
        ).first()
        assert row is not None, "the invoice send landed its transport row"
        assert row.org_id == org.id
        assert row.status == EmailOutbox.STATUS_SENT, (
            "the task stamps its own row (the dispatch-exempt kind)"
        )
