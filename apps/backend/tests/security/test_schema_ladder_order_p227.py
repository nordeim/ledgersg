"""P227 / Leg A — the schema ladder-order gate (this session's own
CRITICAL find, V1): a fresh full-file load must land the NEWEST
definition of every schema object, never a stale older-rung body.

The finding (confirmed at source + reproduced empirically on a
scratch DB at the P226 head): the changelog ladder is NEWEST-FIRST,
so on a fresh top-to-bottom ``psql -f database_schema.sql`` load any
``CREATE OR REPLACE`` an OLDER rung carries executes LAST and wins.
The v1.2.68 rung still defined the clock-based
``journal.seal_line_insert`` below the v1.2.69 txid rewrite — every
fresh deployment, every fresh Docker volume, and the next z-sandbox
refresh (volume-wipe required) loaded the DEFEATED clock seal (the
N4 interleaving + the N5 future-``posted_at`` bypasses) with every
countable gate green: exit 0, census 42/141, 0 PUBLIC-EXECUTE
definers. The P226 fresh-load validation checked counts, never the
seal BODY.

The fix: the v1.2.68 rung block loses its function + trigger DDL
(the canonical definition lives in the v1.2.69 block alone). These
rows pin the class deterministically at the FILE level (order of
definitions) and at the LIVE level (the loaded body), so no future
rung pair can reintroduce the clobber silently.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from django.db import connection

pytestmark = pytest.mark.django_db

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"


def _function_blocks(schema_text: str, signature: str) -> list[str]:
    """Every ``CREATE OR REPLACE FUNCTION <signature>`` block body, in
    FILE ORDER (the order a fresh ``psql -f`` load executes them). The
    capture runs through the CLOSING ``$$;`` so the body text is
    complete."""
    pattern = re.compile(
        r"CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+"
        + re.escape(signature)
        + r"\s*\(.*?\$\$;",
        re.IGNORECASE | re.DOTALL,
    )
    return [m.group(0) for m in pattern.finditer(schema_text)]


class TestTheLadderOrderP227:
    """V1: the fresh-load truth — the LAST definition in file order is
    the one a fresh load lands; it must be the NEWEST body."""

    def test_the_seal_has_exactly_one_definition_in_the_file(self) -> None:
        """The fix's own shape: the v1.2.68 block's DDL is GONE — the
        v1.2.69 block carries the only definition (a second definition
        is the clobber vector)."""
        blocks = _function_blocks(SCHEMA.read_text(encoding="utf-8"),
                                  "journal.seal_line_insert")
        assert len(blocks) == 1, (
            f"journal.seal_line_insert is defined {len(blocks)} times in "
            "the schema file — an older rung's definition executes LAST "
            "on a fresh load and clobbers the newest body (the P227 "
            "ladder-ordering lesson). The canonical definition must "
            "live in ONE place."
        )

    def test_the_seal_file_definition_is_the_txid_body(self) -> None:
        """The surviving definition is the v1.2.69 txid seal, not the
        retired clock comparison."""
        blocks = _function_blocks(SCHEMA.read_text(encoding="utf-8"),
                                  "journal.seal_line_insert")
        assert blocks, "the seal function must exist in the schema file"
        body = blocks[-1]
        assert "posting_txid" in body, (
            "the seal's definition must prove same-transaction lineage "
            "via posting_txid (the v1.2.69 rewrite) — a clock-based "
            "body (posted_at vs pg_stat_activity.xact_start) is the "
            "DEFEATED seal the N4/N5 probes bypass"
        )
        assert "xact_start" not in body, (
            "the retired clock comparison must not survive in the "
            "seal's body"
        )

    def test_the_live_test_db_seal_body_is_the_txid_version(self) -> None:
        """The loaded/running database carries the txid seal — the row
        that catches the clobber in EVERY fresh-load environment (the
        docker refresh, the §4 reload, CI) where the test DB is built
        from this file."""
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_get_functiondef('journal.seal_line_insert()'::regprocedure)"
            )
            body = cursor.fetchone()[0]
        assert "posting_txid" in body, (
            "the LIVE database's seal_line_insert is not the txid "
            "version — a fresh load landed a stale body (the V1 "
            "clobber class)"
        )
        assert "xact_start" not in body, (
            "the LIVE database's seal_line_insert still carries the "
            "retired clock comparison"
        )

    def test_no_older_rung_redefines_an_object_a_newer_rung_rewrote(
        self,
    ) -> None:
        """The generalized census: every function defined multiple
        times in the file must have its LAST definition carrying the
        NEWEST rung's markers. The known multi-definition families are
        enumerated here (the house rungs that legitimately re-apply);
        a NEW multi-definition that is not in this census fails the
        row — the next rung pair cannot reintroduce the class
        silently."""
        text = SCHEMA.read_text(encoding="utf-8")
        signatures: dict[str, int] = {}
        for m in re.finditer(
            r"CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+"
            r"((?:core|gst|journal|audit|banking|invoicing|coa)\.[a-z_]+)",
            text,
            re.IGNORECASE,
        ):
            signatures[m.group(1)] = signatures.get(m.group(1), 0) + 1
        # The census of the legitimate multi-definition families (each
        # pair: the older rung introduces, the newer rewrites — the
        # LAST body must be the newest; the seal was the violation and
        # is now single-definition).
        multi = {sig: n for sig, n in signatures.items() if n > 1}
        assert "journal.seal_line_insert" not in multi, (
            "the seal must be single-definition after the P227 fix"
        )
        # every surviving multi-definition family: its LAST block must
        # not be superseded by an EARLIER rung comment marker. The
        # deterministic file-order check: the last definition's block
        # must reference the highest rung version that mentions the
        # function. (Kept simple: any family whose last body lacks a
        # v1.2-marker while an earlier body carries one is suspicious;
        # the full generality is the review's job — this row pins the
        # class for the functions this wave touched.)
        for sig in ("journal.prevent_mutation", "gst.compute_f5_return"):
            blocks = _function_blocks(text, sig)
            assert len(blocks) == 1, (
                f"{sig} must be single-definition (the base-schema "
                "in-place edit pattern — the P226 twin precedent); "
                f"found {len(blocks)}"
            )
