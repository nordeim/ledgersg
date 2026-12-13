"""P103/M-08 — the IRAS acknowledgment reconciliation.

The independent audit's M-08 ("IRAS acknowledgment reconciliation not
evidenced, Open/Reasoned"): the InvoiceNow lifecycle exists (transmit
→ retry → the +60s status check → the 15-minute sweep; the overdue
document sweep), but the MLR/IRAS fields on gst.peppol_transmission_log
(``mlr_status`` / ``mlr_received_at`` / ``iras_submission_id``) are
written by NO code path, no ack ingestion exists, no reconciliation
surface, no SLA alert — the operational half of the mandate.

The contract this file pins (RED first, then GREEN):

- **The ack ingest**: ``POST /api/v1/{org}/peppol/acks/`` (can_manage_org
  -gated, typed): the reference is EXACTLY ONE of ``peppol_message_id``
  or ``iras_submission_id`` (both given and disagreeing = the typed
  ``ack_reference_conflict``; neither = ``reference_required``); the
  ``decision`` is ACCEPTED or REJECTED. The reconciled log carries:
  ``mlr_status`` (the decision or the provided MLR status), ``mlr_received_at``
  (now), ``response_at`` (now), ``iras_submission_id`` (the reference
  column's first-ever writer — stamped when the ack carries one),
  and the status transition ACCEPTED → DELIVERED (a TRANSMITTING row
  lands delivered) / REJECTED → REJECTED. The ``PEPPOL_ACK`` audit row
  lands on the log's own org-bearing entity (the new vocabulary word).
- **The idempotent-calm re-ingest**: the same decision + reference
  re-POST returns the same 200 with ``idempotent: true`` — the
  ``mlr_received_at`` timestamp unchanged and NO second audit row; a
  CHANGED decision supersedes (a second audit row, the new decision).
- **The calm unknown**: a reference matching no log is the 404
  ``ack_not_found`` (no enumeration of what was transmitted).
- **The exception queue**: ``GET /api/v1/{org}/peppol/exception-queue/``
  (any org member) — the live-derived reconciliation surface, three
  classes: ``ACK_OVERDUE`` (DELIVERED, no ack row, older than
  ``ACK_SLA_DAYS = 3`` days), ``STUCK_TRANSMITTING`` (older than 24
  hours), ``REJECTED_UNACTIONED`` (an AP-level reject with no ack row).
  Every entry carries ``age_days``; the reconciled row (an ack
  ingested) leaves the queue; the counters + the floors ride the
  envelope.
- **The SLA sweep**: ``apps.peppol.tasks.sweep_ack_overdue`` — the
  daily beat producer (the fifth seeded task) counting the overdue
  class per org; the logged alert IS the SLA surface.
- **The permission seam**: the ingest is manager-only (403 for the
  read-only role); the queue is member-readable.
"""

from __future__ import annotations

import uuid
from datetime import timedelta

import pytest
from django.db import connection
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import AppUser, Contact, Organisation, Role, UserOrganisation
from apps.peppol.models import PeppolTransmissionLog
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db

_PW = "testpassword123"


def _user(email: str) -> AppUser:
    user = AppUser.objects.create(
        id=uuid.uuid4(), email=email, full_name=f"P103 {email}", is_active=True
    )
    user.set_password(_PW)
    user.save()
    return user


def _member(org: Organisation, role_flags: dict, email: str | None = None) -> AppUser:
    user = _user(email or f"iras_{uuid.uuid4().hex[:8]}@example.com")
    role = Role.objects.create(org=org, name=f"Role {uuid.uuid4().hex[:6]}", **role_flags)
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        invited_at=__import__("datetime").datetime.now(),
        accepted_at=__import__("datetime").datetime.now(),
    )
    return user


MANAGER = {
    "can_manage_org": True,
    "can_manage_users": True,
    "can_manage_coa": True,
    "can_create_invoices": True,
    "can_approve_invoices": True,
    "can_void_invoices": True,
    "can_create_journals": True,
    "can_manage_banking": True,
    "can_file_gst": True,
    "can_view_reports": True,
    "can_export_data": True,
    "can_view_contact_pii": True,
}

VIEWER = {
    **{k: False for k in MANAGER if k != "can_view_reports"},
    "can_view_reports": True,
}


def _client(user: AppUser) -> APIClient:
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _contact(org) -> Contact:
    return create_test_contact(
        org,
        contact_type="CUSTOMER",
        name="IRAS Tan",
        email="iras@example.com",
        phone="91234567",
        address_line_1="12 IRAS Road",
        city="Singapore",
        postal_code="659512",
        uen="T08LL1234A",
        peppol_id="0195:T08LL1234A",
        payment_terms_days=30,
    )


