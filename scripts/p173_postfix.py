#!/usr/bin/env python3
"""P173 / Leg D — the post-pass: E501 def-line wrapping + import fixes.

Wraps any def-line longer than 100 chars into the multi-line form,
normalizes the UUID import (TC003/TC004), and lets ruff own the final
import sorting. Idempotent; safe to re-run.

Usage:
    apps/backend/.venv/bin/python scripts/p173_postfix.py <file>
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def wrap_long_defs(text: str, limit: int = 100) -> str:
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    for line in lines:
        stripped = line.rstrip("\n")
        if len(stripped) > limit and stripped.lstrip().startswith("def "):
            m = re.match(r"^(\s*)def (\w+)\((.*)\)\s*(->\s*.*)?:$", stripped)
            if m:
                indent, name, params, ret = m.groups()
                ret = (ret or "").strip()
                out.append(f"{indent}def {name}(\n")
                depth = 0
                cur = ""
                parts: list[str] = []
                for ch in params:
                    if ch in "([{":
                        depth += 1
                    elif ch in ")]}":
                        depth -= 1
                    if ch == "," and depth == 0:
                        parts.append(cur)
                        cur = ""
                    else:
                        cur += ch
                if cur.strip():
                    parts.append(cur)
                for part in parts:
                    out.append(f"{indent}    {part.strip()},\n")
                out.append(f"{indent}){' ' + ret if ret else ''}:\n")
                continue
        out.append(line)
    return "".join(out)


def fix_uuid_import(text: str) -> str:
    # TC004: used at runtime OR annotated defs — the plain import is
    # always safe; drop any TYPE_CHECKING wrapper around uuid
    if "if TYPE_CHECKING:\n    from uuid import UUID" in text:
        text = text.replace(
            "if TYPE_CHECKING:\n    from uuid import UUID\n", ""
        )
        text = text.replace("from typing import TYPE_CHECKING, Any", "from typing import Any")
        text = text.replace("from typing import TYPE_CHECKING\n", "")
    if "UUID" in text and "from uuid import UUID" not in text:
        # insert after the last stdlib import line in the header block
        m = re.search(
            r"((?:^from datetime import .*\n|^from decimal import .*\n"
            r"|^from pathlib import .*\n|^from typing import .*\n)+)",
            text,
        )
        if m:
            text = text[: m.end()] + "from uuid import UUID\n" + text[m.end():]
        else:
            m2 = re.search(r"^(from __future__ import annotations\n)", text, re.M)
            if m2:
                text = (
                    text[: m2.end()]
                    + "\nfrom uuid import UUID\n"
                    + text[m2.end():]
                )
    return text


def main() -> int:
    rel = sys.argv[1]
    path = REPO / rel
    text = path.read_text(encoding="utf-8")
    text = fix_uuid_import(text)
    text = wrap_long_defs(text)
    path.write_text(text, encoding="utf-8")
    print(f"[postfix] {path.name}: applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
