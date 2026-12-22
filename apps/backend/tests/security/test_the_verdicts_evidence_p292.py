"""P292: the verdict's own evidence — the survivor's name + the
fence's read-side parity.

The plan: docs/REMEDIATION_PLAN_2026-12-22_P292.md. The input: the
standing self-audit mandate re-run over the P291 changeset (commit
``eabb24f3`` — the report's own coherence wave), audited twice (a
fresh-eyes subagent pass + a personal source verification of every
Medium/Low, all confirmed at source line by line; the headline
family empirically reproduced against the real verify walk).

The families:
- Wave A — the arms whose verdict leaves the row's evidence ONLY in
  the staging sibling now SPEAK for that sibling (the ok-path's
  three sub-arms + the publish-conflict path), and the report NAMES
  the survivor (the new ``survivors`` key) instead of leaving the
  abstention shapes' survivors invisible.
- Wave B — the health probe's unparseable-banner diagnosis becomes
  REAL (the P291 branch compared a count probe's digit output
  against the literal 'unknown' — dead code).
- Wave C — the stamper's operator-supplied ``--rung-version`` (and
  the header read's bare assert) answers the typed refusal the
  ledger-row guard already answers.
- Wave D — the fence's read-side parity: the rotation's fence READ,
  the successor's sid propagation, the replay sweep's fence WRITE,
  and the sessions console's lineage marker align to ``is not None``
  — the P291/C2 fence rows stop being dead on arrival for the falsy
  twins they were written for.
- Wave E — the apply-gate's probe-failure copy names the DDL apply
  (the stamper keeps 'the stamp').
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import time
import types
from datetime import UTC, date, datetime
from typing import TYPE_CHECKING, Any, cast
from uuid import uuid4

import pytest
from django.core.management import call_command

from apps.core.models import Organisation
from apps.core.models.gst_return import GSTReturn

if TYPE_CHECKING:
    from pathlib import Path

    from rest_framework_simplejwt.tokens import Token

pytestmark = pytest.mark.django_db

REPO_ROOT = __file__.rsplit("/apps/backend/tests/", 1)[0]
RUNG_SCRIPT = REPO_ROOT + "/scripts/apply_p288_rung.py"
STAMPER_SCRIPT = REPO_ROOT + "/scripts/_stamp_schema_rung.py"
HEALTH_SCRIPT = (
    REPO_ROOT
    + "/apps/backend/tests/check_docker_health.py"
)


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P292 Verdicts Evidence Org {suffix}",
        legal_name=f"P292 {suffix} Pte Ltd",
        uen=f"202628{suffix}G",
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


class TestTheVerdictsOwnEvidence:
    """M-A: every arm whose verdict leaves the row's evidence in the
    staging sibling speaks for it — and the report names the
    survivor (never a debris invitation for the evidence copy)."""

    def test_a1_the_squat_shapes_sibling_is_not_debris_and_is_named(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The publish-conflict path (the P291 c2 fixture — a
        dangling symlink squatting the final name): the sibling is
        the row's ONLY recoverable evidence; the report keeps the
        MISMATCHED verdict on the target AND names the sibling a
        survivor — never 'reclaim by hand' debris."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A1")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        os.symlink("/nonexistent/squat-target", final)

        report = verify_archives(str(tmp_path))

        assert len(report["mismatched"]) == 1, (
            "the squatted final name keeps its doctrinal MISMATCHED "
            "verdict — the evidence must BE at the final name"
        )
        assert sibling.name not in report["debris"], (
            "the sibling is the row's ONLY evidence copy — a debris "
            "line in the same report invites its hand destruction "
            "while the mismatched verdict's own remedy (re-run "
            "--verify after clearing the squat) needs it alive"
        )
        assert sibling.name in report.get("survivors", []), (
            "the survivor is NAMED — the operator sees which file "
            "the verdict kept as the row's evidence"
        )

    def test_a2_the_digest_mismatch_finals_sibling_is_not_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The ok-path's digest-mismatch sub-arm: the final exists
        with WRONG content (tampered or a foreign file) while a
        digest-good sibling survives — the sibling is spoken for and
        named, never debris."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A2")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.write_text(
            json.dumps({"tampered": True}, sort_keys=True),
            encoding="utf-8",
        )

        report = verify_archives(str(tmp_path))

        assert len(report["mismatched"]) == 1, (
            "the wrong-content final keeps its MISMATCHED verdict"
        )
        assert sibling.name not in report["debris"], (
            "the digest-good sibling is the row's evidence copy — "
            "the mismatched verdict's remedy (restore the final from "
            "the evidence) dies if the sibling is reclaimed by hand"
        )
        assert sibling.name in report.get("survivors", [])

    def test_a3_the_symlinked_finals_sibling_is_not_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The ok-path's symlink sub-arm (a digest-equal link is
        still a squattable directory entry — the P289/A1 doctrine):
        the digest-good sibling survives unlinked; it is spoken for
        and named."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A3")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        os.symlink(sibling, final)

        report = verify_archives(str(tmp_path))

        assert len(report["mismatched"]) == 1, (
            "the symlinked final keeps its MISMATCHED verdict — the "
            "evidence must BE at the final name, never merely "
            "reachable through a link someone else owns"
        )
        assert sibling.name not in report["debris"]
        assert sibling.name in report.get("survivors", [])

    def test_a4_the_unreadable_finals_sibling_is_not_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The ok-path's unreadable sub-arm (an OSError read failure
        is the errors arm — never a tamper claim): the digest-good
        sibling is spoken for and named."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A4")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.chmod(0o000)

        try:
            report = verify_archives(str(tmp_path))
        finally:
            final.chmod(0o644)

        assert len(report["errors"]) == 1, (
            "the unreadable final lands in the errors arm — never a "
            "tamper claim without a read"
        )
        assert sibling.name not in report["debris"], (
            "the sibling is the row's only readable evidence copy — "
            "not debris in the same report"
        )
        assert sibling.name in report.get("survivors", [])

    def test_a5_the_outage_survivor_is_named(
        self, test_user: Any, tmp_path: Any,
        monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """L-C: the resumable arm's audit-outage abstention promises
        'survives for the next --verify' — the report now NAMES that
        survivor (pre-P292 it appeared in no report arm at all)."""
        from apps.core.services import retention_service
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A5")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()

        def outage(*_a: Any, **_kw: Any) -> None:
            raise RuntimeError("simulated audit-writer outage")

        monkeypatch.setattr(
            retention_service, "_emit_recovery_row", outage
        )
        report = verify_archives(str(tmp_path))

        assert len(report["errors"]) == 1
        assert sibling.name in report.get("survivors", []), (
            "the abstention's survivor is visible — the operator "
            "does not have to infer the file exists and find it by "
            "listing the directory"
        )

    def test_a6_the_anchor_less_survivor_is_named(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """L-C: the anchor-less abstention's survivor (the row's
        ONLY evidence with the final missing) is named in the
        report."""
        from apps.core.models import AuditEventLog
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A6")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        # strip the org anchor from the row's payload — the
        # anchor-less abstention shape (the b3 fixture convention)
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        stripped = dict(row.new_data or {})
        stripped.pop("org_id", None)
        row.new_data = stripped
        row.save(update_fields=["new_data"])

        report = verify_archives(str(tmp_path))

        assert sibling.name in report.get("survivors", [])
        assert sibling.name not in report["debris"]

    def test_a7_the_unattributed_sibling_is_still_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The control (the b4 doctrine): a genuinely unattributed
        aged staging file (a uuid no row references) KEEPS its
        debris verdict — the walk's own job."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A7")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(
            tmp_path, uuid4(), doc  # a uuid no row references
        )

        report = verify_archives(str(tmp_path))

        assert sibling.name in report["debris"], (
            "the unattributed aged staging file keeps its debris "
            "verdict — the survivor doctrine never shields a file "
            "no verdict spoke for"
        )
        assert sibling.name not in report.get("survivors", [])

    def test_a8_the_compensating_anchor_less_survivor_is_named(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """Info-2: the COMPENSATING arm's anchor-less abstention (a
        digest-ok final whose recovery row carries no org anchor)
        keeps its survivor out of debris AND names it (pre-P292 the
        site was verified only by reading)."""
        from apps.core.models import AuditEventLog
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A8")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        # the final stays (digest-ok) — the compensating arm's shape;
        # strip the org anchor to force the abstention
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        stripped = dict(row.new_data or {})
        stripped.pop("org_id", None)
        row.new_data = stripped
        row.save(update_fields=["new_data"])

        report = verify_archives(str(tmp_path))

        assert sibling.name not in report["debris"], (
            "the compensating anchor-less abstention's survivor is "
            "spoken for (the site existed pre-P292 untested)"
        )
        assert sibling.name in report.get("survivors", [])

    def test_a9_the_publish_oserror_survivor_is_named(
        self, test_user: Any, tmp_path: Any,
        monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Info-2: the publish-OSError arm (the link may have landed
        un-audited — the sibling survives for the next --verify)
        keeps its survivor out of debris AND names it."""
        from apps.core.services import retention_service
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "A9")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()

        def oops(*_a: Any, **_kw: Any) -> None:
            raise OSError("simulated link failure")

        monkeypatch.setattr(
            retention_service, "_publish_archive", oops
        )
        report = verify_archives(str(tmp_path))

        assert len(report["errors"]) == 1
        assert sibling.name not in report["debris"]
        assert sibling.name in report.get("survivors", [])


