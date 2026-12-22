"""P287 Wave A — the two-phase purge (the REGISTERED head row
R2-DB-03 / R6-M06: "Archive writes and database rollback can
diverge"). The reports' prescription, executed: serialize on the
return, stage an exclusive durable export, verify it, persist a
resumable manifest before deletion, recheck holds and child
snapshot at commit, and test disk-full, duplicate workers, audit
failure and restore — never discarding an existing archive simply
to make retry succeed.

The defect being closed (the five windows, verified at the P286
tree): the final archive file was written INSIDE the delete
transaction — a DB rollback left the final file blocking retry
(W1), disk-full truncated the FINAL name (W2), a post-commit power
loss could lose the not-yet-fsynced archive (W3), concurrent
purges TOCTOU-overwrote (W4), and no reconciliation existed (W5).
"""

from __future__ import annotations

import hashlib
import io
import json
import os
from datetime import date
from typing import TYPE_CHECKING, Any
from uuid import uuid4

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.core.models import AuditEventLog, Organisation
from apps.core.models.gst_return import GSTReturn

if TYPE_CHECKING:
    from pathlib import Path

pytestmark = pytest.mark.django_db


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P287 Durability Org {suffix}",
        legal_name=f"P287 Durability {suffix} Pte Ltd",
        uen=f"202624{suffix[:3]}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"P9{suffix[:7]}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(
    org: Organisation,
    *,
    start: date = date(2019, 1, 1),
    end: date = date(2019, 1, 31),
    status: str = "FILED",
) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=date(2019, 2, 28),
        status=status,
    )


def _run(*args: str, op: str = "") -> str:
    if op:
        args = (*args, "--as-user", op)
    out = io.StringIO()
    call_command(
        "retention_purge_admin", *args, stdout=out, stderr=out
    )
    return out.getvalue()


def _fail(*args: str, op: str = "") -> str:
    if op:
        args = (*args, "--as-user", op)
    out = io.StringIO()
    with pytest.raises(CommandError) as excinfo:
        call_command(
            "retention_purge_admin", *args, stdout=out, stderr=out
        )
    return str(excinfo.value)


def _file_digest(path: Path) -> str:
    """The receiver's re-derivation convention: the digest is over
    the canonical JSON of the evidence MINUS the volatile envelope
    keys (archived_at/archived_by)."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    basis = {
        k: v for k, v in doc.items() if k not in ("archived_at", "archived_by")
    }
    canonical = json.dumps(
        basis, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _stage_sibling(
    directory: Path, return_id: Any, digest_doc: dict[str, Any]
) -> Path:
    """A synthetic staging sibling (the crash-debris shape) —
    P290/B5: stamped PAST the in-flight grace window (the honest
    crash-observed-after-the-grace fixture; the arms' liveness
    gates answer possibly-live for anything younger and never
    fire)."""
    import time as _time

    from apps.core.services.retention_service import (
        _STAGING_IN_FLIGHT_GRACE_SECONDS,
    )

    sibling = directory / f"return_{return_id}.json.{uuid4().hex}.staging"
    sibling.write_text(
        json.dumps(digest_doc, sort_keys=True, separators=(",", ":")),
        encoding="utf-8",
    )
    old = _time.time() - _STAGING_IN_FLIGHT_GRACE_SECONDS - 60
    os.utime(sibling, (old, old))
    return sibling


class TestTheStagedDurableExport:
    def test_a1a_the_committed_purge_stages_then_publishes(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The happy path through the new machinery: the final file
        lands at the FINAL name, no staging sibling survives, and
        the audit row carries the path + digest (the manifest)."""
        org = _make_org("A01")
        ret = _make_return(org)
        out = _run(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )
        assert "RETENTION_PURGE_APPLIED" in out
        final = tmp_path / f"return_{ret.id}.json"
        assert final.exists()
        assert list(tmp_path.glob("*.staging")) == []
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        assert row.new_data is not None
        assert row.new_data["archive_path"] == str(final)
        assert row.new_data["archive_sha256"] == _file_digest(final)

    def test_a1b_disk_full_never_touches_the_final_name(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """W2: a mid-write OSError leaves NO final file (the staged
        write is the only writer and it dies before any delete),
        the return SURVIVES, and the retry succeeds."""
        from apps.core.services import retention_service

        org = _make_org("A02")
        ret = _make_return(org)
        real_write = retention_service._write_staged_archive

        def exploding(staging: Path, payload: bytes) -> None:
            real_write(staging, payload)
            staging.write_bytes(b"{truncated")  # the mid-write crash shape
            raise OSError(28, "No space left on device")

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service, "_write_staged_archive", exploding
            )
            with pytest.raises(OSError):
                retention_service.purge_return(
                    str(ret.id),
                    as_user=test_user,
                    archive_dir=str(tmp_path),
                )
        assert not (tmp_path / f"return_{ret.id}.json").exists()
        assert GSTReturn.objects.filter(id=ret.id).exists()
        # the retry is not blocked (the debris never held the final name)
        _run(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )
        assert (tmp_path / f"return_{ret.id}.json").exists()


