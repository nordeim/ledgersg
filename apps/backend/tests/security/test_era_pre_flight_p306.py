"""P306/Wave B TDD module — the CON-M2 FROM-version residual's
FROM-aware era gate (the P305-registered doctrine-class row; the
P305 plan's documented adoption trap is the constraint this design
honors).

The family census at P306: 13 era scripts (``apply_p227_bodies.py`` +
``apply_p228``–``apply_p243`` — rungs v1.2.70 through v1.2.82) still
lack the ordered-history pre-flight the 20 post-P244 members ride:
the era scripts re-run their DDL unconditionally (the idempotent
no-op) and check a POST-apply census allow-list — a wrong-baseline
volume receives the DDL BEFORE the census aborts (the CON-M2
residual the register has carried since its wave-2 verdict).

The adoption trap (the P305 plan's §0, re-validated this session):
the shared ``_rung_pre_flight`` gate VERBATIM would REFUSE genuine
pre-v1.2.83 baselines — it classifies "the core schema present + the
rung ledger absent" as a DAMAGED held volume → ``refused`` → exit 1 —
breaking the exact pre-.83 upgrade paths the era scripts exist to
serve. The FROM-aware design's answer: that state is a PRE-LEDGER
volume (a legitimate era baseline, never damage) whose era membership
the CENSUS FROM-pair decides — pre-checked BEFORE the DDL.

The FROM-pair chain (the schema file's own rung comments — the
single source of truth, never DEPLOYMENT's drifted ladder): the
v1.2.54-era census holds 42/141 through v1.2.77; p239 (v1.2.78)
moves 42/141 → 43/144 (ONE table + THREE policies); p240 (v1.2.79)
→ 44/147; p241 (v1.2.80) → 45/150; p242/p243 hold 45/150; the ledger
itself lands at the P244 rung (v1.2.83) moving the census to 46/151
— so ANY ledger-bearing volume is ≥ .83 and ANY era rung is
already-ahead against it.

The verdict vocabulary (the era gate's own, documented alongside the
shared gate's in the module's docstring):
  "already-ahead" — the ledger is present (the volume is at/above
                    the ledger's own FROM v1.2.83) OR the census
                    reads strictly above the rung's era (both dims);
  "fresh-boot"    — no core schema (the blank canvas is the full
                    schema load's path);
  "proceed"       — a pre-ledger volume whose census reads one of the
                    script's FROM_PAIRS (the genuine awaiting
                    baseline or the idempotent re-run shape);
  "refused"       — the typed CENSUS DRIFT exit BEFORE the DDL (a
                    volume neither of this era nor era-ahead), a
                    malformed census read, or any failed probe
                    (fail-closed).
"""

from __future__ import annotations

import os
import sys
import types
from pathlib import Path
from typing import Any

import pytest

import tests._pg_seams as _pg_seams  # PR-4/FIX-2 (P307/Wave A): the seam family

REPO_ROOT = Path(__file__).resolve().parents[4]
SCRIPTS_DIR = REPO_ROOT / "scripts"
PRE_FLIGHT = SCRIPTS_DIR / "_rung_pre_flight.py"

# the 13 era scripts (the P305/P306 inventory — grep -L answers the
# same set): the pre-P244 family the FROM-aware gate serves
ERA_SCRIPTS = (
    "apply_p227_bodies.py",
    "apply_p228_rung.py",
    "apply_p229_rung.py",
    "apply_p231_rung.py",
    "apply_p232_rung.py",
    "apply_p233_rung.py",
    "apply_p235_rung.py",
    "apply_p236_rung.py",
    "apply_p239_rung.py",
    "apply_p240_rung.py",
    "apply_p241_rung.py",
    "apply_p242_rung.py",
    "apply_p243_rung.py",
)


