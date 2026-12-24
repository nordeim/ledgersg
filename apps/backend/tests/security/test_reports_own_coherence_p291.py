"""P291 Waves A-E — the report's own coherence (the P290 changeset's
standing self-audit finds, validated at HEAD before this file was
written; the plan: docs/REMEDIATION_PLAN_2026-12-22_P291.md §1).

Wave A (G-1, the Medium): the malformed-version typed guard landed
in apply_p288_rung.py only — the SHARED stamper (`_stamp_schema_rung`
._ordered_history_gate, the single writer every apply script imports
+ the standalone re-stamp) still crashes raw `ValueError` on a
malformed ledger row. Both exits also name ONLY the offending rows
(G-7), never the whole-ledger dump.

Wave B (F-1 + F-1a): one report, one verdict — a sibling the report
ALREADY spoke for (in-flight, or an abstaining arm's survivor) is
never re-named "reclaim by hand" by the debris walk in the SAME
report. The boundary race (the manifest arms stat at T1, the walk
re-stats at T2) and the resumable arm's abstention shapes (the
audit-outage errors arm, the anchor-less arm) both answered
contradictory guidance pre-P291.

Wave C (F-3 + G-9): the resumable arm's emit-side ValidationError
(the future-drift shape the AuditEventLog contract excludes today)
answers the ERRORS arm, never a false tamper claim; the logout
fence's falsy gate aligns to `is not None` (the int-0/""-twin
lineage writes its SessionRevoke row — P290/D4's "one comparison
shape" completes at the last falsy seam).

Wave D (G-2): a FAILED namespace probe is reported as a failed
probe (its own refusal copy naming the stderr), never as a verified
DAMAGED held volume — in BOTH the apply gate and the stamper's twin.

Wave E (G-3 + G-4 + G-6 + F-5): the health probe's banner derivation
reads the WHOLE file (the 4096-byte cap goes — the identical
derivation the docstring claims) and answers "unknown" on a
non-UTF-8 file (never an import-time traceback); the copy tails.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import time
import types
from datetime import date
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.core.models import AuditEventLog, Organisation
from apps.core.models.gst_return import GSTReturn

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
STAMPER_SCRIPT = REPO_ROOT + "/scripts/_stamp_schema_rung.py"
HEALTH_SCRIPT = (
    REPO_ROOT + "/apps/backend/tests/check_docker_health.py"
)
COMMAND_FILE = (
    REPO_ROOT
    + "/apps/backend/apps/core/management/commands/"
    + "retention_purge_admin.py"
)


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P291 Reports Own Coherence Org {suffix}",
        legal_name=f"P291 {suffix} Pte Ltd",
        uen=f"202627{suffix}G",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number=f"Q8{suffix}Y",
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


def _stage_sibling_old(
    directory: Path, return_id: Any, digest_doc: dict[str, Any]
) -> Path:
    """A synthetic staging sibling stamped OLD (past the in-flight
    grace) — the crash-observed-after-the-window shape."""
    from apps.core.services.retention_service import (
        _STAGING_IN_FLIGHT_GRACE_SECONDS,
    )

    sibling = directory / f"return_{return_id}.json.{uuid4().hex}.staging"
    sibling.write_text(
        json.dumps(digest_doc, sort_keys=True, separators=(",", ":")),
        encoding="utf-8",
    )
    old = time.time() - _STAGING_IN_FLIGHT_GRACE_SECONDS - 60
    os.utime(sibling, (old, old))
    return sibling


def _load_script(name: str, path: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    # the sys.modules registration the @dataclass machinery needs
    # (check_docker_health.py's module-level dataclasses resolve
    # __module__ through sys.modules — the bare exec_module shape
    # answers NoneType.__dict__)
    import sys
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _psql_fake(
    responses: list[tuple[str, int, str, str]],
) -> Any:
    """A subprocess.run double answering per-SQL: each response is
    (needle, returncode, stdout, stderr) matched by substring on the
    SQL."""
    state = {"n": 0}

    def fake_run(cmd: list[str], **kw: Any) -> types.SimpleNamespace:
        sql = cmd[-1]
        for needle, code, out, err in responses:
            if needle in sql:
                state["n"] += 1
                return types.SimpleNamespace(
                    returncode=code, stdout=out, stderr=err
                )
        raise AssertionError(f"unexpected probe: {sql}")

    return types.SimpleNamespace(run=fake_run)


class TestTheStampersOwnTypedExit:
    """G-1: the shared writer answers the typed refusal the rung gate
    already answers — and both exits name ONLY the offending rows."""

    def test_a1_the_stamper_exits_typed_on_a_malformed_row(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A malformed ledger row ('1.2.99-beta') through the SHARED
        stamper (the single writer every apply script imports) answers
        the typed SystemExit naming the value — never the raw
        ValueError traceback (and a well-formed sibling row is NOT
        named — G-7's per-row precision)."""
        mod = _load_script("stamp_schema_rung_p291a", STAMPER_SCRIPT)
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake([
                ("schema_rung_history", 0, "1.2.98\n1.2.99-beta\n", ""),
            ]),
        )
        with pytest.raises(SystemExit) as excinfo:
            mod._ordered_history_gate(
                "ledgersg_dev", "1.2.100", ["/usr/bin/psql"],
                {"PGPASSWORD": "x"},
            )
        assert "1.2.99-beta" in str(excinfo.value), (
            "the typed exit NAMES the malformed value — a script "
            "parsing only the exit text sees the offending row"
        )
        assert "1.2.98" not in str(excinfo.value), (
            "a well-formed row is NOT named — the exit names the "
            "offending rows, never the whole-ledger dump (G-7)"
        )

    def test_a2_the_apply_gates_exit_names_only_the_offending_rows(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """G-7: apply_p288_rung's malformed-row exit iterates per-row
        — a mixed ledger (one well-formed, one malformed) names the
        malformed value WITHOUT dumping the well-formed sibling."""
        mod = _load_script("apply_p288_rung_p291a", RUNG_SCRIPT)
        shared = _load_shared_gate()
        monkeypatch.setattr(
            shared,
            "subprocess",
            _psql_fake([
                ("schema_rung_history", 0, "1.2.98\n1.2.99-beta\n", ""),
            ]),
        )
        with pytest.raises(SystemExit) as excinfo:
            mod._pre_flight_gate(
                "ledgersg_dev", "/usr/bin/psql", {"PGPASSWORD": "x"}
            )
        assert "1.2.99-beta" in str(excinfo.value)
        assert "1.2.98" not in str(excinfo.value), (
            "the pre-P291 shape dumped {versions!r} — the whole "
            "ledger; the per-row shape names only the offenders"
        )


class TestOneReportOneVerdict:
    """F-1 + F-1a: a file the report already spoke for is never
    re-named 'reclaim by hand' in the SAME report."""

    def test_b1_the_boundary_race_answers_exactly_one_verdict(
        self, test_user: Any, tmp_path: Any,
        monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """F-1: a sibling whose age sits at the grace boundary —
        young at the manifest arm's stat (T1), aged at the debris
        walk's re-stat (T2 = T1 + the walk's own tail) — lands in
        EXACTLY ONE list (in-flight; the earlier verdict wins within
        one report), never both."""
        from apps.core.services.retention_service import (
            _STAGING_IN_FLIGHT_GRACE_SECONDS,
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "B1")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = tmp_path / f"return_{ret.id}.json.{uuid4().hex}.staging"
        sibling.write_text(
            json.dumps(doc, sort_keys=True, separators=(",", ":")),
            encoding="utf-8",
        )
        # the engineered boundary: age at T1 = grace - 120 (young),
        # age at T2 = grace exactly (aged) — the walk's own tail
        t1 = time.time()
        t2 = t1 + 120
        mtime = t2 - _STAGING_IN_FLIGHT_GRACE_SECONDS
        os.utime(sibling, (mtime, mtime))
        calls = {"n": 0}

        def boundary_time() -> float:
            calls["n"] += 1
            return t1 if calls["n"] == 1 else t2

        monkeypatch.setattr(time, "time", boundary_time)
        report = verify_archives(str(tmp_path))

        # the fixture's own honesty: the arm DID take the young branch
        assert str(ret.id) in report["ok"], (
            "the compensating arm answered ok (the final is published "
            "and digest-ok) — the young branch fired at T1"
        )
        assert sibling.name in report["in_flight"], (
            "the arm named the sibling in-flight at T1 — the possibly-"
            "live verdict is the report's own earlier word"
        )
        # the P291 pin: NOT BOTH
        assert sibling.name not in report["debris"], (
            "the same file cannot be 'do NOT reclaim it' (IN-FLIGHT) "
            "and 'reclaim by hand' (DEBRIS) in ONE report — the "
            "earlier verdict wins"
        )

    def test_b2_the_audit_outage_survivor_is_not_debris(
        self, test_user: Any, tmp_path: Any,
        monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """F-1a: the resumable arm's audit-outage abstention (the
        emit re-raised, no publish happened) leaves the sibling
        surviving BY DOCTRINE ('survives for the next --verify') —
        the debris walk must not invite its hand destruction in the
        same report."""
        from apps.core.services import retention_service
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "B2")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()

        def outage(*_a: Any, **_kw: Any) -> None:
            raise RuntimeError("simulated audit-writer outage")

        monkeypatch.setattr(
            retention_service, "_emit_recovery_row", outage
        )
        report = verify_archives(str(tmp_path))

        assert len(report["errors"]) == 1, (
            "the row landed in the errors arm — the audit-outage "
            "abstention (no publish happened)"
        )
        assert sibling.exists(), "the abstention never touched it"
        assert sibling.name not in report["debris"], (
            "the row's ONLY evidence (the final is missing) is spoken "
            "for by the errors arm — 'reclaim by hand' in the same "
            "report contradicts 'survives for the next --verify'"
        )

    def test_b3_the_anchor_less_survivor_is_not_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """F-1a's twin: the anchor-less abstention (the manifest row
        carries no org anchor — the recovery row can never land)
        keeps the sibling as the operator's hand-reconciliation
        marker — never debris."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "B3")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        stripped = dict(row.new_data or {})
        stripped.pop("org_id", None)
        row.new_data = stripped
        row.save(update_fields=["new_data"])

        report = verify_archives(str(tmp_path))

        assert len(report["errors"]) == 1, (
            "the anchor-less shape lands in the errors arm"
        )
        assert sibling.name not in report["debris"], (
            "the anchor-less marker survives BY DOCTRINE — the debris "
            "walk defers to the arm that spoke for it"
        )

    def test_b4_a_genuinely_unattributed_sibling_is_still_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The control: an aged staging file NO manifest row spoke for
        (a uuid no row references) is STILL named debris — the debris
        walk's own job is the unattributed class."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        _org, _ret, final = _purge_one(test_user, tmp_path, "B4")
        doc = json.loads(final.read_text(encoding="utf-8"))
        orphan_id = uuid4()
        sibling = _stage_sibling_old(tmp_path, orphan_id, doc)

        report = verify_archives(str(tmp_path))

        assert sibling.name in report["debris"], (
            "the unattributed aged staging file keeps its debris "
            "verdict — the walk's own job (the P291 fix only defers "
            "to the report's own EARLIER words)"
        )


class TestTheEmitSideDoctrineGuard:
    """F-3 + G-9: an audit outage is never a tamper claim; the logout
    fence's comparison shape completes the D4 alignment."""

    def test_c1_an_emit_side_validation_error_answers_errors(
        self, test_user: Any, tmp_path: Any,
        monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """F-3: a ValidationError raised by the EMIT block (the
        future-drift shape the AuditEventLog contract excludes today)
        is an audit outage — the errors arm's no-publish copy, never
        the mismatched arm's false tamper claim."""
        from apps.core.services import retention_service
        from apps.core.services.retention_service import (
            verify_archives,
        )
        from common.exceptions import ValidationError

        org, ret, final = _purge_one(test_user, tmp_path, "C1")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()

        def drifted_emit(*_a: Any, **_kw: Any) -> None:
            raise ValidationError("SIMULATED EMIT-SIDE DRIFT")

        monkeypatch.setattr(
            retention_service, "_emit_recovery_row", drifted_emit
        )
        report = verify_archives(str(tmp_path))

        assert report["mismatched"] == [], (
            "an emit-side failure is NOT a tamper claim — the "
            "mismatched vocabulary is reserved for the publish's own "
            "conflicts (our link provably did not land)"
        )
        assert len(report["errors"]) == 1, (
            "the audit outage answers the errors arm — the row could "
            "not be audited, no publish happened"
        )
        assert not final.exists(), "nothing was published"
        assert sibling.exists(), "the sibling survives for the re-run"

    def test_c2_a_publish_conflict_still_answers_mismatched(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The control (the a2a doctrine unchanged): a dangling
        symlink squatting the final name is the publish's OWN typed
        conflict — our link provably did not land — the per-row
        MISMATCHED verdict stands."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "C2")
        doc = json.loads(final.read_text(encoding="utf-8"))
        _sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        os.symlink("/nonexistent/squat-target", final)

        report = verify_archives(str(tmp_path))

        assert len(report["mismatched"]) == 1, (
            "the squatted final name is the doctrinal MISMATCHED "
            "shape — the evidence must BE at the final name (the "
            "C1 guard must not soften the publish-conflict verdict)"
        )

    def test_c3_a_zero_sid_logout_writes_its_fence_row(
        self, test_user: Any
    ) -> None:
        """G-9: a presented refresh token with sid=0 (an int-0 twin
        of the string-'0' lineage) writes its SessionRevoke fence row
        at logout — one comparison shape, literally everywhere."""
        from datetime import UTC, datetime

        from rest_framework_simplejwt.state import token_backend
        from rest_framework_simplejwt.token_blacklist.models import (
            OutstandingToken,
        )

        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import logout_user

        jti = uuid4().hex
        token = str(token_backend.encode(
            {
                "token_type": "refresh",
                "exp": int(
                    datetime(2030, 1, 1, tzinfo=UTC).timestamp()
                ),
                "jti": jti,
                "user_id": str(test_user.id),
                "sid": 0,
            }
        ))
        OutstandingToken.objects.create(
            user=test_user, jti=jti, token=token,
            expires_at=datetime(2030, 1, 1, tzinfo=UTC),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )

        logout_user(token)

        assert SessionRevoke.objects.filter(
            user=test_user, sid="0"
        ).exists(), (
            "the int-0 sid is a REAL lineage claim — the logout "
            "fence writes its row like every other presented lineage "
            "(the falsy gate silently skipped it pre-P291)"
        )


class TestTheProbeFailureHonesty:
    """G-2: a failed namespace probe is a failed probe — never
    reported as a verified damaged volume (both gates)."""

    def test_d1_the_apply_gate_names_a_failed_probe(
        self, monkeypatch: pytest.MonkeyPatch, capsys: Any
    ) -> None:
        """The apply gate: the namespace probe itself FAILS
        (returncode 1, 'connection refused') — the refusal copy names
        the probe failure, never the DAMAGED-held-volume diagnosis
        the probe never ran to make."""
        mod = _load_script("apply_p288_rung_p291d", RUNG_SCRIPT)
        shared = _load_shared_gate()
        monkeypatch.setattr(
            shared,
            "subprocess",
            _psql_fake([
                (
                    "schema_rung_history", 1, "",
                    'ERROR:  relation "core.schema_rung_history" '
                    "does not exist\nSQLSTATE: 42P01",
                ),
                (
                    "pg_namespace", 1, "",
                    "psql: error: connection refused",
                ),
            ]),
        )
        verdict = mod._pre_flight_gate(
            "ledgersg_dev", "/usr/bin/psql", {"PGPASSWORD": "x"}
        )
        out = capsys.readouterr().out
        assert verdict == "refused", "a failed probe still refuses"
        assert "connection refused" in out, (
            "the copy names the probe's own failure — the operator "
            "sees the real cause"
        )
        assert "damaged" not in out.lower(), (
            "a probe FAILURE is never a verified damaged-volume "
            "diagnosis — the copy must not assert what the probe "
            "never established"
        )

    def test_d2_the_apply_gate_keeps_the_damaged_volume_copy(
        self, monkeypatch: pytest.MonkeyPatch, capsys: Any
    ) -> None:
        """The control: the probe RUNS and answers count 1 — the
        DAMAGED-held-volume diagnosis (the P285 f3b exhibit) is the
        honest copy."""
        mod = _load_script("apply_p288_rung_p291e", RUNG_SCRIPT)
        shared = _load_shared_gate()
        monkeypatch.setattr(
            shared,
            "subprocess",
            _psql_fake([
                (
                    "schema_rung_history", 1, "",
                    'ERROR:  relation "core.schema_rung_history" '
                    "does not exist\nSQLSTATE: 42P01",
                ),
                ("pg_namespace", 0, "1\n", ""),
            ]),
        )
        verdict = mod._pre_flight_gate(
            "ledgersg_dev", "/usr/bin/psql", {"PGPASSWORD": "x"}
        )
        out = capsys.readouterr().out
        assert verdict == "refused"
        assert "DAMAGED" in out, (
            "the probe that RAN and answered 1 — the damaged-volume "
            "diagnosis stands (the P290/D3 discriminator unchanged)"
        )

    def test_d3_the_stamper_names_a_failed_probe(
        self, monkeypatch: pytest.MonkeyPatch, capsys: Any
    ) -> None:
        """The stamper's twin: the same split — a failed probe names
        its own failure, never the damaged-volume copy."""
        mod = _load_script("stamp_schema_rung_p291f", STAMPER_SCRIPT)
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake([
                (
                    "schema_rung_history", 1, "",
                    'ERROR:  relation "core.schema_rung_history" '
                    "does not exist\nSQLSTATE: 42P01",
                ),
                (
                    "pg_namespace", 1, "",
                    "psql: error: connection refused",
                ),
            ]),
        )
        verdict = mod._ordered_history_gate(
            "ledgersg_dev", "1.2.100", ["/usr/bin/psql"],
            {"PGPASSWORD": "x"},
        )
        out = capsys.readouterr().out
        assert verdict == "refused", "a failed probe still refuses"
        assert "connection refused" in out
        assert "damaged" not in out.lower()

    def test_d4_the_stamper_keeps_the_damaged_volume_copy(
        self, monkeypatch: pytest.MonkeyPatch, capsys: Any
    ) -> None:
        """The stamper's control: the count-1 probe keeps the
        damaged-volume copy."""
        mod = _load_script("stamp_schema_rung_p291g", STAMPER_SCRIPT)
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake([
                (
                    "schema_rung_history", 1, "",
                    'ERROR:  relation "core.schema_rung_history" '
                    "does not exist\nSQLSTATE: 42P01",
                ),
                ("pg_namespace", 0, "1\n", ""),
            ]),
        )
        verdict = mod._ordered_history_gate(
            "ledgersg_dev", "1.2.100", ["/usr/bin/psql"],
            {"PGPASSWORD": "x"},
        )
        out = capsys.readouterr().out
        assert verdict == "refused"
        assert "damaged" in out.lower(), (
            "the probe that RAN and answered 1 — the damaged-volume "
            "diagnosis stands (the P286/C1 discriminator unchanged)"
        )


class TestTheHealthProbesOwnParity:
    """G-3 + G-4: the banner derivation reads the WHOLE file and
    answers 'unknown' on a non-UTF-8 file — never an import-time
    traceback (the fail-closed the docstring always claimed)."""

    def test_e1_a_non_utf8_schema_answers_unknown(
        self, tmp_path: Any
    ) -> None:
        mod = _load_script("check_docker_health_p291a", HEALTH_SCRIPT)
        bogus = tmp_path / "schema_nonutf8.sql"
        bogus.write_bytes(
            b"\xff\xfe not utf8 \x00 - the banner cannot be read: "
            b"Version: 9.9.9"
        )
        assert mod._schema_banner_version(path=str(bogus)) == "unknown", (
            "a non-UTF-8 schema file answers the documented 'unknown' "
            "fallback — the pre-P291 shape raised UnicodeDecodeError "
            "at import time (fail-closed with an unhandled traceback)"
        )

    def test_e2_a_banner_past_4096_bytes_is_still_derived(
        self, tmp_path: Any
    ) -> None:
        mod = _load_script("check_docker_health_p291b", HEALTH_SCRIPT)
        long_header = tmp_path / "schema_longheader.sql"
        padding = "-- " + "x" * 79 + "\n"
        long_header.write_text(
            padding * 70 + "Version: 9.9.9\n",
            encoding="utf-8",
        )
        assert len(long_header.read_text(encoding="utf-8")) > 4096
        assert mod._schema_banner_version(
            path=str(long_header)
        ) == "9.9.9", (
            "the derivation reads the WHOLE file (the stamper's own "
            "shape) — the pre-P291 4096-byte cap answered 'unknown' "
            "for a header the initdb grep still found"
        )

    def test_e3_the_real_schema_banner_still_derives(self) -> None:
        """The default-path control: the committed schema file's
        banner derives exactly as the initdb chain does."""
        mod = _load_script("check_docker_health_p291c", HEALTH_SCRIPT)
        value = mod._schema_banner_version()
        assert value != "unknown", (
            "the committed schema's banner derives on the default "
            "path — the P263 probe stays armed (the regression "
            "guard for the path-parameter seam)"
        )
        assert all(part.isdigit() for part in value.split(".")), (
            "the triplet shape holds (digits and dots only)"
        )


class TestTheCopyHonestyP291:
    """G-6 + F-5: the operator-facing copy tells the truth."""

    def test_e4_the_unknown_path_copy_names_the_real_cause(self) -> None:
        src = Path(HEALTH_SCRIPT).read_text(encoding="utf-8")
        assert "unparseable" in src, (
            "the banner-unparseable failure names the real cause — "
            "never the 'stale volume' misattribution (G-6)"
        )

    def test_e5_the_dry_run_notice_names_the_layer_it_hits(
        self, test_user: Any
    ) -> None:
        """F-5: the dry-run NOTICE names the layer the operator
        actually hits first — the COMMAND's own --archive-dir gate
        (the service's RETENTION-PURGE-ARCHIVE is the layer beneath,
        unreachable via the command when the gate fires first)."""
        org = _make_org("E5")
        ret = _make_return(org)

        out = _run(
            "--purge", "--return", str(ret.id),
            "--as-user", test_user.email,
        )

        assert "the command's own --archive-dir gate" in out, (
            "the NOTICE names the layer the operator actually hits "
            "first — the command's own gate; the service's "
            "RETENTION-PURGE-ARCHIVE is the layer beneath (the "
            "pre-P291 copy named the service's code the command's "
            "own earlier gate makes unreachable)"
        )
        assert "RETENTION-PURGE-ARCHIVE" in out, (
            "the layer-beneath disclosure stays — the defense-in-"
            "depth layer is still named, just no longer mistaken "
            "for the first refusal"
        )
