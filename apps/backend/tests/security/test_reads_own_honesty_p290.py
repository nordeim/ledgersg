"""P290 Waves A-D — the read's own honesty + the arms' liveness
doctrine + the conflict arm's doctrine + the pre-flight parity (the
P289 self-audit's finds, validated at HEAD before this file was
written; the plan: docs/REMEDIATION_PLAN_2026-12-22_P290.md §1).

Wave A (F-1, the High): `_rederive_file_digest(strict=True)` re-raises
ValueError/AttributeError too — a readable-but-CORRUPT final (non-JSON
garbage, or valid-JSON-non-dict) crashed the whole --verify walk
mid-report. The fix is the except SPLIT the docstring always claimed:
only the READ failure re-raises when strict; the parse/shape failures
fold to "" (the MISMATCHED arm — the read succeeded, the content is
wrong).

Wave B (F-2, the Medium): the compensating and resumable arms have no
liveness discriminator — a LIVE purge's own Phase-3 window (or the
Phase-2-commit→Phase-3-link window) presented the interrupted-recovery
shape to a concurrent --verify, landing a spurious
RETENTION_PURGE_RECOVERED CRITICAL row narrating an interruption that
never happened. The fix: both arms consult the sibling's age (the
debris walk's own A7 grace) before firing — a young (or unstat-able)
sibling is the possibly-live shape the arms never touch.

Wave C (F-2a/F-7): the resumable arm's broad except swallowed
`_publish_archive`'s typed conflict (the dangling-symlink squat, the
EEXIST-different-content race) into the UNKNOWN copy — the doctrinal
verdict for a squatted final name is MISMATCHED (the evidence must BE
at the final name); the P288 a2a pin was vacuous ("mismatch" matched
the "0 mismatched" summary label) and now strengthens to "1 mismatched".

Wave D (F-3/F-4/F-5/F-9): the dry-run's no-dir overclaim, the
validator-parity drift (the shared pre-flight helper), the rung gate's
dead 42P01 match + the missing damaged-volume discriminator + the
unhandled malformed-version ValueError, and the sid falsy asymmetry.
"""

from __future__ import annotations

import io
import json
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

REPO_ROOT = __file__.rsplit("/apps/backend/tests/", 1)[0]
RUNG_SCRIPT = REPO_ROOT + "/scripts/apply_p288_rung.py"

# P298/Wave C: the p288 gate is now the shared-module delegation — the
# behavioral rows monkeypatch the SHARED module's subprocess (the
# wrapper's calls route through _rung_pre_flight's own namespace).
def _load_shared_gate() -> Any:
    import importlib.util
    from pathlib import Path as _Path

    shared = _Path(RUNG_SCRIPT).parent / "_rung_pre_flight.py"
    spec = importlib.util.spec_from_file_location(
        "_rung_pre_flight_test", str(shared)
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    import sys

    sys.modules["_rung_pre_flight_test"] = mod
    # the delegation imports `from _rung_pre_flight import ...` — the
    # cached name must be the CANONICAL one so the monkeypatch lands
    sys.modules["_rung_pre_flight"] = mod
    spec.loader.exec_module(mod)
    return mod
COMMAND_FILE = (
    REPO_ROOT
    + "/apps/backend/apps/core/management/commands/"
    + "retention_purge_admin.py"
)


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P290 Reads Own Honesty Org {suffix}",
        legal_name=f"P290 {suffix} Pte Ltd",
        uen=f"202626{suffix}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"Q9{suffix}Y",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _make_return(org: Organisation) -> GSTReturn:
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2019, 1, 1),
        period_end=date(2019, 1, 31),
        filing_due_date=date(2019, 2, 28),
        status="FILED",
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


def _stage_sibling_old(
    directory: Path, return_id: Any, digest_doc: dict[str, Any]
) -> Path:
    """A synthetic staging sibling stamped OLD — the honest
    crash-observed-after-the-grace shape (the arms' liveness gates
    answer possibly-live for anything younger than the grace)."""
    from apps.core.services.retention_service import (
        _STAGING_IN_FLIGHT_GRACE_SECONDS,
    )

    sibling = directory / f"return_{return_id}.json.{uuid4().hex}.staging"
    sibling.write_text(
        json.dumps(digest_doc, sort_keys=True, separators=(",", ":")),
        encoding="utf-8",
    )
    old = time.time() - _STAGING_IN_FLIGHT_GRACE_SECONDS - 60
    import os

    os.utime(sibling, (old, old))
    return sibling


