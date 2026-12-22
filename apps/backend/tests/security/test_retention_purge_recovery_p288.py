"""P288 Wave A — the recovery's own honesty (the P287 self-audit's
finds in the two-phase purge's own seams, validated at HEAD before
this file was written; the plan:
docs/REMEDIATION_PLAN_2026-12-22_P288.md §1 Wave A).

The Critical being closed (SA-C1): ``purge_return``'s ``finally``
reclaimed the staging file whenever the publish failed — even AFTER
the delete transaction committed, when the staging file is the ONLY
surviving copy of the purged statutory evidence. The registered
row's own doctrine ("Never discard an existing archive simply to
make retry succeed") was violated in the one window the two-phase
design exists for.

The family: SA-H1 (the verify recovery's unguarded os.link), SA-M1
(the manifest's path integrity), SA-M2 (the un-audited recovery),
SA-M3 (the world-readable statutory mode), SA-L1 (the typed
boundary), SA-L2a (the in-flight grace), SA-L3 (the reuse), and
the SA-I fold-ins.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import time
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
        name=f"P288 Recovery Org {suffix}",
        legal_name=f"P288 Recovery {suffix} Pte Ltd",
        uen=f"202625{suffix}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"Q9{suffix}X",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(
    org: Organisation,
    *,
    status: str = "FILED",
) -> GSTReturn:
    # the DB trigger owns retention_until (period_end + 5y — never
    # writable); 2019 periods land past the floor by construction
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2019, 1, 1),
        period_end=date(2019, 1, 31),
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
    """The receiver's re-derivation convention: the digest over the
    canonical JSON of the evidence MINUS the volatile envelope keys
    (archived_at/archived_by)."""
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
    import os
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


def _purge_one(
    test_user: Any, tmp_path: Any, suffix: str, *, subdir: Path | None = None
) -> tuple[Organisation, GSTReturn, Path]:
    """A clean committed purge into tmp_path (or a subdir)."""
    org = _make_org(suffix)
    ret = _make_return(org)
    target_dir = subdir if subdir is not None else tmp_path
    _run(
        "--purge", "--return", str(ret.id),
        "--archive-dir", str(target_dir),
        "--as-user", test_user.email, "--commit",
    )
    return org, ret, target_dir / f"return_{ret.id}.json"


class TestTheCommittedPublishedSplit:
    """SA-C1 (Critical): the finally's reclaim is bounded by the
    COMMIT, not the publish — a post-commit publish failure leaves
    the staging file for --verify's recovery arm."""

    def test_a1a_post_commit_publish_failure_keeps_the_staging(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        from apps.core.services import retention_service

        org = _make_org("P1A")
        ret = _make_return(org)

        def publish_explodes(
            staging: Path, final: Path, digest: str
        ) -> None:
            raise OSError(28, "No space left on device")

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service, "_publish_archive", publish_explodes
            )
            with pytest.raises(OSError):
                retention_service.purge_return(
                    str(ret.id),
                    as_user=test_user,
                    archive_dir=str(tmp_path),
                )
        # the delete transaction COMMITTED — the return is gone
        assert not GSTReturn.objects.filter(id=ret.id).exists()
        # the final never landed; the staging file SURVIVES (the
        # only surviving copy of the statutory evidence)
        final = tmp_path / f"return_{ret.id}.json"
        assert not final.exists()
        siblings = list(
            tmp_path.glob(f"return_{ret.id}.json.*.staging")
        )
        assert len(siblings) == 1, (
            "the staged evidence must survive a post-commit publish "
            "failure — it is the only copy (the pre-P288 finally "
            "destroyed it)"
        )
        # the manifest row carries the digest the recovery must match
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        assert row.new_data is not None
        expected_digest = row.new_data["archive_sha256"]
        # P290/B5: the crash-left sibling ages past the in-flight
        # grace before the re-run (the honest operator-returns-after-
        # the-window shape — the arms' liveness gates answer
        # possibly-live for anything younger, exactly as the debris
        # walk's A7 grace always has)
        crash_old = time.time() - 3600
        os.utime(siblings[0], (crash_old, crash_old))
        # --verify completes the interrupted publish (the resumable
        # arm — the Phase-3 comment's own promise, now true)
        out = _run("--verify", "--archive-dir", str(tmp_path))
        assert "RECOVERED" in out
        assert final.exists()
        assert _file_digest(final) == expected_digest
        assert not siblings[0].exists()  # consumed by the recovery

    def test_a1b_the_typed_conflict_keeps_the_staged_evidence(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """A different archive appearing at the final name in the
        post-commit window refuses typed — and the STAGED evidence
        survives for the operator's reconciliation (never discarded
        to make the retry look clean)."""
        from apps.core.services import retention_service
        from common.exceptions import ValidationError as LedgerError

        org = _make_org("P1B")
        ret = _make_return(org)
        final = tmp_path / f"return_{ret.id}.json"
        real_publish = retention_service._publish_archive

        def publish_into_conflict(
            staging: Path, target: Path, digest: str
        ) -> None:
            # a different archive lands at the final name in the
            # window (the operator-restored-volume shape)
            target.write_text(
                json.dumps({"something": "else entirely"}),
                encoding="utf-8",
            )
            real_publish(staging, target, digest)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_publish_archive",
                publish_into_conflict,
            )
            with pytest.raises(LedgerError) as excinfo:
                retention_service.purge_return(
                    str(ret.id),
                    as_user=test_user,
                    archive_dir=str(tmp_path),
                )
            assert (
                excinfo.value.code == "retention_purge_archive_conflict"
            )
        # the purge committed; the conflicting final is never
        # overwritten; the staged evidence SURVIVES
        assert not GSTReturn.objects.filter(id=ret.id).exists()
        assert json.loads(final.read_text(encoding="utf-8")) == {
            "something": "else entirely"
        }
        siblings = list(
            tmp_path.glob(f"return_{ret.id}.json.*.staging")
        )
        assert len(siblings) == 1, (
            "the typed conflict must leave the staged evidence in "
            "place — the operator reconciles from it"
        )
        # and the conflict message points at the survivor
        assert str(siblings[0]) in str(excinfo.value) or (
            "staging" in str(excinfo.value)
        )


