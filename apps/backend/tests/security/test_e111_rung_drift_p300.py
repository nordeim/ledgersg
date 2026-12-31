"""P300 TDD module — the boot gate's own arithmetic (the E111
lexical-max repair) + the parity gate's auth_-premise guard.

The wave's register (the plan:
``docs/REMEDIATION_PLAN_2026-12-25_P300.md`` — the P299 changeset
self-audit's validated set + the landed update report's one
actionable expansion):

THE LEXICAL-MAX TRAP (A1, confirmed live on BOTH databases): the
P244 rung-drift boot check executed ``SELECT max(version)`` — the
VARCHAR **lexical** max. A fully-runged volume holding BOTH
'1.2.99' and '1.2.100'/'1.2.101' answers '1.2.99' ('9' > '1' at the
patch position), so the check fired the FALSE warning "the
database's newest recorded rung is '1.2.99' while the tree's schema
file is v1.2.101" on every volume that had received all rungs —
since v1.2.100 landed (P294). The family's own doctrine exists for
exactly this (``_version_tuple`` — ``scripts/
_stamp_schema_rung.py:86``; the P294 a2 probe's fix comment names
it); the P244 boot check was the family's missed member. The
interlock (A2): the p244 a6 pin's filter ``endswith(
"schema_rung_drift")`` never matched the check's real id
``ledgersg.E111`` — the "aligned tree answers no E111" assertion
was a tautology that masked the false warning. That filter is
re-aimed in the p244 file itself; THIS module pins the check's own
numeric contract.

THE AUTH_-PREMISE GUARD (D2, the P299 Wave C exclusion's latent
gap): the parity gate scopes the live-vs-file comparison with
``table_name NOT LIKE 'auth\\_%'`` across all seven app schemas on
BOTH sides — a future app-owned ``auth_*`` table's real drift would
exit 0 as false PARITY. The exclusion's premise (the file owns no
auth_-prefixed table in the seven app schemas) is TRUE today but was
never pinned; this guard fails the moment a rung adds one, forcing
the exclusion to be re-scoped instead of silently widening.
"""

from __future__ import annotations

import re
from pathlib import Path
from unittest import mock

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"

_SEVEN_APP_SCHEMAS = (
    "core", "coa", "gst", "journal", "invoicing", "banking", "audit",
)


def _schema_header_version() -> str:
    text = SCHEMA.read_text(encoding="utf-8")
    m = re.search(r"Version:\s+(\d+\.\d+\.\d+)", text)
    assert m is not None, "the schema header version is findable"
    return m.group(1)


class TestTheE111NumericContractP300:
    """The boot check's version comparison is the numeric-tuple
    doctrine — never the lexical text max — and the drifted warning
    names the TRUE newest rung."""

    def test_t1_the_lexical_trap_answers_silent_and_the_trailed_arm_names_the_true_newest(
        self,
    ) -> None:
        """Two arms over a stubbed ledger (the check is driven
        directly — the P244 family's own never-crash clause keeps the
        stub shape safe):

        - the TRAP arm: a ledger holding BOTH '1.2.99' AND
          '1.2.102' (plus the 1.2.100/1.2.101 interludes — the exact
          post-P310 shape of both live databases) answers SILENT:
          the numeric max equals the file header, while the lexical
          text max would read '1.2.99' and false-fire. RED on the
          pre-P300 tree (the lexical ``SELECT max(version)`` +
          ``fetchone`` over the stub answers an unparseable row →
          the false warning).
        - the TRAILED arm: a ledger carrying the trap interlude
          (1.2.99 + 1.2.100 rows) whose true newest is '1.2.100' —
          numerically drifted vs the file header — answers the
          warning naming '1.2.100', NEVER the lexical text max's
          answer '1.2.99'.
        """
        from config.settings.base import check_schema_rung_ledger

        # the trap arm — the post-P294 fully-runged shape
        with mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [
                ("1.2.98",), ("1.2.99",), ("1.2.100",), ("1.2.101",),
                ("1.2.102",), ("1.2.104",), ("1.2.105",), ("1.2.106",), ("1.2.108",), ("1.2.109",),
            ]
            aligned = check_schema_rung_ledger()
        assert aligned == [], (
            f"a fully-runged ledger (1.2.99 AND 1.2.102 rows) answers "
            f"no E111 — the numeric-tuple max, never the lexical text "
            f"max: {aligned}"
        )

        # the drifted arm — the ledger trails the file AND carries
        # the lexical-trap interlude: its true newest is '1.2.100'
        # (numerically drifted vs the file's v1.2.101) while '1.2.99'
        # is the lexically-TALLER non-newest row — the warning must
        # name the true newest, never the lexical text max's answer
        with mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [
                ("1.2.94",), ("1.2.95",), ("1.2.99",), ("1.2.100",),
            ]
            trailed = check_schema_rung_ledger()
        assert trailed and len(trailed) == 1, (
            f"the trailed ledger answers exactly one E111 warning: "
            f"{trailed}"
        )
        msg = str(getattr(trailed[0], "msg", trailed[0]))
        assert "1.2.100" in msg, (
            f"the warning names the TRUE newest (the numeric max, "
            f"drifted vs the file): {msg}"
        )
        assert "1.2.99" not in msg, (
            f"the warning never names the lexically-taller "
            f"non-newest row: {msg}"
        )

    def test_t2_the_file_owns_no_auth_prefixed_table_in_the_seven_app_schemas(
        self,
    ) -> None:
        """The premise guard for the P299 Wave C parity-gate
        exclusion (``NOT LIKE 'auth\\_%'`` across the seven app
        schemas, BOTH sides): the schema file owns NO auth_-prefixed
        table in those schemas — true today (the file's only
        auth_-prefixed table is ``public.auth_permission``, outside
        the scanned schemas). The moment a future rung adds an
        ``auth_*`` table to any of the seven, this pin goes RED and
        the exclusion must be re-scoped (narrowed to the test-runner
        residue pair) instead of silently masking that table's real
        drift as false PARITY.
        """
        text = SCHEMA.read_text(encoding="utf-8")
        for schema in _SEVEN_APP_SCHEMAS:
            pattern = (
                rf"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?"
                rf"{re.escape(schema)}\.auth_[A-Za-z0-9_]*"
            )
            assert not re.search(pattern, text), (
                f"the schema file now owns an auth_-prefixed table in "
                f"the {schema} schema — the parity gate's auth_ "
                f"exclusion (P299/Wave C) has begun masking a REAL "
                f"file-owned table: re-scope the exclusion to the "
                f"Django test-runner residue pair before the next wave"
            )
        # the premise's own companion: the framework's auth_permission
        # IS the file's (the ONLY auth_-prefixed CREATE TABLE in the
        # file) — and it lives in public, outside the seven scanned
        auth_tables = re.findall(
            r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?"
            r"(public\.[A-Za-z0-9_]*auth[A-Za-z0-9_]*|"
            r"[a-z_]+\.auth_[A-Za-z0-9_]*)",
            text,
        )
        assert [t for t in auth_tables if not t.startswith("public.")] == [], (
            f"no app schema owns an auth_-prefixed table: {auth_tables}"
        )
        assert "public.auth_permission" in text, (
            "the framework's own public.auth_permission (outside the "
            "seven scanned schemas) stays the file's — the honest "
            "companion of the exclusion's premise"
        )