def _stage_sibling_fresh(
    directory: Path, return_id: Any, digest_doc: dict[str, Any]
) -> Path:
    """A synthetic staging sibling stamped NOW — the live-purge (or
    the just-crashed) shape: younger than the grace window."""
    sibling = directory / f"return_{return_id}.json.{uuid4().hex}.staging"
    sibling.write_text(
        json.dumps(digest_doc, sort_keys=True, separators=(",", ":")),
        encoding="utf-8",
    )
    return sibling


def _age_sibling_old(sibling: Path) -> None:
    """Fast-forward a fresh sibling past the grace window (the
    after-grace re-run shape)."""
    import os

    from apps.core.services.retention_service import (
        _STAGING_IN_FLIGHT_GRACE_SECONDS,
    )

    old = time.time() - _STAGING_IN_FLIGHT_GRACE_SECONDS - 60
    os.utime(sibling, (old, old))


def _purge_one(
    test_user: Any, tmp_path: Any, suffix: str
) -> tuple[Organisation, GSTReturn, Path]:
    org = _make_org(suffix)
    ret = _make_return(org)
    _run(
        "--purge", "--return", str(ret.id),
        "--archive-dir", str(tmp_path),
        "--as-user", test_user.email, "--commit",
    )
    return org, ret, tmp_path / f"return_{ret.id}.json"


def _recovery_rows(org: Organisation) -> list[AuditEventLog]:
    return list(
        AuditEventLog.objects.filter(
            action="RETENTION_PURGE_RECOVERED", entity_id=org.id
        )
    )


