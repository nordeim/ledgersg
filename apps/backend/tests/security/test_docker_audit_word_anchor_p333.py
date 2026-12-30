"""P333 / G4 — the P331 probes anchor on the quoted whitelist MEMBER,
never on the member plus the list's closing paren.

The defect: the steady-state ``P331_AUDIT_WORD_SQL`` probe
(``tests/check_docker_health.py``) and the ``verify_p331_rung_or_die``
first-boot mirror (``docker-initdb/02-test-db.sh``) both filtered
``audit.append_event``'s body with ``LIKE '%''RECOVERY_CODE_USED'')%'``
— the quoted word FOLLOWED BY ``)``. That holds only while
``'RECOVERY_CODE_USED'`` is the LAST member of the auth-shape whitelist
in ``database_schema.sql``; the next rung that appends a member makes a
perfectly current volume read as stale — a false UNHEALTHY at steady
state and a false first-boot abort. The quoted member alone
(``'RECOVERY_CODE_USED'``) is position-independent and still refuses the
bare word (the refusal message's ``/RECOVERY_CODE_USED')`` and the
explanatory comment never carry the opening quote).
"""

from __future__ import annotations

import pathlib
import re

import pytest
from django.db import connection

BACKEND = pathlib.Path(__file__).resolve().parents[2]
HEALTH_CHECK = BACKEND / "tests" / "check_docker_health.py"
INITDB = BACKEND / "docker-initdb" / "02-test-db.sh"

THE_MEMBER = "'RECOVERY_CODE_USED'"


def _like_pattern(probe_source: str) -> str:
    """The SQL LIKE pattern of a probe's ``p.prosrc LIKE '…'`` (the SQL
    literal with its doubled quotes unfolded)."""
    m = re.search(r"p\.prosrc LIKE '([^']*(?:''[^']*)*)'", probe_source)
    assert m, "the probe's `p.prosrc LIKE '…'` filter was not found"
    return m.group(1).replace("''", "'")


def _initdb_mirror() -> str:
    text = INITDB.read_text(encoding="utf-8")
    mirror = re.search(r"verify_p331_rung_or_die\(\) \{([\s\S]*?)\n\}", text)
    assert mirror, "the verify_p331_rung_or_die function was not found"
    return mirror.group(1)


def _health_probe() -> str:
    text = HEALTH_CHECK.read_text(encoding="utf-8")
    probe = re.search(r"P331_AUDIT_WORD_SQL = \(([\s\S]*?)\n\)", text)
    assert probe, "the P331_AUDIT_WORD_SQL probe was not found"
    return probe.group(1)


class TestTheQuotedMemberAnchorP333:
    def test_d1_both_probes_anchor_on_the_quoted_member_alone(self) -> None:
        for label, source in (
            ("check_docker_health.py P331_AUDIT_WORD_SQL", _health_probe()),
            ("02-test-db.sh verify_p331_rung_or_die", _initdb_mirror()),
        ):
            pattern = _like_pattern(source)
            assert pattern == f"%{THE_MEMBER}%", (label, pattern)

    def test_d2_neither_probe_depends_on_the_list_tail(self) -> None:
        for label, source in (
            ("check_docker_health.py", _health_probe()),
            ("02-test-db.sh", _initdb_mirror()),
        ):
            pattern = _like_pattern(source)
            assert ")" not in pattern and "'" in pattern, (
                f"{label}: the probe still anchors on the member plus the "
                f"closing paren ({pattern!r}) — it holds only while the word "
                "is the LAST whitelist member"
            )


@pytest.mark.django_db
class TestTheAnchorSemanticsP333:
    def _matches(self, pattern: str, body: str) -> bool:
        with connection.cursor() as cursor:
            cursor.execute("SELECT %s::text LIKE %s::text", [body, pattern])
            row = cursor.fetchone()
        return bool(row and row[0])

    def test_d3_the_anchor_is_position_independent_and_refuses_the_bare_word(
        self,
    ) -> None:
        """The extracted pattern, evaluated by the real PostgreSQL LIKE:
        the word matches as a whitelist member in ANY position; the
        refusal message and an absent word never match."""
        pattern = _like_pattern(_health_probe())
        assert pattern == _like_pattern(_initdb_mirror())
        word_last = (
            "IF p_action NOT IN ('LOGIN', 'MFA_STEP_UP', 'RECOVERY_CODE_USED') "
            "THEN RAISE EXCEPTION 'audit append: .../RECOVERY_CODE_USED'; END"
        )
        word_not_last = (
            "IF p_action NOT IN ('LOGIN', 'RECOVERY_CODE_USED', 'LATER_WORD') "
            "THEN RAISE EXCEPTION 'audit append: .../RECOVERY_CODE_USED'; END"
        )
        assert self._matches(pattern, word_last) is True
        assert self._matches(pattern, word_not_last) is True, (
            "the anchor must not depend on the word being the list's last member"
        )
        refusal_only = (
            "IF p_action NOT IN ('LOGIN', 'MFA_STEP_UP') "
            "THEN RAISE EXCEPTION 'audit append: .../RECOVERY_CODE_USED'; END"
        )
        assert self._matches(pattern, refusal_only) is False
        assert self._matches(pattern, "IF p_action NOT IN ('LOGIN') THEN END") is False

    def test_d4_the_exhibit_the_old_anchor_misses_a_later_rung(self) -> None:
        """The pre-P333 pattern reproduced: it misses the word once a
        later rung appends a member (the false stale-volume verdict)."""
        old = "%'RECOVERY_CODE_USED')%"
        word_not_last = (
            "IF p_action NOT IN ('LOGIN', 'RECOVERY_CODE_USED', 'LATER_WORD') "
            "THEN RAISE EXCEPTION 'x'; END"
        )
        assert self._matches(old, word_not_last) is False
        assert self._matches(_like_pattern(_health_probe()), word_not_last) is True