def _log(org, *, invoice=None, log_status="TRANSMITTING", message_id=None, age_days=0.0, **extra):
    invoice = invoice or create_test_invoice(org, _contact(org), status="SENT")
    defaults = {
        "org": org,
        "document_id": invoice.id,
        "status": log_status,
        "access_point_provider": "storecove",
        "attempt_number": 1,
    }
    defaults.update(extra)
    log = PeppolTransmissionLog.objects.create(**defaults)
    if message_id is not None:
        PeppolTransmissionLog.objects.filter(id=log.id).update(peppol_message_id=message_id)
        log.refresh_from_db()
    if age_days:
        PeppolTransmissionLog.objects.filter(id=log.id).update(
            transmitted_at=timezone.now() - timedelta(days=age_days)
        )
        log.refresh_from_db()
    return log


def _audit_peppol_acks(log_id) -> int:
    with connection.cursor() as cur:
        cur.execute(
            """
            SELECT count(*) FROM audit.event_log
            WHERE action = 'PEPPOL_ACK'
              AND entity_schema = 'gst' AND entity_table = 'peppol_transmission_log'
              AND entity_id = %s
            """,
            [str(log_id)],
        )
        return cur.fetchone()[0]


# ---------------------------------------------------------------------------
# the ingest
# ---------------------------------------------------------------------------


