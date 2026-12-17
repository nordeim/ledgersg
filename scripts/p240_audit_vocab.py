#!/usr/bin/env python3
"""P240 in-step: the THREE claim-lifecycle audit words land at EVERY
action-CHECK site (the p222 comma-clean doctrine — the sites are
mechanical mirrors of the complete vocabulary, the era comments carry
the history; never a new site, so the p222 [-1] parity anchor holds).

The words: UEN_CLAIM_VERIFIED / UEN_CLAIM_TRANSFERRED /
UEN_CLAIM_RELEASED (the operator verify/transfer/release evidence
vocabulary — the ADR-P240 emission actions).

Usage: python3 scripts/p240_audit_vocab.py  (idempotent, verified)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCHEMA = REPO / "apps" / "backend" / "database_schema.sql"

WORDS = "'UEN_CLAIM_VERIFIED', 'UEN_CLAIM_TRANSFERRED', 'UEN_CLAIM_RELEASED'"
COMMENT = (
    "        -- P240 (v1.2.79): the claim-then-verify lifecycle\n"
    "        -- vocabulary — the operator verify/transfer/release\n"
    "        -- evidence words (every action-CHECK site identical).\n"
)
TAIL_IGDS = "        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN'\n"
TAIL_UNLOCK = "        'MFA_DEVICE_OPERATOR_UNLOCK'\n"
BLOCK_RE = re.compile(r"action IN \((.*?)\)\)", re.S)
WORD_RE = re.compile(r"'([A-Z_]+)'")


def main() -> int:
    text = SCHEMA.read_text(encoding="utf-8")
    if "UEN_CLAIM_VERIFIED" in text:
        print("[p240_vocab] already applied — verifying only")
        return verify(text)

    n_igds = text.count(TAIL_IGDS)
    n_unlock = text.count(TAIL_UNLOCK)
    assert n_igds == 5, f"the IGDS-tail shape expected at 5 sites, got {n_igds}"
    assert n_unlock == 2, f"the unlock-tail shape expected at 2 sites, got {n_unlock}"

    text = text.replace(
        TAIL_IGDS,
        "        'IGDS_APPROVAL_DECLARED', 'IGDS_APPROVAL_WITHDRAWN',\n"
        + COMMENT
        + "        " + WORDS + "\n",
    )
    text = text.replace(
        TAIL_UNLOCK,
        "        'MFA_DEVICE_OPERATOR_UNLOCK',\n" + COMMENT + "        " + WORDS + "\n",
    )
    SCHEMA.write_text(text, encoding="utf-8")
    print("[p240_vocab] the 7 sites gained the THREE words")
    return verify(text)


def verify(text: str) -> int:
    blocks = BLOCK_RE.findall(text)
    lists = [sorted(set(WORD_RE.findall(b))) for b in blocks]
    assert len(blocks) == 7, f"the site count must stay 7, got {len(blocks)}"
    first = lists[0]
    drifted = [i for i, words in enumerate(lists) if words != first]
    assert not drifted, f"drift after the edit: {drifted}"
    for word in ("UEN_CLAIM_VERIFIED", "UEN_CLAIM_TRANSFERRED", "UEN_CLAIM_RELEASED"):
        assert all(word in words for words in lists), f"{word} missing from a site"
        assert lists[0].count(word) == 1, f"{word} duplicated"
    # the comma-clean scanner (the p222 detector, applied to the file)
    for idx, block in enumerate(blocks):
        lines = [
            ln
            for ln in block.splitlines()
            if re.search(r"'[A-Z_]+'", ln) and not ln.strip().startswith("--")
        ]
        for cur, nxt in zip(lines, lines[1:], strict=False):
            if cur.strip().endswith("'") and nxt.strip().startswith("'"):
                print(f"[p240_vocab] COMMA DEFECT at site {idx}: {cur} + {nxt}")
                return 1
    print(f"[p240_vocab] verified — 7 sites identical, {len(first)} words, comma-clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
