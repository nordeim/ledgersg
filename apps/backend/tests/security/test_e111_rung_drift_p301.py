"""P301 TDD module — the E111 parse guard's doctrine alignment (the
isascii() clause the family's own stamper carries) + the owner's
mirror-rebuild round's expect-lines residue (the p178 row, fixed in
the runner itself — this module pins the CHECK side of the wave).

P302/A (the guard's own completion): the fresh-eyes pass over the
P301 changeset found the alignment PARTIAL — the stamper's
``_is_canonical_triplet`` ALSO rejects the leading-zero shape
(``len(part) > 1 and part.startswith("0")``), so a DB-reachable row
``'1.2.0101'`` still passed the P301 guard, parsed
``int('0101')`` → 101 → the tuple (1, 2, 101) EQUATED the file
header v1.2.101 → the check answered ``[]`` — the FALSE SILENT
(the same masking class t4 closes for the Nd shape). The t5 pin
lands RED-first (observed live by the session's own probe: the
``('1.2.0101',)``-only ledger answered ``[]`` on the pre-P302
tree); the clause joins the guard verbatim from the stamper.

The wave's register (the plan:
``docs/REMEDIATION_PLAN_2026-12-25_P301.md`` — the P300 changeset
self-audit's validated set + the owner's round's repo-side residue):

THE PARSE-GUARD GAP (A2, the fresh-eyes F1): the P300 repair aligned
the boot check's comparison with the numeric-tuple doctrine but its
ledger-side guard is ``all(part.isdigit() for part in parts)`` —
LOOSER than the family's own canonical shape (``scripts/
_stamp_schema_rung.py``'s ``_is_canonical_triplet`` guards with
``part.isascii() and part.isdigit()``, its own comment naming
"unicode digits" as the rejected class; the P303/A name correction —
the P301/P302 prose had called it ``_is_canonical_tuple``). Two
reachable shapes the
loose guard mishandles (the column is ``version VARCHAR(20)`` with no
format CHECK, so both are DB-reachable):

- the SUPERSCRIPT shape ``'1.2.²'``: ``'²'.isdigit()`` answers True,
  then ``int('²')`` RAISES — outside the try/except (which wraps only
  the SQL) — so the check registry itself crashes, violating the
  docstring's own "Malformed ledger rows are skipped boot-safely (the
  never-crash clause)".
- the ARABIC-INDIC (Nd) shape ``'1.2.١٠١'``: ``int('١٠١')`` parses to
  101, so the row JOINS the parseable set as the tuple (1, 2, 101) —
  a numeric-equal row that can MASK drift (a drifted ledger whose Nd
  row equates the file version answers false SILENT instead of the
  warning).

The fix is the one-line family alignment (``part.isascii() and
part.isdigit()``): both shapes join the malformed class, skipped
boot-safely.
"""

from __future__ import annotations

from unittest import mock


class TestTheE111ParseGuardDoctrineP301:
    """The ledger-side parse guard is the stamper's own canonical
    shape — ASCII digits only — so the unicode-digit shapes are
    malformed rows, skipped boot-safely, never a crash and never a
    numeric-equal parse that masks drift."""

    def test_t3_the_superscript_row_never_crashes_the_check_registry(
        self,
    ) -> None:
        """A stubbed ledger holding the superscript shape
        ``('1.2.²',)`` alongside parseable rows answers the check
        WITHOUT raising (the never-crash clause) and the row is
        SKIPPED — the verdict comes from the parseable rows alone (the
        numeric max equals the file header → silent). RED on the
        pre-P301 tree: ``int('²')`` raises outside the SQL try/except
        and the ValueError escapes the check registry itself.
        """
        from config.settings.base import check_schema_rung_ledger

        with mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [
                ("1.2.²",), ("1.2.98",), ("1.2.101",), ("1.2.102",),
                ("1.2.104",), ("1.2.105",), ("1.2.106",), ("1.2.108",),
            ]
            verdict = check_schema_rung_ledger()  # must not raise
        assert verdict == [], (
            f"the superscript row is a MALFORMED row (the stamper's "
            f"isascii doctrine) — skipped, never parsed, never a "
            f"crash: the parseable rows alone answer the verdict: "
            f"{verdict}"
        )

    def test_t4_the_arabic_indic_row_joins_the_malformed_class_never_a_masking_parse(
        self,
    ) -> None:
        """A stubbed ledger holding ONLY the Arabic-Indic shape
        ``('1.2.١٠١',)`` answers the "none (no readable rung rows)"
        warning posture — the Nd row is malformed under the doctrine,
        never a tuple that numerically equals the file version and
        masks the empty-ledger drift. RED on the pre-P301 tree: the
        loose guard parses ``int('١٠١')`` → 101 → the tuple equates the
        file header → the check answers false SILENT.
        """
        from config.settings.base import check_schema_rung_ledger

        with mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [("1.2.١٠١",)]
            verdict = check_schema_rung_ledger()
        assert verdict and len(verdict) == 1, (
            f"the Nd-only ledger answers exactly one E111 warning "
            f"(the malformed-row posture, the empty-parseable arm): "
            f"{verdict}"
        )
        msg = str(getattr(verdict[0], "msg", verdict[0]))
        assert "none (no readable rung rows)" in msg, (
            f"the warning names the honest empty-parseable posture — "
            f"the Nd row was skipped as malformed, never parsed as a "
            f"numeric-equal tuple that masks drift: {msg}"
        )

    def test_t5_the_leading_zero_row_joins_the_malformed_class_p302(
        self,
    ) -> None:
        """P302/A (the guard's completion): a stubbed ledger holding
        ONLY the leading-zero shape ``('1.2.0101',)`` answers the
        "none (no readable rung rows)" warning posture — the row is
        malformed under the stamper's FULL doctrine (the
        ``len(part) > 1 and part.startswith("0")`` clause), never the
        tuple (1, 2, 101) that numerically equates the file header
        v1.2.101 and masks the empty-ledger drift. RED on the
        pre-P302 tree: the P301 guard (isascii + isdigit alone)
        passed ``'0101'``, parsed ``int('0101')`` → 101 → the check
        answered the false SILENT ``[]`` — observed live by the
        session's own probe before this pin landed.
        """
        from config.settings.base import check_schema_rung_ledger

        with mock.patch("django.db.connection") as mock_conn:
            cursor = mock_conn.cursor.return_value.__enter__.return_value
            cursor.fetchall.return_value = [("1.2.0101",)]
            verdict = check_schema_rung_ledger()
        assert verdict and len(verdict) == 1, (
            f"the leading-zero-only ledger answers exactly one E111 "
            f"warning (the malformed-row posture, the empty-parseable "
            f"arm — the FULL doctrine's clause): {verdict}"
        )
        msg = str(getattr(verdict[0], "msg", verdict[0]))
        assert "none (no readable rung rows)" in msg, (
            f"the warning names the honest empty-parseable posture — "
            f"the leading-zero row was skipped as malformed, never "
            f"parsed as a numeric-equal tuple that masks drift: {msg}"
        )
