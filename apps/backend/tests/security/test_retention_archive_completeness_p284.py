"""P284 — the archive's completeness (the re-audit's find;
``docs/REMEDIATION_PLAN_2026-12-21_P284.md`` §1).

The FK census of ``gst."return"`` shows five incoming foreign keys;
the P283 archive serialized three children. The fourth —
``gst.reminder_delivery.return_id``, ON DELETE CASCADE at the DB
(the P186 delivery-outbox family) — was silently cascaded by the
purge's raw ``DELETE``, unarchived. The delivery history (which
milestones fired, when, to which recipient, the sent stamps) is the
evidence the app discharged its notification duty — it rides the
archive now, and the purge's children-first order becomes EXHAUSTIVE
by construction (the silent cascade never fires on the purge path).
"""

from __future__ import annotations

import hashlib
import json
from datetime import date
from typing import Any

import pytest

from apps.core.models import Organisation
from apps.core.models.gst_return import GSTReturn

pytestmark = pytest.mark.django_db


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P284 Complete Org {suffix}",
        legal_name=f"P284 Complete {suffix} Pte Ltd",
        uen=f"202624{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"A9{suffix[:7]}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(org: Organisation) -> GSTReturn:
    """A FILED return whose floor has run out (2019 + 5 = 2024)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2019, 1, 1),
        period_end=date(2019, 1, 31),
        filing_due_date=date(2019, 2, 28),
        status="FILED",
        box1_std_rated_supplies="10000.0000",
        box4_total_supplies="10000.0000",
        box6_output_tax="900.0000",
        box8_net_gst="900.0000",
        box18_net_gst_copy="900.0000",
        box20_total_tax="900.0000",
    )


def _make_reminders(org: Organisation, ret: GSTReturn) -> None:
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    from apps.core.models.reminder_delivery import ReminderDelivery

    now = dj_tz.now()
    ReminderDelivery.objects.create(
        org=org,
        return_obj=ret,
        milestone_day=14,
        recipient_email="finance@p284-complete.sg",
        claimed_at=now,
        claim_expires_at=now + timedelta(minutes=15),
        sent_at=None,
    )
    ReminderDelivery.objects.create(
        org=org,
        return_obj=ret,
        milestone_day=3,
        recipient_email="finance@p284-complete.sg",
        claimed_at=now,
        claim_expires_at=now + timedelta(minutes=15),
        sent_at=None,
    )


def _canonical(doc: Any) -> str:
    return json.dumps(
        doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )


class TestTheArchiveCompleteness:
    def test_a1_the_reminders_ride_the_archive(self) -> None:
        from apps.core.services import retention_service

        org = _make_org("R01")
        ret = _make_return(org)
        _make_reminders(org, ret)
        doc = retention_service.archive_return(ret, as_user=None)
        assert len(doc["reminder_deliveries"]) == 2
        # the deterministic order (milestone, recipient)
        assert [r["milestone_day"] for r in doc["reminder_deliveries"]] == [
            3,
            14,
        ]

    def test_a2_the_fields_serialize(self) -> None:
        from apps.core.services import retention_service

        org = _make_org("F02")
        ret = _make_return(org)
        _make_reminders(org, ret)
        # the evidence stamp lands on one row
        from apps.core.models.reminder_delivery import ReminderDelivery

        row = ReminderDelivery.objects.filter(
            return_obj=ret, milestone_day=3
        ).first()
        assert row is not None
        row.sent_at = row.claimed_at
        row.save(update_fields=["sent_at"])
        doc = retention_service.archive_return(ret, as_user=None)
        by_milestone = {
            r["milestone_day"]: r for r in doc["reminder_deliveries"]
        }
        assert by_milestone[3]["recipient_email"] == (
            "finance@p284-complete.sg"
        )
        assert by_milestone[3]["sent_at"] is not None
        assert by_milestone[14]["sent_at"] is None
        # the lease pair rides (the crashed-worker recovery evidence)
        assert by_milestone[14]["claim_expires_at"] is not None

    def test_a3_the_purge_deletes_the_reminders_explicitly(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The children-first order is EXHAUSTIVE: the reminder rows
        are archived then explicitly deleted — the raw return delete
        never relies on the silent cascade; the archive file holds
        them after the purge."""
        import io

        from django.core.management import call_command

        from apps.core.models.reminder_delivery import ReminderDelivery

        org = _make_org("P03")
        ret = _make_return(org)
        _make_reminders(org, ret)
        out = io.StringIO()
        call_command(
            "retention_purge_admin",
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
            stdout=out,
            stderr=out,
        )
        assert not ReminderDelivery.objects.filter(
            return_obj_id=ret.id
        ).exists()
        target = tmp_path / f"return_{ret.id}.json"
        doc = json.loads(target.read_text(encoding="utf-8"))
        assert len(doc["reminder_deliveries"]) == 2
        assert doc["reminder_deliveries"][0]["milestone_day"] == 3

    def test_a4_the_digest_still_round_trips(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The new child list joins the digest basis — the receiver
        re-derives by stripping the same two envelope keys."""
        import io

        from django.core.management import call_command

        from apps.core.models import AuditEventLog

        org = _make_org("D04")
        ret = _make_return(org)
        _make_reminders(org, ret)
        out = io.StringIO()
        call_command(
            "retention_purge_admin",
            "--purge",
            "--return",
            str(ret.id),
            "--archive-dir",
            str(tmp_path),
            "--as-user",
            test_user.email,
            "--commit",
            stdout=out,
            stderr=out,
        )
        target = tmp_path / f"return_{ret.id}.json"
        doc = json.loads(target.read_text(encoding="utf-8"))
        basis = {
            key: value
            for key, value in doc.items()
            if key not in ("archived_at", "archived_by")
        }
        digest = hashlib.sha256(
            _canonical(basis).encode("utf-8")
        ).hexdigest()
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).order_by("-id").first()
        assert row is not None
        assert row.new_data is not None
        assert row.new_data["archive_sha256"] == digest


class TestTheFKCensusGate:
    """Wave B — the no-silent-cascade doctrine, made structural:
    every FK into the statutory record is ARCHIVED (its rows
    serialized by archive_return), RESTRICT at the DB (the P278
    statutory mirror), or the self-FK (the amendment lineage — a
    parent reference, not a child). A future FK addition fails
    this census until its family is handled."""

    def test_b1_every_fk_into_the_return_is_handled(self) -> None:
        from django.db import connection

        from apps.core.services import retention_service

        archived_families = {
            "invoicenow_coverage_document",
            "settlement_allocation",
            "retained_asset",
            "reminder_delivery",
        }
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT conrelid::regclass::text, confdeltype
                FROM pg_constraint
                WHERE confrelid = 'gst."return"'::regclass
                  AND contype = 'f'
                """
            )
            rows = cursor.fetchall()
        assert rows, "the census must see the FKs"
        for table, deltype in rows:
            # the regclass text form varies with search_path
            # (schema.name or the bare name) — strip the schema
            # and any quoting
            name = table.split(".", 1)[-1].strip('"')
            if name == "return":
                # the self-FK (the amendment lineage) — a parent
                # reference, serialized as the return's own field
                continue
            assert name in archived_families or deltype == "r", (
                f"the FK {name} → gst.return is neither archived "
                f"nor RESTRICT (delete type {deltype!r}) — the "
                "no-silent-cascade doctrine is breached"
            )
        # the archived families the archive ACTUALLY serializes
        # (the mirror side of the census — a family listed here but
        # missing from the document is the same breach)
        org = _make_org("C05")
        ret = _make_return(org)
        doc = retention_service.archive_return(ret, as_user=None)
        assert "reminder_deliveries" in doc
        assert "coverage_documents" in doc
        assert "settlement_allocations" in doc
        assert "retained_assets" in doc
