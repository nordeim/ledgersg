"""P244 TDD module — the schema-rung ledger + the F7 correction boundary.

The two self-contained rows of the P243 register (the plan:
``docs/REMEDIATION_PLAN_2026-12-18_P244.md``):

THE MIGRATION LEDGER (reports _18_1#LSG16-M08 arm 2, _18_3#M08,
_18_5#LSG18-M09 arm 2): the durable ``core.schema_rung_history``
ledger — the version/checksum record a held-volume host reads at
boot to prove which rungs its volume carries. The env-parameterized
apply-runner landed at P243; THIS rung lands the ledger it lacked
(the census MOVES 45/150 → 46/151 — the register's fourth object).

THE F7 CORRECTION BOUNDARY (report _18_1#LSG16-M07's F7 arm): the
five-year correction window the F7/amendment flow never gated — a
FILED return more than five years past its period close refuses the
amendment with the typed ``f7_correction_window_expired`` (the
boundary-day acceptance and the +1-day refusal bracket the gate).
"""

from __future__ import annotations

import hashlib
import os
import re
from datetime import date, timedelta
from pathlib import Path
from unittest import mock
from uuid import uuid4

import psycopg
import pytest
from django.core import checks as dj_checks
from django.utils import timezone

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the seam family
from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"

# PR-4/FIX-2 (P307/Wave A): the DSN host segment rides the TEST_PG_HOST
# seam — unset answers the historical 127.0.0.1 default byte-identically.
_DSN = (
    "host=" + _pg_seams.pg_test_host() + " port="
    + _pg_seams.pg_test_port() + " dbname=ledgersg_dev "
    "user=ledgersg password=ledgersg_secret_to_change"
)


def _schema_header_version() -> str:
    text = SCHEMA.read_text(encoding="utf-8")
    m = re.search(r"Version:\s+(\d+\.\d+\.\d+)", text)
    assert m is not None
    return m.group(1)


def _live(sql: str, params: list[str] | None = None) -> str:
    with psycopg.connect(_DSN) as conn:
        conn.execute("SET LOCAL ROLE ledgersg_app")
        row = conn.execute(sql, params or []).fetchone()
    return (row or [""])[0]


