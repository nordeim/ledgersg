"""P81/PEPPOL — the transmission-lifecycle truth suite.

The P81 context (audit report 2's F-02, verified in source): the
pre-P81 flow wrote ``status = "DELIVERED"`` the moment the AP returned
HTTP 201 — but 201 is AP **acceptance**, not network delivery — and
although ``check_transmission_status_task`` existed, NOTHING ever
enqueued it (no beat_schedule, no PeriodicTask rows, no post-send
dispatch), so a recipient-side REJECTED/FAILED verdict could never land
on the log. DELIVERED was both premature and unreachable-by-truth.

These tests pin the P81 lifecycle:
- a 201-acceptance result writes TRANSMITTING (with the AP message id),
  not DELIVERED;
- a successful send schedules the delivery-status poll (+60s);
- DELIVERED is reachable only through a status-check confirmation;
- the housekeeping beat rows (status poll / cleanup / overdue) can be
  seeded idempotently (the operator no longer depends on tribal
  knowledge to make the DatabaseScheduler poll anything).
"""

from __future__ import annotations

import uuid
from unittest.mock import Mock, patch

import pytest

from apps.peppol.models import PeppolTransmissionLog
from tests.conftest import create_test_contact, create_test_invoice

pytestmark = pytest.mark.django_db


def _configure_peppol(org) -> None:  # the wiring test's own helper shape
    from apps.peppol.models import OrganisationPeppolSettings

    OrganisationPeppolSettings.objects.update_or_create(
        org=org,
        defaults={
            "access_point_provider": "storecove",
            "access_point_api_url": "https://api.storecove.com",
            "access_point_api_key": "test-key",
            "access_point_client_id": "client-1",
            "access_point_legal_entity_id": "12345",
            "is_active": True,
        },
    )


def _peppol_ready_invoice(org):
    """The wiring test's own factory shape (contact carries a Peppol id)."""
    contact = create_test_contact(org, peppol_id="0195:202312345A")
    return create_test_invoice(org, contact, status="APPROVED")


class TestTransmittingAfterAcceptance:
    """T2: 201 = TRANSMITTING, never DELIVERED."""

    def test_201_acceptance_writes_transmitting(self, test_organisation) -> None:
        """The pre-P81 code wrote DELIVERED on the AP's 201 — the
        premature-DELIVERED. P81: the log carries the adapter's
        truthful status (TRANSMITTING) until a poll confirms delivery."""
        from apps.peppol.services.ap_adapter_base import (
            TransmissionResult,
            TransmissionStatus,
        )
        from apps.peppol.services.transmission_service import TransmissionService

        _configure_peppol(test_organisation)
        invoice = _peppol_ready_invoice(test_organisation)
        log = PeppolTransmissionLog.objects.create(
            org=test_organisation,
            document_id=invoice.id,
            status="PENDING",
            access_point_provider="storecove",
            attempt_number=1,
        )

        service = TransmissionService()
        mock_adapter = Mock()
        # the P81 adapter's real 201 shape: success + TRANSMITTING
        mock_adapter.send_invoice.return_value = TransmissionResult.success(
            message_id=str(uuid.uuid4()),
            raw_response={"status": "accepted"},
            status=TransmissionStatus.TRANSMITTING,
        )
        service.get_adapter_for_org = Mock(return_value=mock_adapter)
        service.mapping_service = Mock()
        service.mapping_service.map_invoice_to_ubl.return_value = {"demo": True}
        service.generator_service = Mock()
        service.generator_service.generate_invoice_xml.return_value = "<Invoice/>"
        service.generator_service.calculate_xml_hash.return_value = "hash"
        service.validation_service = Mock()
        service.validation_service.validate_invoice_xml.return_value = {
            "is_valid": True,
            "errors": [],
        }

        with patch("apps.peppol.tasks.check_transmission_status_task.apply_async"):
            updated = service.execute_transmission_for_log(str(log.id))

        assert updated.status == "TRANSMITTING", (
            "a 201 acceptance must write TRANSMITTING, not DELIVERED "
            "(the pre-P81 premature-DELIVERED — audit F-02)"
        )
        assert updated.peppol_message_id is not None

    def test_successful_send_schedules_the_status_poll(self, test_organisation) -> None:
        """The pre-P81 gap: nothing ever enqueued
        check_transmission_status_task — the recipient-side verdict
        could never land. P81: every accepted send dispatches the poll."""
        from apps.peppol.services.ap_adapter_base import (
            TransmissionResult,
            TransmissionStatus,
        )
        from apps.peppol.services.transmission_service import TransmissionService

        _configure_peppol(test_organisation)
        invoice = _peppol_ready_invoice(test_organisation)
        log = PeppolTransmissionLog.objects.create(
            org=test_organisation,
            document_id=invoice.id,
            status="PENDING",
            access_point_provider="storecove",
            attempt_number=1,
        )

        service = TransmissionService()
        mock_adapter = Mock()
        mock_adapter.send_invoice.return_value = TransmissionResult.success(
            message_id=str(uuid.uuid4()),
            raw_response={"status": "accepted"},
            status=TransmissionStatus.TRANSMITTING,
        )
        service.get_adapter_for_org = Mock(return_value=mock_adapter)
        service.mapping_service = Mock()
        service.mapping_service.map_invoice_to_ubl.return_value = {"demo": True}
        service.generator_service = Mock()
        service.generator_service.generate_invoice_xml.return_value = "<Invoice/>"
        service.generator_service.calculate_xml_hash.return_value = "hash"
        service.validation_service = Mock()
        service.validation_service.validate_invoice_xml.return_value = {
            "is_valid": True,
            "errors": [],
        }

        with patch("apps.peppol.tasks.check_transmission_status_task.apply_async") as poll:
            service.execute_transmission_for_log(str(log.id))

        poll.assert_called_once()
        # the dispatch carries the AP message id + the org (the RLS
        # tenant) and the +60s countdown
        call_args, call_kwargs = poll.call_args
        positional = list(call_args) + list(call_kwargs.get("args", []))
        assert call_kwargs.get("countdown") == 60
        assert str(log.org_id) in [str(a) for a in positional]


