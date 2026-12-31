"""P325/Wave A — the populated-upgrade chain completion (r5's M-7 row,
grown one rung wider and LIVE-verified as a real drift this session:
the drill answered DRIFT — the two v1.2.105 evidence columns
fresh-only — because THE_CHAIN ends at the v1.2.103 applier while the
schema header reads v1.2.105; a populated volume upgrading through the
current applier family misses the columns the P324 code itself writes).

The chain-completion register (the p311/p310 applier convention): the
v1.2.104 applier (the fresh-boot 1.2.102 ledger-seed row), the
v1.2.105 applier (the two evidence columns), the v1.2.106 applier
(the L-4 statutory-FK rung, Wave C), and the never-trail invariant —
the chain's LAST applier's rung version must equal the schema
header's rung version, so the drill can never again drift a rung
behind the file it compares against.
"""

from __future__ import annotations

import pathlib
import re

import pytest

REPO = pathlib.Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"


def _schema_header_version() -> str:
    head = SCHEMA_FILE.read_text(encoding="utf-8")[:4000]
    m = re.search(r"Version:\s+(\d+\.\d+\.\d+)", head)
    assert m, "the schema header's Version line not found"
    return m.group(1)


def _rung_version_of(script: str) -> str:
    source = (SCRIPTS / script).read_text(encoding="utf-8")
    m = re.search(r'RUNG_VERSION\s*=\s*"(\d+\.\d+\.\d+)"', source)
    assert m, f"{script} carries no RUNG_VERSION constant"
    return m.group(1)


