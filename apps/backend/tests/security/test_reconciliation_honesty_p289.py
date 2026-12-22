"""P289 Waves A+B — the reconciliation's own honesty + the purge's
own pre-flight (the P288 self-audit's finds, validated at HEAD
before this file was written; the plan:
docs/REMEDIATION_PLAN_2026-12-22_P289.md §1 Waves A/B).

Wave A closes the two Mediums in the P288 recovery machinery's own
seams: M-1 (the verify walk's ok arm blesses a digest-equal SYMLINK
— the exact layout `_publish_archive`'s own guard rejects) and M-2
(the emit→link ordering's unaudited-publish window: `_publish_archive`
unlinks the staging sibling INSIDE the atomic, so a link-then-commit-
failure publishes durably with the emit rolled back — and the
docstring's two-run claim was false on both counts). L-1 (the racing
verify's duplicate recovery rows) and L-5 (the unreadable final
accused of "tamper or corruption") fold in.

Wave B closes the purge's own pre-flight gap (L-3: a DANGLING symlink
at the final name is discovered only AFTER the destructive delete),
the dry-run's unfaithful rehearsal (L-4), the unknown-age debris
classification (L-6 — unknown age is the possibly-live shape), and
the orphan walk's un-normalized path comparison (I-2).
"""

from __future__ import annotations

import io
import json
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
        name=f"P289 Reconciliation Org {suffix}",
        legal_name=f"P289 Reconciliation {suffix} Pte Ltd",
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
    return str(excinfo.value) + "\n" + out.getvalue()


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


def _recovery_rows(org: Organisation) -> list[AuditEventLog]:
    return list(
        AuditEventLog.objects.filter(
            action="RETENTION_PURGE_RECOVERED", entity_id=org.id
        )
    )


