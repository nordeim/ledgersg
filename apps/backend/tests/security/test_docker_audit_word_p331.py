"""P331 — the container-lane v1.2.107 parity mirror (the audit
auth-shape vocabulary rung's own container half; the P326 mirror's
class).

The rung is a FUNCTION-BODY move (``audit.append_event`` re-created
with ``RECOVERY_CODE_USED`` joined to its ``core.app_user`` whitelist —
the census HOLDS 48/158). A fresh boot carries the word at initdb from
the schema file itself; a STALE pre-v1.2.107 volume silently carries
the lagging whitelist — the MFA consume path's audit emission is
refused 42501 and dropped on the fail-open leg, so a burned recovery
code leaves no evidence with no symptom. The mirror: the steady-state
``P331_AUDIT_WORD`` probe in ``tests/check_docker_health.py`` (both
databases, expecting ``"1"``), the ``verify_p331_rung_or_die``
first-boot refusal in ``docker-initdb/02-test-db.sh``, and the
orchestrator's 2.50.0 version entry — every one naming the remedy
(``scripts/apply_p331_rung.py`` host-side, or reinit).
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


def _orchestrator() -> str:
    return ORCHESTRATOR.read_text(encoding="utf-8")


class TestHealthCheckAuditWordP331:
    def test_the_p331_audit_word_probe_is_defined(self) -> None:
        """The steady-state probe: the SECURITY DEFINER writer's body
        must carry the word on the health contract — the probe every
        rung since P324 demands for the container lane."""
        text = _health()
        assert "P331_AUDIT_WORD_SQL" in text, (
            "check_docker_health.py must carry the P331_AUDIT_WORD_SQL "
            "steady-state probe — the v1.2.107 audit auth-shape "
            "vocabulary rung's container-lane mirror"
        )

    def test_the_probe_reads_the_definers_own_body(self) -> None:
        """The probe's own truth: pg_proc's prosrc for
        audit.append_event, filtered on the word — never a
        CHECK-constraint read (the CHECK already carried it; the
        definer's list was the lagging one)."""
        text = _health()
        probe = re.search(r"P331_AUDIT_WORD_SQL = \(([\s\S]*?)\n\)", text)
        assert probe, "the P331_AUDIT_WORD_SQL probe was not found"
        body = probe.group(1)
        assert "pg_proc" in body and "prosrc" in body
        assert "'audit'" in body and "'append_event'" in body
        assert "RECOVERY_CODE_USED" in body

    def test_the_battery_row_expects_one_on_both_databases(self) -> None:
        """The battery row: label names the rung's posture, the
        expected count is "1" (one function body carrying the word),
        the loop covers BOTH_DATABASES, and the remedy copy names the
        applier."""
        text = _health()
        row = text.find('P331_AUDIT_WORD_SQL, "1")')
        assert row > 0, (
            'the battery must carry the P331 row expecting "1" (the one '
            "audit.append_event body carrying the word on both databases)"
        )
        window = text[max(0, row - 250) : row]
        assert "v1.2.107" in window and "audit auth-shape" in window, (
            "the battery row's label must name the audit auth-shape "
            "vocabulary posture (the v1.2.107 class)"
        )
        assert "BOTH_DATABASES" in text
        assert "apply_p331_rung.py" in text, (
            "the probe family must name the remediation applier "
            "(scripts/apply_p331_rung.py — the stale-volume remedy copy)"
        )


class TestInitdbAuditWordP331:
    def test_the_verify_p331_rung_or_die_mirror_exists(self) -> None:
        """The first-boot refusal mirror: a stale volume predating the
        v1.2.107 rung must ABORT the first boot rather than silently
        carrying the lagging whitelist (the verify_p325_rung_or_die
        class)."""
        text = _initdb()
        assert "verify_p331_rung_or_die" in text, (
            "docker-initdb/02-test-db.sh must carry the "
            "verify_p331_rung_or_die first-boot mirror — the v1.2.107 "
            "audit auth-shape vocabulary rung's initdb-time refusal "
            "posture (the P325 mirror's own class)"
        )

    def test_the_mirror_is_invoked_on_both_databases(self) -> None:
        """Both databases take the refusal mirror — the same both-DB
        posture every rung mirror in the script carries."""
        text = _initdb()
        assert (
            'verify_p331_rung_or_die "$DEV_DB" "the dev database ${DEV_DB}"'
            in text
        )
        assert (
            'verify_p331_rung_or_die "$TEST_DB" "the test database ${TEST_DB}"'
            in text
        )

    def test_the_mirror_probes_the_word_and_names_the_rung(self) -> None:
        """The mirror's body reads prosrc for the word, refuses on
        anything but "1", and its refusal copy names the rung — the
        operator's remedy path is in the abort text itself."""
        text = _initdb()
        mirror = re.search(
            r"verify_p331_rung_or_die\(\) \{([\s\S]*?)\n\}", text
        )
        assert mirror, "the verify_p331_rung_or_die function was not found"
        body = mirror.group(1)
        # P332: the needle is the WHITELIST MEMBER (quote + word + quote),
        # never the bare word — the body's own comment names it too.
        # P333: the member ALONE — never member + the list's closing paren
        # (that anchor held only while the word was the LAST member; the
        # next rung to append one would read a current volume as stale).
        assert "prosrc LIKE '%''RECOVERY_CODE_USED''%'" in body
        assert "RECOVERY_CODE_USED'')" not in body
        assert '[ "$word_value" != "1" ]' in body
        assert "exit 1" in body
        assert "v1.2.107" in body and "P331" in body
        # the P325 mirror is untouched beside it (the class accumulates)
        assert "verify_p325_rung_or_die() {" in text


class TestOrchestratorVersionEntryP331:
    def test_the_version_entry_names_the_p331_probes(self) -> None:
        """The orchestrator's version entry: 2.50.0 — the v1.2.107
        audit auth-shape vocabulary rung rode the container lane with
        the audit-word probe + the initdb mirror + no compose change
        (the P326 2.49.0 entry's own shape)."""
        text = _orchestrator()
        entry = re.search(r"# Version : 2\.50\.0 \(([\s\S]*?)\n# Version", text)
        assert entry, "the 2.50.0 version entry was not found"
        block = entry.group(1)
        assert "P331" in block
        assert "P331_AUDIT_WORD" in block, (
            "the 2.50.0 entry must name the container-lane probes it adds "
            "(the P326 entry's own shape)"
        )
        assert "verify_p331_rung_or_die" in block
        assert "apply_p331_rung.py" in block
        assert "v1.2.106 -> v1.2.107" in block
        # the census claim stays honest for a function-body rung
        assert "48/158" in block
