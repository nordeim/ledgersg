"""P309 — the gate's own scope completion (the P308 register's
blind-spot rows, implemented at their measured shapes).

The wave's thesis: the P308 register named the AST gate's scope
rows exactly — "the scripts/ tree …; the env-read exemption can
swallow a DSN-shaped default; the bin FILE form outside the
default position" and "the f-string DSN blind spot" — and this
wave implements each one:

* **Wave A** (the gate's rule 5 + the exemption's own doctrine):
  rule 5 flags the bin FILE form (the sandbox psql binary
  literal OUTSIDE a default position — the p294 ``or``-arm was
  the single live offender, RED observed before the fix); the
  seam-call exemption extends to the fallback argument
  (``args[0]`` — the docstring-vs-code mismatch the fresh-eyes
  F-5 caught) while the env-read exemption NARROWS (a DSN-shaped
  default is no longer swallowed — the registered row closed);
  the p294 ``or``-arm itself now rides ``psql_binary``.
* **Wave B** (the blind-spot containment pins — this file): the
  f-string DSN inventory pin (the tests tree's ``host=``-bearing
  JoinedStr inventory is EXACTLY the sanctioned set — a new
  f-string DSN site answers RED until seamed or justified) and
  the scripts/ PGHOST family doctrine pin (the 29-site family's
  value-coherence — the app's own defaults, byte-uniform
  loopback; NOT a gate-scope extension, the register's own
  distinction made standing).
* **Wave C** (the fresh-eyes F-4 residue): the three ``_env()``
  helpers normalize a present-but-EMPTY ambient ``PGHOST`` —
  ``setdefault`` only fills absent keys, so an exported-empty
  ``PGHOST=""`` survived untouched; the spawned scripts would
  get the libpq socket-dir retarget the empty-knob doctrine
  forbids (the spawn-side twin of the P308 ``TEST_PG_HOST``
  normalization).

The never-weaken rider: the gate source itself must carry rule
5's register (the ``BIN_FILE_PREFIX`` constant — the t3 pattern
from P308's own gate-source pin).
"""

from __future__ import annotations

import ast
import importlib
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pytest import MonkeyPatch

BACKEND = Path(__file__).resolve().parents[2]
TESTS = BACKEND / "tests"
REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"

GATE = "tests/security/test_no_unseamed_host_literals_pr4.py"

# Wave B1 — the sanctioned f-string DSN inventory (measured at
# HEAD before this wave: exactly two sites, each with its own
# justification — the blind spot is invisible to the gate's
# four constant rules, so the containment pin holds the
# inventory).
F_STRING_DSN_SANCTIONED = {
    "tests/test_db_conn.py": (
        "the app-lane diagnostic's own f-string DSN (the DB_HOST "
        "read — the file's own pin documents its sanctioned shape)"
    ),
    "tests/security/test_pg_seam_parity_pr4.py": (
        "the parity pin's own assertion f-string "
        "(f\"host={SENTINEL_HOST} \" — assertion data)"
    ),
}

# Wave C — the three machinery files whose _env() dicts hand the
# spawned scripts their PGHOST.
ENV_DICT_FILES = [
    "tests/security/test_migration_machinery_p285.py",
    "tests/security/test_migration_machinery_tail_p286.py",
    "tests/security/test_migration_machinery_visibility_p287.py",
]


def _walk_joined_str_host_sites(tree: ast.Module) -> list[tuple[int, str]]:
    """Every JoinedStr carrying a Constant part with a ``host=``
    prefix-class shape — the f-string DSN construction sites."""
    sites: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            for part in node.values:
                if (
                    isinstance(part, ast.Constant)
                    and isinstance(part.value, str)
                    and "host=" in part.value
                ):
                    sites.append((node.lineno, part.value))
                    break
    return sites


def _pghost_fallbacks(tree: ast.Module) -> list[str]:
    """Every fallback Constant of an ``os.environ.get("PGHOST",
    <default>)`` call (the spawn-side family's own defaults)."""
    fallbacks: list[str] = []
    for parent in ast.walk(tree):
        if not isinstance(parent, ast.Call):
            continue
        func = parent.func
        if not (
            isinstance(func, ast.Attribute)
            and func.attr == "get"
            and isinstance(func.value, ast.Attribute)
            and func.value.attr == "environ"
            and isinstance(func.value.value, ast.Name)
            and func.value.value.id == "os"
        ):
            continue
        if len(parent.args) < 2:
            continue
        knob, default = parent.args[0], parent.args[1]
        if (
            isinstance(knob, ast.Constant)
            and knob.value == "PGHOST"
            and isinstance(default, ast.Constant)
            and isinstance(default.value, str)
        ):
            fallbacks.append(default.value)
    return fallbacks