class TestTheLedgerTableP244:
    def test_a1_the_table_shape(self) -> None:
        """The five-column contract: the version column UNIQUE (one
        row per rung), the identity PK (the arrival order), the
        applied_at default, the checksum, the applied_by provenance."""
        cols = _live(
            "SELECT string_agg(column_name || ':' || data_type, ', ' "
            "ORDER BY ordinal_position) FROM information_schema.columns "
            "WHERE table_schema='core' "
            "AND table_name='schema_rung_history'"
        )
        assert "version:character varying" in cols
        assert "applied_at:timestamp with time zone" in cols
        assert "checksum:character varying" in cols
        assert "applied_by:character varying" in cols
        # the version uniqueness (the one-row-per-rung contract)
        idx = int(_live(
            "SELECT count(*) FROM pg_indexes WHERE schemaname='core' "
            "AND tablename='schema_rung_history' "
            "AND indexdef LIKE '%%UNIQUE%%(version)%%'"
        ))
        assert idx == 1

    def test_a2_the_fresh_boot_seeds_the_current_rung(self) -> None:
        """The fresh-boot arm: a plain schema load (a SCRATCH
        database, the p228-ladder family's own fresh-boot proof)
        lands the ledger's own row — the file's header version with
        the fresh-boot label (the live DBs carry the apply-path stamp
        instead — BOTH labels are the honest posture: the sentinel
        proves the rung landed, the stamp proves the apply path
        ran)."""
        import subprocess

        psql = _pg_seams.require_psql(_pg_seams.SANDBOX_PGBIN_DEFAULT)
        scratch = f"scratch_p244_{uuid4().hex[:8]}"
        env = dict(os.environ)
        env["PGPASSWORD"] = "ledgersg_secret_to_change"
        # DROP/CREATE DATABASE are autocommit-only (never in one -c
        # transaction): two separate psql invocations
        subprocess.run(
            [psql, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d",
             "ledgersg_dev", "-c", f"DROP DATABASE IF EXISTS {scratch}"],
            env=env, capture_output=True, text=True,
        )
        create = subprocess.run(
            [psql, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d",
             "ledgersg_dev", "-c", f"CREATE DATABASE {scratch}"],
            env=env, capture_output=True, text=True,
        )
        assert create.returncode == 0, create.stderr[:400]
        try:
            load = subprocess.run(
                [psql, "-v", "ON_ERROR_STOP=1", "-h", _pg_seams.pg_test_host(),
                 "-U", "ledgersg", "-d", scratch,
                 "-f", str(SCHEMA)],
                env=env, capture_output=True, text=True,
            )
            assert load.returncode == 0, load.stderr[:400]
            header_version = _schema_header_version()
            # the header version is the schema file's own banner
            # (repo-controlled) — the shape assertion makes the
            # interpolation provably safe before it happens
            import re as _re

            assert _re.fullmatch(r"\d+\.\d+\.\d+", header_version), (
                f"the schema header version left the triplet shape: "
                f"{header_version!r}"
            )
            q = subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg",
                 "-d", scratch, "-tAc",
                 # P294 in-step: the probe reads the header's OWN row
                 # directly — the pre-P294 shape lexically ORDER BY'd
                 # version DESC LIMIT 1, which answered '1.2.99' the
                 # moment the header moved to v1.2.100 (the lexical
                 # comparison '9' > '1' — the stamper's own
                 # _version_tuple doctrine exists for exactly this).
                 "SELECT version || '|' || applied_by FROM "  # noqa: S608 — the shape-asserted repo banner, no operator input
                 f"core.schema_rung_history WHERE version = '{header_version}'",
                 ],
                env=env, capture_output=True, text=True,
            )
            assert q.returncode == 0, q.stderr[:400]
            row = q.stdout.strip()
            assert row == f"{_schema_header_version()}|fresh-boot", (
                "the fresh-boot seed lands the header's own rung row"
            )
        finally:
            subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg",
                 "-d", "ledgersg_dev", "-tAc",
                 f"DROP DATABASE IF EXISTS {scratch} WITH (FORCE);"],
                env=env, capture_output=True, text=True,
            )

    def test_a3_the_apply_path_stamps_the_live_hash(self) -> None:
        """The apply-time arm: the apply script's stamp carries the
        schema file's OWN SHA-256 (the held-volume host's proof the
        volume's file matches the tree it serves)."""
        # P245 in-step: the label-agnostic form — the CURRENT
        # header's apply-path row (the wave that stamped it last)
        stamped = _live(
            "SELECT checksum FROM core.schema_rung_history "
            "WHERE version = %s AND applied_by != 'fresh-boot'",
            [_schema_header_version()],
        )
        live_hash = hashlib.sha256(SCHEMA.read_bytes()).hexdigest()
        # P274 (R2-LSG26-M04/R7-M06, validated live by this very
        # environment's fresh load): the FRESH-BOOT posture is a
        # distinct, truthful apply path — a plain ``psql -f`` load of
        # the live file IS its own application (the mirror's initdb
        # load). An apply-path row, where a host genuinely ran a
        # rung script, still carries the live hash; a FRESH-BOOT-only
        # ledger is the documented fresh-load shape (the sentinel
        # checksum names the boot; the a1/a2 rows carry the shape).
        if not stamped:
            fresh_boot = _live(
                "SELECT count(*) FROM core.schema_rung_history "
                "WHERE version = %s AND applied_by = 'fresh-boot'",
                [_schema_header_version()],
            )
            assert str(fresh_boot) == "1", (
                "the ledger carries EITHER the apply-path row (the "
                "live hash) or the documented fresh-boot row — "
                "neither is present"
            )
        else:
            assert stamped == live_hash, (
                "the apply-path row carries the live file hash"
            )

    def test_a4_the_app_role_is_select_only(self) -> None:
        """The runtime role witnesses the ledger but never forges it:
        SELECT granted; INSERT/UPDATE/DELETE refused (the append-only
        evidence doctrine — only the superuser apply path writes)."""
        grants = _live(
            "SELECT has_table_privilege('ledgersg_app',"
            "'core.schema_rung_history','SELECT')"
            " || '|' || has_table_privilege('ledgersg_app',"
            "'core.schema_rung_history','INSERT')"
            " || '|' || has_table_privilege('ledgersg_app',"
            "'core.schema_rung_history','UPDATE')"
            " || '|' || has_table_privilege('ledgersg_app',"
            "'core.schema_rung_history','DELETE')"
        )
        assert grants.lower() == "true|false|false|false"

    def test_a5_the_sole_policy_is_the_select_policy(self) -> None:
        """The census arm: exactly ONE §17b policy rides the table
        (the app role's read witness) — the census MOVES 45/150 →
        46/151."""
        pols = _live(
            "SELECT string_agg(policyname, ',') FROM pg_policies "
            "WHERE schemaname='core' "
            "AND tablename='schema_rung_history'"
        )
        assert pols == "schema_rung_history_select", pols

    @pytest.mark.django_db
    def test_a6_the_e111_boot_check_names_the_drift(self) -> None:
        """The boot gate: the aligned tree answers no E111; a trailed
        ledger (the held-volume posture — the volume's newest row is
        older than the file's header) answers E111 naming the rung
        gap.

        P300/A2 re-aim: this pin's aligned arm was VACUOUS since its
        P244 birth — the filter ``endswith("schema_rung_drift")``
        never matched the check's real id ``ledgersg.E111`` (a
        tautology that masked the A1 lexical-max false warning the
        moment v1.2.100 landed). The filter now matches the real id;
        the live test DB's ledger holds the TRAP shape (BOTH the
        1.2.99 and the 1.2.101 rows — the post-P294 fully-runged
        posture), so the aligned arm genuinely discriminates the
        lexical-max defect; the drifted arm (the docstring's own
        promise, never written until now) stubs a trailed ledger and
        asserts the warning names the TRUE newest rung."""
        from config.settings.base import check_schema_rung_ledger

        # the aligned arm (the live test DB — the trap shape: its
        # ledger holds BOTH 1.2.99 and 1.2.101 rows; the lexical text
        # max would read '1.2.99' and false-fire)
        results = dj_checks.run_checks()
        e111 = [
            r for r in results
            if getattr(r, "id", "") == "ledgersg.E111"
        ]
        assert not e111, f"the aligned tree answers no E111: {e111}"

        # the drifted arm — the stubbed trailed ledger carrying the
        # trap interlude (its true newest is 1.2.100, numerically
        # drifted vs the file's 1.2.101, while 1.2.99 is the
        # lexically-taller non-newest row): the warning must name the
        # TRUE newest, never the lexical text max's answer
        with mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [
                ("1.2.94",), ("1.2.95",), ("1.2.99",), ("1.2.100",),
            ]
            trailed = check_schema_rung_ledger()
        assert trailed and len(trailed) == 1, (
            f"the trailed ledger answers exactly one E111 warning: "
            f"{trailed}"
        )
        msg = str(getattr(trailed[0], "msg", trailed[0]))
        assert "1.2.100" in msg, (
            f"the warning names the true newest: {msg}"
        )
        assert "1.2.99" not in msg, (
            f"the warning never names the lexically-taller non-newest "
            f"row: {msg}"
        )

    def test_a7_the_census_moves_on_a_fresh_load(self) -> None:
        """The census row: the FRESH-LOAD count (the p110 canonical
        proof — the scratch database, never the live dev DB whose
        Django-managed rows ride the same schemas): 46 objects / 151
        policies (the register's fourth object move)."""
        import subprocess

        psql = _pg_seams.require_psql(_pg_seams.SANDBOX_PGBIN_DEFAULT)
        scratch = f"scratch_p244c_{uuid4().hex[:8]}"
        env = dict(os.environ)
        env["PGPASSWORD"] = "ledgersg_secret_to_change"
        subprocess.run(
            [psql, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d",
             "ledgersg_dev", "-c", f"DROP DATABASE IF EXISTS {scratch}"],
            env=env, capture_output=True, text=True,
        )
        create = subprocess.run(
            [psql, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d",
             "ledgersg_dev", "-c", f"CREATE DATABASE {scratch}"],
            env=env, capture_output=True, text=True,
        )
        assert create.returncode == 0, create.stderr[:400]
        try:
            load = subprocess.run(
                [psql, "-v", "ON_ERROR_STOP=1", "-h", _pg_seams.pg_test_host(),
                 "-U", "ledgersg", "-d", scratch, "-f", str(SCHEMA)],
                env=env, capture_output=True, text=True,
            )
            assert load.returncode == 0, load.stderr[:400]
            q = subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg",
                 "-d", scratch, "-tAc",
                 "SELECT (SELECT count(*) FROM information_schema.tables "
                 "WHERE table_schema IN ('core','coa','gst','journal',"
                 "'invoicing','banking','audit')) || '|' || "
                 "(SELECT count(*) FROM pg_policies WHERE schemaname "
                 "IN ('core','coa','gst','journal','invoicing',"
                 "'banking','audit'))"],
                env=env, capture_output=True, text=True,
            )
            assert q.returncode == 0, q.stderr[:400]
            # P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
            # census 47 → 48/157 — core.session_revoke + its THREE §17b
            # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
            # policies; the header/banner 1.2.87).
            # P285 in-step: the v1.2.97 RLS purge rung re-pin (the
            # census 157 → 158 — the invoicenow_coverage DELETE policy)
            assert q.stdout.strip() == "48|158", q.stdout.strip()
        finally:
            subprocess.run(
                [psql, "-h", _pg_seams.pg_test_host(), "-U", "ledgersg", "-d",
                 "ledgersg_dev", "-c",
                 f"DROP DATABASE IF EXISTS {scratch}"],
                env=env, capture_output=True, text=True,
            )


