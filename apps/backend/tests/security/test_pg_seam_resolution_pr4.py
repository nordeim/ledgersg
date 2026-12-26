"""PR-4/FIX-1 — the P215/CR-3 seam family, completed (P307/Wave A).

The seam-resolution pins: the shared helper module
``tests/_pg_seams.py`` answers the three invocation-only knobs
(``TEST_PG_HOST`` — P215's own knob; ``PGBIN_PSQL`` — P110's
knob; ``PG_BIN`` — the apply-family knob, dual-tolerant since
P295/L-1b) with byte-identical unset-env defaults (the p215 parity
doctrine: the canonical sandbox's suite is green with ZERO env
exports, exactly as today) and the documented precedence order
(the PR-4's own matrix).

RED-first: at the pre-A1 tree the module does not exist — t1
answers the collection-level RED; t2-t4 ride the module's own
contract (the historical defaults / the precedence / the
dual-tolerance).

The companion parity pins for the eleven seam'd files ride
``tests/security/test_pg_seam_parity_pr4.py`` (the p215
``_load_dsn_module`` idiom extended to the module-``_DSN`` family).
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from types import ModuleType

    import pytest

BACKEND = Path(__file__).resolve().parents[2]
SEAMS = BACKEND / "tests" / "_pg_seams.py"


def _load_seams() -> ModuleType:
    """Load ``_pg_seams`` FRESH (a unique module name, never the
    collected module) so the knobs' resolution is observed exactly
    as the eleven consumers see it at import/call time."""
    spec = importlib.util.spec_from_file_location(
        "_pg_seams_probe_pr4",
        SEAMS,
    )
    assert spec is not None and spec.loader is not None, (
        "the _pg_seams module must exist — PR-4/FIX-1 (P307/Wave A)"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestTheSeamFamilyResolutionPr4:
    """The three knobs' resolution contract (the PR-4 FIX-1 matrix)."""

    def test_t1_the_module_carries_the_family(self) -> None:
        """t1 (RED before A1): ``_pg_seams`` exists and exposes the
        three resolution functions + the sandbox default constant."""
        mod = _load_seams()
        for name in ("pg_test_host", "psql_binary", "require_psql"):
            assert hasattr(mod, name), (
                f"_pg_seams must expose {name} (PR-4/FIX-1)"
            )
        assert hasattr(mod, "SANDBOX_PGBIN_DEFAULT"), (
            "_pg_seams must carry the sandbox default constant"
        )

    def test_t2_unset_env_gives_the_historical_defaults(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t2 (the parity doctrine): with every knob unset, the
        resolution is byte-identical to the historical literals —
        ``127.0.0.1`` for the DSN host segment, the caller's own
        fallback where a file historically defaulted differently."""
        for knob in ("TEST_PG_HOST", "PGBIN_PSQL", "PG_BIN"):
            monkeypatch.delenv(knob, raising=False)
        mod = _load_seams()
        assert mod.pg_test_host() == "127.0.0.1", (
            "the unset TEST_PG_HOST answers the historical default"
        )
        assert mod.pg_test_host("localhost") == "localhost", (
            "the caller's own historical default is honored"
        )

    def test_t3_the_env_precedence_pgbin_psql_wins(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """t3 (the precedence order): PGBIN_PSQL beats PG_BIN beats
        the PATH lookup — the PR-4's own documented order."""
        monkeypatch.setenv("PGBIN_PSQL", "/opt/psql")
        monkeypatch.setenv("PG_BIN", "/opt/dir")
        mod = _load_seams()
        assert mod.psql_binary() == "/opt/psql", (
            "PGBIN_PSQL is the first knob (P110's own order)"
        )
        monkeypatch.delenv("PGBIN_PSQL", raising=False)
        assert mod.psql_binary() == "/opt/dir", (
            "PG_BIN is the second knob — the nonexistent-directory form "
            "is used verbatim (a file-shaped path, never exists-checked)"
        )
        real_dir = tmp_path / "pgroot" / "bin"
        real_dir.mkdir(parents=True)
        monkeypatch.setenv("PG_BIN", str(real_dir))
        assert mod.psql_binary() == str(real_dir / "psql"), (
            "the EXISTING directory form resolves to its psql child "
            "(the P295/L-1b dual tolerance)"
        )

    def test_t4_the_pg_bin_directory_form_is_dual_tolerant(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """t4 (the P295/L-1b shape): a PG_BIN that IS a file is used
        verbatim; a PG_BIN that is a directory resolves to its psql
        child; both without touching the first knob."""
        monkeypatch.delenv("PGBIN_PSQL", raising=False)
        mod = _load_seams()
        real_dir = tmp_path / "pgroot" / "bin"
        real_dir.mkdir(parents=True)
        monkeypatch.setenv("PG_BIN", str(real_dir))
        assert mod.psql_binary() == str(real_dir / "psql"), (
            "the directory form resolves to the psql child"
        )
        monkeypatch.setenv("PG_BIN", "/opt/custom/psql")
        assert mod.psql_binary() == "/opt/custom/psql", (
            "the file form is used verbatim"
        )

    def test_t5_the_host_knob_honors_the_env(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t5 (the sentinel proof): a set TEST_PG_HOST flows through
        the resolution — the socket-host class the PR-4 exists to
        serve (the Unix-socket dir or off-loopback host)."""
        monkeypatch.setenv("TEST_PG_HOST", "/run/user/socket-dir")
        mod = _load_seams()
        assert mod.pg_test_host() == "/run/user/socket-dir", (
            "the socket-dir form passes through verbatim (a DSN host "
            "segment — libpq's Unix-socket directory form)"
        )
