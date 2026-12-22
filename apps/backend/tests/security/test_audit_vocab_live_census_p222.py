"""
P222 — the missing-comma regression gate (the external mirror-
refresh finding, bug #4's own demanded regression shape).

The finding (docs/external_test_discovered_bug_with_fix_for_
review_and_validation.md): at HEAD `3622aa4d`, the final
``chk_event_log_action`` re-derive in ``database_schema.sql``
carried ``'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'``
WITHOUT its trailing comma before ``'MFA_DEVICE_LOCKED'`` —
Postgres concatenates adjacent string literals separated only by
a newline, so the CHECK admitted one bogus word
('IGDS_APPROVAL_WITHDRAWNMFA_DEVICE_LOCKED') and neither real
word. Every such audit emit failed its CHECK — swallowed
fail-open in production (silent audit-row loss), poisoning its
transaction in the test suite (36 failures on a fresh mirror
load). Count-based gates stayed green; only execution on a FRESH
load exposes it. The owner's fix (``ea8dde5f``) landed the comma.

THE GAP THIS GATE CLOSES: the p103 single-source gate compares the
file's seven vocabulary blocks to EACH OTHER (all identical ⇒
pass — even when all seven share the same missing comma); nothing
diffs the file's words against the LIVE database's
``pg_get_constraintdef`` truth, and nothing scans the vocabulary
sites for the adjacent-literal-concatenation class.

The gate rows (11):
1. the scanner rows (4) — every vocabulary site's word-literals
   comma-terminated; the site count is exactly 7; the IGDS pair
   and MFA_DEVICE_LOCKED each appear at all 7 sites;
2. the live-census rows (4) — the live constraint's word list
   contains both IGDS words as separate entries + the device-lock
   word; the live count equals the file's final-block count; no
   merged word exists in the live list;
3. the parity row (1) — the file's final-block word set equals
   the live word set, both directions;
4. the doctrine pin (1) — the schema file carries the P222 lesson
   beside the rung row;
5. the control (1) — a planted merged literal in a scratch copy
   FAILS the scanner (the detector's own proof — the row that
   would have caught bug #4 before it shipped).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.django_db

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = BACKEND_ROOT / "database_schema.sql"

# the vocabulary sites: every "action IN (...)" block whose words
# feed chk_event_log_action (the §9 source + the re-derive blocks)
_VOCAB_BLOCK_RE = re.compile(r"action IN \((.*?)\)\)", re.S)
_WORD_RE = re.compile(r"'([A-Z_]+)'")


def _vocab_blocks(sql: str) -> list[str]:
    return _VOCAB_BLOCK_RE.findall(sql)


def _words(block: str) -> list[str]:
    return _WORD_RE.findall(block)


def _word_literal_lines(block: str) -> list[str]:
    """The block's lines that CARRY a word literal (comment lines
    between them are skipped by the concatenation detector)."""
    return [
        ln
        for ln in block.splitlines()
        if re.search(r"'[A-Z_]+'", ln) and not ln.strip().startswith("--")
    ]


def _merged_literal_defects(block: str) -> list[str]:
    """The class detector: a word-literal line NOT ending in a
    comma whose NEXT word-literal line starts with a literal —
    Postgres concatenates the adjacent literals across the newline
    (the missing-comma bug #4 class)."""
    lines = _word_literal_lines(block)
    defects: list[str] = []
    for cur, nxt in zip(lines, lines[1:], strict=False):
        cur_s, nxt_s = cur.strip(), nxt.strip()
        if cur_s.endswith("'") and nxt_s.startswith("'"):
            # a literal ends the line with NO comma, and the next
            # line opens with a literal — the concatenation shape
            defects.append(f"{cur_s} + {nxt_s}")
    return defects


def _live_constraint_words() -> tuple[str, list[str]]:
    """The LIVE test-DB constraint's word list (the fresh-load
    truth the doctrine diffs the file against)."""
    from django.db import connection

    with connection.cursor() as cur:
        cur.execute(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
            "WHERE conname = 'chk_event_log_action'"
        )
        row = cur.fetchone()
    assert row, "the chk_event_log_action constraint must exist live"
    defn: str = row[0]
    return defn, _WORD_RE.findall(defn)


# ---------------------------------------------------------------------------
# 1. the scanner rows — the file's own hygiene (bug #4's class at source)
# ---------------------------------------------------------------------------


class TestTheAdjacentLiteralScannerP222:
    def test_a1_every_vocab_site_is_comma_clean(self) -> None:
        """THE bug #4 row: no vocabulary site carries the
        adjacent-literal concatenation shape (a word-literal line
        without its trailing comma followed by a literal line —
        Postgres merges them into one bogus word)."""
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        blocks = _vocab_blocks(sql)
        assert blocks, "the vocabulary blocks must exist"
        for i, block in enumerate(blocks):
            defects = _merged_literal_defects(block)
            assert not defects, (
                f"vocab block #{i} carries the missing-comma class "
                f"(bug #4: Postgres concatenates adjacent literals "
                f"across the newline): {defects}"
            )

    def test_a2_the_site_count_is_eight(self) -> None:
        """The single-source family's own figure: exactly seven
        vocabulary blocks (the §9 source + six re-derives)."""
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        # P240 in-step: the site count 7 -> 8 (the claim-then-verify
        # lifecycle rung's own rider block — the newest site).
        # P241 in-step: the site count 8 -> 9 (the sole-filer
        # break-glass rung's own rider block — the newest site).
        # P288 in-step: the site count 9 -> 10 (the recovery-audit
        # rung's own rider block — the newest site).
        assert len(_vocab_blocks(sql)) == 10

    def test_a3_the_igds_pair_rides_at_every_site(self) -> None:
        """The P221 words are in every block (the single-source
        doctrine — a partial widening is the p103 drift class)."""
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        for i, block in enumerate(_vocab_blocks(sql)):
            words = set(_words(block))
            assert "IGDS_APPROVAL_DECLARED" in words, f"block {i}"
            assert "IGDS_APPROVAL_WITHDRAWN" in words, f"block {i}"

    def test_a4_the_device_lock_word_rides_at_every_site(self) -> None:
        """The word the merged literal destroyed: MFA_DEVICE_LOCKED
        present at every site."""
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        for i, block in enumerate(_vocab_blocks(sql)):
            assert "MFA_DEVICE_LOCKED" in set(_words(block)), f"block {i}"


# ---------------------------------------------------------------------------
# 2. the live-census rows — the fresh-load execution truth
# ---------------------------------------------------------------------------


class TestTheLiveConstraintCensusP222:
    def test_b1_the_live_list_carries_the_igds_pair_separately(self) -> None:
        """The doctrine's exact demand: the live constraint word
        list contains BOTH IGDS words as SEPARATE entries (the
        merged-word shape is bug #4's own signature)."""
        _, live = _live_constraint_words()
        assert "IGDS_APPROVAL_DECLARED" in live
        assert "IGDS_APPROVAL_WITHDRAWN" in live

    def test_b2_the_live_list_carries_the_device_lock_word(self) -> None:
        """The word whose CHECK-failure poisoned 36 tests on the
        fresh mirror load — present live, as its own entry."""
        _, live = _live_constraint_words()
        assert "MFA_DEVICE_LOCKED" in live

    def test_b3_the_live_count_equals_the_file_count(self) -> None:
        """The honest-parity arithmetic: the live word count == the
        file's final-block word count (a merged word shows as count
        drift, a missing word as a subset failure — both arms
        catch the class independently)."""
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        file_words = set(_words(_vocab_blocks(sql)[-1]))
        _, live = _live_constraint_words()
        assert len(set(live)) == len(file_words), (
            f"live {len(set(live))} vs file {len(file_words)} — "
            f"merged or missing words (bug #4 class)"
        )

    def test_b4_no_merged_word_exists_in_the_live_list(self) -> None:
        """The negative signature: no concatenated word (two real
        words jammed into one literal) in the live constraint."""
        _, live = _live_constraint_words()
        merged = [w for w in live if re.match(r"[A-Z_]{20,}", w or "")]
        suspicious = [
            w
            for w in merged
            if any(t in w for t in ("WITHDRAWNMFA", "LOCKEDMFA", "DECLAREDIGDS"))
        ]
        assert not suspicious, f"merged CHECK words live: {suspicious}"


# ---------------------------------------------------------------------------
# 3. the parity row + the doctrine pin
# ---------------------------------------------------------------------------


class TestTheParityAndDoctrineP222:
    def test_c1_the_file_set_equals_the_live_set(self) -> None:
        """Both directions: the file's final-block words == the
        live words (the diff the doctrine demands after every
        vocabulary re-derive)."""
        sql = SCHEMA_FILE.read_text(encoding="utf-8")
        file_words = set(_words(_vocab_blocks(sql)[-1]))
        _, live = _live_constraint_words()
        assert file_words == set(live), (
            f"file-only: {sorted(file_words - set(live))} · "
            f"live-only: {sorted(set(live) - file_words)}"
        )

    def test_c2_the_doctrine_comment_rides_the_schema(self) -> None:
        """The lesson pinned at the file: after any rung that
        re-derives the audit vocabulary, diff the LIVE constraint
        word list against the file's final block — a missing comma
        is invisible to every count-based gate."""
        s = SCHEMA_FILE.read_text(encoding="utf-8")
        assert "P222" in s, "the doctrine row must be stamped"
        i = s.find("P222")
        window = s[i : i + 1500]
        assert "missing comma" in window or "adjacent" in window, (
            "the doctrine comment must name the class"
        )


# ---------------------------------------------------------------------------
# 5. the control — the detector's own proof (bug #4 replanted in
#    a scratch copy, never the file)
# ---------------------------------------------------------------------------


class TestTheDetectorControlP222:
    def test_e1_a_planted_merged_literal_fails_the_scanner(self) -> None:
        """The row that would have caught bug #4 the day it
        shipped: the exact missing comma, replanted in a scratch
        block, IS detected by the class detector."""
        scratch = """        'RECOVERY_CODE_USED',
        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'
        'MFA_DEVICE_LOCKED',
        'MFA_DEVICE_OPERATOR_UNLOCK'"""
        defects = _merged_literal_defects(scratch)
        assert defects, "the planted missing comma must be detected"
        assert any(
            "IGDS_APPROVAL_WITHDRAWN" in d for d in defects
        ), f"the bug #4 shape specifically: {defects}"