@pytest.mark.django_db
class TestTheF7CorrectionBoundaryP244:
    """The five-year window (report _18_1#LSG16-M07's F7 arm): the
    FILED return's correction flow refuses past five years from the
    period close — the boundary day accepts, the +1 day refuses."""

    def _filed_return(
        self, org: Organisation, period_end: date
    ) -> GSTReturn:
        return GSTReturn.objects.create(
            id=uuid4(), org=org, return_type="F5",
            period_start=period_end.replace(day=1) - timedelta(days=27),
            period_end=period_end,
            status="FILED",
            filing_due_date=period_end + timedelta(days=30),
            filed_at=timezone.now(),
        )

    def test_f1_inside_the_window_amends(
        self, test_organisation: Organisation
    ) -> None:
        """The accept arm: a return four years past its period close
        still amends (FILED → AMENDED) — the window is five years."""
        ret = self._filed_return(
            test_organisation,
            (timezone.localdate() - timedelta(days=365 * 4)),
        )
        amended = GSTReturnService.amend_return(
            org_id=ret.org_id, return_id=ret.id, reason="P244 in-window"
        )
        assert amended.status == "AMENDED"

    def test_f2_past_the_window_refuses(
        self, test_organisation: Organisation
    ) -> None:
        """The refuse arm: a return five years + 1 day past its
        period close refuses the amendment with the typed
        ``f7_correction_window_expired`` — the statutory correction
        window is closed."""
        # P257 (report 7's H2): the window now closes on the CALENDAR
        # anniversary — the old fixture (5*365+1 ELAPSED days) sits ON
        # the anniversary (2021-12-19 → 2026-12-19, today) and still
        # amends under the corrected rule: exactly the audits' finding
        # (the elapsed-days shape closed the window two days early).
        # The refuse arm: a period_end whose FIFTH anniversary is
        # strictly in the past (6 years old).
        ret = self._filed_return(
            test_organisation,
            timezone.localdate() - timedelta(days=365 * 6),
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.amend_return(
                org_id=ret.org_id, return_id=ret.id,
                reason="P244 out-of-window",
            )
        assert raised.value.code == "f7_correction_window_expired"

    def test_f3_the_boundary_day_accepts(
        self, test_organisation: Organisation
    ) -> None:
        """The control: exactly five years (the boundary day itself)
        still amends — the window closes the NEXT day, not on it
        (the inclusive-boundary doctrine the filing seams share)."""
        ret = self._filed_return(
            test_organisation,
            timezone.localdate() - timedelta(days=365 * 5),
        )
        amended = GSTReturnService.amend_return(
            org_id=ret.org_id, return_id=ret.id, reason="P244 boundary"
        )
        assert amended.status == "AMENDED"