class TestTheStrictDigestsOwnHonesty:
    """F-1: a readable-but-corrupt final is the MISMATCHED arm's own
    shape (the read succeeded, the content is wrong) — never a
    mid-walk crash, never the errors arm."""

    def test_a1b_a_readable_non_json_final_answers_mismatched(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        _org, _ret, final = _purge_one(test_user, tmp_path, "A1B")
        final.write_text("tampered - not json at all", encoding="utf-8")

        out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "1 mismatched" in out, (
            "a readable-but-corrupt final digests to the mismatch "
            "verdict — the walk must COMPLETE, naming the path in the "
            "exit message (the pre-P290 shape raised a raw "
            "JSONDecodeError past every catch arm)"
        )
        assert str(final) in out

    def test_a1c_a_non_dict_json_final_answers_mismatched(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        _org, _ret, final = _purge_one(test_user, tmp_path, "A1C")
        final.write_text("[1, 2, 3]", encoding="utf-8")

        out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "1 mismatched" in out, (
            "a valid-JSON-but-non-dict final is the same corrupt-"
            "content class — the AttributeError folded to the "
            "mismatch verdict, never a crash"
        )


class TestTheArmsLivenessDoctrine:
    """F-2: the verify arms never touch a possibly-live purge's
    evidence — the same sentence the debris walk's A7 grace enforces."""

    def test_b5a_a_live_purges_phase3_window_never_recovers(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The empirically-reproduced race: a --verify interleaved
        inside a LIVE purge's own Phase-3 window (the link landed,
        the reclaim pending) must answer ok — never a spurious
        RETENTION_PURGE_RECOVERED row narrating an interruption that
        never happened."""
        from apps.core.services import retention_service

        org = _make_org("B5A")
        ret = _make_return(org)
        raced: list[str] = []
        real_publish = retention_service._publish_archive

        def publish_with_mid_phase3_window(
            staging: Path, final: Path, digest: str,
            *, defer_reclaim: bool = False,
        ) -> None:
            import contextlib

            # the link lands (the window opens), the unlink pends
            real_publish(staging, final, digest, defer_reclaim=True)
            if not raced:
                raced.append("RACING")  # the guard FIRST — never re-enter
                out = io.StringIO()
                with contextlib.suppress(CommandError):
                    call_command(
                        "retention_purge_admin", "--verify",
                        "--archive-dir", str(tmp_path),
                        stdout=out, stderr=out,
                    )
                raced[0] = out.getvalue()
            if not defer_reclaim:
                with contextlib.suppress(OSError):
                    staging.unlink(missing_ok=True)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_publish_archive",
                publish_with_mid_phase3_window,
            )
            _run(
                "--purge", "--return", str(ret.id),
                "--archive-dir", str(tmp_path),
                "--as-user", test_user.email, "--commit",
            )

        assert raced, "the mid-Phase-3 window was exercised"
        assert "RECOVERED" not in raced[0], (
            "a LIVE purge's Phase-3 window is not an interrupted "
            "recovery — the compensating arm must not fire"
        )
        assert len(_recovery_rows(org)) == 0, (
            "no spurious RETENTION_PURGE_RECOVERED CRITICAL row — "
            "the false-interruption narrative is permanent statutory "
            "noise on the append-only trail"
        )
        assert "IN-FLIGHT" in raced[0], (
            "the young sibling is named in-flight — the operator "
            "visibility for the possibly-live evidence"
        )
        # the purge itself completed normally
        final = tmp_path / f"return_{ret.id}.json"
        assert final.exists()
        assert not list(
            tmp_path.glob(f"return_{ret.id}.json.*.staging")
        ), "the purge's own reclaim removed its sibling"

    def test_b5b_a_fresh_sibling_interrupted_shape_answers_ok(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The compensating side, seconds after the crash: the final
        IS there and digest-ok — the row answers ok, the sibling is
        named in-flight (the audit completion pends the grace)."""
        org, ret, final = _purge_one(test_user, tmp_path, "B5B")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_fresh(tmp_path, ret.id, doc)

        out = _run("--verify", "--archive-dir", str(tmp_path))

        assert "1 ok" in out, (
            "the evidence verdict is TRUE — the final is published "
            "and digest-ok; the row answers ok"
        )
        assert "IN-FLIGHT" in out, (
            "the surviving young sibling is named — the audit "
            "completion rides the next --verify after the grace"
        )
        assert staging.exists(), "the young sibling is never touched"
        assert len(_recovery_rows(org)) == 0

    def test_b5c_the_after_grace_verify_completes_the_row(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The two-run closure WITH the grace: the crash-left sibling
        ages past the window — the NEXT --verify completes the audit
        row and reclaims (the a2a contract, grace-delayed)."""
        org, ret, final = _purge_one(test_user, tmp_path, "B5C")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_fresh(tmp_path, ret.id, doc)

        first = _run("--verify", "--archive-dir", str(tmp_path))
        assert "1 ok" in first and "IN-FLIGHT" in first

        _age_sibling_old(staging)
        second = _run("--verify", "--archive-dir", str(tmp_path))

        assert "RECOVERED" in second
        assert len(_recovery_rows(org)) == 1
        assert not staging.exists(), "the completion reclaims"

    def test_b5d_a_fresh_sibling_resumable_shape_answers_in_flight(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The resumable side, seconds after the crash: the final is
        MISSING and the sibling is young — the purge may be RUNNING;
        the arm publishes nothing, emits nothing, answers in-flight."""
        org, ret, final = _purge_one(test_user, tmp_path, "B5D")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_fresh(tmp_path, ret.id, doc)
        final.unlink()

        out = _run("--verify", "--archive-dir", str(tmp_path))

        assert "IN-FLIGHT" in out, (
            "a missing final with a young sibling is the possibly-"
            "live purge — named in-flight with the re-run instruction"
        )
        assert "MISSING" not in out, (
            "never the CRITICAL missing alarm for a possibly-live "
            "purge"
        )
        assert not final.exists(), "nothing was published"
        assert staging.exists(), "the young sibling is never touched"
        assert len(_recovery_rows(org)) == 0

    def test_b5e_the_after_grace_verify_resumes(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The crash-left sibling ages past the window — the NEXT
        --verify resumes the publish (the a4a contract, grace-
        delayed)."""
        org, ret, final = _purge_one(test_user, tmp_path, "B5E")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_fresh(tmp_path, ret.id, doc)
        final.unlink()

        first = _run("--verify", "--archive-dir", str(tmp_path))
        assert "IN-FLIGHT" in first and not final.exists()

        _age_sibling_old(staging)
        second = _run("--verify", "--archive-dir", str(tmp_path))

        assert "RECOVERED" in second
        assert final.exists(), "the resume published the evidence"
        assert len(_recovery_rows(org)) == 1
        assert not staging.exists()

    def test_b5f_a_verify_racing_the_landed_row_never_duplicates(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The a3a practical-race pin: a second verify interleaved in
        the FIRST racer's post-commit window (the emit landed, the
        reclaim pending) sees the claimed row — it answers ok and
        reclaims, never a duplicate (the guard collapses the
        practical window)."""
        from pathlib import Path as _PathMod

        org, ret, final = _purge_one(test_user, tmp_path, "B5F")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_old(tmp_path, ret.id, doc)

        raced: list[str] = []
        real_unlink = _PathMod.unlink

        def unlink_that_races_the_reclaim(
            self: Path, *, missing_ok: bool = False
        ) -> None:
            import contextlib

            if self.name == staging.name and not raced:
                raced.append("RACING")  # the guard FIRST — never re-enter
                out = io.StringIO()
                with contextlib.suppress(CommandError):
                    call_command(
                        "retention_purge_admin", "--verify",
                        "--archive-dir", str(tmp_path),
                        stdout=out, stderr=out,
                    )
                raced[0] = out.getvalue()
            real_unlink(self, missing_ok=missing_ok)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(_PathMod, "unlink", unlink_that_races_the_reclaim)
            first = _run("--verify", "--archive-dir", str(tmp_path))

        assert raced, "the post-commit race window was exercised"
        assert "1 ok" in raced[0], (
            "the racing verify sees the CLAIMED row — it answers ok"
        )
        assert "RECOVERED" not in raced[0]
        assert len(_recovery_rows(org)) == 1, (
            "exactly ONE RETENTION_PURGE_RECOVERED row — the "
            "practical racing window collapses"
        )
        assert "RECOVERED" in first
        assert not staging.exists()

    def test_b5g_the_blind_guard_never_duplicates_the_db_decides(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """P295/D3 (the v1.2.101 rung's service seam): the TRUE
        interleave — both racers pass the check-then-emit guard
        before either commits (the exact window the guard's own
        docstring documented as the residual since P289). The guard
        is blinded (monkeypatched False) so the second racer's emit
        FIRES — the partial unique index uq_event_log_recovery_
        completes refuses it at the DB layer, and the service seam's
        IntegrityError catch converts the refusal to the idempotent
        ok outcome: never an error, never a duplicate, the evidence
        still publishes."""
        from apps.core.services import retention_service

        org, ret, final = _purge_one(test_user, tmp_path, "B5G")
        doc = json.loads(final.read_text(encoding="utf-8"))

        # the first racer: a normal recovery (the emit lands, the
        # sibling reclaims)
        staging1 = _stage_sibling_old(tmp_path, ret.id, doc)
        first = _run("--verify", "--archive-dir", str(tmp_path))
        assert "RECOVERED" in first
        assert not staging1.exists()
        assert len(_recovery_rows(org)) == 1

        # the second racer: the BOTH-CHECKED-FIRST window — the guard
        # is blind to the landed row (the pre-v1.2.101 residual), so
        # the emit fires and the DB's partial unique index decides
        final.unlink()
        staging2 = _stage_sibling_old(tmp_path, ret.id, doc)
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_recovery_row_claimed",
                lambda row_id: False,
            )
            second = _run("--verify", "--archive-dir", str(tmp_path))

        # the resumable arm PUBLISHES (the final was missing — the
        # evidence recovery is real, RECOVERED is the honest verdict);
        # the AUDIT emit is the idempotent half: the DB refused the
        # duplicate and the seam converted the refusal to the no-op
        assert "RECOVERED" in second, (
            "the evidence still publishes (the resumable arm's own "
            "subject is the missing final)"
        )
        assert "could not land" not in second, (
            "the IntegrityError is NEVER the audit-outage error class"
        )
        assert len(_recovery_rows(org)) == 1, (
            "exactly ONE RETENTION_PURGE_RECOVERED row — the DB "
            "layer decides (the register's residual closed)"
        )
        assert final.exists(), "the evidence still publishes"
        assert not staging2.exists()


class TestTheConflictArmsDoctrine:
    """F-2a/F-7: the typed conflict (a squatted final name) is the
    MISMATCHED arm's own shape — the evidence must BE at the final
    name, never a link someone else owns; never the UNKNOWN copy."""

    def test_c1a_a_dangling_symlink_squat_answers_mismatched(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org, ret, final = _purge_one(test_user, tmp_path, "C1A")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        final.symlink_to(tmp_path / "nowhere-at-all")
        assert not final.exists()  # the dangling shape

        out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert "1 mismatched" in out, (
            "the squatted final name is the tamper-shaped MISMATCH "
            "verdict (the P288 a2a docstring's own claim) — the "
            "pre-P290 shape answered the UNKNOWN-copy errors arm"
        )
        assert final.is_symlink(), "the symlink is never touched"
        assert staging.exists(), "the evidence sibling survives"

    def test_c1b_an_eexist_different_content_race_answers_mismatched(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """A concurrent publisher lands DIFFERENT content at the
        final between the walk's exists() check and the link — the
        typed conflict answers mismatched, the sibling survives."""
        from apps.core.services import retention_service

        org, ret, final = _purge_one(test_user, tmp_path, "C1B")
        doc = json.loads(final.read_text(encoding="utf-8"))
        staging = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        real_derive = retention_service._rederive_file_digest
        planted: list[bool] = []

        def derive_that_plants_unequal(
            path: Path, *, strict: bool = False
        ) -> str:
            if path == staging and not planted:
                planted.append(True)
                final.write_text("[1, 2, 3]", encoding="utf-8")
            return real_derive(path, strict=strict)

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                retention_service,
                "_rederive_file_digest",
                derive_that_plants_unequal,
            )
            out = _fail("--verify", "--archive-dir", str(tmp_path))

        assert planted, "the race window was exercised"
        assert "1 mismatched" in out, (
            "the final name occupied by different content is the "
            "mismatch verdict — the link provably did not land, the "
            "emit rolled back; never the UNKNOWN copy"
        )
        assert staging.exists(), "the evidence sibling survives"


class TestThePreflightParityAndMachinery:
    """F-3/F-4/F-5/F-9: the dry run's no-dir disclosure, the shared
    pre-flight (parity by construction), the rung gate's damaged-
    volume discriminator + the malformed-version typed exit, and the
    sid falsy alignment."""

    def test_d1a_the_no_dir_dry_run_discloses_the_commit_refusal(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        org = _make_org("D1A")
        ret = _make_return(org)
        out = _run(
            "--purge", "--return", str(ret.id),
            "--as-user", test_user.email,
        )
        assert "DRY RUN" in out
        assert "will refuse without --archive-dir" in out, (
            "a green no-dir dry run must DISCLOSE that the commit "
            "refuses without --archive-dir — the rehearsal is "
            "faithful only for what the two paths share"
        )
        assert GSTReturn.objects.filter(id=ret.id).exists()

    def test_d1b_the_preview_and_the_commit_agree_on_the_id_refusal(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The validator parity: a well-formed UNKNOWN return id + a
        relative archive dir — the dry run and the commit answer the
        SAME typed refusal (the id/eligibility checks precede the
        path checks in both paths; the pre-P290 commit answered the
        dir refusal first — the classes drifted)."""
        org = _make_org("D1B")
        _ret = _make_return(org)
        unknown_id = str(uuid4())  # parses as a UUID, matches nothing

        dry = _fail(
            "--purge", "--return", unknown_id,
            "--archive-dir", "relative_dir",
            "--as-user", test_user.email,
        )
        commit = _fail(
            "--purge", "--return", unknown_id,
            "--archive-dir", "relative_dir",
            "--as-user", test_user.email, "--commit",
        )

        assert "RETENTION-PURGE-UNKNOWN" in dry
        assert "RETENTION-PURGE-UNKNOWN" in commit, (
            "the commit and the dry run answer the SAME typed "
            "refusal for a shared failure class — the parity the "
            "shared pre-flight helper makes structural"
        )

    def test_d3a_a_damaged_held_volume_is_refused_never_fresh_boot(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The stamper's own discriminator: the core schema PRESENT
        with the ledger dropped is a DAMAGED held volume (the P285
        f3b exhibit) — the gate refuses, never 'fresh-boot'."""
        import importlib.util
        import types

        spec = importlib.util.spec_from_file_location(
            "apply_p288_rung_p290", RUNG_SCRIPT
        )
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        calls: list[str] = []

        def fake_run(cmd: list[str], **kw: Any) -> types.SimpleNamespace:
            sql = cmd[-1]
            calls.append(sql)
            if "schema_rung_history" in sql:
                return types.SimpleNamespace(
                    returncode=1,
                    stdout="",
                    stderr=(
                        'ERROR:  relation "core.schema_rung_history" '
                        "does not exist\n"
                        "SQLSTATE: 42P01"
                    ),
                )
            if "pg_namespace" in sql:
                return types.SimpleNamespace(
                    returncode=0, stdout="1\n", stderr=""
                )
            raise AssertionError(f"unexpected probe: {sql}")

        shared = _load_shared_gate()
        monkeypatch.setattr(
            shared, "subprocess", types.SimpleNamespace(run=fake_run)
        )
        verdict = mod._pre_flight_gate(
            "ledgersg_dev", "/usr/bin/psql", {"PGPASSWORD": "x"}
        )
        assert verdict == "refused", (
            "the core schema present with the ledger dropped is a "
            "DAMAGED held volume — the typed refusal, never the "
            "fresh-boot classification that runs the DDL"
        )
        assert any("pg_namespace" in c for c in calls), (
            "the namespace discriminator probe ran (the stamper's "
            "own convention)"
        )

    def test_d3b_a_malformed_version_row_exits_typed(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A malformed ledger row ('1.2.99-beta') answers the typed
        exit NAMING the row — never a raw ValueError traceback."""
        import importlib.util
        import types

        spec = importlib.util.spec_from_file_location(
            "apply_p288_rung_p290b", RUNG_SCRIPT
        )
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        def fake_run(cmd: list[str], **kw: Any) -> types.SimpleNamespace:
            sql = cmd[-1]
            if "schema_rung_history" in sql:
                return types.SimpleNamespace(
                    returncode=0,
                    stdout="1.2.99-beta\n",
                    stderr="",
                )
            raise AssertionError(f"unexpected probe: {sql}")

        shared = _load_shared_gate()
        monkeypatch.setattr(
            shared, "subprocess", types.SimpleNamespace(run=fake_run)
        )
        with pytest.raises(SystemExit) as excinfo:
            mod._pre_flight_gate(
                "ledgersg_dev", "/usr/bin/psql", {"PGPASSWORD": "x"}
            )
        assert "1.2.99-beta" in str(excinfo.value), (
            "the typed exit NAMES the malformed row — a script "
            "parsing only the exit text sees the offending value"
        )

    def test_d4a_an_int_zero_sid_twin_rechecks_like_the_sweep(
        self, test_user: Any
    ) -> None:
        """F-9: `_decode_lineage_sid` filters FALSY while the
        initial sweep guards `is not None` — an int-0 twin of a
        string-'0' lineage was swept but not re-checked. The
        alignment: one comparison shape, literally everywhere."""
        from datetime import UTC, datetime

        from rest_framework_simplejwt.state import token_backend
        from rest_framework_simplejwt.token_blacklist.models import (
            OutstandingToken,
        )

        from apps.core.services.auth_service import (
            _decode_lineage_sid,
        )

        token = str(token_backend.encode(
            {
                "token_type": "refresh",
                "exp": int(
                    datetime(2030, 1, 1, tzinfo=UTC).timestamp()
                ),
                "jti": uuid4().hex,
                "user_id": str(test_user.id),
                "sid": 0,
            }
        ))
        OutstandingToken.objects.create(
            user=test_user, jti=uuid4().hex, token=token,
            expires_at=datetime(2030, 1, 1, tzinfo=UTC),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )

        assert _decode_lineage_sid(token) == "0", (
            "an int-0 sid is a REAL lineage claim — the re-check "
            "must see what the initial sweep sees (str(0) == '0')"
        )


class TestTheCopyHonestyP290:
    """F-6/F-8: the operator-facing copy tells the truth."""

    def test_c2_the_in_flight_copy_covers_the_unknown_age(self) -> None:
        from pathlib import Path as _Pf

        src = _Pf(COMMAND_FILE).read_text(encoding="utf-8")
        assert "UNREADABLE" in src and "grace window" in src, (
            "the IN-FLIGHT line must not assert 'younger than' for "
            "the unstat-able sibling — the age is UNKNOWN (the "
            "conservative bin), the copy says so"
        )

    def test_c3_the_help_scopes_the_never_deletes_claim(self) -> None:
        from pathlib import Path as _Pf

        src = _Pf(COMMAND_FILE).read_text(encoding="utf-8")
        assert "never deletes evidence" in src, (
            "the help's parenthetical must scope the claim — the "
            "arms DO reclaim staging siblings (redundant hard links) "
            "after their publish is audited"
        )
        assert "reclaimed only after its publish is audited" in src