class TestTheFStringDsnContainmentP309:
    """Wave B1 — the f-string blind spot's containment pin: the
    tests tree's f-string DSN inventory is EXACTLY the sanctioned
    set (the gate's four constant rules never see a JoinedStr —
    this pin sees them all)."""

    def test_the_f_string_dsn_inventory_is_the_sanctioned_set(self) -> None:
        inventory: dict[str, list[tuple[int, str]]] = {}
        for path in TESTS.rglob("*.py"):
            rel = str(path.relative_to(BACKEND))
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError:
                # the gate's own parse-guard doctrine: a
                # syntax-broken file is the GATE's offender, not
                # this pin's (it carries no inventory rows).
                continue
            sites = _walk_joined_str_host_sites(tree)
            if sites:
                inventory[rel] = sites
        assert set(inventory) == set(F_STRING_DSN_SANCTIONED), (
            "the f-string DSN inventory must be EXACTLY the "
            "sanctioned set (a new f-string DSN construction site "
            "is invisible to the gate's constant rules — seam it or "
            "register its sanction here): found "
            f"{sorted(set(inventory) - set(F_STRING_DSN_SANCTIONED))}"
        )


class TestTheScriptsPghostFamilyDoctrineP309:
    """Wave B2 — the scripts/ tree's PGHOST fallback family: the
    APP's own defaults (the spawned-script contract the seam
    family feeds via the PGHOST env dict), NOT test fixtures —
    the gate's scope stays the tests tree by the PR-4's own
    design; this pin holds the family's value-coherence so a
    drifted fallback (a stray ``localhost``, a typo'd
    ``127.0.0.2``) answers RED."""

    def test_the_scripts_pghost_fallbacks_are_canonical_loopback(self) -> None:
        files = sorted(SCRIPTS.rglob("*.py"))
        assert files, "the scripts tree must exist (the repo's own layout)"
        total = 0
        drifted: list[str] = []
        for path in files:
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            for value in _pghost_fallbacks(tree):
                total += 1
                if value != "127.0.0.1":
                    drifted.append(
                        f"{path.relative_to(REPO)} -> {value!r}"
                    )
        assert total >= 1, (
            "the spawned-script PGHOST contract must exist (the "
            "era/apply family reads os.environ.get('PGHOST', ...) — "
            "the family's disappearance is itself a doctrine change"
        )
        assert drifted == [], (
            "every scripts/ PGHOST fallback must be the canonical "
            "loopback '127.0.0.1' (the app's own byte-uniform "
            "defaults — a drifted fallback splits the spawned-script "
            "family's contract): " + ", ".join(drifted)
        )


class TestTheEmptyPghostAmbientP309:
    """Wave C — the empty-knob doctrine's spawn-side twin: a
    present-but-EMPTY ambient ``PGHOST`` survives ``setdefault``
    (only absent keys are filled); the ``_env()`` dicts must
    normalize it to the seam value (never the libpq socket-dir
    silent retarget on the spawn lane)."""

    def test_the_env_dict_normalizes_an_empty_ambient_pg_host(
        self, monkeypatch: MonkeyPatch
    ) -> None:
        mp = monkeypatch
        mp.delenv("TEST_PG_HOST", raising=False)
        mp.setenv("PGHOST", "")
        # P310/F2 (the fresh-eyes A-1 row): the enforced module set
        # DERIVES from ENV_DICT_FILES — the declared list and the
        # enforced list can never silently diverge (a 4th _env() file
        # joins the declaration AND the pin at once).
        assert len(ENV_DICT_FILES) == 3, (
            "the _env() family grew — extend ENV_DICT_FILES (the "
            "declaration IS the pin's enforced set since P310)"
        )
        mod_names = [p[:-3].replace("/", ".") for p in ENV_DICT_FILES]
        for mod_name in mod_names:
            mod = importlib.import_module(mod_name)
            env = mod._env()
            assert env["PGHOST"] == "127.0.0.1", (
                f"an exported-EMPTY ambient PGHOST must normalize to "
                f"the seam value (the fresh-eyes F-4 — setdefault only "
                f"fills absent keys; the spawned scripts would get the "
                f"libpq socket-dir retarget): {mod_name} answered "
                f"{env['PGHOST']!r}"
            )


class TestTheGateRuleFiveRegisterP309:
    """The never-weaken doctrine's own pin (the t3 pattern): the
    gate source itself carries rule 5's register (the
    ``BIN_FILE_PREFIX`` constant) — the bin FILE form stays a
    standing rule."""

    def test_the_gate_carries_the_bin_file_rule(self) -> None:
        src = (BACKEND / GATE).read_text(encoding="utf-8")
        assert "BIN_FILE_PREFIX" in src, (
            "the gate's rule 5 (the bin FILE form — the sandbox psql "
            "binary literal outside a default position) must stay a "
            "standing rule (the never-weaken doctrine)"
        )
        assert 'value.startswith(BIN_FILE_PREFIX)' in src, (
            "rule 5's classification must ride the live walk (the "
            "single-pass O(n) form — never a re-walk)"
        )
