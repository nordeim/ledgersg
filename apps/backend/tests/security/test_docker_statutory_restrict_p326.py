"""P326/Wave A — the container-lane v1.2.106 parity mirror (the P325
statutory-retention rung's own container probes).

This session's fresh-eyes audit of the backend-Docker 4-file family
found the rung-verification ladder TRAILING the schema: the
steady-state probe set in ``tests/check_docker_health.py`` ends at
``P324_EVIDENCE_COLUMNS_SQL`` (v1.2.105) and
``docker-initdb/02-test-db.sh`` ends at ``verify_p324_rung_or_die``
— the v1.2.106 statutory-retention rung (the FIVE statutory-evidence
org FKs CASCADE -> RESTRICT) has NO container-lane mirror at all. A
stale pre-v1.2.106 volume booting on the current image passes every
existing check silently while the five org FKs still read CASCADE.

The family (the p119 text-assertion class — the container lane runs
on a docker host, so the probes are pinned by the repo's own
convention, the same way the ``--json`` flag and the initdb
policy-count echoes are): the ``P325_RESTRICT_SQL`` probe in the
health script (both databases, the five-FK count), the
``verify_p325_rung_or_die`` first-boot refusal mirror in the initdb
script, the orchestrator's 2.49.0 version entry, and the README's
container-alternative note.
"""

import re
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent.parent
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
INITDB = BACKEND / "docker-initdb" / "02-test-db.sh"
README = REPO / "README.md"

THE_FIVE = (
    "core.consent_record",
    "core.pdpa_breach_log",
    "core.filing_break_glass",
    "core.uen_claim",
    "gst.reminder_delivery",
)


def _health() -> str:
    return HEALTH_CHECK.read_text(encoding="utf-8")


def _initdb() -> str:
    return INITDB.read_text(encoding="utf-8")


def _orchestrator() -> str:
    return ORCHESTRATOR.read_text(encoding="utf-8")


class TestHealthCheckStatutoryRestrictP326:
    def test_the_p325_restrict_probe_is_defined(self) -> None:
        """The steady-state probe: the five statutory-evidence org FKs
        must be counted RESTRICT on the health contract — the probe
        the P324 evidence-columns precedent demanded for every rung."""
        text = _health()
        assert "P325_RESTRICT_SQL" in text, (
            "check_docker_health.py must carry the P325_RESTRICT_SQL "
            "steady-state probe — the v1.2.106 statutory-retention rung's "
            "container-lane mirror (the P324 evidence-columns precedent)"
        )

    def test_the_probe_counts_the_five_statutory_org_fks(self) -> None:
        """The probe's own truth: the five statutory-evidence tables
        named — consent_record, pdpa_breach_log, filing_break_glass,
        uen_claim, reminder_delivery — against a RESTRICT constraint
        filter (the same shape P294/P312 carry)."""
        text = _health()
        probe_match = re.search(
            r"P325_RESTRICT_SQL = \((.*?)\n\)", text, re.DOTALL
        )
        assert probe_match, "the P325_RESTRICT_SQL definition was not found"
        probe_body = probe_match.group(1)
        for tbl in THE_FIVE:
            assert tbl in probe_body, (
                f"the P325_RESTRICT_SQL probe must name {tbl} "
                "(the statutory-retention five)"
            )
        assert "ON DELETE RESTRICT" in probe_body, (
            "the probe must filter ON DELETE RESTRICT (the v1.2.106 posture)"
        )

    def test_the_probe_row_is_wired_with_expected_five(self) -> None:
        """The battery row: the probe runs on BOTH databases expecting
        the count 5 — a stale pre-v1.2.106 volume surfaces UNHEALTHY
        naming the remediation applier."""
        text = _health()
        row = re.search(r'P325_RESTRICT_SQL, "5"\)', text)
        assert row, (
            'the steady-state battery must carry the P325_RESTRICT_SQL row '
            'expecting "5" (the five statutory org FKs RESTRICT on both '
            "databases — the P324_EVIDENCE_COLUMNS row's own shape)"
        )
        window = text[max(0, row.start() - 250) : row.start()]
        assert "statutory-retention" in window, (
            "the battery row's label must name the statutory-retention "
            "posture (the v1.2.106 class)"
        )
        assert "apply_p325_rung.py" in text, (
            "the probe family must name the remediation applier "
            "(scripts/apply_p325_rung.py — the stale-volume remedy copy)"
        )