class TestTheHealthProbesHonestDiagnosis:
    """M-B: the unparseable-banner diagnosis fires for the banner-
    derived probe's failure — never a 'stale volume' misattribution
    on a host-side schema-file problem."""

    def _fake_client(self, failing_needle: str) -> Any:
        """A docker client double: every probe answers its expected
        count EXCEPT the SQL matching the needle, which answers '0'
        (the count-mismatch failure shape)."""
        container = types.SimpleNamespace(
            exec_run=lambda cmd, needle=failing_needle: (
                (0, b"0\n")
                if needle in cmd[-1]
                else (0, b"1\n")
            )
        )
        return types.SimpleNamespace(
            containers=types.SimpleNamespace(
                get=lambda name: container
            )
        )

    def test_b1_the_unparseable_banner_names_the_real_cause(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The banner-derived probe (P263) fails with a count '0'
        while the banner derivation answers 'unknown' — the detail
        names the unparseable schema file, never 'a stale volume'
        (pre-P292 the branch compared the count output against the
        literal 'unknown' — dead code)."""
        mod = _load_script("check_docker_health_p292a", HEALTH_SCRIPT)
        monkeypatch.setattr(
            mod, "_schema_banner_version",
            lambda *a: "unknown",
        )
        # the P263 banner-derived probe's own SQL shape
        client = self._fake_client("applied_by <> 'fresh-boot'")
        result = mod._p243_rung_probes(client)
        assert not result.ok
        assert "unparseable" in result.detail.lower(), (
            "the banner-derived probe's failure names the real "
            "cause — the schema file's banner, not the volume"
        )
        assert "stale volume" not in result.detail.lower()

    def test_b2_the_healthy_banner_keeps_the_stale_volume_copy(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The control: a count mismatch with a HEALTHY banner
        derivation keeps the stale-volume copy (the volume is what
        is wrong, not the schema file)."""
        mod = _load_script("check_docker_health_p292b", HEALTH_SCRIPT)
        monkeypatch.setattr(
            mod, "_schema_banner_version",
            lambda *a: "1.2.99",
        )
        client = self._fake_client("applied_by <> 'fresh-boot'")
        result = mod._p243_rung_probes(client)
        assert not result.ok
        assert "stale volume" in result.detail.lower(), (
            "a count mismatch with a derivable banner is the "
            "volume's own problem — the existing copy stands"
        )


class TestTheStampersOwnArgvSeam:
    """L-A: the operator-supplied version answers the typed refusal
    — never a raw ValueError/AssertionError traceback on a statutory
    record."""

    def test_c1_a_malformed_rung_version_answers_the_typed_exit(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """--rung-version v1.2.100 (the operator-supplied shape)
        answers SystemExit naming the value — pre-P292 the
        EARLIER/equality checks crashed int('v1') raw."""
        mod = _load_script("stamp_schema_rung_p292a", STAMPER_SCRIPT)
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake([
                ("schema_rung_history", 0, "1.2.98\n1.2.99\n", ""),
            ]),
        )
        with pytest.raises(SystemExit) as excinfo:
            mod._ordered_history_gate(
                "ledgersg_dev", "v1.2.100", ["/usr/bin/psql"],
                {"PGPASSWORD": "x"},
            )
        assert "v1.2.100" in str(excinfo.value), (
            "the typed exit NAMES the operator-supplied value"
        )

    def test_c2_an_unparseable_header_answers_the_typed_exit(
        self, tmp_path: Any, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """A schema file whose VERSION header is unparseable answers
        the typed SystemExit — pre-P292 a bare assert (a
        developer-shaped traceback on an operator-facing script)."""
        mod = _load_script("stamp_schema_rung_p292b", STAMPER_SCRIPT)
        bogus = tmp_path / "schema_noheader.sql"
        bogus.write_text("-- no version banner here\n", encoding="utf-8")
        monkeypatch.setattr(mod, "SCHEMA", bogus)
        with pytest.raises(SystemExit) as excinfo:
            mod._header_version()
        assert "unparseable" in str(excinfo.value).lower()

    def test_c3_a_well_formed_earlier_version_still_refuses(
        self, monkeypatch: pytest.MonkeyPatch, capsys: Any
    ) -> None:
        """The control: a well-formed --rung-version 1.2.98 against
        the v1.2.99 ledger keeps the ordered-history refusal (the
        EARLIER doctrine unchanged)."""
        mod = _load_script("stamp_schema_rung_p292c", STAMPER_SCRIPT)
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake([
                ("schema_rung_history", 0, "1.2.98\n1.2.99\n", ""),
            ]),
        )
        verdict = mod._ordered_history_gate(
            "ledgersg_dev", "1.2.98", ["/usr/bin/psql"],
            {"PGPASSWORD": "x"},
        )
        assert verdict == "refused-earlier"
        assert "EARLIER" in capsys.readouterr().out


class TestTheFencesReadSideParity:
    """L-B: the P291/C2 fence rows become READABLE — the rotation's
    fence read, the successor's sid propagation, the replay sweep's
    fence write, and the console's lineage marker align to
    ``is not None``."""

    def _mint_with_sid(
        self, test_user: Any, sid: Any
    ) -> str:
        from rest_framework_simplejwt.state import token_backend
        from rest_framework_simplejwt.token_blacklist.models import (
            OutstandingToken,
        )

        jti = uuid4().hex
        token = str(token_backend.encode({
            "token_type": "refresh",
            "exp": int(
                datetime(2030, 1, 1, tzinfo=UTC).timestamp()
            ),
            "iat": int(datetime(2026, 1, 1, tzinfo=UTC).timestamp()),
            "jti": jti,
            "user_id": str(test_user.id),
            "sid": sid,
        }))
        OutstandingToken.objects.create(
            user=test_user, jti=jti, token=token,
            expires_at=datetime(2030, 1, 1, tzinfo=UTC),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )
        return token

    def test_d1_the_rotation_reads_the_zero_sid_fence(
        self, test_user: Any
    ) -> None:
        """A refresh token minted with sid=0 (the int twin) whose
        fence row exists: the rotation REFUSES (refresh_revoked) —
        pre-P292 the fence read gated on falsy and the resurrection
        check skipped (the P291/C2 fence row was dead on arrival)."""
        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import (
            refresh_access_token,
        )
        from common.exceptions import ValidationError

        token = self._mint_with_sid(test_user, 0)
        SessionRevoke.objects.create(
            user=test_user, sid="0",
        )
        with pytest.raises(ValidationError) as excinfo:
            refresh_access_token(token)
        assert getattr(excinfo.value, "code", "") == "refresh_revoked", (
            "the fence row the logout wrote for the int-0 lineage "
            "is READ at rotation — the resurrection check no longer "
            "skips falsy sids"
        )

    def test_d2_the_sweep_writes_the_zero_sid_fence(
        self, test_user: Any
    ) -> None:
        """The replay sweep with a sid=0 payload writes its fence
        row — pre-P292 it returned 0 at the falsy gate."""
        from apps.core.services.auth_service import (
            _revoke_replayed_lineage,
        )

        token = self._mint_with_sid(test_user, 0)
        assert _revoke_replayed_lineage(token) == 1, (
            "the sweep's fence write aligns with the logout writer "
            "— the int-0 twin writes its row (one comparison shape, "
            "literally everywhere)"
        )

    def test_d3_the_console_marks_the_zero_sid_lineage(
        self, test_user: Any
    ) -> None:
        """The sessions console shows lineage_revoked for a sid=0
        session whose fence row exists — pre-P292 the marker gated
        on falsy and answered False."""
        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import list_sessions

        # the OutstandingToken row the console iterates (the minted
        # token itself is never presented — only its row is listed)
        self._mint_with_sid(test_user, 0)
        SessionRevoke.objects.create(user=test_user, sid="0")
        sessions = list_sessions(test_user)
        mine = [s for s in sessions if s["sid"] == 0]
        assert len(mine) == 1
        assert mine[0]["lineage_revoked"] is True, (
            "the console's lineage marker reads the fence row for "
            "the falsy twin — the operator sees the revoked lineage"
        )

    def test_d4_a_missing_sid_keeps_the_stock_semantics(
        self, test_user: Any
    ) -> None:
        """The control: a token with NO sid claim (the key absent)
        keeps the stock rotation semantics — no fence read, no
        propagation (the pre-rung shape unchanged)."""
        from rest_framework_simplejwt.state import token_backend

        from apps.core.services.auth_service import (
            refresh_access_token,
        )

        minted = self._mint_with_sid(test_user, None)
        # None encodes as a JSON null claim — strip it entirely and
        # re-sign (the jti/exp/iat stay; the OutstandingToken row
        # matches by jti). The RE-SIGNED no-sid token is the
        # presented artifact (the key-absent shape).
        # the P165 cast convention (auth_service's own): the runtime
        # decode() takes the encoded str; the annotation says Token
        payload = token_backend.decode(
            cast("Token", minted), verify=False
        )
        payload.pop("sid", None)
        token = str(token_backend.encode(payload))
        result = refresh_access_token(token)
        assert "access" in result, (
            "a token with no sid claim rotates with the stock "
            "semantics — the alignment only changes PRESENTED falsy "
            "sids, never the missing-sid shape"
        )