class TestTheWalksSymlinkDoctrine:
    """M-1: the ok arm must enforce the same symlink doctrine
    `_publish_archive` declares — the evidence must BE at the final
    name, never merely reachable through a link someone else owns."""

    def test_a1a_a_digest_equal_symlink_is_never_ok(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final = _purge_one(test_user, tmp_path, "A1A")
        # a digest-equal COPY at another name, with the final replaced
        # by a symlink pointing at it — `exists()` and the digest read
        # THROUGH the link answer for it, but the directory entry is
        # someone else's to swap
        copy = tmp_path / f"elsewhere_{ret.id}.json"
        copy.write_text(final.read_text(encoding="utf-8"), encoding="utf-8")
        final.unlink()
        final.symlink_to(copy)
        assert final.exists()  # the trap: the link resolves

        out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "MISMATCHED" in out, (
            "a symlink at the final name must never verify ok — the "
            "walk's own doctrine (the _publish_archive guard)"
        )
        assert "0 ok" not in out or "MISMATCHED" in out


class TestTheCompensatingCompletion:
    """M-2: the unaudited-publish window closure — a publish whose
    audit row did not commit (the link-then-commit-failure shape)
    is completed by the NEXT --verify (the compensating arm), and
    the error copy names the UNKNOWN state honestly."""

    def _interrupted_shape(
        self, test_user: Any, tmp_path: Any, suffix: str
    ) -> tuple[Organisation, GSTReturn, Path, Path]:
        """final present + digest ok + the staging sibling surviving
        + NO recovery row — the crash-after-link state (with the
        deferred reclaim, exactly what a link-then-commit-failure
        leaves)."""
        org, ret, final = _purge_one(test_user, tmp_path, suffix)
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling(tmp_path, ret.id, doc)
        return org, ret, final, staging

    def test_a2a_the_interrupted_recovery_is_completed(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final, staging = self._interrupted_shape(
            test_user, tmp_path, "A2A"
        )
        out = _run("--verify", "--archive-dir", str(tmp_path))

        assert "RECOVERED" in out, (
            "a digest-ok final with its staging sibling surviving and "
            "no RETENTION_PURGE_RECOVERED row is the interrupted "
            "recovery — the walk must complete the audit"
        )
        rows = _recovery_rows(org)
        assert len(rows) == 1
        assert rows[0].new_data is not None
        assert rows[0].new_data["return_id"] == str(ret.id)
        assert not staging.exists(), (
            "the completed reconciliation reclaims the sibling"
        )

    def test_a2b_the_already_audited_publish_never_duplicates(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The idempotency guard (L-1): a publish whose recovery row
        ALREADY landed (a crash between the commit and the post-commit
        reclaim, or a racing verify) — the walk reclaims the sibling
        and answers ok, never a duplicate row."""
        org, ret, final, staging = self._interrupted_shape(
            test_user, tmp_path, "A2B"
        )
        applied = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        # the racing verifier's already-landed row
        AuditEventLog.emit(
            user_id=applied.user_id,
            action="RETENTION_PURGE_RECOVERED",
            entity_schema="core",
            entity_table="organisation",
            entity_id=org.id,
            new_data={
                "return_id": str(ret.id),
                "org_id": str(org.id),
                "archive_path": str(final),
                "archive_sha256": "x",
                "recovered_from": staging.name,
                "completes": applied.id,
            },
            critical=True,
        )

        out = _run("--verify", "--archive-dir", str(tmp_path))

        assert len(_recovery_rows(org)) == 1, (
            "an already-audited publish never lands a second "
            "RETENTION_PURGE_RECOVERED row (the racing-verify guard)"
        )
        assert not staging.exists(), (
            "the lingering sibling is reclaimed (the crash between "
            "the commit and the post-commit reclaim)"
        )
        assert "1 ok" in out

    def test_a2d_the_link_then_commit_failure_two_run_closure(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The M-2 proof: the link lands, the atomic's own fsync
        raises — the emit rolls back, the sibling SURVIVES (the
        deferred reclaim), the errors arm names the UNKNOWN publish
        state; the NEXT --verify completes the audit (a2a's shape)."""
        from apps.core.services import retention_service

        org, ret, final = _purge_one(test_user, tmp_path, "A2D")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling(tmp_path, ret.id, doc)
        final.unlink()

        def disk_full_at_the_fsync(_dir: Path) -> None:
            raise OSError(28, "No space left on device")

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service, "_fsync_dir", disk_full_at_the_fsync
            )
            first = _fail("--verify", "--archive-dir", str(tmp_path))

        # the honest UNKNOWN copy — never the pre-link truth
        assert "UNKNOWN" in first, (
            "a post-link failure's publish state is UNKNOWN — the "
            "link may have landed un-audited; the copy must say so"
        )
        assert "no publish happened" not in first, (
            "the pre-link wording is FALSE for the post-link shape"
        )
        # the crash state: the link landed, the sibling survives, no row
        assert final.exists()
        assert staging.exists()
        assert not _recovery_rows(org)

        # the second run completes what the crash interrupted
        second = _run("--verify", "--archive-dir", str(tmp_path))
        assert "RECOVERED" in second
        assert len(_recovery_rows(org)) == 1
        assert not staging.exists()

    def test_a2e_the_emit_failure_keeps_the_p288_contract(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The split never regresses a4b: an audit outage BEFORE the
        link publishes nothing — 'no publish happened' stays TRUE."""
        org, ret, final = _purge_one(test_user, tmp_path, "A2E")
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
            out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "UNVERIFIABLE" in out
        assert "no publish happened" in out, (
            "the pre-link outage truth keeps its wording"
        )
        assert not final.exists()
        assert staging.exists()
        assert not _recovery_rows(org)


class TestTheUnreadableFinal:
    """L-5: an unreadable-but-present final is a filesystem failure
    (the errors arm), never a "tamper or corruption" accusation."""

    def test_a4a_a_permission_walled_final_answers_unverifiable(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        _org, _ret, final = _purge_one(test_user, tmp_path, "A4A")
        final.chmod(0o000)

        try:
            out = _fail("--verify", "--archive-dir", str(tmp_path))

            assert "UNVERIFIABLE" in out, (
                "an unreadable final is the filesystem-failure arm"
            )
            assert "tamper or corruption" not in out, (
                "a read failure is never a tamper claim"
            )
        finally:
            final.chmod(0o644)


class TestThePurgesOwnPreflight:
    """L-3: a DANGLING symlink at the final name is a squatted name —
    the typed refusal must fire BEFORE the destructive delete."""

    def test_b1a_a_dangling_symlink_squat_refuses_before_the_delete(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("B1A")
        ret = _make_return(org)
        squat = tmp_path / f"return_{ret.id}.json"
        squat.symlink_to(tmp_path / "nowhere.json")
        assert not squat.exists()  # dangling — exists() answers False

        msg = _fail(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email, "--commit",
        )

        assert "RETENTION-PURGE-ARCHIVE-EXISTS" in msg
        assert GSTReturn.objects.filter(id=ret.id).exists(), (
            "the squat must be refused BEFORE the destructive phase — "
            "the pre-P289 shape committed the delete first"
        )


class TestTheDryRunsRehearsal:
    """L-4: a green dry run is a faithful rehearsal of the commit's
    own refusal classes — the cheap pre-flights run in the dry run."""

    def test_b2a_a_relative_archive_dir_refuses_in_the_dry_run(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("B2A")
        ret = _make_return(org)
        msg = _fail(
            "--purge", "--return", str(ret.id),
            "--archive-dir", "relative_dir",
            "--as-user", test_user.email,
        )
        assert "RETENTION-PURGE-ARCHIVE-RELATIVE" in msg

    def test_b2b_a_nonexistent_dir_refuses_in_the_dry_run(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("B2B")
        ret = _make_return(org)
        msg = _fail(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path / "nope"),
            "--as-user", test_user.email,
        )
        assert "RETENTION-PURGE-ARCHIVE-DIR" in msg

    def test_b2c_an_occupied_final_refuses_in_the_dry_run(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("B2C")
        ret = _make_return(org)
        (tmp_path / f"return_{ret.id}.json").write_text(
            "{}", encoding="utf-8"
        )
        msg = _fail(
            "--purge", "--return", str(ret.id),
            "--archive-dir", str(tmp_path),
            "--as-user", test_user.email,
        )
        assert "RETENTION-PURGE-ARCHIVE-EXISTS" in msg

    def test_b2d_the_healthy_dry_run_keeps_its_copy(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("B2D")
        ret = _make_return(org)
        out = _run(
            "--purge", "--return", str(ret.id),
            "--as-user", test_user.email,
        )
        assert "DRY RUN" in out
        assert GSTReturn.objects.filter(id=ret.id).exists()


class TestTheUnknownAgeClassification:
    """L-6: a staging sibling whose mtime cannot be read is the
    possibly-live shape — IN-FLIGHT, never "reclaim by hand"."""

    def test_b3a_an_unstatable_sibling_is_in_flight(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        from pathlib import Path

        _org, _ret, final = _purge_one(test_user, tmp_path, "B3A")
        staging = tmp_path / (
            f"return_{_ret.id}.json.{uuid4().hex}.staging"
        )
        staging.write_text("{}", encoding="utf-8")
        real_stat = Path.stat

        def stat_refuses(self: Path, **kw: Any) -> Any:
            if self.name == staging.name:
                raise PermissionError(13, "Permission denied")
            return real_stat(self, **kw)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(Path, "stat", stat_refuses)
            out = _run("--verify", "--archive-dir", str(tmp_path))

        assert "IN-FLIGHT" in out, (
            "an UNREADABLE mtime is an UNKNOWN age — the conservative "
            "bin (a live purge's evidence), never DEBRIS"
        )
        assert "DEBRIS" not in out


class TestTheOrphanPathNormalization:
    """I-2: the orphan walk compares realpaths — a differently-spelled
    --archive-dir (a `..` segment) yields no false ORPHANs."""

    def test_b4a_a_dotted_spelling_yields_no_false_orphans(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        arch = tmp_path / "arch"
        arch.mkdir()
        _org, _ret, final = _purge_one(
            test_user, tmp_path, "B4A", subdir=arch
        )
        assert final.exists()

        spelled = tmp_path / "arch" / ".." / "arch"
        out = _run("--verify", "--archive-dir", str(spelled))

        assert "ORPHAN" not in out, (
            "the orphan comparison must normalise both sides — the "
            "same directory spelled with a `..` segment is not an orphan"
        )