class TestInitdbStatutoryRestrictP326:
    def test_the_verify_p325_rung_or_die_mirror_exists(self) -> None:
        """The first-boot refusal mirror: a stale volume predating the
        v1.2.106 rung must ABORT the first boot rather than silently
        carrying the CASCADE org FKs the ORM PROTECT mirrors would
        then fight at runtime (the verify_p324_rung_or_die class)."""
        text = _initdb()
        assert "verify_p325_rung_or_die" in text, (
            "docker-initdb/02-test-db.sh must carry the "
            "verify_p325_rung_or_die first-boot mirror — the v1.2.106 "
            "statutory-retention rung's initdb-time refusal posture "
            "(the P324 mirror's own class)"
        )

    def test_the_mirror_is_invoked_on_both_databases(self) -> None:
        """Both databases take the refusal mirror — the same both-DB
        posture every rung mirror in the script carries."""
        text = _initdb()
        invocations = re.findall(
            r"verify_p325_rung_or_die \"\$DEV_DB\"|verify_p325_rung_or_die \"\$TEST_DB\"",
            text,
        )
        assert len(invocations) >= 2, (
            "verify_p325_rung_or_die must be invoked on BOTH databases "
            "(the dev database and the test database — the family's "
            "both-DB convention)"
        )

    def test_the_mirror_names_the_five_tables(self) -> None:
        """The mirror's own probe names the five statutory-evidence
        tables (the count reads RESTRICT — the same five the schema
        rung moved)."""
        text = _initdb()
        mirror = re.search(
            r"verify_p325_rung_or_die\(\) \{([\s\S]*?)\n\}", text
        )
        assert mirror, "the verify_p325_rung_or_die function was not found"
        body = mirror.group(1)
        found = sum(1 for tbl in THE_FIVE if tbl in body)
        assert found == 5, (
            f"the mirror must probe all five statutory tables (found {found} "
            "of 5 — consent_record, pdpa_breach_log, filing_break_glass, "
            "uen_claim, reminder_delivery)"
        )
        assert "ON DELETE RESTRICT" in body, (
            "the mirror must filter the RESTRICT posture (the v1.2.106 shape)"
        )


class TestOrchestratorVersionEntryP326:
    def test_the_version_entry_names_the_p325_probes(self) -> None:
        """The orchestrator's version entry: 2.49.0 — the P325
        statutory-retention rung rode the container lane with the
        RESTRICT probe + the initdb mirror + no compose change (the
        P324 2.48.0 entry's own shape)."""
        text = _orchestrator()
        assert "2.49.0" in text, (
            "backend_api_service_docker.sh must carry the 2.49.0 version "
            "entry — the P325 statutory-retention container-lane row (the "
            "P324 precedent named its wave's probes the same way)"
        )
        entry = re.search(
            r"#\s*Version\s*:\s*2\.49\.0[\s\S]*?(?=#\s*Version\s*:|$)", text
        )
        assert entry is not None, (
            "the 2.49.0 version entry was not found in the orchestrator"
        )
        body = entry.group(0)
        assert "P325" in body, (
            "the 2.49.0 version entry must name the P325 wave (the "
            "statutory-retention rung the container lane carries)"
        )
        assert "P325_RESTRICT" in body and "verify_p325_rung_or_die" in body, (
            "the 2.49.0 entry must name the container-lane probes it adds "
            "(the P325_RESTRICT steady-state probe + the initdb mirror)"
        )


class TestReadmeContainerNoteP326:
    def test_the_container_alternative_note_pins_the_new_orchestrator(self) -> None:
        """The README's container-alternative note: the orchestrator at
        the current version — the P325 RESTRICT probe + mirror still
        named (the note every rung wave re-pins for its own row; P331
        re-pinned it to v2.50.0)."""
        text = README.read_text(encoding="utf-8")
        note = re.search(r"\*\*The container alternative \(P104\)\:\*\*[\s\S]{0,1400}",
                         text)
        assert note, "the container-alternative note was not found in README.md"
        # P331 in-step: the note re-pinned for its own row (the P331
        # refresh — v2.50.0; the P325 probes still named beside it).
        assert "v2.50.0" in note.group(0), (
            "the container-alternative note must pin the orchestrator at "
            "v2.50.0 (the P331 refresh — the P325 statutory-retention "
            "probes named on the container lane beside the P331 ones)"
        )
        assert "verify_p325_rung_or_die" in note.group(0)