class TestTheVerifyWalkResilience:
    """SA-H1 (High) + SA-L3: the recovery arm reuses _publish_archive
    and the walk survives per-row filesystem failures."""

    def test_a2a_a_dangling_symlink_squatting_the_final_name(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """A dangling symlink at the target makes exists() read False
        while link(2) answers EEXIST — pre-P288 the recovery arm
        crashed the whole walk with a raw FileExistsError. The fix:
        the row lands in mismatched, the walk completes, the symlink
        is never touched, and the evidence sibling survives."""
        org, ret, final = _purge_one(test_user, tmp_path, "P2A")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling(tmp_path, ret.id, doc)
        final.unlink()
        final.symlink_to(tmp_path / "nowhere-at-all")
        assert not final.exists()  # the dangling shape
        msg = _fail("--verify", "--archive-dir", str(tmp_path))
        assert "1 mismatched" in msg, (
            "the squatted final name is the tamper-shaped mismatch "
            "verdict — P290/C1 routes the publish's typed conflict "
            "to the doctrinal arm (the pre-P290 shape answered the "
            "UNKNOWN-copy errors arm, and the old substring pin "
            "matched the '0 mismatched' summary label vacuously)"
        )
        assert final.is_symlink()  # never overwritten, never deleted
        assert staging.exists()  # the evidence sibling survives

    def test_a2b_the_recovery_race_with_an_equal_digest_target(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """A concurrent verify (or the purge's own publish) landing
        the target between the exists() check and the link is an
        IDEMPOTENT success through _publish_archive's EEXIST-equal
        arm — never a FileExistsError crash."""
        from apps.core.services import retention_service

        org, ret, final = _purge_one(test_user, tmp_path, "P2B")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling(tmp_path, ret.id, doc)
        expected = _file_digest(staging)
        final.unlink()
        real_derive = retention_service._rederive_file_digest
        planted: list[bool] = []

        def derive_that_races(
            path: Path, *, strict: bool = False
        ) -> str:
            # the concurrent publisher lands the identical evidence
            # AFTER the walk's exists() check, BEFORE the link
            # (P290/B5: the mock carries the strict kwarg — the P289
            # ok arm calls _rederive_file_digest(target, strict=True)
            # and a single-positional mock TypeErrors on reuse)
            if path == staging and not planted:
                planted.append(True)
                final.write_text(
                    staging.read_text(encoding="utf-8"),
                    encoding="utf-8",
                )
            return real_derive(path, strict=strict)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_rederive_file_digest",
                derive_that_races,
            )
            out = _run("--verify", "--archive-dir", str(tmp_path))
        assert planted, "the race window was exercised"
        assert "RECOVERED" in out
        assert final.exists()
        assert _file_digest(final) == expected

    def test_a2c_an_unreadable_row_never_aborts_the_walk(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """A per-row OSError (an unreadable archive directory) lands
        the row in the new errors arm — the walk CONTINUES (a
        reconciliation tool must never abort mid-report) and exits
        nonzero naming the unverifiable row."""
        org1, ret1, final1 = _purge_one(test_user, tmp_path, "P2C1")
        locked = tmp_path / "locked"
        locked.mkdir()
        org2, ret2, final2 = _purge_one(
            test_user, tmp_path, "P2C2", subdir=locked
        )
        assert final2.exists()
        locked.chmod(0o000)
        try:
            out = io.StringIO()
            with pytest.raises(CommandError):
                call_command(
                    "retention_purge_admin",
                    "--verify",
                    "--archive-dir",
                    str(tmp_path),
                    stdout=out,
                    stderr=out,
                )
            text = out.getvalue()
            assert "UNVERIFIABLE" in text, (
                "the unreadable row is named, never a traceback"
            )
            # the walk completed: the healthy row is still reported
            assert str(ret1.id) in text or "1 ok" in text
        finally:
            locked.chmod(0o755)


class TestManifestPathIntegrity:
    """SA-M1: the manifest carries absolute paths; the scan dir is
    validated."""

    def test_a3a_a_relative_archive_dir_is_refused_typed(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("P3A")
        ret = _make_return(org)
        rel = tmp_path / "rel-archives"
        rel.mkdir()
        with pytest.MonkeyPatch.context() as mp:
            mp.chdir(tmp_path)
            msg = _fail(
                "--purge", "--return", str(ret.id),
                "--archive-dir", "rel-archives",
                "--as-user", test_user.email, "--commit",
            )
        assert "absolute" in msg.lower(), (
            "a relative --archive-dir bakes a CWD-dependent path "
            "into the statutory manifest — the refusal is the "
            "honest cut"
        )
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_a3b_a_relative_manifest_path_is_malformed(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("P3B")
        AuditEventLog.emit(
            user_id=test_user.id,
            action="RETENTION_PURGE_APPLIED",
            entity_schema="core",
            entity_table="organisation",
            entity_id=org.id,
            new_data={
                "return_id": str(uuid4()),
                "org_id": str(org.id),
                "archive_path": "relative/return_x.json",
                "archive_sha256": "ab" * 32,
            },
            critical=True,
        )
        out = io.StringIO()
        with pytest.raises(CommandError):
            call_command(
                "retention_purge_admin",
                "--verify",
                "--archive-dir",
                str(tmp_path),
                stdout=out,
                stderr=out,
            )
        text = out.getvalue()
        assert "0 missing" in text, (
            "a relative manifest path is never chased against the "
            "CWD — it is the malformed arm, not a false missing"
        )
        assert "1 malformed" in text

    def test_a3c_a_nonexistent_scan_dir_is_refused(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        _fail(
            "--verify",
            "--archive-dir",
            str(tmp_path / "does-not-exist"),
        )


class TestTheRecoveryAuditRow:
    """SA-M2: the recovery is an audited privileged mutation (the
    P126 doctrine) — and A4's emit+publish ride ONE transaction."""

    def test_a4a_the_recovery_lands_its_own_audit_row(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final = _purge_one(test_user, tmp_path, "P4A")
        expected = _file_digest(final)
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling(tmp_path, ret.id, doc)
        final.unlink()
        original_row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        out = _run("--verify", "--archive-dir", str(tmp_path))
        assert "RECOVERED" in out
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_RECOVERED", entity_id=org.id
        ).get()
        assert row.new_data is not None
        assert row.new_data["return_id"] == str(ret.id)
        assert row.new_data["archive_path"] == str(final)
        assert row.new_data["archive_sha256"] == expected
        assert row.new_data["completes"] == original_row.id
        assert row.new_data["recovered_from"] == staging.name

    def test_a4b_an_unauditable_recovery_never_publishes(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The emit rides the publish's transaction: an audit outage
        prevents the publish (no unauditable privileged mutation) and
        the row is named in the errors arm — nonzero, no traceback."""
        org, ret, final = _purge_one(test_user, tmp_path, "P4B")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling(tmp_path, ret.id, doc)
        final.unlink()
        real_emit = AuditEventLog.emit

        def emit_refuses_recovery(**kw: Any) -> int | None:
            if kw.get("action") == "RETENTION_PURGE_RECOVERED":
                raise RuntimeError("recovery audit outage")
            return real_emit(**kw)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                AuditEventLog, "emit", staticmethod(emit_refuses_recovery)
            )
            out = io.StringIO()
            with pytest.raises(CommandError):
                call_command(
                    "retention_purge_admin",
                    "--verify",
                    "--archive-dir",
                    str(tmp_path),
                    stdout=out,
                    stderr=out,
                )
            text = out.getvalue()
            assert "UNVERIFIABLE" in text
        assert not final.exists()  # the publish never happened
        assert staging.exists()  # the evidence sibling survives
        assert not AuditEventLog.objects.filter(
            action="RETENTION_PURGE_RECOVERED", entity_id=org.id
        ).exists()


class TestTheStatutoryMode:
    """SA-M3: the staged (and therefore published) archive is
    operator-only — statutory PII never world-readable."""

    def test_a5a_the_published_archive_is_operator_only(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final = _purge_one(test_user, tmp_path, "P5A")
        mode = final.stat().st_mode & 0o777
        assert mode == 0o600, (
            f"the statutory archive is {oct(mode)} — the hardlinked "
            "inode inherits the staging file's mode"
        )


class TestTheTypedBoundary:
    """SA-L1: malformed ids are refused at the typed boundary —
    never a Django ValidationError traceback, never a path probe on
    an unvalidated string."""

    def test_a6a_a_malformed_return_id_exits_typed(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        msg = _fail(
            "--purge", "--return", "not-a-uuid",
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )
        assert "uuid" in msg.lower() or "return" in msg.lower()

    def test_a6b_a_traversal_shaped_return_id_never_probes(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        msg = _fail(
            "--purge", "--return", "../../x",
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )
        assert "uuid" in msg.lower() or "return" in msg.lower()
        assert not (tmp_path.parent / "x.json").exists()

    def test_a6c_a_malformed_operator_id_exits_typed(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("P6C")
        ret = _make_return(org)
        msg = _fail(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", "x" * 33, "--commit",
        )
        assert "resolve" in msg.lower() or "operator" in msg.lower()

    def test_a6d_the_service_refuses_a_malformed_id_typed(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        from apps.core.services import retention_service
        from common.exceptions import LedgerSGException

        with pytest.raises(LedgerSGException):
            retention_service.purge_return(
                "../../x",
                as_user=test_user,
                archive_dir=str(tmp_path),
            )


class TestTheInFlightGrace:
    """SA-L2a: a staging sibling younger than the grace window is
    in-flight (a purge may be running — never 'reclaim by hand');
    older debris stays debris."""

    def test_a7a_fresh_staging_is_in_flight_old_is_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        _purge_one(test_user, tmp_path, "P7A")
        # P290/B5: the fresh sibling is staged WITHOUT the backdate
        # (the module's _stage_sibling now stamps the honest
        # crash-observed-after-the-grace shape — the live shape is
        # mtime-now, exactly what a running purge's Phase 1 leaves)
        fresh = tmp_path / (
            f"return_{uuid4()}.json.{uuid4().hex}.staging"
        )
        fresh.write_text("{}", encoding="utf-8")
        old = _stage_sibling(tmp_path, uuid4(), {"x": 2})
        backdated = time.time() - 3600
        os.utime(old, (backdated, backdated))
        out = _run("--verify", "--archive-dir", str(tmp_path))
        assert fresh.name in out
        assert "IN-FLIGHT" in out or "in-flight" in out
        assert "do NOT reclaim" in out or "do not reclaim" in out
        assert old.name in out
        assert "DEBRIS" in out
        # both survive: the protocol never deletes anything
        assert fresh.exists() and old.exists()


class TestTheInfoFoldIns:
    """SA-I (a): the malformed row ids join the nonzero exit
    message; SA-I (c): the NULL floor is a typed refusal."""

    def test_a8a_malformed_row_ids_join_the_exit_message(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("P8A")
        AuditEventLog.emit(
            user_id=test_user.id,
            action="RETENTION_PURGE_APPLIED",
            entity_schema="core",
            entity_table="organisation",
            entity_id=org.id,
            new_data={
                "return_id": str(uuid4()),
                "org_id": str(org.id),
                "archive_path": "",  # the malformed shape
                "archive_sha256": "",
            },
            critical=True,
        )
        msg = _fail("--verify", "--archive-dir", str(tmp_path))
        assert "malformed" in msg.lower()
        # the row id itself must be named in the exit message
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        assert str(row.id) in msg

    def test_a8b_a_null_retention_floor_is_a_typed_refusal(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The DB trigger always stamps the floor, so the NULL shape
        only arises on an in-memory instance (a partial() or a
        manually-built row) — but the check must answer the typed
        refusal, never an AssertionError (stripped under -O) or a
        None-comparison TypeError."""
        from apps.core.services import retention_service
        from common.exceptions import ValidationError as LedgerError

        org = _make_org("P8B")
        # in-memory only (never saved — the trigger owns the stamp)
        ret = GSTReturn(
            org=org,
            return_type="F5",
            period_start=date(2019, 1, 1),
            period_end=date(2019, 1, 31),
            filing_due_date=date(2019, 2, 28),
            status="FILED",
            retention_until=None,
        )
        with pytest.raises(LedgerError) as excinfo:
            retention_service.check_purge_eligible(ret)
        assert excinfo.value.code == "retention_purge_floor"


class TestTheVocabularyRung:
    """A9 (v1.2.99): the audit vocabulary admits the recovery's own
    action word — the rung's live proof (the schema file's P288
    block + apply_p288_rung.py)."""

    def test_a9a_the_vocabulary_admits_the_recovery_action(
        self, test_user: Any
    ) -> None:
        org = _make_org("P9A")
        AuditEventLog.emit(
            user_id=test_user.id,
            action="RETENTION_PURGE_RECOVERED",
            entity_schema="core",
            entity_table="organisation",
            entity_id=org.id,
            new_data={"return_id": str(uuid4())},
            critical=True,
        )
        assert AuditEventLog.objects.filter(
            action="RETENTION_PURGE_RECOVERED", entity_id=org.id
        ).exists()
