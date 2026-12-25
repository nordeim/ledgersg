"""P304 TDD module — the E111 file-side header read joins the family's
canonical doctrine (the P303-registered F6 row, dispositioned by the
doctrine pass).

P305 extends the module with the capture-side completion (the P304
changeset self-audit's fresh-eyes F1 row): the header regex itself was
the family's last false-silent surface — a 4-part hand-edited header
``'1.2.101.1'`` was TRUNCATED to ``'1.2.101'`` by the
``(\\d+\\.\\d+\\.\\d+)`` capture, passed the guard clause-for-clause,
and equated a canonical ledger (reproduced live on the check function
by the session's own probe → the silent ``[]``). The P305 fix widens
the capture to the FULL dotted-digit run so the guard's
``len(parts) == 3`` clause carries real weight; the F2/F3 hardening
rides the same file (the t6/t7 pins gain the arm's ``id``/level
assertions; t7 gains the Nd value-naming assertion the code already
renders).

The family's alignment history: P300 fixed the comparison (the
numeric-tuple max), P301 aligned the ledger-side character class
(isascii + isdigit), P302 completed the ledger-side doctrine (the
leading-zero clause), P303 corrected the doctrine's NAME in the prose
(``_is_canonical_triplet``) — and the registered row this wave
closes: the FILE-side header read at ``base.py`` — the regex
``Version:\\s+(\\d+\\.\\d+\\.\\d+)`` + the naive ``int()`` parse —
still accepts the exact shapes the ledger-side guard rejects:

- the LEADING-ZERO header ``'1.2.0101'``: ``int('0101')`` → 101 →
  the tuple (1, 2, 101) EQUATES a canonical ledger at v1.2.101 →
  the check answers ``[]`` — the FALSE SILENT (the exact masking
  class the ledger-side t5 pin closed for rows).
- the ARABIC-INDIC (Nd) header ``'1.2.١٠١'``: ``int('١٠١')`` → 101 →
  the same numeric-equal mask (the class the ledger-side t4 pin
  closed for rows; Python's ``re`` ``\\d`` matches the Nd category,
  so the regex captures the token).

Both reproduced live by the session's own probe (the regex matched
both shapes; both parsed to ``(1, 2, 101)``) — RED on the pre-P304
tree.

The fix (the family's clause-for-clause symmetry on its last
unaligned surface): the parsed header triplet passes through the SAME
canonical doctrine guard the ledger-side rows pass through
(``len(parts) == 3 and all(part.isascii() and part.isdigit() and not
(len(part) > 1 and part.startswith("0")) for part in parts)``); a
malformed header answers a NEW warning arm (id ``ledgersg.E111``)
naming the non-canonical header and the hand-edit path it surfaces —
instead of the false-silent equated ``[]``. The threat-model note
stands in the warning's own prose: the file is repo-controlled and
stamper-gated, so a malformed header means a hand-edit past the gate —
the arm surfaces it (the defense-in-depth the family's own
never-false-silent doctrine demands). The clean shapes unchanged: a
canonical header over a canonical ledger still answers ``[]``.
"""

from __future__ import annotations

from unittest import mock

from django.core import checks as _p243_checks