class TestAckIngest:
    def test_accepted_ingest_reconciles_the_log(self, test_organisation) -> None:
        """ACCEPTED on a TRANSMITTING row: mlr stamped, the reference
        column written (its first-ever writer), DELIVERED, one audit row."""
        manager = _member(test_organisation, MANAGER)
        log = _log(test_organisation, log_status="TRANSMITTING", message_id=str(uuid.uuid4()))

        r = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {
                "peppol_message_id": str(log.peppol_message_id),
                "decision": "ACCEPTED",
                "iras_submission_id": "IRAS-REF-0001",
            },
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content[:400]
        body = r.json()
        log.refresh_from_db()
        assert log.status == "DELIVERED"
        assert log.mlr_status == "ACCEPTED"
        assert log.mlr_received_at is not None
        assert log.iras_submission_id == "IRAS-REF-0001"
        assert body.get("reconciled") is True
        assert _audit_peppol_acks(log.id) == 1

    def test_rejected_ingest_lands_the_rejection(self, test_organisation) -> None:
        manager = _member(test_organisation, MANAGER)
        log = _log(test_organisation, log_status="DELIVERED", message_id=str(uuid.uuid4()))

        r = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {
                "peppol_message_id": str(log.peppol_message_id),
                "decision": "REJECTED",
                "reason": "schema violation in UBL line 4",
            },
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content[:400]
        log.refresh_from_db()
        assert log.status == "REJECTED"
        assert log.mlr_status == "REJECTED"
        assert _audit_peppol_acks(log.id) == 1

    def test_ingest_by_iras_reference_alone(self, test_organisation) -> None:
        """The IRAS reference is a first-class lookup key (the reference
        field the audit's fix names)."""
        manager = _member(test_organisation, MANAGER)
        log = _log(test_organisation, log_status="DELIVERED")
        PeppolTransmissionLog.objects.filter(id=log.id).update(iras_submission_id="IRAS-REF-0002")

        r = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"iras_submission_id": "IRAS-REF-0002", "decision": "ACCEPTED"},
            format="json",
        )
        assert r.status_code == status.HTTP_200_OK, r.content[:400]
        log.refresh_from_db()
        assert log.mlr_status == "ACCEPTED"
        assert _audit_peppol_acks(log.id) == 1

    def test_the_re_ingest_is_idempotent_calm(self, test_organisation) -> None:
        """Same decision + reference: the same 200, idempotent=true, no
        second audit row, the original mlr_received_at unchanged."""
        manager = _member(test_organisation, MANAGER)
        log = _log(test_organisation, log_status="TRANSMITTING", message_id=str(uuid.uuid4()))

        first = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"peppol_message_id": str(log.peppol_message_id), "decision": "ACCEPTED"},
            format="json",
        )
        assert first.status_code == 200
        log.refresh_from_db()
        stamp = log.mlr_received_at

        second = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"peppol_message_id": str(log.peppol_message_id), "decision": "ACCEPTED"},
            format="json",
        )
        assert second.status_code == 200, second.content[:300]
        assert second.json().get("idempotent") is True
        log.refresh_from_db()
        assert log.mlr_received_at == stamp
        assert _audit_peppol_acks(log.id) == 1

    def test_the_changed_decision_supersedes(self, test_organisation) -> None:
        """ACCEPTED then REJECTED: the new decision wins + a second audit
        row (the lifecycle is real, not frozen)."""
        manager = _member(test_organisation, MANAGER)
        log = _log(test_organisation, log_status="DELIVERED", message_id=str(uuid.uuid4()))
        mid = str(log.peppol_message_id)

        _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"peppol_message_id": mid, "decision": "ACCEPTED"},
            format="json",
        )
        r2 = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"peppol_message_id": mid, "decision": "REJECTED", "reason": "recalled"},
            format="json",
        )
        assert r2.status_code == 200
        log.refresh_from_db()
        assert log.status == "REJECTED"
        assert _audit_peppol_acks(log.id) == 2

    def test_the_unknown_reference_is_calm_404(self, test_organisation) -> None:
        """A reference matching nothing: the calm 404 (no enumeration of
        what was transmitted)."""
        manager = _member(test_organisation, MANAGER)
        r = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"peppol_message_id": str(uuid.uuid4()), "decision": "ACCEPTED"},
            format="json",
        )
        assert r.status_code == status.HTTP_404_NOT_FOUND, r.content[:300]
        assert r.json()["error"]["code"] == "ack_not_found"

    def test_the_cross_wired_references_are_the_typed_conflict(self, test_organisation) -> None:
        """Both keys given and they resolve to DIFFERENT logs — the true
        cross-wired reference pair (a reconciliation that would stamp
        one log with another's IRAS reference)."""
        manager = _member(test_organisation, MANAGER)
        log_a = _log(test_organisation, log_status="DELIVERED", message_id=str(uuid.uuid4()))
        log_b = _log(test_organisation, log_status="DELIVERED")
        PeppolTransmissionLog.objects.filter(id=log_b.id).update(iras_submission_id="IRAS-CROSSED")

        r = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {
                "peppol_message_id": str(log_a.peppol_message_id),
                "iras_submission_id": "IRAS-CROSSED",
                "decision": "ACCEPTED",
            },
            format="json",
        )
        assert r.status_code == status.HTTP_400_BAD_REQUEST, r.content[:300]
        assert r.json()["error"]["code"] == "ack_reference_conflict"
        log_a.refresh_from_db()
        assert log_a.iras_submission_id != "IRAS-CROSSED"  # nothing stamped

    def test_neither_reference_is_the_typed_requirement(self, test_organisation) -> None:
        manager = _member(test_organisation, MANAGER)
        r = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"decision": "ACCEPTED"},
            format="json",
        )
        assert r.status_code == status.HTTP_400_BAD_REQUEST

    def test_the_bad_decision_is_typed(self, test_organisation) -> None:
        manager = _member(test_organisation, MANAGER)
        r = _client(manager).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"peppol_message_id": str(uuid.uuid4()), "decision": "MAYBE"},
            format="json",
        )
        assert r.status_code == status.HTTP_400_BAD_REQUEST

    def test_the_ingest_is_manager_only(self, test_organisation) -> None:
        """The read-only role cannot ingest an ack (403)."""
        viewer = _member(test_organisation, VIEWER)
        r = _client(viewer).post(
            f"/api/v1/{test_organisation.id}/peppol/acks/",
            {"peppol_message_id": str(uuid.uuid4()), "decision": "ACCEPTED"},
            format="json",
        )
        assert r.status_code == status.HTTP_403_FORBIDDEN


# ---------------------------------------------------------------------------
# the exception queue
# ---------------------------------------------------------------------------


