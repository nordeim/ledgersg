"""P304 TDD module — the E111 file-side header read joins the family's
canonical doctrine (the P303-registered F6 row, dispositioned by the
doctrine pass).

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
        msg = str(getattr(verdict[0], "msg", verdict[0]))
        assert "canonical" in msg, (
            f"the warning names the canonical-triplet doctrine the "
            f"header violated: {msg}"
        )