def _load_gate(tag: str) -> Any:
    """The P295 idiom — the shared module loaded under a unique name."""
    import importlib.util

    name = f"rung_pre_flight_p306_{tag}"
    spec = importlib.util.spec_from_file_location(name, str(PRE_FLIGHT))
    assert spec is not None and spec.loader is not None
    mod: Any = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _psql_fake(
    responses: list[tuple[str, int, str, str]],
) -> types.SimpleNamespace:
    """The P293 double — each response is (needle, rc, stdout, stderr)
    matched by substring on the last command argument (the SQL)."""

    def _run_double(cmd: Any, *a: Any, **kw: Any) -> Any:  # noqa: ANN002, ANN003
        sql = str(cmd[-1])
        for needle, rc, out, err in responses:
            if needle in sql:
                return types.SimpleNamespace(
                    returncode=rc, stdout=out, stderr=err
                )
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    return types.SimpleNamespace(run=_run_double)


_LEDGER_OK = [("schema_rung_history", 0, "1.2.83\n1.2.101\n", "")]
_NO_LEDGER = [(
    "schema_rung_history", 1, "",
    'ERROR:  relation "core.schema_rung_history" does not exist, '
    "readying the namespace probe (42P01)",
)]
_PRE_LEDGER_BASE = _NO_LEDGER + [
    ("pg_namespace", 0, "1\n", ""),
]


