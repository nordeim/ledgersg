"""P330 / Wave C — the populated-upgrade drill FAILS CLOSED on a missing
applier (the five 2026-12-29 audit reports' M-01 / M-03 / M-05 row,
validated at source: ``if not applier.is_file(): continue``).

The defect: a packaged or partial checkout without one of THE_CHAIN's
applier files still ran the drill to PARITY over the rungs it DID
have — the missing rung's DDL never replayed over the populated
volume, and the catalog comparison passed on the dimensions the
remaining appliers touched. The fix: the whole chain resolves BEFORE
any scratch database is created — a missing applier is exit 2 with the
path named; the chain's rung versions are asserted against the schema
header at the drill's own mouth (the never-trail invariant, live in
the script rather than only in the test).
"""

from __future__ import annotations

import pathlib
import sys
from typing import Any

import pytest

REPO = pathlib.Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"


def _drill() -> Any:
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    import populated_upgrade_parity as drill  # type: ignore[import-not-found]

    return drill


class TestTheDrillFailsClosedP330:
    def test_c1_a_missing_applier_is_exit_2_with_the_path_named(
        self, tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        """THE row: a repo without the p324 applier — the resolution
        refuses BEFORE any database work, naming the absent file."""
        drill = _drill()
        assert hasattr(drill, "resolve_chain"), (
            "the drill must resolve its chain up front (the fail-closed "
            "seam) — the pre-P330 loop `continue`d past a missing applier"
        )
        fake_repo = tmp_path / "repo"
        (fake_repo / "scripts").mkdir(parents=True)
        for name in drill.THE_CHAIN:
            if name != "apply_p324_rung.py":
                (fake_repo / "scripts" / name).write_text("# present\n")
        with pytest.raises(SystemExit) as exc:
            drill.resolve_chain(fake_repo)
        assert exc.value.code == 2
        assert "apply_p324_rung.py" in capsys.readouterr().out

    def test_c2_the_complete_chain_resolves_in_order(self) -> None:
        """The control: the real tree resolves every applier to an
        existing file, in THE_CHAIN's order."""
        drill = _drill()
        resolved = drill.resolve_chain(REPO)
        assert [p.name for p in resolved] == drill.THE_CHAIN
        assert all(p.is_file() for p in resolved)

    def test_c3_the_resolution_precedes_any_scratch_database(
        self,
    ) -> None:
        """The ORDER pin: inside ``main``, the chain resolution is
        called before the first scratch-database CREATE — a partial
        checkout never leaves a half-built drill volume behind."""
        source = (SCRIPTS / "populated_upgrade_parity.py").read_text(encoding="utf-8")
        main_at = source.index("def main()")
        main_body = source[main_at:]
        resolve_at = main_body.index("resolve_chain(")
        create_at = main_body.index("CREATE DATABASE")
        assert resolve_at < create_at, (
            "the chain must resolve before the drill creates its scratch "
            "database (the fail-closed order)"
        )
        assert "if not applier.is_file():\n            continue" not in main_body, (
            "the silent `continue` over a missing applier must be gone"
        )
