#!/usr/bin/env python3
"""P159 / audit 1's L-10 — the atomic-error lint.

The rule (validated at source, documented in the PAD's Service Layer
Supremacy section + DEPLOYMENT §12.7):

  ``ATOMIC_REQUESTS=True`` opens one transaction per request and the
  custom exception handler returns a NORMAL ``Response`` for every handled
  ``LedgerSGException`` — the request transaction COMMITS on every typed
  domain error.  That is intentional for the lockout counters (the
  failed-attempt stamp must survive the 401), but a service that WRITES and
  then raises a typed refusal OUTSIDE its own ``transaction.atomic()``
  leaves the caller's partial state committed behind the refusal.

The lint (the audit's own named fix: "lint for writes preceding raises
outside ``atomic()``"): for every function in a service module, find each
``raise`` of a ``LedgerSGException`` subclass; walk BACKWARD over the
statements already executed in the same function; a DB-write call
(``.save(`` / ``.create(`` / ``.update(`` / ``.delete(`` / ``.bulk_create(``)
at the SAME ``atomic()`` depth as the raise — i.e. executed before it and
NOT inside a deeper ``with transaction.atomic():`` block — is a finding,
UNLESS the write line carries the ``# atomic-commit-intent:`` marker (the
documented escape hatch for the intentional commits the rule exists FOR).

Exit codes: 0 = clean, 1 = violations (one line each, the file:line
the function name, and the offending write).

Usage:
  python3 scripts/atomic_error_lint_p159.py --check            # apps/*/services/
  python3 scripts/atomic_error_lint_p159.py --check <file>...  # explicit paths
"""
from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# the exception classes whose handled raise COMMITS the request (the
# common/exceptions.py ledger — every subclass of LedgerSGException;
# ValidationError is the LedgerSG subclass, the DRF shape never lives in
# the services tree's raises)
TYPED_RAISE_NAMES = {
    "ValidationError",
    "ResourceNotFound",
    "PermissionDeniedError",
    "ConflictError",
    "LedgerSGException",
    "AuthenticationFailedError",
    "RateLimitExceededError",
    "ImmutabilityError",
}

WRITE_METHODS = {
    "save",
    "create",
    "update",
    "delete",
    "bulk_create",
    "bulk_update",
    "get_or_create",
    "update_or_create",
    "select_for_update",
}

INTENT_MARKER = "atomic-commit-intent:"


def _is_typed_raise(node: ast.Raise) -> bool:
    """The raise names a typed LedgerSG exception class (directly or via
    exc= Name/Call)."""
    target = node.exc
    # `raise ValidationError(...)` — the Call's func
    if isinstance(target, ast.Call):
        target = target.func
    if isinstance(target, ast.Name):
        return target.id in TYPED_RAISE_NAMES
    if isinstance(target, ast.Attribute):
        return target.attr in TYPED_RAISE_NAMES
    return False


def _is_write_call(node: ast.AST) -> str | None:
    """A DB-write call site: ``something.save()`` / ``Model.objects.create()``/
    ``.update(...)`` etc. Returns the method name, else None."""
    if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
        return None
    func = node.value.func
    if isinstance(func, ast.Attribute) and func.attr in WRITE_METHODS:
        return func.attr
    return None


def _atomic_depth(stmt: ast.stmt, depths: dict[int, int]) -> int:
    """The atomic() nesting depth a statement sits at (the function body
    = 0; each `with transaction.atomic():` block adds one)."""
    return depths.get(id(stmt), 0)


def _build_depths(func: ast.FunctionDef | ast.AsyncFunctionDef) -> dict[int, int]:
    """Map statement-id -> atomic depth for the function's body."""
    depths: dict[int, int] = {}

    def walk(body: list[ast.stmt], depth: int) -> None:
        for stmt in body:
            depths[id(stmt)] = depth
            # a `with transaction.atomic():` block adds a level for its body
            if (
                isinstance(stmt, ast.With)
                and any(
                    (
                        isinstance(item.context_expr, ast.Call)
                        and isinstance(item.context_expr.func, ast.Attribute)
                        and item.context_expr.func.attr == "atomic"
                    )
                    or (
                        isinstance(item.context_expr, ast.Attribute)
                        and item.context_expr.attr == "atomic"
                    )
                    for item in stmt.items
                )
            ):
                walk(stmt.body, depth + 1)
            elif isinstance(stmt, (ast.If, ast.Try, ast.While, ast.For)):
                for branch in getattr(stmt, "body", []) + list(
                    getattr(stmt, "orelse", [])
                ) + list(getattr(stmt, "finalbody", [])):
                    if isinstance(branch, ast.stmt):
                        depths[id(branch)] = depth
                for field in ("body", "orelse", "finalbody"):
                    for branch in getattr(stmt, field, []):
                        if isinstance(
                            branch, (ast.If, ast.Try, ast.With, ast.While, ast.For)
                        ):
                            _walk_nested(branch, depth, depths)
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                walk(stmt.body, depth)

    def _walk_nested(
        branch: ast.stmt, depth: int, depths: dict[int, int]
    ) -> None:
        for field in ("body", "orelse", "finalbody"):
            for sub in getattr(branch, field, []):
                depths[id(sub)] = depth if field == "body" else depth
                if isinstance(sub, (ast.If, ast.Try, ast.With, ast.AsyncWith)):
                    _walk_nested(sub, depth, depths)

    walk(func.body, 0)
    return depths


