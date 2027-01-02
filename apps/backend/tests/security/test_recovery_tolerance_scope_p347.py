"""P347 (2027-01-01_1 N-02): the recovery replay's "already exists"
tolerance is scoped to the renamed pair.

``docs/z_sandbox_pg_complete_database_recovery.py`` rewrites the dump's
database names to the ``*_restore`` pair (its own 2-marker assertion)
and drops any stale pair before replay — so the ONLY legitimate
``database ... already exists`` error names one of the two pair
members. The pre-P347 regex tolerated ANY database name, so a replay
against the wrong dump or the wrong cluster could pass the phase. The
gate pins the scoped shape (the house source-gate idiom — the script
drives docker containers and cannot be executed here) plus the regex
semantics against a sample replay log.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[4] / "docs" / "z_sandbox_pg_complete_database_recovery.py"


@pytest.fixture(scope="module")
def source() -> str:
    return SCRIPT.read_text(encoding="utf-8")


class TestRecoveryToleranceScopeP347:
    def test_the_tolerance_is_scoped_to_the_renamed_pair(self, source: str) -> None:
        assert (
            'pair_names = (re.escape(f"{TEST_DB}{RESTORE_SUFFIX}"), '
            're.escape(f"{DEV_DB}{RESTORE_SUFFIX}"))' in source
        ), "the n_db tolerance must count only the two renamed-pair names"

    def test_the_unscoped_any_database_pattern_is_gone(self, source: str) -> None:
        assert 'database ".*" already exists' not in source, (
            "the any-name tolerance regex must not survive"
        )

    def test_a_third_database_name_is_no_longer_tolerated(self, source: str) -> None:
        # the regex semantics, proven against a sample replay log: a
        # pair member's "already exists" error is tolerated; any other
        # database name falls through to n_other and fails the phase.
        del source  # the semantics row stands alone
        test_db, dev_db, suffix = "test_ledgersg_dev", "ledgersg_dev", "_restore"
        pair_names = (re.escape(f"{test_db}{suffix}"), re.escape(f"{dev_db}{suffix}"))
        sample = (
            'ERROR:  role "ledgersg" already exists\n'
            f'ERROR:  database "{dev_db}{suffix}" already exists\n'
            'ERROR:  database "somebody_elses_db" already exists\n'
        )
        n_db = sum(
            len(re.findall(rf'ERROR:\s+database "{name}" already exists', sample))
            for name in pair_names
        )
        assert n_db == 1, "the pair member is the one tolerated row"
        every_db = len(re.findall(r'ERROR:\s+database "(.+?)" already exists', sample))
        assert every_db == 2, "the sample carries two database-exists errors"
        assert every_db - n_db == 1, "the third database's error must land in n_other"
