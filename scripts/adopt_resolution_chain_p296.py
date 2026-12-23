#!/usr/bin/env python3
"""P296/Wave C — the resolution chain's one convention: the
adoption driver (the P295 Wave-F idiom — a one-shot, pre-checked,
loudly-failing codemod; never a silent skip).

ONE convention across every seam (the L-1b doctrine completed):
the dual-tolerant, is_file-validated chain. PG_BIN may be the psql
BINARY path or the DIRECTORY containing it; the finally-selected
path is validated a FILE — a directory (or a non-existent join)
never becomes argv[0]; the chain falls to the next candidate and
ends in the typed refusal.

- the 12 loop-shape ``_psql`` members: the exists() hole closes
  (a directory-shaped PG_BIN resolved the directory itself);
- the 4 ``_resolve`` members (the p244 family) + the SHARED
  stamper: the join gains the is_file check (a directory lacking
  psql returned a phantom path, skipping which AND the refusal);
- p253/p258/p264/p265 (the sandbox-join members): the final
  exists() tightens to is_file().

Out of scope (registered): p243's raw env-honour is the P243
portability contract (l2-pinned byte-verbatim honour).
"""

from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent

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
THE_RESOLVE_MEMBERS = (
    "apply_p244_rung.py",
    "apply_p245_rung.py",
    "apply_p249_rung.py",
    "apply_p251_rung.py",
)
THE_JOIN_MEMBERS = (
    "apply_p253_rung.py",
    "apply_p258_rung.py",
    "apply_p264_rung.py",
    "apply_p265_rung.py",
)

OLD_LOOP = '''    for candidate in (
        os.environ.get("PG_BIN", ""),
        shutil.which("psql") or "",
    ):
        if candidate and Path(candidate).exists():
            return candidate
'''
NEW_LOOP = '''    for candidate in (
        os.environ.get("PG_BIN", ""),
        shutil.which("psql") or "",
    ):
        if not candidate:
            continue
        cand = Path(candidate)
        if cand.is_file():
            return str(cand)
        # P296/C (the L-1b doctrine completed — one convention
        # across every seam): a DIRECTORY-shaped PG_BIN resolves
        # the join (the stamper's own dual tolerance), and every
        # finally-selected path is validated a FILE — a directory
        # never becomes argv[0], a phantom join never skips the
        # which fallback and the typed refusal
        if cand.is_dir() and (cand / "psql").is_file():
            return str(cand / "psql")
'''

OLD_RESOLVE = '''        elif cand.is_dir():
            psql_bin = str(cand / "psql")
'''
NEW_RESOLVE = '''        # P296/C: the join is validated a FILE (a directory
        # lacking psql falls through to which — never a phantom
        # path that skips both the fallback and the typed refusal)
        elif cand.is_dir() and (cand / "psql").is_file():
            psql_bin = str(cand / "psql")
'''

OLD_STAMPER = '''        elif cand_path.is_dir():
            psql = str(cand_path / "psql")
'''
NEW_STAMPER = '''        # P296/C: the join is validated a FILE (a directory
        # lacking psql falls through to which psql — never a
        # phantom path that skips both the fallback and the typed
        # refusal)
        elif cand_path.is_dir() and (cand_path / "psql").is_file():
            psql = str(cand_path / "psql")
'''

JOIN_CHECKS = {
    "apply_p253_rung.py": "if not Path(psql).exists():",
    "apply_p258_rung.py": "if not Path(exe).exists():",
    "apply_p264_rung.py": "if not Path(exe).exists():",
    "apply_p265_rung.py": "if not Path(exe).exists():",
}


def _swap(path: Path, old: str, new: str) -> None:
    src = path.read_text(encoding="utf-8")
    n = src.count(old)
    if n != 1:
        raise SystemExit(
            f"[adopt_resolution_chain_p296] {path.name}: expected "
            f"exactly 1 occurrence of the old block, found {n} — "
            f"the pre-check failed loudly (never a silent skip)"
        )
    path.write_text(src.replace(old, new), encoding="utf-8")
    print(f"[adopt_resolution_chain_p296] {path.name}: adopted")


def main() -> None:
    for name in THE_LOOP_MEMBERS:
        _swap(SCRIPTS / name, OLD_LOOP, NEW_LOOP)
    for name in THE_RESOLVE_MEMBERS:
        _swap(SCRIPTS / name, OLD_RESOLVE, NEW_RESOLVE)
    _swap(SCRIPTS / "_stamp_schema_rung.py", OLD_STAMPER, NEW_STAMPER)
    for name, old_check in JOIN_CHECKS.items():
        new_check = old_check.replace(".exists()", ".is_file()")
        _swap(SCRIPTS / name, old_check, new_check)
    print(
        "[adopt_resolution_chain_p296] 17 members + the stamper "
        "adopted — one convention across every seam"
    )


if __name__ == "__main__":
    main()