class TestBeatTaskSeeding:
    """T2b: the housekeeping polls become schedulable — the operator's
    DatabaseScheduler gets its rows from the documented seed script."""

    def test_seed_script_is_idempotent(self, test_organisation, tmp_path):
        """Running scripts/seed_beat_tasks.py's seed() twice must not
        duplicate the PeriodicTask rows (the documented idempotence
        doctrine). The beat tables are framework tables — since schema
        v1.2.6 (P95) §15c provisions the full django_celery_beat set in
        public (the P94 beat container's DatabaseScheduler reads them at
        boot), this test uses the schema-provided tables. The pre-P95
        test owned three minimal tables itself (the no-migrations test
        DB had none); that shape now SHADOWS the schema's full tables
        (an unqualified CREATE IF NOT EXISTS lands in the search-path's
        first domain schema) and the ORM's full-column INSERT dies on
        the minimal table."""
        import importlib.util
        import os

        repo_scripts = os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "scripts")
        script_path = os.path.abspath(os.path.join(repo_scripts, "seed_beat_tasks.py"))
        assert os.path.exists(script_path), (
            "scripts/seed_beat_tasks.py must exist (the P81 deliverable)"
        )

        # P95 living contract: the schema (v1.2.6 §15c) provides the
        # django_celery_beat tables — assert they are there (the old
        # self-managed minimal shape is gone).
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema = 'public' "
                "AND table_name LIKE 'django_celery_beat%'"
            )
            assert cur.fetchone()[0] >= 3, (
                "schema v1.2.6 §15c must provide the beat tables "
                "(crontab/interval/solar/clocked/periodictask/periodictasks)"
            )

        # import the script as a module (its import-time django.setup()
        # re-runs the LOGGING dictConfig — it was never a no-op: it
        # orphaned every pre-existing logger for the rest of the session
        # until P334/F9; harmless now, pinned by
        # tests/security/test_logging_orphan_hazard_p334.py)
        spec = importlib.util.spec_from_file_location("seed_beat_tasks", script_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        created_first = mod.seed()
        created_second = mod.seed()

        from django_celery_beat.models import PeriodicTask

        names = set(
            PeriodicTask.objects.filter(
                name__in=(
                    "peppol-status-poll-sweep",
                    "peppol-transmission-cleanup",
                    "peppol-overdue-sweep",
                    # P102/M-03: the retention purge joins the seeded set
                    "pdpa-token-purge",
                    # P103/M-08: the IRAS-ack SLA alert joins the seeded set
                    "peppol-ack-sla-sweep",
                    # P107 (audit 1's M-07): the breach-clock alert joins
                    "pdpa-breach-clock-sweep",
                    # P137 (audit 2's H-02, the second leg): the breach-corpus
                    # alert sweep joins the seeded set
                    "breach-corpus-sweep",
                    # P155 (audit 2's M-07): the turnover monitor's monthly
                    # snapshot sweep joins the seeded set
                    "turnover-snapshot-sweep",
                    # P176 (audit 2's I-04): the filing-due reminder's daily
                    # sweep joins the seeded set
                    "gst-filing-reminder-sweep",
                )
            ).values_list("name", flat=True)
        )
        assert names == {
            "peppol-status-poll-sweep",
            "peppol-transmission-cleanup",
            "peppol-overdue-sweep",
            "pdpa-token-purge",
            "peppol-ack-sla-sweep",
            "pdpa-breach-clock-sweep",
            "breach-corpus-sweep",
            "turnover-snapshot-sweep",
            "gst-filing-reminder-sweep",
        }, f"the nine housekeeping rows must be seeded (got {names})"
        assert created_first == 9 and created_second == 0, (
            "the second run must create nothing (idempotence)"
        )