class TestTheExceptionQueue:
    def test_the_three_classes_surface_with_ages(self, test_organisation) -> None:
        manager = _member(test_organisation, MANAGER)
        # the three exceptions + the reconciled row that leaves the queue
        _log(test_organisation, log_status="DELIVERED", message_id=str(uuid.uuid4()), age_days=5)
        _log(test_organisation, log_status="TRANSMITTING", message_id=str(uuid.uuid4()), age_days=2)
        _log(test_organisation, log_status="REJECTED", message_id=str(uuid.uuid4()), age_days=1)
        settled = _log(
            test_organisation, log_status="DELIVERED", message_id=str(uuid.uuid4()), age_days=9
        )
        PeppolTransmissionLog.objects.filter(id=settled.id).update(mlr_received_at=timezone.now())

        r = _client(manager).get(f"/api/v1/{test_organisation.id}/peppol/exception-queue/")
        assert r.status_code == status.HTTP_200_OK, r.content[:400]
        body = r.json()
        classes = body.get("classes", {})
        assert classes.get("ACK_OVERDUE") == 1, body
        assert classes.get("STUCK_TRANSMITTING") == 1, body
        assert classes.get("REJECTED_UNACTIONED") == 1, body
        assert body.get("count") == 3
        assert body.get("ack_sla_days") == 3
        entries = body.get("results", [])
        kinds = {e["exception_type"] for e in entries}
        assert kinds == {"ACK_OVERDUE", "STUCK_TRANSMITTING", "REJECTED_UNACTIONED"}
        for entry in entries:
            assert isinstance(entry["age_days"], (int, float)) and entry["age_days"] >= 0
        assert str(settled.id) not in {e["log_id"] for e in entries}

    def test_the_queue_is_member_readable(self, test_organisation) -> None:
        viewer = _member(test_organisation, VIEWER)
        r = _client(viewer).get(f"/api/v1/{test_organisation.id}/peppol/exception-queue/")
        assert r.status_code == status.HTTP_200_OK, r.content[:300]

    def test_the_empty_queue_is_calm(self, test_organisation) -> None:
        manager = _member(test_organisation, MANAGER)
        r = _client(manager).get(f"/api/v1/{test_organisation.id}/peppol/exception-queue/")
        assert r.status_code == 200
        body = r.json()
        assert body.get("count") == 0 and body.get("results") == []


# ---------------------------------------------------------------------------
# the SLA sweep
# ---------------------------------------------------------------------------


class TestTheSlaSweep:
    def test_the_sweep_counts_the_overdue_class(self, test_organisation, monkeypatch) -> None:
        """sweep_ack_overdue: the per-org overdue count + the logged SLA
        alert (the beat log is the alert surface).

        The logger is monkeypatched onto the TASKS MODULE's own name: the
        full-suite run orphans module loggers (a sibling test's
        dictConfig disables existing loggers), so a handler on the
        re-fetched logging.getLogger would capture nothing — the module's
        own reference is the only stable seam.
        """
        import logging

        import apps.peppol.tasks as tasks_mod

        records: list[logging.LogRecord] = []

        class _ListHandler(logging.Handler):
            def emit(self, record: logging.LogRecord) -> None:
                records.append(record)

        probe = logging.getLogger("ledgersg.p103-ack-sweep-probe")
        probe.addHandler(_ListHandler())
        probe.propagate = False
        monkeypatch.setattr(tasks_mod, "logger", probe)

        _log(test_organisation, log_status="DELIVERED", message_id=str(uuid.uuid4()), age_days=6)
        _log(test_organisation, log_status="DELIVERED", message_id=str(uuid.uuid4()), age_days=1)

        from apps.peppol.tasks import sweep_ack_overdue

        result = sweep_ack_overdue()
        assert result["ack_overdue"] >= 1, result
        assert any("ack" in (r.getMessage().lower()) for r in records), (
            f"the SLA alert must land in the beat log "
            f"(got {[r.getMessage() for r in records][-3:]})"
        )
        probe.removeHandler(_ListHandler())


# ---------------------------------------------------------------------------
# the beat seed (the fifth task)
# ---------------------------------------------------------------------------


class TestTheFifthBeatTask:
    def test_the_seed_set_gains_the_ack_sla_sweep(self) -> None:
        """The P81 pin extended: the seeded set grows to SIX (the P107
        breach-clock alert joins the P103 ack-SLA row)."""
        import importlib.util
        from pathlib import Path

        backend_root = Path(__file__).resolve().parents[2]
        script_path = backend_root.parent.parent / "scripts" / "seed_beat_tasks.py"
        assert script_path.exists(), f"seed_beat_tasks.py must exist at {script_path}"

        spec = importlib.util.spec_from_file_location("seed_beat_tasks_p103", str(script_path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        names = {name for (name, _task, *_rest) in mod.THE_TASKS}
        assert "peppol-ack-sla-sweep" in names, f"the fifth beat task missing (got {sorted(names)})"
        # P107 (audit 1's M-07): the breach-clock alert
        assert "pdpa-breach-clock-sweep" in names, (
            f"the sixth beat task missing (got {sorted(names)})"
        )
        # P137 (audit 2's H-02, the second leg): the breach-corpus sweep
        assert "breach-corpus-sweep" in names, (
            f"the seventh beat task missing (got {sorted(names)})"
        )
        # P155 (audit 2's M-07): the turnover monitor's monthly sweep
        assert "turnover-snapshot-sweep" in names, (
            f"the eighth beat task missing (got {sorted(names)})"
        )
        # P176 (audit 2's I-04): the filing-due reminder's daily sweep
        assert "gst-filing-reminder-sweep" in names, (
            f"the ninth beat task missing (got {sorted(names)})"
        )
        assert len(mod.THE_TASKS) == 9
