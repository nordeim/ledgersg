#!/usr/bin/env python3
"""P173 / Leg D — the invariants typing-slice annotator (single-line defs).

Narrow, honest, reviewable: for every def mypy flags, generate the
annotated signature from a fixed name->type map learned from the
family's own shapes, apply it as an EXACT single-line replacement
(multi-line headers are left for hand-annotation, printed), and never
guess where the map has no entry (printed as hand-annotate items —
the P168 doctrine: read the field's truth, never a default).

Usage:
    apps/backend/.venv/bin/python scripts/p173_annotate.py <file> [--apply]
"""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VENV_PY = REPO / "apps/backend/.venv/bin/python"

NAME_MAP: dict[str, str] = {
    "org": "Organisation",
    "test_organisation": "Organisation",
    "org_id": "UUID",
    "contact": "Contact",
    "test_contact": "Contact",
    "tax_code": "TaxCode",
    "test_tax_codes": "dict[str, TaxCode]",
    "account": "Account",
    "test_accounts": "dict[str, Account]",
    "accounts": "dict[str, Account]",
    "doc": "Document",
    "document": "Document",
    "test_user": "AppUser",
    "user_id": "UUID",
    "test_fiscal_period": "FiscalPeriod",
    "fiscal_period": "FiscalPeriod",
    "amount": "Decimal",
    "net": "Decimal",
    "gst": "Decimal",
    "total": "Decimal",
    "unit_price": "Decimal",
    "base_amount": "Decimal | None",
    "base_gst": "Decimal | None",
    "issue": "date",
    "start": "date",
    "end": "date",
    "payment_date": "date",
    "when": "date",
    "code": "str",
    "number": "str",
    "name": "str",
    "status": "str",
    "doc_type": "str",
    "document_type": "str",
    "line_number": "int",
    "is_claimable": "bool",
    "is_reverse_charge": "bool",
    "gst_registered": "bool",
    "with_address": "bool",
    "from_date": "date",
    "to_date": "date",
    "fx": "Payment",
    "payment": "Payment",
    "reference": "str",
    "reason": "str",
}

IMPORTS = {
    "Organisation": "apps.core.models",
    "Contact": "apps.core.models",
    "TaxCode": "apps.core.models",
    "Account": "apps.core.models",
    "Document": "apps.core.models",
    "AppUser": "apps.core.models",
    "FiscalPeriod": "apps.core.models",
    "Payment": "apps.core.models",
}

SKIP = {"self", "cls"}


def flagged_defs(path: Path) -> set[int]:
    out = subprocess.run(
        [str(VENV_PY), "-m", "mypy", str(path)],
        cwd=REPO / "apps/backend",
        capture_output=True,
        text=True,
    ).stdout
    lines: set[int] = set()
    for row in out.splitlines():
        if "no-untyped-def" in row and path.name in row:
            try:
                lines.add(int(row.split(":")[1]))
            except (IndexError, ValueError):
                pass
    return lines


def body_returns_value(node: ast.FunctionDef) -> bool:
    found = False
    for stmt in ast.walk(node):
        if isinstance(stmt, ast.Return) and stmt.value is not None:
            found = True
    return found


def build_new_line(old: str, node: ast.FunctionDef) -> tuple[str, list[str]]:
    missing: list[str] = []
    args: list[str] = []
    pos_defaults = node.args.defaults
    # positional defaults align with the TAIL of args (zip would
    # misalign them onto the head — the live p109 catch)
    default_map: dict[str, str] = {}
    if pos_defaults:
        for a, d in zip(node.args.args[-len(pos_defaults):], pos_defaults):
            default_map[a.arg] = ast.unparse(d)
    kw_defaults = {
        a.arg: ast.unparse(d)
        for a, d in zip(node.args.kwonlyargs, node.args.kw_defaults)
        if d
    }
    for a in node.args.args:
        if a.arg in SKIP:
            args.append(a.arg)
            continue
        if a.annotation is not None:
            piece = f"{a.arg}: {ast.unparse(a.annotation)}"
        else:
            t = NAME_MAP.get(a.arg)
            if t is None:
                missing.append(a.arg)
                piece = a.arg
            else:
                piece = f"{a.arg}: {t}"
        if a.arg in default_map:
            if ": " in piece:
                piece = f"{piece} = {default_map[a.arg]}"
            else:
                piece = f"{piece}={default_map[a.arg]}"
        args.append(piece)
    for a in node.args.kwonlyargs:
        if a.annotation is not None:
            piece = f"{a.arg}: {ast.unparse(a.annotation)}"
        else:
            t = NAME_MAP.get(a.arg)
            if t is None:
                missing.append(a.arg)
                piece = a.arg
            else:
                piece = f"{a.arg}: {t}"
        if a.arg in kw_defaults:
            piece = f"{piece} = {kw_defaults[a.arg]}"
        args.append(piece)
    if node.args.kwarg is not None and node.args.kwarg.annotation is None:
        args.append("**kwargs: Any")
    elif node.args.kwarg is not None:
        args.append(f"**{node.args.kwarg.arg}: {ast.unparse(node.args.kwarg.annotation)}")
    if node.returns is not None:
        ret = f" -> {ast.unparse(node.returns)}"
    elif body_returns_value(node):
        ret = ""
        missing.append("RETURN")
    else:
        ret = " -> None"
    indent = old[: len(old) - len(old.lstrip())]
    is_async = old.lstrip().startswith("async ")
    prefix = "async def" if is_async else "def"
    return f"{indent}{prefix} {node.name}({', '.join(args)}){ret}:", missing


def main() -> int:
    rel = sys.argv[1]
    apply = "--apply" in sys.argv
    path = REPO / rel
    if not path.exists():
        print(f"[p173] no such file: {path}")
        return 2
    flagged = flagged_defs(path)
    if not flagged:
        print(f"[p173] {path.name}: nothing flagged")
        return 0
    tree = ast.parse(path.read_text(encoding="utf-8"))
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    replacements: dict[int, tuple[str, str]] = {}
    needed: set[str] = set()
    report: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.lineno in flagged:
            old = lines[node.lineno - 1]
            if old.rstrip().endswith(":") is False or old.count("(") != old.count(")"):
                report.append(f"MULTI-LINE def at {node.lineno}: hand-annotate")
                continue
            new, missing = build_new_line(old, node)
            if missing:
                report.append(
                    f"line {node.lineno} {node.name}: map-misses {missing} "
                    "(line left unchanged)"
                )
                continue
            replacements[node.lineno] = (old, new)
            for t in IMPORTS:
                if f": {t}" in new or f"-> {t}" in new:
                    needed.add(t)
    print(f"[p173] {path.name}: {len(replacements)} single-line rewrites ready")
    for r in report:
        print("  " + r)
    if needed:
        print(f"  ensure imports: {sorted(needed)}")
    if not apply:
        print("  (dry-run; pass --apply to write)")
        return 0
    for i, (old, new) in replacements.items():
        lines[i - 1] = new if new.endswith("\n") else new + "\n"
    path.write_text("".join(lines), encoding="utf-8")
    print(f"[p173] {path.name}: applied")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
