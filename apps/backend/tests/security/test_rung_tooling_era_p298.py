"""P298 — the rung-tooling era honesty (Wave C, the M-02 family:
reports `2026-12-23_2` M-02 / `_3` M2 / `_4` M-02 / `_7` M-01).

The pre-fix posture (validated at source by every report):
1. ``apply_p243_rung.py``'s post-apply census gate accepted only
   ``{"45/150", "48/157"}`` — a v1.2.101-tree re-run (the idempotent
   riders' no-op) answered a FALSE ``CENSUS DRIFT`` and exit 1.
2. The pre-P244 scripts (p228..p242) carried ``PSQL =
   "/home/z/my-project/pg/..."`` as a hard absolute — only the author
   sandbox resolved; any other host answered "No such file".
3. p288/p294 kept their inline pre-flight gates while 17 siblings
   rode the shared ``_rung_pre_flight`` module (the P295/Wave-F1
   canonical shape) — the audit's "the shared-module adoption gap".

The pins below are the source-level guards (the d3 idiom — the
standing family convention): the allow-list covers the current era's
48/158 pair, every apply script resolves psql through the fallback
chain, and the whole family rides the shared module.
"""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SCRIPTS = REPO / "scripts"

# every apply_p*_rung.py member of the family
APPLY_SCRIPTS = sorted(SCRIPTS.glob("apply_p*_rung.py"))


class TestTheCensusEraPinsP298:
    def test_c1_the_p243_allow_list_covers_the_current_era(self) -> None:
        """RED on the unfixed tree: the allow-list must admit the
        P285+ current-tree read (48/158) — the same era-aware
        rationale that admitted 48/157 at P263 (a current-DB re-run
        is the idempotent riders' no-op, never a false DRIFT)."""
        src = (SCRIPTS / "apply_p243_rung.py").read_text(encoding="utf-8")
        assert '"45/150", "48/157", "48/158"' in src.replace("'", '"') or (
            '{"45/150", "48/157", "48/158"}' in src
        ), (
            "the census gate must admit the current era's 48/158 pair "
            "(the P298/Wave C fix; the pre-fix gate false-DRIFTed on "
            "every v1.2.101-tree re-run)"
        )

    def test_c2_the_era_comment_names_the_current_pair(self) -> None:
        """The in-step comment documents the 48/158 admission (the
        era-encoding doctrine — a future reader must find WHY the
        current pair is honest)."""
        src = (SCRIPTS / "apply_p243_rung.py").read_text(encoding="utf-8")
        assert "48/158" in src, "the current pair appears in the gate"
        assert "P298" in src, (
            "the in-step comment names the wave that admitted the pair"
        )


class TestThePortabilityChainsP298:
    def test_p3_no_hard_author_path_assignment(self) -> None:
        """RED on the unfixed tree: no apply script may assign the
        author-sandbox absolute as a HARD PSQL literal (the
        resolution chain — PG_BIN, the sandbox path IF IT EXISTS,
        shutil.which — is the family's portability contract; the
        pre-fix 11 scripts answered only this one sandbox)."""
        offenders: list[str] = []
        for script in APPLY_SCRIPTS:
            src = script.read_text(encoding="utf-8")
            # a hard assignment binds ONLY when not inside a conditional
            for line in src.splitlines():
                stripped = line.strip()
                if stripped.startswith("PSQL = ") and "home/z" in stripped:
                    offenders.append(f"{script.name}: {stripped}")
        assert not offenders, (
            "every apply script resolves psql through the fallback "
            f"chain, never a hard absolute: {offenders}"
        )

    def test_p4_the_sandbox_path_stays_a_conditional_fallback(self) -> None:
        """The sandbox rootless path may appear only as the
        path-if-exists fallback (never removed outright — the sandbox
        invocation needs it; the audits' "remove author paths" ask is
        satisfied by the conditional form, not by deleting the
        fallback)."""
        for script in APPLY_SCRIPTS:
            src = script.read_text(encoding="utf-8")
            if "home/z" not in src:
                continue
            assert "Path(_SANDBOX_PSQL).exists()" in src or (
                "_SANDBOX_PSQL" in src and ".exists()" in src
            ), (
                f"{script.name} carries the sandbox path but not the "
                "conditional resolution (the portability contract)"
            )


class TestTheSharedPreFlightAdoptionP298:
    def test_p5_p288_and_p294_ride_the_shared_module(self) -> None:
        """RED on the unfixed tree: the last two inline gates became
        delegations (the M-02 refinement — the shared-module adoption
        gap closes; behavior byte-preserved, the duplication dies)."""
        for name in ("apply_p288_rung.py", "apply_p294_rung.py"):
            src = (SCRIPTS / name).read_text(encoding="utf-8")
            assert "from _rung_pre_flight import pre_flight_gate" in src, (
                f"{name} must ride the shared ordered-history gate "
                "(the P298/Wave C adoption — the module is the "
                "verbatim extraction of the p294 gate)"
            )
            assert "RUNG_VERSION" in src, (
                f"{name} keeps its one version constant (the single "
                "source of truth — the gate and the stamp read it)"
            )

    def test_p6_every_post_p244_member_gates_before_the_ddl(self) -> None:
        """The family-wide census (the P295-era shape holds): every
        POST-P244 member (the ordered-history era — p244 onward)
        rides the shared gate before its DDL. The pre-P244 twins
        (p228..p242) are the historical extract-and-apply era whose
        own protection is their idempotent DDL — the audits' ask for
        THEM was the portability chain (p3/p4 above), never a
        retrofitted ordered-history gate (they upgrade FROM those
        very eras; an already-ahead refusal would break their
        historical replay role)."""
        post_p244 = [
            s
            for s in APPLY_SCRIPTS
            if int(s.stem.replace("apply_p", "").split("_")[0]) >= 244
        ]
        assert post_p244, "the glob must find the post-P244 members"
        ungated: list[str] = []
        for script in post_p244:
            src = script.read_text(encoding="utf-8")
            if (
                "from _rung_pre_flight import" in src
                or "gated_databases(" in src
                or "pre_flight_gate(" in src
                or '"--rung-version"' in src
            ):
                continue
            ungated.append(script.name)
        assert not ungated, (
            "every post-P244 family member gates before its DDL "
            f"(ungated: {ungated})"
        )