class TestTheE111FileHeaderDoctrineP304:
    """The file-side header read is the stamper's own canonical
    triplet — the malformed shapes (leading-zero, Arabic-Indic Nd)
    answer the malformed-header warning arm, never a numeric-equal
    parse that equates the ledger and masks the drift."""

    def test_t6_the_leading_zero_file_header_never_equates(self) -> None:
        """A schema file whose header reads ``Version: 1.2.0101``
        (mocked read) over a canonical ledger holding
        ``('1.2.101',)`` answers the malformed-header WARNING —
        never the false-silent ``[]``. RED on the pre-P304 tree:
        the header parsed ``int('0101')`` → 101 → the tuple
        (1, 2, 101) EQUATED the ledger row → the check answered
        ``[]`` (reproduced live by the session's probe).
        """
        from config.settings.base import check_schema_rung_ledger

        with mock.patch(
            "pathlib.Path.read_text",
            return_value="-- LedgerSG schema\nVersion: 1.2.0101\n",
        ), mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [("1.2.101",)]
            verdict = check_schema_rung_ledger()
        assert verdict and len(verdict) == 1, (
            f"the leading-zero FILE header answers exactly one E111 "
            f"warning (the malformed-header arm — the family's own "
            f"doctrine rejects the shape the ledger-side guard "
            f"already rejects): {verdict}"
        )
        # P305/F2 hardening: the arm's identity and level pinned
        # (a re-id'd or level-changed arm must not slip past).
        assert verdict[0].id == "ledgersg.E111", (
            f"the malformed-header arm keeps the family id: {verdict[0].id}"
        )
        assert isinstance(verdict[0], _p243_checks.Warning), (
            "the malformed-header verdict is a Warning (not Info/Error)"
        )
        msg = str(getattr(verdict[0], "msg", verdict[0]))
        assert "1.2.0101" in msg, (
            f"the warning names the malformed header value it "
            f"refused to equate: {msg}"
        )
        assert "canonical" in msg, (
            f"the warning names the canonical-triplet doctrine the "
            f"header violated: {msg}"
        )

    def test_t7_the_arabic_indic_file_header_never_equates(self) -> None:
        """A schema file whose header reads ``Version: 1.2.١٠١``
        (mocked read; the Nd digits match ``\\d`` in Python's ``re``)
        over a canonical ledger holding ``('1.2.101',)`` answers the
        malformed-header WARNING — never the numeric-equal
        ``int('١٠١')`` → 101 → the equated tuple → the false-silent
        ``[]``. RED on the pre-P304 tree (the exact mask the
        ledger-side t4 pin closed for Nd rows, on the file side).
        """
        from config.settings.base import check_schema_rung_ledger

        with mock.patch(
            "pathlib.Path.read_text",
            return_value="-- LedgerSG schema\nVersion: 1.2.\u0661\u0660\u0661\n",
        ), mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [("1.2.101",)]
            verdict = check_schema_rung_ledger()
        assert verdict and len(verdict) == 1, (
            f"the Arabic-Indic FILE header answers exactly one E111 "
            f"warning (the malformed-header arm — the Nd digits are "
            f"not the doctrine's ASCII class): {verdict}"
        )
        # P305/F2 hardening: the arm's identity and level pinned.
        assert verdict[0].id == "ledgersg.E111", (
            f"the malformed-header arm keeps the family id: {verdict[0].id}"
        )
        assert isinstance(verdict[0], _p243_checks.Warning), (
            "the malformed-header verdict is a Warning (not Info/Error)"
        )
        msg = str(getattr(verdict[0], "msg", verdict[0]))
        # P305/F3 hardening: the Nd header value itself must be named
        # (the code renders the raw capture — t6 pins its shape; this
        # pin proves the Nd value survives to the message).
        assert "\u0661\u0660\u0661" in msg, (
            f"the warning names the Nd header value it refused to "
            f"equate: {msg}"
        )
        assert "canonical" in msg, (
            f"the warning names the canonical-triplet doctrine the "
            f"header violated: {msg}"
        )

    def test_t8_the_four_part_file_header_never_equates(self) -> None:
        """A schema file whose header reads ``Version: 1.2.101.1``
        (mocked read) over a canonical ledger holding ``('1.2.101',)``
        answers the malformed-header WARNING naming the full 4-part
        header — never the TRUNCATED capture that equates the ledger
        and answers the false-silent ``[]``.

        The P305 row (the P304 changeset self-audit's fresh-eyes F1,
        reproduced live on the check function by this session's own
        probe): the pre-P305 regex ``(\\d+\\.\\d+\\.\\d+)`` captured
        only the ``'1.2.101'`` PREFIX of ``'1.2.101.1'`` — the guard
        then passed it clause-for-clause and the tuple EQUATED the
        canonical ledger → ``[]``. RED on the pre-P305 tree (the probe
        answered exactly that).
        """
        from config.settings.base import check_schema_rung_ledger

        with mock.patch(
            "pathlib.Path.read_text",
            return_value=(
                "-- LedgerSG schema\nVersion: 1.2.101.1\n"
            ),
        ), mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [("1.2.101",)]
            verdict = check_schema_rung_ledger()
        assert verdict and len(verdict) == 1, (
            f"the 4-part FILE header answers exactly one E111 warning "
            f"(the capture-side completion — the guard's len==3 clause "
            f"carries the verdict): {verdict}"
        )
        assert verdict[0].id == "ledgersg.E111", (
            f"the malformed-header arm keeps the family id: {verdict[0].id}"
        )
        msg = str(getattr(verdict[0], "msg", verdict[0]))
        assert "1.2.101.1" in msg, (
            f"the warning names the FULL header value the capture saw "
            f"(never the truncated prefix): {msg}"
        )
