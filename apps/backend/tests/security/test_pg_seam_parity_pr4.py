"""PR-4/FIX-2 — the seam'd module-``_DSN`` family's parity pins
(P307/Wave A; the companion to ``test_pg_seam_resolution_pr4.py``).

The p215 ``_load_dsn_module`` idiom extended to the new family: each
module-constant DSN file (p226/p227/p236/p244) loaded FRESH under
the env unset answers the HISTORICAL DSN literal byte-identically
(the parity doctrine — the canonical sandbox's suite is green with
ZERO env exports, exactly as before the seam), and loaded under
``TEST_PG_HOST=<sentinel>`` answers the sentinel-bearing DSN (the
host segment replaced, the port + dbname + credentials untouched).

Plus the loader-hygiene pin (P307/F2a — the definitive run's own
live find): the p215 loader's finally arm once restored the MUTATED
snapshot, leaking ``TEST_PG_HOST=10.0.0.9`` into the process env
for every later test — inert while the knob's consumers were
import-time constants alone, LIVE the day the PR-4 runtime seams
landed (the leaked host flowed into the p244 machinery's psql argv;
the connection timed out). The pin loads the tree's OWN p215 module
fresh and asserts a probe load leaves the env exactly as it found
it.
"""

from __future__ import annotations

import importlib.util
import os
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from types import ModuleType

BACKEND = Path(__file__).resolve().parents[2]
P215 = BACKEND / "tests" / "security" / "test_host_adaptation_env_seams_p215.py"
SENTINEL_HOST = "10.0.0.9"  # p215's own probe sentinel — the never-routable class

# the module-`_DSN` family: file -> (constant name, the historical
# unset-env literal, the sentinel-bearing form's invariant fragments)
DSN_FILES: dict[str, tuple[str, str]] = {
    "tests/security/test_journal_year_tenancy_seal_p226.py": (
        "_DSN",
        "host=localhost port=5432 dbname=test_ledgersg_dev "
        "user=ledgersg password=ledgersg_secret_to_change",
    ),
    "tests/security/test_posting_txid_immutability_p227.py": (
        "_DSN",
        "host=localhost port=5432 dbname=test_ledgersg_dev "
        "user=ledgersg password=ledgersg_secret_to_change",
    ),
    "tests/security/test_journal_db_invariants_p236.py": (
        "_DSN",
        "host=localhost port=5432 dbname=test_ledgersg_dev "
        "user=ledgersg password=ledgersg_secret_to_change",
    ),
    "tests/security/test_schema_rung_history_p244.py": (
        "_DSN",
        "host=127.0.0.1 port=5432 dbname=ledgersg_dev "
        "user=ledgersg password=ledgersg_secret_to_change",
    ),
}


def _load_fresh(relpath: str, pg_host: str | None) -> ModuleType:
    """The p215 idiom (the REPAIRED shape): load the module fresh
    under the given TEST_PG_HOST, restoring the ORIGINAL env snapshot
    on the way out."""
    path = BACKEND / relpath
    original = dict(os.environ)
    env = dict(original)
    if pg_host is None:
        env.pop("TEST_PG_HOST", None)
        # P318/F(iii): the port knob pops with the host knob — a host
        # with TEST_PG_PORT set invalidated the "unset" premise (r1's
        # M-03 second leg)
        env.pop("TEST_PG_PORT", None)
    else:
        env["TEST_PG_HOST"] = pg_host
    os.environ.clear()
    os.environ.update(env)
    try:
        name = f"dsn_parity_pr4_{re.sub(r'[^a-z0-9]', '_', relpath)}_{pg_host or 'unset'}"
        spec = importlib.util.spec_from_file_location(name, path)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module
    finally:
        os.environ.clear()
        os.environ.update(original)