class TestTheCommitTimeRechecks:
    def test_a2a_a_child_landed_between_staging_and_commit(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The snapshot re-check: a child row injected after the
        staging but before the delete transaction changes the
        re-serialized digest and the purge refuses typed — the
        evidence would have been incomplete. The return SURVIVES;
        the retry (the child now present at staging) archives it."""
        from apps.core.services import retention_service
        from apps.peppol.models import InvoiceNowCoverageDocument

        org = _make_org("A03")
        ret = _make_return(org)
        real_stage = retention_service._write_staged_archive

        def stage_then_inject(staging: Path, payload: bytes) -> None:
            real_stage(staging, payload)
            InvoiceNowCoverageDocument.objects.create(
                org=org,
                gst_return=ret,
                direction="OUTWARD",
                channel="NON_PEPPOL",
                document_type="INVOICE",
                document_ref="INV-P287-RACE",
                document_date=date(2019, 1, 20),
                counterparty_name="P287 Race Co",
                supply_type="STANDARD_RATED",
                deadline=date(2019, 1, 31),
            )

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_write_staged_archive",
                stage_then_inject,
            )
            from common.exceptions import ValidationError as LedgerError

            with pytest.raises(LedgerError) as excinfo:
                retention_service.purge_return(
                    str(ret.id),
                    as_user=test_user,
                    archive_dir=str(tmp_path),
                )
            assert excinfo.value.code == "retention_purge_snapshot_changed"
        assert GSTReturn.objects.filter(id=ret.id).exists()
        assert not (tmp_path / f"return_{ret.id}.json").exists()
        # the retry archives the child too (the re-stage sees it)
        _run(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )
        final = tmp_path / f"return_{ret.id}.json"
        doc = json.loads(final.read_text(encoding="utf-8"))
        refs = [
            child.get("document_ref")
            for child in doc.get("coverage_documents", [])
        ]
        assert "INV-P287-RACE" in refs

    def test_a2b_the_return_row_lock_serializes_concurrent_purges(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The reports' 'serialize on the return': while a purge
        transaction holds the return row's FOR UPDATE, a second
        connection's FOR UPDATE on the same row is REFUSED (NOWAIT)
        — the interleaved double-DELETE cannot happen."""
        pytest.importorskip("psycopg")
        import psycopg
        from django.conf import settings

        from apps.core.services import retention_service

        # a unique-per-run suffix: this test COMMITS (transaction=True
        # — the second connection must see the row), so a fixed UEN
        # would collide with the debris of a previously failed run
        org = _make_org(uuid4().hex[:7])
        ret = _make_return(org)
        real_stage = retention_service._write_staged_archive

        class HoldTheLockError(Exception):
            """The probe's own signal — the lock was demonstrated, the
            purge rolls back (never a real failure)."""

        def stage_then_signal(staging: Path, payload: bytes) -> None:
            real_stage(staging, payload)
            # open the delete transaction manually and hold it open
            from django.db import transaction

            with transaction.atomic():
                locked = GSTReturn.objects.select_for_update().get(
                    id=ret.id
                )
                assert locked.id == ret.id
                # prove a second connection cannot take the same lock
                db = settings.DATABASES["default"]
                dsn = (
                    "host="
                    + os.environ.get("TEST_PG_HOST", "127.0.0.1")
                    + f" port={db.get('PORT', '5432')} "
                    + f"dbname={db['NAME']} user={db['USER']} "
                    + f"password={db['PASSWORD']}"
                )
                with psycopg.connect(dsn) as conn2:
                    with pytest.raises(
                        psycopg.errors.LockNotAvailable
                    ) as lock_err:
                        conn2.execute(
                            'SELECT id FROM gst."return" '
                            "WHERE id = %s FOR UPDATE NOWAIT",
                            (str(ret.id),),
                        )
                    assert lock_err.value.sqlstate == "55P03"
            raise HoldTheLockError()  # roll the whole purge back

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service, "_write_staged_archive", stage_then_signal
            )
            with pytest.raises(HoldTheLockError):
                retention_service.purge_return(
                    str(ret.id),
                    as_user=test_user,
                    archive_dir=str(tmp_path),
                )
        assert GSTReturn.objects.filter(id=ret.id).exists()
        # transaction=True COMMITS — this test owns its debris (the
        # uuid-namespacing convention cannot apply: c9's inventory
        # counts purge-eligible returns GLOBALLY, so a leftover 2019
        # FILED return would break it on the next run). The cleanup
        # rides the same authorised path the purge itself uses.
        from django.db import connection as dj_connection
        from django.db import transaction as dj_transaction

        with dj_transaction.atomic(), dj_connection.cursor() as cursor:
            cursor.execute(
                "SET LOCAL app.retention_purge = 'authorised'"
            )
            cursor.execute(
                'DELETE FROM gst."return" WHERE id = %s',
                [str(ret.id)],
            )
        Organisation.objects.filter(id=org.id).delete()
        assert not GSTReturn.objects.filter(id=ret.id).exists()

    test_a2b_the_return_row_lock_serializes_concurrent_purges = pytest.mark.django_db(
        transaction=True
    )(test_a2b_the_return_row_lock_serializes_concurrent_purges)