def _line_has_marker(source_lines: list[str], lineno: int) -> bool:
    """The write line, or the comment line(s) immediately above it, carry
    the intent marker. A multi-line call puts ``.update(`` on the first
    line while the marker sits on the preceding comment line (the repo's
    own commenting convention). lineno is 1-based."""
    for cand in (lineno, lineno - 1, lineno - 2):
        if 1 <= cand <= len(source_lines):
            if INTENT_MARKER in source_lines[cand - 1]:
                return True
    return False


def check_file(path: Path) -> list[str]:
    """Lint one service module; return the violation report lines."""
    source = path.read_text(encoding="utf-8")
    source_lines = source.splitlines()
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"{path}: UNPARSEABLE ({exc})"]

    findings: list[str] = []
    for func in ast.walk(tree):
        if not isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        depths = _build_depths(func)
        # the flat statement order; a write "precedes" the raise when it
        # appears earlier in the walk. A raise at depth >= 1 sits INSIDE a
        # transaction.atomic() block — the pair is atomic by construction,
        # never a finding (the doctrine's own remedy). Only a raise at the
        # function's depth 0 (outside ANY atomic) can leave the caller's
        # partial state committed behind it.
        body_stmts: list[ast.stmt] = []
        for node in ast.walk(func):
            if isinstance(node, ast.stmt) and id(node) in depths:
                body_stmts.append(node)
        ordered = sorted(body_stmts, key=lambda s: (s.lineno, s.col_offset))
        for stmt in ordered:
            if not isinstance(stmt, ast.Raise) or not _is_typed_raise(stmt):
                continue
            if _atomic_depth(stmt, depths) >= 1:
                continue  # the raise sits inside its own atomic() — safe
            # walk backward over the depth-0 predecessors
            idx = ordered.index(stmt)
            for prev in reversed(ordered[:idx]):
                if _atomic_depth(prev, depths) != 0:
                    continue
                method = _is_write_call(prev)
                if method is None:
                    continue
                if _line_has_marker(source_lines, prev.lineno):
                    continue  # the documented escape hatch
                findings.append(
                    f"{path}:{prev.lineno}: `{func.name}` — a .{method}() "
                    f"write precedes the typed raise at line {stmt.lineno} "
                    "outside transaction.atomic() — ATOMIC_REQUESTS commits "
                    "the partial state behind the refusal (audit 1's L-10); "
                    "wrap the write+raise pair in its own "
                    "transaction.atomic(), or mark the write line with "
                    f"`# {INTENT_MARKER} <why>` if the commit is intentional"
                )
    return findings


def service_files(explicit: list[Path] | None = None) -> list[Path]:
    """The lint's scope: the service modules (apps/backend/apps/*/services/
    *.py), or the caller's explicit paths (the self-proof fixtures)."""
    if explicit:
        return [Path(p) for p in explicit]
    backend = REPO / "apps" / "backend"
    return sorted(
        p
        for p in (backend / "apps").glob("*/services/*.py")
        if p.is_file()
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--check",
        nargs="*",
        metavar="PATH",
        help="lint the service tree, or the given files (the self-proof shape)",
    )
    args = parser.parse_args(argv)
    if args.check is None:
        parser.error("use --check [file ...]")

    paths = service_files(args.check or None)
    findings: list[str] = []
    for path in paths:
        findings.extend(check_file(path))

    if findings:
        print(f"ATOMIC-ERROR LINT — {len(findings)} finding(s):")
        for line in findings:
            print(f"  {line}")
        return 1
    print(f"ATOMIC-ERROR LINT OK — {len(paths)} service module(s) clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
