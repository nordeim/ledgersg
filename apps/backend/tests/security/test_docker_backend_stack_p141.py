"""P141 (this session's own live find) — the Docker census-coherence
gate: the container stack's fail-closed cluster can never again drift
from the schema's live census.

The find this gate closes: the P139 webauthn rung (v1.2.33) moved the
fresh-load census to 39 domain objects / 129 policies and updated the
p110 gate's own live-load pins — but the CONTAINER cluster (the
initdb fail-closed gate in ``docker-initdb/02-test-db.sh``, the
runtime health check ``tests/check_docker_health.py``, and the three
static pins at p98/p104/p106) stayed at 37/123. The two clusters have
no shared gate, which is exactly how the drift survived four green
sprints. The live consequence, proven statically: a fresh container
first-boot of the current schema loads 39 objects and the initdb
``verify_or_die`` ABORTS (``exit 1``) — the db container crash-loops
on a CORRECTLY-loaded database — and a stack booted past that would
read false-unhealthy from the orchestrator's ``health`` subcommand.

The repair this gate pins:
- the health check's ``EXPECTED_DOMAIN_OBJECTS`` /
  ``EXPECTED_POLICIES`` pair,
- the initdb script's ``EXPECTED_DOMAIN_OBJECTS`` /
  ``EXPECTED_POLICIES`` pair,
- the p110 gate's own live-load census pair (39/129 at v1.2.34),
- and the schema file's actual header version
must ALL agree. The next schema rung that moves the census fails HERE
unless the container cluster moves with it — the drift class is
structurally closed.
"""

from __future__ import annotations

import re
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
SCHEMA = BACKEND / "database_schema.sql"
INITDB_TEST_DB = BACKEND / "docker-initdb" / "02-test-db.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
P110_GATE = BACKEND / "tests" / "security" / "test_docker_backend_stack_p110.py"

# the live census the p110 gate's fresh ON_ERROR_STOP load proves on
# every suite run (the v1.2.34 era: the P139 webauthn rung's two
# tables + six policies; the P141 rung is column-only — unchanged)
# P186 in-step: 39/129 -> 40/133 (the outbox rung's one table + its
# four policies, v1.2.52 — the FIRST new table since P139)
# P197 in-step: the census pins ride the email-outbox rung
# P239 in-step: 42/141 -> 43/144 (the settlement-allocation ledger rung)
# P240 in-step: 43/144 -> 44/147 (the claim-then-verify UEN lifecycle
# rung — core.uen_claim + its THREE policies, v1.2.79)
# P241 in-step: 44/147 -> 46/151 (the sole-filer break-glass record
# rung — core.filing_break_glass + its THREE policies, v1.2.80)
P110_OBJECTS_PIN = "48"
P110_POLICIES_PIN = "158"
P110_OBJECTS_MESSAGE = "expected 48 domain objects (the P251 logout-scoping "
P110_POLICIES_MESSAGE = "expected 158 policies (the P285 RLS purge rung), "


def _expected_pair(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    objs = re.search(r"^EXPECTED_DOMAIN_OBJECTS\s*=\s*(\d+)$", text, re.M)
    pols = re.search(r"^EXPECTED_POLICIES\s*=\s*(\d+)$", text, re.M)
    assert objs and pols, (
        f"{path.name} must carry the EXPECTED_DOMAIN_OBJECTS/EXPECTED_POLICIES pair"
    )
    return objs.group(1), pols.group(1)


class TestTheContainerCensusCoherence:
    def test_the_health_check_matches_the_live_census(self) -> None:
        objs, pols = _expected_pair(HEALTH_CHECK)
        assert objs == P110_OBJECTS_PIN, (
            f"check_docker_health.py expects {objs} domain objects — the p110 "
            f"live load proves {P110_OBJECTS_PIN} (the container cluster is "
            "stale: a booted current stack reads false-unhealthy)"
        )
        assert pols == P110_POLICIES_PIN, (
            f"check_docker_health.py expects {pols} policies — the p110 live "
            f"load proves {P110_POLICIES_PIN}"
        )

    def test_the_initdb_fail_closed_gate_matches_the_live_census(self) -> None:
        objs, pols = _expected_pair(INITDB_TEST_DB)
        assert objs == P110_OBJECTS_PIN, (
            f"02-test-db.sh expects {objs} domain objects — the p110 live load "
            f"proves {P110_OBJECTS_PIN}: a fresh container first-boot of the "
            "current schema ABORTS in verify_or_die and the db container "
            "crash-loops on a CORRECTLY-loaded database"
        )
        assert pols == P110_POLICIES_PIN, (
            f"02-test-db.sh expects {pols} policies — the p110 live load proves "
            f"{P110_POLICIES_PIN}"
        )

    def test_the_two_container_surfaces_agree_with_each_other(self) -> None:
        health = _expected_pair(HEALTH_CHECK)
        initdb = _expected_pair(INITDB_TEST_DB)
        assert health == initdb, (
            "the runtime health check and the initdb fail-closed gate must "
            "pin the SAME pair (the health check's own constants contract)"
        )

    def test_the_p110_live_pins_are_the_coherence_source(self) -> None:
        text = P110_GATE.read_text(encoding="utf-8")
        assert P110_OBJECTS_MESSAGE in text, (
            "the p110 gate's live-load objects pin is the coherence source — "
            "if this moved, update this module's P110_* pins in step"
        )
        assert P110_POLICIES_MESSAGE in text, (
            "the p110 gate's live-load policies pin is the coherence source"
        )

    def test_the_schema_version_echoes_coherently(self) -> None:
        """02-test-db.sh greps the schema file's own header for its boot
        log line — the cluster carries no hardcoded version to drift;
        pinned so a future rung that adds one gets caught here."""
        text = INITDB_TEST_DB.read_text(encoding="utf-8")
        assert "SCHEMA_VERSION=$(grep" in text, (
            "the version echo must stay derived from the schema file (the "
            "no-hardcoded-version doctrine)"
        )
        schema_text = SCHEMA.read_text(encoding="utf-8")
        # P156 in-step: v1.2.41 -> v1.2.42 (the partial-exemption rung, M-09).
        # P158 in-step: v1.2.42 -> v1.2.52 (the attributable-RC catalogue rung, L-07).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 46/151/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in schema_text, (
            "the schema header must carry the current rung (v1.2.36)"
        )

    def test_the_self_test_fakes_answer_in_step(self) -> None:
        """The health check's --self-test fakes must answer the CURRENT
        census — a stale fake default breaks the self-test the moment
        the constants move (the p104 precedent's own class)."""
        text = HEALTH_CHECK.read_text(encoding="utf-8")
        # P197 in-step: the fakes answer the CURRENT census (42/141 —
        # the email-outbox rung)
        # P240 in-step: 43/144 -> 44/147 (the claim-then-verify rung)
        assert 'b"48\\n"' in text, (
            "the self-test's fake db default must answer 46 domain objects"
        )
        assert '"158"' in text, "the fake policies default must answer 158 (P285 in-step)"
