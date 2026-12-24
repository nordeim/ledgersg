"""P293 — the seam's own completeness: the argv's dangling flag, the
canonical triplet, the fence's own evidence, the survivor's full
name, the probe's own honesty, the copy's own pin.

The plan: ``docs/REMEDIATION_PLAN_2026-12-22_P293.md``. The input:
the standing self-audit mandate re-run over the P292 changeset
(commit ``84fdac8a``), audited twice (a fresh-eyes subagent pass per
family + a personal source verification of every Medium/Low — the
headline finds empirically reproduced before planning).

The waves:

- **Wave A — the argv seam's own completeness (M-A + L-A)**: the
  dangling ``--rung-version`` / ``--applied-by`` (a flag with no
  value) answered a RAW IndexError traceback on a statutory record
  — the exact untyped-traceback class the P292/C comment claimed
  closed ("the argv/header read needs no guard of its own" — true
  for malformed VALUES, false for a truncated command line). And
  the guard's "expected the N.N.N triplet" message was never
  ENFORCED: ``1.2``, ``1.2.99.1`` (which compares GREATER than the
  current rung and can be stamped), ``-1.2.99``, ``' 1. 2. 99'``,
  ``1_0.2.99``, ``+1.2.99``, ``١.٢.٩٩``, ``1.02.99`` all passed the
  int-parse-only guard.
- **Wave B — the fence family's own evidence + hardening (M-B +
  M-C + L-E + L-F)**: the sweep's fence-write test never asserted
  the fence ROW (only the blacklist count); the successor-
  propagation seam ("a presented lineage stays presented") had zero
  positive coverage; the falsy/over-long claim shapes (user_id
  ""/0, sid > VARCHAR(64)) reached the DB and answered unhandled
  500s — the typed-skip hardening closes the crash class without
  weakening any lawful write; and the int-sid successor's
  resource-layer fate (the access layer's isinstance fail-closed)
  is DECLARED and pinned rather than silently tightened.
- **Wave C — the survivor's own name (L-C + L-D + L-I)**: the
  survivor was named as a BARE BASENAME while every other arm
  prints full paths (a multi-volume archive forces the operator to
  guess the volume); a digest-good TWIN sibling of a named survivor
  (a retry's byte-identical leftover) landed in ``debris`` in the
  same report; and two of the four promised Info-2 pins (the
  compensating emit-outage survivor, the broad-except reached_link
  survivor) plus the dedupe and the command's SURVIVOR line were
  never tested.
- **Wave D — the probe's own honesty (L-G + L-H)**: the identity
  comparison ``sql is P263_APPLY_PATH_STAMP_SQL`` degrades silently
  under refactor; and a FAILED probe (code != 0) was reported as
  "a stale volume" — the P291 G-2 doctrine ("a failed probe is
  never permission to classify") never extended to the health
  probe family.
- **Wave E — the copy's own pin (L-B)**: the apply gate's
  "the DDL apply is refused" copy (P292/E1) shipped unpinned — the
  plan's promised e1 test never existed.
"""

from __future__ import annotations

import importlib.util
import io
import json
import os
import subprocess
import sys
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
    REPO_ROOT
    + "/apps/backend/tests/check_docker_health.py"
)


