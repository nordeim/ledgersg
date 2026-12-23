"""P296 Wave C — the resolution chain's one convention (the L-2
completion of the P295/L-1b doctrine).

The P295 closure left THREE resolution conventions alive across the
apply family's seams, each with its own hole:

- the ``_psql`` loop shape (12 members) validates the candidate
  with ``Path.exists()`` — a DIRECTORY-shaped PG_BIN passes and
  becomes argv[0] (an untyped crash at subprocess time);
- the ``_resolve`` family (p244/p245/p249/p251) and the SHARED
  stamper join ``dir/psql`` without checking the join exists — a
  directory lacking psql returns a non-existent path, skips the
  which fallback, skips the typed refusal (the exact untyped
  FileNotFoundError class the L-1b copy claims to close);
- the sandbox-join members (p258/p264/p265 + p253's ``_psql_args``)
  check the join with ``exists()`` — a directory NAMED psql would
  pass (the same nit, contrived but real).

The fix is ONE convention across every seam: the dual-tolerant,
is_file-validated chain — PG_BIN may be the psql BINARY path or the
DIRECTORY containing it (the stamper's own dual tolerance); the
finally-selected path is validated a FILE; a directory lacking
psql, a non-existent path, and a PATH without psql all answer the
TYPED refusal. Never an untyped traceback on a statutory script.

Out of scope (registered): p243's raw env-honour
(``_resolve_psql`` returns a set PG_BIN verbatim) is the P243
portability contract — pinned the other way by
``test_apply_script_portability_p243.l2`` ("env set → honoured"
byte-verbatim, the P215 default-parity doctrine) and not flagged
by the P295 self-audit.
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"

# the 12 loop-shape _psql members
THE_LOOP_MEMBERS = (
    "apply_p274_rung.py",
    "apply_p275_rung.py",
    "apply_p278_rung.py",
    "apply_p279_rung.py",
    "apply_p280_rung.py",
    "apply_p281_rung.py",
    "apply_p282_rung.py",
    "apply_p285_rung.py",
    "apply_p286_rung.py",
    "apply_p288_rung.py",
    "apply_p294_rung.py",
    "apply_p295_rung.py",
)

# the 4 _resolve members (the p244 family)
THE_RESOLVE_MEMBERS = (
    "apply_p244_rung.py",
    "apply_p245_rung.py",
    "apply_p249_rung.py",
    "apply_p251_rung.py",
)

# the sandbox-join members (the final exists() check)
THE_JOIN_MEMBERS = (
    "apply_p253_rung.py",
    "apply_p258_rung.py",
    "apply_p264_rung.py",
    "apply_p265_rung.py",
)


def _load(name: str) -> Any:
    """Import a scripts/ member as a fresh module (the f1b idiom —
    the spec loader, no sys.path pollution, no cache)."""
    spec = importlib.util.spec_from_file_location(
        f"p296_probe_{name.replace('.py', '')}", SCRIPTS / name
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _psql_dir(tmp_path: Path) -> Path:
    """A directory CONTAINING a psql file (the dual-tolerance join
    shape)."""
    d = tmp_path / "pg-bin-dir"
    d.mkdir(exist_ok=True)
    (d / "psql").write_text("#!/bin/sh\n", encoding="utf-8")
    return d


def _empty_dir(tmp_path: Path) -> Path:
    d = tmp_path / "pg-bin-empty"
    d.mkdir(exist_ok=True)
    return d


def _no_which(monkeypatch: pytest.MonkeyPatch) -> None:
    """Deterministic which: nothing on PATH (the refusal pins never
    depend on the host's own PATH)."""
    monkeypatch.setattr(shutil, "which", lambda _name: None)


def _no_which_subprocess(monkeypatch: pytest.MonkeyPatch) -> None:
    """The stamper's which is a subprocess — fake only the
    ``["which", "psql"]`` probe, delegate everything else."""
    real_run = subprocess.run

    class _Nothing:
        stdout = ""

    def _fake_run(argv: Any, *args: Any, **kwargs: Any) -> Any:
        if list(argv[:2]) == ["which", "psql"]:
            return _Nothing()
        return real_run(argv, *args, **kwargs)

    monkeypatch.setattr(subprocess, "run", _fake_run)


class TestTheStamperSeam:
    """c1 — the SHARED stamper's ``_psql_args`` (the seam every
    applier's stamp rides): the join is validated a FILE."""

    def test_c1a_an_empty_dir_answers_the_typed_refusal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        stamper = _load("_stamp_schema_rung.py")
        monkeypatch.setenv("PG_BIN", str(_empty_dir(tmp_path)))
        _no_which_subprocess(monkeypatch)
        with pytest.raises(SystemExit) as excinfo:
            stamper._psql_args()
        assert "psql not found" in str(excinfo.value), (
            "a directory LACKING psql never becomes the non-existent "
            "argv[0] — the P295 shape returned the phantom join and "
            "skipped both the which fallback and the typed refusal"
        )

    def test_c1b_a_dir_with_psql_resolves_the_join(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        stamper = _load("_stamp_schema_rung.py")
        monkeypatch.setenv("PG_BIN", str(_psql_dir(tmp_path)))
        args = stamper._psql_args()
        assert args[0] == str(_psql_dir(tmp_path) / "psql"), (
            "the dual tolerance holds: the directory convention "
            "resolves the join"
        )


class TestTheLoopShape:
    """c2 — the ``_psql`` settled shape (the p295 member, the
    family's newest): the dual-tolerant, is_file-validated chain."""

    def test_c2a_a_dir_with_psql_resolves_the_join(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        applier = _load("apply_p295_rung.py")
        d = _psql_dir(tmp_path)
        monkeypatch.setenv("PG_BIN", str(d))
        _no_which(monkeypatch)
        assert applier._psql() == str(d / "psql"), (
            "a directory-shaped PG_BIN resolves the JOIN (the "
            "stamper's own dual tolerance) — the P295 shape returned "
            "the DIRECTORY itself as argv[0]"
        )

    def test_c2b_an_empty_dir_answers_the_typed_refusal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        applier = _load("apply_p295_rung.py")
        monkeypatch.setenv("PG_BIN", str(_empty_dir(tmp_path)))
        _no_which(monkeypatch)
        with pytest.raises(SystemExit) as excinfo:
            applier._psql()
        assert excinfo.value.code == 2, (
            "a directory LACKING psql answers the typed exit-2 "
            "refusal — the P295 shape returned the directory as "
            "argv[0] (the untyped crash class)"
        )

    def test_c2c_the_binary_path_stays_first_class(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        applier = _load("apply_p295_rung.py")
        psql_file = tmp_path / "my-psql"
        psql_file.write_text("#!/bin/sh\n", encoding="utf-8")
        monkeypatch.setenv("PG_BIN", str(psql_file))
        _no_which(monkeypatch)
        assert applier._psql() == str(psql_file), (
            "the binary-path convention (the runbook shape) is "
            "unchanged"
        )


class TestTheResolveFamily:
    """c3 — the p244 family's ``_resolve`` (the dict-returning
    shape): the join is validated a FILE."""

    def test_c3a_an_empty_dir_answers_the_typed_refusal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        applier = _load("apply_p244_rung.py")
        monkeypatch.setenv("PG_BIN", str(_empty_dir(tmp_path)))
        _no_which(monkeypatch)
        with pytest.raises(SystemExit) as excinfo:
            applier._resolve()
        assert excinfo.value.code == 2, (
            "a directory LACKING psql answers the typed exit-2 "
            "refusal — the P295 shape returned the phantom join in "
            "the resolved dict"
        )

    def test_c3b_a_dir_with_psql_resolves_the_join(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        applier = _load("apply_p244_rung.py")
        d = _psql_dir(tmp_path)
        monkeypatch.setenv("PG_BIN", str(d))
        _no_which(monkeypatch)
        resolved = applier._resolve()
        assert resolved["psql"] == str(d / "psql"), (
            "the dual tolerance holds (the pre-P296 behavior)"
        )


class TestTheFamilySourcePins:
    """c4 — ONE convention across every seam (the f6-style source
    pins): every member carries the is_file-validated chain."""

    def test_c4a_the_loop_members_carry_the_is_file_chain(self) -> None:
        for name in THE_LOOP_MEMBERS:
            src = (SCRIPTS / name).read_text(encoding="utf-8")
            assert "cand.is_file()" in src, (
                f"{name}: the candidate is validated a FILE (a "
                f"directory never becomes argv[0])"
            )
            assert '(cand / "psql").is_file()' in src, (
                f"{name}: the dual-tolerant join is validated a FILE"
            )

    def test_c4b_the_resolve_members_validate_the_join(self) -> None:
        for name in THE_RESOLVE_MEMBERS:
            src = (SCRIPTS / name).read_text(encoding="utf-8")
            assert '(cand / "psql").is_file()' in src, (
                f"{name}: the join is validated a FILE before it "
                f"becomes the resolved binary"
            )

    def test_c4c_the_stamper_validates_the_join(self) -> None:
        src = (SCRIPTS / "_stamp_schema_rung.py").read_text(
            encoding="utf-8"
        )
        assert '(cand_path / "psql").is_file()' in src, (
            "the SHARED stamper's join is validated a FILE"
        )

    def test_c4d_the_join_members_validate_the_final_path(self) -> None:
        final_checks = {
            "apply_p253_rung.py": "if not Path(psql).is_file():",
            "apply_p258_rung.py": "if not Path(exe).is_file():",
            "apply_p264_rung.py": "if not Path(exe).is_file():",
            "apply_p265_rung.py": "if not Path(exe).is_file():",
        }
        for name, token in final_checks.items():
            src = (SCRIPTS / name).read_text(encoding="utf-8")
            assert token in src, (
                f"{name}: the finally-selected path is validated a "
                f"FILE (a directory named psql never passes the "
                f"final check)"
            )
