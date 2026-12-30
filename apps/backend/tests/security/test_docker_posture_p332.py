"""P332 — the container-lane v1.2.108 parity mirror (the posture rung's
own container half; the P331 mirror's class).

A STALE pre-v1.2.108 volume keeps ``chk_igds_evidence`` NOT VALID and the
dead table-level INSERT grant on ``audit.event_log`` — no symptom, a
weaker posture. The mirror: the steady-state ``P332_IGDS_VALIDATED`` +
``P332_AUDIT_INSERT_REVOKED`` probes in ``tests/check_docker_health.py``
(both databases, expecting ``"t"``), the ``verify_p332_rung_or_die``
first-boot refusal in ``docker-initdb/02-test-db.sh``, and the
orchestrator's 2.51.0 version entry — every one naming the remedy
(``scripts/apply_p332_rung.py`` host-side, or reinit).
"""

from __future__ import annotations

import pathlib
import re

BACKEND = pathlib.Path(__file__).resolve().parents[2]
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
INITDB = BACKEND / "docker-initdb" / "02-test-db.sh"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"


def _health() -> str:
    return HEALTH_CHECK.read_text(encoding="utf-8")


def _initdb() -> str:
    return INITDB.read_text(encoding="utf-8")


class TestHealthCheckPostureP332:
    def test_the_two_probes_are_defined_and_read_the_catalog(self) -> None:
        text = _health()
        for name in ("P332_IGDS_VALIDATED_SQL", "P332_AUDIT_INSERT_REVOKED_SQL"):
            assert name in text, f"check_docker_health.py must carry {name}"
        igds = re.search(r"P332_IGDS_VALIDATED_SQL = \(([\s\S]*?)\n\)", text)
        assert igds and "convalidated" in igds.group(1)
        revoked = re.search(r"P332_AUDIT_INSERT_REVOKED_SQL = \(([\s\S]*?)\n\)", text)
        assert revoked and "has_table_privilege" in revoked.group(1)
        assert "'INSERT'" in revoked.group(1)

    def test_the_battery_rows_expect_true_on_both_databases(self) -> None:
        text = _health()
        for probe in ("P332_IGDS_VALIDATED_SQL", "P332_AUDIT_INSERT_REVOKED_SQL"):
            row = text.find(f'{probe}, "t")')
            assert row > 0, f"the battery must carry the {probe} row"
            assert "v1.2.108" in text[max(0, row - 200) : row]
        assert "BOTH_DATABASES" in text
        assert "apply_p332_rung.py" in text, "the remedy copy must name the applier"


class TestInitdbPostureP332:
    def test_the_first_boot_mirror_exists_on_both_databases(self) -> None:
        text = _initdb()
        mirror = re.search(r"verify_p332_rung_or_die\(\) \{([\s\S]*?)\n\}", text)
        assert mirror, "the verify_p332_rung_or_die function was not found"
        body = mirror.group(1)
        assert "convalidated" in body and "has_table_privilege" in body
        assert '[ "$posture_value" != "t" ]' in body and "exit 1" in body
        assert 'verify_p332_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"' in text
        assert 'verify_p332_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"' in text


class TestOrchestratorVersionEntryP332:
    def test_the_version_entry_names_the_p332_probes_and_the_guard(self) -> None:
        text = ORCHESTRATOR.read_text(encoding="utf-8")
        entry = re.search(r"# Version : 2\.51\.0 \(([\s\S]*?)\n# Version", text)
        assert entry, "the 2.51.0 version entry was not found"
        block = entry.group(1)
        for needle in (
            "P332_IGDS_VALIDATED", "P332_AUDIT_INSERT_REVOKED",
            "verify_p332_rung_or_die", "apply_p332_rung.py",
            "v1.2.107 ->", "v1.2.108", "48/158", "ledgersg_force_reload",
        ):
            assert needle in block, f"the 2.51.0 entry must name {needle}"