class TestTheEraGateVerdictsP306:
    """The FROM-aware verdict matrix — the trap-honoring pins (a
    genuine pre-ledger baseline is NEVER refused as damaged)."""

    def test_t1_the_module_carries_the_era_gate(self) -> None:
        """t1 (RED before Wave B/B1): the shared module carries the
        FROM-aware era gate — ``era_gated_databases`` +
        ``LEDGER_FROM_VERSION`` (the v1.2.83 rung that created the
        ledger — the design's cornerstone)."""
        src = PRE_FLIGHT.read_text(encoding="utf-8")
        assert "def era_gated_databases(" in src, (
            "the shared module gains the FROM-aware era gate (the "
            "CON-M2 residual's closure)"
        )
        assert 'LEDGER_FROM_VERSION = "1.2.83"' in src, (
            "the ledger's own FROM version (the P244 rung) is the "
            "era gate's cornerstone constant"
        )
        mod = _load_gate("t1")
        assert hasattr(mod, "era_gated_databases")
        assert mod.LEDGER_FROM_VERSION == "1.2.83"

    def test_t2_the_ledger_bearing_volume_is_already_ahead(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t2: a volume whose ledger read SUCCEEDS (the table exists)
        is at/above v1.2.83 — any era rung (≤ v1.2.82) answers
        already-ahead (the ledger-ahead skip; the DDL must not run)."""
        mod = _load_gate("t2")
        monkeypatch.setattr(mod, "subprocess", _psql_fake(_LEDGER_OK))
        verdict = mod.era_pre_flight_gate(
            "ledgersg_dev", "/usr/bin/psql", {"PGPASSWORD": "x"},
            "127.0.0.1", "postgres", "1.2.71", "p306_t2", ((42, 141),),
        )
        assert verdict == "already-ahead"

    def test_t3_the_no_core_volume_is_fresh_boot(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t3: a volume with no core schema at all (the blank canvas)
        answers fresh-boot — the family convention (the caller's own
        doctrine decides; the blank canvas is the full schema
        load's path)."""
        mod = _load_gate("t3")
        monkeypatch.setattr(
            mod, "subprocess", _psql_fake(_NO_LEDGER + [("pg_namespace", 0, "0\n", "")])
        )
        verdict = mod.era_pre_flight_gate(
            "scratch", "/usr/bin/psql", {"PGPASSWORD": "x"},
            "127.0.0.1", "postgres", "1.2.71", "p306_t3", ((42, 141),),
        )
        assert verdict == "fresh-boot"

    def test_t4_the_pre_ledger_from_pair_volume_proceeds(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t4 — THE trap-honoring pin: a PRE-LEDGER volume (the core
        schema present + the ledger absent — the exact state the
        shared gate REFUSES as damaged) whose census reads the era's
        FROM-pair answers PROCEED. The genuine pre-v1.2.83 baseline
        is never refused; the DDL may run."""
        mod = _load_gate("t4")
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake(_PRE_LEDGER_BASE + [("pg_policies", 0, "42/141\n", "")]),
        )
        verdict = mod.era_pre_flight_gate(
            "held81", "/usr/bin/psql", {"PGPASSWORD": "x"},
            "127.0.0.1", "postgres", "1.2.71", "p306_t4", ((42, 141),),
        )
        assert verdict == "proceed", (
            "a genuine pre-ledger era baseline PROCEEDS (the adoption "
            "trap honored — never the shared gate's damaged-volume "
            "refusal)"
        )

    def test_t5_the_era_ahead_census_skips(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t5: a pre-ledger volume whose census reads strictly ABOVE
        the rung's own era (both dims) answers already-ahead — the
        era-wise supersession (the volume is newer than this rung;
        the typed skip, never the DDL)."""
        mod = _load_gate("t5")
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake(_PRE_LEDGER_BASE + [("pg_policies", 0, "45/150\n", "")]),
        )
        verdict = mod.era_pre_flight_gate(
            "held81", "/usr/bin/psql", {"PGPASSWORD": "x"},
            "127.0.0.1", "postgres", "1.2.71", "p306_t5", ((42, 141),),
        )
        assert verdict == "already-ahead"

    def test_t6_the_wrong_baseline_census_refuses_before_the_ddl(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t6 — the CON-M2 residual's own closure: a pre-ledger
        volume whose census reads NEITHER the FROM-pair NOR an
        era-ahead shape (below the era, or a mixed pairing) answers
        the typed CENSUS DRIFT refusal — BEFORE the DDL (the volume
        that would previously receive the DDL before aborting now
        aborts before mutation)."""
        mod = _load_gate("t6")
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake(_PRE_LEDGER_BASE + [("pg_policies", 0, "41/137\n", "")]),
        )
        verdict = mod.era_pre_flight_gate(
            "wrong", "/usr/bin/psql", {"PGPASSWORD": "x"},
            "127.0.0.1", "postgres", "1.2.71", "p306_t6", ((42, 141),),
        )
        assert verdict == "refused", (
            "a below-era (or mismatched) census answers the typed "
            "drift refusal before the DDL"
        )

    def test_t6b_the_mixed_pairing_refuses_fail_closed(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t6b: the fresh-eyes' counterexample — a MIXED pairing
        (tables above the era, policies below: the (44,141) shape)
        answers the typed refusal, never a tuple-comparison
        'already-ahead' that would mask a damaged volume while
        skipping the DDL."""
        mod = _load_gate("t6b")
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake(_PRE_LEDGER_BASE + [("pg_policies", 0, "44/141\n", "")]),
        )
        verdict = mod.era_pre_flight_gate(
            "mixed", "/usr/bin/psql", {"PGPASSWORD": "x"},
            "127.0.0.1", "postgres", "1.2.71", "p306_t6b", ((42, 141),),
        )
        assert verdict == "refused", (
            "the mixed pairing (tables up, policies down) is drift — "
            "the fail-closed refusal, never a masked skip"
        )

    def test_t7_the_live_ledger_bearing_pair_answers_exit_3(
        self,
    ) -> None:
        """t7 (the live behavioral pin): ``era_gated_databases`` over
        the live ledger-bearing pair (both carry v1.2.101) with an era
        rung answers the typed all-ahead exit 3 — the DDL is skipped
        on both (the era scripts' re-run posture against a current
        tree: the typed no-op, never the DDL)."""
        mod = _load_gate("t7")
        # P339/A1: ride the dual-tolerant seam (the documented recipe
        # exports PG_BIN as the DIRECTORY) and the owner-credential seam.
        psql = _pg_seams.psql_binary(
            "/home/z/my-project/pg/root/usr/lib/postgresql/17/bin/psql"
        )
        if psql is None or not Path(psql).exists():
            pytest.skip(f"the sandbox rootless psql is absent ({psql})")
        env = dict(os.environ)
        env["PGPASSWORD"] = _pg_seams.owner_password()
        with pytest.raises(SystemExit) as excinfo:
            mod.era_gated_databases(
                ["ledgersg_dev", "test_ledgersg_dev"],
                psql,
                env,
                # PR-4/FIX-2 (P307/Wave A): t7's LIVE host rides the
                # TEST_PG_HOST seam — the socket-host class (V-5) this
                # pin was born failing on; unset answers the historical
                # 127.0.0.1 default byte-identically.
                _pg_seams.pg_test_host(),
                "ledgersg",
                "1.2.71",
                "p306_t7",
                ((42, 141),),
            )
        assert excinfo.value.code == 3, (
            "the all-ahead run answers the typed exit 3"
        )

    def test_t8_the_strict_census_parser_is_fail_closed(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """t8: the census parser is strict (a single ``N/M`` line) —
        any other shape answers the typed refusal naming the raw
        output, never an unhandled ValueError (the family's own
        malformed-row precedent)."""
        mod = _load_gate("t8")
        monkeypatch.setattr(
            mod,
            "subprocess",
            _psql_fake(_PRE_LEDGER_BASE + [("pg_policies", 0, "garbage\n", "")]),
        )
        verdict = mod.era_pre_flight_gate(
            "odd", "/usr/bin/psql", {"PGPASSWORD": "x"},
            "127.0.0.1", "postgres", "1.2.71", "p306_t8", ((42, 141),),
        )
        assert verdict == "refused", (
            "a malformed census answer refuses fail-closed (never an "
            "unhandled parse)"
        )


class TestTheEraAdoptionP306:
    """The 13 era scripts ride the FROM-aware gate before their DDL
    (the P295 f2 idiom — the gate call + the constants + the
    call-precedes-DDL ordering)."""

    @pytest.mark.parametrize("script", ERA_SCRIPTS)
    def test_t9_the_script_carries_the_gate_and_constants(
        self, script: str
    ) -> None:
        src = (SCRIPTS_DIR / script).read_text(encoding="utf-8")
        assert "era_gated_databases(" in src, (
            f"{script} must ride the FROM-aware era gate (the CON-M2 "
            "residual's family-wide closure)"
        )
        assert "RUNG_VERSION" in src, (
            f"{script} must carry the one version constant (the "
            "single source of truth — the P295 f2 idiom)"
        )
        assert "FROM_PAIRS" in src, (
            f"{script} must carry its era's census FROM-pairs (the "
            "schema file's own rung-comment chain)"
        )

    @pytest.mark.parametrize("script", ERA_SCRIPTS)
    def test_t10_the_gate_precedes_the_ddl(self, script: str) -> None:
        """The ordering pin (the CON-M2 residual's own demand): the
        gate call precedes the DB loop that drives the DDL — the
        runtime ordering (the era family's two shapes: the main()-
        style scripts gate before ``for db in dbs:``; the apply()-
        style scripts gate in ``__main__`` before ``for name in
        _dbs: apply(name)``). The loop must iterate the GATED list,
        never the raw DBS — the wrong-baseline volume aborts before
        any mutation."""
        src = (SCRIPTS_DIR / script).read_text(encoding="utf-8")
        # the CALL site (the import line carries no parenthesis)
        gate_idx = src.index("era_gated_databases(")
        loop_markers = [
            m for m in (
                "for db in dbs:", "for name in _dbs:",
                "for db in _gated:",
            ) if m in src
        ]
        assert loop_markers, (
            f"{script}: the DDL loop iterates a gated list (the gate's "
            "verdict governs which databases the DDL touches)"
        )
        first_loop = min(src.index(m) for m in loop_markers)
        assert gate_idx < first_loop, (
            f"{script}: the era gate call precedes the DDL-driving "
            "loop (the wrong-baseline volume aborts BEFORE mutation)"
        )
        # the raw DBS never drives the DDL directly anymore
        assert "for db in DBS:" not in src and "for name in DBS:" not in src, (
            f"{script}: the DDL loop must ride the gate's filtered "
            "list, never the ungated DBS tuple"
        )


class TestTheP241AllowListWidening:
    """The fresh-eyes design audit's HIGH finding #1: p241's own
    post-apply census gate demands ``48/157`` STRICTLY — the CON-M2
    class live TODAY on the 48/158 current tree (the script runs the
    DDL then aborts on its own gate). The widening mirrors p243's
    P263/P298 treatment."""

    def test_t11_p241_admits_the_current_era_census(self) -> None:
        src = (SCRIPTS_DIR / "apply_p241_rung.py").read_text(encoding="utf-8")
        assert '"45/150"' in src and '"48/157"' in src and '"48/158"' in src, (
            "apply_p241_rung's census allow-list admits the era FROM-"
            "pair (45/150), the P298-era tree (48/157), AND the "
            "current tree (48/158) — the p243 treatment"
        )


class TestTheConstantsValuePinsP307:
    """P307/C4 (the fresh-eyes audit's LOW #11): t9 pins the 13 era
    scripts' ``RUNG_VERSION``/``FROM_PAIRS`` constants by NAME-
    presence only — a future constants edit would pass the suite
    while silently refusing genuine baselines. The value-pins close
    that: each script's constants equal the schema file's own
    rung-comment chain values, and the version itself appears in the
    chain (the linkage the derivation rode)."""

    CHAIN = {
        "apply_p227_bodies.py": ("1.2.70", ((42, 141),)),
        "apply_p228_rung.py": ("1.2.71", ((42, 141),)),
        "apply_p229_rung.py": ("1.2.72", ((42, 141),)),
        "apply_p231_rung.py": ("1.2.73", ((42, 141),)),
        "apply_p232_rung.py": ("1.2.74", ((42, 141),)),
        "apply_p233_rung.py": ("1.2.75", ((42, 141),)),
        "apply_p235_rung.py": ("1.2.76", ((42, 141),)),
        "apply_p236_rung.py": ("1.2.77", ((42, 141),)),
        "apply_p239_rung.py": ("1.2.78", ((42, 141), (43, 144))),
        "apply_p240_rung.py": ("1.2.79", ((43, 144), (44, 147))),
        "apply_p241_rung.py": ("1.2.80", ((44, 147), (45, 150))),
        "apply_p242_rung.py": ("1.2.81", ((45, 150),)),
        "apply_p243_rung.py": ("1.2.82", ((45, 150),)),
    }

    def test_t12_the_chain_covers_every_era_script(self) -> None:
        assert set(self.CHAIN) == set(ERA_SCRIPTS), (
            "the value-pin chain and the era-scripts inventory must "
            "name the same 13 scripts (a new era script needs its row)"
        )

    @pytest.mark.parametrize("script", ERA_SCRIPTS)
    def test_t13_the_constants_equal_the_chain(self, script: str) -> None:
        version, pairs = self.CHAIN[script]
        src = (SCRIPTS_DIR / script).read_text(encoding="utf-8")
        assert f'RUNG_VERSION = "{version}"' in src, (
            f"{script}: RUNG_VERSION must equal the schema chain value "
            f"{version} — a constants edit that would silently refuse "
            f"genuine baselines answers this RED row instead"
        )
        assert f"FROM_PAIRS = {pairs!r}" in src, (
            f"{script}: FROM_PAIRS must equal the era census pairs "
            f"{pairs!r} (the schema file's own rung-comment chain)"
        )
        # the chain linkage: the version itself appears in the schema
        # file's rung comments (the source the derivation rode)
        schema = (
            REPO_ROOT / "apps" / "backend" / "database_schema.sql"
        ).read_text(encoding="utf-8")
        assert f"v{version}" in schema, (
            f"{script}: the version {version} must appear in "
            "database_schema.sql's rung-comment chain"
        )
