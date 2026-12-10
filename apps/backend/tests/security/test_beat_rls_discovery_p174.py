"""P174 / Leg B — the beat-sweep RLS-discovery repair (this cycle's
audit re-validation found it live: six of the eight seeded beat tasks
are dead under the documented app-role deployment).

The finding (confirmed at ``d2b09625``): every beat sweep's
DISCOVERY query runs outside any ``tenant_context``, and every
tenant-table SELECT policy is ``USING (org_id = core.current_org_id())``
with the GUC NULL on a celery worker — the repo's own doctrine
(``tenant_context.py``'s header: "a worker querying tenant rows sees
NOTHING"). Under the contained stack's serving role
(``DB_USER=ledgersg_app`` — "the RLS-proving environment"):

- ``sweep_transmitting_logs_task`` dispatches 0 status checks (and
  its in-code comment claimed the exact opposite of the doctrine);
- ``mark_overdue_documents_task`` iterates ZERO organisations
  (``Organisation.objects.iterator()`` — the org SELECT policy
  admits no rows without context);
- ``sweep_ack_overdue`` — the same zero-org iterator;
- ``sweep_breach_clocks`` — the discovery query on
  ``core.pdpa_breach_log`` returns zero org ids (the statutory s26D
  alert never fires);
- ``record_all_org_snapshots`` — the unregistered-org list AND the
  per-org body (the RLS-bound F5 read + the snapshot INSERT) never
  see a row;
- ``cleanup_old_transmission_logs_task`` — the seeded beat row calls
  it with NO org_id, and the task's unscoped path refuses loudly
  (WARNING + 0): a guaranteed daily no-op, with a seed description
  that inverts the task's own retention doctrine ("DELIVERED-log
  cleanup" — DELIVERED logs are NEVER deleted).

The tests never see this because the pytest connection is the
``ledgersg`` superuser (RLS-exempt). The fix (the §19 purge
precedent): three SECURITY DEFINER discovery functions
(``core.list_organisation_ids`` · ``gst.list_inflight_transmission_
pairs`` · ``core.list_overdue_breach_org_ids``) — the discovery is
the only RLS-blind step; every task body keeps its per-org
``tenant_context`` loop. Schema rung v1.2.45, FUNCTION-ONLY, the
census UNCHANGED at 39/129/34.
"""

from __future__ import annotations

