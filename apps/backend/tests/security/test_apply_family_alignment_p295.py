"""P295/Wave F — the apply family's own alignment (the register's
standing row; ``docs/REMEDIATION_PLAN_2026-12-23_P295.md`` §1 Wave F).

The family census at P295 (the register's re-validation): 19 stamping
members, only p288 and p294 carried the settled ordered-history
pre-flight gate inline; the other 17 learned "already-ahead" only
from the stamper's POST-HOC rc==3 — the P289/L-2 class (re-running an
old rung against a newer volume silently narrows the action
vocabulary and exits 0, the DDL running as a no-op guard-shaped
shadow of itself). The shared module
``scripts/_rung_pre_flight.py`` (the p294 gate's verbatim extraction,
F1) is the canonical shape; the 17 adopt it through the
``gated_databases`` loop idiom (F2).

F3: the probe-failure honesty split (the P291/D convention) — a
FAILED probe answers "the postcondition probe itself failed (fatal)"
over an UNOBSERVED state, never "verification FAILED" (which claims a
measurement); p278/p280/p281/p282 combined the two, and p264/p265
combine them on their FINAL probes.

F4: p253 had NO postcondition probe at all — the DDL's exit code plus
the stamper was its whole verification; it gains the column probe
(with the split).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

import tests._pg_seams as _pg_seams  # P339/A1: the owner-credential seam

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"

# the 17 gated_databases-shaped siblings (the register's census;
# P298/Wave C: p288/p294's inline gates BECAME delegations to the
# shared module — 19 members now ride it; apply_p295 was BORN on the
# shared module)
THE_SIBLINGS = (
    "apply_p244_rung.py",
    "apply_p245_rung.py",
    "apply_p249_rung.py",
    "apply_p251_rung.py",
    "apply_p253_rung.py",
    "apply_p258_rung.py",
    "apply_p264_rung.py",
    "apply_p265_rung.py",
    "apply_p274_rung.py",
    "apply_p275_rung.py",
    "apply_p278_rung.py",
    "apply_p279_rung.py",
    "apply_p280_rung.py",
    "apply_p281_rung.py",
    "apply_p282_rung.py",
    "apply_p285_rung.py",
    "apply_p286_rung.py",
)


class TestTheSharedGateModule:
    """F1 — the extraction exists and is the p294 shape."""

    def test_f1a_the_module_carries_the_canonical_gate(self) -> None:
        src = (
            SCRIPTS / "_rung_pre_flight.py"
        ).read_text(encoding="utf-8")
        assert "def pre_flight_gate(" in src
        assert "def gated_databases(" in src
        # the typed verdict family (the p294 inline gate's own words)
        for verdict in (
            '"proceed"',
            '"already-ahead"',
            '"fresh-boot"',
            '"refused"',
        ):
            assert verdict in src, f"the {verdict} verdict"
        # the malformed-version typed refusal + the numeric tuple
        assert "MALFORMED version rows" in src
        assert "_version_tuple" in src

    def test_f1b_the_wrapper_answers_the_all_ahead_exit_3(self) -> None:
        """The behavioral pin, driven against the LIVE test volume
        (the ledger carries v1.2.101): an OLD rung version gates every
        database to already-ahead — the wrapper answers the typed
        exit 3 (never a stamp)."""
        sys.path.insert(0, str(SCRIPTS))
        try:
            from _rung_pre_flight import (  # type: ignore[import-not-found]  # the repo-root scripts module
                gated_databases,
            )
        finally:
            sys.path.remove(str(SCRIPTS))

        # P339/A1: ride the dual-tolerant seam — the documented recipe
        # exports PG_BIN as the DIRECTORY, and a bare env read executed it.
        psql = _pg_seams.psql_binary(
            "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
        )
        if psql is None or not Path(psql).exists():
            pytest.skip(f"the sandbox rootless psql is absent ({psql})")
        env = dict(os.environ)
        # P339/A1: the owner credential is the SUITE's (the seam), never
        # the shell's exported PGPASSWORD (the recipe exports the APP
        # role's password there — the 20-row baseline class).
        env["PGPASSWORD"] = _pg_seams.owner_password()
        with pytest.raises(SystemExit) as exc_info:
            gated_databases(
                ["ledgersg_dev", "test_ledgersg_dev"],
                psql,
                env,
                "1.2.50",  # older than every live head
                "p295_f1b_probe",
            )
        assert exc_info.value.code == 3, (
            "the all-ahead run answers the typed exit 3"
        )

    def test_f1c_the_wrapper_proceeds_on_a_newer_rung(self) -> None:
        """The control: a version NEWER than the ledger's head passes
        every database through (the DDL may run)."""
        sys.path.insert(0, str(SCRIPTS))
        try:
            # (no ignore needed: the module resolved once already in
            # this run — mypy's cache answers the twin import)
            from _rung_pre_flight import gated_databases
        finally:
            sys.path.remove(str(SCRIPTS))

        # P339/A1: ride the dual-tolerant seam — the documented recipe
        # exports PG_BIN as the DIRECTORY, and a bare env read executed it.
        psql = _pg_seams.psql_binary(
            "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
        )
        if psql is None or not Path(psql).exists():
            pytest.skip(f"the sandbox rootless psql is absent ({psql})")
        env = dict(os.environ)
        # P339/A1: the owner credential is the SUITE's (the seam), never
        # the shell's exported PGPASSWORD (the recipe exports the APP
        # role's password there — the 20-row baseline class).
        env["PGPASSWORD"] = _pg_seams.owner_password()
        dbs = gated_databases(
            ["ledgersg_dev"], psql, env, "1.2.200", "p295_f1c_probe"
        )
        assert dbs == ["ledgersg_dev"], (
            "a newer rung proceeds (the fresh-boot/catch-up shape)"
        )


class TestTheSeventeenAdoptTheGate:
    """F2 — the source pins (the d3 idiom): every ungated sibling
    rides the shared gate before its DDL, with ONE version constant
    as the single source of truth."""

    @pytest.mark.parametrize("script", THE_SIBLINGS)
    def test_f2_the_sibling_gates_before_the_ddl(self, script: str) -> None:
        src = (SCRIPTS / script).read_text(encoding="utf-8")
        assert "gated_databases(" in src, (
            f"{script} must ride the shared ordered-history gate "
            "(the P289/L-2 class closed family-wide)"
        )
        assert "RUNG_VERSION" in src, (
            f"{script} must carry the one version constant (the "
            "single source of truth — the stamp and the gate read "
            "the same literal)"
        )
        # the stamp reads the constant, never a second literal
        assert '"--rung-version", RUNG_VERSION' in src, (
            f"{script} must stamp through the RUNG_VERSION constant"
        )


class TestTheProbeFailureSplit:
    """F3 — the honesty split (the P291/D convention): a failed probe
    is its own verdict, never a failed verification claim."""

    @pytest.mark.parametrize(
        "script",
        (
            "apply_p278_rung.py",
            "apply_p280_rung.py",
            "apply_p281_rung.py",
            "apply_p282_rung.py",
            "apply_p264_rung.py",
            "apply_p265_rung.py",
        ),
    )
    def test_f3_the_failed_probe_answers_its_own_copy(
        self, script: str
    ) -> None:
        src = (SCRIPTS / script).read_text(encoding="utf-8")
        # whitespace-normalized + implicit-concatenation-normalized
        # (the copy wraps across source lines and f-string literals)
        flat = " ".join(
            " ".join(src.split()).replace('" f"', " ").split()
        )
        assert "probe itself failed (fatal)" in flat, (
            f"{script} must split the probe failure (an unobserved "
            "state) from the verification failure (a measurement)"
        )

    @pytest.mark.parametrize(
        "script",
        ("apply_p278_rung.py", "apply_p280_rung.py", "apply_p281_rung.py"),
    )
    def test_f3b_the_combined_copy_is_gone(self, script: str) -> None:
        """The pre-P295 shape reported a probe FAILURE (rc != 0) with
        the verification-failure copy — a claim about an unobserved
        state. The combined copy must be gone. (P296/L-1: the pin
        re-aims at the REAL historical token — the pre-P295 clause
        was ``verify.returncode != 0 or ...`` with the OR AFTER the
        probe check; the original f3b asserted the reversed token,
        which never existed, so the pin passed on the pre-P295 tree
        — a vacuous pin. The re-aimed token occurs once in each
        pre-P295 source and zero times in the split sources.)"""
        src = (SCRIPTS / script).read_text(encoding="utf-8")
        assert "verify.returncode != 0 or" not in src, (
            f"{script} must not fold the probe failure into the "
            "verification clause"
        )


class TestTheP253PostconditionProbe:
    """F4 — p253's missing verification: the rung gains its own
    postcondition probe (the column exists), with the split."""

    def test_f4_p253_carries_the_column_probe(self) -> None:
        src = (SCRIPTS / "apply_p253_rung.py").read_text(encoding="utf-8")
        flat = " ".join(
            " ".join(src.split()).replace('" f"', " ").split()
        )
        assert "skipped_window_start" in src, (
            "the probe names the rung's own column"
        )
        assert "information_schema.columns" in src, (
            "the probe reads the catalog (the DB decides, never the "
            "DDL's exit code alone)"
        )
        assert "probe itself failed (fatal)" in flat, (
            "the probe-failure split rides the new probe"
        )