class TestTheDsnParityPr4:
    """The acceptance rule per file: unset-env byte-identical, the
    sentinel honored."""

    def test_the_family_table_is_the_seamd_dsn_set(self) -> None:
        """The parity table names exactly the four module-``_DSN``
        files of the PR-4 FIX-2 register (a fifth module-DSN file
        needs its row here)."""
        assert set(DSN_FILES) == {
            "tests/security/test_journal_year_tenancy_seal_p226.py",
            "tests/security/test_posting_txid_immutability_p227.py",
            "tests/security/test_journal_db_invariants_p236.py",
            "tests/security/test_schema_rung_history_p244.py",
        }

    def _parity(self, relpath: str, const: str, literal: str) -> None:
        # unset → the historical literal, byte-identical
        unset = _load_fresh(relpath, None)
        assert getattr(unset, const) == literal, (
            f"{relpath}'s {const} must be byte-identical to the "
            f"historical literal with TEST_PG_HOST unset — found "
            f"{getattr(unset, const)!r}"
        )
        # the sentinel → the host segment replaced, the rest intact
        set_mod = _load_fresh(relpath, SENTINEL_HOST)
        value = getattr(set_mod, const)
        assert value.startswith(f"host={SENTINEL_HOST} "), (
            f"{relpath}'s {const} must honor TEST_PG_HOST — found {value!r}"
        )
        # the literal's own remainder rides verbatim (the {db}
        # placeholder doctrine: the port + the rest untouched)
        assert value.endswith(literal.split(" ", 1)[1]), (
            f"{relpath}'s {const} must keep the remainder verbatim — "
            f"found {value!r}"
        )

    def test_p226_dsn_parity(self) -> None:
        relpath = "tests/security/test_journal_year_tenancy_seal_p226.py"
        const, literal = DSN_FILES[relpath]
        self._parity(relpath, const, literal)

    def test_p227_dsn_parity(self) -> None:
        relpath = "tests/security/test_posting_txid_immutability_p227.py"
        const, literal = DSN_FILES[relpath]
        self._parity(relpath, const, literal)

    def test_p236_dsn_parity(self) -> None:
        relpath = "tests/security/test_journal_db_invariants_p236.py"
        const, literal = DSN_FILES[relpath]
        self._parity(relpath, const, literal)

    def test_p244_dsn_parity(self) -> None:
        relpath = "tests/security/test_schema_rung_history_p244.py"
        const, literal = DSN_FILES[relpath]
        self._parity(relpath, const, literal)


class TestTheLoaderHygieneP307:
    """F2a — the p215 loader must not leak the probe host into the
    process env (the definitive run's live find: the leaked
    ``10.0.0.9`` flowed into the p244 machinery's runtime psql argv
    and the connection timed out)."""

    def test_the_p215_loader_restores_the_original_env(self) -> None:
        # load the tree's OWN p215 module fresh (the collected module
        # stays the collected module)
        name = "p215_loader_probe_pr4"
        spec = importlib.util.spec_from_file_location(name, P215)
        assert spec is not None and spec.loader is not None
        p215 = importlib.util.module_from_spec(spec)
        sys.modules[name] = p215
        spec.loader.exec_module(p215)

        relpath = "tests/security/test_journal_year_tenancy_seal_p226.py"
        # P308/Wave C (the audit's F-3): the pin must hold under the
        # EXPORT posture too (the docker stack_test and the z-mirror
        # runner both export TEST_PG_HOST) — the honest assertion is
        # after == before with the AMBIENT value included (the
        # repaired loader restores the ORIGINAL env, ambient host
        # and all). The popped-snapshot form false-RED'd the very
        # posture the seam exists to serve.
        before = dict(os.environ)
        p215._load_dsn_module(relpath, SENTINEL_HOST)
        after = dict(os.environ)
        assert after == before, (
            "the p215 loader must leave the process env exactly as "
            "it found it (P307/F2a — the finally arm restores the "
            "ORIGINAL snapshot, the ambient TEST_PG_HOST included — "
            "never the mutated one)"
        )