import re
import uuid
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import psycopg
import pytest
from django.conf import settings
from django.test import TestCase

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the APP-ROLE connection (the RLS-subject role — the `ledgersg` owner
# role bypasses RLS, so the live-DB proofs must run as ledgersg_app;
# the P160 suite's own DSN shape, the dev-parity password the sandbox
# skill documents)
APP_DSN = (
    "host=127.0.0.1 port=5432 dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)
# the OWNER-role connection (seeding + the sweep — the P160 suite's
# own two-connection shape)
OWNER_DSN = (
    "host=127.0.0.1 port=5432 dbname={db} user=ledgersg "
    "password=ledgersg_secret_to_change"
)

_NOW = datetime(2026, 12, 10, 12, 0, 0, tzinfo=UTC)


# ---------------------------------------------------------------------------
# 1. the schema rung — the source pins
# ---------------------------------------------------------------------------


class TestTheSchemaRungP174:
    def test_the_three_discovery_functions_carry_the_definer_contract(self) -> None:
        """The §19 purge precedent's three-part contract, per function:
        SECURITY DEFINER (RLS-exempt by ownership — the discovery MUST
        see past the policies) + the pinned search_path (the M-6a
        discipline) + the EXECUTE grant to the runtime role."""
        sql = SCHEMA.read_text(encoding="utf-8")
        for name in (
            "core.list_organisation_ids",
            "gst.list_inflight_transmission_pairs",
            "core.list_overdue_breach_org_ids",
        ):
            block = re.search(
                rf"CREATE OR REPLACE FUNCTION {name}\(", sql
            )
            assert block is not None, f"{name} exists in the schema"
            after = sql[block.start() :]
            end = after.find("\n$$;")
            body = after[: end + 4]
            assert "SECURITY DEFINER" in body, f"{name}: the definer posture"
            assert "SET search_path" in body, f"{name}: the pinned search_path"
            assert (
                f"GRANT EXECUTE ON FUNCTION {name}" in sql
            ), f"{name}: the runtime-role grant"

    def test_the_version_family_moves_in_step(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        assert "Version:    1.2.45" in sql, "the header bump"
        assert "v1.2.45 (2026-12-10)" in sql, "the changelog's newest row"


# ---------------------------------------------------------------------------
# 2. the live-DB proof — the app-role blindness + the opened seam
#    (the P160 suite's own two-connection shape)
# ---------------------------------------------------------------------------


class TestTheLiveDbDiscoveryP174(TestCase):
    """RLS is the isolation layer, not the ORM — the exact production
    failure (a worker's NULL-GUC discovery) + the fix's seam, pinned
    as one pair per discovery function."""

    def _seed_org(self, owner: Any, org_id: uuid.UUID, name: str) -> None:
        owner.execute(
            "INSERT INTO core.organisation (id, name, entity_type, "
            "gst_registered, is_active) VALUES (%s, %s, "
            "'PRIVATE_LIMITED', FALSE, TRUE)",
            [str(org_id), name],
        )

    def test_the_org_lister_sees_what_the_worker_cannot(self) -> None:
        org_id = uuid.uuid4()
        db = settings.DATABASES["default"]["NAME"]
        with psycopg.connect(OWNER_DSN.format(db=db), autocommit=True) as owner:
            self._seed_org(owner, org_id, f"P174 Lister {org_id.hex[:8]}")
            try:
                with psycopg.connect(APP_DSN.format(db=db), autocommit=True) as conn:
                    # the worker's world: NULL GUCs — the direct query
                    # is blind (the exact production failure)
                    direct = conn.execute(
                        "SELECT count(*) FROM core.organisation "
                        "WHERE id = %s",
                        [str(org_id)],
                    ).fetchone()[0]
                    self.assertEqual(
                        direct,
                        0,
                        "a NULL-GUC app-role worker reads ZERO org rows "
                        "(the blindness the sweeps died on)",
                    )
                    # the seam: the definer function sees the org
                    listed = {
                        str(row[0])
                        for row in conn.execute(
                            "SELECT * FROM core.list_organisation_ids()"
                        ).fetchall()
                    }
                    self.assertIn(
                        str(org_id),
                        listed,
                        "the org lister returns the org the worker "
                        "cannot see directly",
                    )
                    # the unregistered filter the turnover sweep needs
                    unreg = {
                        str(row[0])
                        for row in conn.execute(
                            "SELECT * FROM "
                            "core.list_organisation_ids(TRUE, TRUE)"
                        ).fetchall()
                    }
                    self.assertIn(str(org_id), unreg)
            finally:
                owner.execute(
                    "DELETE FROM audit.event_log WHERE org_id = %s",
                    [str(org_id)],
                )
                owner.execute(
                    "DELETE FROM core.organisation WHERE id = %s",
                    [str(org_id)],
                )

    def test_the_peppol_pairs_discovery_sees_what_the_worker_cannot(
        self,
    ) -> None:
        org_id = uuid.uuid4()
        message_id = uuid.uuid4()
        db = settings.DATABASES["default"]["NAME"]
        with psycopg.connect(OWNER_DSN.format(db=db), autocommit=True) as owner:
            self._seed_org(owner, org_id, f"P174 Peppol {org_id.hex[:8]}")
            owner.execute(
                "INSERT INTO invoicing.contact (id, org_id, name, "
                "is_customer) VALUES (gen_random_uuid(), %s, "
                "'P174 probe contact', TRUE)",
                [str(org_id)],
            )
            owner.execute(
                "INSERT INTO invoicing.document (id, org_id, "
                "document_type, document_number, document_date, "
                "contact_id, status) VALUES (gen_random_uuid(), %s, "
                "'SALES_INVOICE', %s, '2026-01-01', (SELECT id FROM "
                "invoicing.contact WHERE org_id = %s LIMIT 1), "
                "'APPROVED')",
                [str(org_id), f"P174-DOC-{org_id.hex[:8]}", str(org_id)],
            )
            owner.execute(
                "INSERT INTO gst.peppol_transmission_log (id, org_id, "
                "document_id, status, peppol_message_id) VALUES ("
                "gen_random_uuid(), %s, (SELECT id FROM "
                "invoicing.document WHERE org_id = %s LIMIT 1), "
                "'TRANSMITTING', %s)",
                [str(org_id), str(org_id), str(message_id)],
            )
            try:
                with psycopg.connect(APP_DSN.format(db=db), autocommit=True) as conn:
                    direct = conn.execute(
                        "SELECT count(*) FROM gst.peppol_transmission_log "
                        "WHERE peppol_message_id = %s",
                        [str(message_id)],
                    ).fetchone()[0]
                    self.assertEqual(
                        direct,
                        0,
                        "a NULL-GUC app-role worker reads ZERO "
                        "transmission rows (the status-poll backstop's "
                        "death)",
                    )
                    pairs = {
                        (str(row[0]), str(row[1]))
                        for row in conn.execute(
                            "SELECT peppol_message_id, org_id FROM "
                            "gst.list_inflight_transmission_pairs()"
                        ).fetchall()
                    }
                    self.assertIn(
                        (str(message_id), str(org_id)),
                        pairs,
                        "the pairs lister returns the in-flight pair "
                        "the worker cannot see directly",
                    )
            finally:
                owner.execute(
                    "DELETE FROM audit.event_log WHERE org_id = %s",
                    [str(org_id)],
                )
                owner.execute(
                    "DELETE FROM gst.peppol_transmission_log WHERE "
                    "org_id = %s",
                    [str(org_id)],
                )
                owner.execute(
                    "DELETE FROM invoicing.document WHERE org_id = %s",
                    [str(org_id)],
                )
                owner.execute(
                    "DELETE FROM invoicing.contact WHERE org_id = %s",
                    [str(org_id)],
                )
                owner.execute(
                    "DELETE FROM core.organisation WHERE id = %s",
                    [str(org_id)],
                )

    def test_the_breach_clock_discovery_sees_what_the_worker_cannot(
        self,
    ) -> None:
        org_id = uuid.uuid4()
        reporter_id = uuid.uuid4()
        db = settings.DATABASES["default"]["NAME"]
        with psycopg.connect(OWNER_DSN.format(db=db), autocommit=True) as owner:
            self._seed_org(owner, org_id, f"P174 Breach {org_id.hex[:8]}")
            owner.execute(
                "INSERT INTO core.app_user (id, email, full_name, "
                "is_active, password, created_at, updated_at) VALUES "
                "(%s, %s, 'p174', TRUE, 'x', %s, %s)",
                [
                    str(reporter_id),
                    f"p174-breach-{reporter_id.hex[:8]}@t.sg",
                    _NOW,
                    _NOW,
                ],
            )
            owner.execute(
                "INSERT INTO core.pdpa_breach_log (id, org_id, "
                "reported_by_id, discovered_at, breach_class, "
                "affected_count, description, assessment_outcome, "
                "pdpc_notified_at, pdpc_due_at) VALUES ("
                "gen_random_uuid(), %s, %s, %s, 'LOSS', 10, "
                "'P174 probe', 'NOTIFIABLE_PDPC', NULL, %s)",
                [
                    str(org_id),
                    str(reporter_id),
                    _NOW - timedelta(days=10),
                    _NOW - timedelta(days=5),
                ],
            )
            try:
                with psycopg.connect(APP_DSN.format(db=db), autocommit=True) as conn:
                    direct = conn.execute(
                        "SELECT count(*) FROM core.pdpa_breach_log "
                        "WHERE org_id = %s",
                        [str(org_id)],
                    ).fetchone()[0]
                    self.assertEqual(
                        direct,
                        0,
                        "a NULL-GUC app-role worker reads ZERO breach "
                        "rows (the statutory s26D alert's death)",
                    )
                    orgs = {
                        str(row[0])
                        for row in conn.execute(
                            "SELECT * FROM "
                            "core.list_overdue_breach_org_ids()"
                        ).fetchall()
                    }
                    self.assertIn(
                        str(org_id),
                        orgs,
                        "the breach-clock lister returns the org the "
                        "worker cannot see directly",
                    )
            finally:
                owner.execute(
                    "DELETE FROM audit.event_log WHERE org_id = %s",
                    [str(org_id)],
                )
                owner.execute(
                    "DELETE FROM core.pdpa_breach_log WHERE org_id = %s",
                    [str(org_id)],
                )
                owner.execute(
                    "DELETE FROM core.app_user WHERE id = %s",
                    [str(reporter_id)],
                )
                owner.execute(
                    "DELETE FROM core.organisation WHERE id = %s",
                    [str(org_id)],
                )


# ---------------------------------------------------------------------------
# 3. the task re-wiring — the functional + source pins
# ---------------------------------------------------------------------------


@pytest.mark.django_db
class TestTheTaskRewiringP174:
    def _transmission_world(
        self, test_organisation: Any, test_user: Any
    ) -> tuple[Any, Any]:
        """A TRANSMITTING log with a known AP message id (the ORM
        path — the same connection the task's discovery query runs
        on, so the fixture rows are visible without a commit)."""
        from apps.core.models import InvoiceDocument
        from apps.peppol.models import PeppolTransmissionLog
        from tests.conftest import create_test_contact

        contact = create_test_contact(test_organisation, is_customer=True)
        document = InvoiceDocument.objects.create(
            org=test_organisation,
            document_type="SALES_INVOICE",
            document_number=f"INV-P174-{uuid.uuid4().hex[:6]}",
            issue_date=date(2026, 1, 10),
            due_date=date(2026, 2, 10),
            status="APPROVED",
            total_excl=1,
            gst_total=0,
            total_incl=1,
            amount_paid=0,
            contact=contact,
        )
        log = PeppolTransmissionLog.objects.create(
            org=test_organisation,
            document_id=document.id,
            status="TRANSMITTING",
            peppol_message_id=uuid.uuid4(),
        )
        return log, document

    def test_the_transmitting_sweep_dispatches_via_the_discovery(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """The re-wired sweep's dispatch count survives the discovery
        swap (the superuser test world sees the same rows the definer
        functions return — the existing p83 family's contract, held
        through the re-wire)."""
        from unittest.mock import patch

        from apps.peppol.tasks import sweep_transmitting_logs_task

        log, _document = self._transmission_world(
            test_organisation, test_user
        )
        with patch(
            "apps.peppol.tasks.check_transmission_status_task"
        ) as check_mock:
            result = sweep_transmitting_logs_task()
        assert result == {"dispatched": 1}, result
        check_mock.delay.assert_called_once_with(
            str(log.peppol_message_id), str(test_organisation.id)
        )

    def test_the_cleanup_unscoped_call_sweeps_every_org(
        self, test_organisation: Any, test_user: Any
    ) -> None:
        """NEW-C's fix: the unscoped call (the seeded beat row's own
        shape) becomes the all-orgs sweep — the stale non-final log is
        DELETED (today: WARNING + 0, the guaranteed daily no-op)."""
        from apps.peppol.models import PeppolTransmissionLog
        from apps.peppol.tasks import cleanup_old_transmission_logs_task

        log, _document = self._transmission_world(
            test_organisation, test_user
        )
        PeppolTransmissionLog.objects.filter(id=log.id).update(
            status="PENDING",
            transmitted_at=datetime(2025, 1, 1, tzinfo=UTC),
        )
        deleted = cleanup_old_transmission_logs_task()
        assert deleted >= 1, (
            "the unscoped call must sweep every org (the beat row's "
            "own dispatch shape)"
        )
        assert not PeppolTransmissionLog.objects.filter(id=log.id).exists()

    def test_the_tasks_source_their_discovery_functions(self) -> None:
        """The five re-wired tasks call their discovery function (never
        the bare ORM discovery the RLS policies blind)."""
        peppol = Path("apps/peppol/tasks.py").read_text(encoding="utf-8")
        for fn in (
            "sweep_transmitting_logs_task",
            "mark_overdue_documents_task",
            "sweep_ack_overdue",
            "cleanup_old_transmission_logs_task",
        ):
            body = re.search(
                rf"def {fn}.*?(?=\n@shared_task|\ndef |\Z)", peppol, re.S
            )
            assert body is not None, f"{fn} exists"
            assert (
                "list_organisation_ids" in body.group(0)
                or "list_inflight_transmission_pairs" in body.group(0)
            ), f"{fn}: the discovery rides the definer function"

        core_tasks = Path("apps/core/tasks.py").read_text(encoding="utf-8")
        body = re.search(
            r"def sweep_breach_clocks.*?(?=\n@shared_task|\ndef |\Z)",
            core_tasks,
            re.S,
        )
        assert body is not None, "sweep_breach_clocks exists"
        assert "list_overdue_breach_org_ids" in body.group(0), (
            "the breach-clock discovery rides the definer function"
        )

        turnover = Path(
            "apps/gst/services/turnover_monitor_service.py"
        ).read_text(encoding="utf-8")
        assert "list_organisation_ids" in turnover, (
            "the turnover sweep's org list rides the definer function"
        )

    def test_the_wrong_worker_comment_is_corrected(self) -> None:
        """The in-code comment that contradicted the repo's own
        doctrine ("the rows are visible because celery workers
        connect as the app role") is gone — the P17 truth stands."""
        peppol = Path("apps/peppol/tasks.py").read_text(encoding="utf-8")
        assert "the rows are visible because celery workers connect" not in (
            peppol
        ), "the doctrine-contradicting claim is retired"

    def test_the_seed_description_matches_the_retention_doctrine(self) -> None:
        """NEW-C: the seeded row's description no longer inverts the
        task's own retention doctrine (DELIVERED logs are NEVER
        deleted)."""
        seeder = (
            Path(__file__).resolve().parents[4]
            / "scripts"
            / "seed_beat_tasks.py"
        ).read_text(encoding="utf-8")
        assert "DELIVERED-log cleanup" not in seeder, (
            "the doctrine-inverting description is corrected"
        )
        assert "non-final" in seeder, (
            "the corrected copy names the retention-safe scope"
        )