@pytest.mark.django_db
class TestTheDrillChainP325:
    def test_a1_the_chain_names_the_complete_applier_family(self) -> None:
        """A1: THE_CHAIN must carry every rung applier since the
        v1.2.102 baseline — p311 (v1.2.103), p318 (v1.2.104), p324
        (v1.2.105), p325 (v1.2.106), p331 (v1.2.107), p332 (v1.2.109 — the
        P332 in-step re-pin) — in the rung order a live volume
        meets them. The current tree's chain ends at p311 (the live
        DRIFT this session exhibited)."""
        import sys

        sys.path.insert(0, str(SCRIPTS))
        import populated_upgrade_parity as drill  # type: ignore[import-not-found]

        assert drill.THE_CHAIN == [
            "apply_p311_rung.py",
            "apply_p318_rung.py",
            "apply_p324_rung.py",
            "apply_p325_rung.py",
            "apply_p331_rung.py",
            "apply_p332_rung.py",
            "apply_p336_rung.py",  # P336: the v1.2.109 rung closes the chain
        ], (
            f"THE_CHAIN = {drill.THE_CHAIN} — the populated-upgrade "
            "chain trails the schema's rung family (the M-7 class; the "
            "drill DRIFTS fresh-only columns a live volume never gets)"
        )

    def test_a2_the_p318_applier_carries_the_seed_row_arm(self) -> None:
        """A2: apply_p318_rung.py — the v1.2.104 applier: the
        fresh-boot 1.2.102 ledger-seed row arm (the P318 rung's own
        DDL), stamped 1.2.104, present in scripts/."""
        applier = SCRIPTS / "apply_p318_rung.py"
        assert applier.is_file(), (
            "scripts/apply_p318_rung.py does not exist — the v1.2.104 "
            "rung has no live-volume applier (the M-7 chain gap)"
        )
        source = applier.read_text(encoding="utf-8")
        assert _rung_version_of("apply_p318_rung.py") == "1.2.104"
        assert "('1.2.102', 'FRESH-BOOT', 'fresh-boot')" in source, (
            "the p318 applier must insert the 1.2.102 FRESH-BOOT seed "
            "row (the rung's own arm — the schema's own block text)"
        )
        assert "ON CONFLICT (version) DO NOTHING" in source

    def test_a3_the_p324_applier_carries_the_evidence_columns(self) -> None:
        """A3: apply_p324_rung.py — the v1.2.105 applier: the two
        evidence columns (computed_boxes_snapshot + review_evidence),
        the idempotent ADD COLUMN IF NOT EXISTS shape, the postcondition
        on both columns, stamped 1.2.105."""
        applier = SCRIPTS / "apply_p324_rung.py"
        assert applier.is_file(), (
            "scripts/apply_p324_rung.py does not exist — the v1.2.105 "
            "rung landed without an applier (the live DRIFT's own gap: "
            "the P324 code writes columns a populated volume never gets)"
        )
        source = applier.read_text(encoding="utf-8")
        assert _rung_version_of("apply_p324_rung.py") == "1.2.105"
        assert "ADD COLUMN IF NOT EXISTS computed_boxes_snapshot" in source
        assert "ADD COLUMN IF NOT EXISTS review_evidence" in source
        assert "information_schema.columns" in source, (
            "the applier must postcondition-verify both columns landed"
        )

    def test_a4_the_p325_applier_carries_the_statutory_fk_rung(self) -> None:
        """A4: apply_p325_rung.py — the v1.2.106 applier (Wave C's
        L-4 rung): the five statutory-evidence FK moves, stamped
        1.2.106 — the chain never again trails the rungs the schema
        file itself carries."""
        applier = SCRIPTS / "apply_p325_rung.py"
        assert applier.is_file(), (
            "scripts/apply_p325_rung.py does not exist — the v1.2.106 "
            "rung must join the chain the same session it lands"
        )
        source = applier.read_text(encoding="utf-8")
        assert _rung_version_of("apply_p325_rung.py") == "1.2.106"
        for table in (
            "core.consent_record",
            "core.pdpa_breach_log",
            "core.filing_break_glass",
            "core.uen_claim",
            "gst.reminder_delivery",
        ):
            assert table in source, (
                f"the p325 applier must move {table}'s org FK to RESTRICT"
            )

    def test_a5_the_chain_tail_never_trails_the_schema_header(self) -> None:
        """A5: the never-trail invariant — the LAST applier in
        THE_CHAIN carries the schema header's own rung version. The
        current tree's chain tail (p311, v1.2.103) trails the header
        (v1.2.105) by two rungs — the exact drift the live drill
        exhibited."""
        import sys

        sys.path.insert(0, str(SCRIPTS))
        import populated_upgrade_parity as drill

        header = _schema_header_version()
        tail = drill.THE_CHAIN[-1]
        tail_version = _rung_version_of(tail)
        assert tail_version == header, (
            f"the chain's tail ({tail}, rung {tail_version}) trails the "
            f"schema header (rung {header}) — the populated-upgrade "
            "drill compares against a shape the chain cannot reach "
            "(the M-7 class; re-run the drill after every rung)"
        )

    def test_a6_a_tail_applier_without_rung_version_is_exit_2(
        self, tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """P333 / G3: the never-trail check fired only when BOTH regexes
        matched (``if header_version and tail_version:``) — a tail
        applier carrying no ``RUNG_VERSION = "x.y.z"`` passed silently
        and the drill answered PARITY over a chain nobody had stamped.
        Either miss must be exit 2 with the cause named."""
        import sys

        sys.path.insert(0, str(SCRIPTS))
        import populated_upgrade_parity as drill

        fake_repo = tmp_path / "repo"
        (fake_repo / "scripts").mkdir(parents=True)
        (fake_repo / "apps" / "backend").mkdir(parents=True)
        for name in drill.THE_CHAIN:
            body = 'RUNG_VERSION = "1.2.1"\n' if name != drill.THE_CHAIN[-1] else "# no stamp\n"
            (fake_repo / "scripts" / name).write_text(body)
        header = (SCHEMA_FILE.read_text(encoding="utf-8"))[:4000]
        (fake_repo / "apps" / "backend" / "database_schema.sql").write_text(header)
        with pytest.raises(SystemExit) as exc:
            drill.resolve_chain(fake_repo)
        assert exc.value.code == 2
        out = capsys.readouterr().out
        assert drill.THE_CHAIN[-1] in out and "RUNG_VERSION" in out, out

    def test_a6b_a_malformed_schema_header_is_exit_2(
        self, tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """The sibling miss: a schema header without a readable
        ``Version: x.y.z`` must be exit 2 naming the header — never a
        silent pass."""
        import sys

        sys.path.insert(0, str(SCRIPTS))
        import populated_upgrade_parity as drill

        fake_repo = tmp_path / "repo"
        (fake_repo / "scripts").mkdir(parents=True)
        (fake_repo / "apps" / "backend").mkdir(parents=True)
        for name in drill.THE_CHAIN:
            (fake_repo / "scripts" / name).write_text('RUNG_VERSION = "1.2.1"\n')
        (fake_repo / "apps" / "backend" / "database_schema.sql").write_text("-- no header\n")
        with pytest.raises(SystemExit) as exc:
            drill.resolve_chain(fake_repo)
        assert exc.value.code == 2
        out = capsys.readouterr().out
        assert "database_schema.sql" in out and "Version" in out, out