class TestTheResumablePublish:
    def test_a3a_an_audit_failure_rolls_back_and_never_blocks_retry(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """W1's death: an audit-emit failure inside the delete
        transaction rolls everything back — the final file NEVER
        exists (the publish is post-commit), and the retry succeeds
        without any manual reconciliation."""
        from apps.core.models import AuditEventLog
        from apps.core.services import retention_service

        org = _make_org("A05")
        ret = _make_return(org)

        def audit_outage(**_kw: Any) -> int | None:
            raise RuntimeError("audit outage")

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(AuditEventLog, "emit", staticmethod(audit_outage))
            with pytest.raises(RuntimeError):
                retention_service.purge_return(
                    str(ret.id),
                    as_user=test_user,
                    archive_dir=str(tmp_path),
                )
        assert GSTReturn.objects.filter(id=ret.id).exists()
        assert not (tmp_path / f"return_{ret.id}.json").exists()
        _run(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )
        assert (tmp_path / f"return_{ret.id}.json").exists()

    def test_a3b_stale_staging_debris_never_blocks_retry(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The existence check reads the FINAL name only: a staging
        sibling from a crashed attempt is not a blocker."""
        org = _make_org("A06")
        ret = _make_return(org)
        _stage_sibling(
            tmp_path,
            ret.id,
            {"synthetic": "debris from a crashed attempt"},
        )
        _run(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )
        assert (tmp_path / f"return_{ret.id}.json").exists()

    def test_a3c_the_publish_is_idempotent_on_equal_digests(
        self, tmp_path: Any
    ) -> None:
        """The EEXIST arm: an existing final file whose digest equals
        the staged evidence is an idempotent success (the staging is
        cleaned); a DIFFERENT digest refuses typed — never an
        overwrite (the append-only doctrine at the file level)."""
        from apps.core.services import retention_service
        from common.exceptions import ValidationError as LedgerError

        payload = {"a": 1}
        staging = tmp_path / f"return_{uuid4()}.json.{uuid4().hex}.staging"
        staging.write_text(json.dumps(payload), encoding="utf-8")
        final = tmp_path / f"return_{uuid4()}.json"
        final.write_text(json.dumps(payload), encoding="utf-8")

        retention_service._publish_archive(staging, final, _file_digest(final))
        assert final.exists()
        assert not staging.exists()

        # the conflict arm
        staging2 = tmp_path / f"return_{uuid4()}.json.{uuid4().hex}.staging"
        staging2.write_text(json.dumps({"a": 2}), encoding="utf-8")
        final2 = tmp_path / f"return_{uuid4()}.json"
        final2.write_text(json.dumps({"a": 1}), encoding="utf-8")
        with pytest.raises(LedgerError) as excinfo:
            retention_service._publish_archive(
                staging2, final2, _file_digest(staging2)
            )
        assert excinfo.value.code == "retention_purge_archive_conflict"
        assert final2.read_text(encoding="utf-8") == json.dumps({"a": 1})


class TestTheVerifyReconciliation:
    def _purge_one(
        self, test_user: Any, tmp_path: Any, suffix: str
    ) -> tuple[Organisation, GSTReturn, Path]:
        org = _make_org(suffix)
        ret = _make_return(org)
        _run(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )
        return org, ret, tmp_path / f"return_{ret.id}.json"

    def test_a4a_verify_green_on_a_healthy_archive(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        self._purge_one(test_user, tmp_path, "V01")
        out = _run("--verify", "--archive-dir", str(tmp_path))
        assert "0 missing" in out
        assert "0 mismatched" in out

    def test_a4b_verify_recovers_an_interrupted_publish(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The resumable arm: a committed purge whose publish was
        interrupted (the final file never landed, the staging file
        survived) is AUTO-PUBLISHED by --verify from the staging
        file — the W3 window's recovery."""
        org, ret, final = self._purge_one(test_user, tmp_path, "V02")
        # simulate the crash-between-commit-and-publish
        expected_digest = _file_digest(final)
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling(tmp_path, ret.id, doc)
        final.unlink()
        out = _run("--verify", "--archive-dir", str(tmp_path))
        assert "RECOVERED" in out
        assert final.exists()
        assert _file_digest(final) == expected_digest
        assert not staging.exists()  # consumed by the recovery publish

    def test_a4c_verify_refuses_a_lost_archive(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """A committed purge whose evidence is GONE (no final file,
        no staging) is a nonzero CRITICAL — never a silent pass."""
        _, ret, final = self._purge_one(test_user, tmp_path, "V03")
        final.unlink()
        msg = _fail("--verify", "--archive-dir", str(tmp_path))
        assert str(ret.id) in msg
        assert "missing" in msg.lower()

    def test_a4d_verify_flags_a_tampered_archive(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        _, _, final = self._purge_one(test_user, tmp_path, "V04")
        doc = json.loads(final.read_text(encoding="utf-8"))
        doc["box1_std_rated_supplies"] = "999999.0000"
        final.write_text(json.dumps(doc), encoding="utf-8")
        msg = _fail("--verify", "--archive-dir", str(tmp_path))
        assert "mismatch" in msg.lower()

    def test_a4e_verify_names_orphans_and_debris_never_deletes(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """Orphan final files (no audit row) and staging debris are
        NAMED for the operator, never deleted by --verify."""
        self._purge_one(test_user, tmp_path, "V05")
        orphan = tmp_path / f"return_{uuid4()}.json"
        orphan.write_text("{}", encoding="utf-8")
        debris = tmp_path / f"return_{uuid4()}.json.{uuid4().hex}.staging"
        debris.write_text("{}", encoding="utf-8")
        out = _run("--verify", "--archive-dir", str(tmp_path))
        assert orphan.name in out
        assert debris.name in out
        assert orphan.exists()
        assert debris.exists()