def _make_org(suffix: str) -> Organisation:
    return Organisation.objects.create(
        name=f"P293 Seams Completeness Org {suffix}",
        legal_name=f"P293 {suffix} Pte Ltd",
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
    import sys as _sys
    _sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _psql_fake(
    responses: list[tuple[str, int, str, str]],
) -> Any:
    """A subprocess.run double answering per-SQL: each response is
    (needle, returncode, stdout, stderr) matched by substring on the
    LAST command argument (the SQL)."""
    def _run_double(cmd: Any, *a: Any, **kw: Any) -> Any:
        sql = cmd[-1]
        for needle, rc, out, err in responses:
            if needle in sql:
                return types.SimpleNamespace(
                    returncode=rc, stdout=out, stderr=err
                )
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    return types.SimpleNamespace(run=_run_double)


def _mint_refresh(
    test_user: Any, *, sid: Any, user_id: Any = None
) -> str:
    """A signature-valid refresh token carrying an explicit sid and
    user_id claim pair (the falsy-twin / hardening shapes the
    platform's own mint never produces)."""
    from rest_framework_simplejwt.state import token_backend
    from rest_framework_simplejwt.token_blacklist.models import (
        OutstandingToken,
    )

    jti = uuid4().hex
    token = str(token_backend.encode({
        "token_type": "refresh",
        "exp": int(datetime(2030, 1, 1, tzinfo=UTC).timestamp()),
        "iat": int(datetime(2026, 1, 1, tzinfo=UTC).timestamp()),
        "jti": jti,
        "sid": sid,
        "user_id": (
            str(test_user.id) if user_id is None else user_id
        ),
    }))
    OutstandingToken.objects.create(
        user=test_user, jti=jti, token=token,
        expires_at=datetime(2030, 1, 1, tzinfo=UTC),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    return token


# ---------------------------------------------------------------------------
# Wave A — the argv seam's own completeness (M-A + L-A)
# ---------------------------------------------------------------------------


class TestTheArgvSeamsOwnCompleteness:
    """M-A + L-A: the dangling flag and the non-canonical triplet
    answer the typed refusal — never a raw traceback, never a
    stampable loose shape, on a statutory record."""

    def test_a1_the_dangling_rung_version_answers_the_typed_exit(
        self,
    ) -> None:
        """`--rung-version` with NO value (the truncated command
        line) answers the typed refusal naming the flag — pre-P293
        the unguarded argv read crashed a raw IndexError (line 291),
        the exact untyped-traceback class the P292/C comment claimed
        closed."""
        proc = subprocess.run(
            [
                sys.executable, STAMPER_SCRIPT,
                "--applied-by", "test_audit", "--rung-version",
            ],
            capture_output=True, text=True, check=False,
            env={**os.environ, "PGPASSWORD": "x"},
        )
        assert proc.returncode != 0, "a dangling flag must refuse"
        assert "--rung-version" in proc.stderr, (
            "the typed refusal NAMES the flag the operator truncated"
        )
        assert "Traceback" not in proc.stderr, (
            "the IndexError class is dead at the argv seam — the "
            "statutory record never answers a raw traceback"
        )

    def test_a2_the_dangling_applied_by_answers_the_typed_exit(
        self,
    ) -> None:
        """The `--applied-by` twin (line 281): a dangling value
        answers the same typed refusal family."""
        proc = subprocess.run(
            [sys.executable, STAMPER_SCRIPT, "--applied-by"],
            capture_output=True, text=True, check=False,
            env={**os.environ, "PGPASSWORD": "x"},
        )
        assert proc.returncode != 0
        assert "--applied-by" in proc.stderr
        assert "Traceback" not in proc.stderr

    def test_a3_the_non_canonical_matrix_answers_the_typed_exit(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """L-A: every loose shape that passes the int-parse-only
        guard answers the typed triplet refusal — the 4-part typo
        (which compares GREATER than the current rung and was
        stampable pre-P293), the 2-part, the negative, the
        whitespace-split, the PEP-515 underscore, the plus-sign, the
        unicode digits, and the leading-zero shape."""
        mod = _load_script("stamp_schema_rung_p293a", STAMPER_SCRIPT)
        monkeypatch.setattr(
            mod, "subprocess",
            _psql_fake([("schema_rung_history", 0, "1.2.99\n", "")]),
        )
        loose_shapes = [
            "1.2", "1.2.99.1", "-1.2.99", " 1. 2. 99",
            "1_0.2.99", "+1.2.99", "\u0661.\u0662.\u0669\u0669",
            "1.02.99",
        ]
        for version in loose_shapes:
            with pytest.raises(SystemExit) as excinfo:
                mod._ordered_history_gate(
                    "ledgersg_dev", version, ["/usr/bin/psql"],
                    {"PGPASSWORD": "x"},
                )
            assert version in str(excinfo.value), (
                f"the typed refusal names the offending value "
                f"{version!r}"
            )
            assert "canonical" in str(excinfo.value), (
                f"the refusal states the expected shape for "
                f"{version!r}"
            )

    def test_a4_the_canonical_earlier_version_still_refuses(
        self, monkeypatch: pytest.MonkeyPatch, capsys: Any
    ) -> None:
        """The control (the P292 c3 doctrine): the canonical
        `1.2.98` against the v1.2.99 ledger keeps the
        ordered-history refusal — the triplet enforcement tightens
        the MALFORMED shapes, never the well-formed semantics."""
        mod = _load_script("stamp_schema_rung_p293b", STAMPER_SCRIPT)
        monkeypatch.setattr(
            mod, "subprocess",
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

    def test_a5_the_current_version_re_stamp_still_proceeds(
        self, monkeypatch: pytest.MonkeyPatch, capsys: Any
    ) -> None:
        """The control (the idempotent re-run doctrine): the
        canonical CURRENT version keeps its documented re-stamp
        proceeding shape."""
        mod = _load_script("stamp_schema_rung_p293c", STAMPER_SCRIPT)
        monkeypatch.setattr(
            mod, "subprocess",
            _psql_fake([
                ("schema_rung_history", 0, "1.2.98\n1.2.99\n", ""),
            ]),
        )
        verdict = mod._ordered_history_gate(
            "ledgersg_dev", "1.2.99", ["/usr/bin/psql"],
            {"PGPASSWORD": "x"},
        )
        assert verdict == "proceed"
        assert "re-stamp" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Wave B — the fence family's own evidence + hardening
# (M-B + M-C + L-E + L-F)
# ---------------------------------------------------------------------------


class TestTheFencesOwnEvidence:
    """M-B + M-C: the fence row the sweep writes is ASSERTED, the
    successor-propagation seam is PINNED; L-E: the unlawful claim
    shapes are skipped honestly (never a 500); L-F: the int-sid
    successor's resource-layer fate is declared + pinned."""

    def test_b1_the_sweep_writes_the_fence_row_itself(
        self, test_user: Any
    ) -> None:
        """M-B: the sweep's fence WRITE is asserted — the
        SessionRevoke row (user, sid='0', reason REPLAY), not just
        the blacklist count (a regression dropping the get_or_create
        passed the P292 d2 shape)."""
        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import (
            _revoke_replayed_lineage,
        )

        token = _mint_refresh(test_user, sid=0)
        assert _revoke_replayed_lineage(token) == 1
        row = SessionRevoke.objects.get(
            user_id=test_user.id, sid="0"
        )
        assert row.reason == "REPLAY", (
            "the sweep's own fence row — the cross-artifact kill "
            "the test's name promises"
        )

    def test_b2_the_successor_carries_the_presented_lineage(
        self, test_user: Any
    ) -> None:
        """M-C: the propagation seam (P292/D3) — a sid=0 token
        rotates and the SUCCESSOR's refresh carries the sid; the
        chain pin: once the fence row lands, the successor's own
        rotation is refused (the lineage the propagation carried is
        the lineage the fence kills)."""
        from rest_framework_simplejwt.state import token_backend

        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import (
            refresh_access_token,
        )
        from common.exceptions import ValidationError

        token = _mint_refresh(test_user, sid=0)
        result = refresh_access_token(token)
        successor_payload = token_backend.decode(
            cast("Token", result["refresh"]), verify=False
        )
        assert successor_payload.get("sid") == 0, (
            "a presented lineage stays presented — the successor "
            "carries the sid claim"
        )
        SessionRevoke.objects.create(
            user_id=test_user.id, sid="0"
        )
        with pytest.raises(ValidationError) as excinfo:
            refresh_access_token(result["refresh"])
        assert getattr(excinfo.value, "code", "") == "refresh_revoked"

    def test_b3_the_int_sid_access_token_fails_closed(
        self, test_user: Any, api_client: Any
    ) -> None:
        """L-F (the DECLARED tightening): a raw INT sid in an access
        token with `tv` answers the access layer's isinstance
        fail-closed refusal regardless of any fence row — the
        platform mints str sids only (uuid4().hex), so a raw int sid
        is a foreign mint; the resource layer never legitimizes it
        (normalizing at the successor would silently accept foreign
        mints — the fail-closed guard IS the doctrine)."""
        from rest_framework_simplejwt.state import token_backend

        access = str(token_backend.encode({
            "token_type": "access",
            "exp": int(datetime(2030, 1, 1, tzinfo=UTC).timestamp()),
            "iat": int(datetime(2026, 1, 1, tzinfo=UTC).timestamp()),
            "jti": uuid4().hex,
            "user_id": str(test_user.id),
            "sid": 0,
            "tv": 1,
        }))
        me = api_client.get(
            "/api/v1/auth/me/", HTTP_AUTHORIZATION=f"Bearer {access}"
        )
        assert me.status_code == 401, (
            "an int-sid access token fails CLOSED at the resource "
            "layer — the declared behavior, pinned"
        )

    def test_b4_the_sweep_skips_an_unlawful_user_id(
        self, test_user: Any
    ) -> None:
        """L-E: a signature-valid payload with user_id='' (present,
        falsy, not a UUID) answers the honest skip (return 0) —
        pre-P293 the set_config/get_or_create path raised an
        unhandled Django ValidationError (a 500 on the refresh
        route). The replay is still refused by the CALLER at both
        call sites — the skip never opens a path."""
        from apps.core.services.auth_service import (
            _revoke_replayed_lineage,
        )

        token = _mint_refresh(test_user, sid="abc", user_id="")
        assert _revoke_replayed_lineage(token) == 0, (
            "an unusable user_id claim writes nothing — the honest "
            "skip, never an unhandled traceback"
        )

    def test_b5_the_sweep_skips_the_row_but_sweeps_the_lineage(
        self, test_user: Any
    ) -> None:
        """L-E: a sid whose str() exceeds the column's VARCHAR(64)
        skips the fence ROW (the key cannot lawfully exist) but the
        outstanding sweep still blacklists the lineage's tokens —
        more revocation, never less."""
        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import (
            _revoke_replayed_lineage,
        )

        long_sid = "s" * 100
        token = _mint_refresh(test_user, sid=long_sid)
        assert _revoke_replayed_lineage(token) == 1, (
            "the outstanding sweep still blacklists the matching "
            "sibling token"
        )
        assert not SessionRevoke.objects.filter(
            user_id=test_user.id, sid=long_sid
        ).exists(), (
            "an over-long sid writes no fence row — the key cannot "
            "lawfully exist (never truncated: a lineage key is "
            "never mangled)"
        )

    def test_b6_the_logout_skips_an_unlawful_sid_row(
        self, test_user: Any
    ) -> None:
        """L-E: the logout writer with an over-long sid blacklists
        the token (the logout's own guarantee), writes no fence row,
        and never 500s — pre-P293 the DataError crashed the logout
        route."""
        from rest_framework_simplejwt.token_blacklist.models import (
            BlacklistedToken,
        )

        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import logout_user

        token = _mint_refresh(test_user, sid="s" * 100)
        logout_user(token)  # pre-P293: DataError (the raw 500)
        assert BlacklistedToken.objects.filter(
            token__jti=__import__("rest_framework_simplejwt.state",
                                  fromlist=["token_backend"])
            .token_backend.decode(cast("Token", token),
                                  verify=False)["jti"]
        ).exists(), "the blacklist — the logout's own guarantee — lands"
        assert not SessionRevoke.objects.filter(
            user_id=test_user.id
        ).exists(), "no fence row for an unlawful key"

    def test_b7_the_lawful_zero_sid_shapes_still_write(
        self, test_user: Any
    ) -> None:
        """The control: the lawful falsy twins (the P292/D family's
        own shapes) keep writing their rows — the hardening tightens
        only the UNLAWFUL claim shapes."""
        from apps.core.models import SessionRevoke
        from apps.core.services.auth_service import logout_user

        token = _mint_refresh(test_user, sid=0)
        logout_user(token)
        assert SessionRevoke.objects.filter(
            user_id=test_user.id, sid="0"
        ).exists(), "the int-0 twin's fence row — the P291/C2 shape"


# ---------------------------------------------------------------------------
# Wave C — the survivor's own name (L-C + L-D + L-I + the copy tail)
# ---------------------------------------------------------------------------


class TestTheSurvivorsOwnName:
    """L-D: the survivor is named as a FULL PATH (the scope every
    other arm prints); L-I: the digest-good TWIN rides the survivor
    verdict; L-C: the two missing pins + the dedupe + the print."""

    def test_c1_the_survivor_is_named_as_a_full_path(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """L-D: the squat-shape fixture (the P292 a1 doctrine) — the
        survivor carries the FULL PATH, the same scope the
        mismatched arm prints (pre-P293: a bare basename the
        operator had to disambiguate by volume)."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "C1")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        os.symlink("/nonexistent/squat-target", final)

        report = verify_archives(str(tmp_path))

        assert str(sibling) in report.get("survivors", []), (
            "the survivor is named as a FULL PATH — the operator "
            "never guesses the volume"
        )
        assert sibling.name not in report["debris"]

    def test_c2_the_digest_good_twin_rides_the_survivor_verdict(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """L-I: two byte-identical staging siblings (a retry whose
        pre-commit unlink failed) + the anchor-less abstention —
        BOTH are named survivors, debris is EMPTY (pre-P293: the
        scanned twin was the survivor while its identical sibling
        drew the 'reclaim by hand' invitation in the same report)."""
        from apps.core.models import AuditEventLog
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "C2")
        doc = json.loads(final.read_text(encoding="utf-8"))
        twin_a = _stage_sibling_old(tmp_path, ret.id, doc)
        twin_b = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        stripped = dict(row.new_data or {})
        stripped.pop("org_id", None)
        row.new_data = stripped
        row.save(update_fields=["new_data"])

        report = verify_archives(str(tmp_path))

        assert str(twin_a) in report.get("survivors", [])
        assert str(twin_b) in report.get("survivors", []), (
            "the byte-identical twin is the SAME row's evidence "
            "copy — it rides the survivor verdict"
        )
        assert report["debris"] == [], (
            "no evidence twin draws a 'reclaim by hand' invitation "
            "in the same report that names its sibling a survivor"
        )

    def test_c3_the_different_digest_sibling_stays_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The control (the never-chase doctrine): a second staging
        sibling whose content does NOT match the row's digest is NOT
        the row's evidence — it keeps its debris verdict."""
        from apps.core.models import AuditEventLog
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "C3")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        other_doc = dict(doc)
        other_doc["mutated"] = "not-the-rows-digest"
        other = _stage_sibling_old(tmp_path, ret.id, other_doc)
        final.unlink()
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        stripped = dict(row.new_data or {})
        stripped.pop("org_id", None)
        row.new_data = stripped
        row.save(update_fields=["new_data"])

        report = verify_archives(str(tmp_path))

        assert str(sibling) in report.get("survivors", [])
        assert other.name in report["debris"], (
            "a different-digest staging file is genuinely "
            "unattributed — the walk's own job stands"
        )

    def test_c4_the_compensating_emit_outage_survivor_is_named(
        self, test_user: Any, tmp_path: Any,
        monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """L-C: the compensating arm's emit-outage shape (the final
        IS published and digest-ok, a lingering sibling exists, the
        audit emit FAILS) — the survivor is named as a full path
        (the fourth and last of the plan's spoken_for sites)."""
        from apps.core.services import retention_service
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "C4")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)

        def outage(*_a: Any, **_kw: Any) -> None:
            raise RuntimeError("simulated compensating emit outage")

        monkeypatch.setattr(
            retention_service, "_emit_recovery_row", outage
        )
        report = verify_archives(str(tmp_path))

        assert str(sibling) in report.get("survivors", []), (
            "the compensating emit-outage survivor is named — the "
            "P292 plan's promised pin, delivered"
        )

    def test_c5_the_reached_link_commit_failure_survivor_is_named(
        self, test_user: Any, tmp_path: Any,
        monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """L-C: the broad-except's reached_link shape (the link
        landed, the commit failed after — the publish state UNKNOWN)
        — the survivor is named as a full path."""
        from apps.core.services import retention_service
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "C5")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()

        def post_link_failure(*_a: Any, **_kw: Any) -> None:
            raise RuntimeError("simulated post-link commit failure")

        monkeypatch.setattr(
            retention_service, "_publish_archive", post_link_failure
        )
        report = verify_archives(str(tmp_path))

        assert str(sibling) in report.get("survivors", []), (
            "the post-link UNKNOWN-publish survivor is named"
        )

    def test_c6_the_survivors_dedupe_across_rows(
        self, test_user: Any, tmp_path: Any,
        monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The dedupe pin: two manifest rows sharing one target and
        one digest-good sibling (both abstaining in the audit
        outage) — the survivor is named ONCE."""
        from apps.core.models import AuditEventLog
        from apps.core.services import retention_service
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "C6")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        # duplicate the manifest row (the cross-row shape): the same
        # archive_path scanned by both rows
        row = AuditEventLog.objects.filter(
            action="RETENTION_PURGE_APPLIED", entity_id=org.id
        ).get()
        AuditEventLog.objects.create(
            action=row.action,
            entity_schema=row.entity_schema,
            entity_table=row.entity_table,
            entity_id=row.entity_id,
            org_id=row.org_id,
            user_id=row.user_id,
            new_data=dict(row.new_data or {}),
        )

        def outage(*_a: Any, **_kw: Any) -> None:
            raise RuntimeError("simulated audit-writer outage")

        monkeypatch.setattr(
            retention_service, "_emit_recovery_row", outage
        )
        report = verify_archives(str(tmp_path))

        named = [s for s in report.get("survivors", [])
                 if s == str(sibling)]
        assert len(named) == 1, (
            "the sorted(set(...)) dedupe — one row-name, however "
            "many rows scanned it"
        )

    def test_c7_the_command_prints_the_survivor_line(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The print pin: the command's SURVIVOR line names the full
        path and the summary carries the count — the report's own
        operator surface, pinned end-to-end."""
        org, ret, final = _purge_one(test_user, tmp_path, "C7")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(tmp_path, ret.id, doc)
        final.unlink()
        os.symlink("/nonexistent/squat-target", final)

        import contextlib

        from django.core.management.base import CommandError

        buf = io.StringIO()
        # the mismatched verdict's own nonzero exit — the SURVIVOR
        # line and the summary print BEFORE the raise
        with contextlib.suppress(CommandError):
            call_command(
                "retention_purge_admin", "--verify",
                "--archive-dir", str(tmp_path),
                stdout=buf, stderr=buf,
            )
        out = buf.getvalue()

        assert f"SURVIVOR: {sibling}" in out, (
            "the SURVIVOR line names the full path"
        )
        assert "1 survivors" in out, (
            "the summary line carries the survivor count"
        )

    def test_c8_the_unattributed_sibling_is_still_debris(
        self, test_user: Any, tmp_path: Any
    ) -> None:
        """The control (the a7 doctrine): a genuinely unattributed
        aged staging file KEEPS its debris verdict — the twin
        suppression never shields a file no verdict spoke for."""
        from apps.core.services.retention_service import (
            verify_archives,
        )

        org, ret, final = _purge_one(test_user, tmp_path, "C8")
        doc = json.loads(final.read_text(encoding="utf-8"))
        sibling = _stage_sibling_old(
            tmp_path, uuid4().hex, doc  # a return id NO row references
        )

        report = verify_archives(str(tmp_path))

        assert sibling.name in report["debris"], (
            "the unattributed aged sibling keeps its debris verdict"
        )


# ---------------------------------------------------------------------------
# Wave D — the probe's own honesty (L-G + L-H)
# ---------------------------------------------------------------------------


class TestTheProbesOwnHonesty:
    """L-H: a FAILED probe names its own failure — never a 'stale
    volume' misattribution (the P291 G-2 doctrine extended to the
    health probe family); L-G: the comparison is refactor-proof."""

    def _failing_client(self) -> Any:
        """A docker client double whose EVERY probe fails rc=1 (the
        connection-failure shape inside the container)."""
        container = types.SimpleNamespace(
            exec_run=lambda cmd: (
                1, b"psql: error: connection refused"
            )
        )
        return types.SimpleNamespace(
            containers=types.SimpleNamespace(
                get=lambda name: container
            )
        )

    def test_d1_a_failed_probe_names_its_own_failure(
        self,
    ) -> None:
        """A probe that answers rc=1 (psql/connection failure) gets
        the probe-failure copy — the volume was NEVER classified
        (pre-P293: 'a stale volume — reinit or re-run the schema',
        the misattribution class P291 closed in both rung gates)."""
        mod = _load_script("check_docker_health_p293a", HEALTH_SCRIPT)
        client = self._failing_client()
        result = mod._p243_rung_probes(client)
        assert not result.ok
        assert "connection refused" in result.detail, (
            "the copy names the probe's own failure"
        )
        assert "stale volume" not in result.detail.lower(), (
            "a FAILED probe is never permission to classify the "
            "volume — the P291 G-2 doctrine, extended"
        )

    def test_d2_the_healthy_banner_mismatch_keeps_the_stale_copy(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The control (the P292 b2 doctrine): a count MISMATCH with
        a healthy banner and a successful probe keeps the
        stale-volume copy — the split never weakens the diagnosis
        the probe actually ran to make."""
        mod = _load_script("check_docker_health_p293b", HEALTH_SCRIPT)
        monkeypatch.setattr(
            mod, "_schema_banner_version", lambda *a: "1.2.99"
        )
        container = types.SimpleNamespace(
            exec_run=lambda cmd: (
                (0, b"0\n")
                if "applied_by <> 'fresh-boot'" in cmd[-1]
                else (0, b"1\n")
            )
        )
        client = types.SimpleNamespace(
            containers=types.SimpleNamespace(
                get=lambda name: container
            )
        )
        result = mod._p243_rung_probes(client)
        assert not result.ok
        assert "stale volume" in result.detail.lower()


# ---------------------------------------------------------------------------
# Wave E — the copy's own pin (L-B)
# ---------------------------------------------------------------------------


class TestTheCopysOwnPin:
    """L-B: the apply gate's refusal copy (P292/E1's 'the DDL apply
    is refused') is pinned BEHAVIORALLY — the plan's promised e1
    test, delivered."""

    def test_e1_the_apply_gate_copy_names_the_ddl_apply(
        self, monkeypatch: pytest.MonkeyPatch, capsys: Any
    ) -> None:
        """The apply gate against a dead psql (the P291 d1 fixture
        shape): the refusal copy names the DDL APPLY — never 'the
        stamp' (the stamper's own twin keeps that; the two gates
        stop sharing a copy that is only true for one of them)."""
        mod = _load_script("apply_p288_rung_p293", RUNG_SCRIPT)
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
        assert verdict == "refused"
        assert "DDL apply is refused" in out, (
            "the copy names what THIS gate refuses — pinned, one "
            "refactor away from silent regression no longer"
        )
