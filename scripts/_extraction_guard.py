#!/usr/bin/env python3
# ruff: noqa: E501  # the P59 wrap-pair-data convention
"""The apply-family's shared extraction guard (P259 — report 7's C1
insertion class).

`guard_foreign_rungs(sql, own_pnnn)` scans an apply script's
extracted rung SQL for `-- PNNN` headers OTHER than the script's own
run. A foreign header means a later rung's block has been inserted
inside the extraction span (the P244/P245/P258-inside-P243 shape the
audit's controlled experiment reproduced): the re-run would ship the
foreign DDL and then fail its era-pinned census AFTER the commit —
the interrupted-run shape. The guard is consulted BEFORE any database
is touched (the audit's "block promotion until every target passes"
applied to the extraction itself).

Returns None for a clean span; the refusal message naming every
foreign header otherwise. The apply family adopts this as each
script is next touched (p243 now; p244/p249/p251 verified clean at
the P259 tree — their adoption is REGISTERED for the future waves).
"""

from __future__ import annotations

import re

_FOREIGN_HEADER = re.compile(r"^-- (?:§)?(P\d{3})[. ]", re.M)  # P260: line-anchored (prose mentions ride indented; blocks open at column 0)


def guard_foreign_rungs(sql: str, own: str) -> str | None:
    """Refuse the span if it carries any `-- PNNN` header other than
    the script's own run. Prose mentions of other rungs ride INSIDE
    comment lines that begin with the foreign header pattern — the
    header SHAPE itself is the tell (a rung block always opens with
    `-- PNNN.` or `-- §PNNN.`); mentions inside body prose rarely
    align at the line start, and the guard errs closed: the apply
    scripts' spans are block extractions, and any line-initial
    foreign header is treated as a block opening."""
    own_norm = own.upper().lstrip("P") if own.upper().startswith("P") else own
    foreign: list[str] = []
    for m in _FOREIGN_HEADER.finditer(sql):
        tag = m.group(1)  # e.g. 'P244'
        if tag.lstrip("P") == own_norm.lstrip("P"):
            continue
        foreign.append(tag)
    if not foreign:
        return None
    seen = sorted(set(foreign))
    return (
        f"[extraction-guard] REFUSED: the extracted rung span carries "
        f"foreign rung headers {seen} — later blocks have been inserted "
        f"inside this script's extraction markers (report 7's C1 "
        f"insertion class). Re-fence the extraction to this rung's own "
        f"block boundary before applying anything to any database."
    )
